#!/usr/bin/env bash
# Contrôle des prérequis, sans installation ni changement réseau.
set -eu
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
if (( EUID == 0 )); then echo "Exécuter sans sudo."; exit 2; fi
case "${1:-serveur}" in
 tp1) outils="python3 git hostname date ip ss ls stat chmod sha256sum journalctl systemctl df diff nano sudo netplan cat";;
 tp2) outils="python3 git ip hostname date sshd ssh-keygen journalctl nano diff sudo";;
 tp3) outils="python3 git ip ss ufw nginx fail2ban-client journalctl systemctl nano cat sudo";;
 renforcement) outils="python3 git ls stat chmod sha256sum nano diff cp cat";;
 serveur) outils="python3 git ip ss stat sha256sum journalctl sshd sudo ufw fail2ban-client nginx";;
 poste) outils="ip ssh ssh-keygen";;
 *) echo "Usage : bash install.sh tp1|tp2|tp3|renforcement|serveur|poste"; exit 2;;
esac
ret=0
for nom in $outils; do
 if ! command -v "$nom" >/dev/null; then echo "[ABSENT] $nom"; ret=1; fi
done
if [[ "${1:-}" == tp1 ]] && ! python3 -I -c 'import yaml' 2>/dev/null; then
 echo "[ABSENT] python3-yaml"; ret=1
fi
if ((ret)); then echo "Confirmer la VM et les installations des TP d’échauffement avec le formateur."
else echo "Outils présents. Vérifier séparément les services et leurs réglages."; fi
exit "$ret"
