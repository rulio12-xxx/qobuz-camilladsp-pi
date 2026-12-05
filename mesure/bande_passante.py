#!/usr/bin/env python3
"""Coupure basse -3/-6 dB de chaque enceinte avec les corrections installees :
somme champ proche woofer + 2 events (phase mesuree) x filtres de la config CamillaDSP,
reference = moyenne 60-150 Hz. Graphique PNG en option.
    python3 bande_passante.py [config.yml] [--png chemin]"""
import sys, math, yaml
import numpy as np
import event, event_analyse as ea
FS = 44100
CFG = "/home/rulio12/camilladsp/configs/camilladsp-qobuz.yml"
MESURES = [("Gauche avant (04/12)", "2026-12-04e", "G", 0), ("Gauche (events 75 mm + flare)", "2026-12-05c", "G", 0), ("Droite (events 125 mm, sans flare)", "2026-12-05b", "D", 1), ("Droite (events 125 mm + flare)", "2026-12-05d", "D", 1)]
K = (94 + 80) / 330 * 2

def biquad(f, b, a):
    z = np.exp(-1j * 2 * np.pi * f / FS)
    return (b[0] + b[1] * z + b[2] * z ** 2) / (a[0] + a[1] * z + a[2] * z ** 2)

def rbj(f, typ, fc, gain=0.0, q=0.707):
    A = 10 ** (gain / 40); w0 = 2 * np.pi * fc / FS; cw, sw = math.cos(w0), math.sin(w0); al = sw / (2 * q)
    if typ == "Peaking":
        b = [1 + al * A, -2 * cw, 1 - al * A]; a = [1 + al / A, -2 * cw, 1 - al / A]
    elif typ == "Lowshelf":
        s = 2 * math.sqrt(A) * al
        b = [A * ((A + 1) - (A - 1) * cw + s), 2 * A * ((A - 1) - (A + 1) * cw), A * ((A + 1) - (A - 1) * cw - s)]
        a = [(A + 1) + (A - 1) * cw + s, -2 * ((A - 1) + (A + 1) * cw), (A + 1) + (A - 1) * cw - s]
    elif typ == "Highpass":
        b = [(1 + cw) / 2, -(1 + cw), (1 + cw) / 2]; a = [1 + al, -2 * cw, 1 - al]
    else:
        raise ValueError(typ)
    return biquad(f, b, a)

def chaine(cfg, ch, f):
    h = np.ones(len(f), complex)
    for st in cfg["pipeline"]:
        if st.get("type") != "Filter" or ch not in st.get("channels", []) or st.get("bypassed"):
            continue
        for n in st["names"]:
            flt = cfg["filters"][n]; p = flt["parameters"]
            if flt["type"] == "Gain":
                continue                      # niveau fixe : sans effet sur la forme
            if flt["type"] == "Biquad":
                h *= rbj(f, p["type"], p["freq"], p.get("gain", 0.0), p.get("q", 0.707))
            elif flt["type"] == "BiquadCombo" and p["type"] == "ButterworthHighpass":
                o = p["order"]
                for kq in range(o // 2):
                    h *= rbj(f, "Highpass", p["freq"], q=1 / (2 * math.sin((2 * kq + 1) * math.pi / (2 * o))))
            elif flt["type"] in ("Delay",):
                continue
            else:
                raise ValueError(f"filtre non gere : {n} {flt['type']}")
    return h

def courbe(session, cote, ch, cfg):
    mes = event.charger_session(session)
    W, _ = ea.complexe(mes[ea.trouver(mes, "woofer", cote)[0]])
    E, _ = ea.complexe(mes[ea.trouver(mes, "event", cote)[0]])
    F = ea.FGRID
    S = W + K * E
    out = {}
    for nom, H in (("brut", S), ("corrige", S * chaine(cfg, ch, F) if cfg else S)):
        y = ea.lisser(ea.db(H), 24)
        y = y - float(np.mean(y[(F >= 60) & (F <= 150)]))
        out[nom] = y
    return F, out

def coupure(F, y, n):
    """premiere frequence (en montant depuis 10 Hz) ou la reponse atteint -n dB :
    les creux etroits plus haut dans la bande (45-50 Hz) ne comptent pas."""
    m = (F > 10) & (F < 60) & (y >= -n)
    return round(float(F[m][0]), 1) if m.any() else None

if __name__ == "__main__":
    a = sys.argv[1:]
    png = a[a.index("--png") + 1] if "--png" in a else None
    cfgp = next((x for x in a if x.endswith(".yml")), CFG)
    cfg = yaml.safe_load(open(cfgp))
    res = {}
    for nom, ses, cote, ch in MESURES:
        F, c = courbe(ses, cote, ch, cfg); res[nom] = (F, c)
        print(f"{nom:24} brut -3/-6 dB : {coupure(F, c['brut'], 3)} / {coupure(F, c['brut'], 6)} Hz   "
              f"corrige : {coupure(F, c['corrige'], 3)} / {coupure(F, c['corrige'], 6)} Hz")
    if png:
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(9, 5), dpi=130)
        col = {"Gauche avant (04/12)": "#1f6fb4", "Gauche (events 75 mm + flare)": "#2e8b3a", "Droite (events 125 mm, sans flare)": "#e8a58c", "Droite (events 125 mm + flare)": "#c8502a"}
        for nom, (F, c) in res.items():
            m = (F >= 15) & (F <= 200)
            ax.semilogx(F[m], c["corrige"][m], color=col[nom], lw=2,
                        label=f"{nom}, corrigee : -3 dB {coupure(F, c['corrige'], 3)} Hz, -6 dB {coupure(F, c['corrige'], 6)} Hz")
            if "--brut" in a:
                ax.semilogx(F[m], c["brut"][m], color=col[nom], lw=1, ls="--", alpha=.6, label=f"{nom}, sans correction")
        for n in (3, 6):
            ax.axhline(-n, color="#777", lw=.8, ls=":"); ax.text(15.5, -n + .3, f"-{n} dB", color="#555", fontsize=8)
        ax.set_xlim(15, 200); ax.set_ylim(-24, 9)
        ax.set_xticks([15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200]); ax.set_xticklabels([15, 20, 25, 30, 40, 50, 60, 80, 100, 150, 200])
        ax.set_xlabel("Hz"); ax.set_ylabel("dB (0 = moyenne 60-150 Hz)"); ax.grid(alpha=.25, which="both")
        ax.set_title("Grave en champ proche (woofer + events), corrections Qobuz actuelles")
        ax.legend(fontsize=8, loc="lower right"); fig.tight_layout(); fig.savefig(png)
