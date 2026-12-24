# ---- Bildbausteine (numpy, float32 0..1)
def _fx_resize(a, w, h):
    from PIL import Image
    np = lazy_import("numpy", ["numpy"])
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), Image.BILINEAR), np.float32)
    return np.stack([_fx_resize(a[..., c], w, h) for c in range(a.shape[2])], -1)


def _fx_box(x, r):
    """Kastenfilter Radius r in beide Richtungen (Summen, Rand wiederholt)."""
    np = lazy_import("numpy", ["numpy"])
    for ax in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(x, pad, mode="edge"), ax)
        n = x.shape[ax]
        x = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(0, n), ax)) / float(2 * r + 1)
    return x


def _fx_blur(a, r):
    """Weichzeichnen mit Radius r (px): klein rechnen, dreimal Kastenfilter (≈ Gauß), wieder groß – schnell auch für große Radien."""
    np = lazy_import("numpy", ["numpy"])
    if r < 0.5:
        return a
    H, W = a.shape[:2]
    f = max(1, int(r // 4))
    w, h = max(8, W // f), max(8, H // f)

    def one(x):
        y = _fx_resize(x, w, h) if f > 1 else x
        rr = max(1, int(round(r / f * 0.58)))
        for _ in range(3):
            y = _fx_box(y, rr)
        return _fx_resize(y, W, H) if f > 1 else y
    if a.ndim == 2:
        return one(a).astype(np.float32)
    return np.stack([one(a[..., c]) for c in range(a.shape[2])], -1).astype(np.float32)


def _fx_guided(I, p, r, eps=2e-3):
    """Guided Filter (He et al. 2010) – zieht die grobe Maske an die Kanten im Bild. I, p: H×W float."""
    np = lazy_import("numpy", ["numpy"])

    def box(x):
        c = np.cumsum(np.cumsum(np.pad(x, ((r + 1, r), (r + 1, r)), mode="edge"), 0), 1)
        s = c[2 * r + 1:, 2 * r + 1:] - c[:-2 * r - 1, 2 * r + 1:] - c[2 * r + 1:, :-2 * r - 1] + c[:-2 * r - 1, :-2 * r - 1]
        return s / float((2 * r + 1) ** 2)
    mI, mp = box(I), box(p)
    a = (box(I * p) - mI * mp) / (box(I * I) - mI * mI + eps)
    b = mp - a * mI
    return box(a) * I + box(b)


def _fx_turbo(x):
    """Google-Turbo-Farbskala (Polynom-Näherung, Mikhailov 2019): 0 = dunkelblau … 1 = dunkelrot."""
    np = lazy_import("numpy", ["numpy"])
    x = np.clip(x, 0, 1)
    r = 0.13572138 + x * (4.61539260 + x * (-42.66032258 + x * (132.13108234 + x * (-152.94239396 + x * 59.28637943))))
    g = 0.09140261 + x * (2.19418839 + x * (4.84296658 + x * (-14.18503333 + x * (4.27729857 + x * 2.82956604))))
    b = 0.10667330 + x * (12.64194608 + x * (-60.58204836 + x * (110.36276771 + x * (-89.90310912 + x * 27.34824973))))
    return np.clip(np.stack([r, g, b], -1), 0, 1)


def _fx_luma(img):
    return img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114


def _fx_relief(Y, m, S):
    """Innenzeichnung der Person, −1 … 1: Helligkeit gegen die Umgebung IN der Person – Arme, Falten, Gesicht, egal wie dunkel gefilmt."""
    np = lazy_import("numpy", ["numpy"])
    a = _fx_blur(m, S * 0.05) + 1e-3
    lo = _fx_blur(Y * m, S * 0.05) / a
    y = _fx_blur(Y, S * 0.0025)
    return np.clip((y - lo) / (0.35 * lo + 0.05), -1, 1)


_FXF = {}


def _fx_field(H, W):
    """Feste Zufallsfelder je Größe (Punkt ja/nein, Tempo, Takt) – bleiben über die Bilder gleich, damit es funkelt statt rauscht."""
    np = lazy_import("numpy", ["numpy"])
    if (H, W) not in _FXF:
        if len(_FXF) > 6:
            _FXF.clear()
        g = np.random.default_rng(48)
        c = 2 if min(H, W) > 700 else 1                     # Punkte 2×2 px im fertigen Video, sonst frisst die Kompression sie
        h, w = -(-H // c), -(-W // c)
        up = (lambda a: np.repeat(np.repeat(a, c, 0), c, 1)[:H, :W])
        _FXF[(H, W)] = tuple(up(x) for x in (g.random((h, w), np.float32), g.random((h, w), np.float32), g.random((h, w), np.float32) * 6.2832))
    return _FXF[(H, W)]


def _fx_wolken():
    """Drei nahtlose Wolkenfelder (256×256, 0..1), immer dieselben – der neue Bildmotor holt sie sich ebenfalls (/motor/wolken)."""
    np = lazy_import("numpy", ["numpy"])
    if "neb" not in _FXF:
        g = np.random.default_rng(5)
        n = 256

        def cloud():
            a = np.zeros((n, n), np.float32)
            for o, w in ((4, 1.0), (8, 0.6), (16, 0.35), (32, 0.2), (64, 0.1)):
                q = g.random((o, o), np.float32)
                q = np.pad(q, ((0, 1), (0, 1)), mode="wrap")                     # nahtlos, damit das Wandern nicht springt
                t = np.arange(n) * o / float(n)
                i, f = t.astype(int), (t - t.astype(int)).astype(np.float32)
                f = f * f * (3 - 2 * f)
                r = q[i][:, i] * (1 - f) + q[i][:, i + 1] * f
                r2 = q[i + 1][:, i] * (1 - f) + q[i + 1][:, i + 1] * f
                a += w * (r * (1 - f[:, None]) + r2 * f[:, None])
            a = (a - a.min()) / (a.max() - a.min())
            return a
        _FXF["neb"] = (cloud(), cloud(), cloud())
    return _FXF["neb"]


def _fx_nebula(H, W, k):
    """Zwei weiche Wolkenfelder 0..1, die langsam ineinander wandern."""
    np = lazy_import("numpy", ["numpy"])
    A, B, D = _fx_wolken()
    n = A.shape[0]
    L = float(max(H, W))
    sh = lambda a, vx, vy: _fx_shift(a, k * vx, k * vy)
    a = np.clip((sh(A, 0.10, 0.04) + sh(B, -0.07, 0.05) - 0.62) * 1.7, 0, 1)
    h, w = max(2, int(n * H / L)), max(2, int(n * W / L))
    return np.clip(_fx_resize(a[:h, :w], W, H), 0, 1), np.clip(_fx_resize((np.clip((sh(D, 0.05, -0.06) - 0.35) * 2.2, 0, 1))[:h, :w], W, H), 0, 1)


def _fx_shift(a, dx, dy):
    """a um dx/dy Pixel (auch Bruchteile) im Kreis verschieben."""
    np = lazy_import("numpy", ["numpy"])
    ix, iy = int(np.floor(dx)), int(np.floor(dy))
    fx, fy = float(dx - ix), float(dy - iy)
    r = lambda x, y: np.roll(a, (iy + y, ix + x), (0, 1))
    return (r(0, 0) * (1 - fx) + r(1, 0) * fx) * (1 - fy) + (r(0, 1) * (1 - fx) + r(1, 1) * fx) * fy


def fx_palette(img, m):
    """Zwei Farben aus der Szene: die stärkste an der Person, dazu die stärkste andere im Bild (sonst ein Nachbarton). RGB 0..1, 2×3."""
    np = lazy_import("numpy", ["numpy"])
    st = max(1, min(img.shape[:2]) // 180)
    a, w = img[::st, ::st].reshape(-1, 3), m[::st, ::st].reshape(-1)
    mx, mn = a.max(1), a.min(1)
    ch = mx - mn
    sat = ch / (mx + 1e-4)
    r, g, b = a[:, 0], a[:, 1], a[:, 2]
    d = np.where(ch < 1e-4, 1, ch)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60.0
    wt = ch * np.clip((mx - 0.06) / 0.2, 0, 1)

    def hist(ww):
        h = np.bincount((hue / 10).astype(int) % 36, ww, 36)
        return sum(np.roll(h, q) * v for q, v in ((-2, 0.4), (-1, 0.8), (0, 1.0), (1, 0.8), (2, 0.4)))
    hp, hb = hist(wt * w), hist(wt * (1 - w))
    h1 = int(np.argmax(hp / (hp.sum() + 1e-6) + 0.35 * hb / (hb.sum() + 1e-6)))
    al = hp / (hp.sum() + 1e-6) + 0.9 * hb / (hb.sum() + 1e-6)
    far = np.array([min(abs(q - h1), 36 - abs(q - h1)) >= 5 for q in range(36)])
    h2 = int(np.argmax(al * far))
    if al[h2] < 0.18 * al[h1]:
        h2 = (h1 + (3 if h1 < 18 else -3)) % 36

    def rgb(hh):
        sel = np.abs((hue / 10 - hh - 0.5 + 18) % 36 - 18) < 2.5
        s_ = float((sat * wt * sel).sum() / ((wt * sel).sum() + 1e-6))
        s_ = min(0.8, max(0.3, s_ * 1.35))                 # etwas kräftiger als gefilmt, aber nie knallig
        x = ((hh + 0.5) * 10 / 60.0) % 6
        c_ = [abs(x - 3) - 1, 2 - abs(x - 2), 2 - abs(x - 4)]
        return [1 - s_ + s_ * min(1.0, max(0.0, v)) for v in c_]
    return np.array([rgb(h1), rgb(h2)], np.float32)


def _fx_stars(H, W, m, k, S):
    """Einzelne große Glitzer-Sterne (vier Zacken), die kurz aufblitzen."""
    np = lazy_import("numpy", ["numpy"])
    out = np.zeros((H, W), np.float32)
    L0 = max(5, int(S * 0.045))
    ks = []
    for L in (L0, int(L0 * 0.62), int(L0 * 0.4)):           # drei Größen
        ax = np.arange(-L, L + 1, dtype=np.float32)
        arm = (1 - np.abs(ax) / L) ** 3
        thin = np.exp(-(ax / max(0.8, S * 0.0014 * (0.5 + 0.5 * L / L0))) ** 2)
        ks.append((L, np.maximum(arm[:, None] * thin[None, :], thin[:, None] * arm[None, :])))
    g = np.random.default_rng(99)
    R = g.random((1100, 5))
    for q, (a, b, p, v, f) in enumerate(R):
        L, kern = ks[0 if q % 7 == 0 else 1 if q % 3 == 0 else 2]
        t = np.sin(p * 6.2832 + k * (0.1 + 0.14 * v))
        y, x = int(L + a * (H - 2 * L - 2)), int(L + b * (W - 2 * L - 2))
        if t < 0.75 or y < L or x < L or m[y, x] < 0.6:
            continue
        out[y - L:y + L + 1, x - L:x + L + 1] += kern * float((t - 0.75) / 0.25 * (0.5 + 0.6 * f))
    return np.clip(out, 0, 1.3)


def _fx_zoom(a, z, cx, cy):
    """a um den Punkt (cx, cy) um z vergrößern, gleiche Größe."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    H, W = a.shape
    return np.asarray(Image.fromarray(a.astype(np.float32)).transform((W, H), Image.AFFINE, (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z), Image.BILINEAR), np.float32)


FX_ECHO = [(0.2, 0.95, 1.0), (0.2, 0.55, 1.0), (0.45, 0.3, 1.0), (0.85, 0.25, 0.95), (1.0, 0.25, 0.55), (1.0, 0.45, 0.2)]   # Farben der Nachzieher, neu → alt
FX_EGAP = 4                                                 # alle 4 Bilder ein Echo (0,13 s)


def fx_frame(img, m, mode, rng, k=0, echo=None, col=None, pal2=None):
    """Ein Bild: img H×W×3 (0..1), m Maske H×W (0..1, 1 = Person). Gibt das fertige Bild zurück."""
    np = lazy_import("numpy", ["numpy"])
    H, W = m.shape
    S = float(min(W, H))
    Y = _fx_luma(img)
    grain = rng.standard_normal((H, W)).astype(np.float32)
    M = m[..., None]
    ck, cv = fx_col(mode, col)
    C = np.array(cv, np.float32) if cv is not None else None
    if mode == "leuchten":                               # deckend weiße Gestalt, satter Farbrand, Umgebung dunkel und eingefärbt (Bilder 24, 32, 33)
        # v2.48: „man sieht mich da noch ordentlich durch“ – Körper ist zu 100 % deckend, innen nur ein Hauch der tiefsten Falten
        fold = np.clip(-_fx_blur(_fx_relief(Y, m, S), S * 0.007) - 0.4, 0, 0.6)[..., None]
        core = 1.0 - fold * (1.0 - C) * 0.18
        g1, g2, g3 = _fx_blur(m, S * 0.008), _fx_blur(m, S * 0.028), _fx_blur(m, S * 0.1)
        sat = np.clip(C ** 1.8, 0, 1)                      # Rand kräftiger als die Farbe selbst
        bg = (0.45 * img + 0.55 * Y[..., None] * (0.25 + 1.0 * sat)) * 0.42
        halo = np.clip(1.0 * g1[..., None] * (0.5 * C + 0.5 * sat) + 0.95 * g2[..., None] * sat + 0.55 * g3[..., None] * sat, 0, 1)
        out = 1 - (1 - bg) * (1 - halo)
        out = out * (1 - M) + core * M
        out += grain[..., None] * (0.05 - 0.03 * M)
    elif mode == "partikel":                             # Galaxie: Nebel und schwebende Sterne im Körper, sanftes Leuchten (Bilder 31, 33)
        sat = np.clip(C ** 1.8, 0, 1)
        f1, f2, ph = _fx_field(H, W)
        rel = _fx_blur(_fx_relief(Y, m, S), S * 0.006)
        rim = np.clip((m - _fx_blur(m, S * 0.02)) * 2.0, 0, 1)
        neb, neb2 = _fx_nebula(H, W, k)
        neb = np.clip(neb * (0.85 + 0.3 * rel), 0, 1)
        c2 = np.clip(sat * 0.55 + np.array([0.45, 0.12, 0.5], np.float32) * float(sat.max()), 0, 1)     # zweite Nebelfarbe Richtung Violett
        mix = neb2[..., None]
        body = (sat * 0.10 + (sat * (1 - mix) + c2 * mix) * (0.62 * neb ** 1.5)[..., None] + C * (0.30 * neb ** 4)[..., None])
        body = body + (0.42 * rim)[..., None] * (0.5 * sat + 0.5 * C)                  # Kante leuchtet, damit die Gestalt klar bleibt
        light = np.zeros((H, W), np.float32)
        for q, (th, sp, pw, gain) in enumerate(((0.030, 0.10, 2, 0.75), (0.010, 0.22, 3, 1.0), (0.0035, 0.42, 4, 1.3))):     # drei Tiefen: hinten klein + langsam
            dx, dy = int(k * sp * S / 1080.0), int(-k * sp * 0.6 * S / 1080.0)          # sie schweben
            f, p = np.roll(f1, (dy + 131 * q, dx + 257 * q), (0, 1)), np.roll(ph, (dy + 131 * q, dx + 257 * q), (0, 1))
            tw = 0.35 + 0.65 * np.clip(np.sin(p + k * (0.05 + 0.03 * q)), 0, 1) ** pw   # ruhiges Funkeln
            d = ((f < th) * tw * gain).astype(np.float32)
            light += np.clip(_fx_blur(d, 1.2 + 0.7 * q) * (4 + 7 * q), 0, 1.5) if q else d
        light = np.clip(light * (0.55 + 0.75 * neb) + _fx_stars(H, W, m, k, S), 0, 1.6) * m
        glow = _fx_blur(light, S * 0.005) * 0.9 + _fx_blur(light, S * 0.02) * 0.9
        aura = _fx_blur(m, S * 0.012) * 0.38 + _fx_blur(m, S * 0.05) * 0.34             # leuchtet, aber nicht so stark wie „Leuchten“
        bg = (0.25 * img + 0.75 * Y[..., None] * (0.5 + 0.6 * sat)) * 0.3
        out = 1 - (1 - bg) * (1 - np.clip(aura[..., None] * (0.7 * sat + 0.3 * C), 0, 1))
        out = out * (1 - M) + (body + light[..., None] * (0.72 + 0.28 * C)) * M
        out = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(glow[..., None] * (0.55 * sat + 0.45 * C) * 0.75, 0, 1))
        out += grain[..., None] * 0.025
    elif mode == "waerme":                               # Wärmebild: glatter Verlauf über die Person, Raum kühl blau (Reel „treads“, Bilder 28, 29)
        inner = _fx_blur(m, S * 0.05)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        ys = np.nonzero(m.max(1) > 0.5)[0]                 # Kopf kühler (grün/gelb), unten heißer (rot) – wie im Beispiel
        y0, y1 = (ys[0] / float(H), ys[-1] / float(H)) if len(ys) else (0.0, 1.0)
        yp = np.clip((yy - y0) / max(0.05, y1 - y0), 0, 1)
        soft = _fx_blur(_fx_relief(Y, m, S), S * 0.018)    # nur große Formen (Arm, Kapuze), kein Hemdmuster
        heat = np.clip(0.36 + 0.24 * inner + 0.36 * yp + 0.05 * soft, 0.3, 1)
        person = _fx_glut(heat) if ck == "glut" else (np.array([0.1, 1.0, 0.25], np.float32) * (0.35 + 0.75 * heat[..., None])) if ck == "nacht" else _fx_turbo(heat)
        cv_ = np.clip(0.05 + 0.1 * (1 - yy) + 0.16 * _fx_blur(Y, S * 0.05), 0.02, 0.27)
        cool = (_fx_glut(cv_ * 0.9) if ck == "glut" else (np.array([0.05, 0.4, 0.1], np.float32) * (0.25 + 1.2 * cv_[..., None])) if ck == "nacht"
                else _fx_turbo(cv_))
        edge = np.clip(_fx_blur(m, S * 0.003) * 1.3 - 0.15, 0, 1)[..., None]
        out = cool * (1 - edge) + person * edge
        if ck == "nacht":
            out = out + grain[..., None] * np.array([0.02, 0.06, 0.02], np.float32)
    elif mode == "echo":                                 # Nachzieher: farbige Echos der letzten Bewegungen hinter dir, du selbst normal
        h, w = H // 2, W // 2                                # Echos sind weich: halbe Größe reicht und ist viel schneller
        out = np.stack([_fx_resize(img[..., c], w, h) for c in range(3)], -1)
        out = (0.55 * out + 0.45 * _fx_luma(out)[..., None]) * 0.36
        S2 = S / 2
        es = list(echo or [])
        ys, xs = np.nonzero(m[::8, ::8] > 0.5)
        cx, cy = (xs.mean() * 4, ys.mean() * 4) if len(xs) else (w / 2.0, h / 2.0)
        n = 6
        pal = None
        if ck == "szene":
            pal = fx_palette(img, m) if pal2 is None else pal2
        for q in range(n, 0, -1):                          # ältestes zuerst, neuere liegen drüber
            e = es[min(q, len(es)) - 1] if es else m
            e = _fx_zoom(_fx_resize(e, w, h), 1 + 0.035 * q, cx, cy)         # wächst nach außen – auch wer stillsteht, bekommt Ringe
            t_ = (q - 1) / float(n - 1)
            c_ = ((pal[0] * (1 - t_) + pal[1] * t_) * (1.05 - 0.3 * t_)) if pal is not None else np.array(FX_ECHO[q - 1], np.float32) if C is None else np.clip(C * (1.05 - 0.1 * q) + 0.12 * (n - q) / n, 0, 1)
            a = 0.92 - 0.1 * q
            soft = _fx_blur(e, S2 * 0.004)
            line = np.clip((soft - _fx_blur(e, S2 * 0.022)) * 2.6, 0, 1)
            out = out * (1 - (soft * a * 0.8)[..., None]) + (soft * a * 0.62 + line * a * 0.55)[..., None] * c_
        out = np.stack([_fx_resize(out[..., c], W, H) for c in range(3)], -1) + grain[..., None] * 0.035
        shade = np.clip((_fx_blur(m, S * 0.02) - m) * 1.2, 0, 1)[..., None]
        out = out * (1 - 0.55 * shade)
        out = out * (1 - M) + np.clip((img - 0.5) * 1.12 + 0.54, 0, 1) * M
    elif mode == "strahlen":                             # Lichtstrahlen schießen aus der Gestalt (Bild 33 unten rechts)
        sat = np.clip(C ** 1.8, 0, 1)
        q = 3
        h, w = H // q, W // q
        ms = _fx_resize(m, w, h)
        ys, xs = np.nonzero(ms > 0.5)
        cx, cy = (xs.mean(), ys.min() + 0.42 * (ys.max() - ys.min())) if len(xs) else (w / 2.0, h / 2.0)
        f1, f2, ph = _fx_field(h, w)
        tw = 0.35 + 0.65 * np.clip(np.sin(ph + k * (0.07 + 0.1 * f2)), 0, 1)
        r = ((f1 < 0.035) * tw * ms * 3.2 + 0.05 * ms).astype(np.float32)             # Funken in der Gestalt …
        for z in (0.02, 0.04, 0.08, 0.16, 0.32, 0.6):                                # … zu Strahlen nach außen gezogen
            r = 0.55 * r + 0.55 * _fx_zoom(r, 1 + z, cx, cy)
        r = _fx_resize(np.clip(r, 0, 3), W, H)
        rays = 1 - np.exp(-2.4 * r)
        bg = (0.35 * img + 0.65 * Y[..., None] * (0.3 + 0.9 * sat)) * 0.3
        halo = _fx_blur(m, S * 0.012)[..., None] * C * 0.7 + _fx_blur(m, S * 0.06)[..., None] * sat * 0.5
        out = 1 - (1 - bg) * (1 - np.clip(rays[..., None] * (0.35 * C + 0.75 * sat) + halo, 0, 1))
        rel = _fx_relief(Y, m, S)[..., None]
        body = 1 - (1 - C) * (0.2 + 0.14 * np.clip(-_fx_blur(rel[..., 0], S * 0.007) - 0.2, 0, 0.8)[..., None])      # Gestalt fast weiß, deckend
        out = out * (1 - M) + body * M
        out += grain[..., None] * 0.045
    else:
        out = img
    return np.clip(out, 0, 1)


# v2.49 – „die 2 sind gut, aber 2 bis 3 mehr wären noch geil, vielleicht so ein Reinflackern“: Übergänge in/aus dem Effekt, Dauer in s
FX_TRANS = {"weich": 0.35, "hart": 0.0, "flackern": 0.5, "scan": 0.5, "glitch": 0.4}


def fx_trans(fx):
    u = (fx or {}).get("u")
    return u if u in FX_TRANS else ("hart" if (fx or {}).get("h") else "weich")    # bis v2.48: nur h = hart ja/nein


def fx_plan(pieces, fps):
    """pieces = [(erstes Bild, Ende-Bild, fx oder None, nahtlos?)] → Übergangs-Fenster [(von, bis, Effekt vorher, Effekt nachher, Art)].
    Echter Schnitt (anderes Bild): der Übergang bleibt IM Effekt-Stück, sonst hing der Effekt noch 0,35 s in der fremden Szene.
    Nahtlos (nur geteilt): er liegt vor bzw. hinter dem Effekt, an deiner Schnittstelle ist er voll da. Gleicher Effekt: kein Übergang."""
    key = lambda fx: (fx["m"], fx.get("c")) if fx else None
    out, n = [], len(pieces)
    for i in range(n + 1):
        L, R = pieces[i - 1] if i else None, pieces[i] if i < n else None
        fl, fr = L and L[2], R and R[2]
        if L and R and key(fl) == key(fr) or not (fl or fr):
            continue
        kind, t = fx_trans(fr or fl), (R[0] if R else L[1])
        d = int(round(FX_TRANS[kind] * fps))
        if not d:
            continue
        room = lambda p_: (p_[1] - p_[0]) // 2           # jedes Stück gibt je Seite höchstens seine Hälfte her
        if not L or not R:                                # Anfang/Ende des Videos: weich = gleich voll da, die anderen spielen sich ein/aus
            if kind != "weich":
                e = min(d, room(R or L))
                out.append((t, t + e, None, fr, kind) if R else (t - e, t, fl, None, kind))
        elif fl and fr:
            if R[3]:
                out.append((t - min(d // 2, room(L)), t + min(d - d // 2, room(R)), fl, fr, kind))
        elif bool(fr) != bool(R[3]):                      # hinein nach echtem Schnitt / hinaus ohne Schnitt → rechts von der Grenze
            out.append((t, t + min(d, room(R)), fl, fr, kind))
        else:
            out.append((t - min(d, room(L)), t, fl, fr, kind))
    return [w for w in out if w[1] > w[0]]


def fx_mix(kind, A, B, p, m, k, tint):
    """Ein Bild des Übergangs von A nach B, p = 0…1. „E“ ist die Seite mit (neuem) Effekt, q wie weit er da ist."""
    np = lazy_import("numpy", ["numpy"])
    H, W = A.shape[:2]
    if kind == "flackern":                                # wie eine Röhre, die anspringt: zweimal kurz an, dann bleibt er
        # höchstens drei Wechsel an/aus pro Übergang (Lichtempfindlichkeit, wie beim Text-Flackern)
        on = 0.7 if 0.12 <= p < 0.26 else 0.9 if 0.46 <= p < 0.62 else 1.0 if p >= 0.8 else 0.0
        w = max(on, 0.1 * p)
        return A * (1 - w) + np.clip(B * (1.0 + 0.18 * (0 < on < 1)), 0, 1) * w
    if kind == "scan":                                    # Lichtlinie fährt von unten nach oben durchs Bild, dahinter ist der Effekt an
        q = p * p * (3 - 2 * p)
        y = np.arange(H, dtype=np.float32)[:, None] / H
        yl = 1.06 - 1.12 * q
        w = np.clip((y - yl) / 0.02 + 0.5, 0, 1)[..., None]
        d = np.abs(y - yl)
        gl = (np.exp(-(d / 0.0035) ** 2) + 0.42 * np.exp(-(d / 0.03) ** 2)) * (0.3 + 0.7 * m)   # auf dir heller als auf dem Raum
        return np.clip(A * (1 - w) + B * w + gl[..., None] * (0.45 + 0.55 * np.asarray(tint, np.float32)), 0, 1)
    if kind == "glitch":                                  # Bildstreifen springen einzeln um, verrutscht und mit Farbsaum
        rng = np.random.default_rng(911 + k // 2)
        amp = 1 - abs(2 * p - 1)
        out = np.empty_like(A)
        y = 0
        while y < H:
            h = max(6, int(H * rng.uniform(0.015, 0.11)))
            src = B if rng.random() < p * 1.15 - 0.05 else A
            dx = int(W * amp * rng.uniform(-0.09, 0.09)) if rng.random() < 0.45 else 0
            out[y:y + h] = np.roll(src[y:y + h], dx, axis=1) if dx else src[y:y + h]
            y += h
        c = int(round(W * 0.008 * amp))
        if c:
            out[..., 0], out[..., 2] = np.roll(out[..., 0], c, axis=1), np.roll(out[..., 2], -c, axis=1)
        return out
    w = p * p * (3 - 2 * p)
    return A * (1 - w) + B * w


def fx_video(src, dst, pieces, fps=("30", 30.0), say=lambda m, p=None: None, p0=0, p1=100):
    """Effekte aufs fertige Video (vor dem Text). pieces = [(erstes Bild, Ende-Bild, {m: Modus, c: Farbe, u: Übergang} oder None, nahtlos?)].
    ffmpeg liest Bilder → Maske → Effekt → ffmpeg schreibt (Ton bleibt)."""
    np = lazy_import("numpy", ["numpy"])
    pr = media_probe(src)
    W, H, dur = pr[0], pr[1], pr[2]
    wins = fx_plan(pieces, fps[1])
    real = {p_[0] for p_ in pieces if not p_[3]}           # echte Schnitte: hier fängt die Personen-Erkennung neu an
    if not any(p_[2] for p_ in pieces):
        return 0
    matte = Matte(say)
    n_all = int(round(dur * fps[1]))
    rd = subprocess.Popen([FFMPEG, "-v", "error", "-i", src, "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    # v2.49: ist das Video als Rec. 709 markiert, muss der Rückweg auch 709 sein – sonst verschob der Effekt-Durchlauf die Farben im ganzen Video
    r7 = re.search(r"Video: [^\n]*bt709", subprocess.run([FFMPEG, "-hide_banner", "-i", src], capture_output=True).stderr.decode("utf-8", "ignore"))
    c7 = ["-vf", "scale=out_color_matrix=bt709:out_range=tv", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"] if r7 else []
    tmp = dst + ".fx.mp4"
    wr = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", fps[0], "-i", "-",
                           "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                           "-pix_fmt", "yuv420p"] + c7 + ["-c:a", "copy", tmp], stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    from collections import deque
    pool, todo = ThreadPoolExecutor(max(2, min(4, (os.cpu_count() or 4) - 1))), deque()   # v2.48: Masken der Reihe nach, Effekte nebeneinander
    k, t0, last = 0, time.time(), -1
    fsz = W * H * 3
    pal = None
    hist = deque(maxlen=6 * FX_EGAP)                      # Masken der letzten 0,8 s für den Nachzieher

    def pick(k):                                          # Bild k: (Effekt vorher, Effekt nachher, wie weit, Art)
        for f0, f1, fa, fb, kind in wins:
            if f0 <= k < f1:
                return fa, fb, (k - f0 + 1.0) / (f1 - f0 + 1.0), kind
        fx = next((p_[2] for p_ in pieces if p_[0] <= k < p_[1]), pieces[-1][2])
        return fx, fx, 1.0, None

    def paint(buf, m, how, k, es, pal):
        img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0
        fa, fb, p, kind = how
        one = lambda fx: fx_frame(img, m, fx["m"], np.random.default_rng(7000 + k), k, es, fx.get("c"), pal) if fx else img
        if kind is None:
            out = one(fb)
        else:                                             # hinaus = hinein rückwärts
            e = fb or fa
            tint = fx_col(e["m"], e.get("c"))[1] or (1.0, 0.95, 0.9)
            out = fx_mix(kind, one(fa), one(fb), p, m, k, tint) if fb else fx_mix(kind, img, one(fa), 1 - p, m, k, tint)
        return (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8).tobytes()

    def flush(n):
        while len(todo) > n:
            x = todo.popleft()
            wr.stdin.write(x if isinstance(x, bytes) else x.result())
    try:
        while True:
            buf = rd.stdout.read(fsz)
            if len(buf) < fsz:
                break
            how = pick(k)
            if k in real:
                matte.reset()
                hist.clear()
                pal = None
            if how[0] or how[1]:
                fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
                m = matte(fr)
                if matte.cut:
                    hist.clear()
                    pal = None
                hist.append(m)
                echo = any(f_ and f_["m"] == "echo" for f_ in how[:2])
                es = [hist[-1 - FX_EGAP * q] for q in range(1, 7) if FX_EGAP * q < len(hist)] if echo else None
                if echo and (pal is None or k % 3 == 0):
                    np_ = fx_palette(fr[::4, ::4].astype(np.float32) / 255.0, m[::4, ::4])
                    pal = np_ if pal is None else 0.85 * pal + 0.15 * np_
                todo.append(pool.submit(paint, buf, m, how, k, es, pal))
            else:
                matte.reset()
                hist.clear()
                todo.append(buf)
            flush(6)
            k += 1
            pc = int(100 * k / max(1, n_all)) // 10 * 10        # v2.42: nur alle 10 % melden (Log war voll davon)
            if pc != last:
                last = pc
                say("Effekte: %d %% …" % min(99, pc), p0 + (p1 - p0) * min(1.0, k / max(1, n_all)))
        flush(0)
        wr.stdin.close()
        if wr.wait() != 0:
            raise UserError("Effekt ließ sich nicht schreiben")
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
        try:
            rd.kill()
        except Exception:
            pass
    os.replace(tmp, dst)
    logline("Effekte %s auf %s: %d Bilder in %.1f s" % (", ".join("%s/%s %s–%s" % (r[2]["m"], fx_trans(r[2]), fmt_t(r[0] / fps[1]), fmt_t(r[1] / fps[1]))
                                                                   for r in pieces if r[2]),
                                                         os.path.basename(dst), k, time.time() - t0))
    return k


def fx_preview(frames, mode, col=None):
    """Standbild-Vorschau (JPEG-Bytes) für den Bild-Schritt. frames = Bilder bis zur Stelle (0,13 s Abstand), das letzte wird gezeigt."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    import io
    matte, ms = Matte(), []
    for f in frames:
        m = matte(f)
        ms = [m] if matte.cut else ms + [m]
    out = fx_frame(frames[-1].astype(np.float32) / 255.0, m, mode, np.random.default_rng(3), 7, ms[-2::-1], col)
    bio = io.BytesIO()
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(bio, "JPEG", quality=85)
    return bio.getvalue()


def fx_trans_preview(frames, mode, col, kind, fps=15.0):
    """v2.49: der Übergang als kurze Animation (WebP, läuft zweimal und bleibt auf dem Effekt stehen)."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    import io
    matte, ms, out = Matte(), [], []
    d = max(2, int(round(FX_TRANS[kind] * fps)))
    n0 = 3
    tint = fx_col(mode, col)[1] or (1.0, 0.95, 0.9)
    for k, f in enumerate(frames):
        img = f.astype(np.float32) / 255.0
        p = (k - n0 + 1.0) / (d + 1.0)
        if p > 0:
            m = matte(f)
            ms.append(m)
            fx = fx_frame(img, m, mode, np.random.default_rng(3 + k), 2 * k, ms[-3::-2] if mode == "echo" else None, col)
            img = np.clip(fx if p >= 1 else fx_mix(kind, img, fx, p, m, 2 * k, tint), 0, 1)
        out.append(Image.fromarray((img * 255 + 0.5).astype(np.uint8)))
    bio = io.BytesIO()
    out[0].save(bio, "WEBP", save_all=True, append_images=out[1:], duration=[int(1000 / fps)] * (len(out) - 1) + [900], loop=2, quality=80, method=2)
    return bio.getvalue()
