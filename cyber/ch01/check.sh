#!/usr/bin/env bash
set -eu
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
if ((EUID==0));then echo "Lancer depuis le compte étudiant sans sudo.";exit 2;fi
case "${1:-}" in
 tp1|tp2|tp3) cd -- "$(dirname -- "$0")"; exec python3 -I check.py "$@";;
 renforcement) shift;;
 *) echo "bash check.sh tp1|tp2|tp3|renforcement [--details]";exit 2;;
esac
if (( $#>1 )) || [[ -n "${1:-}" && "$1" != --details ]]; then echo "Option possible : --details";exit 2;fi
details="${1:-}"
[[ ! -L "$HOME/sio1-cyber-ch01" ]] || exit 1
cd "$HOME/sio1-cyber-ch01" || exit 1
for f in rapport.txt service.ini; do [[ -f "$f" && ! -L "$f" && -O "$f" ]] || { echo "Fichier d’exercice manquant ou remplacé : $f";exit 1; };done
python3 -I - "$details" <<'PY'
import os,stat,sys
from pathlib import Path
lines=[s.strip() for s in Path('service.ini').read_text().splitlines() if s.strip() and not s.strip().startswith('#')]
data=[tuple(x.strip() for x in l.split('=',1)) for l in lines]
def has(key,value):
    return [t for t in data if t[0]==key]==[(key,value)]
tests=[
('Accès au rapport',stat.S_IMODE(os.stat('rapport.txt').st_mode)==0o600,'Compare les droits du propriétaire, du groupe et des autres avec les exigences.'),
('Contenu du rapport',Path('rapport.txt').read_text().strip()=='Données fictives, aucune information réelle.','Conserver les données de départ.'),
('Traçabilité simulée',has('journalisation','active'),'Une seule directive journalisation est attendue. Valeurs admises : active ou inactive.'),
('Périmètre du service',has('acces','interne'),'Préserver la portée interne et éviter les directives contradictoires.')]
for name,ok,tip in tests:
    print('[OK]' if ok else '[À REVOIR]',name)
    if not ok and sys.argv[1]=='--details': print('  Indice :',tip)
sys.exit(int(not all(t[1] for t in tests)))
PY
