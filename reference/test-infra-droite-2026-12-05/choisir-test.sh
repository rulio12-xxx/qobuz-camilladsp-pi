#!/bin/bash
# A/B Qobuz des versions de test du 05/12/2026 (la reference reglage-2026-12-05 reste intacte).
#   test      : reference + renfort infra droite +8 dB sous 46 Hz (tag test-infra-droite-2026-12-05)
#   petoin    : a la Petoin, sans renfort infra, passe-haut 41 Hz G / 34 Hz D (tag test-petoin-2026-12-05)
#   phase     : reglage de reference + FIR de phase leger 35 % (tag test-phase-leger-2026-12-05, latence 186 ms)
#   fort      : reglage de reference + FIR de phase 70 % (tag test-phase-2026-12-05, latence 186 ms)
#   reference : reglage de reference du 05/12 (tag reglage-2026-12-05), sans FIR
# Sans argument : affiche la version active. Recharge CamillaDSP si Qobuz est la source active.
cd /home/rulio12/camilladsp/configs || exit 1
if [ -z "$1" ]; then
  for v in test-infra-droite test-petoin test-phase-leger test-phase reference; do cmp -s camilladsp-qobuz.yml camilladsp-qobuz-$v.yml && echo "Qobuz : version $v"; done; exit 0
fi
case "$1" in test) v=test-infra-droite;; petoin) v=test-petoin;; phase|leger) v=test-phase-leger;; fort) v=test-phase;; reference) v=reference;; *) echo "Usage : $0 test|petoin|phase|fort|reference"; exit 1;; esac
cp camilladsp-qobuz-$v.yml camilladsp-qobuz.yml || exit 1
/home/rulio12/audio-power/venv/bin/python3 - <<PY
from camilladsp import CamillaClient
try:
    c=CamillaClient('127.0.0.1',1234); c.connect()
    if c.config.file_path().endswith('camilladsp-qobuz.yml'):
        c.general.reload(); print('recharge Qobuz')
    else: print('Qobuz pas actif : pris en compte au prochain passage sur Qobuz')
except Exception as e: print('CamillaDSP en veille : pris en compte au reveil')
PY
echo "Qobuz : version $1 active."
