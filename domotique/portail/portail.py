#!/usr/bin/env python3
"""Portail d'accès distant aux pages du Pi, protégé par mot de passe.

- 127.0.0.1:8099 : portail publié sur Internet par Tailscale Funnel.
  Connexion par mot de passe, puis on choisit une page (8100, 8101...) :
  toutes les requêtes du navigateur sont relayées vers cette page.
- 0.0.0.0:8098 : page de choix du mot de passe, accessible seulement
  depuis le réseau de la maison (192.168.x.x).

Bibliothèque standard uniquement.
"""
import hashlib
import hmac
import html
import http.client
import ipaddress
import json
import os
import secrets
import threading
import time
import urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ETAT = Path.home() / ".domotique" / "portail.json"
PORT_PUBLIC = int(os.environ.get("PORTAIL_PORT", "8099"))
PORT_LOCAL = int(os.environ.get("PORTAIL_PORT_REGLAGE", "8098"))
DUREE_SESSION = 90 * 24 * 3600
PAGES_DEFAUT = [
    [8100, "Domotique"],
    [8101, "My Renault"],
    [8102, "Appairage chargeur"],
    [8103, "Stats voiture"],
    [5005, "CamillaDSP"],
]
SAUTS = {"connection", "keep-alive", "proxy-authenticate", "proxy-authorization",
         "te", "trailers", "transfer-encoding", "upgrade", "host", "content-length"}
DOSSIER = Path(__file__).resolve().parent
MANIFESTE = json.dumps({
    "name": "Maison", "short_name": "Maison", "start_url": "/_portail/", "scope": "/",
    "display": "standalone", "background_color": "#28468f", "theme_color": "#28468f", "lang": "fr",
    "icons": [{"src": f"/_portail/icone-{n}.png", "sizes": f"{n}x{n}", "type": "image/png",
               "purpose": "any maskable"} for n in (192, 512)],
}).encode()
_verrou = threading.Lock()
_echecs = []  # horodatages des mots de passe faux


def lire_etat():
    try:
        e = json.loads(ETAT.read_text())
    except (OSError, ValueError):
        e = {}
    changed = False
    if "secret" not in e:
        e["secret"] = secrets.token_hex(32)
        changed = True
    if "pages" not in e:
        e["pages"] = PAGES_DEFAUT
        changed = True
    if changed:
        ecrire_etat(e)
    return e


def ecrire_etat(e):
    ETAT.parent.mkdir(parents=True, exist_ok=True)
    tmp = ETAT.with_suffix(".tmp")
    tmp.write_text(json.dumps(e, indent=1))
    os.chmod(tmp, 0o600)
    tmp.replace(ETAT)


def hacher(mdp, sel):
    return hashlib.scrypt(mdp.encode(), salt=bytes.fromhex(sel), n=2**14, r=8, p=1).hex()


def signer(secret, valeur):
    return hmac.new(bytes.fromhex(secret), valeur.encode(), hashlib.sha256).hexdigest()


def jeton_session(e):
    exp = str(int(time.time()) + DUREE_SESSION)
    # la version du mot de passe invalide les anciennes sessions s'il change
    v = e.get("hash", "")[:8]
    return f"{exp}.{v}.{signer(e['secret'], exp + v)}"


def session_valide(e, jeton):
    try:
        exp, v, sig = jeton.split(".")
    except (ValueError, AttributeError):
        return False
    return (int(exp) > time.time() and v == e.get("hash", "")[:8]
            and hmac.compare_digest(sig, signer(e["secret"], exp + v)))


def page(titre, corps):
    return f"""<!doctype html><html lang=fr><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1">
<title>{html.escape(titre)}</title>
<link rel=manifest href="/_portail/manifest.json" crossorigin=use-credentials>
<link rel=icon href="/_portail/icone-192.png"><link rel=apple-touch-icon href="/_portail/icone-192.png">
<meta name=theme-color content="#28468f"><style>
body{{font:17px system-ui,sans-serif;max-width:480px;margin:0 auto;padding:24px 16px;background:#f3f5f8;color:#14202c}}
h1{{font-size:22px}} a.app{{display:block;background:#fff;border:1px solid #d3dae2;border-radius:12px;
padding:16px;margin:10px 0;text-decoration:none;color:inherit;font-weight:600}}
a.app small{{display:block;font-weight:400;color:#5a6878}} input,button{{font:inherit;padding:12px;width:100%;
box-sizing:border-box;margin:6px 0;border-radius:10px;border:1px solid #b8c2cc}}
button{{background:#28468f;color:#fff;border:0}} .err{{color:#b0291f}} .ok{{color:#14774a}}
@media(prefers-color-scheme:dark){{body{{background:#0e141b;color:#e4eaf0}}a.app{{background:#161e27;border-color:#2a3542}}}}
</style></head><body>{corps}</body></html>"""


BOUTON_ACCUEIL = (b'<a href="/_portail/" style="position:fixed;right:12px;bottom:12px;z-index:99999;'
                  b'background:#28468f;color:#fff;border-radius:50%;width:44px;height:44px;display:flex;'
                  b'align-items:center;justify-content:center;font:22px sans-serif;text-decoration:none;'
                  b'box-shadow:0 2px 8px #0005" title="Accueil">&#8962;</a>')


class Base(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "Portail"
    sys_version = ""

    def log_message(self, fmt, *args):
        pass

    def envoyer(self, code, contenu, type_="text/html; charset=utf-8", entetes=()):
        if isinstance(contenu, str):
            contenu = contenu.encode()
        self.send_response(code)
        self.send_header("Content-Type", type_)
        self.send_header("Content-Length", str(len(contenu)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Frame-Options", "DENY")
        for k, v in entetes:
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(contenu)

    def rediriger(self, ou, entetes=()):
        self.send_response(303)
        self.send_header("Location", ou)
        self.send_header("Content-Length", "0")
        for k, v in entetes:
            self.send_header(k, v)
        self.end_headers()

    def corps_formulaire(self):
        n = int(self.headers.get("Content-Length") or 0)
        if n > 10000:
            return {}
        return {k: v[0] for k, v in urllib.parse.parse_qs(self.rfile.read(n).decode()).items()}

    def cookies(self):
        res = {}
        for morceau in (self.headers.get("Cookie") or "").split(";"):
            if "=" in morceau:
                k, v = morceau.strip().split("=", 1)
                res[k] = v
        return res


class Public(Base):
    """Portail publié sur Internet."""

    def traiter(self):
        e = lire_etat()
        chemin = self.path.split("?", 1)[0]
        # fichiers publics de l'icône d'écran d'accueil (sans mot de passe)
        if chemin == "/_portail/manifest.json":
            return self.envoyer(200, MANIFESTE, "application/manifest+json")
        if chemin in ("/_portail/icone-192.png", "/_portail/icone-512.png"):
            return self.envoyer(200, (DOSSIER / chemin.rsplit("/", 1)[1]).read_bytes(), "image/png")
        if "hash" not in e:
            return self.envoyer(503, page("Portail", "<h1>Portail pas encore prêt</h1>"
                                "<p>Le mot de passe n'a pas encore été choisi depuis la maison.</p>"))
        ck = self.cookies()
        if chemin == "/_portail/connexion":
            return self.connexion(e)
        if not session_valide(e, ck.get("portail_session")):
            if self.command == "GET" and "text/html" in (self.headers.get("Accept") or ""):
                return self.rediriger("/_portail/connexion")
            return self.envoyer(401, "Connexion requise", "text/plain; charset=utf-8")
        if chemin == "/_portail/deconnexion":
            return self.rediriger("/_portail/connexion", [("Set-Cookie", "portail_session=; Path=/; Max-Age=0; Secure; HttpOnly")])
        if chemin.startswith("/_portail/ouvrir/"):
            port = chemin.rsplit("/", 1)[1]
            if port.isdigit() and int(port) in [p for p, _ in e["pages"]]:
                return self.rediriger("/", [("Set-Cookie", f"portail_app={port}; Path=/; Secure; HttpOnly; SameSite=Lax")])
            return self.envoyer(404, "Page inconnue", "text/plain; charset=utf-8")
        app = ck.get("portail_app")
        if chemin.startswith("/_portail") or not (app and app.isdigit() and int(app) in [p for p, _ in e["pages"]]):
            return self.accueil(e)
        return self.relayer(int(app))

    do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = do_HEAD = traiter

    def connexion(self, e):
        msg = ""
        if self.command == "POST":
            maintenant = time.time()
            with _verrou:
                _echecs[:] = [t for t in _echecs if t > maintenant - 600]
                trop = len(_echecs) >= 10
            if trop:
                msg = "<p class=err>Trop d'essais, réessaie dans 10 minutes.</p>"
            else:
                mdp = self.corps_formulaire().get("mdp", "")
                if hmac.compare_digest(hacher(mdp, e["sel"]), e["hash"]):
                    return self.rediriger("/_portail/", [(
                        "Set-Cookie", f"portail_session={jeton_session(e)}; Path=/; Max-Age={DUREE_SESSION}; "
                        "Secure; HttpOnly; SameSite=Lax")])
                with _verrou:
                    _echecs.append(maintenant)
                time.sleep(1)
                msg = "<p class=err>Mot de passe incorrect.</p>"
        self.envoyer(200, page("Connexion", f"<h1>Maison</h1>{msg}<form method=post>"
                     "<input type=password name=mdp autocomplete=current-password placeholder='Mot de passe' autofocus>"
                     "<button>Entrer</button></form>"))

    def accueil(self, e):
        liens = []
        for port, nom in e["pages"]:
            try:
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=1.5)
                c.request("HEAD", "/")
                c.getresponse()
                c.close()
            except OSError:
                continue
            liens.append(f"<a class=app href='/_portail/ouvrir/{port}'>{html.escape(nom)}<small>port {port}</small></a>")
        if not liens:
            liens = ["<p>Aucune page ne répond pour le moment.</p>"]
        self.envoyer(200, page("Maison", "<h1>Maison</h1>" + "".join(liens)
                               + "<p><a href='/_portail/deconnexion'>Se déconnecter</a></p>"))

    def relayer(self, port):
        n = int(self.headers.get("Content-Length") or 0)
        corps = self.rfile.read(n) if n else None
        entetes = {k: v for k, v in self.headers.items() if k.lower() not in SAUTS}
        # ne pas transmettre les cookies du portail aux applications
        ck = [c for c in (self.headers.get("Cookie") or "").split(";") if c.strip() and not c.strip().startswith("portail_")]
        entetes.pop("Cookie", None)
        if ck:
            entetes["Cookie"] = ";".join(ck)
        entetes["Host"] = f"127.0.0.1:{port}"
        entetes["Accept-Encoding"] = "identity"
        try:
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
            c.request(self.command, self.path, body=corps, headers=entetes)
            r = c.getresponse()
            donnees = r.read()
            c.close()
        except OSError:
            return self.envoyer(502, page("Indisponible", "<h1>Page indisponible</h1>"
                                "<p>Ce service ne répond pas.</p><p><a href='/_portail/'>Accueil</a></p>"))
        type_ = r.getheader("Content-Type", "")
        if "text/html" in type_ and b"</body>" in donnees.lower():
            i = donnees.lower().rfind(b"</body>")
            donnees = donnees[:i] + BOUTON_ACCUEIL + donnees[i:]
        self.send_response(r.status, r.reason)
        for k, v in r.getheaders():
            if k.lower() in SAUTS:
                continue
            if k.lower() == "location":
                v = v.replace(f"http://127.0.0.1:{port}", "").replace(f"http://localhost:{port}", "") or "/"
            self.send_header(k, v)
        self.send_header("Content-Length", str(len(donnees)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(donnees)


class Reglage(Base):
    """Choix du mot de passe, seulement depuis le réseau de la maison."""

    def traiter(self):
        ip = ipaddress.ip_address(self.client_address[0])
        if not ip.is_private or ip.is_loopback or ip in ipaddress.ip_network("100.64.0.0/10"):
            return self.envoyer(403, "Accessible seulement depuis la maison", "text/plain; charset=utf-8")
        e = lire_etat()
        msg = ""
        if self.command == "POST":
            f = self.corps_formulaire()
            m1, m2 = f.get("m1", ""), f.get("m2", "")
            if len(m1) < 8:
                msg = "<p class=err>8 caractères minimum.</p>"
            elif m1 != m2:
                msg = "<p class=err>Les deux mots de passe sont différents.</p>"
            else:
                e["sel"] = secrets.token_hex(16)
                e["hash"] = hacher(m1, e["sel"])
                ecrire_etat(e)
                msg = "<p class=ok>Mot de passe enregistré. Tu peux fermer cette page.</p>"
        deja = "<p>Un mot de passe existe déjà ; en choisir un autre déconnecte tous les appareils.</p>" if "hash" in e else ""
        self.envoyer(200, page("Mot de passe du portail", "<h1>Mot de passe pour l'accès de l'extérieur</h1>"
                     + deja + msg + "<form method=post>"
                     "<input type=password name=m1 autocomplete=new-password placeholder='Nouveau mot de passe'>"
                     "<input type=password name=m2 autocomplete=new-password placeholder='Encore une fois'>"
                     "<button>Enregistrer</button></form>"))

    do_GET = do_POST = traiter


def main():
    lire_etat()
    pub = ThreadingHTTPServer(("127.0.0.1", PORT_PUBLIC), Public)
    loc = ThreadingHTTPServer(("0.0.0.0", PORT_LOCAL), Reglage)
    threading.Thread(target=loc.serve_forever, daemon=True).start()
    pub.serve_forever()


if __name__ == "__main__":
    main()
