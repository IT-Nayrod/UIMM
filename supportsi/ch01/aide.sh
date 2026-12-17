#!/usr/bin/env bash
# BTS SIO 1, support SI. Lancer sans sudo dans supportsi/ch01.
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
cd -- "$(dirname -- "$0")"
stop() { printf '%s\n' "$*" >&2; exit 1; }
(( EUID != 0 )) || stop 'Lance ce script sans sudo.'
machine() {
  local adresses
  adresses=$(ip -o -4 addr show)
  awk '{print $4}' <<< "$adresses" | grep -Fx "$1/24" >/dev/null ||
    stop "Vérifie la VM. Adresse LAN attendue : $1/24."
}
numero() {
  local n
  read -r -p "Numéro GLPI de $2 : " n
  [[ "$n" =~ ^[1-9][0-9]*$ ]] || stop 'Saisis un numéro entier positif.'
  options+=("--$1" "$n")
}
case "${1:-}" in
  agent)
    machine 192.168.50.51
    hostnamectl --static
    ip -br -4 addr
    ip -br link
    systemctl is-active glpi-agent || echo 'Contrôle le service avant tout envoi.'
    cible='http://192.168.50.10:8080/front/inventory.php'
    if sudo awk -F= -v cible="$cible" '
      /^[[:space:]]*server[[:space:]]*=/ { n++; gsub(/^[[:space:]]+|[[:space:]]+$/, "", $2); if(NF==2 && $2==cible) ok++ }
      END {exit !(n==1 && ok==1)}' /etc/glpi-agent/conf.d/local.cfg; then
      echo "Cible déclarée dans local.cfg : $cible"
    else
      stop 'Cible absente, différente ou ambiguë dans local.cfg. Ne force pas l’inventaire.'
    fi
    ;;
  config)
    machine 192.168.50.51
    chemin=${2:-"$HOME/uimm-sio-1/supportsi/tp2-incidents/glpi.env"}
    [[ -f "$chemin" && -r "$chemin" ]] || stop 'Configuration inaccessible. Vérifie le chemin local.'
    echo 'Fichier de configuration accessible. Aucun jeton affiché, aucun ticket envoyé.'
    ;;
  boite)
    machine 192.168.50.50
    compte=${2:-etudiant}
    [[ "$compte" =~ ^[a-z_][a-z0-9_.-]*$ ]] || stop 'Nom de compte SSH invalide.'
    echo 'Client-Cyber | après connexion, ouvre http://127.0.0.1:8025 dans le navigateur. Ctrl+C pour fermer le tunnel.'
    exec ssh -o ExitOnForwardFailure=yes -N -L 127.0.0.1:8025:127.0.0.1:8025 "$compte@192.168.50.10"
    ;;
  tp1|tp2|tp3|renforcement)
    machine 192.168.50.10
    tp=$1
    shift
    options=("$tp")
    if [[ "${1:-}" == --details ]]; then options+=(--details); shift; fi
    if [[ "${1:-}" == --base && $# == 2 ]]; then options+=(--base "$2"); shift 2; fi
    (( $# == 0 )) || stop 'Options acceptées : [--details] [--base NOM]'
    case "$tp" in
      tp1|renforcement) numero poste 'la fiche de client2'; numero equipement 'la fiche du matériel réseau simulé par client3' ;;
    esac
    case "$tp" in
      tp1) numero imprimante 'l’imprimante' ;;
      tp2) numero incident 'l’incident'; numero article 'l’article' ;;
      tp3|renforcement) numero demande 'la demande' ;;
    esac
    exec bash check.sh "${options[@]}"
    ;;
  *) echo 'client2 : agent, config [fichier]. Client-Cyber : boite [compte]. Serveur-Cyber : tp1, tp2, tp3 ou renforcement [--details] [--base NOM].'; exit 2 ;;
esac
