#!/bin/bash
# Annule le renforcement du loudness du 06/12/2026 (retour a +1 dB de grave par 4 dB, max +4 dB).
cp -p /home/rulio12/loudness/loudness.py.avant-loudness-fort-2026-12-06 /home/rulio12/loudness/loudness.py && echo "restaure loudness.py"
kill $(pgrep -f "^/home/rulio12/audio-power/venv/bin/python /home/rulio12/loudness/loudness.py") && echo "service relance (systemd)"
