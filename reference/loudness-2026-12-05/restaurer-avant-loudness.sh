#!/bin/bash
# Annule le retour du loudness du 05/12/2026 (filtres hors chaine, bouton eteint, ancien service).
cd ~/camilladsp/configs || exit 1
for f in camilladsp-qobuz.yml camilladsp-qobuz-reference.yml camilladsp-qobuz-test-petoin.yml camilladsp-qobuz-test-phase.yml camilladsp-qobuz-test-phase-leger.yml camilladsp-fichiers.yml camilladsp.yml camilladsp-bluetooth.yml camilladsp-cd.yml camilladsp-vinyle.yml; do cp -p "$f.avant-loudness-2026-12-05" "$f" && echo "restaure $f"; done
rm -f ~/loudness/enabled; cp -p ~/loudness/loudness.py.avant-loudness-2026-12-05 ~/loudness/loudness.py; pkill -f loudness/loudness.py
~/audio-power/venv/bin/python3 -c "from camilladsp import CamillaClient;c=CamillaClient('127.0.0.1',1234);c.connect();c.general.reload();print('recharge',c.config.file_path())"
