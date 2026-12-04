#!/bin/bash
# Retire le renfort de la voie droite (04/12/2026) et recharge la config active.
cd ~/camilladsp/configs || exit 1
for f in camilladsp-qobuz.yml camilladsp-fichiers.yml camilladsp.yml camilladsp-qobuz.yml.avant-tube camilladsp-fichiers.yml.avant-tube; do
    cp -p "$f.avant-renfortR-2026-12-04" "$f" && echo "restaure $f"
done
~/audio-power/venv/bin/python3 -c "from camilladsp import CamillaClient;c=CamillaClient('127.0.0.1',1234);c.connect();c.general.reload();print('recharge',c.config.file_path())"
