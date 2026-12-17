#!/usr/bin/env bash
# Préparation non destructive, dans le dossier personnel de l’étudiant.
set -euo pipefail
umask 077
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
if ((EUID == 0)); then echo "Lancer sans sudo."; exit 2; fi
if [[ "${1:-}" == tp1 ]]; then
 if (( $# == 1 )); then action=setup
 elif (( $# == 2 )) && [[ "$2" == --reprise ]]; then action=reprise
 else echo "Usage : bash setup.sh tp1 [--reprise]"; exit 2; fi
 exec python3 -I "$(dirname -- "$0")/tp1.py" "$action"
fi
cd -- "$HOME"
case "${1:-}" in
tp2|tp3)
 d="sio1-cyber-$1"
 if [[ -e "$d" || -L "$d" ]]; then
   if [[ "$1" == tp2 ]]; then files=(habilitations.csv); else files=(traces.csv analyse.csv); fi
   for f in "${files[@]}"; do
     if [[ ! -d "$d" || -L "$d" || ! -O "$d" || ! -f "$d/$f" || ! -s "$d/$f" || -L "$d/$f" || ! -O "$d/$f" ]]; then
       echo "Préparation incomplète. Vérifie $d/$f avec le formateur. Rien de remplacé."; exit 1
     fi
   done
   echo "Fichiers de travail présents dans $d. Reprends tes données."; exit 0
 fi
 mkdir -m 700 -- "$d"
 cd -- "$d"
 case "$1" in
  tp2) printf '%s\n' 'compte,ssh,sudo' 'admin,oui,oui' 'lia,oui,oui' 'noe,oui,non' > habilitations.csv;;
  tp3) printf '%s\n' 'heure,source,evenement' '09:00:00,192.0.2.21,echec' '09:01:00,192.0.2.22,echec' '09:02:00,192.0.2.21,echec' '09:03:00,192.0.2.21,echec' '09:03:02,192.0.2.21,ban' '09:08:00,192.0.2.22,echec' '09:09:00,192.0.2.22,echec' '09:13:02,192.0.2.21,unban' > traces.csv
       printf '%s\n' 'source,seuil_atteint,blocage_observe' '192.0.2.21,?,?' '192.0.2.22,?,?' > analyse.csv;;
 esac
 echo "Travail prêt dans $PWD. Les services n’ont pas été modifiés."
 exit 0;;
--fichiers) : ;;
--lab) echo 'Le renforcement utilise désormais uniquement des fichiers fictifs. Lancer bash setup.sh --fichiers.'; exit 2;;
*) echo "Usage : bash setup.sh tp1|tp2|tp3|--fichiers"; exit 2;;
esac
target=sio1-cyber-ch01
if [[ -e "$target" || -L "$target" ]];then
 for f in exigences.txt rapport.txt service.ini; do
  if [[ ! -d "$target" || -L "$target" || ! -O "$target" || ! -f "$target/$f" || ! -s "$target/$f" || -L "$target/$f" || ! -O "$target/$f" ]]; then
   echo "Dossier incomplet ou inattendu. Conserve les preuves et fais vérifier $target/$f."; exit 1
  fi
 done
 echo "Fichiers présents. Vérifie la sauvegarde avant toute nouvelle correction.";exit 0
fi
mkdir -m 700 "$target"
cd "$target"
printf '%s\n' 'Données fictives, aucune information réelle.' > rapport.txt
chmod 0644 rapport.txt
printf '%s\n' '# Politique simulée, aucune application au système réel.' 'journalisation=inactive' 'acces=interne' > service.ini
printf '%s\n' 'Dossier privé du technicien. Seul le propriétaire doit lire et modifier le rapport.' 'Le service interne doit conserver la preuve des interventions. Le périmètre reste interne.' > exigences.txt
echo "Exercice créé dans ~/sio1-cyber-ch01. Lire exigences.txt, vérifier le rapport et la politique fictive."
