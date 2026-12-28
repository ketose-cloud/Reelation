TIPP_NACHBAR = dict(zip("qwertzuiopüasdfghjklöäyxcvbnm", ("wa", "qes", "wrd", "etf", "rzg", "tuh", "zij", "uok", "ipl", "oüö", "pä", "qsy", "adwx",
                                                          "sfec", "dgrv", "fhtb", "gjzn", "hkum", "jlio", "kö", "läp", "öü", "axs", "ycs", "xvd", "cbf",
                                                          "vng", "bmh", "nk")))


def tipp_fehler(w, m, rnd):
    """Ein Vertipper im Wort: (Stelle, was dort falsch steht). Nach dem Fehler laufen noch m Buchstaben richtig weiter, bevor er es merkt."""
    for _ in range(12):
        i = rnd.randint(1, max(1, len(w) - 1 - max(1, m)))
        c, rest = w[i], w[i + 1:]
        if not c.isalpha():
            continue
        art = rnd.random()
        if art < 0.3 and rest:                           # Dreher („Hled“)
            falsch = (rest[0] + c + rest[1:])[:m + 1]
        elif art < 0.42 and rest:                        # Buchstabe verschluckt („Hld“)
            falsch = rest[:m + 1]
        elif art < 0.54:                                 # doppelt erwischt („Heeld“)
            falsch = (w[i - 1] + c + rest)[:m + 1]
        else:                                            # Taste daneben
            falsch = (rnd.choice(TIPP_NACHBAR.get(c.lower(), "e")) + rest)[:m + 1]
        if c.isupper() != falsch[0].isupper():
            falsch = (falsch[0].upper() if c.isupper() else falsch[0].lower()) + falsch[1:]
        if len(falsch) == m + 1 and falsch.isalpha() and not w[i:].lower().startswith(falsch.lower()):
            return i, falsch
    return None


def tipp_plan(words, ts, dur, rnd):
    """„mehr wie wenn jemand gerade in Echtzeit selber tippt, ein bisschen vor und zurück, auch mal verschreiben … bei schnellen Passagen zu
    langsam“ (v2.57). words = gesetzte Wörter, ts = Einsätze ab Zeilenstart. Gibt [(Zeit, ("t", richtige Zeichen, falsche, Strich) oder None)].
    v2.87 – „bissl hackelig, das Verschreiben könnt geiler sein“: Jedes Wort kam als Stoß (bis 4 Buchstaben in einem Bild), dann stand die Hand
    ein Drittel der Zeit still, und bei seinem Tempo passte nie ein Vertipper hinein. Jetzt hat jeder Anschlag ein Zeitfenster um die Stimme, und
    die Hand läuft so gleichmäßig hindurch, wie die Fenster es erlauben. Der Vertipper bekommt den Platz bis zum nächsten Wort: er schreibt
    noch ein, zwei Buchstaben weiter, stutzt, löscht Taste für Taste und schreibt es richtig."""
    n = len(words)
    BILD = 1 / 30.0
    ts, dur = [round(t, 2) for t in ts], round(dur, 2)   # Vorschau und Video rechnen von verschiedenen Nullpunkten: sonst kippt mal ein Vertipper
    lue = [max(0.02, (ts[k + 1] if k + 1 < n else dur) - ts[k]) for k in range(n)]
    ende = max(0.1, dur - min(0.26, 0.3 * dur))          # danach steht die Zeile fertig da
    # wo passt ein Vertipper? Platz = vom Ende des Worts davor bis kurz vor das nächste, mindestens ein Bild je Taste + Schrecksekunde
    wahl = []
    for k, w in enumerate(words):
        von = max(0.0, ts[k] - 0.22, ts[k - 1] + 0.3 * lue[k - 1]) if k else 0.0
        bis = min(ende + 0.06, ts[k] + 0.95 * lue[k], ts[k] + 0.75)
        for m in (2, 1, 0):
            if len(w) >= 3 + (m > 0) + (m > 1) and bis - von >= (len(w) + 2 * (m + 1)) * 1.08 * BILD + 0.1:
                wahl.append((rnd.random() * (0.6 + 0.1 * min(6, len(w))) * (0.5, 0.9, 1.0)[m], k, m, bis))
                break
    fehler = {}
    for _, k, m, bis in sorted(wahl, reverse=True):
        if len(fehler) < (2 if dur > 2.6 else 1) and not any(abs(k - q) < 3 for q in fehler) and rnd.random() < (0.25 if fehler else (0.3, 0.55, 0.6)[m]):
            f = tipp_fehler(words[k], m, rnd)
            if f:
                fehler[k] = f + (bis,)
        elif not fehler:
            break
    # Anschläge: [Stand, Gewicht (Abstand zum Anschlag davor), frühestens, spätestens]
    tasten, off = [], 0
    for k, w in enumerate(words):
        z = lambda j: ("t", off + j, "", 1)
        zug = lambda g: g * math.exp(rnd.gauss(0, 0.16))  # jede Taste ein bisschen anders
        wort = [[z(j), zug(1.35 if j == 1 else 0.8 if w[j - 1].lower() == w[j - 2].lower() else 1.0)] for j in range(1, len(w) + 1)]
        if k in fehler:
            i, falsch, bis = fehler[k]
            f = lambda j: ("t", off + i, falsch[:j], 1)
            wort = wort[:i] + [[f(j), zug(1.0)] for j in range(1, len(falsch) + 1)] + \
                [[f(j) if j else z(i), 3.4 if j == len(falsch) - 1 else 0.95] for j in range(len(falsch) - 1, -1, -1)] + \
                [[z(j), 1.5 if j == i + 1 else 0.95] for j in range(i + 1, len(w) + 1)]
        else:
            bis = min(ende, ts[k] + min(0.32, 0.6 * lue[k]))
        m = len(wort)
        for j, x in enumerate(wort):
            v = j / float(m - 1) if m > 1 else 1.0
            tasten.append(x + [max(0.0, ts[k] - 0.25 + 0.2 * v), bis - (m - 1 - j) * BILD * 0.9])
        off += len(w) + 1
    tasten[0][2] = tasten[0][3] = 0.0                    # nie mit einer leeren Zeile anfangen
    for j in range(len(tasten) - 2, 0, -1):              # spätestens so, dass auch alles danach noch passt
        tasten[j][3] = min(tasten[j][3], tasten[j + 1][3] - 0.012)
    zeit, letzt = [], 0.0
    for x in tasten:
        x[3] = max(0.0, x[3])
        x[2] = max(letzt, min(x[2], x[3]))
        x[3] = max(x[3], x[2])
        letzt = x[2]
        zeit.append((x[2] + x[3]) / 2)
    N = len(tasten)
    for _ in range(60 + 6 * N):                          # Gummiband: jeder Anschlag rückt in die Mitte zwischen seine Nachbarn
        weg = 0.0
        for j in range(1, N):
            g = tasten[j][1]
            if j + 1 < N:
                g2 = tasten[j + 1][1]
                t = (zeit[j - 1] * g2 + zeit[j + 1] * g) / (g + g2)
            else:
                t = zeit[j - 1] + 0.05 * g
            t = max(tasten[j][2], min(tasten[j][3], t))
            weg, zeit[j] = max(weg, abs(t - zeit[j])), t
        if weg < 0.0008:
            break
    # auf Bilder legen: jeder Anschlag ein eigenes Bild, solange Platz ist; sonst teilen sich höchstens so viele ein Bild wie nötig
    b = [int(round(t * 30)) for t in zeit]
    for j in range(1, N):
        if b[j] <= b[j - 1]:
            b[j] = b[j - 1] + (1 if (b[j - 1] + 1) * BILD <= max(zeit[j] + 0.05, tasten[j][3] if tasten[j][0][2] else 0) else 0)
    out = []
    for q, x in zip(b, tasten):
        if out and out[-1][0] == q:
            out[-1] = (q, x[0])
        else:
            out.append((q, x[0]))
    out = [(q / 30.0, r) for q, r in out]
    fertig = t = out[-1][0]
    an, voll = False, out[-1][1]                         # fertig: der Strich blinkt noch kurz, dann steht nur der Text
    while t + 0.3 < min(dur - 0.12, fertig + 2.0):
        t += 0.3
        out.append((t, voll if an else None))
        an = not an
    if out[-1][0] + 0.034 > dur - 0.05:                  # sehr kurze Zeile: ohne Strich fertig
        out[-1] = (out[-1][0], None)
    elif out[-1][1] is not None:
        out.append((min(max(out[-1][0] + 0.034, dur - 0.1), out[-1][0] + 0.3), None))
    return out


def cap_reveal_plan(text, style, a, b, ws=None, r2=None):
    """Wann welcher Teil sichtbar wird: [(Zeit ab Zeilenstart, reveal oder ("s", Zoom))]. Letzter Eintrag = ganz.
    r2 = Start der zweiten Zeile bei „2 Zeilen zusammen“ (v2.30)."""
    anim = style.get("anim")
    dur = max(0.1, b - a)
    lines = cap_lines(text, style.get("look"), bool(style.get("upper")))
    words = [w for l, _ in lines for w in l]
    if r2 is not None and anim not in ("wort", "mit", "tippen") and len(lines) >= 2 and 0.15 < r2 - a < dur - 0.1:
        if CAP_PROF[style.get("look")].get("solo"):     # Säule: die erste Zeile sind mehrere Wörter untereinander
            teile = [len(x.split()) for x in str(text).split("/") if x.strip()]
            zeit = [float(ws[sum(teile[:k])]) - a for k in range(1, len(teile))] if ws and len(ws) == sum(teile) else [r2 - a]
            out = [(0.0, ("w", teile[0]))]              # v2.88: auch mehr als zwei Zeilen – jede kommt, wenn du sie rappst
            for k, t in enumerate(zeit):
                if t < dur - 0.1:
                    n_ = sum(teile[:k + 2])
                    out.append((max(out[-1][0] + 0.034, t), ("w", n_) if k + 1 < len(zeit) else None))
            return out if out[-1][1] is None else out[:-1] + [(out[-1][0], None)]
        return [(0.0, ("l", 1)), (r2 - a, None)]        # erste Zeile, dann kommt die zweite dazu, wenn du sie rappst
    if anim == "mit" and len(words) > 1:                 # v2.56 „Mitlesen“: die ganze Zeile steht blass da, jedes Wort wird voll, wenn du es sagst
        out, n = [], len(words)
        for t, r in cap_reveal_plan(text, dict(style, anim="wort"), a, b, ws, r2):
            r = ("w", n, r[1]) if r and r[1] < n else None
            if not out or out[-1][1] != r:               # die halbe Zwischenstufe von „Wort“ fällt weg
                out.append((t, r))
        return out
    if anim == "wort" and len(words) > 1:
        n = len(words)
        if ws and len(ws) == n:                         # echte Wort-Zeiten aus der Erkennung
            ts = [max(0.0, min(dur - 0.1, float(t) - a)) for t in ws]
            ts[0] = 0.0
        else:                                           # sonst nach Wortlänge über ~80 % der Zeile verteilt
            wt = [len(w) + 2 for w in words]
            span = dur * 0.8
            ts, acc = [], 0.0
            for w_ in wt:
                ts.append(span * acc / sum(wt))
                acc += w_
        # v2.30 – „wenn ich schneller rappe, kommt es nicht hinterher und sieht abgehackt aus“: Wörter, die schneller als
        # STEP_MIN aufeinander folgen, kommen zusammen; jede Stufe blendet 2 Bilder lang weich ein (halb → ganz)
        STEP_MIN = 0.2 - 0.004                          # knapp darunter: 0,2 s aus gerundeten Zeiten zählt in Vorschau und Video gleich
        steps = []                                      # [(Zeit, bis Wort k)]
        for k, t in enumerate(ts):
            if steps and (t - steps[-1][0] < STEP_MIN or k == 1 and t < STEP_MIN):
                steps[-1] = (steps[-1][0], k + 1)
            else:
                steps.append((t, k + 1))
        # v2.52 – „irgendwie so abgehackt alles“ (24.12.): das letzte Wort stand teils nur 3 Bilder da, bevor die Zeile wechselte.
        # Jede Stufe steht mindestens LAST_MIN – sonst kommt sie etwas früher oder zusammen mit der davor.
        LAST_MIN = 0.2
        while len(steps) > 1 and dur - steps[-1][0] < LAST_MIN:
            if dur - LAST_MIN - steps[-2][0] >= 0.12:
                steps[-1] = (dur - LAST_MIN, steps[-1][1])
                break
            steps[-2:] = [(steps[-2][0], steps[-1][1])]
        out, prev = [], 0
        for j, (t, k) in enumerate(steps):
            if t >= dur - 0.05:
                break
            nxt = steps[j + 1][0] if j + 1 < len(steps) else dur
            if j and nxt - t >= 0.14:
                out.append((t, ("w", k, prev)))
                out.append((t + 0.067, ("w", k) if k < n else None))
            else:
                out.append((t, ("w", k) if k < n else None))
            prev = k
        if not out or out[-1][1] is not None:
            last = out[-1][0] if out else 0.0
            out.append((min(dur - 0.05, max(last + 0.067, steps[-1][0])), None))
        return out
    if anim == "tippen":
        if ws and len(ws) == len(words):
            ts = [max(0.0, min(dur - 0.1, float(t) - a)) for t in ws]
        else:                                           # ohne Wort-Zeiten: nach Wortlänge verteilt
            wt = [len(w) + 2 for w in words]
            span = min(dur * 0.7, 0.09 * sum(wt))
            ts = [span * sum(wt[:k]) / sum(wt) for k in range(len(wt))]
        return tipp_plan(words, ts, dur, random.Random(cap_seed(text)))
    if anim == "pop":
        zs = (0.62, 0.86, 1.05, 1.08, 1.03)
        return [(k / 30.0, ("s", z)) for k, z in enumerate(zs)] + [(len(zs) / 30.0, None)]
    return [(0.0, None)]


def flimmer_plan(plan, look, dur):
    """v2.92 – „leicht flackerndes Zeug … nicht die Schrift, sondern die Symbolchen drumrum“: legt das Flackern über die Einblendung. Jede Stufe
    wird zu ("z", Bildnummer, Stufe); die Buchstaben bleiben dabei genau, wie sie sind."""
    n, takt = CAP_FLIMMER[look]
    zeiten = [t for t, _ in plan]
    zeiten += [k * takt for k in range(1, int(dur / takt) + 1) if all(abs(k * takt - t) > 0.034 for t in zeiten)]
    out, j = [], 0
    for t in sorted(zeiten):
        while j + 1 < len(plan) and plan[j + 1][0] <= t + 1e-6:
            j += 1
        out.append((t, ("z", 1 + int(t / takt + 0.35) % n, plan[j][1])))
    return out


def flimmer_hell(g, bild, n):
    """Wie hell das Symbol der Gruppe g in diesem Bild ist: jedes atmet in seinem eigenen Tempo und setzt einmal je Runde kurz aus. 0 = alles an."""
    if not bild:
        return 1.0
    b = (bild - 1 + 5 * g) % n
    if b == 0:
        return 0.12
    if b == 1:
        return 0.5
    return 0.86 + 0.14 * math.sin(2 * math.pi * (1 + g % 3) * b / n)


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _ink_bands(m, thr=0.1):
    """Zeilen im Maskenbild: zusammenhängende Zeilen-Bereiche mit Tinte (Lücke ≥ 2 px trennt)."""
    np = lazy_import("numpy", ["numpy"])
    rows = np.nonzero(m.max(axis=1) > thr)[0]
    if not len(rows):
        return []
    bands, a = [], rows[0]
    for r0, r1 in zip(rows, rows[1:]):
        if r1 - r0 > 2:
            bands.append((a, r0))
            a = r1
    bands.append((a, rows[-1]))
    return bands


class TextAbbruch(Exception):
    """Der Text wird gerade neu verlangt (oder ein Video wird gebaut) – das angefangene Setzen hört auf (v2.66)."""


def nebenher(arbeit, stand=None):
    """v2.66: Bilder nebeneinander rechnen (NumPy und Pillow geben dabei den Weg frei). arbeit = [Funktion], Ergebnisse in derselben Reihenfolge.
    stand(fertig) nach jedem Bild – wirft es, wird der Rest nicht mehr angefangen."""
    from concurrent.futures import ThreadPoolExecutor
    if not arbeit:
        return []
    pool = ThreadPoolExecutor(max(2, min(6, (os.cpu_count() or 4) - 1)))
    try:
        out = []
        for f in [pool.submit(a) for a in arbeit]:
            out.append(f.result())
            if stand:
                stand(1)
        return out
    finally:
        pool.shutdown(wait=True, cancel_futures=True)


_KORN = {}
_KORN_LOCK = threading.Lock()


def _korn(seed, h, w, size, blur):
    """Rauschen des Kopierers: für alle Tipp-Stufen einer Zeile gleich, deshalb nur einmal gerechnet (v2.66) – gleiche Bilder, weniger Arbeit."""
    np = lazy_import("numpy", ["numpy"])
    k = (seed, h, w, round(size, 3))
    with _KORN_LOCK:
        r = _KORN.get(k)
    if r is None:
        r_ = np.random.default_rng(seed)
        lo = blur(r_.random((h, w)).astype(np.float32), max(1.0, size * 0.018))
        lo = (lo - lo.mean()) / (lo.std() + 1e-6)
        r = (lo, 0.82 + 0.18 * r_.random((h, w)), r_.random((h, w)) > 0.015, r_.random((h, w)) > 0.992)
        with _KORN_LOCK:
            while len(_KORN) > 4:
                _KORN.pop(next(iter(_KORN)))
            _KORN[k] = r
    return r


def cap_fx(masks, look, size, color, boost, rnd, rows=None, accent=None, boil=0, ganz=None):
    """Masken → RGBA (float, nicht vormultipliziert) im Stil des Profils. rows = Zeilen-Rahmen aus cap_masks (Kasten)."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageFilter
    m = masks.get(0)
    if m is None:
        m = np.zeros_like(next(iter(masks.values())))
    acc = masks.get(1)
    h, w = m.shape
    ebene = np.zeros((4, h, w), np.float32)
    rgb = _hex(color)
    dark = sum(rgb) < 200

    def blur(a, r):
        if r < 0.3:
            return a
        return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),
                          dtype=np.float32) / 255.0

    def dil(a, r):                                      # runde Verdickung um r Pixel (Unschärfe + Schwelle, schnell)
        return np.clip((blur(a, max(0.5, r / 1.2)) - 0.08) / 0.14, 0, 1)

    def shift(a, dx, dy=0):
        return np.roll(np.roll(a, int(dy), axis=0), int(dx), axis=1)

    def put(alpha, col):                                # „über“ zusammensetzen (vormultipliziert)
        a = np.clip(alpha, 0, 1).astype(np.float32, copy=False)
        inv = 1 - a
        for k_, c_ in enumerate((col[0] / 255.0, col[1] / 255.0, col[2] / 255.0, 1.0)):   # je Kanal am Stück: dreimal so schnell
            e_ = ebene[k_]
            e_ *= inv
            if c_:
                e_ += a * np.float32(c_)

    def shadow(a, k=0.08, base=0.38):                   # weicher Schatten – hebt helle Schrift vom Bild ab
        if not dark:
            put(blur(a, size * k) * (base + 0.4 * boost), (0, 0, 0))
        elif boost > 0.05:
            put(blur(a, size * k) * 0.5 * boost, (255, 255, 255))
    fx = CAP_PROF[look]["fx"]
    if fx == "soft":
        core = blur(m, max(0.8, size * 0.018))
        core = np.clip(core * 1.15, 0, 1)
        shadow(m, 0.22, 0.12 + 0.25 * boost)            # v2.26: vorher ohne Schatten → auf hellem Bild grau und blass
        if not dark:
            put(blur(m, size * 0.2) * 0.22, rgb)        # leichter Schein wie im Beispiel
        put(core, rgb)
    elif fx == "marker":
        shadow(m, 0.09, 0.35)
        put(blur(m, max(0.6, size * 0.008)), rgb)
    elif fx == "copy":                                   # Kopierer: Toner verschmiert waagrecht, Scan-Schlieren
        # v2.38 – „Kopierer muss noch geiler werden“: körnige Kanten wie eine schlechte Kopie (Schwelle mit Rauschen), Tonerspritzer
        # rund um die Buchstaben, leicht versetzter Geisterabdruck. boil = Bildnummer beim „Kochen“: nur das Rauschen ändert sich,
        # die Schlieren bleiben stehen (sonst zappelt alles).
        lo, korn, loch, spritz = _korn(rnd.randrange(1 << 30) + 7919 * boil, h, w, size, blur)
        m = np.clip((blur(m, max(1.0, size * 0.02)) + 0.09 * lo - 0.5) * 9 + 0.5, 0, 1)
        # v2.87: Die Schlieren liegen auf der fertigen Zeile – aus den gerade getippten Buchstaben gerechnet sprangen sie mitten im Tippen
        tinte = m if ganz is None else np.clip((blur(ganz, max(1.0, size * 0.02)) + 0.09 * lo - 0.5) * 9 + 0.5, 0, 1)
        core = blur(m, max(1.0, size * 0.012))
        k = max(3, int(size * 0.1))
        cs = np.cumsum(np.pad(core, ((0, 0), (k, k)), mode="constant"), axis=1)
        smear = (cs[:, 2 * k:] - cs[:, :-2 * k])[:, :w] / (2 * k)
        a = np.maximum(core * 0.96, smear * 0.55)
        ys, xs = np.nonzero(tinte > 0.5)
        y_lo, y_hi = (int(ys.min()), int(ys.max())) if len(ys) else (0, h - 1)
        for _ in range(rnd.randint(3, 7)):              # einzelne Zeilen reißen weit aus (Scanner-Zug)
            y0 = rnd.randint(y_lo, max(y_lo + 1, y_hi - 2))
            hh = rnd.randint(1, max(2, int(size * 0.05)))
            sh = rnd.choice([-1, 1]) * rnd.randint(int(size * 0.2), int(size * 0.9))
            band = np.roll(a[y0:y0 + hh], sh, axis=1)
            a[y0:y0 + hh] = np.maximum(a[y0:y0 + hh] * 0.5, band * rnd.uniform(0.4, 0.85))
        a = blur(a, max(0.8, size * 0.006))
        a = a * korn * loch                              # Tonerkorn
        a = np.clip((a - 0.08) * 1.25, 0, 1)
        ring = np.clip(dil(m, size * 0.22) - m, 0, 1)
        dots = spritz.astype(np.float32) * ring
        a = np.maximum(a, blur(dots, max(0.6, size * 0.006)) * 1.6)            # Tonerspritzer
        gx, gy = int(size * 0.035), int(size * 0.02)
        ghost = np.roll(np.roll(a, gx, axis=1), gy, axis=0) * 0.28                 # Geisterabdruck (verrutscht)
        shadow(m, 0.08, 0.4)
        put(np.clip(ghost, 0, 1), rgb if not dark else (24, 22, 20))
        put(a, rgb if not dark else (24, 22, 20))
    elif fx == "crt":                                    # Röhre (wie „SUPERSTAR“): Zeilenraster, Leuchten, Nachzieher
        core = blur(m, max(0.7, size * 0.008))
        p = max(3, int(round(size * 0.07)))
        rows = (np.arange(h) % p) < p * 0.62
        lines = core * np.where(rows, 1.0, 0.22)[:, None]
        ghost = np.maximum(shift(core, size * 0.05) * 0.4, shift(core, size * 0.12) * 0.18)
        ghost = ghost * np.where(rows, 1.0, 0.3)[:, None]
        if dark:
            put(np.maximum(lines, ghost * 0.6), rgb)
        else:
            if boost > 0.05:
                put(blur(m, size * 0.22) * 0.55 * boost, (0, 0, 0))
            put(blur(m, size * 0.45) * 0.35, rgb)           # weiter Schein
            put(blur(m, size * 0.12) * 0.6, rgb)            # naher Schein
            put(ghost, rgb)
            hot = tuple(int(c * 0.45 + 255 * 0.55) for c in rgb)    # Kern fast weiß, wie eine überstrahlte Röhre
            put(lines, hot)
    elif fx == "solid":                                  # Plakat: satt und sauber, nur ein Hauch Schatten
        shadow(m, 0.06, 0.35)
        put(m, rgb)
    elif fx == "flach":                                  # Untereinander: ganz flach wie im Beispiel, Schatten nur, wenn man es sonst nicht lesen kann
        if boost > 0.05:
            edge = (0, 0, 0) if not dark else (255, 255, 255)
            put(np.clip(blur(m, size * 0.28) * 1.5, 0, 1) * 0.5 * boost, edge)
            put(np.clip(blur(m, size * 0.06) * 1.6, 0, 1) * 0.62 * boost, edge)
        put(m, rgb)
    elif fx == "stern":                                  # Sternchen: scharfe Pixel, nur ein kleiner weicher Schatten wie im Beispiel
        # v2.92: Buchstaben stehen ruhig, die Symbole flackern (boil = Bildnummer) und leuchten dabei leicht
        z = masks["zier"] * np.array([flimmer_hell((i - 10) // 20, boil, CAP_FLIMMER[look][0]) if i >= 10 else 0 for i in range(256)],
                                     dtype=np.float32)[masks["gruppe"]]
        beide = np.maximum(m, z)
        shadow(beide, 0.05, 0.3)
        if boost > 0.05:
            put(blur(beide, size * 0.2) * 0.55 * boost, (0, 0, 0) if not dark else (255, 255, 255))
        if not dark:
            put(blur(z, size * 0.07) * 0.75, rgb)
        put(m, rgb)
        put(z, rgb)
    elif fx == "sticker":                                # Sticker: dicke Kontur + Stanzrand + Schlagschatten
        fill, line = ((255, 255, 255), (12, 12, 14)) if not dark else ((14, 14, 16), (250, 250, 248))
        if not dark and rgb != (244, 244, 240):
            fill = rgb
        k1, k2 = dil(m, size * 0.075), dil(m, size * 0.16)
        put(shift(blur(k2, size * 0.05), size * 0.05, size * 0.07) * 0.5, (0, 0, 0))
        put(k2, fill)
        put(k1, line)
        put(m, fill)
    elif fx == "gotik":                                  # Gotik: abgenutzter Druck (wie „Sticky“), Bogen kommt aus cap_masks
        r_ = np.random.default_rng(rnd.randrange(1 << 30) + 104729 * boil)
        n1 = blur(r_.random(m.shape).astype(np.float32), max(1.0, size * 0.025))
        n1 = (n1 - n1.mean()) / (n1.std() + 1e-6)
        wear = np.clip(1.9 + 0.7 * n1, 0, 1) * (r_.random(m.shape) > 0.012)   # nur einzelne Fehlstellen
        a = np.clip(blur(m, max(0.6, size * 0.006)) * wear, 0, 1)
        shadow(m, 0.09, 0.4)
        put(a, rgb if dark else tuple(min(255, int(c * 0.96)) for c in rgb))
    elif fx == "mix":                                    # Mix: fette Versalien + rote Schreibschrift drüber
        shadow(m, 0.06, 0.35)
        put(m, rgb)
        if acc is not None:
            put(blur(acc, size * 0.06) * (0.55 + 0.3 * boost), (0, 0, 0))
            put(blur(acc, max(0.5, size * 0.004)), _hex(accent or CAP_ACCENT))
    elif fx == "sub":                                    # Untertitel: klar, weicher Schatten, nur ein Hauch Kante (dezent)
        edge = (0, 0, 0) if not dark else (255, 255, 255)
        put(shift(blur(m, size * 0.08), size * 0.02, size * 0.045) * (0.6 + 0.3 * boost), edge)
        put(dil(m, size * 0.035) * (0.22 + 0.45 * boost), edge)
        put(m, rgb)
    elif fx == "tape":                                   # Kassette: Farbe läuft waagrecht aus, Wörter mal scharf, mal doppelt, mal zugelaufen
        # Vorlage: Magenta, dunkler Hof, grünlicher Rand, kleine Striche über der Zeile, wechselnde Unschärfe entlang der Zeile.
        # boil = Bildnummer: die Störung wandert langsam die Zeile entlang (keine neuen Zufallsbilder – sonst zappelt es).
        r_ = np.random.default_rng(rnd.randrange(1 << 30))
        rr = np.random.default_rng(int(r_.integers(1 << 30)) + 977 * boil)

        def feld(n, tempo):                             # weiche Welle 0–1 entlang der Zeile
            x = np.arange(w) / max(1.0, size)
            f_ = sum(np.sin(x * k_ + p_ + boil * tempo) for k_, p_ in zip((0.55, 0.97, 1.7), r_.uniform(0, 6.28, 3)))
            return np.clip(0.5 + f_ * n, 0, 1).astype(np.float32)[None, :]

        def quer(a, k):                                 # nur waagrecht verwischen
            k = max(1, int(k))
            cs = np.cumsum(np.pad(a, ((0, 0), (k + 1, k)), mode="constant"), axis=1)
            return (cs[:, 2 * k + 1:] - cs[:, :-2 * k - 1])[:, :w] / (2 * k + 1)
        ys = np.nonzero(m.max(axis=1) > 0.3)[0]
        y_lo, y_hi = (int(ys.min()), int(ys.max())) if len(ys) else (0, h - 1)
        z = np.zeros(h, np.float32)                      # Zeilen zittern leicht, ein Streifen etwas mehr
        z += np.interp(np.arange(h), np.arange(0, h + size, max(2.0, size * 0.09)), rr.normal(0, size * 0.012, len(np.arange(0, h + size, max(2.0, size * 0.09)))))
        yb = int(rr.integers(y_lo, max(y_lo + 1, y_hi)))
        z[yb:yb + max(1, int(size * 0.12))] += size * 0.04 * rr.choice((-1, 1))
        t_ = np.stack([np.roll(zl, int(round(v))) for zl, v in zip(m, z)]) if h < 4000 else m
        weich, zu, dopp = feld(0.42, 0.5), feld(0.5, -0.35), feld(0.45, 0.3)
        core = blur(t_, max(0.6, size * 0.022))
        verl = blur(quer(t_, size * 0.13), max(0.6, size * 0.02))
        put(np.clip(blur(t_, size * 0.075) * (0.85 + 0.45 * boost), 0, 0.9), (0, 0, 0) if not dark else (255, 255, 255))
        put(np.clip(shift(core, -size * 0.055) - core, 0, 1) * 0.6, (58, 140, 130))                  # Farbversatz: grünlicher Rand links
        put(np.clip(blur(quer(t_, size * 0.2), size * 0.03) * 2.6, 0, 1) * np.clip(zu * 2.0 - 0.9, 0, 0.9), tuple(c * 0.58 for c in rgb))  # zugelaufen
        put(shift(core, size * 0.1) * np.clip(dopp * 1.6 - 0.7, 0, 0.7), tuple(c * 0.75 for c in rgb))      # Doppelbild
        a = core * (1 - 0.55 * weich) + verl * 1.25 * weich
        hell = tuple(min(255, c * 1.12 + 14) for c in rgb)
        put(np.clip(a, 0, 1) * 0.88, rgb)
        put(np.clip(blur(t_, size * 0.045) - 0.62, 0, 1) * 1.3 * (0.35 + 0.65 * (1 - zu)), hell)              # Kern leuchtet, wo es nicht zuläuft
        xs = np.nonzero(m.max(axis=0) > 0.3)[0]
        if len(xs):                                      # Aussetzer im Band: kleine Striche knapp über der Zeile
            d_, ys_ = np.zeros((h, w), np.float32), int(y_lo - size * 0.3)
            for _ in range(int(rr.integers(1, 4))):
                x_, l_ = int(rr.integers(xs.min(), max(xs.min() + 1, xs.max()))), int(size * rr.uniform(0.12, 0.28))
                d_[max(0, ys_):max(1, ys_ + max(2, int(size * 0.045))), x_:x_ + l_] = 1
            put(blur(d_, max(0.5, size * 0.015)) * 0.85, tuple(c * 0.8 for c in rgb))
    elif fx == "box":                                    # Kasten: halbdurchsichtiges Schwarz hinter der Schrift, runde Ecken
        from PIL import ImageDraw
        box = Image.new("L", (w, h), 0)
        for y_a, y_b in (rows or _ink_bands(m)):         # je Zeile ein Kasten (wie YouTube/Doku-Untertitel) – v2.31 alle gleich
            y_a, y_b = int(y_a), int(math.ceil(y_b))     # hoch (Schriftrahmen statt Tinte, „ja“ = „Hoch“)
            xs_ = np.nonzero(m[max(0, y_a):max(y_a + 1, y_b)].max(axis=0) > 0.1)[0]
            if not len(xs_):
                continue
            px_, py_ = size * 0.32, size * 0.2
            ImageDraw.Draw(box).rounded_rectangle((xs_.min() - px_, y_a - py_, xs_.max() + px_, y_b + py_),
                                                  radius=int(size * 0.18), fill=255)
        put(blur(np.asarray(box, dtype=np.float32) / 255.0, 0.8) * (0.62 + 0.2 * boost), (0, 0, 0) if not dark else (255, 255, 255))
        put(m, rgb)
    elif fx == "led":                                    # Digital: Punktmatrix mit leichtem LED-Leuchten
        if not dark:
            if boost > 0.05:
                put(blur(m, size * 0.15) * 0.6 * boost, (0, 0, 0))
            put(blur(m, size * 0.1) * 0.55, rgb)
        else:
            shadow(m, 0.1, 0.3)
        put(np.clip(m * 1.1, 0, 1), rgb)
    ebene[:3] *= np.where(ebene[3] > 1e-4, 1.0 / np.maximum(ebene[3], 1e-4), 0).astype(np.float32)    # vormultipliziert → normal
    return np.moveaxis(ebene, 0, 2)


_CAPVOLL = {}


def cap_seed(text):
    """Zufall einer Zeile (Korn, Aussetzer) hängt nur am Text – so sehen Vorschau und Video gleich aus (v2.54)."""
    return zlib.crc32(text.encode("utf-8", "ignore")) / 2.0 ** 32


_CAPBILD = {}                                            # v2.66: fertige Zeilen-Bilder (als PNG), ältestes zuerst
_CAPBILD_LOCK = threading.Lock()
CAPBILD_MAX = 160 << 20                                  # so viele Bytes höchstens – etwa drei ganze Texte in Videogröße


def _cap_bild(text, style, W, H, color, zufall, boost, reveal):
    """Das Bild einer Stufe, noch ohne Platz im Video: (PNG, Breite, Höhe, Maße). Einmal gerechnet bleibt es im Speicher (v2.66) – Bericht 25.12.
    22:05: „Text ins Video“ rechnete mit Kopierer + Tippen 174 Bilder neu, 22 s, beim Einbrennen gleich nochmal, auch wenn nur ein Wort anders war."""
    np = lazy_import("numpy", ["numpy"])
    import io
    from PIL import Image
    look = style.get("look")
    acc = str(style.get("acc") or "rot")
    if acc == "wechsel":
        acc = sorted(CAP_ACCENTS)[zlib.crc32(text.encode("utf-8", "ignore")) % len(CAP_ACCENTS)]
    boil = int(style.get("_boil") or 0)
    if reveal and reveal[0] == "z":                      # Flackern über einer Stufe (flimmer_plan)
        boil, reveal = reveal[1], reveal[2]
    wie = repr((text, W, H, look, style.get("size"), bool(style.get("upper"))))
    key = (wie, color, zufall, round(float(boost), 6), reveal, acc if look == "mix" else "", boil)
    with _CAPBILD_LOCK:
        r = _CAPBILD.pop(key, None)
        if r:
            _CAPBILD[key] = r                            # zuletzt gebraucht = ans Ende
            return r
    zoom = reveal[1] if reveal and reveal[0] == "s" else None
    voll = _CAPVOLL.get(wie)
    if voll is None:                                     # der volle Satz ist für alle Stufen einer Zeile gleich → nur einmal rechnen
        voll = cap_masks(text, style, W, H)
        while len(_CAPVOLL) > 7:
            try:
                _CAPVOLL.pop(next(iter(_CAPVOLL)), None)
            except (StopIteration, RuntimeError):        # ein anderer Auftrag räumt gerade auch
                break
        _CAPVOLL[wie] = voll
    full, meta = voll
    size = meta["main"]
    masks = cap_masks(text, style, W, H, reveal)[0] if reveal and not zoom else full
    rgba = cap_fx(masks, look, size, color, boost, random.Random(zufall), meta.get("rows"), CAP_ACCENTS.get(acc, CAP_ACCENT), boil,
                  np.maximum.reduce(list(full.values())) if look == "copy" and masks is not full else None)
    ink = np.maximum.reduce([a for r_, a in full.items() if r_ != "gruppe"])
    ys, xs = np.nonzero(ink > 0.02)
    if not len(xs):
        ys, xs = np.array([0, ink.shape[0] - 1]), np.array([0, ink.shape[1] - 1])
    xa, xb, ya, yb = int(xs.min()), int(xs.max()), int(ys.min()), int(ys.max())
    img = Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA")
    if zoom:                                            # Pop: um die Mitte der Schrift skaliert, Rahmen bleibt gleich
        cx, cy = (xa + xb) / 2, (ya + yb) / 2
        zw, zh = max(1, int(img.width * zoom)), max(1, int(img.height * zoom))
        z = img.resize((zw, zh), Image.BICUBIC)
        img2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
        img2.paste(z, (int(cx - cx * zoom), int(cy - cy * zoom)))
        img = img2
    m = int(size * CAP_PROF[look].get("pad", 0.7)) + 4   # Rand fürs Leuchten/Schatten (Kasten braucht mehr)
    x_a, x_b = max(0, xa - m), min(img.width, xb + m + 1)
    y_a, y_b = max(0, ya - m), min(img.height, yb + m + 1)
    img = img.crop((x_a, y_a, x_b, y_b))
    cxi = (xa + xb) / 2 - x_a                            # Mitte der echten Schrift
    if "zier" in full:                                  # Symbole ragen mal links, mal rechts hinaus: nur nach den Buchstaben mitteln
        xw = np.nonzero(full[0].max(axis=0) > 0.02)[0]
        cxi = (xw.min() + xw.max()) / 2 - x_a if len(xw) else cxi
    if look == "copy":                                  # v2.37: Kopierer-Schmiere läuft nur nach rechts → nach dem Gewicht mitteln
        al = np.asarray(img)[..., 3]
        xw = np.nonzero(al.max(axis=0) > 128)[0]
        if len(xw):
            cxi = float(0.5 * cxi + 0.5 * (xw.min() + xw.max()) / 2)
    bio = io.BytesIO()
    img.save(bio, "PNG", compress_level=1)
    r = (bio.getvalue(), img.width, img.height,
         {"xa": xa, "ya": ya, "yb": yb, "x_a": x_a, "y_a": y_a, "cxi": cxi, "m": m, "meta": meta})
    with _CAPBILD_LOCK:
        _CAPBILD[key] = r
        summe = sum(len(x[0]) for x in _CAPBILD.values())
        while summe > CAPBILD_MAX and len(_CAPBILD) > 1:
            summe -= len(_CAPBILD.pop(next(iter(_CAPBILD)))[0])
    return r


def cap_image(text, style, W, H, color, rnd, boost=0.0, reveal=None):
    """Fertiges Bild (beschnitten, PNG) + Kasten im Video (x0, y0, b, h). Gleicher Rahmen für alle reveal-Stufen."""
    zufall = rnd.random()
    png, bw, bh, q = _cap_bild(text, style, W, H, color, zufall, boost, reveal)
    look, meta, y_a, cxi = style.get("look"), q["meta"], q["y_a"], q["cxi"]
    if look == "copy" and (reveal or style.get("_boil")):
        # v2.85 – „der Text ist plötzlich nicht mehr auf dem Video“: Die Mitte des Kopierers kam aus den Buchstaben DIESER Stufe. Beim Tippen
        # wanderte sie, breite Zeilen wurden je Stufe anders am Bildrand beschnitten, und ffmpeg warf beim Größenwechsel allen Text weg.
        cxi = _cap_bild(text, {k: v for k, v in style.items() if k != "_boil"}, W, H, color, zufall, boost, None)[3]["cxi"]
    P = CAP_PROF[look]
    cyp = {"mitte": 0.5, "unten": 0.7, "oben": 0.25}.get(style.get("pos") or "mitte", 0.5)
    x0 = int(round(W / 2 - cxi))
    if P["align"] == "left" and meta.get("tref"):       # v2.31 linksbündig: feste linke Kante (sonst wandert sie mit der Zeilenlänge)
        x0 = int(round(W / 2 - meta["tref"] / 2 - (q["xa"] - q["x_a"])))
    rows = meta.get("rows") or []
    # v2.33 – „Untertitel in der Höhe verschieben, weil er in einem blöden Bereich gelandet ist“: yoff = Anteil der Bildhöhe
    # (− = höher, + = tiefer), gilt für jeden Stil relativ zu seiner Position; Hochformat bleibt in der sicheren Zone
    try:
        yoff = max(-0.35, min(0.15, float(style.get("yoff") or 0)))
    except (TypeError, ValueError):
        yoff = 0.0
    cyp += yoff
    if style.get("pos") == "untertitel" and rows:
        # v2.31 – „darf nicht springen“: die ERSTE Zeile steht fest. Platz für 2 Zeilen; deren Unterkante bei 89 % der Höhe.
        # Eine Zeile steht oben im Zwei-Zeilen-Platz, eine zweite kommt darunter dazu (auch bei „2 Zeilen zusammen“).
        fh = rows[0][1] - rows[0][0]
        y0 = int(round(H * (0.89 + yoff) - meta["lh"] * max(1, meta["lines"] - 1) - fh - (rows[0][0] - y_a)))
        y0 = max(0, min(y0, H - bh))           # nach unten geschoben: nie aus dem Bild
    else:
        # v2.64 – „der Text ist nicht in der Mitte, der ist voll unten“: Seit v2.31 stand die ERSTE Zeile auf der Mitte und alles Weitere
        # wuchs nach unten. Jetzt steht die Mitte des ganzen Blocks dort. Aus der Schrift gerechnet (nicht aus der Tinte), damit Texte mit
        # gleich vielen Zeilen gleich stehen; bei Bogen, Schräge und Schreibschrift zählt die echte Tinte.
        mid = (q["ya"] + q["yb"]) / 2 if P.get("arch") or P.get("tilt") or P["align"] == "mix" else meta["mid"]
        y0 = safe_y(int(round(H * cyp - (mid - y_a))), bh, W, H, q["m"])
    if x0 < 0 or y0 < 0 or x0 + bw > W or y0 + bh > H:   # nichts über den Bildrand hinaus
        import io
        from PIL import Image
        l_, t_ = max(0, -x0), max(0, -y0)
        img = Image.open(io.BytesIO(png)).crop((l_, t_, min(bw, W - x0), min(bh, H - y0)))
        bio = io.BytesIO()
        img.save(bio, "PNG", compress_level=1)
        png, bw, bh = bio.getvalue(), img.width, img.height
        x0, y0 = x0 + l_, y0 + t_
    return png, (x0, y0, bw, bh)


def caption_png2(text, style, W, H, color, rnd, out, boost=0.0, reveal=None):
    """Text-Profile ab v2.15/v2.26 (siehe CAP_PROF). Speichert NUR den Kasten (nicht das ganze Bild) –
    burn_captions legt ihn an (x, y). Gibt (Pfad, Kasten x, y, b, h) zurück."""
    png, box = cap_image(text, style, W, H, color, rnd, boost, reveal)
    with open(out, "wb") as fh:
        fh.write(png)
    return out, box


_CAPPREV = {}


_SEITENBILD = {}


def cap_preview(text, style, pw, dur=2.0, ws=None, ar=0.5625, r2=None, seiten=None, at=0.0):
    """Vorschau für die Oberfläche – derselbe Code wie beim Einbrennen (v2.26: die alte CSS-Nachbildung konnte abweichen).
    Gibt Stufen [{at, img (data-URL), x, y, w, h (Anteile der Bildgröße)}] zurück."""
    import base64
    import io
    look = style.get("look")
    if look not in CAP_PROF:
        return {"steps": []}
    st = {k: style.get(k) for k in ("look", "size", "pos", "upper", "anim", "color", "custom", "contrast", "yoff", "acc")}
    W = max(180, min(720, int(pw) // 2 * 2))
    ar = max(0.4, min(2.5, float(ar or 0.5625)))         # v2.28: Mini-Video 5:4 / 4:5, Reel 9:16
    H = int(W / ar) // 2 * 2
    if look in ("fill", "streu"):                        # v2.54: ganze Seiten aus dem ganzen Text (seiten = alle Zeilen), wie im Video
        Wf = min(W, 400) // 2 * 2
        caps = clean_caps(seiten, words=True) or [(text, 0.0, float(dur), [x for x in ws] if ws else None, None)]
        steps, bis = seiten_vorschau(caps, float(at) if seiten else 0.0, st, Wf, int(Wf / ar) // 2 * 2)
        out = []
        for t0, k, bild in steps:
            u = _SEITENBILD.get(k)
            if u is None:
                bio = io.BytesIO()
                bild().save(bio, "PNG", compress_level=1)
                if len(_SEITENBILD) > 1500:
                    _SEITENBILD.clear()
                u = _SEITENBILD[k] = "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode()
            out.append({"at": round(t0, 3), "img": u, "x": 0, "y": 0, "w": 1, "h": 1})
        return {"steps": out, "bis": round(bis, 3)}
    key = json.dumps([text, st, W, H, round(float(dur), 2), ws, r2], sort_keys=True)
    if key in _CAPPREV:
        return _CAPPREV[key]
    col = caption_colors(1, st, random.Random(0))[0][0]
    if col == "auto":
        col = CAP_AUTO_LOOK.get(look, CAP_AUTO)[0]
    elif col == "flash":
        col = CAP_FLASH_BASE
    bst = 0.9 if st.get("contrast") == "stark" else 0.0
    rs = cap_seed(text)
    # v2.54 – „ich verlass mich auf die Vorschau“: in Videogröße rechnen und verkleinern. Klein gerechnet hatten Kopierer, Gotik und Röhre
    # gröberes Korn als im Video (kurze Bildseite 1080 wie in FORMATS).
    W1, H1 = (1080, int(1080 / ar) // 2 * 2) if ar <= 1 else (int(1080 * ar) // 2 * 2, 1080)   # nie kleiner: sonst bricht mancher Text anders um
    from PIL import Image
    plan = cap_reveal_plan(text, st, 0.0, float(dur), ws, r2) if st.get("anim") in ("wort", "mit", "tippen", "pop") or r2 is not None \
        else [(0.0, None)]
    if look in CAP_FLIMMER:
        plan = flimmer_plan(plan, look, float(dur))
    boil = CAP_BOIL.get(look) if len(plan) == 1 else None
    if boil:
        plan = [(j * boil[1], None) for j in range(boil[0])]     # die Varianten einmal, das Fenster lässt sie kreisen (loop)

    def stufe(jb, rv):
        png, (x0, y0, w1, h1) = cap_image(text, dict(st, _boil=jb) if boil else st, W1, H1, col, random.Random(rs), bst, rv)
        if W < W1:
            img = Image.open(io.BytesIO(png)).resize((max(1, round(w1 * W / W1)), max(1, round(h1 * W / W1))), Image.BOX)
            bio = io.BytesIO()
            img.save(bio, "PNG", compress_level=1)
            png = bio.getvalue()
        return {"img": "data:image/png;base64," + base64.b64encode(png).decode(), "x": x0 / W1, "y": y0 / H1, "w": w1 / W1, "h": h1 / H1}
    # Blinken/Zurücklöschen: gleiche Stufe = gleiches Bild; beim Kochen ist jede Stufe eine eigene Variante
    wer = [jb if boil else rv for jb, (_, rv) in enumerate(plan)]
    neu = {w_: (jb, plan[jb][1]) for jb, w_ in reversed(list(enumerate(wer)))}
    fertig = dict(zip(neu, nebenher([lambda a_=a_: stufe(*a_) for a_ in neu.values()])))
    out = [dict(fertig[w_], at=round(t0, 3)) for w_, (t0, _) in zip(wer, plan)]
    if boil:                                             # alle Varianten stehen wie die erste (so macht es auch das Video)
        for x_ in out:
            x_["x"] = out[0]["x"]
    r = {"steps": out}
    if boil:
        r["loop"] = boil[0] * boil[1]
    if st.get("anim") == "flacker":                      # dieselben Aussetzer wie im Video
        r["offs"] = [[round(p, 3), round(q, 3)] for p, q in flicker_offs(0.0, float(dur), random.Random(rs))]
    if look == "gotik":
        r["sway"] = 1
    if len(_CAPPREV) > 300:
        _CAPPREV.clear()
    _CAPPREV[key] = r
    return r


def caption_png(text, style, W, H, color, rnd, out, boost=0.0, reveal=None):
    """Eine Textzeile als durchsichtiges PNG in Videogröße. boost (0…1) kommt aus der Kontrast-Messung
    (legibility_boost): je schlechter lesbar auf dem Hintergrund, desto kräftiger Halo und weiche Abdunklung.
    Gibt (Pfad, Kasten x, y, b, h) zurück."""
    if style.get("look") in CAP_PROF:
        return caption_png2(text, style, W, H, color, rnd, out, boost, reveal)
    lazy_import("PIL", ["pillow"])
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    key = style.get("font") if style.get("font") in FONTS else "anton"
    _, _, stretch, weight, fscale = FONTS[key]
    fp = font_path(key)
    look = style.get("look") if style.get("look") in CAP_LOOKS else "vhs"
    if style.get("upper", True):
        text = text.upper()
    text = text.replace("'", "’")
    forced = [x.strip() for x in text.split("/") if x.strip()]
    text = " ".join(forced)
    words = text.split()
    lines = [text]
    if len(forced) > 1:
        lines = forced[:3]                              # „/“ im Text = hier umbrechen (von dir gesetzt)
    elif len(words) >= 3 and len(text) > 15:
        lines = split_two(words)                        # längere Zeilen zweizeilig statt winzig
    elif (len(words) == 2 and min(len(w) for w in words) >= 3 and max(len(w) for w in words) <= 5
            and max(len(w) for w in words) <= 1.7 * min(len(w) for w in words) and rnd.random() < 0.5):
        lines = words                                   # gestapelt wie „MOVE / OUT“ – nie bei „I / SEE“
    size = int(W * CAP_BASE * float(style.get("size") or 1.0) * fscale * (0.7 if look == "spaced" else 1.0))
    maxw = W * (0.94 if look in ("vhs", "glow", "neon") else 0.86)
    track = 0.2 if look == "spaced" else 0.0            # gesperrt: Laufweite in Anteilen der Schriftgröße

    def load(sz):
        f = ImageFont.truetype(fp, sz)
        if weight:
            try:                                        # variable Schrift: Gewicht + große optische Größe
                f.set_variation_by_axes([weight if b"eight" in (a.get("name") or b"") else
                                         a.get("maximum", a.get("default")) if b"ptical" in (a.get("name") or b"") else
                                         a.get("default") for a in f.get_variation_axes()])
            except Exception:
                pass
        return f

    def lw_of(f, l):
        if not track:
            return f.getbbox(l)[2] - f.getbbox(l)[0]
        return sum(f.getlength(ch) for ch in l) + track * f.size * (len(l) - 1)

    def measure(sz):
        f = load(sz)
        return f, max(lw_of(f, l) for l in lines)
    f, tw = measure(size)
    if tw > maxw * 1.45 and len(words) >= 3 and len(lines) == 1:
        lines = split_two(words)                        # zu lang für eine Zeile → zweizeilig statt winzig
        f, tw = measure(size)
    while tw > maxw and size > 30:   # lange Zeilen schrumpfen, kurze bleiben groß
        size = int(size * maxw / tw * 0.98)
        f, tw = measure(size)
    want = W * CAP_FILL * min(1.0, float(style.get("size") or 1.0))
    if tw < want * 0.98 and look != "spaced":           # kurze Zeilen („MILANO ICE“) sonst winzig mitten im Bild
        s2 = int(size * min(CAP_GROW, want / max(1.0, tw), maxw / max(1.0, tw) * 0.98))
        if s2 > size:
            size = s2
            f, tw = measure(size)
    hb = f.getbbox("H")
    lh = int((hb[3] - hb[1]) * (1.22 if not track else 1.6))
    pad = int(size * {"glow": 0.9, "neon": 1.3}.get(look, 0.4))
    cw, ch = int(tw + 2 * pad), int(lh * len(lines) + 2 * pad)
    mask = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(mask)
    sw = max(2, size // 22) if look == "outline" else 0
    for i, l in enumerate(lines):
        lw = lw_of(f, l)
        x, y = (cw - lw) / 2, pad + i * lh - hb[1]
        if track:
            for chr_ in l:
                d.text((x, y), chr_, font=f, fill=255)
                x += f.getlength(chr_) + track * f.size
        else:
            d.text((x - f.getbbox(l)[0], y), l, font=f, fill=255, stroke_width=sw, stroke_fill=255)
            if sw:                                      # Kontur: Innenfläche wieder ausstanzen
                d.text((x - f.getbbox(l)[0], y), l, font=f, fill=0)
    mask = mask.resize((cw, int(ch * stretch)), Image.LANCZOS)
    cw, ch = mask.size
    if look == "vhs":
        # VHS: horizontal verschmiert, weich, einzelne Zeilen versetzt
        sm = mask.resize((max(8, cw // 7), max(8, int(ch / 2.2))), Image.BILINEAR).resize((cw, ch), Image.BICUBIC)
        mask = Image.blend(mask.filter(ImageFilter.GaussianBlur(2.2)), sm, 0.5)
        mask = mask.point(lambda v: min(255, int(v * 1.35)))
        for _ in range(rnd.randint(0, 3)):
            y0 = rnd.randint(0, max(1, ch - 12)); hh = rnd.randint(2, max(3, ch // 30))
            band = mask.crop((0, y0, cw, y0 + hh))
            mask.paste(0, (0, y0, cw, y0 + hh))
            mask.paste(band, (rnd.choice([-1, 1]) * rnd.randint(2, max(3, cw // 160)), y0))
    elif look == "raster":
        # v2.14 „aufgerastert“: Schrift aus groben Pixeln mit dunkler Fuge – wie LED-Wand/alter Bildschirm
        b = max(4, int(round(size / 19.0)))
        gx, gy = cw // b + 1, ch // b + 1
        small = mask.resize((gx * b, gy * b)).resize((gx, gy), Image.BOX).point(lambda v: 255 if v > 150 else 0)
        up = small.resize((gx * b, gy * b), Image.NEAREST)
        cell = Image.new("L", (b, b), 0)
        g_ = max(1, b // 5)
        ImageDraw.Draw(cell).rectangle((0, 0, b - 1 - g_, b - 1 - g_), fill=255)
        grid = Image.new("L", (gx * b, gy * b), 0)
        for yy in range(gy):
            for xx in range(gx):
                grid.paste(cell, (xx * b, yy * b))
        mask = Image.composite(up, Image.new("L", up.size, 0), grid).crop((0, 0, cw, ch))
    rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dark = sum(rgb) < 200                              # schwarze Schrift → heller Schatten
    boost = max(0.0, min(1.0, float(boost or 0)))
    if boost > 0.02:
        # Halo: Buchstaben etwas aufgedickt + weich – trennt die Schrift vom Bild, ohne wie ein Kasten auszusehen
        k = max(3, int(size / 13)) | 1
        hal = mask.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(max(2.0, size / 9.0)))
        # v2.14: bei VHS nur ein enger, schwächerer Halo – der große weiche Schatten machte aus VHS „normale Untertitel“
        if look == "vhs":
            hal = mask.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(max(1.5, size / 16.0)))
        hal = hal.point(lambda v, a=(0.5 + 0.9 * boost) * (0.65 if look == "neon" else 0.6 if look == "vhs" else 1.0): min(255, int(v * a)))
        g = Image.new("RGBA", (cw, ch), (255, 255, 255, 0) if dark else (0, 0, 0, 0)); g.putalpha(hal)
        layer.alpha_composite(g)
    if look == "vhs":
        # v2.14 – Bericht 08.12.: „Schrift ist irgendwie nicht VHS“. Die Farbränder waren im Video ~3 px (Vorschau im
        # Programm umgerechnet ~7 px) und gingen auf hellem Bild unter. Jetzt wie die Vorschau + typisches Band-Bild:
        # kräftiger Rot/Blau-Versatz, Nachzieh-Schlieren nach rechts, Zeilenstruktur.
        off = max(3, int(round(W * 0.0065)))
        for k_, a_ in ((1.6, 0.22), (3.2, 0.13), (5.5, 0.07)):    # Luma-Schliere (Band zieht nach)
            tr = Image.new("RGBA", (cw, ch), rgb + (0,)); tr.putalpha(mask.point(lambda v, a_=a_: int(v * a_)))
            layer.alpha_composite(tr, (int(off * k_), 0))
        ghost_r = Image.new("RGBA", (cw, ch), (255, 30, 50, 0)); ghost_r.putalpha(mask.point(lambda v: int(v * 0.75)))
        ghost_b = Image.new("RGBA", (cw, ch), (30, 110, 255, 0)); ghost_b.putalpha(mask.point(lambda v: int(v * 0.75)))
        layer.alpha_composite(ghost_r, (-off, 0)); layer.alpha_composite(ghost_b, (off, 0))
        lines_ = Image.new("L", (1, ch), 255)                    # Zeilen: jede dritte etwas dunkler
        for yy in range(0, ch, 3):
            lines_.putpixel((0, yy), 175)
        mask = Image.composite(mask, Image.new("L", (cw, ch), 0), lines_.resize((cw, ch)))
    elif look == "glow":                                # Neon: weiter Schein + enger Schein, Kern heller als die Farbe
        for rad, k in ((size / 2.2, 0.9), (size / 7, 1.0)):
            g = Image.new("RGBA", (cw, ch), rgb + (0,)); g.putalpha(mask.filter(ImageFilter.GaussianBlur(rad)).point(lambda v, k=k: min(255, int(v * 1.6 * k))))
            layer.alpha_composite(g)
        rgb = tuple(int(c + (255 - c) * 0.55) for c in rgb)
    elif look == "neon":                                # Leuchtröhre: weiter + mittlerer + enger Schein in voller Farbe
        for rad, k in ((size / 1.5, 0.75), (size / 4.0, 1.0), (size / 11.0, 1.0)):
            g = Image.new("RGBA", (cw, ch), rgb + (0,))
            g.putalpha(mask.filter(ImageFilter.GaussianBlur(rad)).point(lambda v, k=k: min(255, int(v * 2.4 * k))))
            layer.alpha_composite(g)
        tube = Image.new("RGBA", (cw, ch), rgb + (0,)); tube.putalpha(mask.filter(ImageFilter.MaxFilter(3)))
        layer.alpha_composite(tube)
    elif look == "raster":                              # Pixel leuchten leicht (wie Bildschirm), dunkle Kante für Lesbarkeit
        sh = Image.new("RGBA", (cw, ch), (255, 255, 255, 0) if dark else (0, 0, 0, 0))
        sh.putalpha(mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(max(1, size / 22))).point(lambda v: int(v * 0.6)))
        layer.alpha_composite(sh, (0, max(2, size // 30)))
        g = Image.new("RGBA", (cw, ch), rgb + (0,))
        g.putalpha(mask.filter(ImageFilter.GaussianBlur(max(2.0, size / 7.0))).point(lambda v: min(255, int(v * 0.9))))
        layer.alpha_composite(g)
    elif look == "spaced":                              # Clean gesperrt: nur ein Hauch Schatten, damit es lesbar bleibt
        sh = Image.new("RGBA", (cw, ch), (255, 255, 255, 0) if dark else (0, 0, 0, 0))
        sh.putalpha(mask.filter(ImageFilter.GaussianBlur(max(1, size / 10))).point(lambda v: v * 0.35))
        layer.alpha_composite(sh)
    else:
        sh = Image.new("RGBA", (cw, ch), (255, 255, 255, 0) if dark else (0, 0, 0, 0))
        sh.putalpha(mask.filter(ImageFilter.GaussianBlur(size / 18)).point(lambda v: v * (0.4 if dark else 0.55)))
        layer.alpha_composite(sh, (0, max(2, size // 40)))
    body = Image.new("RGBA", (cw, ch), rgb + (0,)); body.putalpha(mask)
    layer.alpha_composite(body)
    if look == "neon":                                  # glühender Kern: fast weiß, nur innen (Rand bleibt satt farbig)
        k = max(3, int(size / 16)) | 1
        core = Image.new("RGBA", (cw, ch), tuple(int(c + (255 - c) * 0.78) for c in rgb) + (0,))
        core.putalpha(mask.filter(ImageFilter.MinFilter(k)).filter(ImageFilter.GaussianBlur(max(1.0, size / 40.0))))
        layer.alpha_composite(core)
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cy = {"mitte": 0.47, "unten": 0.72, "oben": 0.25}.get(style.get("pos") or "mitte", 0.47)
    x0, y0 = int((W - cw) / 2), int(H * cy - ch / 2)
    if boost > 0.4:
        # sehr heller/unruhiger Hintergrund: zusätzlich eine weiche Abdunklung hinter dem Textblock (keine Kante sichtbar)
        sc = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sc).rounded_rectangle((x0 + pad * 0.6, y0 + pad * 0.5, x0 + cw - pad * 0.6, y0 + ch - pad * 0.5),
                                             radius=int(size * 0.5), fill=255)
        sc = sc.filter(ImageFilter.GaussianBlur(size * 0.55)).point(lambda v, a=(boost - 0.4) * (0.3 if look == "vhs" else 0.6): int(v * a))
        s_ = Image.new("RGBA", (W, H), (255, 255, 255, 0) if dark else (0, 0, 0, 0)); s_.putalpha(sc)
        frame.alpha_composite(s_)
    frame.alpha_composite(layer, (x0, y0))
    frame.save(out, optimize=False, compress_level=1)
    return out, (x0, y0, cw, ch)


def caption_colors(n, style, rnd):
    mode = style.get("color") or "bunt"
    if mode == "auto":
        return [["auto"]] * n                          # v2.15: Weiß oder Schwarz, je nachdem was auf dem Bild besser lesbar ist
    if mode in CAP_SOLID:
        return [[CAP_SOLID[mode]]] * n
    if mode == "eigen" and re.match(r"^#[0-9a-fA-F]{6}$", str(style.get("custom") or "")):
        return [[style["custom"]]] * n
    if mode == "flash":
        return [["flash"]] * n                         # wird in burn_captions pro Bild eingefärbt
    if mode in CAP_PALETTES:
        pal = CAP_PALETTES[mode]
        k = rnd.randrange(len(pal))
        return [[pal[(k + i * 2) % len(pal)]] for i in range(n)]
    out, prev = [], None
    for _ in range(n):
        c = rnd.choice([x for x in CAP_COLORS if x != prev])
        seq = [c]
        if rnd.random() < 0.3:                         # Farbe springt mitten in der Zeile (wie im Beispiel)
            seq.append(rnd.choice([x for x in CAP_COLORS if x != c]))
        out.append(seq)
        prev = seq[-1]
    return out
