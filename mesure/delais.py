#!/usr/bin/env python3
"""Ecart d'arrivee gauche/droite aux deux micros, en un seul enregistrement :
ir2_test.wav joue le sweep G puis le sweep D exactement 1 s plus tard (meme horloge).
    python3 delais.py <session>   -> resultats/ecoute/<session>/delais.json"""
import sys, os, json, wave
import numpy as np
sys_argv = sys.argv[:]; sys.argv = sys.argv[:1]
import ir2
FS = ir2.FS
def arrivee(ir):
    n = 1 << 17; X = np.fft.rfft(ir, n); f = np.fft.rfftfreq(n, 1 / FS)
    X[(f < 1000) | (f > 8000)] = 0; h = np.abs(np.fft.irfft(X, n))[:len(ir)]
    pk = int(np.argmax(h)); return float(np.where(h > 0.2 * h[pk])[0][0]) / FS
def main(session):
    path = f"/tmp/delais_{session}.wav"; ir2.record(path)
    with wave.open(path, "rb") as w: raw = w.readframes(w.getnframes())
    rec = np.frombuffer(raw, dtype="<i4").astype(np.float64).reshape(-1, 2) / 2147483648.0
    s = ir2.sweep(); res = {}
    for m in (0, 1):
        x = rec[:, m]; n = 1 << (len(x) + len(s) - 1).bit_length()
        X = np.fft.rfft(s, n); Y = np.fft.rfft(x, n); fr = np.fft.rfftfreq(n, 1 / FS)
        inv = np.conj(X) / (np.abs(X) ** 2 + 1e-3 * np.max(np.abs(X) ** 2)); inv[(fr < 18) | (fr > 20500)] = 0
        ir = np.fft.irfft(Y * inv, n)
        a0 = int(ir2.WARMUP_S * FS)
        zl = ir[a0:a0 + int(0.8 * FS)]; tl = arrivee(zl)
        b0 = a0 + int(ir2.OFFSET_D * FS); zr = ir[b0:b0 + int(0.8 * FS)]; tr = arrivee(zr)
        d = (tr - tl) * 1000
        res[f"micro{m + 1}"] = {"droite_moins_gauche_ms": round(d, 3), "cm": round(d * 34.3, 1)}
        print(f"micro {m + 1} : la droite arrive {d:+.2f} ms apres la gauche ({d * 34.3:+.0f} cm)")
    os.makedirs(f"resultats/ecoute/{session}", exist_ok=True)
    json.dump(res, open(f"resultats/ecoute/{session}/delais.json", "w"), indent=1)
if __name__ == "__main__":
    main(sys_argv[1])
