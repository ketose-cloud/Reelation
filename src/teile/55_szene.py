# ---------------------------------------------------------------- Chrom, Zeit, Klone (v3.12)
# Karten 30.12.: „Aussortieren, dann Szene stärker“. Drei Effekte für einen ganzen Clip oder einen Teil davon, gerechnet aus Wirkung (55_wirkung.py):
#   chrom – die Person wird flüssiges Metall. Umriss und Falten ergeben eine Wölbung, darin spiegelt sich ein Studio mit hellem Himmel und harter Kante
#   zeit  – jede Stelle im Bild zeigt einen anderen Moment (bis 0,8 s früher). Was sich bewegt, verbiegt sich; was steht, bleibt sauber. Braucht keine Person
#   klone – auf jedem Schlag bleibt ein Ausschnitt der Person stehen und rückt hinter ihr nach außen
# Alle Maße hängen an der kurzen Bildseite, deshalb sehen Vorschau und Video gleich aus.
CHROM_TON = {"perle": (1.0, 1.0, 1.0), "silber": (0.97, 0.99, 1.04), "gold": (1.12, 0.80, 0.36), "rot": (1.15, 0.22, 0.20)}
KLON_FARBEN = {"bunt": ((1.0, .18, .10), (1.0, .86, .12), (.10, .35, 1.0), (.96, .96, .93)), "rot": ((.95, .08, .06), (.96, .96, .93), (.10, .10, .11), (.96, .96, .93)),
               "weiss": ((.96, .96, .93), (.12, .12, .13), (.70, .70, .69), (.30, .30, .31))}
KLON_ZAHL = 6


def _sz_glatt(x, r):
    """Weichzeichnen ohne Stufen (wichtig für Wölbungen, dort sieht man jede Kante)."""
    r = max(1, int(round(r)))
    for _ in range(3):
        x = _w_kasten(_w_kasten(x, r, 0), r, 1)
    return x


def _sz_da(m):
    """0 … 1: ist jemand im Bild? Ohne Person bleibt die Umgebung, wie sie gefilmt ist, statt nur dunkel zu werden."""
    return min(1.0, float(m[::4, ::4].mean()) / .03)


# ---- Chrom
def chrom_vor(w, rgb):
    """Maske, Wölbung und Falten, klein gerechnet (kurze Seite 540). Die Falten der letzten vier Bilder werden gemittelt, sonst kriselt dunkler Stoff."""
    np = lazy_import("numpy", ["numpy"])
    m = w.matte(rgb)
    w.person = max(w.person, float(m.mean()))
    if w.matte.cut:
        w.war = []
    f = min(w.W, w.H) / 540.0
    h, b = (int(round(w.H / f)), int(round(w.W / f))) if f > 1.05 else (w.H, w.W)
    S = float(min(h, b))
    mm = _fx_resize(m, b, h)
    y = _fx_resize(_fx_luma(rgb.astype(np.float32) / 255.0), b, h) * mm
    lo = _sz_glatt(y, S * .05) / (_sz_glatt(mm, S * .05) + 1e-3)
    w.war = (w.war + [np.clip((_sz_glatt(y, S * .007) / (_sz_glatt(mm, S * .007) + 1e-3) - lo) / (.35 * lo + .17), -1, 1) * mm])[-4:]
    g = (.4, .25, .2, .15)[:len(w.war)]
    rel = sum(q * x for q, x in zip(g, w.war[::-1])) / sum(g)
    form = _sz_glatt((np.sqrt(np.clip(_sz_glatt(mm, S * .06) * 2 - 1, 0, 1)) * .30 + _sz_glatt(rel, S * .012) * .055) * S, S * .006)
    gy, gx = np.gradient(form)
    n = np.sqrt(gx * gx + gy * gy + 1)
    return m, (-gx / n).astype(np.float32), (-gy / n).astype(np.float32), rel.astype(np.float32), _sz_glatt(mm, S * .04)


def chrom_mal(w, img, x, k):
    np = lazy_import("numpy", ["numpy"])
    H, W = img.shape[:2]
    S, t = float(min(H, W)), k * 30.0 / w.fps
    m, nx, ny, rel, hof = [x[0]] + [_fx_resize(a, W, H) if a.shape != (H, W) else a for a in x[1:]]
    ry = ny * 1.5 + (np.arange(H, dtype=np.float32)[:, None] / H - .5) * .55
    rx = nx * 1.5 + (np.arange(W, dtype=np.float32)[None] / W - .5) * .4
    v = ry + .22 * np.sin(rx * 2.6 + t * .05)

    def band(a, b, q):
        return 1 / (1 + np.exp(np.clip((a - v) / q, -30, 30))) - 1 / (1 + np.exp(np.clip((b - v) / q, -30, 30)))
    e = np.where(v < 0, np.clip(.25 + 1.25 * np.maximum(-v, 0) ** .7, 0, 1.05), .05 + .55 * np.clip(v, 0, 1) ** 1.1)      # Himmel, harte Kante am Horizont, Boden
    e = e * (1 - .80 * band(-.62, -.42, .02)) + .9 * band(.16, .24, .012) + .55 * band(-.09, -.02, .012)
    e = np.stack([e * .94, e * .98, e * 1.06 + .02], -1)
    if w.farbe == "perle":
        e = e * (.80 + .34 * np.stack([.5 + .5 * np.sin(6.2832 * (v * .8 + rx * .45 + p) + t * .04) for p in (0, .33, .66)], -1))
    e = e * np.clip(1 + rel * .55, .35, 1.45)[..., None] * np.array(CHROM_TON[w.farbe], np.float32)
    M = m[..., None]
    hell = np.clip(e - .85, 0, 1) * M
    rund = 1 - _sz_da(m) * (1 - .36 * (1 - .5 * hof[..., None]))
    return (img * rund * (1 - M) + e * M + 1.3 * _w_weich(hell, S * .014)).astype(np.float32)


# ---- Zeit
def _fluss(a, b):
    """Wohin wandert jede Stelle von Bild a zu Bild b (kleine Graubilder)? Lucas-Kanade in vier Stufen, → (x, y) in Bildpunkten."""
    np = lazy_import("numpy", ["numpy"])
    H, W = a.shape
    u = v = np.zeros((2, 2), np.float32)
    for f in (8, 4, 2, 1):
        h, w = max(8, H // f), max(8, W // f)
        p, q = (_fx_resize(a, w, h), _fx_resize(b, w, h)) if f > 1 else (a, b)
        s = w / float(u.shape[1])
        u, v = _fx_resize(u, w, h) * s, _fx_resize(v, w, h) * s
        Y, X = np.mgrid[0:h, 0:w].astype(np.float32)
        gy, gx = np.gradient(p)
        r = 3 if f > 2 else 4
        g = lambda z: _w_kasten(_w_kasten(z, r, 0), r, 1)
        xx, yy, xy = g(gx * gx) + 2e-4, g(gy * gy) + 2e-4, g(gx * gy)
        det = xx * yy - xy * xy
        for _ in range(3):
            d = _holen(q[..., None], X + u, Y + v)[..., 0] - p
            tx, ty = g(gx * d), g(gy * d)
            u = u - np.clip((yy * tx - xy * ty) / det, -1.5, 1.5)
            v = v - np.clip((xx * ty - xy * tx) / det, -1.5, 1.5)
        u, v = g(u), g(v)
    return u, v


def _holen(a, x, y):
    """Bildpunkte an krummen Stellen, a = H×W×C."""
    np = lazy_import("numpy", ["numpy"])
    H, W = a.shape[:2]
    x, y = np.clip(x, 0, W - 1.001), np.clip(y, 0, H - 1.001)
    i, j = x.astype(np.int32), y.astype(np.int32)
    fx, fy = (x - i)[..., None], (y - j)[..., None]
    p, n = a.reshape(H * W, -1), j * W + i
    return (p[n] * (1 - fx) + p[n + 1] * fx) * (1 - fy) + (p[n + W] * (1 - fx) + p[n + W + 1] * fx) * fy


def zeit_vor(w, rgb):
    np = lazy_import("numpy", ["numpy"])
    f = min(w.W, w.H) / 180.0
    y = _fx_resize(_fx_luma(rgb.astype(np.float32) / 255.0), int(round(w.W / f)), int(round(w.H / f)))
    if w.war and float(np.abs(y - w.war[-1][1]).mean()) > .1:      # harter Schnitt: nichts aus der Szene davor
        w.war = []
    w.war = (w.war + [(rgb, y, _fluss(w.war[-1][1], y) if w.war else None)])[-int(w.fps * 1.35) - 2:]
    return list(w.war)


def zeit_mal(w, img, x, k):
    np = lazy_import("numpy", ["numpy"])
    H, W = img.shape[:2]
    if len(x) < 2:
        return img
    t = k * 30.0 / w.fps
    Y, X = np.mgrid[0:H, 0:W].astype(np.float32)
    _, seit, takt = w.schlag(k)
    d = .5 + .5 * np.sin(Y / H * 7.5 - t * .10 + 1.3 * np.sin(X / W * 3.1 + t * .043) + .6 * np.sin(X / W * 6 - t * .03))
    d = d * d * (3 - 2 * d) * (.32 if w.sanft else 1.25 if w.krass else .8) * w.fps * (.75 + .25 * float(np.exp(-3.0 * seit / max(1.0, takt))))
    n = len(x) - 1
    z = np.clip(n - d, 0, n - .001)
    i, fl = z.astype(np.int32), w.H / float(x[0][1].shape[0])
    r, out = z - i, img.copy()
    for q in range(int(i.min()), int(i.max()) + 1):           # je Paar von Bildern: beide entlang der Bewegung bis zum Zwischenmoment schieben
        s = np.nonzero((i == q).reshape(-1) & (d.reshape(-1) > .01))[0]
        if not len(s):
            continue
        rr, xs, ys = r.reshape(-1)[s], X.reshape(-1)[s], Y.reshape(-1)[s]
        uv = _holen(np.stack(x[q + 1][2], -1), (xs + .5) / fl - .5, (ys + .5) / fl - .5) * fl
        a = _holen(x[q][0], xs - rr * uv[:, 0], ys - rr * uv[:, 1])
        b = _holen(x[q + 1][0], xs + (1 - rr) * uv[:, 0], ys + (1 - rr) * uv[:, 1])
        out.reshape(-1, 3)[s] = (a * (1 - rr[:, None]) + b * rr[:, None]) / 255.0
    return out


# ---- Klone
def klone_vor(w, rgb):
    np = lazy_import("numpy", ["numpy"])
    m = w.matte(rgb)
    w.person = max(w.person, float(m.mean()))
    if w.matte.cut:
        w.war, w.pal = [], None
    if w.pal is None and w.farbe == "szene":
        a, b = fx_palette(rgb[::4, ::4].astype(np.float32) / 255.0, m[::4, ::4])
        w.pal = (tuple(a), (.96, .96, .93), tuple(b), (.13, .13, .14))
    n, seit, takt = w.schlag(w.k)
    if not w.war or w.war[-1][0] != n:                       # neuer Schlag: Ausschnitt einfrieren
        w.war = (w.war + [(n, rgb, m)])[-KLON_ZAHL - 1:]
    w.k += 1
    return m, list(w.war), seit / max(1.0, takt), w.pal or KLON_FARBEN[w.farbe]


def klone_mal(w, img, x, k):
    from PIL import Image
    np = lazy_import("numpy", ["numpy"])
    m, alle, f, farben = x
    H, W = img.shape[:2]
    S = float(min(H, W))
    ez = 1 - (1 - min(1.0, f * 2.6)) ** 3
    key = (alle[-1][0], len(alle)) if ez >= 1 else None      # bis zum nächsten Schlag steht alles still
    lage = w.z[1] if key and w.z and w.z[0] == key else None
    if lage is None:
        col, durch = np.zeros((H, W, 3), np.float32), np.ones((H, W, 1), np.float32)
        for q in range(len(alle) - 1, -1, -1):
            n, bild, mk = alle[len(alle) - 1 - q]
            ys, xs = np.nonzero(mk[::8, ::8] > .5)
            if len(ys) < 20:
                continue
            s, cx = 1 + (q + ez) * (.10 if w.sanft else .24 if w.krass else .17), float(xs.mean() * 8)
            T = (1 / s, 0, cx - cx / s, 0, 1 / s, H - H / s)
            zieh = lambda a: np.asarray(a.transform((W, H), Image.AFFINE, T, Image.BILINEAR))
            a = zieh(Image.fromarray((mk * 255).astype(np.uint8))).astype(np.float32) / 255.0
            rand = np.clip((_w_weich(a, S * .007) - .06) * 9, 0, 1)[..., None]
            c = np.array(farben[n % 4], np.float32)
            if n % 2:
                fl = np.broadcast_to(c, (H, W, 3))
            else:                                            # jeder zweite zeigt das Bild in seiner Farbe, mit hellem Schnittrand
                l = np.clip((_fx_luma(zieh(Image.fromarray(bild)).astype(np.float32) / 255.0) - .12) * 1.35, 0, 1)[..., None]
                fl = c * (.22 + .95 * l) * a[..., None] + np.array((.98, .98, .95), np.float32) * (1 - a[..., None])
            sch = 1 - .55 * np.clip(_w_weich(a, S * .03), 0, 1)[..., None] * (1 - rand)
            col, durch = col * sch * (1 - rand) + fl * rand, durch * sch * (1 - rand)
        lage = (col, durch)
        if key:
            w.z = (key, lage)
    da = max([_sz_da(m)] + [_sz_da(a[2]) for a in alle])                 # sobald Ausschnitte stehen, bleibt der Raum dunkel
    out = (_fx_luma(img)[..., None] * np.array((.17, .17, .19), np.float32) * da + img * (1 - da)) * lage[1] + lage[0]
    out = out * (1 - .6 * np.clip(_w_weich(m, S * .035), 0, 1)[..., None])
    return out * (1 - m[..., None]) + img * m[..., None]


SZENE = {"chrom": (chrom_vor, chrom_mal), "zeit": (zeit_vor, zeit_mal), "klone": (klone_vor, klone_mal)}
