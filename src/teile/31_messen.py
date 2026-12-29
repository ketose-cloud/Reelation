def _blur(np, a, r):
    """Schnelle Box-Unschärfe (2 Durchgänge ≈ Gauß) über die letzten zwei Achsen."""
    k = 2 * r + 1
    for _ in range(2):
        for ax in (a.ndim - 1, a.ndim - 2):
            pw = [(0, 0)] * a.ndim
            pw[ax] = (r + 1, r)
            c = np.cumsum(np.pad(a, pw, mode="edge"), axis=ax)
            n = a.shape[ax]
            a = (np.take(c, range(k, k + n), axis=ax) - np.take(c, range(0, n), axis=ax)) / k
    return a


def subject_track(path, start, dur, crop=None, fps=4):
    """v2.15 – Bericht 08.12. 19:15: „der Fußballer ist im Mittelpunkt, er zoomt einfach nach rechts irgendwohin – anhand
    von was?“ Bisher: gar nichts, Ausschnitt und Schwenk waren Zufall. Jetzt wird pro Einstellung das Motiv gesucht:
    auffällige Stellen (Spectral-Residual-Saliency nach Hou & Zhang 2007, auf Helligkeit und zwei Farbachsen) plus
    Bewegung, die sich vom Rest des Bildes abhebt (Kameraschwenk zählt nicht). Ergebnis: Liste (Zeit, x, y, Sicherheit),
    x/y als Anteil der Bildbreite/-höhe im (zugeschnittenen) Quellbild, zeitlich geglättet."""
    try:
        np = lazy_import("numpy", ["numpy"])
    except Exception:
        return None
    dur = max(0.4, float(dur))
    Wa, Ha = 96, 54
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + \
        "fps=%d,scale=%d:%d:flags=area,format=rgb24" % (fps, Wa, Ha)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, start), "-t", "%.2f" % dur, "-i", path,
                            "-vf", vf, "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
    except Exception:
        return None
    n = Wa * Ha * 3
    k = len(r.stdout) // n
    if k < 1:
        return None
    fr = np.frombuffer(r.stdout[:k * n], dtype=np.uint8).reshape(k, Ha, Wa, 3).astype(np.float32) / 255.0
    R, G, B = fr[..., 0], fr[..., 1], fr[..., 2]
    chans = [0.299 * R + 0.587 * G + 0.114 * B, R - G, (R + G) / 2 - B]
    sal = np.zeros((k, Ha, Wa), np.float32)
    for c in chans:
        F = np.fft.fft2(c)
        A = np.log(np.abs(F) + 1e-6)
        res = A - _blur(np, A, 1)
        sm = np.abs(np.fft.ifft2(np.exp(res + 1j * np.angle(F)))) ** 2
        sal += sm / (sm.reshape(k, -1).max(axis=1)[:, None, None] + 1e-9)
    sal = _blur(np, sal, 3)
    sal[:, :2, :] = 0; sal[:, -2:, :] = 0; sal[:, :, :2] = 0; sal[:, :, -2:] = 0     # Ränder (Bildfehler, Balken)
    Y = chans[0]
    mot = np.zeros_like(sal)
    if k > 1:
        d = np.abs(np.diff(Y, axis=0))
        d = _blur(np, d, 2)
        d = np.maximum(0, d - np.median(d.reshape(k - 1, -1), axis=1)[:, None, None] * 1.5)   # Schwenk/Rauschen raus
        mot[1:] = d; mot[0] = d[0]
    # Haut (YCbCr-Bereich nach Chai & Ngan 1999): Menschen sind fast immer das Motiv, Schrift/Kanten nicht
    Yc = chans[0]
    Cb = 0.5 - 0.168736 * R - 0.331264 * G + 0.5 * B
    Cr = 0.5 + 0.5 * R - 0.418688 * G - 0.081312 * B
    skin = ((Cb > 77 / 255.0) & (Cb < 127 / 255.0) & (Cr > 137 / 255.0) & (Cr < 173 / 255.0) & (Yc > 0.12) & (Yc < 0.95)).astype(np.float32)
    skin = _blur(np, skin, 2)
    skin_frac = skin.reshape(k, -1).mean(axis=1)
    yy, xx = np.mgrid[0:Ha, 0:Wa]
    cx, cy = (xx + 0.5) / Wa, (yy + 0.5) / Ha
    bias = np.exp(-((cx - 0.5) ** 2) / (2 * 0.32 ** 2) - ((cy - 0.48) ** 2) / (2 * 0.34 ** 2))   # leichte Mitte-Vorliebe
    out = []
    for i in range(k):
        s_ = sal[i] / (sal[i].max() + 1e-9)
        m_ = mot[i] / (mot[i].max() + 1e-9) if mot[i].max() > 0.012 else 0 * mot[i]
        sk = skin[i] / (skin[i].max() + 1e-9) if 0.003 < skin_frac[i] < 0.45 else 0 * skin[i]   # zu viel = Wüste/Holz
        M = (0.6 * s_ + 0.55 * m_ + 0.7 * sk) * bias
        th = np.percentile(M, 92)
        w = np.maximum(0, M - th)
        sw = float(w.sum())
        if sw <= 1e-9:
            out.append([i / float(fps), 0.5, 0.5, 0.0])
            continue
        x, y = float((w * cx).sum() / sw), float((w * cy).sum() / sw)
        spread = float(np.sqrt((w * ((cx - x) ** 2 + (cy - y) ** 2)).sum() / sw))
        out.append([i / float(fps), x, y, max(0.0, min(1.0, 1.0 - spread / 0.22))])
    # Glätten wie ein Kameramann: Median gegen Ausreißer, dann vor- und rückwärts nachziehen (kein Wackeln, kein Vorlauf)
    for j in (1, 2):
        v = [o[j] for o in out]
        med = [sorted(v[max(0, i - 2):i + 3])[len(v[max(0, i - 2):i + 3]) // 2] for i in range(len(v))]
        a_ = 0.45
        for _ in range(2):
            for i in range(1, len(med)):
                med[i] = med[i - 1] + a_ * (med[i] - med[i - 1])
            med.reverse()
        for i, o in enumerate(out):
            o[j] = round(med[i], 4)
    conf = sum(o[3] for o in out) / len(out)
    return {"pts": [[round(o[0], 2), o[1], o[2]] for o in out], "conf": round(conf, 3)}


def motion_profile(path, start, dur, crop=None, fps=10):
    """Bewegungsrichtung am Anfang und am Ende einer Einstellung (v2.3, für Match-Cuts):
    Graubild 64×36, je zwei Bilder im Abstand 0,1 s werden gegeneinander verschoben (±4 px waagrecht, ±3 senkrecht)
    – die Verschiebung mit dem kleinsten Unterschied ist die Hauptbewegung (Kameraschwenk oder großes Motiv).
    Ergebnis in Bildbreiten pro Sekunde: + = Bild läuft nach rechts / unten."""
    try:
        np = lazy_import("numpy", ["numpy"])
    except Exception:
        return None
    dur = max(0.4, float(dur))
    W_, H_ = 64, 36
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + \
        "fps=%d,scale=%d:%d:flags=area,format=gray" % (fps, W_, H_)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, start), "-t", "%.2f" % dur, "-i", path,
                            "-vf", vf, "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    except Exception:
        return None
    n = W_ * H_
    k = len(r.stdout) // n
    if k < 3:
        return None
    fr = np.frombuffer(r.stdout[:k * n], dtype=np.uint8).reshape(k, H_, W_).astype(np.float32)
    m, my_, gap = 6, 3, 3                                # Bilder 0,3 s auseinander → auch langsame Schwenks messbar

    def shift(a, b):
        core = a[my_:H_ - my_, m:W_ - m]
        if core.std() < 4:                              # leere Fläche: keine verlässliche Richtung
            return None
        err = {}
        for dy in range(-my_, my_ + 1):
            for dx in range(-m, m + 1):
                err[(dx, dy)] = float(np.abs(core - b[my_ + dy:H_ - my_ + dy, m + dx:W_ - m + dx]).mean())
        (bx, by), best = min(err.items(), key=lambda kv: kv[1])
        if best > 28:                                   # Schnitt im Clip oder Chaos
            return None

        def sub(e0, em, ep):                            # Parabel durch die drei Fehler → Bruchteil eines Pixels
            den = em - 2 * e0 + ep
            return 0.0 if den <= 1e-6 else max(-0.5, min(0.5, (em - ep) / (2 * den)))
        fx = sub(best, err.get((bx - 1, by), best), err.get((bx + 1, by), best)) if abs(bx) < m else 0.0
        fy = sub(best, err.get((bx, by - 1), best), err.get((bx, by + 1), best)) if abs(by) < my_ else 0.0
        return (bx + fx, by + fy)

    def mean_vec(pairs):
        v = [shift(fr[i], fr[i + gap]) for i in pairs if i + gap < k]
        v = [x for x in v if x]
        if not v or len(v) < len(pairs) // 2:
            return (0.0, 0.0)
        vx = sorted(x for x, _ in v)[len(v) // 2]
        vy = sorted(y for _, y in v)[len(v) // 2]
        return (round(vx * fps / gap / float(W_), 3), round(vy * fps / gap / float(H_), 3))
    if k < gap + 2:
        return None
    w = min(4, k - gap - 1)
    return {"a": mean_vec(range(0, w)), "e": mean_vec(range(k - gap - w, k - gap))}


def match_order(picks, rnd, lock=()):
    """Match-Cuts (v2.3): Läuft die Bewegung am Ende einer Einstellung nach rechts, soll die nächste auch nach
    rechts laufen (oder ruhig sein) – nicht gegenläufig, das stört das Auge (Bewegungs-Kontinuität, „match on action“).
    Tauscht dafür nur Einstellungen gleicher Länge (±4 %), damit Schnitte auf dem Beat bleiben; Hook/Anfang (lock)
    bleiben stehen, nie zwei Einstellungen aus demselben Clip direkt nacheinander. Gibt die Zahl der Tausche zurück."""
    n = len(picks)

    def mv(i, side):
        m_ = picks[i].get("mot") or {}
        return m_.get(side) or (0.0, 0.0)

    def pair(i, j):                                     # Ende von i → Anfang von j
        (ax, ay), (bx, by) = mv(i, "e"), mv(j, "a")
        if abs(ax) < 0.04 or abs(bx) < 0.04:
            return 0.0
        sc = 1.0 if ax * bx > 0 else -1.0
        return sc * min(abs(ax), abs(bx)) ** 0.5 + 0.3 * (1 if ay * by > 0 else -1 if ay * by < 0 else 0) * min(abs(ay), abs(by)) ** 0.5

    def same_src(i, j):
        return picks[i]["c"].get("id") == picks[j]["c"].get("id")

    def local(i):
        return (pair(i - 1, i) if i > 0 else 0.0) + (pair(i, i + 1) if i + 1 < n else 0.0)

    def backs(paths):                                   # v2.7: Rücksprünge in der Zeit innerhalb eines Clips
        out = 0
        for pa in paths:
            st = [p["start"] for p in picks if p["path"] == pa]
            out += sum(y < x - 0.1 for x, y in zip(st, st[1:]))
        return out

    def swap(a, b):                                     # Inhalt tauschen, Länge (= Beat-Raster) bleibt am Platz
        La, Lb = picks[a]["L"], picks[b]["L"]
        pa, pb = picks[a], picks[b]
        picks[a] = dict(pb, L=La, need=round(La * pb["speed"], 3))
        picks[b] = dict(pa, L=Lb, need=round(Lb * pa["speed"], 3))
    clips = len({p["path"] for p in picks})
    wieder = lambda: zu_frueh([p["path"] for p in picks], clips)     # v2.97: ein Tausch darf keinen Clip zu früh wiederbringen
    swaps, nah = 0, wieder()
    for _ in range(3):
        changed = False
        idx = [i for i in range(n) if i not in lock]
        rnd.shuffle(idx)
        for a in idx:
            for b in idx:
                if b <= a or abs(picks[a]["L"] - picks[b]["L"]) > 0.04 * max(picks[a]["L"], picks[b]["L"]):
                    continue
                if picks[a]["path"] == picks[b]["path"]:
                    continue                            # würde die Zeit im Clip rückwärts laufen lassen
                before = local(a) + local(b) - (pair(a, b) if b == a + 1 else 0)
                pths = (picks[a]["path"], picks[b]["path"])
                bk = backs(pths)
                swap(a, b)
                after = local(a) + local(b) - (pair(a, b) if b == a + 1 else 0)
                bad = any(same_src(x, x + 1) for x in (a - 1, a, b - 1, b) if 0 <= x < n - 1) or backs(pths) > bk or wieder() > nah
                if after > before + 0.15 and not bad:
                    swaps += 1
                    nah = wieder()
                    changed = True
                else:
                    swap(a, b)
        if not changed:
            break
    return swaps


def match_grades(picks, strength=0.6):
    """Farbabgleich (v2.3): Stockclips kommen aus zig Kameras – einer zu blau, einer zu dunkel, einer flau.
    Jede Einstellung wird ein Stück (nicht ganz – sonst wirkt alles gleich grau) zum gemeinsamen Mittel gezogen:
    Weißabgleich über Kanal-Verstärkung, Helligkeit + Kontrast über eq. Danach legt der Look alles in einen Guss.
    Schwarzweiß-Material wird nicht eingefärbt, nur in Helligkeit/Kontrast angepasst."""
    st = [p.get("cstat") for p in picks]
    ok = [(x, p["L"]) for x, p in zip(st, picks) if x]
    if len(ok) < 2:
        return [None] * len(picks), 0

    def wmed(key, rows):
        rows = sorted(rows, key=lambda q: q[0][key])
        half, acc = sum(w for _, w in rows) / 2.0, 0.0
        for x, w in rows:
            acc += w
            if acc >= half:
                return x[key]
        return rows[-1][0][key]
    col = [(x, w) for x, w in ok if x["sat"] > 0.05] or ok
    T = {k: wmed(k, col) for k in ("r", "g", "b")}
    T["y"], T["sy"] = wmed("y", ok), wmed("sy", ok)
    ty = max(0.02, 0.299 * T["r"] + 0.587 * T["g"] + 0.114 * T["b"])
    out, n = [], 0
    for x in st:
        if not x:
            out.append(None)
            continue
        f = []
        if x["sat"] > 0.05:
            py = max(0.02, 0.299 * x["r"] + 0.587 * x["g"] + 0.114 * x["b"])
            g = [min(1.1, max(0.9, ((T[k] / ty) / max(0.02, x[k] / py)) ** strength)) for k in ("r", "g", "b")]
            norm = 0.299 * g[0] + 0.587 * g[1] + 0.114 * g[2]       # Helligkeit macht eq, nicht der Weißabgleich
            g = [v / norm for v in g]
            if max(abs(v - 1) for v in g) > 0.015:
                f.append("colorchannelmixer=rr=%.3f:gg=%.3f:bb=%.3f" % tuple(g))
        c = min(1.2, max(0.85, (T["sy"] / max(0.03, x["sy"])) ** (strength * 0.8)))
        b = min(0.1, max(-0.1, strength * (T["y"] - ((x["y"] - 0.5) * c + 0.5))))
        if abs(c - 1) > 0.02 or abs(b) > 0.012:
            f.append("eq=contrast=%.3f:brightness=%.3f" % (c, b))
        out.append(",".join(f) or None)
        n += bool(f)
    return out, n


WACKEL_AB, WACKEL_VOLL = 0.002, 0.009                  # Wackeln in Bildbreiten je Bild: ab hier stört es, ab da ist es unbrauchbar
MESS_FPS, MESS_W, MESS_H = 25, 64, 36                    # so klein und so oft schaut die App beim Messen in den Clip


def _verschub(np, F, weit=8, stueck=1500):
    """Wie weit ist jedes Bild gegen das davor verrutscht (Kamera), und wie gut passt es dann? → (dx, dy) in Bildbreiten, Ähnlichkeit 0…1."""
    H, W = F.shape[1:]
    n = len(F) - 1
    dx, dy, q = np.zeros(n, np.float32), np.zeros(n, np.float32), np.zeros(n, np.float32)

    def norm(a):
        a = a - a.mean((-1, -2), keepdims=True)
        return a / (np.sqrt((a * a).sum((-1, -2), keepdims=True)) + 8)
    for s0 in range(0, n, stueck):
        A = np.fft.rfft2(norm(F[s0:min(n, s0 + stueck) + 1]))
        c = np.fft.irfft2(A[1:] * np.conj(A[:-1]), s=(H, W))
        c = np.roll(c, (weit, weit), (1, 2))[:, :2 * weit + 1, :2 * weit + 1]
        k = c.reshape(len(c), -1).argmax(1)
        y, x, r = k // (2 * weit + 1), k % (2 * weit + 1), np.arange(len(c))
        m = c[r, y, x]

        def fein(a, b):                                  # Parabel durch die drei Nachbarn → Bruchteil eines Pixels
            den = a - 2 * m + b
            return np.where(den < -1e-6, np.clip((a - b) / (2 * np.minimum(den, -1e-6)), -0.5, 0.5), 0.0)
        z = 2 * weit
        dx[s0:s0 + len(c)] = (x - weit + fein(c[r, y, np.maximum(0, x - 1)], c[r, y, np.minimum(z, x + 1)])) / W
        dy[s0:s0 + len(c)] = (y - weit + fein(c[r, np.maximum(0, y - 1), x], c[r, np.minimum(z, y + 1), x])) / W
        q[s0:s0 + len(c)] = m
    return dx, dy, q


def find_shot_cuts(np, F, fps=MESS_FPS):
    """Harte Schnitte im Quellclip. v3.2: Vorher nur 4 Bilder je Sekunde und ein Sprung gegen die Nachbarn – in einem Clip mit Schnitten alle
    1,3 s ging keiner von sechs durch, dafür galten Schwenks als Schnitt. Jetzt von Bild zu Bild: Die Änderung muss weit über den Bildern
    drumherum liegen UND das Bild danach darf auch verschoben nicht mehr zum Bild davor passen (Schwenk, Blitz und Belichtung passen noch)."""
    n = len(F)
    d = np.abs(F[1:] - F[:-1]).mean((1, 2))
    con = F.reshape(n, -1).std(1)
    out = []
    for i in range(1, n - 2):
        if d[i] < d[max(0, i - 2):i + 3].max():
            continue
        nb = np.concatenate([d[max(0, i - 10):max(0, i - 2)], d[i + 3:i + 11]])   # die Nachbarn ganz nah dran zählen nicht (überblendete Schnitte)
        if len(nb) < 3:
            continue
        rel = d[i] / max(float(np.median(nb)), 0.4)
        hi = float(np.sort(nb)[-3]) if len(nb) > 4 else float(nb.max())
        if rel < 3.2 or d[i] < 1.35 * hi or d[i] < 0.12 * max(con[i], con[i + 1], 6):
            continue
        q = float(_verschub(np, F[[max(0, i - 2), min(n - 1, i + 3)]])[2][0])
        if q < (0.72 if rel >= 4 else 0.4):
            misch = i + 2 < n and d[i + 1] > 0.6 * d[i]      # ein gemischtes Bild dazwischen: erst danach ist der neue Teil sauber
            out.append(round((i + (2 if misch else 1)) / float(fps), 2))
    return out


def crosses_cut(s, start, length):
    """Liegt ein harter Schnitt des Quellclips im geplanten Stück? v3.2: auch ganz am Rand – die Schnitte sind jetzt aufs Bild genau, und zwei
    Bilder vom alten Motiv vor dem neuen sieht man als Zucken."""
    return any(start + 0.02 < c < start + length - 0.04 for c in s.get("cuts") or ())


def measure_activity(path, crop=None, fps=4, cuts_out=None, wackel_out=None):
    """Wie viel passiert wann im Clip? Pro 1/4 Sekunde: Bewegung (Bildänderung) + etwas Bilddetail.
    Damit landen Schnitte nicht auf Stellen, wo 2–3 Sekunden nur eine leere Fläche steht.
    Nebenbei werden harte Schnitte im Clip erkannt (in cuts_out).
    v3.2: Die Kamera wird vorher herausgerechnet. Es zählt, was sich IM Bild bewegt, ein ruhiger Schwenk etwas, Wackeln zieht ab – vorher war
    Wackeln die beste „Bewegung“ und solche Stellen wurden bevorzugt. wackel_out = Wackeln je 1/4 Sekunde (0 ruhig … 1 stark verwackelt)."""
    try:
        np = lazy_import("numpy", ["numpy"])
        W, H = MESS_W, MESS_H
        vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + "fps=%d,scale=%d:%d:flags=area,format=gray" % (MESS_FPS, W, H)
        r = subprocess.run([FFMPEG, "-v", "error", "-t", "300", "-i", path, "-vf", vf, "-an", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    except Exception:
        return None
    n = len(r.stdout) // (W * H)
    if n < MESS_FPS // 2:
        return None
    F = np.frombuffer(r.stdout[:n * W * H], dtype=np.uint8).reshape(n, H, W).astype(np.float32)
    cuts = find_shot_cuts(np, F)
    if cuts_out is not None:
        cuts_out[:] = cuts
    dx, dy, q = _verschub(np, F)
    gut = q > 0.5                                        # am Schnitt und in leeren Bildern sagt der Versatz nichts
    dx, dy = np.where(gut, dx, 0), np.where(gut, dy, 0)
    k = 13                                               # eine halbe Sekunde: so glatt schwenkt eine Hand mit Absicht

    def glatt(v):
        p = np.pad(v, k // 2, mode="edge")
        return np.convolve(p, np.ones(k, np.float32) / k, "valid")[:len(v)]
    wack = glatt(np.hypot(dx - glatt(dx), dy - glatt(dy)))   # Rest neben dem glatten Weg, in Bildbreiten je Bild
    fahrt = np.hypot(glatt(dx), glatt(dy)) * MESS_FPS        # Bildbreiten je Sekunde
    out, wo = [], []
    st = MESS_FPS / float(fps)
    m = 6
    for t in range(int(n / st)):
        i, j = int(round(t * st)), min(n - 1, int(round((t + 1) * st)))
        a = F[i]
        rest = None
        if j > i and not any(i < c * MESS_FPS + 1 and c * MESS_FPS - 1 <= j for c in cuts):
            ox, oy = int(round(float(dx[i:j].sum()) * W)), int(round(float(dy[i:j].sum()) * W))
            ox, oy = max(-W // 3, min(W // 3, ox)), max(-H // 3, min(H // 3, oy))
            b = np.roll(F[j], (-oy, -ox), (0, 1))
            y0, y1, x0, x1 = max(0, -oy), H - max(0, oy), max(0, -ox), W - max(0, ox)
            rest = float(np.abs(a[y0:y1, x0:x1] - b[y0:y1, x0:x1]).mean()) if y1 - y0 > m and x1 - x0 > m else 0.0
        w = float(wack[min(len(wack) - 1, i):j].mean()) if j > i else 0.0
        w = max(0.0, min(1.0, (w - WACKEL_AB) / (WACKEL_VOLL - WACKEL_AB)))
        f_ = min(6.0, float(fahrt[min(len(fahrt) - 1, i):j].mean()) * 20) if j > i else 0.0
        out.append(None if rest is None else ((rest + f_) * 3.0 + float(a.std()) * 0.15) * (1 - 0.75 * w))
        wo.append(round(w, 2))
    for t, v in enumerate(out):                          # genau am Schnitt lässt sich nichts messen: wie nebenan
        if v is None:
            nah = [out[x] for x in (t + 1, t + 2, t - 1) if 0 <= x < len(out) and out[x] is not None]
            out[t] = nah[0] if nah else 0.0
    if wackel_out is not None:
        wackel_out[:] = wo
    return out


def window_activity(act, start, length, fps=4):
    if not act:
        return 1.0
    a, b = int(start * fps), max(int(start * fps) + 1, int((start + length) * fps))
    seg = act[a:b] or act[-1:]
    seg = sorted(seg)
    # schwächstes Viertel zählt stark: ein toter Moment ruiniert den ganzen Schnitt
    low = seg[:max(1, len(seg) // 4)]
    return 0.6 * sum(low) / len(low) + 0.4 * sum(seg) / len(seg)


ZOOM_MIN = 0.45          # ab ×1,57 insgesamt zählt es als Zoom (Logarithmus)
ZOOM_SEK = 60            # nur Clips bis 60 s – lange Archivfilme kosten zu viel Rechenzeit


def zoom_moves(path, crop=None, dur=0.0, fps=15):  # noqa: C901
    """v2.58 – Bericht 25.12.: „da habe ich so rausgezoomt, das hat er gar nicht erkannt und auch nicht reingeschnitten“. Ein schneller
    Zoom am Handy sah für find_shot_cuts() wie ein harter Schnitt aus, die Stelle wurde deshalb gemieden. Hier wird jedes Bild in 31 Größen
    auf das nächste gelegt (Kreuzkorrelation, etwas Versatz erlaubt): passt es vergrößert oder verkleinert klar besser, zoomt die Kamera.
    Zwei Durchgänge: Bild zu Bild (schnell) und jedes 5. Bild (langsam). → [{"a": Sekunde, "b": Sekunde, "k": + rein / − raus}]"""
    if dur and dur > ZOOM_SEK:
        return []
    try:
        np = lazy_import("numpy", ["numpy"])
    except Exception:
        return []
    N = 64
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + "fps=%d,scale=%d:%d:flags=area,format=gray" % (fps, N, N)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-t", str(ZOOM_SEK), "-i", path, "-vf", vf, "-an", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    except Exception:
        return []
    n = len(r.stdout) // (N * N)
    if n < 8:
        return []
    fr = np.frombuffer(r.stdout[:n * N * N], dtype=np.uint8).reshape(n, N, N).astype(np.float32)
    win = np.outer(np.hanning(N), np.hanning(N)).astype(np.float32)
    S = np.linspace(-0.45, 0.45, 31)
    mid = (N - 1) / 2.0
    yy, xx = np.mgrid[0:N, 0:N]
    maps = []
    for s in np.exp(S):
        y, x = np.clip((yy - mid) / s + mid, 0, N - 1.001), np.clip((xx - mid) / s + mid, 0, N - 1.001)
        y0, x0 = y.astype(int), x.astype(int)
        maps.append((y0 * N + x0, (y - y0).astype(np.float32), (x - x0).astype(np.float32)))
    ix, fy, fx = (np.stack(v) for v in zip(*maps))

    def norm(a):
        a = (a - (a * win).sum((-1, -2), keepdims=True) / win.sum()) * win
        return a / (np.sqrt((a * a).sum((-1, -2), keepdims=True)) + 1e-3)
    F = np.conj(np.fft.rfft2(norm(fr)))
    m = 5                                                # so viele Punkte darf das Bild dabei verrutschen

    def lauf(schritt):
        idx = list(range(0, n - schritt, schritt))
        z, v = [], []
        for i in idx:
            a = fr[i].ravel()
            st = (a[ix] * (1 - fy) + a[ix + N] * fy) * (1 - fx) + (a[ix + 1] * (1 - fy) + a[ix + N + 1] * fy) * fx
            c = np.fft.irfft2(np.fft.rfft2(norm(st)) * F[i + schritt], s=(N, N))
            c = np.concatenate([c[:, :m + 1], c[:, -m:]], axis=1)
            w = np.concatenate([c[:, :, :m + 1], c[:, :, -m:]], axis=2).reshape(len(S), -1).max(axis=1)
            k = int(w.argmax())
            z.append(float(S[k]) if w[k] - w[len(S) // 2] > 0.004 else 0.0)
            v.append(float(w[k]))
        out, i = [], 0
        while i < len(z):
            if abs(z[i]) < 0.05 or v[i] < 0.75:
                i += 1
                continue
            j, sg = i, 1 if z[i] > 0 else -1
            while j + 1 < len(z) and z[j + 1] * sg >= 0.05 and v[j + 1] >= 0.75:
                j += 1
            k = sum(z[i:j + 1])
            a, b = idx[i] / float(fps), (idx[j] + schritt) / float(fps)
            if j - i >= 2 and abs(k) >= ZOOM_MIN and b - a <= 5.0:   # länger = Fahrt (Auto, Drohne), da gibt es nichts zu verpassen
                out.append({"a": round(a, 2), "b": round(b, 2), "k": round(k, 2)})
            i = j + 1
        return out
    res = lauf(1)
    res += [q for q in lauf(5) if not any(q["a"] < p["b"] + 0.2 and q["b"] > p["a"] - 0.2 for p in res)]
    return sorted(res, key=lambda q: q["a"])


def ohne_zoom(cuts, zooms):
    """Harte Schnitte, die in Wahrheit ein Zoom sind, streichen."""
    return [c for c in cuts if not any(z["a"] - 0.3 <= c <= z["b"] + 0.3 for z in zooms or ())]


def ende_ab(s, job=None):
    """v3.2: Die Hand reißt beim Stoppen der Aufnahme weg. Das zählt nicht zum Clip (höchstens das letzte Drittel, ein echter Zoom am Ende bleibt)."""
    w, dur = s.get("wack") or [], float(s.get("dur") or 0)
    n = len(w)
    while n and w[n - 1] >= 0.25:
        n -= 1
    neu = round(n / 4.0, 2)
    if len(w) / 4.0 < dur - 1.0 or not any(x >= 0.6 for x in w[n:]) or neu < max(1.5, dur * 0.66) or \
            any(abs(z["k"]) >= 1.0 and z["b"] > neu for z in s.get("zooms") or ()):
        return
    s["dur"] = neu
    s["zooms"] = [z for z in s.get("zooms") or () if z["b"] <= neu]
    if job:
        job.say("  %s: die letzten %.1f s sind verrissen und bleiben draußen" % (s.get("term") or "Clip", dur - neu))


def zoom_messen(s, job):
    """Gefilmte Zooms eines Clips messen und merken (Neubau; seit v2.59 auch „Neu mischen“ bei Videos aus älteren Versionen).
    Seit v2.61 nur bei eigenen Clips: In Stock-Clips ist es keine Absicht von dir (Hai schwimmt auf die Kamera zu = „Zoom“)."""
    if not str(s.get("id") or "").startswith("own_"):
        s["zooms"] = []
        return
    s["zooms"] = zoom_moves(s["path"], s.get("crop"), float(s.get("dur") or 0))
    s["zooms"] = [z for z in s["zooms"] if abs(z["k"]) >= 1.0 or not any(z["a"] - 0.05 < c < z["b"] + 0.05 for c in s.get("cuts") or ())]   # v3.2: Schnitt auf eine nähere Einstellung
    if s["zooms"]:                                       # v2.58: ein schneller Zoom ist kein harter Schnitt
        s["cuts"] = ohne_zoom(s.get("cuts") or [], s["zooms"])
        if job:
            job.say("  %s: Kamera-Zoom erkannt (%s)" % (s.get("term") or "Clip", ", ".join(
                "%s bei %.1f s" % ("rein" if z["k"] > 0 else "raus", z["a"]) for z in s["zooms"])))
