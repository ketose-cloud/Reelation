# ---------------------------------------------------------------- Riss, Lichtpunkte, Zeichen, Gravur (v2.73)
# Nachricht 25.12. + Bilder: „als Ideen nehmen, um es weiter zu spinnen“. Vier Bild-Effekte, die mit dem laufen, was im Clip zu sehen ist:
#   riss    – die ruhigste große Fläche (Himmel, Wand, Straße) bricht auf: Video-Rückkopplung, das Bild wird immer wieder geschärft und begrenzt
#   punkte  – das Bild besteht nur noch aus Lichtpunkten, die auf dich zufliegen; Personen bleiben stehen
#   zeichen – jede Stelle aus Strichen in ihrer eigenen Richtung, das Helle aus den Wörtern deines Songs; je Takt läuft ein Lichtring durchs Bild
#   gravur  – die Person als Kupferstich, der Rest bleibt gefilmt (nur Mini, braucht die Personen-Maske)
# v2.75, nach Nino Filiu (ninofiliu.com, „open algorithms“ und facefocuser3000 – er gibt alles frei):
#   brechung – ein zweiter Clip ist das Glas: seine Farben schieben jeden Bildpunkt fünfmal weiter („diffractia“)
#   bewegung – nur was sich bewegt, leuchtet und zieht eine Spur, alles andere wird dunkel („motioncam“)
#   dreiton  – Schwarz, eine Farbe, Weiß („facefocuser“)
# Gerechnet wird nur hier: „Video + Text“ setzt die Bilder ins fertige Video, der Mini-Schnittplatz bekommt sie wie Datamosh als kleine Videodatei.
WIRK_VER = 1                # hochzählen, wenn sich das Aussehen ändert (gemerkte Mini-Stücke rechnen dann neu)
WIRK_NAMEN = {"mosh": "Datamosh", "riss": "Riss", "punkte": "Lichtpunkte", "zeichen": "Zeichen", "gravur": "Gravur",
              "brechung": "Brechung", "bewegung": "Bewegung", "dreiton": "Dreiton", "akzente": "Akzente",
              "chrom": "Chrom", "zeit": "Zeit", "klone": "Klone"}
WIRK_FARBEN = {"riss": ("blaurot", "glut", "geist", "gift"), "punkte": ("szene", "weiss", "blau", "gold"),
               "zeichen": ("szene", "rot", "gruen", "weiss"), "gravur": ("szene", "weiss"),
               "brechung": ("splitter",), "bewegung": ("szene", "glut", "weiss", "gruen"), "dreiton": ("rot", "blau", "gruen", "pink", "gold"),
               "chrom": ("perle", "silber", "gold", "rot"), "zeit": ("alles",), "klone": ("bunt", "szene", "rot", "weiss"),      # v3.12: 55_szene.py
               "akzente": ("mix", "zug", "linse", "stoss", "hoch", "negativ", "tafel", "roehre", "schwenk", "unscharf", "blitz", "glitch", "punch", "leck", "fahrt")}      # v2.92: 56_akzente.py, statt einer Farbe die Art
WIRK_PERSON = ("leuchten", "partikel", "echo", "waerme", "strahlen", "gravur", "chrom", "klone")      # brauchen eine Person im Bild
WIRK_ECHT = ("punkte", "zeichen", "bewegung", "roehre", "partikel", "strahlen", "gravur")      # v3.6: hängen an der Bildgröße, die Vorschau rechnet sie deshalb so groß wie das Video. Die anderen stimmen ab 540 px (≤ 4 von 255)
WIRK_KRAFT = ("sanft", "krass")      # v2.98: Stärke je Effekt; nichts = normal
WIRK_TON = {"weiss": (1.0, 0.97, 0.9), "blau": (0.4, 0.66, 1.0), "gold": (1.0, 0.72, 0.3)}
_DREI = {"rot": (1.0, 0.07, 0.03), "blau": (0.08, 0.2, 1.0), "gruen": (0.0, 0.78, 0.32), "pink": (1.0, 0.16, 0.56), "gold": (1.0, 0.55, 0.0)}
_RISS_RAMPE = {"blau": ((0, 0, .02), (0, .02, .30), (.02, .10, 1.), (.35, .72, 1.), (1, 1, 1)), "rot": ((.02, 0, .01), (.34, 0, .06), (1., .06, .22), (1., .42, .62), (1, 1, 1)),
               "sw": ((0, 0, 0), (.12, .12, .13), (.45, .45, .47), (.85, .85, .87), (1, 1, 1)), "gruen": ((0, .02, 0), (0, .22, .05), (.1, .95, .2), (.8, 1., .3), (1, 1, 1))}
_RISS_FARBEN = {"blaurot": ("blau", "rot"), "glut": ("rot", "sw"), "geist": ("sw", "blau"), "gift": ("gruen", "blau")}


def _w_kasten(x, r, ax):
    """Kastenfilter Radius r entlang einer Achse (Rand wiederholt)."""
    np = lazy_import("numpy", ["numpy"])
    p = [(0, 0)] * x.ndim
    p[ax] = (r + 1, r)
    c, n = np.cumsum(np.pad(x, p, mode="edge"), ax, dtype=np.float64), x.shape[ax]
    hi, lo = [slice(None)] * x.ndim, [slice(None)] * x.ndim
    hi[ax], lo[ax] = slice(2 * r + 1, 2 * r + 1 + n), slice(0, n)
    return ((c[tuple(hi)] - c[tuple(lo)]) / (2 * r + 1)).astype(np.float32)


def _w_weich(x, r):
    H, W = x.shape[:2]
    f = max(1, int(r // 3))
    y = _fx_resize(x, max(2, W // f), max(2, H // f)) if f > 1 else x
    q = max(1, int(round(r / f * .6)))
    for _ in range(2):
        y = _w_kasten(_w_kasten(y, q, 0), q, 1)
    return _fx_resize(y, W, H) if f > 1 else y


def _w_drei(x, ax, a=1, b=2, c=1):
    np = lazy_import("numpy", ["numpy"])
    return (np.roll(x, 1, ax) * a + x * b + np.roll(x, -1, ax) * c) / float(a + b + c)


def _w_linien(x, d, n, druck, g=2.6):
    """Rückkopplung: entlang der Richtung d (1 = waagrecht, 0 = senkrecht) glätten, quer dazu schärfen, begrenzen, n-mal → Linienlabyrinth."""
    np = lazy_import("numpy", ["numpy"])
    for _ in range(n):
        y = 0
        if d.max() > 0:
            a = x
            for _q in range(4):
                a = _w_drei(a, 1)
            y = y + (a + (a - _w_drei(_w_drei(a, 0, 1, 0, 1), 0, 1, 1, 1)) * g) * d
        if d.min() < 1:
            b = x
            for _q in range(4):
                b = _w_drei(b, 0)
            y = y + (b + (b - _w_drei(_w_drei(b, 1, 1, 0, 1), 1, 1, 1, 1)) * g) * (1 - d)
        x = np.clip(.5 + (y + druck - .5) * 1.12, 0, 1)
    return x


def _w_feld(h, w, ox, oy, seed, block=1):
    """Weiches Zufallsfeld 0..1 mit ox×oy Knoten, wahlweise in Klötzen."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    g = np.random.default_rng(seed).random((int(oy) + 1, int(ox) + 1), np.float32)
    n = np.asarray(Image.fromarray(g).resize((max(2, w // block), max(2, h // block)), Image.BICUBIC), np.float32)
    return n if n.shape == (h, w) else np.asarray(Image.fromarray(n).resize((w, h), Image.NEAREST), np.float32)


def _w_wolken(h, w, ox, oy, seed):
    np = lazy_import("numpy", ["numpy"])
    y = sum(a * _w_feld(h, w, max(1, round(ox * 2 ** i)), max(1, round(oy * 2 ** i)), seed + i * 5) for i, a in enumerate((1, .6, .35))) / 1.95
    return np.clip((y - .5) * 2.1 + .5, 0, 1)


class WirkFlaeche:
    """Maske der ruhigsten großen Fläche, Bild für Bild. Bleibt bei derselben Fläche, solange nicht geschnitten wird."""

    def __init__(self):
        self.R, self.th, self.n = None, None, 0

    def __call__(self, img):
        np = lazy_import("numpy", ["numpy"])
        H, W = img.shape[:2]
        S = min(H, W)
        th = _fx_luma(img[::24, ::24])
        if self.th is not None and (th.shape != self.th.shape or float(np.abs(th - self.th).mean()) > .1):
            self.R = None
        self.th = th
        w, h = max(24, round(W * 108 / S)), max(24, round(H * 108 / S))
        s = _fx_resize(_w_weich(_fx_resize(img, W // 3, H // 3), S / 660.0), w, h)
        if self.R is None or self.n % 3 == 0:
            R = self.suche(s)
            self.R = R if self.R is None else .7 * self.R + .3 * R
        self.n += 1
        R = self.R
        if R.mean() < .06:                                   # keine ruhige Fläche da: die dunklen Stellen brechen auf
            y = _w_weich(_fx_luma(s), 2)
            m = np.clip((float(np.quantile(y, .42)) - y) / .06 + .5, 0, 1)
            return _fx_resize(m, W, H)
        g, g2 = _w_weich(R, 5) + 1e-4, _w_weich(R, 16) + 1e-4
        F, F2 = _w_weich(s * R[..., None], 5) / g[..., None], _w_weich(s * R[..., None], 16) / g2[..., None]
        a = np.clip(g * 6, 0, 1)[..., None]
        F = F * a + F2 * (1 - a)                             # wie die Fläche an jeder Stelle aussähe
        sig = .002 + 4 * float((((s - F) ** 2).sum(-1) * R).sum() / R.sum())
        d = ((_w_weich(_fx_resize(img, W // 2, H // 2), 1.2) - _fx_resize(F, W // 2, H // 2)) ** 2).sum(-1)
        nah = np.clip(_fx_resize(_w_weich(R, 9), W // 2, H // 2) * 5, 0, 1)
        m = _w_weich(np.exp(-d / (2 * sig)) * nah, 1.5)
        return _fx_resize(np.clip((m - .3) / .4, 0, 1), W, H)

    def suche(self, s):
        np = lazy_import("numpy", ["numpy"])
        h, w = s.shape[:2]
        b = _w_weich(s, 1.2)
        gx, gy = np.abs(np.diff(b, axis=1, append=b[:, -1:])).sum(-1), np.abs(np.diff(b, axis=0, append=b[-1:])).sum(-1)
        e = np.maximum(gx, gy) + _w_weich(np.abs(s - _w_weich(s, 3)).sum(-1), 2)
        ruhig = (e < max(.028, min(.075, float(np.quantile(e, .55))))).tolist()
        alt = self.R.tolist() if self.R is not None else None
        lab, n, best = [[0] * w for _ in range(h)], 0, (0.0, 0)
        for y0 in range(0, h, 3):
            for x0 in range(0, w, 3):
                if not ruhig[y0][x0] or lab[y0][x0]:
                    continue
                n += 1
                st, sy = [(y0, x0)], 0.0
                lab[y0][x0] = n
                while st:
                    y, x = st.pop()
                    sy += 1.3 - .9 * y / h + (1.5 * alt[y][x] if alt else 0.0)      # oben zählt mehr (Himmel), die bisherige Fläche bleibt
                    for yy, xx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                        if 0 <= yy < h and 0 <= xx < w and ruhig[yy][xx] and not lab[yy][xx]:
                            lab[yy][xx] = n
                            st.append((yy, xx))
                best = max(best, (sy, n))
        R = (np.array(lab) == best[1]).astype(np.float32) if n else np.zeros((h, w), np.float32)
        return np.clip(_w_weich(R, 2) * 3 - .9, 0, 1)        # kleine Löcher in der Fläche schließen


class Wirkung:
    """Ein Effekt über ein Stück: vor() der Reihe nach (merkt sich die Bilder davor), mal() darf nebeneinander laufen."""

    def __init__(self, art, farbe, W, H, fps=30.0, takt=None, text="", say=lambda m, *a: None, glas=None, n=0, schnitte=(), saat=0, kraft="", ende=False, hin=0, look="", masken=None):
        self.sanft, self.krass = kraft == "sanft", kraft == "krass"
        self.art, self.W, self.H, self.fps = art, W, H, fps
        self.farbe = fx_col(art, farbe)[0] if art in FX_COLS else farbe if farbe in WIRK_FARBEN[art] else WIRK_FARBEN[art][0]
        self.takt = sorted(float(t) for t in (takt or []))  # Schläge in Bildern ab Anfang
        self.text = re.sub(r"\s+", " ", text or "").strip().upper()
        self.fl = WirkFlaeche() if art == "riss" else None
        self.matte = (masken or Matte(say)) if art in WIRK_PERSON else None
        self.person = 0.0
        self.war, self.pal, self.k = [], None, 0              # für die Personen-Effekte aus dem Mini: Masken der letzten 0,8 s, Farben, Bildnummer
        self.z = None
        self.akz = Akzente(self.farbe, W, H, fps, n, schnitte, self.takt, saat, kraft, ende, hin, look) if art == "akzente" else None
        self.glas = self.glas_laden(glas) if art == "brechung" and glas else None      # [(ffmpeg-Eingabe, Filter)] des zweiten Clips

    def schlag(self, k):
        """(Nummer des Schlags, Bilder seit ihm, Bilder bis zum nächsten)."""
        T = self.takt
        n = sum(1 for t in T if t <= k + .5)
        if len(T) < 2:
            d = self.fps / 2.0
            return int(k // d), k % d, d
        if n == 0:
            d = max(4.0, T[1] - T[0])
            return -int((T[0] - k) // d) - 1, d - (T[0] - k) % d, d
        d = max(4.0, T[n] - T[n - 1] if n < len(T) else T[-1] - T[-2])
        return n + int((k - T[n - 1]) // d if n == len(T) else 0), (k - T[n - 1]) % d if n == len(T) else k - T[n - 1], d

    def vor(self, rgb):
        np = lazy_import("numpy", ["numpy"])
        if self.akz:
            return self.akz.mitte(rgb)
        if self.art in SZENE:
            return SZENE[self.art][0](self, rgb)
        if self.art == "gravur":
            m = self.matte(rgb)
            self.person = max(self.person, float(m.mean()))
            return m
        if self.matte:                                       # v3.8: Leuchten, Glitzer, Wärmebild, Nachzieher, Strahlen – dieselbe Rechnung wie im Mini (fx_video)
            m = self.matte(rgb)
            self.person = max(self.person, float(m.mean()))
            if self.matte.cut:
                self.war, self.pal = [], None
            self.war = (self.war + [m])[-6 * FX_EGAP:]
            if self.art == "echo" and (self.pal is None or self.k % 3 == 0):
                neu = fx_palette(rgb[::4, ::4].astype(np.float32) / 255.0, m[::4, ::4])
                self.pal = neu if self.pal is None else .85 * self.pal + .15 * neu
            self.k += 1
            return m, [self.war[-1 - FX_EGAP * q] for q in range(1, 7) if FX_EGAP * q < len(self.war)], self.pal
        if self.art == "riss":
            return self.fl(rgb.astype(np.float32) / 255.0)
        if self.art == "zeichen":
            self.z = self.zellen(rgb, self.z)
            return self.z
        if self.art == "bewegung":
            return self.spur(rgb)
        if self.art == "dreiton":                            # Schwarz und Weiß wandern langsam mit dem Bild mit, sonst pumpt es
            y = rgb[::12, ::12].mean(-1) / 255.0
            lo, hi = float(np.quantile(y, .06)), float(np.quantile(y, .97))
            hart = self.z is None or abs(lo - self.z[0]) + abs(hi - self.z[1]) > .25
            self.z = (lo, hi) if hart else (self.z[0] * .93 + lo * .07, self.z[1] * .93 + hi * .07)
            return self.z
        return None

    def mal(self, rgb, x, k):
        np = lazy_import("numpy", ["numpy"])
        img = rgb.astype(np.float32) / 255.0
        if self.art in SZENE:
            y = np.clip(SZENE[self.art][1](self, img, x, k), 0, 1)
            return img * .5 + y * .5 if self.sanft and self.art == "chrom" else y
        y = fx_frame(img, x[0], self.art, np.random.default_rng(7000 + k), k, x[1] if self.art == "echo" else None, self.farbe, x[2]) if self.art in FX_COLS else getattr(self, "_" + self.art)(img, x, k)
        if self.sanft and self.art != "brechung":             # das gefilmte Bild scheint durch
            y = img * .5 + np.clip(y, 0, 1) * .5
        return np.clip(y, 0, 1)

    def bild(self, rgb, x, k):
        """Fertiges Bild als uint8. Akzente lassen die meisten Bilder unangetastet."""
        np = lazy_import("numpy", ["numpy"])
        return self.akz.mal(rgb, x, k) if self.akz else (self.mal(rgb, x, k) * 255 + .5).astype(np.uint8)

    # ---- Brechung
    def glas_laden(self, glas):
        """Bis zu 3 s des zweiten Clips, klein – mehr Schärfe braucht das Glas nicht."""
        np = lazy_import("numpy", ["numpy"])
        w, h = max(16, int(self.W * 270 / min(self.W, self.H)) // 2 * 2), max(16, int(self.H * 270 / min(self.W, self.H)) // 2 * 2)
        r = subprocess.run([FFMPEG, "-v", "error"] + glas[0] + ["-an", "-vf", (glas[1] + "," if glas[1] else "") + "scale=%d:%d:flags=area" % (w, h), "-frames:v", str(int(3 * self.fps)),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        n = len(r) // (w * h * 3)
        return np.frombuffer(r[:n * w * h * 3], np.uint8).reshape(n, h, w, 3) if n else None

    def _brechung(self, img, _m, k):
        np = lazy_import("numpy", ["numpy"])
        H, W = img.shape[:2]
        S = min(H, W)
        if self.glas is None:
            g = _fx_resize(img, W // 4, H // 4)[::-1]        # kein zweiter Clip: das Bild selbst, auf dem Kopf
        else:
            n = len(self.glas)
            i = k % max(1, 2 * n - 2)                        # vor und zurück, ohne Sprung
            g = self.glas[i if i < n else 2 * n - 2 - i].astype(np.float32) / 255.0
        g = _w_weich(g, 3)
        g = g - _w_weich(g, min(g.shape[:2]) * .22)          # nur die Formen zählen, nicht wie hell der Clip insgesamt ist
        g = _fx_resize(np.clip(g / (4.2 * g.std((0, 1)) + .02), -.6, .6), W, H)
        _, seit, _d = self.schlag(k)
        hub = (.011 if self.sanft else .05 if self.krass else .024) * (.8 + .85 * float(np.exp(-seit / (self.fps * .16)))) * S
        dx, dy = (np.round(g[..., c] * 14) / 14 * hub for c in (0, 2))      # die Stufen ergeben die Splitter
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        for _ in range(5):
            i, j = np.clip(yy, 0, H - 1).astype(np.int32), np.clip(xx, 0, W - 1).astype(np.int32)
            xx, yy = xx + dx[i, j], yy + dy[i, j]
        rand = lambda v, n: (n - 1) - np.abs(np.mod(v, 2 * (n - 1)) - (n - 1))      # am Rand gespiegelt
        aus = [img[rand(yy, H).astype(np.int32), rand(xx + o * S * .003, W).astype(np.int32), c] for c, o in ((0, 1), (1, 0), (2, -1))]
        return np.stack(aus, -1)

    # ---- Bewegung
    def spur(self, rgb):
        np = lazy_import("numpy", ["numpy"])
        W, H = self.W // 2, self.H // 2
        a = _w_weich(_fx_resize(rgb.astype(np.float32) / 255.0, W, H), min(W, H) / 220.0)
        alt, sp = self.z if self.z is not None else (a, np.zeros_like(a))
        d = np.abs(a - alt)
        korn = min(.05, 3.2 * float(np.median(d[::8, ::8])))        # Korn vom Look oder von einer dunklen Aufnahme ist keine Bewegung
        schnitt = float(d[::8, ::8].mean()) > .16            # harter Schnitt: kein Blitz, Spur neu anfangen
        sp = np.zeros_like(sp) if schnitt else np.maximum(np.clip((d - max(.012, korn)) * 6, 0, 1.3), sp * (.93 if self.krass else .86) - .004)
        self.z = (a, sp)
        return sp

    def _bewegung(self, img, sp, k):
        np = lazy_import("numpy", ["numpy"])
        H, W = img.shape[:2]
        _, seit, _d = self.schlag(k)
        puls = (1.9 if self.krass else 1) + .35 * float(np.exp(-seit / (self.fps * .14)))
        gl = _w_weich(sp, min(sp.shape[:2]) * .02)
        s, y = _fx_resize(np.clip(sp + .5 * gl, 0, 2), W, H), _fx_luma(img)[..., None]
        if self.farbe == "szene":
            h = s
        else:
            e = _fx_luma(s)
            h = _fx_glut(np.clip(e * 1.1, 0, 1)) if self.farbe == "glut" else e[..., None] * np.array((1, .95, .86) if self.farbe == "weiss" else (.25, 1., .4), np.float32)
        return 1 - (1 - np.clip(y * y * .18, 0, 1)) * np.exp(-1.5 * puls * np.clip(h, 0, 3))

    # ---- Dreiton
    def _dreiton(self, img, z, k):
        np = lazy_import("numpy", ["numpy"])
        _, seit, _d = self.schlag(k)
        y = (img.mean(-1) - z[0]) / max(.15, z[1] - z[0])
        y = np.clip(y + (.42 if self.krass else .10) * float(np.exp(-seit / (self.fps * .12))), 0, 1)[..., None]      # auf dem Schlag kurz mehr Licht
        f = np.array(_DREI[self.farbe], np.float32)
        a, b = np.clip((y - .16) / .26, 0, 1), np.clip((y - .56) / .24, 0, 1)                # breite Farbfläche in der Mitte
        a, b = a * a * (3 - 2 * a), b * b * (3 - 2 * b)
        return f * a * (1 - b) + np.array((1, .98, .94), np.float32) * b

    # ---- Riss
    def _riss(self, img, m, k):
        np = lazy_import("numpy", ["numpy"])
        H, W = img.shape[:2]
        f = min(W, H) / 360.0                                # immer gleich grob, egal wie groß das Video ist
        h, w = int(round(H / f)), int(round(W / f))
        nr, seit, d_ = self.schlag(k)
        S = 100 + (2 * nr + (1 if seit >= d_ / 2 else 0)) * 31   # springt auf jeden halben Schlag um
        s = _fx_luma(_fx_resize(img, w, h))
        lo = _w_weich(s, w * .05)
        d = (_w_feld(h, w, 6, 7, S) + .12 * (_w_feld(h, w, 24, 24, S + 1, 8) - .5) > .5).astype(np.float32)
        vorhang, quer = _w_wolken(h, w, 14 * w / 360, 3 * h / 360, S + 2), _w_wolken(h, w, 3 * w / 360, 16 * h / 360, S + 3)
        Z = .55 * (vorhang * (1 - d) + quer * d) + .45 * _w_wolken(h, w, 3, 3 * h / w, S + 4)
        x = np.clip(.5 + (s - lo) * 7 + (Z - .5) * .9 + (np.random.default_rng(S).random((h, w), np.float32) - .5) * .4, 0, 1)
        x = _w_linien(x, d, 8, (Z - .5) * .26)
        li = np.clip((_w_wolken(h, w, 5, 5, S + 6) - .42) * 5, 0, 1)
        sch = np.clip((_w_feld(h, w, 7, 8, S + 7) - .5) * 6, 0, 1)
        v = x
        for r in (10, 6):
            v = np.where(d > .5, _w_kasten(v, r, 1), _w_kasten(v, r, 0))
        x = x * (1 - sch) + v * sch
        hub = .12 * float(np.exp(-seit / (self.fps * .12)))   # auf dem Schlag kurz heller
        p = np.clip((_w_wolken(h, w, 3, 3, S + 9) - .7) * 9 + (x - .5) * 1.5, 0, 1)
        A, B = _RISS_FARBEN[self.farbe]
        st, aus = (0, .28, .55, .8, 1.), []
        for i, o in ((0, 1), (1, 0), (2, -1)):                # Farbsaum
            q = np.clip(Z * 1.25 - .12 + hub + (np.roll(x, o, 1) - .5) * (.25 + .95 * li), 0, 1)
            ya, yb = (np.interp(q, st, [c[i] for c in _RISS_RAMPE[n]]).astype(np.float32) for n in (A, B))
            aus.append(ya * (1 - p) + yb * p)
        if self.krass:                                        # reißt auch da auf, wo keine ruhige Fläche ist
            m = np.maximum(m, _fx_resize(np.clip((_w_wolken(h, w, 3, 4, S + 12) - .42) * 7, 0, 1), W, H))
        X, M = _fx_resize(np.stack(aus, -1), W, H), m[..., None]
        gl = _fx_resize(_w_weich(_fx_resize(X * M, w, h), 11), W, H)
        y = img * (1 - M) + X * M
        return 1 - (1 - y) * (1 - gl * (1 - M) * .45)

    # ---- Lichtpunkte
    def _punkte(self, img, _m, k):
        np = lazy_import("numpy", ["numpy"])
        H, W = img.shape[:2]
        S, c = float(min(W, H)), np.array((.5, .46), np.float32)
        key = ("pk", H, W)
        if key not in _FXF:
            g, n = np.random.default_rng(5), int(W * H / 3.6)
            _FXF[key] = g.random((n, 2), np.float32), g.random(n, np.float32), g.random(n, np.float32), g.random(n, np.float32)
        P, ph, r1, r2 = _FXF[key]
        klein = _fx_resize(img, W // 2, H // 2)
        y2 = _fx_luma(klein)
        weit = _w_weich(y2, S * .025)
        det = np.abs(y2 - _w_weich(y2, S * .003))
        # Licht und Kanten ziehen Punkte an, Flächen bleiben dunkel
        gew = np.clip(np.clip(y2 / (weit + .10) - .62, 0, 1) ** 1.4 * (.22 + y2) + np.clip(det / (weit + .12) - .05, 0, 1) * 1.1, 0, 1)
        h2, w2 = y2.shape
        fl = (ph + k / (2.5 * self.fps)) % 1.
        q = c + (P * 1.1 - .05 - c) * (2. ** (fl * 1.5 - .5))[:, None]
        ok = (q > 0).all(1) & (q < 1).all(1)
        q, fl, r1, r2 = q[ok], fl[ok], r1[ok], r2[ok]
        w = gew[(q[:, 1] * h2).astype(np.int32), (q[:, 0] * w2).astype(np.int32)]
        da = r1 < np.clip(w * 1.7 + .01, 0, 1)
        q, w, r, fl = q[da], w[da], r2[da], fl[da]
        col = klein[(q[:, 1] * h2).astype(np.int32), (q[:, 0] * w2).astype(np.int32)]
        col = col / (col.max(1, keepdims=True) + .08)
        gr = _fx_luma(col)[:, None]
        col = np.clip(gr + (col - gr) * 1.7, 0, 1.3) if self.farbe == "szene" else (.35 + .65 * gr) * np.array(WIRK_TON[self.farbe], np.float32)
        col = .22 + .85 * col if self.farbe == "szene" else col
        _, seit, _d = self.schlag(k)
        puls = float(np.exp(-seit / (self.fps * .14)))        # auf dem Schlag heller und längere Striche
        a = ((.18 + .85 * w) * (.25 + .75 * r ** 2) + (r > .994) * 2.6 * (.3 + w)) * np.clip(np.minimum(fl, 1 - fl) * 6, 0, 1) * (2.4 + 1.0 * puls)
        d = (q - c) * np.array([W, H], np.float32)
        ab = np.hypot(d[:, 0], d[:, 1])
        lang = ab / S * (.2 if self.krass else .08) * (.4 + .9 * r) * (1 + .5 * puls)     # Anteil am Weg zur Mitte: Strich nach außen
        a = a / (1 + ab / S * 2.6)
        n = 14
        lp = np.clip(np.ceil(lang * S / 2.5), 1, n).astype(np.int32)
        idx, wert = [], [[], [], []]
        for j in range(n):
            s_ = lp > j
            if not s_.any():
                break
            t = j / lp[s_].astype(np.float32)
            p = c + (q[s_] - c) * (1 - lang[s_] * t)[:, None]
            xx, yy = p[:, 0] * W - .5, p[:, 1] * H - .5
            x0, y0 = np.floor(xx).astype(np.int32), np.floor(yy).astype(np.int32)
            fx, fy = xx - x0, yy - y0
            e = (a[s_] * (1 - t) ** .7)[:, None] * col[s_]
            for ox, oy, g in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
                idx.append(np.clip(y0 + oy, 0, H - 1) * W + np.clip(x0 + ox, 0, W - 1))
                for i in range(3):
                    wert[i].append(e[:, i] * g)
        idx = np.concatenate(idx)
        out = np.stack([np.bincount(idx, np.concatenate(v), H * W).astype(np.float32).reshape(H, W) for v in wert], -1)
        gl = _w_weich(out, S * .003) * .7 + _fx_resize(_w_weich(_fx_resize(np.clip(out - .25, 0, 3), W // 3, H // 3), S * .006), W, H) * 1.6
        grund = _fx_resize(_w_weich(klein, S * .003) * (np.clip(weit * 1.2, 0, 1) * .13)[..., None], W, H)
        return 1 - np.exp(-1.7 * (grund + out * 1.15 + gl * .8))

    # ---- Zeichen
    def zellen(self, rgb, alt):
        """Je Zelle Farbe, Helligkeit und Strichrichtung, über die Bilder beruhigt."""
        np = lazy_import("numpy", ["numpy"])
        H, W = rgb.shape[:2]
        cw = max(4, int(round(min(W, H) / (72.0 if self.krass else 126.0))))
        ch = int(round(cw * 1.6))
        nx, ny = -(-W // cw), -(-H // ch)
        g = _fx_resize(rgb.astype(np.float32) / 255.0, nx * 3, ny * 3)
        y = _w_weich(_fx_luma(g), 1.5)
        gx, gy = (np.roll(y, -1, 1) - np.roll(y, 1, 1)) / cw, (np.roll(y, -1, 0) - np.roll(y, 1, 0)) / ch
        gx[:, [0, -1]] = gy[[0, -1]] = 0
        T = np.stack([gx * gx - gy * gy, 2 * gx * gy, gx * gx + gy * gy], -1) * 1e3
        T = _w_weich(T, 3) + .25 * _w_weich(T, 14)               # nah genau, sonst der große Verlauf: es bleibt immer eine Richtung
        T = T[1::3, 1::3]
        F = g.reshape(ny, 3, nx, 3, 3).mean((1, 3))
        cut = alt is None or alt[0].shape != F.shape or float(np.abs(alt[0] - F).mean()) > .1
        if not cut:
            F, T = .55 * F + .45 * alt[0], .3 * T + .7 * alt[1]
        return F, T, cw, ch

    def atlas(self, cw, ch):
        """Zeichen als Masken: 16 Strichrichtungen in 3 Dicken, Punkt, leer, dann Buchstaben."""
        np = lazy_import("numpy", ["numpy"])
        from PIL import Image, ImageDraw
        abc = "ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÜß0123456789!?.,'-"
        key = ("za", cw, ch)
        if key not in _FXF:
            q, G = 6, []
            Y, X = np.mgrid[0:ch * q, 0:cw * q].astype(np.float32) / q
            X, Y = X - cw / 2.0 + .08, Y - ch / 2.0 + .08
            fein = lambda a: a.reshape(ch, q, cw, q).mean((1, 3))
            for dick in (.07, .11, .16):
                for i in range(16):
                    al = np.pi * i / 16
                    ab = np.abs(X * np.sin(al) - Y * np.cos(al))
                    G.append(fein(np.clip((dick * cw - ab) * q / 1.5 + .5, 0, 1)))
            G.append(fein(np.clip((.13 * cw - np.hypot(X, Y)) * q / 1.5 + .5, 0, 1)))
            G.append(np.zeros((ch, cw), np.float32))
            f = font_load("mono", int(ch * q * .86))
            for z in abc:
                im = Image.new("L", (cw * q, ch * q))
                ImageDraw.Draw(im).text((cw * q / 2, ch * q / 2), z, font=f, fill=255, anchor="mm")
                G.append(fein(np.asarray(im, np.float32) / 255.0))
            _FXF[key] = np.stack(G).astype(np.float32)
        return _FXF[key], abc

    def _zeichen(self, img, z, k):
        np = lazy_import("numpy", ["numpy"])
        F, T, cw, ch = z
        ny, nx = F.shape[:2]
        G, abc = self.atlas(cw, ch)
        Y = _fx_luma(F)
        lo, hi = float(np.quantile(Y, .03)), float(np.quantile(Y, .97))
        weit = _w_weich(Y, nx * .08)
        t = np.clip((Y - lo) / max(.12, hi - lo) + (Y - weit) * 1.1, 0, 1)
        al = .5 * np.arctan2(T[..., 1], T[..., 0]) + np.pi / 2       # entlang der Kante, nicht quer dazu
        ri = np.round(al / np.pi * 16).astype(int) % 16
        dick = np.clip((t * 3.2).astype(int), 0, 2)
        nr = dick * 16 + ri
        st = np.random.default_rng(4).random((ny, nx), np.float32)
        nr = np.where(t < .10 + .10 * st, 48, nr)
        nr = np.where(t < .035 + .05 * st, 49, nr)
        tw = _w_weich(t, 1.5)
        hell = tw > max(.66, float(np.quantile(tw, .8)))       # höchstens ein Fünftel des Bilds, in zusammenhängenden Stellen, damit man es lesen kann
        wort = (self.text or "REELATION") + "  "
        code = np.array([50 + abc.index(c) if c in abc else 49 for c in wort.replace("ß", "ß")])
        jj, ii = np.mgrid[0:ny, 0:nx]
        lauf = code[(ii + jj * 17 + int(k // max(1, round(self.fps / 10)))) % len(code)]     # die Wörter laufen durch die hellen Stellen
        nr = np.where(hell, lauf, nr)
        mx = F.max(-1, keepdims=True)
        if self.farbe == "szene":
            y = Y[..., None]
            col = np.clip(y + (F - y) * 1.9, 0, None)
            col = col / (col.max(-1, keepdims=True) + .06)
        elif self.farbe == "rot":                              # warmes Rot, kalte Stellen bleiben kühl, das Licht wird cremeweiß
            kalt = np.clip((F[..., 2:] - F[..., :1]) / (mx + .05) * 3 - .15, 0, 1) * np.clip(t[..., None] * 2 - .5, 0, 1)
            u = t[..., None]
            warm = np.array([1, .13, .05], np.float32) * (1 - u) + np.array([1, .62, .3], np.float32) * u
            col = warm * (1 - kalt) + np.array([.45, .8, .85], np.float32) * kalt
            col = np.where(u > .8, col * .4 + np.array([1, .93, .78], np.float32) * .6, col)
        else:
            col = np.zeros_like(F) + np.array((.35, 1., .5) if self.farbe == "gruen" else (1., .97, .9), np.float32)
        # je Takt ein Lichtring von der hellsten Stelle aus
        sn, seit, d = self.schlag(k)
        u = ((sn % 4) + seit / d) / 4.0
        b = _w_weich(Y, nx * .05)
        cy, cx = np.unravel_index(int(np.argmax(b * (1 - .3 * np.hypot(ii / nx - .5, jj / ny - .5)))), b.shape)
        weg = np.hypot((ii - cx) * cw, (jj - cy) * ch) / float(min(self.W, self.H))
        ring = np.exp(-((weg - 1.5 * u) / .075) ** 2) * (1 - u)
        kraft = (.16 + 1.0 * t ** .9) * (1 + 1.5 * ring)
        farbe = col * kraft[..., None]
        H, W = self.H, self.W
        M = G[nr].transpose(0, 2, 1, 3).reshape(ny * ch, nx * cw)[:H, :W]
        gross = lambda a: np.repeat(np.repeat(a, ch, 0), cw, 1)[:H, :W]
        out = gross(farbe) * M[..., None]
        fond = _fx_resize(_w_weich(col * (t ** 1.3 * (1 + 1.2 * ring))[..., None], 1.5), W, H)       # Licht hinter den Zeichen
        return 1 - (1 - np.clip(out * 1.15, 0, 1)) * (1 - np.clip(fond * .2, 0, 1))

    # ---- Gravur
    def _gravur(self, img, m, k):
        np = lazy_import("numpy", ["numpy"])
        H, W = img.shape[:2]
        f = min(W, H) / 540.0
        h, w = int(round(H / f)), int(round(W / f))
        s, mm = _fx_luma(_fx_resize(img, w, h)), _fx_resize(m, w, h)
        S = min(w, h)
        g = _w_weich(mm, S * .06) + 1e-3
        lo = _w_weich(s * mm, S * .06) / g
        r = np.clip((_w_weich(s, 1.2) - lo) / (.3 * lo + .05), -1, 1)
        fein = np.clip((s - _w_weich(s, 2.5)) / (lo + .08) * 1.2, -.5, .5)
        x = np.clip(.5 + fein + (np.random.default_rng(3).random((h, w), np.float32) - .5) * .45, 0, 1)
        x = _w_linien(x, np.ones((h, w), np.float32), 6, np.clip(r * .22, -.22, .17), 2.2)
        x = _fx_resize(x, W, H)[..., None]
        M = m[..., None]
        e = np.clip((M - _w_weich(m, S * f * .006)[..., None]) * 2.4, 0, 1)
        X = .03 + .94 * x
        if self.farbe == "szene":                             # kräftige Farben scheinen durch die Linien
            mx = img.max(-1, keepdims=True)
            sat = _w_weich((mx - img.min(-1, keepdims=True))[..., 0] / (mx[..., 0] + .12), 8)[..., None]
            t = np.clip((sat - .42) * 5, 0, 1) * .9
            X = X * (1 - t) + X * img / (mx + .03) * t
        return img * (1 - M) + X * (1 - .75 * e) * M


def wirk_wahl(x, mini=False):
    """Angabe aus der Oberfläche/dem Rezept → (Art, Farbe) oder None (dann gilt Datamosh)."""
    a = x.get("a") if isinstance(x, dict) else None
    if a in FX_COLS and not mini:                         # v3.8: Personen-Effekte auch bei Video + Text; im Mini rechnet sie der Bildmotor
        return a, fx_col(a, x.get("c"))[0]
    if a not in WIRK_FARBEN:
        return None
    return a, x.get("c") if x.get("c") in WIRK_FARBEN[a] else WIRK_FARBEN[a][0]


def wirk_text(caps):
    return " ".join(str(c.get("t") or "").replace("/", " ") for c in caps or [] if isinstance(c, dict))[:1500]


class WirkBilder:
    """Rechnet n Bilder und gibt sie als yuv420p über stdout – benutzt wie der Dekoder in mosh_video()/mosh_stueck()."""

    def __init__(self, ein, vf, n, W, H, fps_txt, w, farben, aus=None):
        self.w, self.n, self.gr, self.halt = w, n, W * H * 3, False
        self.rd = subprocess.Popen([FFMPEG, "-v", "error"] + ein + ["-an", "-vf", (vf + "," if vf else "") + "scale=%d:%d:flags=lanczos,setsar=1" % (W, H), "-frames:v", str(n),
                                    "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
        m7 = "bt709" if "bt709" in farben else "bt601"
        self.wr = subprocess.Popen([FFMPEG, "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", fps_txt, "-i", "-", "-vf",
                                    ("scale=%d:%d:flags=area," % aus if aus and aus != (W, H) else "") + "scale=out_color_matrix=%s:out_range=%s,format=yuv420p" % (m7, "pc" if "pc" in farben else "tv"), "-f", "rawvideo", "-"],
                                   stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.stdout, self.form, self.fehler = self.wr.stdout, (H, W, 3), None
        threading.Thread(target=self.lauf, daemon=True).start()

    def lauf(self):
        np = lazy_import("numpy", ["numpy"])
        from concurrent.futures import ThreadPoolExecutor
        from collections import deque
        n = max(2, min(8, (os.cpu_count() or 4) - 1))
        try:
            with ThreadPoolExecutor(n) as pool:
                todo = deque()
                for k in range(self.n):
                    b = self.rd.stdout.read(self.gr)
                    if len(b) < self.gr or self.halt:
                        break
                    a = np.frombuffer(b, np.uint8).reshape(self.form)
                    x = self.w.vor(a)
                    todo.append(pool.submit(lambda a, x, k: self.w.bild(a, x, k).tobytes(), a, x, k))
                    while len(todo) > n:
                        self.wr.stdin.write(todo.popleft().result())
                while todo and not self.halt:
                    self.wr.stdin.write(todo.popleft().result())
        except (OSError, ValueError) as e:
            self.fehler = None if self.halt else e
        except Exception as e:  # noqa
            self.fehler = e
        finally:
            if hasattr(self.w, "zu"):
                self.w.zu()
            if self.fehler:
                logline("WIRKUNG FEHLER: %r" % (self.fehler,))
            try:
                self.wr.stdin.close()
            except OSError:
                pass

    def poll(self):
        return None

    def kill(self):
        self.halt = True
        for p in (self.rd, self.wr):
            if p.poll() is None:
                p.kill()

    def wait(self):
        self.rd.wait()
        return self.wr.wait()


def wirk_bild(frames, art, farbe, text=""):
    """Standbild-Vorschau fürs Mini (JPEG), wie fx_preview()."""
    from PIL import Image
    import io
    H, W = frames[-1].shape[:2]
    w = Wirkung(art, farbe, W, H, text=text, n=60)
    for f in frames:
        x = w.vor(f)
    bio = io.BytesIO()
    Image.fromarray(w.bild(frames[-1], x, 3 if farbe == "negativ" else 7)).save(bio, "JPEG", quality=88)
    return bio.getvalue()
