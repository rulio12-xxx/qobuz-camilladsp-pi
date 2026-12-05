#!/usr/bin/env python3
"""Compare l'enceinte droite apres changement d'events (2026-12-05) avec la droite
du 04/12 (04m) et la gauche (04e). Meme methode pour les trois : somme woofer + 2 events
(phase mesuree, event mis a l'echelle d_event+2R / d_membrane), rapportee au woofer 150-200 Hz."""
import math, sys, json
import numpy as np
import event, event_analyse as ea

SESSIONS = [("Droite 05/12 (evts 125 mm + flare)", "2026-12-05d", "D"),
            ("Gauche 05/12 (evts 75 mm + flare)", "2026-12-05c", "G"),
            ("Droite 05/12 (evts 125 mm)", "2026-12-05b", "D"),
            ("Gauche 04/12 (04e)", "2026-12-04e", "G"),
            ("Droite 04/12 (04m)", "2026-12-04m", "D"),
            ("Droite 05/12 (evts 75 mm)", "2026-12-05", "D")]
K = (94 + 80) / 330 * 2          # 2 events, un seul mesure
FREQS = [20, 25, 30, 35, 40, 45, 50, 55, 60, 80]

def un(session, cote):
    mes = event.charger_session(session)
    W, _ = ea.complexe(mes[ea.trouver(mes, "woofer", cote)[0]])
    E, _ = ea.complexe(mes[[n for n in ea.trouver(mes, "event", cote)][0]])
    F = ea.FGRID
    yW = ea.lisser(ea.db(W), 48); z = (F > 12) & (F < 120)
    fb = ea.extremum_affine(F[z], yW[z], ea.creux_principal(yW[z]))[0]
    yE = ea.lisser(ea.db(E), 48); ze = (F > 12) & (F < 150)
    ip = int(np.argmax(np.where(ze, yE, -1e9))); fpk, lpk = ea.extremum_affine(F, yE, ip)
    zm = (F > 185) & (F < 230); im = int(np.argmax(np.where(zm, yE, -1e9)))
    S = W + K * E
    yS = ea.lisser(ea.db(S), 24)
    ref = float(np.mean(ea.lisser(ea.db(W), 24)[(F > 150) & (F < 200)]))
    at = lambda f: round(float(yS[np.argmin(abs(F - f))] - ref), 1)
    band = (F >= 25) & (F <= 80)
    return dict(fb_creux_woofer_hz=round(fb, 1), pic_event_hz=round(fpk, 1),
                mode_hz=round(float(F[im])), mode_vs_pic_accord_db=round(float(yE[im] - lpk), 1),
                somme_db={f: at(f) for f in FREQS},
                moyenne_25_80_db=round(float(np.mean(yS[band] - ref)), 1),
                moyenne_25_45_db=round(float(np.mean(yS[(F >= 25) & (F <= 45)] - ref)), 1),
                moyenne_30_60_db=round(float(np.mean(yS[(F >= 30) & (F <= 60)] - ref)), 1))

res = {nom: un(s, c) for nom, s, c in SESSIONS}
json.dump(res, open(sys.argv[1], "w"), indent=1, ensure_ascii=False) if len(sys.argv) > 1 else None
for nom, r in res.items():
    print(nom, json.dumps(r, ensure_ascii=False))
