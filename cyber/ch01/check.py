#!/usr/bin/env python3
"""Vérifications locales sur le serveur Ubuntu du labo. Aucune modification."""
import argparse, csv, hashlib, io, ipaddress, os, re, stat, subprocess, sys
from pathlib import Path

def read_tool(*cmd):
    env=dict(os.environ,PATH='/usr/sbin:/usr/bin:/sbin:/bin',LC_ALL='C')
    r=subprocess.run(cmd,env=env,capture_output=True,text=True,timeout=15,check=True)
    return r.stdout

def file_ok(p):
    return not p.is_symlink() and p.is_file() and p.owner()==p.parent.owner() and p.stat().st_size<100000

def rows(path,header):
    if not file_ok(path): return {}
    data=list(csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig")),skipinitialspace=True))
    data=[[c.strip().lower() for c in r] for r in data if r]
    if not data or data[0]!=header or len(data)!=4-(header[0]=='source') or any(len(r)!=3 for r in data): return {}
    return {r[0]:r[1:] for r in data[1:]}

def inspect_ssh(run,user):
    txt=run("sudo","-n","sshd","-T","-C","user="+user+",host=client-cyber,addr=192.168.50.50,laddr=192.168.50.10,lport=22")
    opts={}
    for line in txt.splitlines():
        bits=line.split()
        if len(bits)>1: opts.setdefault(bits[0],[]).extend(bits[1:])
    return opts

def db_local(output):
    addrs=[a[3].rsplit(':',1)[0].strip('[]') for s in output.splitlines() if len(a:=s.split())>=4 and a[3].endswith(':3306')]
    if not addrs: return None
    return all(x in ('127.0.0.1','::1') for x in addrs)

def check_ufw(txt):
    # Repérer les règles simples du labo. Les chaînes et exceptions se lisent à la main.
    good=False
    for line in txt.splitlines():
        l=line.partition('#')[0].strip()
        if not re.search(r'\b8080\b',l) or not re.search(r'\bALLOW\b',l): continue
        if not re.match(r'^8080(?:/tcp)?\s',l): return None
        src=l.split()[-1]
        if 'Anywhere' in l: return False
        try: net=ipaddress.ip_network(src,strict=False)
        except ValueError: return None
        if net.version!=4 or not net.subnet_of(ipaddress.ip_network("192.168.50.0/24")):return False
        if ipaddress.ip_address('192.168.50.50') in net:good=True
    return good or None

def assess(tp,folder,user,run=read_tool):
    checks=[]
    def test(name,fn,hint):
        try: value=fn()
        except (OSError,ValueError,KeyError,IndexError,csv.Error,subprocess.SubprocessError):value=None
        checks.append((name,value,hint))
    if tp=='tp1':
        f=folder/'etat.txt'
        test('Adresse du serveur',lambda:'192.168.50.10/24' in run('ip','-o','-4','address').split(),'Comparer la carte LAN-DNS au plan du laboratoire.')
        def path():
            route=run('ip','route','get','192.168.50.50').split()
            return 'via' not in route and route[route.index('src')+1]=='192.168.50.10'
        test('Trajet direct vers le client',path,'Sur Serveur-Cyber, lancer ip route get 192.168.50.50 et relever src, dev et la présence éventuelle de via.')
        for name in ['nginx','mariadb']:
            test(name,lambda:run('systemctl','is-active',name).strip()=='active','Sur Serveur-Cyber, lancer systemctl status '+name+' --no-pager et lire la ligne Active.')
        for port in ['80','8080']:
            test('Écoute TCP '+port,lambda:any(len(x:=s.split())>=4 and x[3].endswith(':'+port) for s in run('ss','-H','-lnt').splitlines()),'Sur Serveur-Cyber, relever les ports dans sudo ss -lntp. Tester les deux sites depuis le navigateur de Client-Cyber.')
        test('Port 3306 local si TCP',lambda:db_local(run('ss','-H','-lnt')),'Si MariaDB utilise uniquement un socket Unix, le justifier manuellement.')
        test('Rapport privé',lambda:file_ok(f) and stat.S_IMODE(f.stat().st_mode)==0o600,'Sur Serveur-Cyber, dans ~/sio1-cyber-tp1, vérifier le propriétaire avec ls -l etat.txt puis appliquer chmod 600 etat.txt au relevé de ton compte.')
        def digest():
            d=folder/'etat.sha256'
            if not (file_ok(f) and file_ok(d)):return False
            return d.read_text().split()==[hashlib.sha256(f.read_bytes()).hexdigest(),'etat.txt']
        test('Empreinte du rapport',digest,'Comparer le SHA-256 enregistré après rédaction au rapport actuel. Examiner toute différence avant de refaire la référence.')
    if tp=='tp2':
        opts={}
        def ssh_for(who):
            if who not in opts: opts[who]=inspect_ssh(run,who)
            return opts[who]
        test('Validation sshd',lambda:run('sudo','-n','sshd','-t') is not None,'Vérifier sudo et consulter le diagnostic de sudo sshd -t.')
        for name,who,key,value in [('Clés autorisées',user,'pubkeyauthentication','yes'),('Mot de passe distant coupé',user,'passwordauthentication','no'),('Clavier interactif coupé',user,'kbdinteractiveauthentication','no'),('Compte root exclu','root','permitrootlogin','no')]:
            test(name,lambda:value in ssh_for(who)[key],f'Lire {key} pour {who}, y compris les fichiers inclus et Match.')
        test('Méthode compatible avec une clé seule',lambda:any(k in ['publickey','any'] for k in ssh_for(user)['authenticationmethods']),'Ne pas rétablir le cumul clé et mot de passe de l’ancien TP4.')
        test('Magasin central',lambda:'/etc/ssh/authorized_keys/%u' in ssh_for(user)['authorizedkeysfile'],'Vérifier le chemin effectif du magasin central. Contrôler son contenu autorisé sans l’afficher.')
        test('Exclusion explicite de admin',lambda:True if 'admin' in ssh_for('admin').get('denyusers',[]) else None,'Une stratégie différente doit être justifiée par sa règle et sa portée, sans essai de connexion interdit.')
        expected={'admin':['non','oui'],'lia':['oui','non'],'noe':['non','non']}
        test('Habilitations fictives',lambda:rows(folder/'habilitations.csv',['compte','ssh','sudo'])==expected,'Comparer chaque ligne à la mission. SSH et élévation locale sont deux décisions distinctes.')
    if tp=='tp3':
        def ufw():return run('sudo','-n','ufw','status','verbose')
        test('UFW actif',lambda:bool(re.search(r'^Status: active',ufw(),re.M)),'Vérifier le statut, le profil et la politique par défaut.')
        test('Règles simples du port 8080',lambda:check_ufw(ufw()),'Comparer toutes les sources IPv4 et IPv6, les profils et les plages. Vérifier manuellement les règles complexes et leur ordre.')
        test('MariaDB locale si TCP',lambda:db_local(run('ss','-H','-lnt')),'Vérifier la portée de l’écoute ou documenter le socket Unix.')
        test('Protection sshd interrogeable',lambda:'sshd' in run('sudo','-n','fail2ban-client','status','sshd'),'Vérifier le nom de la prison et le journal Fail2ban.')
        for field in ['maxretry','findtime','bantime']:
            test('Réglage '+field,lambda:int(run('sudo','-n','fail2ban-client','get','sshd',field).strip())>0 or None,'Confirmer la valeur active et son unité. Documenter les politiques de durée illimitée.')
        test('Décisions sur le journal fictif',lambda:rows(folder/'analyse.csv',['source','seuil_atteint','blocage_observe'])=={'192.0.2.21':['oui','oui'],'192.0.2.22':['non','non']},'Recompter les échecs par source dans la fenêtre glissante et chercher les événements explicites.')
    return checks

def main():
    p=argparse.ArgumentParser()
    p.add_argument('tp',choices=['tp1','tp2','tp3'])
    p.add_argument('--details',action='store_true')
    p.add_argument('--compte',default='etudiant')
    a=p.parse_args()
    if os.geteuid()==0 or not re.fullmatch('[a-z_][a-z0-9_.-]{0,31}',a.compte): p.error("Compte local ordinaire requis.")
    d=Path.home()/('sio1-cyber-'+a.tp)
    if d.is_symlink() or not d.is_dir() or d.stat().st_uid!=os.getuid():p.error('Préparer le dossier avec bash setup.sh '+a.tp)
    if a.tp!='tp1' and subprocess.run(['sudo','-v']).returncode: return 2
    checks=assess(a.tp,d,a.compte)
    for name,value,hint in checks:
        print({True:'[OK]',False:'[À REVOIR]',None:'[À VÉRIFIER MANUELLEMENT]'}[value],name)
        if a.details and not value:print('  Indice :',hint)
    print("Présenter les preuves et limites de chaque contrôle. Aucune configuration modifiée.")
    return int(any(not row[1] for row in checks))
if __name__=='__main__':
    try: sys.exit(main())
    except OSError:sys.exit("Outil indisponible. Vérifier bash install.sh serveur.")
