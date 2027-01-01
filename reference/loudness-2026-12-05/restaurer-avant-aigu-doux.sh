#!/bin/bash
# Remet la part d'aigu du loudness a 3/4 du grave (etat du 06/12/2026).
cp -p /home/rulio12/loudness/loudness.py.avant-aigu-doux-2027-01-01 /home/rulio12/loudness/loudness.py && echo "restaure loudness.py"
kill $(systemctl show -p MainPID --value loudness) && echo "service relance (systemd)"
