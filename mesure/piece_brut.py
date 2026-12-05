#!/usr/bin/env python3
"""Reponse brute a la place d'ecoute (filtres de la config retires) + reflexions (ETC)."""
import json, sys
import numpy as np
sys.argv = sys.argv[:1]
import ir2
FS = 44100
lab = "k0_origine"
d = json.load(open(f"resultats/ir/{lab}.json")); z = np.load(f"resultats/ir/{lab}.npz")
cfg = d["config"]
flat = json.loads(json.dumps(cfg)); flat["pipeline"] = []
raw = ir2.apply_change({"L": z["L"], "R": z["R"]}, cfg, flat)
np.savez("/tmp/claude-1000/-home-rulio12/c81400e7-f77c-5631-afb2-82a90fe6622d/scratchpad/brut.npz", **raw)
for ch in "LR":
    x = raw[ch]; nf = 1 << 18
    X = np.fft.rfft(x, nf); f = np.fft.rfftfreq(nf, 1 / FS)
    m = 20 * np.log10(np.abs(X) + 1e-12)
    # lissage 1/24 oct
    def sm(fc): 
        b = (f > fc * 2 ** (-1 / 48)) & (f < fc * 2 ** (1 / 48)); return 10 * np.log10(np.mean(10 ** (m[b] / 10)))
    fs = np.arange(20, 301, 1.0)
    y = np.array([sm(v) for v in fs]); y -= np.mean(y[(fs > 100) & (fs < 300)])
    pk = [(int(fs[i]), round(y[i], 1)) for i in range(1, len(y) - 1) if y[i] > y[i-1] and y[i] >= y[i+1] and y[i] > np.mean(y[max(0,i-8):i+8]) + 2]
    dp = [(int(fs[i]), round(y[i], 1)) for i in range(1, len(y) - 1) if y[i] < y[i-1] and y[i] <= y[i+1] and y[i] < np.mean(y[max(0,i-8):i+8]) - 3]
    print(ch, "pics", pk); print(ch, "creux", dp)
    # ETC : reflexions apres le direct
    e = np.abs(x); i0 = int(np.argmax(e))
    env = np.convolve(e ** 2, np.ones(15) / 15, "same"); env = 10 * np.log10(env / env[i0] + 1e-12)
    refl = []
    for i in range(i0 + 20, i0 + int(0.03 * FS)):
        if env[i] > -22 and env[i] == env[i-25:i+25].max():
            refl.append((round((i - i0) / FS * 1000, 2), round((i - i0) / FS * 343 * 100), round(env[i], 1)))
    print(ch, "reflexions (ms, cm de chemin en plus, dB)", refl)
