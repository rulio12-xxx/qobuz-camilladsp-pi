#!/bin/bash
# Annule le 05/12/2026 : poches +3 dB (G 68 Hz, D 62 Hz), renfort grave droite (lowshelf 100 Hz +3) et remet creux_L_78.
cd ~/camilladsp/configs || exit 1
for f in camilladsp-qobuz.yml camilladsp-fichiers.yml camilladsp.yml camilladsp-bluetooth.yml camilladsp-cd.yml camilladsp-vinyle.yml camilladsp-qobuz.yml.avant-tube camilladsp-fichiers.yml.avant-tube camilladsp-bluetooth.yml.avant-tube; do
    cp -p "$f.avant-poche-2026-12-05" "$f" && echo "restaure $f"
done
~/audio-power/venv/bin/python3 -c "from camilladsp import CamillaClient;c=CamillaClient('127.0.0.1',1234);c.connect();c.general.reload();print('recharge',c.config.file_path())"
