#!/usr/bin/env bash
set -eu
umask 077
if ((EUID==0)); then echo "Exécuter depuis le compte étudiant sans sudo."; exit 2; fi
case "${1:-}" in
 serveur) ip_lab=192.168.50.10;;
 poste) ip_lab=192.168.50.50;;
 client2) ip_lab=192.168.50.51;;
 client3) ip_lab=192.168.50.52;;
 *) echo "Usage : bash setup.sh serveur|poste|client2|client3"; exit 2;;
esac
ip -br -4 addr
ip -4 route
if ! ip -o -4 addr | awk '{print $4}' | grep -Fxq "$ip_lab/24"; then
 echo "Adresse attendue : $ip_lab/24 sur LAN-DNS. Vérifier la VM et sa carte interne. Aucun réglage modifié."
 exit 1
fi
if [[ "$1" == serveur ]]; then
 for svc in nginx mariadb; do systemctl is-active --quiet "$svc" || { echo "Examiner systemctl status $svc";exit 1; };done
 command -v mariadb >/dev/null || command -v mysql >/dev/null || { echo "Client SQL absent du serveur.";exit 1; }
fi
if [[ "$1" != client3 ]]; then
 curl --noproxy '*' -fsS --max-time 6 -o /dev/null http://192.168.50.10:8080/ || { echo "Contrôler la route interne et le site GLPI sur 8080.";exit 1; }
fi
mkdir -p "$HOME/sio1-support-ch01"/{tp1,tp2,tp3,renforcement}
echo "Dossiers de preuves disponibles dans ~/sio1-support-ch01. Vérifier manuellement la page de connexion."
