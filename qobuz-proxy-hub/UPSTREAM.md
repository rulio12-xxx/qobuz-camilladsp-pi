# Origine

Copie de https://github.com/leolobato/qobuz-proxy (licence MIT, auteur leolobato),
version 1.7.8, commit 12f76a2 (24/11/2026). Importée telle quelle, puis modifiée
ici (dossier qobuz-proxy-hub) pour corriger les préchargements lents ou ratés sur la Pi.

Chaque correction fait l'objet d'un commit séparé, pour pouvoir la proposer
ensuite à l'auteur d'origine.

## Installation sur la Pi

- venv : `~/qobuz-proxy-hub-venv`, installé avec `pip install "./qobuz-proxy-hub[local]"`
  (l'extra `[local]` est nécessaire pour numpy/sounddevice/soundfile).
- Le service `qobuz-proxy` utilise ce venv via le drop-in
  `systemd/qobuz-proxy.service.d/hub-proxy.conf` (même config `~/qobuz-proxy/config.yaml`).
- ffmpeg doit être installé (lecture en flux) ; sinon retour automatique au
  téléchargement complet.
- Retour à l'ancienne version (pip 1.7.2 dans `~/qobuz-proxy-venv`) :
  `~/qobuz-proxy-hub-restaurer.sh`.

## Mesures 06/12/2026 (Pi en Wi-Fi, FLAC 16/44,1)

Avant : démarrage médian 6,1 s (59 lancements, max 42 s).
Après (3 morceaux réels) : 1re seconde décodée en 0,15 à 0,6 s ; nombre de
trames identique au décodage complet de l'ancienne version.
