#!/bin/bash
# Remet l'ancien bouton Kick de l'interface (06/12/2026) et Qobuz sur la reference.
cp -p /home/rulio12/hub/audio-hub.py.avant-dpetoin-2026-12-06 /home/rulio12/hub/audio-hub.py && echo "restaure audio-hub.py"
kill $(systemctl show -p MainPID --value audio-hub) && echo "interface relancee (systemd)"
/home/rulio12/camilladsp/choisir-test.sh reference
