# Origine

Copie de https://github.com/leolobato/qobuz-proxy (licence MIT, auteur leolobato),
version 1.7.8, commit 12f76a2 (24/11/2026). Importée telle quelle, puis modifiée
ici (dossier qobuz-proxy-hub) pour corriger les préchargements lents ou ratés sur la Pi.

Chaque correction fait l'objet d'un commit séparé, pour pouvoir la proposer
ensuite à l'auteur d'origine.

## Installation sur la Pi

- venv : `~/qobuz-proxy-hub-venv`, installé avec `pip install "./qobuz-proxy-hub[local]"`
  (l'extra `[local]` est nécessaire pour numpy/sounddevice/soundfile).
- Le service `qobuz-proxy` est inchangé : `~/qobuz-proxy-venv` est un lien vers
  `~/qobuz-proxy-hub-venv` (l'ancien venv est renommé `~/qobuz-proxy-venv-origine`),
  car modifier /etc/systemd demande le mot de passe sudo. Le drop-in
  `systemd/qobuz-proxy.service.d/hub-proxy.conf` est l'alternative propre si
  un jour on réinstalle avec sudo.
- ffmpeg doit être installé (lecture en flux) ; sinon retour automatique au
  téléchargement complet.
- Retour à l'ancienne version (pip 1.7.2) : `~/qobuz-proxy-hub-restaurer.sh`
  (supprime le lien, remet le nom d'origine, redémarre le service).
- Effet de bord : `~/dashboard/check-qobuz-update.sh` lit la version de notre proxy (1.7.8).

## Mesures 06/12/2026 (Pi en Wi-Fi, FLAC 16/44,1)

Avant : démarrage médian 6,1 s (59 lancements, max 42 s).
Après (3 morceaux réels) : 1re seconde décodée en 0,15 à 0,6 s ; nombre de
trames identique au décodage complet de l'ancienne version.
