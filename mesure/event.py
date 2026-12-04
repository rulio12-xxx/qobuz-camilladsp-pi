#!/usr/bin/env python3
"""Mesure de l'event bass-reflex en champ proche, directement sur le Pi (sans REW).

    python3 event.py gen                                  # cree ~/musique/event_G.wav et event_D.wav (une fois)
    python3 event.py mesure <session> <nom>               # joue + enregistre + deconvolue + sauvegarde
    python3 event.py mesure2 <session> G [--woofer-entree 2]  # woofer + event en meme temps (2 micros)
    python3 event.py analyse <session> [options cotes] [--spl V:SPL]  # analyse + notes /10
    python3 event.py calib <session> --niveau 94          # calibreur micro (94 ou 114 dB, 1 kHz)
    python3 event.py rose G                               # bruit rose pour calibrer le sonometre (--spl)
    python3 event.py rose G --mesure <session>            # idem, niveau mesure par le micro calibre
    python3 event.py liste <session>                      # mesures deja faites
    python3 event.py niveaux <session> "event G" -40 -34 -28 -22 -16   # paliers croissants
    python3 event.py selftest                             # test complet sur une enceinte simulee

<nom> : "woofer G", "woofer G2", "event G", "event G2", "event G b", "bruit G",
idem avec D. G = canal gauche (0), D = canal droit (1). Mettre le nom entre
guillemets. "bruit" enregistre sans jouer de son (bruit de fond, meme traitement).

Options d'analyse (voir event_analyse.py --help) :
    --d-membrane 330 --d-event 100 --l-event 250 --n-event 1 --vb 180 --vd-litres 8

Signal : un sweep log 10 Hz-20 kHz de 16 s, sur un seul canal, apres 7,5 s de
silence (reveil de la chaine), joue par MPD comme ir2.py, micro sur l'entree 1
du Scarlett. Le volume CamillaDSP est verifie avant chaque mesure (-40 dB max
par defaut, option --volume-max).

Paliers de niveau : sweep 20 Hz-20 kHz (moins d'excursion sous l'accord), un
palier par volume, du plus bas au plus haut. A chaque palier : compression du
grave par rapport au premier palier (niveau normalise par le volume), H2 et H3
(harmoniques separees par la methode de Farina), pic du micro. Arret automatique
au premier signe de limite (compression > 3 dB, H3 > 10 %, micro > -3 dBFS),
plafond -10 dB par defaut, confirmation "oui" avant de lancer, volume remis a la
fin meme sur Ctrl-C. A faire en journee.

Phase : MPD ne demarre pas avec une latence fixe, donc deux mesures separees
n'ont pas de repere de temps commun. Woofer et event en champ proche etant a
phase minimale dans le grave, l'analyse reconstruit leur phase a partir du
module (meme methode que VituixCAD), ce qui rend inutile la boucle de
reference de REW. Valide par le selftest.
"""
import datetime
import glob
import json
import math
import os
import re
import subprocess
import sys
import time

import numpy as np

from sweep_dsp import generate_log_sweep, write_wav, read_wav_mono

HERE = os.path.dirname(os.path.abspath(__file__))
FS = 44100
DEVICE = "hw:USB,0"
MIC_CHANNEL = 0
MUSIQUE = "/home/rulio12/musique"
VENV_PY = "/home/rulio12/audio-power/venv/bin/python3"
F1, F2 = 10.0, 20000.0
SWEEP_DUR = 16.0
WARMUP_S = 7.5
TAIL_S = 3.0
PRE_MS, WIN_MS, FADE_MS = 50, 1000, 150
VOLUME_MAX_DEFAUT = -40.0
# paliers de niveau : sweep qui commence a 20 Hz (moins d'excursion sous l'accord)
F1_FORT = 20.0
VOLUME_MAX_FORT = -10.0          # plafond par defaut des paliers (option --volume-max)
ARRET_COMPRESSION_DB = 3.0       # arret si le grave perd plus que ca par rapport au 1er palier
ARRET_H3_DB = -20.0              # arret si H3 > 10 % entre 20 et 150 Hz
MARGE_COMP_DB = 20.0             # compression comptee seulement 20 dB au-dessus du bruit
MARGE_BRUIT_DB = 10.0            # H2/H3 comptees seulement 10 dB au-dessus du bruit de fond
ARRET_PIC_DBFS = -3.0            # arret si le micro approche la saturation
OUT = os.path.join(HERE, "resultats", "event")
NOM_RE = re.compile(r"^(woofer|event|bruit)\s+([GD])(\s*\d*)(\s*[a-z]?)$", re.I)


def sweep(f1=F1):
    return generate_log_sweep(f1, F2, SWEEP_DUR, FS) * 0.7


def wav_path(cote, fort=False):
    return os.path.join(MUSIQUE, f"event_{cote}{'_fort' if fort else ''}.wav")


def gen():
    n = int((WARMUP_S + SWEEP_DUR + TAIL_S) * FS)
    for fort, f1 in ((False, F1), (True, F1_FORT)):
        s = sweep(f1)
        for cote, ch in (("G", 0), ("D", 1)):
            st = np.zeros((n, 2))
            a = int(WARMUP_S * FS)
            st[a:a + len(s), ch] = s
            write_wav(wav_path(cote, fort), st, FS, channels=2, sampwidth=3)
            print(f"OK : {wav_path(cote, fort)}, {n / FS:.1f} s")
    rose = bruit_rose()
    for cote, ch in (("G", 0), ("D", 1)):
        st = np.zeros((len(rose), 2))
        st[:, ch] = rose
        write_wav(rose_path(cote), st, FS, channels=2, sampwidth=3)
        print(f"OK : {rose_path(cote)}, {len(rose) / FS:.0f} s, bruit rose {ROSE_RMS_DBFS:g} dBFS RMS")
    subprocess.run(["mpc", "-q", "update", "--wait"])


# ---------------------------------------------------------------- calibration
ROSE_RMS_DBFS = -20.0            # norme cinema / home : bruit rose a -20 dBFS RMS
ROSE_DUREE_S = 60.0
VOLUME_MAX_ROSE = -20.0


def rose_path(cote):
    return os.path.join(MUSIQUE, f"bruit_rose_{cote}.wav")


def bruit_rose(seed=7):
    """Bruit rose 20 Hz-20 kHz (-3 dB/octave), RMS -20 dBFS, boucle sans raccord."""
    n = int(ROSE_DUREE_S * FS)
    rng = np.random.default_rng(seed)
    f = np.fft.rfftfreq(n, 1 / FS)
    amp = np.zeros_like(f)
    sel = (f >= 20) & (f <= 20000)
    amp[sel] = 1 / np.sqrt(f[sel])
    x = np.fft.irfft(amp * np.exp(2j * np.pi * rng.random(len(f))), n)
    x *= 10 ** (ROSE_RMS_DBFS / 20) / np.sqrt(np.mean(x ** 2))
    return np.clip(x, -0.99, 0.99)


def rose(cote, volume_max, session=None):
    """Joue le bruit rose en boucle sur une enceinte, pour lire le sonometre.
    Avec une session calibree (event.py calib), le micro mesure lui-meme le niveau
    a la place d'ecoute et l'enregistre pour l'analyse (remplace --spl)."""
    if session:
        return rose_mesure(cote, volume_max, session)
    if not os.path.exists(rose_path(cote)):
        sys.exit(f"{rose_path(cote)} absent : lancer d'abord  python3 event.py gen")
    v = snapshot()["volume"]
    if v > volume_max:
        sys.exit(f"Volume {v} dB > {volume_max} dB : baisser le volume (ou --volume-max).")
    mpc("clear"); mpc("add", os.path.basename(rose_path(cote))); mpc("repeat", "on"); mpc("play")
    gc = analyse_config(snapshot().get("config"), 0 if cote == "G" else 1, v)
    print(f"Bruit rose sur {cote} a {v} dB CamillaDSP ({ROSE_RMS_DBFS:g} dBFS RMS), "
          f"gain fixe de la config {gc['gain_config_db']:+.1f} dB.")
    for a_ in gc["alertes"]:
        print("ATTENTION : " + a_)
    print("Lire le sonometre a la place d'ecoute (ponderation C, lent), puis noter :")
    print(f"    --spl {v:g}:<niveau lu>:{gc['gain_config_db']:g}")
    try:
        input("Entree pour arreter... ")
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        mpc("stop"); mpc("repeat", "off")


# ---------------------------------------------------------------- calibreur micro
P_REF = 20e-6
CAL_FREQ = 1000.0
CAL_DUREE_S = 6.0


def calibration_path(session):
    return os.path.join(OUT, session, "calibration.json")


def lire_calibration(session, entree=None):
    """Calibration en cours ; avec entree (1 ou 2), celle de ce micro si elle existe."""
    p = calibration_path(session)
    if not os.path.exists(p):
        return None
    d = json.load(open(p))
    if entree is not None:
        return (d.get("entrees") or {}).get(str(entree))
    return d["actuelle"]


def calib_depuis_enregistrement(rec, niveau_db):
    """Pa par unite numerique, d'apres le son du calibreur (1 kHz, 94 ou 114 dB SPL)."""
    x = rec[int(1.0 * FS):]
    nf = len(x)
    X = np.fft.rfft(x * np.hanning(nf))
    f = np.fft.rfftfreq(nf, 1 / FS)
    f_pic = float(f[np.argmax(np.abs(X))])
    if abs(f_pic - CAL_FREQ) > 50:
        raise ValueError(f"son du calibreur a {f_pic:.0f} Hz au lieu de 1 kHz : micro bien enfonce ?")
    # RMS de la composante 1 kHz (filtre 900-1100 Hz par FFT)
    Y = np.fft.rfft(x)
    Y[(f < 900) | (f > 1100)] = 0
    y = np.fft.irfft(Y, nf)
    blocs = [np.sqrt(np.mean(b ** 2)) for b in np.array_split(y, 10)]
    ecart = 20 * np.log10(max(blocs) / min(blocs))
    if ecart > 0.5:
        raise ValueError(f"niveau instable ({ecart:.1f} dB) : calibreur mal tenu ?")
    r = float(np.sqrt(np.mean(y ** 2)))
    if 20 * np.log10(np.max(np.abs(x)) + 1e-12) > -1:
        raise ValueError("micro sature par le calibreur : baisser le gain du Scarlett")
    p_rms = P_REF * 10 ** (niveau_db / 20)
    return {"niveau_calibreur_db": niveau_db, "pa_par_unite": p_rms / r,
            "niveau_lu_dbfs": round(20 * np.log10(r), 2),
            "spl_a_0dbfs_rms": round(niveau_db - 20 * np.log10(r), 2), "frequence_hz": round(f_pic, 1)}


def calib(session, niveau_db, rec=None, entree=1):
    """Enregistre le calibreur pose sur le micro et memorise la calibration de la session.
    A refaire a chaque changement de gain du Scarlett."""
    if rec is None:
        path = f"/tmp/event_calib_{session}.wav"
        input(f"Calibreur sur le micro, reglé sur {niveau_db:g} dB, allume. Entree pour enregistrer {CAL_DUREE_S:g} s... ")
        subprocess.run(["arecord", "-D", DEVICE, "-f", "S32_LE", "-r", str(FS), "-c", "2",
                        "-d", str(int(CAL_DUREE_S)), path], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        rec, _ = read_wav_mono(path, channel=entree - 1)
    try:
        c = calib_depuis_enregistrement(rec, niveau_db)
    except ValueError as e:
        sys.exit(f"Calibration refusee : {e}")
    c["date"] = datetime.datetime.now().isoformat(timespec="seconds")
    os.makedirs(os.path.join(OUT, session), exist_ok=True)
    p = calibration_path(session)
    c["entree"] = entree
    old_ = json.load(open(p)) if os.path.exists(p) else {}
    hist = old_.get("historique", [])
    hist.append(c)
    entrees = old_.get("entrees", {})
    entrees[str(entree)] = c
    actuelle = c if entree - 1 == MIC_CHANNEL else old_.get("actuelle", c)
    json.dump({"actuelle": actuelle, "entrees": entrees, "historique": hist}, open(p, "w"), indent=1)
    print(f"Calibration {niveau_db:g} dB : lu {c['niveau_lu_dbfs']} dBFS, soit 0 dBFS RMS = {c['spl_a_0dbfs_rms']} dB SPL."
          " Valable tant que le gain du Scarlett ne bouge pas.")
    return c


def ponderation_c(f):
    f = np.maximum(f, 1e-3)
    rc = (12194 ** 2 * f ** 2) / ((f ** 2 + 20.6 ** 2) * (f ** 2 + 12194 ** 2))
    return rc / ((12194 ** 2 * 1000 ** 2) / ((1000 ** 2 + 20.6 ** 2) * (1000 ** 2 + 12194 ** 2)))


def spl_enregistrement(x, pa):
    """(dB SPL lineaire 20 Hz-20 kHz, dB SPL pondere C) d'un enregistrement calibre."""
    X = np.fft.rfft(x)
    f = np.fft.rfftfreq(len(x), 1 / FS)
    sel = (f >= 20) & (f <= 20000)
    p2 = np.abs(X) ** 2
    lin = np.sqrt(2 * np.sum(p2[sel])) / len(x) * pa
    c = np.sqrt(2 * np.sum(p2[sel] * ponderation_c(f[sel]) ** 2)) / len(x) * pa
    return 20 * np.log10(lin / P_REF), 20 * np.log10(c / P_REF)


def rose_mesure(cote, volume_max, session):
    c = lire_calibration(session)
    if c is None:
        sys.exit("Pas de calibration dans cette session : lancer d'abord  python3 event.py calib <session> --niveau 94")
    if not os.path.exists(rose_path(cote)):
        sys.exit(f"{rose_path(cote)} absent : lancer d'abord  python3 event.py gen")
    snap = snapshot()
    v = snap["volume"]
    if v > volume_max:
        sys.exit(f"Volume {v} dB > {volume_max} dB : baisser le volume (ou --volume-max).")
    controle_config({**snap, "volume": v}, cote, strict=True, accepter=False)
    input("Micro a la place d'ecoute, a hauteur d'oreille, pointe vers l'enceinte. Entree pour lancer... ")
    path = f"/tmp/event_rose_{session}.wav"
    mpc("clear"); mpc("add", os.path.basename(rose_path(cote))); mpc("repeat", "on"); mpc("play")
    try:
        time.sleep(3)
        subprocess.run(["arecord", "-D", DEVICE, "-f", "S32_LE", "-r", str(FS), "-c", "2", "-d", "10", path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    finally:
        mpc("stop"); mpc("repeat", "off")
    x, _ = read_wav_mono(path, channel=MIC_CHANNEL)
    lin, cpond = spl_enregistrement(x, c["pa_par_unite"])
    gc = analyse_config(snapshot().get("config"), 0 if cote == "G" else 1, v)
    d = {"volume_db": v, "spl_c_db": round(cpond, 1), "spl_lin_db": round(lin, 1), "cote": cote,
         "gain_config_db": gc["gain_config_db"], "volume_effectif_db": v + gc["gain_config_db"],
         "calibration": c, "date": datetime.datetime.now().isoformat(timespec="seconds")}
    json.dump(d, open(os.path.join(OUT, session, "spl.json"), "w"), indent=1)
    print(f"Place d'ecoute : {cpond:.1f} dB SPL (C), {lin:.1f} dB SPL (lineaire) a {v:g} dB CamillaDSP.")
    print(f"Enregistre : l'analyse l'utilisera sans --spl (equivalent a --spl {v:g}:{cpond:.1f}).")


def mpc(*a):
    return subprocess.run(["mpc", *a], capture_output=True, text=True).stdout


def snapshot():
    code = ("import json\nfrom camilladsp import CamillaClient\nc=CamillaClient('127.0.0.1',1234)\n"
            "c.connect()\nprint(json.dumps({'volume': c.volume.main_volume(), 'config': c.config.active()}))")
    out = subprocess.run([VENV_PY, "-c", code], capture_output=True, text=True).stdout
    return json.loads(out)


def analyse_config(cfg, ch, volume=0.0):
    """Gain numerique fixe de la config CamillaDSP pour le canal ch (preampli et autres
    filtres Gain, gains des mixers), et ce qui fausserait une mesure : compresseur
    (processeur 'tube'), loudness actif, limiteur trop proche du niveau du sweep."""
    out = {"gain_config_db": 0.0, "details": [], "alertes": [], "bloquant": False}
    if not cfg:
        out["alertes"].append("config CamillaDSP illisible : gain du preampli inconnu")
        return out
    filtres = cfg.get("filters") or {}
    mixers = cfg.get("mixers") or {}
    procs = cfg.get("processors") or {}
    for st in cfg.get("pipeline") or []:
        if st.get("bypassed"):
            continue
        typ = st.get("type")
        if typ == "Filter":
            chans = st.get("channels", [st.get("channel")])
            if ch not in chans:
                continue
            for n in st.get("names", []):
                fl = filtres.get(n) or {}
                pa = fl.get("parameters") or {}
                if fl.get("type") == "Gain":
                    g = pa.get("gain", 0.0)
                    if pa.get("scale") == "linear":
                        g = 20 * math.log10(max(abs(g), 1e-9))
                    if pa.get("mute"):
                        out["alertes"].append(f"filtre {n} en muet"); out["bloquant"] = True
                    out["gain_config_db"] += g
                    out["details"].append(f"{n} {g:+.1f} dB")
                elif fl.get("type") == "Limiter":
                    out["limiteur_dbfs"] = pa.get("clip_limit", 0.0)
                elif fl.get("type") == "Loudness" or (n.startswith("loud") and abs(pa.get("gain", 0.0)) > 0.05):
                    out["alertes"].append(f"loudness actif ({n}) : il change avec le volume")
                    out["bloquant"] = True
                elif fl.get("type") == "Conv":
                    out["details"].append(f"{n} (FIR)")
        elif typ == "Mixer":
            mx = mixers.get(st.get("name"), {})
            for m in mx.get("mapping", []):
                if m.get("dest") == ch:
                    for s in m.get("sources", []):
                        if s.get("channel") == ch and not s.get("mute"):
                            g = s.get("gain", 0.0)
                            if s.get("scale") == "linear":
                                g = 20 * math.log10(max(abs(g), 1e-9))
                            out["gain_config_db"] += g
                            out["details"].append(f"mixer {st.get('name')} {g:+.1f} dB")
        elif typ == "Processor":
            pr = procs.get(st.get("name"), {})
            out["alertes"].append(f"processeur {st.get('name')} ({pr.get('type')}) actif : "
                                  "il change le niveau et ajoute de la distorsion")
            out["bloquant"] = True
    crete = 20 * math.log10(0.7) + out["gain_config_db"] + volume
    out["crete_numerique_dbfs"] = round(crete, 1)
    lim = out.get("limiteur_dbfs")
    if lim is not None and crete > lim - 3:
        out["alertes"].append(f"le sweep atteint {crete:.1f} dBFS, pres du limiteur ({lim} dBFS)")
        out["bloquant"] = True
    if crete > -1:
        out["alertes"].append(f"le sweep atteint {crete:.1f} dBFS dans CamillaDSP : risque d'ecretage")
        out["bloquant"] = True
    out["gain_config_db"] = round(out["gain_config_db"], 2)
    return out


def controle_config(snap, cote, strict, accepter):
    """Affiche le gain de la config, refuse (strict) si elle fausserait la mesure."""
    ch = 0 if cote == "G" else 1
    c = analyse_config(snap.get("config"), ch, snap.get("volume", 0.0))
    print(f"Config CamillaDSP canal {cote} : gain fixe {c['gain_config_db']:+.1f} dB "
          f"({', '.join(c['details']) or 'aucun'}), volume {snap.get('volume')} dB, "
          f"crete du sweep {c['crete_numerique_dbfs']} dBFS")
    for a in c["alertes"]:
        print("ATTENTION : " + a)
    if c["bloquant"] and strict and not accepter:
        sys.exit("Mesure refusee : charger une config de mesure a plat (sans compresseur, loudness ni preampli "
                 "change en cours de route), ou --accepter-config si c'est voulu.")
    return c


def record(path, cote, jouer=True, fort=False):
    total = WARMUP_S + SWEEP_DUR + TAIL_S
    if jouer:
        mpc("clear"); mpc("add", os.path.basename(wav_path(cote, fort)))
    p = subprocess.Popen(["arecord", "-D", DEVICE, "-f", "S32_LE", "-r", str(FS), "-c", "2",
                          "-d", str(int(total) + 3), path],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(0.4)
    if jouer:
        mpc("play")
    p.wait()
    if jouer:
        mpc("stop")


def deconv(rec, f1=F1):
    s = sweep(f1)
    n = len(rec) + len(s)
    nf = 1 << (n - 1).bit_length()
    X = np.fft.rfft(s, nf)
    Y = np.fft.rfft(rec, nf)
    f = np.fft.rfftfreq(nf, 1 / FS)
    inv = np.conj(X) / (np.abs(X) ** 2 + 1e-4 * np.max(np.abs(X) ** 2))
    inv[(f < f1 * 0.9) | (f > F2 * 1.02)] = 0
    return np.fft.irfft(Y * inv, nf)


def fenetre(ir, start):
    ln = int(WIN_MS / 1000 * FS)
    x = ir[start:start + ln].copy()
    nfade = int(FADE_MS / 1000 * FS)
    x[-nfade:] *= 0.5 * (1 + np.cos(np.linspace(0, np.pi, nfade)))
    return x


def extract(rec, bruit=False):
    """Reponse impulsionnelle fenetree (-50 ms / +950 ms autour du pic)."""
    ir = deconv(rec)
    a0 = int(WARMUP_S * FS)
    if bruit:
        start = a0 + int(0.3 * FS)
        return fenetre(ir, start), None
    zone = np.abs(ir[a0:a0 + int(1.5 * FS)])          # latence de la chaine < 1,5 s
    pk = a0 + int(np.argmax(zone))
    start = pk - int(PRE_MS / 1000 * FS)
    x = fenetre(ir, start)
    # bruit residuel : apres la reponse, avant la fin de l'enregistrement
    nz = ir[pk + int(1.2 * FS):pk + int(2.2 * FS)]
    return x, float(np.sqrt(np.mean(nz ** 2)) / np.max(np.abs(x)))


def fichier(session, nom):
    return os.path.join(OUT, session, nom.replace(" ", "_"))


def mesure(session, nom, volume_max):
    m = NOM_RE.match(nom.strip())
    if not m:
        sys.exit(f"Nom invalide : {nom!r}. Exemples : 'woofer G', 'event D2', 'bruit G'.")
    type_, cote = m.group(1).lower(), m.group(2).upper()
    if not os.path.exists(wav_path(cote)):
        sys.exit(f"{wav_path(cote)} absent : lancer d'abord  python3 event.py gen")
    snap = snapshot()
    if snap["volume"] > volume_max:
        sys.exit(f"Volume CamillaDSP {snap['volume']} dB > {volume_max} dB : baisser le volume "
                 f"(ou --volume-max si c'est voulu).")
    cfgc = controle_config(snap, cote, strict=False, accepter=True)
    path = f"/tmp/event_{session}_{nom.replace(' ', '_')}.wav"
    record(path, cote, jouer=(type_ != "bruit"))
    rec, fs = read_wav_mono(path, channel=MIC_CHANNEL)
    if fs != FS:
        sys.exit(f"Enregistrement a {fs} Hz au lieu de {FS}")
    pic = 20 * np.log10(np.max(np.abs(rec)) + 1e-12)
    ir, bruit_rel = extract(rec, bruit=(type_ == "bruit"))
    os.makedirs(os.path.join(OUT, session), exist_ok=True)
    np.savez_compressed(fichier(session, nom) + ".npz", ir=ir, fs=FS)
    meta = {"nom": nom, "session": session, "date": datetime.datetime.now().isoformat(timespec="seconds"),
            "pic_micro_dbfs": round(float(pic), 1), "volume_db": snap["volume"],
            "bruit_rel_db": None if bruit_rel is None else round(20 * np.log10(bruit_rel), 1),
            "sweep": f"{F1:g}-{F2:g} Hz, {SWEEP_DUR:g} s, {FS} Hz",
            "calibration": lire_calibration(session),
            "gain_config_db": cfgc["gain_config_db"], "volume_effectif_db": snap["volume"] + cfgc["gain_config_db"],
            "alertes_config": cfgc["alertes"]}
    json.dump({**meta, "config": snap["config"]}, open(fichier(session, nom) + ".json", "w"))
    print(f"{nom} : pic micro {pic:+.1f} dBFS, volume {snap['volume']} dB"
          + ("" if bruit_rel is None else f", bruit {meta['bruit_rel_db']} dB sous le pic"))
    if pic > -3:
        print("ATTENTION : micro proche de la saturation, baisser le gain du Scarlett et refaire tout le cote.")
    if type_ != "bruit" and pic < -40:
        print("ATTENTION : niveau tres faible, micro mal place ou gain du Scarlett trop bas.")


# ---------------------------------------------------------------- deux micros simultanes
def deconv2(rec2):
    """Deconvolue les deux entrees avec la MEME fenetre (debut commun) : la phase
    relative woofer/event est conservee."""
    irs = [deconv(rec2[:, c]) for c in (0, 1)]
    a0 = int(WARMUP_S * FS)
    pk = a0 + int(np.argmax(np.abs(irs[0][a0:a0 + int(1.5 * FS)]) + np.abs(irs[1][a0:a0 + int(1.5 * FS)])))
    start = pk - int(PRE_MS / 1000 * FS)
    return [fenetre(ir, start) for ir in irs]


def role_micro(ir):
    """Score 'event' : un event a un pic vers l'accord et peu d'aigu ; un woofer a un creux
    a l'accord et du niveau jusqu'a quelques centaines de Hz."""
    nf = 1 << 16
    H = np.abs(np.fft.rfft(ir, nf)); f = np.fft.rfftfreq(nf, 1 / FS)
    def lv(a, b):
        s = (f >= a) & (f < b)
        return 10 * np.log10(np.mean(H[s] ** 2) + 1e-30)
    return max(lv(25, 45), lv(35, 60)) - lv(150, 400)


def mesure2(session, cote, volume_max, woofer_entree=None, rec2=None, snap=None):
    """Woofer et event mesures en meme temps (micro woofer + micro event sur les deux
    entrees du Scarlett). Sauve 'woofer <cote>' et 'event <cote>' avec phase commune."""
    if rec2 is None:
        if not os.path.exists(wav_path(cote)):
            sys.exit(f"{wav_path(cote)} absent : lancer d'abord  python3 event.py gen")
        snap = snapshot()
        if snap["volume"] > volume_max:
            sys.exit(f"Volume CamillaDSP {snap['volume']} dB > {volume_max} dB : baisser le volume.")
        controle_config(snap, cote, strict=False, accepter=True)
        path = f"/tmp/event2_{session}_{cote}.wav"
        record(path, cote)
        import wave
        with wave.open(path, "rb") as w:
            raw = w.readframes(w.getnframes())
        rec2 = np.frombuffer(raw, dtype="<i4").astype(np.float64).reshape(-1, 2) / 2147483648.0
    pics = [20 * np.log10(np.max(np.abs(rec2[:, c])) + 1e-12) for c in (0, 1)]
    irs = deconv2(rec2)
    if woofer_entree is None:
        sc = [role_micro(ir) for ir in irs]
        woofer_entree = 1 if sc[0] < sc[1] else 2
        print(f"Role des micros detecte : woofer sur l'entree {woofer_entree}, event sur l'entree "
              f"{3 - woofer_entree} (indices {sc[0]:+.1f} / {sc[1]:+.1f} dB)")
    os.makedirs(os.path.join(OUT, session), exist_ok=True)
    out = {}
    for typ, ent in (("woofer", woofer_entree), ("event", 3 - woofer_entree)):
        cal = lire_calibration(session, ent) if snap is not None or rec2 is not None else None
        pa = cal["pa_par_unite"] if cal else None
        nom = f"{typ} {cote}"
        np.savez_compressed(fichier(session, nom) + ".npz", ir=irs[ent - 1], fs=FS,
                            phase_commune=True, pa=pa if pa else 0.0)
        meta = {"nom": nom, "session": session, "date": datetime.datetime.now().isoformat(timespec="seconds"),
                "entree": ent, "pic_micro_dbfs": round(float(pics[ent - 1]), 1),
                "volume_db": (snap or {}).get("volume"), "deux_micros": True, "calibration": cal}
        json.dump(meta, open(fichier(session, nom) + ".json", "w"))
        out[typ] = meta
        print(f"{nom} (entree {ent}) : pic {pics[ent - 1]:+.1f} dBFS"
              + ("" if cal else " - pas de calibration de ce micro"))
        if pics[ent - 1] > -3:
            print(f"ATTENTION : entree {ent} proche de la saturation")
    if not (out["woofer"]["calibration"] and out["event"]["calibration"]):
        print("ATTENTION : sans calibration des DEUX micros (event.py calib <session> --niveau 94 --entree 1, "
              "puis --entree 2), le rapport de niveau woofer/event depend de leurs sensibilites.")
    return out


def charger_session(session):
    mes = {}
    for p in sorted(glob.glob(os.path.join(OUT, session, "*.npz"))):
        z = np.load(p)
        ir, fs = z["ir"], int(z["fs"])
        nf = 1 << 18
        H = np.fft.rfft(ir, nf)
        f = np.fft.rfftfreq(nf, 1 / fs)
        sel = (f >= 5) & (f <= 20000)
        nom = os.path.basename(p)[:-4].replace("_", " ")
        if "pa" in z.files and float(z["pa"]) > 0:
            H = H * float(z["pa"])                     # micros calibres : niveaux en Pa
        # phase seulement pour les mesures a deux micros (meme horloge, meme fenetre) ;
        # sinon pas de repere de temps commun entre deux mesures (voir en-tete)
        ph = np.degrees(np.angle(H[sel])) if ("phase_commune" in z.files and bool(z["phase_commune"])) else None
        mes[nom] = dict(f=f[sel], spl=20 * np.log10(np.abs(H[sel]) + 1e-15), phase=ph, notes="")
    return mes


def analyse(session, extra):
    import event_analyse
    import event_notes
    extra = list(extra)
    spl = None
    if "--spl" in extra:
        i = extra.index("--spl")
        parts = extra[i + 1].split(":")
        g = float(parts[2]) if len(parts) > 2 else None
        spl = (float(parts[0]) + (g or 0.0), float(parts[1]))
        if g is None:
            # sans le gain de la config, on compare des volumes bruts : meme preampli suppose
            print("ATTENTION : --spl sans gain de config (V:SPL:GAIN) : suppose le meme preampli que les paliers")
            spl = (float(parts[0]), float(parts[1]), "brut")
        del extra[i:i + 2]
    sp = os.path.join(OUT, session, "spl.json")
    if spl is None and os.path.exists(sp):
        d = json.load(open(sp))
        spl = (float(d["volume_effectif_db"]), float(d["spl_c_db"]))
        print(f"Niveau place d'ecoute mesure au micro calibre : {spl[1]} dB SPL a {spl[0]:g} dB")
    mes = charger_session(session)
    if not mes:
        sys.exit(f"Aucune mesure dans {os.path.join(OUT, session)}")
    out = os.path.join(OUT, session, "analyse")
    res = event_analyse.main(["--out", out] + extra, mes=mes)
    # paliers de niveau : on prend ceux de l'event, sinon ceux du woofer
    paliers = {}
    for p in sorted(glob.glob(os.path.join(OUT, session, "*niveaux.json")), key=lambda x: "event" not in x):
        d = json.load(open(p))
        m = NOM_RE.match(d["nom"])
        if m:
            for pl in d["paliers"]:
                if m.group(1).lower() == "event":
                    pl["_centres"] = d["centres_hz"]
                # niveaux compares en volume effectif (volume + preampli et gains de la config)
                if not (isinstance(spl, tuple) and len(spl) == 3):
                    pl["volume_db"] = pl.get("volume_effectif_db", pl["volume_db"])
            paliers.setdefault(m.group(2).upper(), d["paliers"])
    if isinstance(spl, tuple) and len(spl) == 3:
        spl = spl[:2]
    notes = event_notes.noter(res, paliers, spl)
    res["notes"] = notes
    txt = event_notes.tableau(notes)
    open(os.path.join(out, "notes.md"), "w").write(txt + "\n")
    json.dump(notes, open(os.path.join(out, "notes.json"), "w"), indent=1, ensure_ascii=False)
    print(txt)
    return res


def liste(session):
    for p in sorted(glob.glob(os.path.join(OUT, session, "*.json"))):
        m = json.load(open(p))
        print(f"{m['nom']:12} {m['date']}  pic {m['pic_micro_dbfs']:+.1f} dBFS  volume {m['volume_db']} dB")



# ---------------------------------------------------------------- paliers de niveau
def set_volume(db_):
    code = ("from camilladsp import CamillaClient\nc=CamillaClient('127.0.0.1',1234)\n"
            f"c.connect()\nc.volume.set_main_volume({float(db_)})")
    subprocess.run([VENV_PY, "-c", code], check=True, capture_output=True)


def spectre(x, nf=1 << 17):
    return np.fft.rfftfreq(nf, 1 / FS), np.fft.rfft(x, nf)


def analyse_niveau(rec, f1=F1_FORT):
    """Fondamental et harmoniques H2, H3 (methode Farina : la k-ieme harmonique
    sort L*ln(k) secondes avant la reponse lineaire)."""
    ir = deconv(rec, f1)
    a0 = int(WARMUP_S * FS)
    pk = a0 + int(np.argmax(np.abs(ir[a0:a0 + int(1.5 * FS)])))
    L = SWEEP_DUR / np.log(F2 / f1)
    lin = fenetre(ir, pk - int(PRE_MS / 1000 * FS))
    f, H1 = spectre(lin)
    harm = {}
    for k in (2, 3):
        d = int(round(L * np.log(k) * FS))
        st = pk - d - int(0.02 * FS)
        x = ir[st:st + int(0.3 * FS)].copy()
        x[-int(0.05 * FS):] *= np.hanning(int(0.1 * FS))[-int(0.05 * FS):]
        _, Hk = spectre(x)
        harm[k] = Hk
    # fenetre de bruit : meme longueur, bien avant H5, pour savoir ou H2/H3 sortent du bruit
    st = pk - int(round(L * np.log(6) * FS)) - int(0.35 * FS)
    if st > 0:
        x = ir[st:st + int(0.3 * FS)].copy()
        x[-int(0.05 * FS):] *= np.hanning(int(0.1 * FS))[-int(0.05 * FS):]
        harm["bruit"] = spectre(x)[1]
    return f, H1, harm, lin


def bandes(f, H, centres):
    out = []
    for c in centres:
        s = (f >= c * 2 ** (-1 / 12)) & (f < c * 2 ** (1 / 12))
        out.append(10 * np.log10(np.mean(np.abs(H[s]) ** 2) + 1e-30))
    return np.array(out)


CENTRES_FORT = np.array([20 * 2 ** (i / 6) for i in range(0, 34)])   # 20 Hz - ~1 kHz, 1/6 oct


def indicateurs(f, H1, harm, volume, ref=None):
    """Niveau normalise (dB - volume), compression vs palier de reference, H2/H3 en %."""
    b1 = bandes(f, H1, CENTRES_FORT)
    n1 = b1 - volume
    res = {"volume_db": volume, "norm_db": n1}
    if "bruit" in harm:
        res["snr_db"] = b1 - bandes(f, harm["bruit"], CENTRES_FORT)
    for k in (2, 3):
        hk = bandes(f, harm[k], CENTRES_FORT * k)
        h = hk - (n1 + volume)
        if "bruit" in harm:
            # harmonique a moins de MARGE_BRUIT_DB au-dessus du bruit : non mesurable, ignoree
            nb = bandes(f, harm["bruit"], CENTRES_FORT * k)
            h = np.where(hk > nb + MARGE_BRUIT_DB, h, -200.0)
        res[f"h{k}_db"] = h
    if ref is not None:
        c = n1 - ref["norm_db"]
        if "snr_db" in res and "snr_db" in ref:
            # compression comptee seulement la ou le fondamental depasse le bruit de MARGE_COMP_DB
            # aux deux paliers (sinon le bruit de fond gonfle la reference : fausse compression)
            c = np.where(np.minimum(res["snr_db"], ref["snr_db"]) > MARGE_COMP_DB, c, 0.0)
        res["compression_db"] = c
    return res


def resume_palier(r):
    z = (CENTRES_FORT >= 20) & (CENTRES_FORT <= 150)
    out = {"volume_db": r["volume_db"]}
    if "compression_db" in r:
        c = r["compression_db"][z]
        i = int(np.argmin(c))
        out["compression_max_db"] = round(float(c[i]), 2)
        out["compression_a_hz"] = round(float(CENTRES_FORT[z][i]), 1)
    for k in (2, 3):
        h = r[f"h{k}_db"][z]
        i = int(np.argmax(h))
        out[f"h{k}_max_pct"] = round(float(100 * 10 ** (h[i] / 20)), 2)
        out[f"h{k}_a_hz"] = round(float(CENTRES_FORT[z][i]), 1)
    return out


def verdict(s, pic):
    if pic > ARRET_PIC_DBFS:
        return f"micro a {pic:+.1f} dBFS (saturation proche)"
    if s.get("compression_max_db", 0) < -ARRET_COMPRESSION_DB:
        return f"compression {s['compression_max_db']} dB a {s['compression_a_hz']} Hz"
    if 20 * np.log10(max(s["h3_max_pct"], 1e-6) / 100) > ARRET_H3_DB:
        return f"H3 {s['h3_max_pct']} % a {s['h3_a_hz']} Hz"
    return None


def niveaux(session, nom, volumes, volume_max, oui=False, enregistreur=None, calibration=None,
            accepter_config=False, entree=None, pause_s=0.0):
    """Mesure a volumes croissants, s'arrete au premier signe de limite, remet le volume."""
    m = NOM_RE.match(nom.strip())
    if not m or m.group(1).lower() == "bruit":
        sys.exit("Nom invalide pour les paliers : 'event G', 'woofer D'...")
    cote = m.group(2).upper()
    volumes = sorted(volumes)
    if volumes[-1] > volume_max:
        sys.exit(f"Palier {volumes[-1]} dB au-dessus du plafond {volume_max} dB (option --volume-max).")
    simu = enregistreur is not None
    if not simu:
        if not os.path.exists(wav_path(cote, True)):
            sys.exit(f"{wav_path(cote, True)} absent : lancer d'abord  python3 event.py gen")
        snap0 = snapshot()
        v0 = snap0["volume"]
        cfg0 = controle_config({**snap0, "volume": volumes[-1]}, cote, strict=True, accepter=accepter_config)
        print(f"Paliers {volumes} dB sur {nom}, sweep {F1_FORT:g} Hz-20 kHz. Volume actuel {v0} dB, remis a la fin.")
        print(f"Arret automatique : compression > {ARRET_COMPRESSION_DB} dB, H3 > 10 %, micro > {ARRET_PIC_DBFS} dBFS.")
        print("Ctrl-C a tout moment : le volume est remis.")
        if not oui and input("Taper oui pour lancer : ").strip().lower() != "oui":
            sys.exit("Annule.")
    os.makedirs(os.path.join(OUT, session), exist_ok=True)
    canal = MIC_CHANNEL if entree is None else entree - 1
    cal = calibration if simu else (lire_calibration(session, entree) if entree else lire_calibration(session))
    if cal is None:
        print("Pas de calibration : niveaux relatifs seulement (python3 event.py calib <session> --niveau 114).")
    if simu:
        cfg0 = {"gain_config_db": 0.0}
    ref, resume = None, []
    try:
        for v in volumes:
            if simu:
                rec = enregistreur(v)
            else:
                set_volume(v)
                time.sleep(0.5)
                g = analyse_config(snapshot().get("config"), 0 if cote == "G" else 1, v)["gain_config_db"]
                if abs(g - cfg0["gain_config_db"]) > 0.05:
                    print(f"ARRET : le gain de la config a change pendant les paliers "
                          f"({cfg0['gain_config_db']:+.1f} -> {g:+.1f} dB)")
                    break
                path = f"/tmp/event_niv_{v}.wav"
                record(path, cote, fort=True)
                rec, _ = read_wav_mono(path, channel=canal)
            pic = float(20 * np.log10(np.max(np.abs(rec)) + 1e-12))
            f, H1, harm, lin = analyse_niveau(rec)
            r = indicateurs(f, H1, harm, v, ref)
            if ref is None:
                ref = r
            s = resume_palier(r)
            s["pic_micro_dbfs"] = round(pic, 1)
            s["gain_config_db"] = cfg0["gain_config_db"]
            s["volume_effectif_db"] = round(v + cfg0["gain_config_db"], 2)
            if cal:
                # crete du sweep (amplitude 0,7) au micro, en dB SPL, par bande de 1/6 d'octave
                hb = bandes(f, H1, CENTRES_FORT)
                s["spl_crete_db"] = [round(float(x), 1) for x in
                                     hb + 20 * np.log10(0.7 * cal["pa_par_unite"] / P_REF)]
                z = (CENTRES_FORT >= 20) & (CENTRES_FORT <= 150)
                s["spl_crete_max_db"] = round(float(np.max(np.array(s["spl_crete_db"])[z])), 1)
            resume.append(s)
            np.savez_compressed(fichier(session, f"{nom} niv{v:g}") + ".npz", ir=lin, fs=FS)
            print(f"  {v:+6.1f} dB : pic {pic:+5.1f} dBFS, compression {s.get('compression_max_db', 0):+5.2f} dB"
                  f" ({s.get('compression_a_hz', '-')} Hz), H2 {s['h2_max_pct']:5.2f} % ({s['h2_a_hz']} Hz),"
                  f" H3 {s['h3_max_pct']:5.2f} % ({s['h3_a_hz']} Hz)"
                  + (f", {s['spl_crete_max_db']:.0f} dB SPL au micro" if "spl_crete_max_db" in s else ""))
            raison = verdict(s, pic)
            if raison:
                print(f"ARRET au palier {v} dB : {raison}")
                s["arret"] = raison
                break
            if pause_s and not simu:
                set_volume(v0)                         # repos entre deux paliers
                time.sleep(pause_s)
    except KeyboardInterrupt:
        print("Interrompu.")
    finally:
        if not simu:
            set_volume(v0)
            print(f"Volume remis a {v0} dB")
    detail = {"nom": nom, "centres_hz": [round(c, 1) for c in CENTRES_FORT], "paliers": resume,
              "calibration": cal}
    json.dump(detail, open(fichier(session, f"{nom} niveaux") + ".json", "w"), indent=1, ensure_ascii=False)
    return resume


# ---------------------------------------------------------------- auto-test
def _enceinte_simulee(fb, nf):
    """Reponses champ proche woofer et event d'un bass-reflex (alignement B4, Fb = fb),
    event avec resonances de tuyau a 520 et 1040 Hz. Retourne (ir_woofer, ir_event)."""
    f = np.fft.rfftfreq(nf, 1 / FS)
    s = 2j * np.pi * np.maximum(f, 1e-3)
    w0 = 2 * np.pi * fb
    D = s ** 4 + 2.613 * w0 * s ** 3 + 3.414 * w0 ** 2 * s ** 2 + 2.613 * w0 ** 3 * s + w0 ** 4
    Ud = s ** 2 * (s ** 2 + w0 * s / 15 + w0 ** 2) / D / (1 + s / (2 * np.pi * 800)) ** 2
    Up = -s ** 2 * w0 ** 2 / D / (1 + s / (2 * np.pi * 300))
    for fr, g in ((520, 8), (1040, 5)):
        wr = 2 * np.pi * fr
        Up = Up * (s ** 2 + s * wr * g / 12 + wr ** 2) / (s ** 2 + s * wr / 12 + wr ** 2)
    hw = Ud / 0.165
    hp = Up / 0.050                     # rapport des rayons event/membrane = 100/330
    return np.fft.irfft(hw, nf), np.fft.irfft(hp, nf)


def selftest():
    """Chaine complete simulee : sweep -> enceinte -> latence aleatoire -> bruit ->
    deconvolution -> fenetre -> analyse. Verifie Fb et les resonances de tuyau."""
    import event_analyse
    global OUT
    rng = np.random.default_rng(3)
    s = sweep()
    n = int((WARMUP_S + SWEEP_DUR + TAIL_S + 3) * FS)
    OUT = os.path.join("/tmp", "event_selftest")
    session = "simu"
    os.makedirs(os.path.join(OUT, session), exist_ok=True)
    ok = True
    for cote, fb in (("G", 36.0), ("D", 37.5)):
        irw, irp = _enceinte_simulee(fb, 1 << 16)
        for nom, h in ((f"woofer {cote}", irw), (f"event {cote}", irp), (f"bruit {cote}", None)):
            rec = np.zeros(n)
            if h is not None:
                lat = int(WARMUP_S * FS + rng.integers(int(0.05 * FS), int(0.6 * FS)))
                y = np.convolve(s, h[:int(0.8 * FS)])
                rec[lat:lat + len(y)] = y[:n - lat]
            rec = rec / 50 + 1e-5 * rng.standard_normal(n)
            ir, _ = extract(rec, bruit=h is None)
            np.savez_compressed(fichier(session, nom) + ".npz", ir=ir, fs=FS)
        res = analyse(session, ["--d-membrane", "330", "--d-event", "100"])["cotes"][cote]
        fb_m = res["fb_creux_woofer_hz"]
        tuyau = [p["f_hz"] for p in res["resonances_tuyau"]]
        e1 = abs(fb_m - fb) <= 0.5
        e2 = any(abs(t - 520) < 15 for t in tuyau) and any(abs(t - 1040) < 30 for t in tuyau)
        e3 = res.get("somme_f3_hz") is not None and abs(res["somme_f3_hz"] - fb) < 2.5
        print(f"selftest {cote} : Fb {fb_m} Hz (vrai {fb}) {'OK' if e1 else 'ECHEC'}, "
              f"tuyau {tuyau} {'OK' if e2 else 'ECHEC'}, "
              f"-3 dB somme {res.get('somme_f3_hz')} Hz (B4 : = Fb) {'OK' if e3 else 'ECHEC'}")
        ok &= e1 and e2 and e3
    res = analyse(session, ["--d-membrane", "330", "--d-event", "100", "--spl", "-30:85"])
    n = res["notes"]["audiophile"]["cotes"]["G"]
    e4 = n["note_globale"] is not None and n["criteres"]["h3_pct"]["note"] is not None
    print(f"selftest notes : globale audiophile G {n['note_globale']}/10, "
          f"pro G {res['notes']['pro']['cotes']['G']['note_globale']}/10 {'OK' if e4 else 'ECHEC'}")
    ok &= e4
    print("SELFTEST", "OK" if ok else "ECHEC")
    return ok


def selftest_calib():
    """Son de calibreur simule : verifie Pa/unite et la mesure SPL du bruit rose."""
    global OUT
    OUT = os.path.join("/tmp", "event_selftest")
    rng = np.random.default_rng(9)
    t_ = np.arange(int(CAL_DUREE_S * FS)) / FS
    pa_vrai = 60.0                      # 1 unite numerique = 60 Pa (114 dB = -0,6 dBFS crete... trop pres)
    ok = True
    for niv in (94.0, 114.0):
        amp = P_REF * 10 ** (niv / 20) * np.sqrt(2) / pa_vrai
        rec = amp * np.sin(2 * np.pi * 1000.3 * t_) + 1e-5 * rng.standard_normal(len(t_))
        c = calib("simu", niv, rec=rec)
        e = abs(20 * np.log10(c["pa_par_unite"] / pa_vrai))
        print(f"selftest calib {niv:g} dB : erreur {e:.3f} dB {'OK' if e < 0.1 else 'ECHEC'}")
        ok &= e < 0.1
    x = bruit_rose()[:10 * FS]          # -20 dBFS RMS
    lin, _ = spl_enregistrement(x, pa_vrai)
    attendu = 20 * np.log10(0.1 * pa_vrai / P_REF)
    e = abs(lin - attendu)
    print(f"selftest SPL bruit rose : {lin:.1f} dB (attendu {attendu:.1f}) {'OK' if e < 0.2 else 'ECHEC'}")
    return ok and e < 0.2


def selftest_deux_micros():
    """Deux micros simultanes, latence aleatoire, sensibilites differentes (calibrees) :
    la somme doit utiliser la phase mesuree et retrouver Fb et le -3 dB."""
    global OUT
    OUT = os.path.join("/tmp", "event_selftest2")
    rng = np.random.default_rng(11)
    s = sweep()
    n = int((WARMUP_S + SWEEP_DUR + TAIL_S + 3) * FS)
    irw, irp = _enceinte_simulee(36.0, 1 << 16)
    lat = int(WARMUP_S * FS + rng.integers(int(0.05 * FS), int(0.6 * FS)))
    rec2 = np.zeros((n, 2))
    for c, h, sens in ((1, irw, 0.02), (0, irp, 0.05)):     # woofer sur l'entree 2, event sur l'entree 1
        y = np.convolve(s, h[:int(0.8 * FS)])
        rec2[lat:lat + len(y), c] = y[:n - lat] * sens
    rec2 += 1e-6 * rng.standard_normal(rec2.shape)
    os.makedirs(os.path.join(OUT, "simu2"), exist_ok=True)
    json.dump({"actuelle": {}, "entrees": {"1": {"pa_par_unite": 1 / 0.05}, "2": {"pa_par_unite": 1 / 0.02}}},
              open(calibration_path("simu2"), "w"))
    out = mesure2("simu2", "G", -40, None, rec2=rec2, snap={"volume": -40})
    res = analyse("simu2", ["--d-membrane", "330", "--d-event", "100"])["cotes"]["G"]
    ok = (out["woofer"]["entree"] == 2 and abs(res["fb_creux_woofer_hz"] - 36.0) <= 0.5
          and res.get("methode_somme", "").startswith("phase mesuree")
          and abs(res["somme_f3_hz"] - 36.0) < 2.5)
    print(f"selftest deux micros : role {out['woofer']['entree']}, Fb {res['fb_creux_woofer_hz']}, "
          f"-3 dB {res['somme_f3_hz']}, {res.get('methode_somme')} {'OK' if ok else 'ECHEC'}")
    return ok


def selftest_config():
    cfg = {"filters": {"preamp": {"type": "Gain", "parameters": {"gain": -16.5}},
                       "limiter": {"type": "Limiter", "parameters": {"clip_limit": -0.5}},
                       "loud_bass": {"type": "Biquad", "parameters": {"type": "Peaking", "gain": 0.0}}},
           "processors": {"tube": {"type": "Compressor", "parameters": {}}},
           "pipeline": [{"type": "Filter", "channels": [0], "names": ["loud_bass", "preamp"]},
                        {"type": "Processor", "name": "tube", "bypassed": True},
                        {"type": "Filter", "channels": [0, 1], "names": ["limiter"]}]}
    a = analyse_config(cfg, 0, -10)
    cfg["pipeline"][1]["bypassed"] = False
    b = analyse_config(cfg, 0, -10)
    ok = a["gain_config_db"] == -16.5 and not a["bloquant"] and b["bloquant"]
    print(f"selftest config : preampli {a['gain_config_db']} dB, compresseur detecte {b['bloquant']} "
          f"{'OK' if ok else 'ECHEC'}")
    return ok


def selftest_niveaux():
    """Event simule qui compresse a fort niveau (saturation douce du debit) :
    les paliers doivent voir la compression et H3 monter, puis s'arreter."""
    global OUT
    OUT = os.path.join("/tmp", "event_selftest")
    rng = np.random.default_rng(5)
    s = sweep(F1_FORT)
    n = int((WARMUP_S + SWEEP_DUR + TAIL_S + 3) * FS)
    _, irp = _enceinte_simulee(36.0, 1 << 16)
    y_lin = np.convolve(s, irp[:int(0.8 * FS)])
    y_lin /= np.max(np.abs(y_lin))

    def enregistreur(v):
        g = 10 ** ((v + 10) / 20)                 # a -10 dB : saturation franche
        y = np.tanh(2.0 * g * y_lin) / 2.0         # compression douce, symetrique (H3)
        rec = np.zeros(n)
        lat = int(WARMUP_S * FS + rng.integers(int(0.05 * FS), int(0.6 * FS)))
        rec[lat:lat + len(y)] = y[:n - lat]
        return rec * 0.3 + 1e-5 * rng.standard_normal(n)

    r = niveaux("simu", "event G", [-40, -34, -28, -22, -16, -10], -10, enregistreur=enregistreur,
                calibration={"pa_par_unite": 300.0})
    bas, haut = r[1], r[-1]
    ok = (abs(bas.get("compression_max_db", 0)) < 0.3 and bas["h3_max_pct"] < 1
          and "arret" in haut and haut["h3_max_pct"] > bas["h3_max_pct"] * 5)
    print("SELFTEST NIVEAUX", "OK" if ok else "ECHEC")
    return ok


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    cmd = sys.argv[1]
    if cmd == "gen":
        gen()
    elif cmd == "mesure":
        args = sys.argv[2:]
        vmax = VOLUME_MAX_DEFAUT
        if "--volume-max" in args:
            i = args.index("--volume-max"); vmax = float(args[i + 1]); del args[i:i + 2]
        if len(args) < 2:
            sys.exit("Usage : python3 event.py mesure <session> \"woofer G\"")
        mesure(args[0], " ".join(args[1:]), vmax)
    elif cmd == "mesure2":
        args = sys.argv[2:]
        vmax = VOLUME_MAX_DEFAUT
        if "--volume-max" in args:
            i = args.index("--volume-max"); vmax = float(args[i + 1]); del args[i:i + 2]
        we = None
        if "--woofer-entree" in args:
            i = args.index("--woofer-entree"); we = int(args[i + 1]); del args[i:i + 2]
        if len(args) < 2:
            sys.exit("Usage : python3 event.py mesure2 <session> G [--woofer-entree 1|2]")
        mesure2(args[0], args[1].upper(), vmax, we)
    elif cmd == "analyse":
        analyse(sys.argv[2], sys.argv[3:])
    elif cmd == "rose":
        args = sys.argv[2:]
        vmax = VOLUME_MAX_ROSE
        if "--volume-max" in args:
            i = args.index("--volume-max"); vmax = float(args[i + 1]); del args[i:i + 2]
        sess = None
        if "--mesure" in args:
            i = args.index("--mesure"); sess = args[i + 1]; del args[i:i + 2]
        rose((args[0] if args else "G").upper(), vmax, sess)
    elif cmd == "calib":
        args = sys.argv[2:]
        niv = 94.0
        if "--niveau" in args:
            i = args.index("--niveau"); niv = float(args[i + 1]); del args[i:i + 2]
        if niv not in (94.0, 114.0):
            sys.exit("--niveau 94 ou 114")
        if not args:
            sys.exit("Usage : python3 event.py calib <session> --niveau 94")
        ent = 1
        if "--entree" in args:
            i = args.index("--entree"); ent = int(args[i + 1]); del args[i:i + 2]
        calib(args[0], niv, entree=ent)
    elif cmd == "liste":
        liste(sys.argv[2])
    elif cmd == "niveaux":
        args = sys.argv[2:]
        vmax = VOLUME_MAX_FORT
        if "--volume-max" in args:
            i = args.index("--volume-max"); vmax = float(args[i + 1]); del args[i:i + 2]
        ent = None
        if "--entree" in args:
            i = args.index("--entree"); ent = int(args[i + 1]); del args[i:i + 2]
        pause = 0.0
        if "--pause" in args:
            i = args.index("--pause"); pause = float(args[i + 1]); del args[i:i + 2]
        oui = "--oui" in args
        acc = "--accepter-config" in args
        args = [x for x in args if x not in ("--oui", "--accepter-config")]
        if len(args) < 3:
            sys.exit('Usage : python3 event.py niveaux <session> "event G" -40 -34 -28 -22 -16')
        niveaux(args[0], args[1], [float(x) for x in args[2:]], vmax, oui, accepter_config=acc,
                entree=ent, pause_s=pause)
    elif cmd == "selftest":
        ok0 = selftest_calib() and selftest_config() and selftest_deux_micros()
        ok2 = selftest_niveaux()
        ok1 = selftest()
        sys.exit(0 if ok0 and ok1 and ok2 else 1)
    else:
        sys.exit(__doc__)
