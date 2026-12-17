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
 if response=$(curl --noproxy '*' -sS --connect-timeout 8 --max-time 120 -o /dev/null -w '%{http_code}' http://192.168.50.10:8080/); then
  case "$response" in
   200) echo "HTTP 200 sur le port 8080. Vérifie le titre et la page GLPI dans le navigateur.";;
   301|302|303|307|308) echo "Redirection HTTP $response. Vérifie la destination et le titre de la page GLPI dans le navigateur.";;
   *) echo "Réponse HTTP $response sur 8080. Relève le code et vérifie le portail avant de continuer."; exit 1;;
  esac
 else
  rc=$?
  case "$rc" in
   28) echo "[NON TESTÉ] Délai de réponse dépassé. Vérifie le portail depuis le navigateur, puis relance la préparation. Ce résultat seul ne prouve pas une panne.";;
   7) echo "[NON TESTÉ] Connexion impossible au port 8080. Vérifie le trajet et le service avec le formateur.";;
   *) echo "[NON TESTÉ] Lecture du portail impossible (curl $rc). Conserve le diagnostic.";;
  esac
  exit 1
 fi
fi
mkdir -p "$HOME/sio1-support-ch01"/{tp1,tp2,tp3,renforcement}
echo "Dossiers de preuves disponibles dans ~/sio1-support-ch01."
