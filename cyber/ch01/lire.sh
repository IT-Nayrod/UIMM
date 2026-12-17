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
exercice() {
  dossier sio1-cyber-ch01
  [[ "$(stat -c %a .)" == 700 ]] || stop 'Vérifie les droits du dossier privé.'
  fichier exigences.txt
  fichier rapport.txt
  fichier service.ini
}
case "$action" in
  netplan|services|ports|journal|reference|copie)
    (( $# == 1 )) || stop 'Une seule action attendue.'
    exec python3 -I "$(dirname -- "$0")/tp1.py" "$action"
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
    exercice
    if [[ "$action" == etat ]]; then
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
  *) echo 'Serveur-Cyber : netplan, services, ports, journal, reference, copie, politique [compte], avant, flux, protection. Renforcement sur fichiers : etat, sauvegarde, comparer.'; exit 2 ;;
esac
