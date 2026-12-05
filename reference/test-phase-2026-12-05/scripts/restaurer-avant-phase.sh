#!/bin/bash
# Retour au reglage de reference du 05/12/2026 (sans FIR de phase) pour Qobuz.
cp -p /home/rulio12/camilladsp/configs/camilladsp-qobuz.yml.avant-phase-2026-12-05 /home/rulio12/camilladsp/configs/camilladsp-qobuz.yml && echo "restaure camilladsp-qobuz.yml"
/home/rulio12/audio-power/venv/bin/python3 -c "from camilladsp import CamillaClient;c=CamillaClient('127.0.0.1',1234);c.connect();c.general.reload();print('recharge',c.config.file_path())" 2>/dev/null || echo "CamillaDSP en veille : pris en compte au reveil"
