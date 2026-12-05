#!/usr/bin/env python3
"""Correction de phase du grave par FIR, methode « a la rePhase » (version de test).
Systeme a corriger, par voie : enceinte en champ proche (woofer + events, sessions du jour,
piece exclue) x filtres de la config CamillaDSP. Dans le grave, ce systeme est a phase
minimale : sa phase est reconstruite depuis le module. Le FIR est un passe-tout qui annule
une FRACTION de cette phase (douce sous 100 Hz, nulle sous 20 Hz) ; module inchange.
    python3 phase_fir.py <config.yml> <dossier_sortie> [--png f.png]"""
import sys, os, json, yaml
import numpy as np
import bande_passante as bp, event_analyse as ea, event
FS = 44100; NFFT = 1 << 17; TAPS = 16384
CHAMP = {"G": ("2026-12-05c", 0), "D": ("2026-12-05d", 1)}
K = (94 + 80) / 330 * 2
f = np.fft.rfftfreq(NFFT, 1 / FS)

FRACTION = float(os.environ.get("FRACTION", "0.6"))
def poids(fr):
    """fraction constante de la phase minimale annulee (une rampe en frequence ajouterait du retard)"""
    return np.full(len(fr), FRACTION)

def module_enceinte(session, cote):
    mes = event.charger_session(session)
    W, _ = ea.complexe(mes[ea.trouver(mes, "woofer", cote)[0]])
    E, _ = ea.complexe(mes[ea.trouver(mes, "event", cote)[0]])
    F = ea.FGRID; y = ea.lisser(ea.db(W + K * E), 12)
    ref = float(np.mean(y[(F >= 150) & (F <= 300)])); y = y - ref
    # au-dessus de 300 Hz : plat (filtrage passif inconnu, on n'y touche pas) ; sous 15 Hz : pente 24 dB/oct
    yy = np.interp(np.log(np.maximum(f, 1)), np.log(F), y)
    b = np.clip(np.log2(np.maximum(f, 1) / 200) / np.log2(2.5), 0, 1)   # fondu vers plat entre 200 et 500 Hz
    yy = yy * (1 - b)
    i15 = f < 15; y15 = np.interp(np.log(15), np.log(F), y)
    yy[i15] = y15 + 24 * np.log2(np.maximum(f[i15], 0.5) / 15)
    return 10 ** (yy / 20)

def phase_min(mag):
    m = np.concatenate([mag, mag[-2:0:-1]])
    c = np.fft.ifft(np.log(np.maximum(m, 1e-9))).real
    n = len(m); w = np.zeros(n); w[0] = 1; w[1:n // 2] = 2; w[n // 2] = 1
    return np.angle(np.exp(np.fft.fft(c * w)))[:len(mag)]

def retard_groupe(ph):
    return -np.gradient(np.unwrap(ph), 2 * np.pi * f) * 1000

def calcul(cfg):
    out = {}
    for cote, (ses, ch) in CHAMP.items():
        mag = module_enceinte(ses, cote) * np.abs(bp.chaine(cfg, ch, f))
        ph = np.unwrap(phase_min(mag))
        corr = -poids(f) * ph
        Hc = np.exp(1j * corr)
        h = np.fft.irfft(Hc, NFFT)
        h = np.roll(h, TAPS // 2)[:TAPS]
        win = np.ones(TAPS); nt = TAPS // 8
        win[:nt] = 0.5 * (1 - np.cos(np.pi * np.arange(nt) / nt)); win[-nt:] = win[:nt][::-1]
        h = (h * win).astype(np.float32)
        Hr = np.fft.rfft(h, NFFT) * np.exp(1j * 2 * np.pi * f * (TAPS // 2) / FS)  # sans la latence
        out[cote] = dict(fir=h, gd_avant=retard_groupe(ph), gd_apres=retard_groupe(ph + np.angle(Hr)),
                         mag_fir_db=20 * np.log10(np.abs(Hr) + 1e-12),
                         pre=float(np.sum(h[:TAPS // 2 - 441] ** 2) / np.sum(h ** 2)))
    return out

if __name__ == "__main__":
    a = sys.argv[1:]; cfg = yaml.safe_load(open(a[0])); dst = a[1]; os.makedirs(dst, exist_ok=True)
    res = calcul(cfg)
    info = {"taps": TAPS, "latence_ms": round(TAPS / 2 / FS * 1000, 1), "fraction": FRACTION}
    pts = [20, 25, 30, 40, 50, 60, 80, 100, 150, 200, 300]
    for c, r in res.items():
        r["fir"].tofile(os.path.join(dst, f"phase_{c}.raw"))
        g = lambda y: [round(float(y[np.argmin(abs(f - v))]), 1) for v in pts]
        info[c] = {"gd_avant_ms": dict(zip(pts, g(r["gd_avant"]))), "gd_apres_ms": dict(zip(pts, g(r["gd_apres"]))),
                   "ondulation_module_fir_db_20_20k": round(float(np.ptp(r["mag_fir_db"][(f > 20) & (f < 20000)])), 2),
                   "energie_pre_echo_pct": round(100 * r["pre"], 2)}
        print(c, "avant", g(r["gd_avant"])); print(c, "apres", g(r["gd_apres"]))
        print(c, "module FIR ondulation dB", info[c]["ondulation_module_fir_db_20_20k"], "pre-echo %", info[c]["energie_pre_echo_pct"])
    json.dump(info, open(os.path.join(dst, "phase_fir.json"), "w"), indent=1)
    if "--png" in a:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(9, 5), dpi=130)
        for c, col, nom in (("G", "#2e8b3a", "Gauche"), ("D", "#c8502a", "Droite")):
            m = (f >= 15) & (f <= 1000)
            ax.semilogx(f[m], res[c]["gd_avant"][m], color=col, ls="--", lw=1.2, label=f"{nom} avant")
            ax.semilogx(f[m], res[c]["gd_apres"][m], color=col, lw=2, label=f"{nom} avec FIR de phase")
        ax.set_ylim(-2, 60); ax.grid(alpha=.25, which="both"); ax.set_ylabel("retard de groupe (ms)")
        t = [15, 20, 30, 40, 50, 60, 80, 100, 150, 200, 300, 500, 1000]; ax.set_xticks(t); ax.set_xticklabels(t); ax.set_xlabel("Hz")
        ax.set_title(f"Retard de groupe du grave (enceinte + filtres), avant / après FIR (latence ajoutée {info['latence_ms']} ms)", fontsize=10)
        ax.legend(fontsize=8); fig.tight_layout(); fig.savefig(a[a.index("--png") + 1])
