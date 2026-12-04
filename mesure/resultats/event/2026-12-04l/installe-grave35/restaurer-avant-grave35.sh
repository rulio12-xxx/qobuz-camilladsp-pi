#!/bin/bash
# Revient a grave_shelf 100 Hz +2,5 dB (avant la retouche du 04/12 14h35) et recharge la config active.
cd ~/camilladsp/configs || exit 1
for f in camilladsp-qobuz.yml camilladsp-fichiers.yml camilladsp.yml camilladsp-qobuz.yml.avant-tube camilladsp-fichiers.yml.avant-tube; do
    cp -p "$f.avant-grave35-2026-12-04" "$f" && echo "restaure $f"
done
~/audio-power/venv/bin/python3 -c "from camilladsp import CamillaClient;c=CamillaClient('127.0.0.1',1234);c.connect();c.general.reload();print('recharge',c.config.file_path())"
