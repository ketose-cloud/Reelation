# ---------------------------------------------------------------- Akzente (v2.92)
# Nachricht 27.12. + Aufnahme: „so subtle … von der Unterschiedlichkeit, was man so machen kann“. Im Beispiel läuft das Bild fast immer sauber, nur auf
# einem Schnitt oder Schlag passiert für eine halbe Sekunde etwas, und jedes Mal etwas anderes. Genau das ist hier ein „Akzent“:
#   zug     – das Bild reißt am Motiv auf und zieht es in die Breite (aus dem Auto wird eine Stretchlimo), dann federt es zurück
#   hoch    – alles über dem Motiv schmiert in Säulen nach oben und wächst wieder ins richtige Bild
#   linse   – Wölbung und Wellen über den Schnitt, die ausfedern
#   stoss   – Zoom-Unschärfe und überstrahltes Licht über den Schnitt
#   negativ – ein paar Bilder Schwarzweiß umgekehrt, kippt kurz vor dem Schnitt um
#   tafel   – das Bild wird schmal, daneben läuft es grau weiter
#   roehre  – gut eine Sekunde abgefilmter Bildschirm, über den Schnitt hinweg
# „mix“ nimmt bei jedem Treffer den nächsten. Dazwischen bleibt das Bild unverändert (bitgleich bis auf das Kodieren).
AKZ_ARTEN = ("zug", "linse", "stoss", "hoch", "negativ", "tafel", "roehre")
AKZ_WAHL = ("punch", "blitz", "leck", "schwenk", "fahrt", "unscharf", "glitch", "zug", "hoch", "linse", "negativ", "roehre")      # v2.98: was es zum Setzen gibt; „Schmal“ sah nach angeschnittenem Bild aus
AKZ_HALTEN = ("negativ", "roehre")      # auf einem ganzen Clip durchgehend, die anderen dort alle paar Schläge
AKZ_NAMEN = {"zug": "Dehnen", "linse": "Linse", "stoss": "Stoß", "hoch": "Säulen", "negativ": "Negativ", "tafel": "Schmal", "roehre": "Bildschirm", "schwenk": "Reißschwenk", "unscharf": "Unschärfe",
             "blitz": "Blitz", "glitch": "Glitch", "punch": "Zoom-Punch", "fahrt": "Zoom", "leck": "Licht-Leck"}
AKZ_VOR = 4                   # so viele Bilder vor dem Schnitt holt er schon aus (bei 30 Bildern/s)
AKZ_VORN = {"leck": 14}       # Ausnahmen: Das Licht zieht schon vorher auf
AKZ_LANG = {"zug": .95, "hoch": .85, "linse": .8, "stoss": .3, "negativ": .2, "tafel": .75, "roehre": .95, "schwenk": .36, "unscharf": .5,
            "blitz": .24, "glitch": .3, "punch": .4, "fahrt": .3, "leck": .5}      # Sekunden nach dem Treffer
AKZ_PAUSE = 1.25              # Sekunden bis zum nächsten Treffer mitten in einer Einstellung


def akz_vor(art):
    return AKZ_VORN.get(art, AKZ_VOR)


def akz_treffer(n, fps, schnitte, takt, mix, start=0):
    """Wo es passiert: [(Bild, Art)]. Auf jedem Schnitt; in langen Einstellungen zusätzlich selten auf einem Schlag."""
    pause, T = AKZ_PAUSE * fps, []
    for s in sorted({int(s) for s in schnitte if 0 <= s < n - 2}) or [0]:
        if not T or s - T[-1] >= .7 * fps:                 # schnelle Schnittfolge: nicht jeder Schnitt
            T.append(s)
    aus = list(T)
    for a, b in zip(T, T[1:] + [n]):
        letzt = a
        for t in takt:
            if t - letzt >= 2 * pause and b - t >= pause:      # höchstens alle zweieinhalb Sekunden
                aus.append(int(round(t)))
                letzt = t
    reihe = [a for a in AKZ_ARTEN if a != "tafel"]
    return [(t, reihe[(start + i) % len(reihe)] if mix == "mix" else mix) for i, t in enumerate(sorted(aus))]


def akz_passt(art, m):
    """Sieht die Art auf so einem Bild nach etwas aus? m = color_stats() der Einstellung (y Helligkeit, sy Kontrast, sat Farbigkeit)."""
    if not m:
        return True
    if art in ("stoss", "fahrt"):
        return m["y"] < .62                               # ein helles Bild wird nur eine weiße Fläche
    if art == "roehre":
        return m["y"] < .62 and m["sat"] > .05            # lebt von der Farbe
    if art == "hoch":
        return m["sy"] > .11                              # ohne Unterschiede im Bild sind die Säulen eine graue Wand
    if art == "negativ":
        return m["sy"] > .08
    return True


def akz_bild(m, vor):
    """Für „Passend“: Akzente sitzen auf jedem Schnitt ganz gut, aber nie so gut wie ein Effekt, der genau zum Bild passt. → (Punkte, Grund)"""
    return (.55 if vor else .38), ""


def akz_grund(w_, note, g):
    return " · ".join(x for x in (AKZ_NAMEN[w_[1]], note("akzente", g[0])[2]) if x)


def akz_stellen(picks, grid, drop, stufe, art, note=None, fps=30):
    """Video + Text, Squash: jeder Treffer ist eine eigene kurze Stelle [(erstes Bild, Ende-Bild, ("akzente", Art), [Schnitt])] wie bei mosh_stellen().
    Drop = einer, Öfter = alle paar Sekunden einer, Immer = auf jedem Schnitt, der Luft lässt,
    Passend = wie Öfter, aber nur, wo auch der Song einen Grund gibt (note = passt_mass())."""
    F = [0]
    for p in picks:
        F.append(F[-1] + int(round(p["L"] * fps)))
    N = F[-1]
    downs = [int(round(b * fps)) for b in (grid or {}).get("downs") or []]
    fremd = [F[i] for i in range(1, len(picks)) if picks[i].get("path") != picks[i - 1].get("path")]
    von = [f for f in (fremd or F[1:-1]) if 12 <= f <= N - 15]
    if len(von) < 2:                                      # ein Clip am Stück: auf den Taktanfängen
        von = sorted(set(von) | {d for d in downs if fps < d < N - fps}) or list(range(2 * fps, N - fps, 4 * fps))
    if not von:
        return []
    eins = lambda f: bool(downs) and min(abs(f - d) for d in downs) <= 4
    D = int(round(drop * fps)) if drop else 0
    haupt = min(von, key=lambda f: abs(f - D)) if D and min(abs(f - D) for f in von) <= 45 else min(von, key=lambda f: abs(f - .45 * N) + (0 if eins(f) else 45))
    if note and (stufe == "passt" or not D):
        haupt = max(von, key=lambda f: note(f)[0] * (1.0 if 20 <= f <= N - 40 else .5))
    T = [haupt]
    if stufe != "drop":
        luft = (1.3 if stufe == "voll" else 4.0) * fps
        for f in von if stufe == "voll" else sorted(von, key=(lambda f: (-note(f)[0], f)) if note else lambda f: (not eins(f), f)):
            if stufe == "passt" and note(f)[0] < .55 * note(f)[1]:
                continue
            if all(abs(f - t) >= luft for t in T):
                T.append(f)
    T.sort()
    if art == "mix":                                      # erst die, die noch nicht dran waren und zum Bild passen; hängt nur an Schnitt und Farbmessung aus dem Rezept
        r, arten = random.Random(zlib.crc32(repr((N, len(picks), os.path.basename(str(picks[0].get("path"))), round(float(picks[0].get("start") or 0), 1))).encode())), []
        for t in T:
            m = picks[max(0, bisect.bisect_right(F, t + 2) - 1) if t + 2 < N else -1].get("cstat")
            reihe = [a for a in r.sample(AKZ_ARTEN, len(AKZ_ARTEN)) if a != "tafel" and (not arten or a != arten[-1])]
            gut = [a for a in reihe if akz_passt(a, m)]
            arten.append(min(gut or reihe, key=arten.count))
    else:
        arten = [art] * len(T)
    aus = []
    for i, (t, a) in enumerate(zip(T, arten)):
        ende = min(N, t + int(math.ceil(AKZ_LANG[a] * fps)) + 1, T[i + 1] - AKZ_VOR if i + 1 < len(T) else N)
        aus.append((max(0, t - AKZ_VOR), ende, ("akzente", a), [t]))
    return aus


def _akz_feder(u, halt, tau, hz):
    """1 bis `halt`, danach gedämpft auf 0 schwingen (u in Sekunden)."""
    if u <= halt:
        return 1.0
    v = u - halt
    return math.exp(-v / tau) * math.cos(2 * math.pi * hz * v)


def _akz_netz(img, f, kachel=18):
    """Bild verziehen: f(X, Y) → Quelle, alles in Bildpunkten. Über den Rand hinaus gespiegelt. PIL rechnet je Kachel in C."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    H, W = img.shape[:2]
    nx, ny = max(2, round(W / kachel)), max(2, round(H / kachel))
    gx, gy = np.round(np.linspace(0, W, nx + 1)).astype(int), np.round(np.linspace(0, H, ny + 1)).astype(int)
    X, Y = np.meshgrid(gx.astype(np.float64), gy.astype(np.float64))
    U, V = f(X, Y)
    p = [int(min(max(0, -q.min() + 2, q.max() - m + 2), m - 1)) for q, m in ((V, H), (U, W))]
    U, V = np.clip(U, -p[1], W + p[1]) + p[1], np.clip(V, -p[0], H + p[0]) + p[0]
    q = np.pad(img, ((p[0], p[0]), (p[1], p[1]), (0, 0)), mode="reflect") if max(p) else img
    netz = [((int(gx[i]), int(gy[j]), int(gx[i + 1]), int(gy[j + 1])),
             (U[j, i], V[j, i], U[j + 1, i], V[j + 1, i], U[j + 1, i + 1], V[j + 1, i + 1], U[j, i + 1], V[j, i + 1])) for j in range(ny) for i in range(nx)]
    return np.asarray(Image.fromarray(q).transform((W, H), Image.MESH, netz, Image.BILINEAR))


def _akz_wisch(img, cx, cy, zoom, dx=0.0, dy=0.0, weg=0.0):
    """weg = so weit ist das Bild dabei zur Seite gefahren. Bewegungsunschärfe auf halber Größe: zoom = Fahrt in die Tiefe, dx/dy = Reißen (Anteile). → uint8 in voller Größe"""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    H, W = img.shape[:2]
    w, h, n = W // 2, H // 2, 36 if weg else 22 if dx or dy else 14
    im, s = Image.fromarray(img).resize((w, h), Image.BOX), np.zeros((h, w, 3), np.uint16)
    for i in range(n):
        t = i / (n - 1.0)
        z = 1 / (1 + zoom * t)
        x0, y0 = cx * w * (1 - z) + (dx * (t - .5) + weg) * w, cy * h * (1 - z) + dy * h * (t - .5)
        x0, y0 = min(max(x0, 0), w * (1 - z)) if z < 1 and not dx else x0, min(max(y0, 0), h * (1 - z)) if z < 1 and not dy else y0
        s += np.asarray(im.transform((w, h), Image.AFFINE, (z, 0, x0, 0, z, y0), Image.BILINEAR)) if not (dx or dy or zoom < 0) else _akz_rand(im, z, x0, y0)
    return np.asarray(Image.fromarray((s // n).astype(np.uint8)).resize((W, H), Image.BICUBIC))


def _akz_rand(im, z, x0, y0):
    """Wie AFFINE, aber mit gespiegeltem Rand (sonst zieht das Reißen Schwarz herein)."""
    np = lazy_import("numpy", ["numpy"])
    w, h = im.size
    xx, yy = (np.arange(w) * z + x0).astype(int), (np.arange(h) * z + y0).astype(int)
    r = lambda v, n: (n - 1) - np.abs(np.mod(v, 2 * (n - 1)) - (n - 1))
    return np.asarray(im)[r(yy, h)][:, r(xx, w)]


def _akz_licht(img, a):
    """Überstrahlen: erst laufen die Lichter zu, dann alles. Helle Bilder brauchen weniger, sonst ist es nur eine weiße Fläche."""
    np = lazy_import("numpy", ["numpy"])
    a = a * min(1.0, max(.25, 1.45 - 2.1 * float(img[::16, ::16].mean()) / 255.0))
    v = np.arange(256) / 255.0
    return np.clip((v + a * 1.6 * v ** 1.5 + a * a * .55) * 255, 0, 255).astype(np.uint8)[img]


class Akzente:
    """Eigener Teil von `Wirkung`: rechnet nur um die Treffer herum, sonst geht das Bild unverändert durch."""

    def __init__(self, art, W, H, fps, n, schnitte, takt, start=0, kraft="", ende=False, hin=0, look=""):
        self.W, self.H, self.fps = W, H, float(fps)
        self.s = {"sanft": .5, "krass": 1.6}.get(kraft, 1.0)
        self.T = akz_treffer(n, self.fps, schnitte, takt, art, start)
        self.look, self.start = look, start
        self.ende, self.n, self.hin = ende, n, hin or 1        # ende = baut sich bis zum letzten Bild auf; hin = Richtung des Reißschwenks
        if ende:
            self.T = [(n, art)]
        self.bis = 0                                             # Sekunden, die der Akzent gehalten wird (ganzer Clip)
        t0 = self.T[0][0] if self.T else 0
        if self.T and not ende and art != "mix" and (n - t0) / self.fps > AKZ_LANG[art] + .4 and len(schnitte) == 1:
            if art in AKZ_HALTEN:
                self.T, self.bis = self.T[:1], (n - t0) / self.fps
            else:                                                # alle paar Schläge wieder
                self.T = [(t0, art)]
                for t in takt:
                    if t - self.T[-1][0] >= max(.9, AKZ_LANG[art] + .1) * self.fps and n - t >= AKZ_LANG[art] * .7 * self.fps:
                        self.T.append((int(round(t)), art))
        self.c, self.alt = None, None

    def mitte(self, rgb):
        """Schwerpunkt dessen, was auffällt (Kanten, Bewegung) – da greift der Zug an. Läuft der Reihe nach."""
        np = lazy_import("numpy", ["numpy"])
        from PIL import Image                                   # gemittelt, nicht jeder 4. Bildpunkt: sonst greift er in der Vorschau woanders an als im Video
        a = np.asarray(Image.fromarray(np.ascontiguousarray(rgb)).resize((96, max(16, round(96 * self.H / self.W))), Image.BOX), np.float32) / 255.0
        y = _fx_luma(a)
        h, w = y.shape
        neu = self.alt is None or float(np.abs(y - self.alt).mean()) > .09
        d = np.abs(y - _w_weich(y, 5)) + (0 if neu else np.clip(np.abs(y - self.alt) - .02, 0, .3) * 4)
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        d = _w_weich(d, 4) * np.exp(-((X / w - .5) / .34) ** 2 - ((Y / h - .55) / .34) ** 2)
        d = np.clip(d - np.quantile(d, .85), 0, None) + 1e-6
        c = np.array([(d * X).sum() / d.sum() / w, (d * Y).sum() / d.sum() / h])
        self.alt, self.c = y, c if neu or self.c is None else self.c * .92 + c * .08
        return tuple(float(v) for v in np.clip(self.c, .25, .75))

    def lage(self, k):
        """(Art, Sekunden seit dem Treffer, Nummer) – negativ = holt gerade aus. None = sauberes Bild."""
        if self.ende:                                            # derselbe Ablauf wie am Anfang, nur rückwärts: in der Schleife geht eins ins andere über
            u, art = (self.n - 1 - k) / self.fps, self.T[0][1]
            return (art, u, 0) if u < AKZ_LANG[art] else None
        for i in range(len(self.T) - 1, -1, -1):
            t, art = self.T[i]
            if k >= t - akz_vor(art) / 30.0 * self.fps:
                u = (k - t) / self.fps
                if self.bis:                                     # Anfang und Ende wie sonst, dazwischen bleibt er stehen
                    mitte, rest = AKZ_LANG[art] * .5, self.bis - u
                    return art, u if u < mitte else min(max(mitte, AKZ_LANG[art] - rest), AKZ_LANG[art] - 1e-3), i
                return (art, u, i) if u < AKZ_LANG[art] else None
        return None

    def mal(self, img, c, k):
        x = self.lage(k)
        if not x:
            return img
        art, u, i = x
        an = max(0.0, 1 + u * 30.0 / (AKZ_VOR + 1)) if u < 0 else 1.0       # 0 → 1 beim Ausholen
        return getattr(self, "_" + art)(img, c, u, an * an * (3 - 2 * an), i)

    def _zug(self, img, c, u, an, i):
        np = lazy_import("numpy", ["numpy"])
        W, H = self.W, self.H
        e = an * .55 if u < 0 else _akz_feder(u, .42, .11, 1.3) * (.55 + .45 * min(1.0, u * 9))
        cx, cy, s, b = c[0] * W, c[1] * H, .3 * W * e * self.s, .05 * W

        def f(X, Y):
            z = max(0.0, s) * (.3 + .7 * np.exp(-((Y - cy) / (.34 * H)) ** 2))       # am Motiv am stärksten, oben und unten geht das Bild weicher mit
            d = X - cx
            q = max(1.0, b * min(1.0, abs(e)))
            return cx + np.sign(d) * (np.sqrt(np.maximum(np.abs(d) - z, 0) ** 2 + q * q) - q + .17 * np.minimum(np.abs(d), z) * np.exp(-np.maximum(np.abs(d) - z, 0) / (.25 * W))), Y
        return _akz_netz(img, f)

    def _hoch(self, img, c, u, an, i):
        np = lazy_import("numpy", ["numpy"])
        W, H = self.W, self.H
        y0, r = c[1] * H, np.random.default_rng(7 + i)
        nb = 7
        g = np.sort(np.concatenate([[0, 1], np.clip((np.arange(1, nb) + r.uniform(-.3, .3, nb - 1)) / nb, 0, 1)])) * W      # Säulen, jede kommt etwas später zurück
        spaet = r.permutation(nb) / nb * .22
        yy, out = np.arange(H, dtype=np.float32), img.copy()
        for j in range(nb):
            e = an * .7 if u < 0 else (1.0 if u < .12 + spaet[j] else max(0.0, 1 - (u - .12 - spaet[j]) / .4) ** 2.2)
            e *= min(1.0, .35 + .65 * self.s) if self.s < 1 else 1.0
            if e < .004:
                continue
            a, b = int(g[j]), int(g[j + 1])
            q = np.where(yy < y0, y0 - (y0 - yy) * (1 - .985 * e), yy)
            q0 = np.clip(q.astype(np.int32), 0, H - 2)
            m = ((q - q0) * 256).astype(np.uint16)[:, None, None]
            t = img[:, a:b]
            out[:, a:b] = ((t[q0].astype(np.uint16) * (256 - m) + t[q0 + 1].astype(np.uint16) * m) >> 8).astype(np.uint8)
        return out

    def _linse(self, img, c, u, an, i):
        np = lazy_import("numpy", ["numpy"])
        W, H = self.W, self.H
        S = min(W, H)
        e = (an if u < 0 else _akz_feder(u, .05, .19 * min(1.6, max(1.0, self.s)), 1.5)) * min(1.0, self.s)
        cx, cy, R = c[0] * W, c[1] * H, .6 * S
        rich = 1 if i % 2 == 0 else -1

        def f(X, Y):
            dx, dy = X - cx, Y - cy
            g = np.exp(-(dx * dx / 1.7 + dy * dy) / (R * R))
            z = 1 - (.78 if e * rich > 0 else .95) * e * rich * g              # Mitte kommt nah heran bzw. zieht sich zusammen
            w = .055 * S * e * max(1.0, self.s * 1.4 - .4) * (1 - .6 * g)
            return cx + dx * z + w * np.sin(Y / S * 8.5 + 11 * u + i), cy + dy * z + .7 * w * np.sin(X / S * 7 - 9 * u)
        return _akz_netz(img, f, 14)                             # bis v3.17 lagen Wisch und Licht über dem Schnitt, das wirkte wie eine Blende

    def licht_vor(self, img, c, u):
        """Die letzten Bilder vor und das erste nach dem Schnitt verwischen, dann stört der harte Wechsel nicht."""
        if -.075 < u < .02:
            return _akz_licht(_akz_wisch(img, c[0], c[1], .16 if u >= 0 else .3), .35)
        return img

    def _fahrt(self, img, c, u, an, i):
        """Zoom über den Schnitt: hinein ins alte Bild, das neue kommt von weiter weg und fährt genauso hinein (bis v3.12 fuhr es wieder zurück)."""
        if u < 0 or self.ende:
            return self._stoss(img, c, u, an, 0, .5)
        e = max(0.0, 1 - u / .27) ** 2.6
        return _akz_licht(_akz_wisch(img, .5, .5, -.38 * e * min(1.25, self.s), weg=1e-6), .475 * e * min(1.0, self.s)) if e > .012 else img

    def _stoss(self, img, c, u, an, i, licht=1.0):
        e = an ** 1.5 if u < 0 else max(0.0, 1 - u / .27) ** 2.6
        if e < .02:
            return img
        art = i % 3                                              # hinein, seitlich, schräg
        q = e * self.s
        x = _akz_wisch(img, c[0], c[1], .75 * q) if art == 0 else _akz_wisch(img, .5, .5, .12 * q, .42 * q, 0 if art == 1 else -.2 * q)
        return _akz_licht(x, .95 * e * min(1.0, self.s) * licht)

    def _schwenk(self, img, c, u, an, i):
        """Reißschwenk: Das alte Bild fährt weg, das neue kommt aus derselben Richtung an."""
        e = (an ** 1.7 if u < 0 else max(0.0, 1 - u / .34) ** 2.4)
        q = e * min(1.25, .45 + .55 * self.s) * self.hin
        return _akz_wisch(img, .5, .5, .06 * e, .5 * q, 0, (.42 if u < 0 or self.ende else -.42) * q) if e > .015 else img

    def _unscharf(self, img, c, u, an, i):
        """Schärfe geht weg und kommt im neuen Bild wieder, dazu ein Hauch näher."""
        np = lazy_import("numpy", ["numpy"])
        from PIL import Image, ImageFilter
        W, H = self.W, self.H
        e = an if u < 0 else max(0.0, 1 - u / .46) ** 1.6
        r = e * min(W, H) * .03 * self.s
        if r < .6:
            return img
        k = max(1, int(r / 5))                                   # große Unschärfe auf kleinem Bild rechnen
        z = 1 - .05 * e * min(1.0, self.s)
        x = Image.fromarray(img).resize((W // k, H // k), Image.BOX).filter(ImageFilter.GaussianBlur(r / k))
        w, h = x.size
        return np.asarray(x.resize((W, H), Image.BICUBIC, (w * (1 - z) / 2, h * (1 - z) / 2, w * (1 + z) / 2, h * (1 + z) / 2)))

    def _glitch(self, img, c, u, an, i):
        """Streifen verrutschen, die Farben gehen auseinander; springt alle zwei Bilder um."""
        np = lazy_import("numpy", ["numpy"])
        W, H = self.W, self.H
        e = (an if u < 0 else max(0.0, 1 - u / .3) ** .8) * self.s
        if e < .08:
            return img
        r = np.random.default_rng(1000 + int(round((u + 1) * 15)) + 31 * i)
        d = np.zeros(H, np.int32)
        for _ in range(int(3 + 7 * min(1.5, e))):
            y, h = int(r.integers(0, H)), int(H * r.uniform(.012, .09))
            d[y:y + h] = int(W * r.normal(0, .075) * e)
        xx, f = np.arange(W)[None, :], int(W * .013 * e)
        q = lambda v: np.take_along_axis(img[..., v[1]], (xx - d[:, None] + v[0]) % W, 1)
        return np.stack([q((f, 0)), q((0, 1)), q((-f, 2))], -1)

    def _blitz(self, img, c, u, an, i):
        """Blitz-Schnitt, dieselbe Kurve wie in edge_filters(): kurz vorher hell, danach schnell zurück."""
        np = lazy_import("numpy", ["numpy"])
        e = .75 * max(0.0, 1 + u / .07) ** 1.5 if u < 0 else .55 * max(0.0, 1 - u / .22) ** 2.5
        e *= {.5: .5, 1.6: 1.3}.get(self.s, 1.0) * 296.0       # Helligkeit wie eq=brightness auf Y (219 Stufen)
        return np.clip(np.arange(256) + e, 0, 255).astype(np.uint8)[img] if e > 1 else img

    def _punch(self, img, c, u, an, i):
        """Zoom-Punch, dieselbe Kurve wie in accent_filters(): springt auf dem Schnitt ein Stück näher und federt zurück."""
        z = 1 + {.5: .05, 1.6: .13}.get(self.s, .09) * math.exp(-11 * u) if u >= 0 else 1.0
        if z < 1.0015:
            return img
        np = lazy_import("numpy", ["numpy"])
        from PIL import Image
        W, H = self.W, self.H
        x, y = W * (1 - 1 / z) / 2, H * (1 - 1 / z) / 2
        return np.asarray(Image.fromarray(img).resize((W, H), Image.BICUBIC, (x, y, W - x, H - y)))

    def _leck(self, img, c, u, an, i):
        """Licht-Leck, dieselbe Rechnung wie in accent_filters(): weiches Licht in der Farbe des Looks zieht einmal durchs Bild."""
        np = lazy_import("numpy", ["numpy"])
        from PIL import Image
        q = {.5: .18, 1.6: .4}.get(self.s, .28) * math.exp(-(u / .22) ** 2)
        if q < .004:
            return img
        T = self.start / self.fps + u                          # wo es herkommt, hängt an der Stelle im Video
        y, x = np.mgrid[0:64, 0:36].astype(np.float32)
        g = np.exp(-((x / 36 - .5 - .55 * math.sin(T * 1.3)) ** 2 * 2.2 + (y / 64 - .35 + .25 * math.cos(T * .9)) ** 2 * 1.6)) * q
        aus = np.empty_like(img)
        for k, f in enumerate(LEAK_COLORS.get(self.look, LEAK_COLORS["dusk"])):
            m = np.asarray(Image.fromarray(g * f).resize((self.W, self.H), Image.BILINEAR))
            aus[..., k] = (255 - (255 - img[..., k]) * (1 - m / 255.0) + .5).astype(np.uint8)
        return aus

    def _negativ(self, img, c, u, an, i):
        np = lazy_import("numpy", ["numpy"])
        if u * 30 < -2.5:                                        # kippt zwei Bilder vor dem Schnitt um und danach hart zurück: kein Wischen, das den Schnitt verdeckt
            return img
        y = (img[..., 0] * .3 + img[..., 1] * .55 + img[..., 2] * .15).astype(np.uint8)
        lo, hi = (float(v) for v in np.quantile(y[::8, ::8], (.03, .98)))
        v = 1 - np.clip((np.arange(256) - lo) / max(40, hi - lo), 0, 1) ** .8
        v = np.clip(.5 + (v - .5) * (.6 if self.s < 1 else 1.0 if self.s == 1 else 1.9), 0, 1)
        return np.repeat((v * 232 + 14).astype(np.uint8)[y][..., None], 3, -1)

    def _tafel(self, img, c, u, an, i):
        np = lazy_import("numpy", ["numpy"])
        from PIL import Image
        W, H = self.W, self.H
        e = an * an if u < 0 else _akz_feder(u, .34, .09, 1.6)
        if abs(e) < .01:
            return img
        quer = W >= H                                            # quer: Streifen links und rechts, hoch: oben und unten
        L = W if quer else H
        b = int(round(L * (1 - .36 * max(0.0, e))))
        g = (L - b) // 2
        y = (img[..., 0] * .3 + img[..., 1] * .59 + img[..., 2] * .11).astype(np.uint8)
        y = Image.fromarray(y).resize((max(8, W // 40), max(8, H // 40)), Image.BOX).resize((W, H), Image.BICUBIC)
        y = np.asarray(y).astype(np.float32)
        y = np.clip((y - y.min()) / max(30.0, float(y.max() - y.min())), 0, 1) ** 1.5 * 190 * min(1.0, abs(e) * 2)
        aus = np.repeat(y.astype(np.uint8)[..., None], 3, -1)
        klein = np.asarray(Image.fromarray(img).resize((b, H) if quer else (W, b), Image.BILINEAR))
        if quer:
            aus[:, g:g + b] = klein
        else:
            aus[g:g + b] = klein
        return self.licht_vor(aus, c, u)

    def _roehre(self, img, c, u, an, i):
        np = lazy_import("numpy", ["numpy"])
        W, H = self.W, self.H
        e = min(1.0, self.s * 1.1)                               # der Bildschirm steht schon vor dem Schnitt da und geht hart aus, ohne Licht und ohne Blende
        S = min(W, H)
        z = 1 + (.22 * math.exp(-u / .07) if u >= 0 else 0)
        f = lambda X, Y: (W / 2 + (X - W / 2) * .94 / z, H / 2 + (Y - H / 2) * .94 / z)      # näher dran, als hätte jemand den Bildschirm gefilmt
        x = _akz_netz(img, f, 60).astype(np.float32) / 255.0
        y = _fx_luma(x)
        scharf = y - _w_weich(y, S * .004)
        x = y[..., None] + (x - y[..., None]) * 2.1
        x = x + scharf[..., None] * 2.4
        x = np.clip((x - .04) * 1.18, 0, 1.15)
        x[..., 0], x[..., 2] = np.roll(x[..., 0], max(1, S // 400), 1), np.roll(x[..., 2], -max(1, S // 400), 1)
        p = max(4, round(S / (180.0 if self.s <= 1 else 90.0)))
        xx = np.arange(W)[None, :, None]
        ph = np.array([0, 1, 2], np.float32) * 2 * np.pi / 3
        x = x * (.84 + .3 * np.cos(2 * np.pi * xx / p + ph)) * (1 + .05 * np.sin(np.arange(H)[:, None, None] / H * 9 - u * 21))
        x = np.clip(x * [1.02, 1.03, .96] + [0, .012, .03], 0, 1)
        x = (x * 255).astype(np.uint8)
        if e < 1:
            x = (x * e + img * (1 - e)).astype(np.uint8)
        return x
