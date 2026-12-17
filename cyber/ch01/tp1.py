"""TP1. Relever les faits, conserver le travail et distinguer preuve et interprétation."""
from pathlib import Path
import hashlib
import ipaddress
import os
import re
import stat
import subprocess as sp
import sys
import tempfile

ROOT = Path.home() / 'sio1-cyber-tp1'
REPORT = ROOT / 'etat.txt'
REF = ROOT / 'etat.sha256'
FIELDS = (
    'Date et identité des deux VM',
    'Interfaces et IPv4 avec préfixes des deux VM',
    'Client vers serveur (dev, src, via)',
    'Serveur vers client (dev, src, via)',
    'Routes par défaut des deux VM',
    'Netplan du serveur et comparaison avec l’état actif',
    'Services, PID et démarrage de Nginx',
    'Port 80 (adresse, processus, PID)',
    'Port 8080 (adresse, processus, PID)',
    'MariaDB (port ou socket, processus, portée)',
    'Dépendances des deux sites et rôle de PHP-FPM',
    'Stockage des journaux et de la base, espace disponible',
    'Événement Nginx daté ou absence de trace et limite',
    'SecureLab (heure, URL, titre ou erreur)',
    'GLPI (heure, URL, titre ou erreur)',
    'Droits du relevé et résultat du test d’écriture',
    'Conclusion sur les accès et limite de la preuve',
    'Risque, priorité et justification',
)


def reject(message):
    raise SystemExit(message)


def own(p, directory=False):
    try:
        s = p.lstat()
    except FileNotFoundError:
        return False
    if s.st_uid != os.getuid():
        return False
    if directory:
        return stat.S_ISDIR(s.st_mode) and stat.S_IMODE(s.st_mode) == 0o700
    return stat.S_ISREG(s.st_mode) and s.st_nlink == 1 and s.st_size < 100000


def private(p):
    return own(p) and stat.S_IMODE(p.stat().st_mode) == 0o600


def lines(p):
    return p.read_text(encoding='utf-8').splitlines()


def parsed(p):
    rows = [s.partition(':') for s in lines(p) if s.strip()]
    if tuple(k.strip() for k, sep, v in rows if sep) != FIELDS or len(rows) != len(FIELDS):
        return None
    return {k.strip(): v.strip() for k, sep, v in rows}


def missing(p):
    entries = parsed(p)
    if entries is None:
        return ['Modèle modifié ou ancien. Une ligne par rubrique, dans l’ordre du modèle.']
    return [k for k, v in entries.items() if not any(c.isalnum() for c in v)
            or v.casefold() in ('à compléter', 'test', 'todo', 'xxx')]


def fingerprint(p):
    return hashlib.sha256(p.read_bytes()).hexdigest() + '  etat.txt\n'


def intact(folder):
    f, ref = folder / 'etat.txt', folder / 'etat.sha256'
    return own(f) and private(ref) and ref.read_bytes() == fingerprint(f).encode()


def setup(resume):
    if os.path.lexists(ROOT):
        if not own(ROOT, True):
            reject('Arrêt. Vérifie le propriétaire, le type et le mode 700 du dossier avec le formateur.')
        if os.path.lexists(REPORT) and not own(REPORT):
            reject('Arrêt. Cible etat.txt inattendue, dossier conservé.')
        if os.path.lexists(REF) and not intact(ROOT):
            reject('Arrêt. Référence non vérifiable ou différente. Conserve le dossier et signale l’écart.')
        if REPORT.exists() and parsed(REPORT) is not None:
            if not private(REPORT):
                reject('Mode du relevé à vérifier. Reprends le contrôle des droits en partie 4.')
            if REF.exists() and missing(REPORT):
                reject('Rapport référencé incomplet. Conserve les deux fichiers et signale l’écart.')
            print('Référence vérifiée. Ne réécris pas le relevé.' if REF.exists()
                  else 'Modèle présent. Complète le relevé existant.')
            return
        if not resume:
            reject('Ancien modèle ou dossier incomplet. Rien de remplacé. Vérifie son contenu avant la reprise.')
        backup = Path(tempfile.mkdtemp(prefix='sio1-archive-', dir=Path.home())) / ROOT.name
        ROOT.rename(backup)
        print('Dossier précédent intégralement conservé dans', backup)
    elif resume:
        reject('Aucun dossier à reprendre. Lance bash setup.sh tp1.')
    ROOT.mkdir(mode=0o700)
    with REPORT.open('x', encoding='utf-8') as out:
        for field in FIELDS:
            print(field + ' : ', file=out)
    print('Modèle prêt dans', REPORT)


def reference(copy=False):
    if not own(ROOT, True) or not private(REPORT):
        reject('Vérifie le dossier privé et le relevé personnel en mode 600.')
    blanks = missing(REPORT)
    if blanks:
        reject('Rapport incomplet. Aucune référence créée.\n' + '\n'.join(blanks))
    if not os.path.lexists(REF) and not copy:
        with REF.open('x', encoding='ascii') as out:
            out.write(fingerprint(REPORT))
        print('Référence créée.')
    if not intact(ROOT):
        reject('Référence absente ou différente. Conserve les fichiers et signale l’écart.')
    print('etat.txt: OK', flush=True)
    if copy:
        with tempfile.TemporaryDirectory(dir=ROOT) as temp:
            path = Path(temp) / 'copie.txt'
            path.write_bytes(REPORT.read_bytes())
            for stage in ['Avant', 'Après']:
                if stage == 'Après':
                    with path.open('ab') as out:
                        out.write(b'Essai de modification\n')
                print(stage, 'la modification', flush=True)
                sp.run(['sha256sum', str(REPORT), str(path)], check=True)
            result = sp.run(['diff', '-u', '--label', 'etat.txt', '--label', 'copie.txt',
                             str(REPORT), str(path)])
            if result.returncode != 1 or not intact(ROOT):
                reject('Comparaison inattendue. Conserve la référence et signale l’écart.')
        print('Copie temporaire retirée. etat.txt: OK')


def read(*cmd):
    return sp.run(cmd, check=True, stdout=sp.PIPE, text=True, timeout=100).stdout


def netplan():
    import yaml
    try:
        net = yaml.safe_load(read('sudo', 'netplan', 'get')) or {}
    except yaml.YAMLError:
        reject('Lecture Netplan impossible. Signale la configuration au formateur sans la publier.')
    net = net.get('network', net)
    seen = False
    for group in ('ethernets', 'bridges', 'bonds', 'vlans', 'wifis'):
        for name, cfg in (net.get(group) or {}).items():
            cfg = cfg or {}
            seen = True
            print(group, name, '| set-name =', cfg.get('set-name', 'non précisé'),
                  '| dhcp4 =', cfg.get('dhcp4', 'non précisé'))
            for item in cfg.get('addresses', []) or []:
                for addr in (item.keys() if isinstance(item, dict) else [item]):
                    print('  adresse', addr)
            if 'gateway4' in cfg:
                print('  gateway4', cfg['gateway4'])
            for route in cfg.get('routes', []) or []:
                print('  vers', route.get('to', '?'), 'via', route.get('via', 'non précisé'))
    if not seen:
        reject('Aucune interface reconnue. Compare les fichiers Netplan avec le formateur.')


def services():
    for unit in ('nginx', 'mariadb', 'php*-fpm.service'):
        print(unit, flush=True)
        data = read('systemctl', 'show', '-p', 'Id,LoadState,ActiveState,MainPID,UnitFileState', unit)
        print(data.strip() or 'Aucune unité chargée trouvée.')


def sockets(unix=False, interactive=True):
    return read('sudo', *([] if interactive else ['-n']), 'ss', '-H', '-lxnp' if unix else '-lntp')


def listeners():
    print('TCP | état, files, adresse locale:port, pair, processus')
    print(sockets().strip() or 'Aucune écoute TCP.')
    print('Sockets Unix | MariaDB et PHP-FPM')
    print('\n'.join(line for line in sockets(True).splitlines()
                    if re.search('mysql|maria|php.*fpm', line, re.I)) or 'Aucun socket correspondant.')


def storage():
    for path in ('/var/log', '/var/log/nginx', '/var/lib/mysql'):
        print(path, flush=True)
        if sp.run(['sudo', 'df', '-h', '--', path]).returncode:
            print('Chemin à vérifier. Aucune mesure pour', path)
    print('Journal de l’unité Nginx depuis le démarrage', flush=True)
    sp.run(['sudo', 'journalctl', '-u', 'nginx', '-b', '-n', '8', '--no-pager',
            '-o', 'short-iso'], check=True)


def bindings(data, port):
    return [(fields[3].rsplit(':', 1)[0].strip('[]'), row)
            for row in data.splitlines() if len(fields := row.split()) >= 4
            and fields[3].endswith(':' + port)]


def web(data, port):
    matches = bindings(data, port)
    if not matches:
        return False
    candidates = [s for addr, s in matches if addr in ('0.0.0.0', '192.168.50.10', '*')]
    if not candidates:
        return None if any(':' in a for a, _ in matches) else False
    if any('users:' not in s for s in candidates):
        return None
    if any('"nginx"' not in s for s in candidates):
        return False
    return None if any(a == '*' for a, _ in matches) else True


def database(data, unix):
    tcp = bindings(data, '3306')
    if not tcp:
        return True if any(re.search(r'"(mariadbd|mysqld)"', s) for s in unix().splitlines()) else None
    for addr, s in tcp:
        if addr in ('*', '0.0.0.0', '::') or not ipaddress.ip_address(addr).is_loopback:
            return False
        if 'users:' in s and not re.search(r'"(mariadbd|mysqld)"', s):
            return False
    return True if all('users:' in s for addr, s in tcp) else None


def assess(folder, test, run):
    f = folder / 'etat.txt'
    test('Adresse du serveur', lambda: '192.168.50.10/24' in run('ip', '-o', '-4', 'address').split(),
         'Compare ip -br -4 address au plan du laboratoire.')
    def path():
        route = run('ip', 'route', 'get', '192.168.50.50').split()
        return 'dev' in route and 'via' not in route and route[route.index('src') + 1] == '192.168.50.10'
    test('Trajet direct vers le client', path, 'Relis dev, src et via dans ip route get 192.168.50.50.')
    for name in ['nginx', 'mariadb', 'php*-fpm.service']:
        def active(name=name):
            out = run('systemctl', 'show', '-p', 'ActiveState', '--value', name).split()
            if len(out) != 1:
                return None
            return out[0] == 'active'
        test('Service ' + name, active, 'Relis bash lire.sh services. Identifie l’unité qui traite réellement les requêtes.')
    cache = {}
    def tcp():
        if 'data' not in cache:
            cache['data'] = run('sudo', '-n', 'ss', '-H', '-lntp')
        return cache['data']
    for port in ['80', '8080']:
        test('Nginx sur TCP ' + port, lambda port=port: web(tcp(), port),
             'Dans bash lire.sh ports, compare adresse locale et processus. Confirme depuis Client-Cyber.')
    test('MariaDB sur 3306 local ou socket Unix',
         lambda: database(tcp(), lambda: run('sudo', '-n', 'ss', '-H', '-lxnp')),
         'Relis bash lire.sh ports. Justifie la portée de chaque écoute, y compris les ports non standards.')
    test('Dossier privé et rapport personnel en 600', lambda: own(folder, True) and private(f),
         'Vérifie les propriétaires et modes de la partie 4 avant toute correction.')
    test('Rubriques remplies', lambda: own(folder, True) and own(f) and not missing(f),
         'Chaque ligne du modèle attend une réponse. Une référence existante doit être conservée.')
    test('Empreinte du rapport', lambda: own(folder, True) and intact(folder),
         'Depuis le dossier du relevé, vérifie sha256sum -c etat.sha256. Signale toute différence.')


def main():
    if os.geteuid() == 0:
        reject('Utilise ton compte de TP sans sudo.')
    os.umask(0o077)
    actions = {'setup': lambda: setup(False), 'reprise': lambda: setup(True),
               'netplan': netplan, 'services': services, 'ports': listeners, 'journal': storage,
               'reference': reference, 'copie': lambda: reference(True)}
    if len(sys.argv) != 2 or sys.argv[1] not in actions:
        reject('Utilise la commande indiquée dans le TP1.')
    actions[sys.argv[1]]()


if __name__ == '__main__':
    try:
        main()
    except (OSError, UnicodeError, sp.SubprocessError, ImportError) as err:
        reject('Contrôle interrompu. Vérifie les outils, les droits et les fichiers. ' + str(err))
