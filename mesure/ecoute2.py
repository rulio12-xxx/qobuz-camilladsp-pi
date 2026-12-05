#!/usr/bin/env python3
"""Mesure dans la piece avec les deux micros du Scarlett en meme temps.
    python3 ecoute2.py <session> G|D [--volume-max -20]
Joue le sweep event_<cote>.wav (un seul canal) par MPD, enregistre les 2 entrees,
deconvolue avec une fenetre commune (1 s) et sauve resultats/ecoute/<session>/<cote>.npz
(ir1 = entree 1 Behringer, ir2 = entree 2 Dayton) + .json (config, volume, pics)."""
import sys, os, json, datetime, wave
import numpy as np
import event
OUT = os.path.join(event.HERE, "resultats", "ecoute")

def main(session, cote, vmax):
    snap = event.snapshot()
    if snap["volume"] > vmax:
        sys.exit(f"Volume {snap['volume']} dB > {vmax} dB")
    cfgc = event.controle_config(snap, cote, strict=False, accepter=True)
    path = f"/tmp/ecoute2_{session}_{cote}.wav"
    event.record(path, cote)
    with wave.open(path, "rb") as w:
        raw = w.readframes(w.getnframes())
    rec = np.frombuffer(raw, dtype="<i4").astype(np.float64).reshape(-1, 2) / 2147483648.0
    pics = [round(float(20 * np.log10(np.max(np.abs(rec[:, c])) + 1e-12)), 1) for c in (0, 1)]
    ir1, ir2 = event.deconv2(rec)
    os.makedirs(os.path.join(OUT, session), exist_ok=True)
    base = os.path.join(OUT, session, cote)
    np.savez_compressed(base + ".npz", ir1=ir1, ir2=ir2, fs=event.FS)
    json.dump({"session": session, "cote": cote, "date": datetime.datetime.now().isoformat(timespec="seconds"),
               "volume_db": snap["volume"], "gain_config_db": cfgc["gain_config_db"], "pics_dbfs": pics,
               "config": snap["config"]}, open(base + ".json", "w"))
    print(f"{cote} : pics entree 1 {pics[0]} dBFS, entree 2 {pics[1]} dBFS")

if __name__ == "__main__":
    a = sys.argv[1:]
    vmax = float(a[a.index("--volume-max") + 1]) if "--volume-max" in a else -20.0
    main(a[0], a[1], vmax)
