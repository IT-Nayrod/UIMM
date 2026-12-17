#!/usr/bin/env bash
# Ne met pas à niveau le serveur et ne touche ni à GLPI ni au réseau.
set -eu
[ "$#" -le 1 ] || exit 2
case "${1:---check}" in --check|--install) ;; *) echo "Usage : bash install.sh [--install]"; exit 2;; esac
missing=()
for cmd in python3 git curl ip; do
  if ! command -v "$cmd" >/dev/null; then
    case "$cmd" in ip) missing+=(iproute2);; *) missing+=("$cmd");; esac
  fi
done
if (("${#missing[@]}")); then
  echo "Paquets manquants : ${missing[*]}"
  if [[ "${1:-}" != --install ]]; then echo "Sur la VM Ubuntu uniquement : bash install.sh --install"; exit 1; fi
  sudo apt-get update
  sudo apt-get install --no-upgrade "${missing[@]}"
fi
echo "Outils de base présents. Ce contrôle ne réinstalle pas GLPI."
if command -v mariadb >/dev/null || command -v mysql >/dev/null; then echo "Client SQL présent."; else echo "Sur le serveur, vérifier que le client MariaDB est installé. Il est inutile sur les postes."; fi
if ! command -v mailpit >/dev/null; then echo "TP3 ou renforcement : vérifier la préparation de Mailpit avec le formateur."; fi
