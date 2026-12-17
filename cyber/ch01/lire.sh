#!/usr/bin/env bash
# BTS SIO 1, cyber, chapitre 1. Lancer sans sudo dans cyber/ch01.
# Les lectures système demandent sudo individuellement. Aucun changement de service.
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C
umask 077
stop() { printf '%s\n' "$*" >&2; exit 1; }
(( EUID != 0 )) || stop 'Utilise ton compte de TP, sans sudo.'
action=${1:-aide}
dossier() {
  local d="$HOME/$1"
  [[ -d "$d" && -O "$d" && ! -L "$d" ]] || stop "Dossier de travail à vérifier : $d"
  cd -- "$d"
}
fichier() {
  [[ -f "$1" && -O "$1" && ! -L "$1" ]] || stop "Fichier de travail à vérifier : $1"
}
ecart() {
  diff -u -- "$1" "$2" || [[ $? == 1 ]] || stop 'Comparaison impossible.'
}
isole() {
  local liens v route
  liens=$(ip -o link show up)
  if awk -F': ' '$2!="lo" && $2!="" {x=1} END{exit !x}' <<< "$liens"; then
    stop 'Cartes actives. Vérifie le clone isolé dans VirtualBox.'
  fi
  for v in -4 -6; do
    route=$(ip "$v" route show default)
    [[ -z "$route" ]] || stop 'Route par défaut présente. Vérifie le clone.'
  done
  dossier sio1-cyber-ch01
  fichier rapport.txt
  fichier service.ini
}
case "$action" in
  netplan)
    echo 'Serveur-Cyber | paramètres réseau enregistrés'
    sudo grep -nHE '^[[:space:]]*(dhcp4:|addresses:|routes:|via:|gateway4:)|^[[:space:]]*-[[:space:]]+192\.168\.50\.' /etc/netplan/*.yaml
    ;;
  services)
    echo 'Serveur-Cyber | états des services et démarrage de Nginx'
    for service in nginx mariadb fail2ban; do
      printf '%s : ' "$service"
      systemctl is-active "$service" || true
    done
    systemctl is-enabled nginx || true
    systemctl list-units --all --type=service 'php*-fpm.service' --no-pager
    echo 'Écoutes TCP et sockets locaux de la base'
    sudo ss -lntp
    sockets=$(sudo ss -lxnp)
    grep -Ei 'mysql|maria' <<< "$sockets" || echo 'Aucun socket correspondant identifié.'
    echo 'Dernières traces Nginx, espace disque et mises à jour selon le cache local'
    sudo journalctl -u nginx -b -n 10 --no-pager
    df -h /
    apt list --upgradable
    ;;
  reference|copie)
    dossier sio1-cyber-tp1
    fichier etat.txt
    if [[ "$action" == reference && ! -e etat.sha256 && ! -L etat.sha256 ]]; then
      (set -C; sha256sum etat.txt > etat.sha256)
      echo 'Référence créée.'
    fi
    fichier etat.sha256
    empreinte=$(<etat.sha256)
    [[ "$empreinte" =~ ^[[:xdigit:]]{64}[[:space:]][[:space:]]etat\.txt$ ]] || stop 'Vérifie le format de la référence.'
    sha256sum -c etat.sha256 || stop 'Écart sur le relevé. Conserve la référence.'
    if [[ "$action" == copie ]]; then
      copie=$(mktemp ./copie.XXXXXX)
      cp -- etat.txt "$copie"
      echo 'Avant modification de la copie'
      sha256sum etat.txt "$copie"
      printf '%s\n' 'Essai de modification' >> "$copie"
      echo 'Après modification de la copie'
      sha256sum etat.txt "$copie"
      ecart etat.txt "$copie"
      sha256sum -c etat.sha256
    fi
    ;;
  politique)
    utilisateur=${2:-etudiant}
    [[ "$utilisateur" =~ ^[a-z_][a-z0-9_.-]*$ ]] || stop 'Nom de compte local invalide.'
    for compte in "$utilisateur" admin root; do
      echo "Serveur-Cyber | $compte depuis Client-Cyber"
      sudo sshd -T -C "user=$compte,host=client-cyber,addr=192.168.50.50,laddr=192.168.50.10,lport=22" |
        grep -E '^(permitrootlogin|passwordauthentication|kbdinteractiveauthentication|pubkeyauthentication|authenticationmethods|authorizedkeysfile|denyusers|allowusers|denygroups|allowgroups) '
    done
    if sudo test -d /etc/ssh/authorized_keys; then
      sudo ls -ld /etc/ssh/authorized_keys
      sudo ls -l /etc/ssh/authorized_keys/
    else
      echo 'Répertoire central absent. Relève les chemins AuthorizedKeysFile effectifs.'
    fi
    ;;
  avant)
    dossier sio1-cyber-tp2
    fichier habilitations.csv
    if [[ ! -e habilitations.avant && ! -L habilitations.avant ]]; then
      (set -C; cat habilitations.csv > habilitations.avant)
    fi
    fichier habilitations.avant
    echo 'État initial conservé dans habilitations.avant.'
    ;;
  flux)
    date -Is
    sudo ss -lntp
    sudo ufw status verbose
    sudo ufw status numbered
    sudo nginx -t
    ;;
  protection)
    systemctl is-active fail2ban
    sudo fail2ban-client status sshd
    for cle in maxretry findtime bantime; do
      printf '%s : ' "$cle"
      sudo fail2ban-client get sshd "$cle"
    done
    sudo journalctl -u fail2ban -b -n 25 --no-pager
    ;;
  etat|sauvegarde|comparer)
    isole
    if [[ "$action" == etat ]]; then
      fichier exigences.txt
      cat exigences.txt
      stat -c '%U %G %a %n' . rapport.txt service.ini
      cat service.ini
      sha256sum rapport.txt service.ini
    elif [[ "$action" == sauvegarde ]]; then
      mkdir -m 700 -- avant || stop 'Impossible de créer avant. Conserve toute sauvegarde existante.'
      cp -p -- rapport.txt service.ini avant/
      echo "Sauvegarde dans $PWD/avant"
    else
      [[ -d avant && ! -L avant && -O avant ]] || stop 'Vérifie le dossier avant.'
      fichier avant/rapport.txt
      fichier avant/service.ini
      stat -c '%U %G %a %n' avant/rapport.txt rapport.txt
      sha256sum avant/rapport.txt rapport.txt
      ecart avant/service.ini service.ini
    fi
    ;;
  *) echo 'Serveur-Cyber : netplan, services, reference, copie, politique [compte], avant, flux, protection. Clone isolé : etat, sauvegarde, comparer.'; exit 2 ;;
esac
