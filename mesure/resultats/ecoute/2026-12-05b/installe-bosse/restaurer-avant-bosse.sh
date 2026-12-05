#!/bin/bash
# Retire les coupe-bosse de piece du 05/12/2026 (G 54 Hz -8, D 44 Hz -6 et 55 Hz -4) et recharge la config active.
cd ~/camilladsp/configs || exit 1
for f in camilladsp-qobuz.yml camilladsp-fichiers.yml camilladsp.yml camilladsp-bluetooth.yml camilladsp-cd.yml camilladsp-vinyle.yml camilladsp-qobuz.yml.avant-tube camilladsp-fichiers.yml.avant-tube camilladsp-bluetooth.yml.avant-tube; do
    cp -p "$f.avant-bosse-2026-12-05" "$f" && echo "restaure $f"
done
~/audio-power/venv/bin/python3 -c "from camilladsp import CamillaClient;c=CamillaClient('127.0.0.1',1234);c.connect();c.general.reload();print('recharge',c.config.file_path())"
