#!/usr/bin/env bash
set -eu
if ((EUID==0)); then echo "Utilise un compte standard.";exit 2;fi
bin=$(command -v mailpit || true)
[[ -x "$bin" ]] || { echo "Mailpit absent. Consulter le prérequis Mailpit dans l’énoncé."; exit 1; }
echo "Récepteur temporaire local, sans relais. Arrêt avec Ctrl+C."
exec env -i HOME="$HOME" PATH=/usr/local/bin:/usr/bin:/bin "$bin" --listen 127.0.0.1:8025 --smtp 127.0.0.1:1025 --disable-version-check
