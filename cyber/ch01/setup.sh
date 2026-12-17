#!/usr/bin/env bash
set -euo pipefail
[[ "${1:-}" == "--lab" && $EUID -eq 0 ]] || { echo "Usage sur la VM du laboratoire : sudo bash setup.sh --lab"; exit 2; }
systemd-detect-virt --vm --quiet || { echo "VM requise"; exit 2; }
# Contrôler uniquement l'interface du laboratoire, quel que soit son nom.
lab_if=$(ip -4 -o addr show up | awk '$4 == "192.168.20.20/24" {sub(/@.*/, "", $2); print $2}')
if [[ -z "$lab_if" || "$lab_if" == *$'\n'* || "$lab_if" == lo ]]; then
  echo "Configurer 192.168.20.20/24 sur une seule interface active du réseau SRC-IT."
  exit 2
fi
default_routes=$(ip -4 route show table all default dev "$lab_if")
if [[ -n "$default_routes" ]]; then
  echo "Vérifier la configuration de $lab_if : aucune passerelle par défaut sur SRC-IT."
  exit 2
fi
dir=/var/lib/src-ch01-demo
install -d -m 755 "$dir"
printf '%s\n' 'SRC-CH01 — page de test autorisée, aucune donnée réelle.' > "$dir/index.html"
chmod 644 "$dir/index.html"
if ! systemctl is-active --quiet src-ch01-demo.service; then
 systemd-run --unit=src-ch01-demo --property=DynamicUser=yes --property=NoNewPrivileges=yes --property=ProtectSystem=strict /usr/bin/python3 -m http.server 8080 --bind 192.168.20.20 --directory "$dir"
fi
for i in {1..10}; do if curl --noproxy '*' -fsS --max-time 2 http://192.168.20.20:8080/ | grep -q SRC-CH01; then echo "Service de test disponible"; exit 0; fi; sleep 1; done
echo "Service indisponible : journalctl -u src-ch01-demo.service"; exit 1
