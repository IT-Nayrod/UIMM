#!/usr/bin/env bash
# Contrôle des prérequis, sans installation ni changement réseau.
set -eu
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
if (( EUID == 0 )); then echo "Exécuter sans sudo."; exit 2; fi
case "${1:-serveur}" in
 serveur) outils="python3 git ip ss stat sha256sum journalctl sshd sudo ufw fail2ban-client nginx";;
 poste) outils="ip ssh ssh-keygen";;
 *) echo "Usage : bash install.sh serveur|poste"; exit 2;;
esac
ret=0
for nom in $outils; do
 if ! command -v "$nom" >/dev/null; then echo "[ABSENT] $nom"; ret=1; fi
done
if ((ret)); then echo "Confirmer la VM et les installations des TP d’échauffement avec le formateur."
else echo "Outils présents. Vérifier séparément les services et leurs réglages."; fi
exit "$ret"
