#!/usr/bin/env bash
# Scénario hors ligne, aucune modification du système ou d'un service.
set -eu
umask 077
if [[ "${1:-}" != --lab || $EUID -eq 0 ]]; then echo "Sur le clone isolé, sans sudo : bash setup.sh --lab"; exit 2; fi
if ip -4 route show default | grep -q . || ip -6 route show default | grep -q .; then echo "Une route par défaut existe. Déconnecter les cartes du clone isolé et vérifier le réseau.";exit 1;fi
cd -- "$HOME"
target=sio1-cyber-ch01
if [[ -e "$target" || -L "$target" ]];then echo "Dossier existant conservé. Pour recommencer, renomme-le avant de relancer.";exit 0;fi
mkdir -m 700 "$target"
cd "$target"
printf '%s\n' 'Données fictives, aucune information réelle.' > rapport.txt
chmod 0644 rapport.txt
printf '%s\n' '# Politique simulée, aucune application au système réel.' 'journalisation=inactive' 'acces=interne' > service.ini
printf '%s\n' 'Dossier privé du technicien. Seul le propriétaire doit lire et modifier le rapport.' 'Le service interne doit conserver la preuve des interventions. Le périmètre reste interne.' > exigences.txt
echo "Exercice créé dans ~/sio1-cyber-ch01. Lire exigences.txt, vérifier le rapport et la politique fictive."
