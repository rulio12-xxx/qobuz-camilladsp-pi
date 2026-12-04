#!/bin/bash
# Retire les corrections du 04/12 de bluetooth, cd et vinyle, et recharge la config active.
cd ~/camilladsp/configs || exit 1
for f in camilladsp-bluetooth.yml camilladsp-cd.yml camilladsp-vinyle.yml camilladsp-bluetooth.yml.avant-tube; do
    cp -p "$f.avant-memes-corrections-2026-12-04" "$f" && echo "restaure $f"
done
~/audio-power/venv/bin/python3 -c "from camilladsp import CamillaClient;c=CamillaClient('127.0.0.1',1234);c.connect();c.general.reload();print('recharge',c.config.file_path())"
