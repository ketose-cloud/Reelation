# v2.46 – Nachricht 20.12.: „auf Instagram und TikTok darf man nicht zu krass in die Breite gehen, weil da diese Optionen sind –
# man muss links und rechts Abstand lassen. Oben und unten darf man deutlich näher dran, natürlich nicht auf Anschlag, so wie
# es ein Mensch im Programm gesetzt hätte.“ Satzspiegel (Anteile: Rand links/rechts von W, oben, unten von H) je Format-Art.
# Vorher genau andersrum: Vollschreiben/Collage bis 3,5 % an die Seiten, oben 11 % und unten 21 % frei.
# v3.5 – „die Texte gehen wieder zu weit runter und an die Seite, wo bei Insta und Co die Bedienelemente sind“ + zwei Schablonen: Im Hochformat gilt
# jetzt das Strengere aus beiden (oben 11 %, unten 16 %, rechts 15 %), dazu die Ecke mit den Knöpfen (KNOPF). Links gleich viel, damit es mittig bleibt.
TEXT_FRAME = {"hoch": (0.15, 0.11, 0.16), "fast": (0.08, 0.065, 0.075), "quer": (0.085, 0.065, 0.065)}


KNOPF = (0.8, 0.6)       # Hochformat: ab hier (rechts von x, unter y) stehen Herz, Kommentar, Teilen


def text_frame(W, H, eng=False):
    """Fläche für Text (x0, x1, oben, unten) in Pixeln – ohne die Bedienelemente der Apps. eng = Text reicht bis neben die Knöpfe."""
    a = W / float(H)
    side, top, bot = TEXT_FRAME["hoch" if a < 0.7 else "quer" if a > 1.05 else "fast"]
    if eng and a < 0.7:
        side = 1 - KNOPF[0]
    return W * side, W * (1 - side), H * top, H * (1 - bot)


def safe_y(y0, bh, W, H, pad=0):
    """Text innerhalb des Satzspiegels halten (v2.46: oben/unten knapp, in jedem Format). pad = leerer Rand des
    PNG-Kastens für Schein/Schatten, der darf drüber."""
    _, _, top, bot = text_frame(W, H)
    return int(max(top - pad, min(y0, bot - bh + pad)))


# v2.26 – Bericht 11.12. 22:29: Blocksatz „doch du bist / ein profi“ mit riesigen Lücken, zweite Zeile klebte links.
# Ursache: Bei Größe < 100 % wurde die Schrift gedeckelt, die Blocksatz-Zeile aber weiter auf die volle Kastenbreite
# gezogen (Lücken bis 1,2 × Schriftgröße), die letzte Zeile stand am linken Kastenrand. Jetzt wird jede Zeile als
# eigene Maske gesetzt, der Block ist so breit wie seine längste Zeile, Blocksatz nur bei kleinen Lücken.
# Gleichzeitig: Schrift-Profile nach den Beispielbildern (Röhre, Plakat, Sticker, Gotik, Mix, Digital) und
# Anzeige-Muster (Wort für Wort, Tippen, Pop). Vorschau und Video kommen aus DEMSELBEN Code (/api/capprev).
_FONT_CACHE = {}
CAP_LUFT = 1.25    # v2.64: so viel breiter als üblich darf ein Block werden, wenn er dadurch eine Zeile weniger braucht


def font_load(key, sz):
    """Schrift in Pixelgröße, mit Achsen für variable Schriften (Gewicht, Breite, Rundung). Je Thread zwischengespeichert –
    FreeType-Objekte sollen nicht von zwei Threads gleichzeitig benutzt werden."""
    from PIL import ImageFont
    sz = max(8, int(round(sz)))
    k = (key, sz, threading.get_ident())
    f = _FONT_CACHE.get(k)
    if f is not None:
        return f
    f = ImageFont.truetype(font_path(key), sz)
    ax = FONTS.get(key, FONTS["anton"])[3]
    if ax:
        want = ax if isinstance(ax, dict) else {"Weight": ax}
        try:
            f.set_variation_by_axes([want.get((a.get("name") or b"").decode("latin-1", "ignore"), a.get("default"))
                                     for a in f.get_variation_axes()])
        except Exception:
            pass
    if len(_FONT_CACHE) > 600:
        _FONT_CACHE.clear()
    _FONT_CACHE[k] = f
    return f


def fonts_prefetch():
    for k in sorted({f for p in CAP_PROF.values() for f in (p["font"], p.get("font2")) if f}):
        try:
            font_path(k)
        except Exception as e:
            logline("Schrift %s vorab laden: %r" % (k, e))


def cap_case(text, case, upper=False):
    if case == "lower":
        return text.upper() if upper else text.lower()
    if case == "marker":                                # Großbuchstaben, aber das „i“ bleibt klein (wie im Beispiel)
        return "".join("i" if ch in "iI" else ch.upper() for ch in text)
    if case == "upper":
        return text.upper()
    if case == "title":
        return text[:1].upper() + text[1:]
    return text


CAP_REF = "abends mit mir liegst du hier noch wach und denkst an alles was war und kommt"


def cap_wrap(ws, wl, sp, T, per0):
    """v2.31 – Umbruch nach echter Breite (Pixel) statt Zeichen: so wenig Zeilen wie nötig, dann ausgeglichen (alle Zeilen
    ähnlich breit, wie ein Grafiker setzt), nie auf „der/und/mit …“ enden, kein einsames Wort hinten. wl = Wortbreiten."""
    n = len(ws)
    if n <= 1:
        return [ws]

    def wid(i, j):
        return sum(wl[i:j]) + sp * (j - i - 1)
    k, cur, cnt = 1, 0, 0                               # gierig: wie viele Zeilen braucht es mindestens?
    for i in range(n):
        if cnt and (cnt >= per0 or wid(cur, i + 1) > T):
            k, cur, cnt = k + 1, i, 0
        cnt += 1
    if k == 1:
        return [ws]
    avg = wid(0, n) / k
    INF = float("inf")
    best = {(0, 0): (0.0, None)}                        # (Wörter gesetzt, Zeilen) → (Kosten, vorher)
    for li in range(k):
        for i in range(n):
            if (i, li) not in best:
                continue
            c0 = best[(i, li)][0]
            for j in range(i + 1, n + 1):
                if j - i > per0 + 1 or (wid(i, j) > T and j - i > 1):     # ein Wort mehr als üblich nur gegen Aufpreis
                    break
                if li == k - 1 and j < n:
                    continue
                w = wid(i, j)
                c = ((w - avg) / max(1.0, T)) ** 2
                if j < n and norm_word(ws[j - 1]) in FUNC_WORDS:
                    c += 0.45 if norm_word(ws[j - 1]) in ENG_WORDS else 0.25
                if j < n and re.search(r"[,;:.!?]$", ws[j - 1]):
                    c -= 0.12
                if j - i == 1 and n >= 3:
                    c += 0.12
                if j - i > per0:
                    c += 0.2
                key = (j, li + 1)
                if c0 + c < best.get(key, (INF,))[0]:
                    best[key] = (c0 + c, i)
    if (n, k) not in best:
        return [ws[i:i + max(1, per0)] for i in range(0, n, max(1, per0))]
    out, j, li = [], n, k
    while li:
        i = best[(j, li)][1]
        out.insert(0, ws[i:j])
        j, li = i, li - 1
    return out


# v2.45 – Bericht 20.12.: „bei allen Texten ist die Ausfüllung des Bildschirms in den verschiedenen Formaten nicht immer optimal“.
# Gemessen (v245/fillm.py, 11 Stile × 8 Formate): Satz und Umbruch richteten sich nach der KURZEN Bildseite – im Querformat stand
# deshalb ein schmaler, hoher Block wie im Hochformat in der Mitte (Blocksatz 16:9: 22 % der Breite, 21:9: 16 %; Plakat 24–32 %).
# Jetzt wächst mit der Breite des Formats: Blockbreite (bis zur echten Bildbreite), Wörter/Zeichen je Zeile und etwas die Schrift.
# Hochformat und Quadrat bleiben genau wie bisher (dort hast du Größe und Umbruch eingestellt), Untertitel (minref) auch.
def cap_wide(P, W, H):
    """0 bei Hoch/Quadrat, wächst mit dem Seitenverhältnis (16:9 ≈ 0,78, 21:9 ≈ 1,37 – gedeckelt bei 1,4)."""
    if P.get("minref") or W <= H:
        return 0.0
    return min(1.4, W / float(H) - 1.0)


def cap_per(P, W, H):
    """Wörter/Zeichen je Zeile fürs Format: quer mehr in eine Zeile statt hoher Stapel."""
    k = cap_wide(P, W, H)
    p0, p1 = P["per"]
    return (p0 + int(round(2.4 * k)), int(round(p1 * (1 + 0.35 * k))))


def solo_lines(words, maxz=99):
    """v2.67 Untereinander: ein Wort je Zeile. Alleinstehende Zeichen („–“) bleiben beim Wort davor. Passen mehr als maxz Zeilen nicht
    ins Bild (Querformat), rücken die kürzesten Nachbarn zusammen – die Reihenfolge bleibt, also auch „Wort für Wort“."""
    ls = []
    for w in words:
        if ls and not norm_word(w):
            ls[-1].append(w)
        else:
            ls.append([w])
    while len(ls) > max(1, maxz):
        k = min(range(len(ls) - 1), key=lambda i: len(" ".join(ls[i] + ls[i + 1])))
        ls[k:k + 2] = [ls[k] + ls[k + 1]]
    return ls


def solo_satz(text, P, upr, cap, T, wsf, W, H):
    """Zeilen und Schriftgröße für die Säule: feste Größe, erst ab zu vielen Wörtern kleiner (bis 72 %), danach Wörter zusammenrücken."""
    words = [w for l, _ in cap_lines(text, "turm", upr) for w in l]
    hoch = H * (0.72 if W < 0.7 * H else 0.84)
    top, dsc = _cap_vref(font_load(P["font"], 200), False)
    zh = (top + dsc) / 200.0 + P["gap"]                 # Zeilenabstand je Pixel Schriftgröße
    n = len(solo_lines(words))
    s = min(cap, max(0.72 * cap, hoch / (zh * n)))
    ls = solo_lines(words, int(hoch / (zh * s) + 1e-6))
    f = font_load(P["font"], 200)
    breit = max(sum(f.getlength(w) for w in l) + f.getlength(" ") * wsf * (len(l) - 1) for l in ls)
    return [(l, 0) for l in ls], min(s, 200 * T / max(1.0, breit))


def stapel_lines(ws, zl):
    """v2.88 – Plakat/Mix: ws auf zl Reihen verteilen, nach Sinn statt stur zwei Wörter je Reihe („SCHEISS / DRAUF WIR / SIND ALLE / BALLER“ →
    „SCHEISS DRAUF / WIR SIND / ALLE BALLER“). Jede Reihe füllt später die Breite, deshalb sollen sie ähnlich lang sein."""
    n, zl = len(ws), max(1, min(zl, len(ws)))
    if zl == 1 or n > 12:
        return None if n > 12 else [ws]
    best = None
    for cuts in itertools.combinations(range(1, n), zl - 1):
        ls = [ws[a:b] for a, b in zip((0,) + cuts, cuts + (n,))]
        lg = [math.log(len(" ".join(l)) + 1.0) for l in ls]
        m = sum(lg) / zl
        c = 1.6 * (sum((x - m) ** 2 for x in lg) / zl) ** 0.5
        for l in ls[:-1]:
            w = norm_word(l[-1])
            c += 0.6 if w in ENG_WORDS else 0.2 if w in FUNC_WORDS else -0.3 if re.search(r"[,;:.!?]$", l[-1]) else 0
        if best is None or c < best[0] - 1e-9:
            best = (c, ls)
    return best[1]


def mix_ende(words):
    """Mix: wie viele Wörter hinten in Schreibschrift stehen (1–3) – ein Stück, das zusammengehört und nicht zu lang ist („in der / Prada“ nie)."""
    n = len(words)

    def kosten(k):
        w = norm_word(words[n - k - 1])
        return (0.5 * abs(k - 0.4 * n) + (0.8 if w in ENG_WORDS else 0.25 if w in FUNC_WORDS else 0)
                + 0.12 * max(0, len(" ".join(words[-k:])) - 12))
    return min(range(1, min(3, n - 1) + 1), key=kosten)


def cap_lines(text, look, upper=False, fit=None, per=None):
    """Zeilen als [(Wörter, Rolle)]. Rolle 0 = Hauptschrift, 1 = zweite Schrift (Mix: Schreibschrift).
    fit = (Schrift, Wortabstand, Zielbreite): v2.31 Umbruch nach Pixeln bei FESTER Größe (sonst nach Zeichen).
    per = (Wörter, Zeichen) je Zeile fürs Format (v2.45, cap_per), sonst das Profil."""
    P = CAP_PROF[look]
    per = per or P["per"]
    text = re.sub(r"\s+", " ", str(text).replace("'", "’")).strip()
    forced = [x.strip() for x in text.split("/") if x.strip()]
    words = " ".join(forced).split() or ["…"]

    def brk(ws, per):
        out, cur = [], []
        for w in ws:
            if cur and (len(cur) >= per[0] or len(" ".join(cur + [w])) > per[1]):
                out.append(cur)
                cur = []
            cur.append(w)
        out.append(cur)
        if len(out) > 1 and len(out[-1]) == 1 and len(out[-2]) >= 3:    # kein einsames Wort hinten, wenn's geht
            out[-1].insert(0, out[-2].pop())
        return out
    if P.get("solo"):                                   # „/“ spielt hier keine Rolle, es steht sowieso jedes Wort allein
        return [([cap_case(w, P["case"], upper) for w in l], 0) for l in solo_lines(words)]
    if P["align"] == "mix":
        if len(forced) > 1:
            ls = [(f.split(), k % 2) for k, f in enumerate(forced[:4])]
        elif len(words) == 1:
            ls = [(words, 0)]
        else:
            ns = mix_ende(words)                                       # hinten 1–3 Wörter in Schreibschrift
            z = brk(words[:-ns], per)
            ls = [(l, 0) for l in stapel_lines(words[:-ns], min(2, len(z))) or z] + [(words[-ns:], 1)]
        return [([cap_case(w, "upper" if r == 0 else "keep") for w in l], r) for l, r in ls]
    case = P["case"]
    if fit and P["align"] != "stack":
        f, wsf, T, breit = fit if len(fit) == 4 else tuple(fit) + (fit[2],)
        cw = [cap_case(w, case, upper) if case != "title" else w for w in words]
        sp = f.getlength(" ") * wsf
        segs, k = ([f_.split() for f_ in forced[:4]] if len(forced) > 1 else [words]), 0
        ls = []
        for seg in segs:
            sw = cw[k:k + len(seg)]
            k += len(seg)
            wl = [f.getlength(w) for w in sw]
            p0 = per[0] if not P.get("maxl") and len(segs) == 1 else 99
            z = cap_wrap(sw, wl, sp, T, p0)
            # v2.64 – „KANNST / GAR NICHT / GLAUBEN ABER“ im Querformat: Spart etwas mehr Breite eine ganze Zeile, dann so (gleiche Schriftgröße)
            if breit > T and len(z) > 1:
                z2 = cap_wrap(sw, wl, sp, breit, p0 + 1)
                klebt = [sum(norm_word(l[-1]) in ENG_WORDS for l in q[:-1]) for q in (z, z2)]     # v2.88: „GAS JA DIE / TAUGEN WAS“ genauso vermeiden
                if (len(z2) < len(z) or len(z2) == len(z) and klebt[1] < klebt[0]) and all(sum(f.getlength(w) for w in l) + sp * (len(l) - 1) <= breit for l in z2):
                    z = z2
            ls += z
        if case == "title":
            return [([cap_case(w, "title") if i == 0 and j == 0 else w for j, w in enumerate(l)], 0) for i, l in enumerate(ls)]
        return [(l, 0) for l in ls]
    ls = [l.split() for l in forced[:4]] if len(forced) > 1 else brk(words, per)
    if P["align"] == "stack" and len(forced) <= 1:
        ls = stapel_lines(words, min(3, len(ls))) or ls
    maxl = P.get("maxl")                                # v2.28 nur Untertitel: höchstens 2 Zeilen (wie Netflix) – Reel-Stile bleiben wie sie sind
    if maxl and len(forced) <= 1 and len(ls) > maxl:             # zu viel Text → gleichmäßig auf maxl Zeilen verteilen (Schrift wird kleiner)
        cpl = int(math.ceil(len(" ".join(words)) / float(maxl)))
        while len(ls) > maxl:
            ls = brk(words, (99, cpl))
            cpl += 2
    if case == "title":                                 # nur der allererste Buchstabe groß, nicht jedes Wort
        return [([cap_case(w, "title") if i == 0 and j == 0 else w for j, w in enumerate(l)], 0) for i, l in enumerate(ls)]
    return [([cap_case(w, case, upper) for w in l], 0) for l in ls]


def _cap_vref(f, upper, text=""):
    """Feste Höhen der Schrift über/unter der Grundlinie (Versalhöhe bzw. Oberlänge, Unterlänge) – NICHT nach dem Text,
    sonst steht „ja“ anders als „Hoch“. v2.45: Versalien mit Umlaut-Punkten (ÄÖÜ) bekommen Platz dafür – bei Plakat
    (eng gestapelt) lagen die Punkte sonst in der Zeile darüber („FLÜSSIG“ las sich als „FLUSSIG“ + Punkt zwischen den Wörtern)."""
    top = -f.getbbox("H", anchor="ls")[1]
    if upper:
        if any(ch in "ÄÖÜ" for ch in text):
            top = max(top, -f.getbbox("Ü", anchor="ls")[1] + 0.04 * f.size)
        return float(top), 0.0
    return float(max(top, -f.getbbox("dhklb", anchor="ls")[1])), float(max(0, f.getbbox("gjpqy", anchor="ls")[3]))


def _cap_line_mask(words, f, gaps, sy=1.0, reveal=None, start=(0, 0), rand=0):
    """Eine Zeile als L-Maske, waagrecht eng beschnitten nach der VOLLEN Zeile (Teil-Einblendungen stehen gleich), senkrecht
    v2.31 der volle Schriftrahmen – gibt (Maske, Zähler, Grundlinie in der Maske) zurück.
    reveal: None = alles, ("w", k) = die ersten k Wörter (über alle Zeilen gezählt), ("c", k) = die ersten k Zeichen,
    ("t", k, falsch, cursor) = getippt: k richtige Zeichen, dann die vertippten, dann der Strich (rand = Platz dafür am Zeilenende)."""
    from PIL import Image, ImageDraw
    asc, desc = f.getmetrics()
    widths = [f.getlength(w) for w in words]
    tw = sum(widths) + sum(gaps)
    m = int(f.size * 0.5)
    im = Image.new("L", (int(tw) + 2 * m + int(rand), asc + desc + 2 * m), 0)
    part = Image.new("L", im.size, 0) if reveal else None
    d, dp = ImageDraw.Draw(im), ImageDraw.Draw(part) if reveal else None
    x, (wi, ci) = float(m), start
    for j, (w, ww) in enumerate(zip(words, widths)):
        d.text((x, m), w, font=f, fill=255)
        if reveal:
            if reveal[0] == "w" and wi < reveal[1]:      # v2.30: ("w", k, kp) → Wörter ab kp erst halb (weich einblenden)
                dp.text((x, m), w, font=f, fill=255 if len(reveal) < 3 or wi < reveal[2] else 110)
            elif reveal[0] == "c" and ci < reveal[1]:
                dp.text((x, m), w[:max(0, reveal[1] - ci)], font=f, fill=255)
            elif reveal[0] == "t" and ci <= reveal[1]:
                k = reveal[1] - ci
                dp.text((x, m), w[:k], font=f, fill=255)
                if k <= len(w) and (reveal[2] or reveal[3]):     # hier steht die Hand gerade
                    xe = x + f.getlength(w[:k])
                    dp.text((xe, m), reveal[2], font=f, fill=255)
                    if reveal[3]:
                        xe += f.getlength(reveal[2]) + f.size * 0.07
                        hb = f.getbbox("H")
                        dp.rectangle((xe, m + hb[1] - f.size * 0.01, xe + max(2, f.size * 0.055), m + asc + f.size * 0.03), fill=255)
        wi += 1
        ci += len(w) + 1
        x += ww + (gaps[j] if j < len(gaps) else 0)
    bb = im.getbbox() or (0, 0, 1, 1)
    out = (part if reveal else im).crop((bb[0], 0, bb[2] + int(rand), im.height))
    if sy != 1.0:
        out = out.resize((out.width, max(1, int(round(out.height * sy)))), Image.LANCZOS)
    return out, (wi, ci), (m + asc) * sy


_ZIER = {}


def zier_orte(zeile):
    """v2.93 – „nicht nur Sternchen, sondern noch andere Symbole irgendwie so einarbeiten“: wo an einer Zeile welche Symbole sitzen.
    Gerechnet auf dem Pixel-Raster der Schrift: An den Spitzen der Buchstaben (oben, unten, seitlich) wird die Stelle gesucht, an der das Symbol den
    eigenen Buchstaben gerade berührt und keinen anderen verdeckt. Zufall nur aus dem Text, also in Vorschau und Video gleich.
    Gibt [(Zeichen, Nummer in ZIER, x, y, Gruppe)] zurück – x ab Zeilenanfang, y ab Grundlinie nach unten, in Pixeln der Schrift."""
    if zeile in _ZIER:
        return _ZIER[zeile]
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageDraw
    f, R, G = font_load("stern", ZIER_RASTER), 24, 64    # Rand, Zeile der Grundlinie
    rnd = random.Random(zlib.crc32(("zier" + zeile).encode("utf-8", "ignore")))
    breit = int(f.getlength(zeile)) + 2 * R

    def bild(t, x, b=breit, y=G):
        im = Image.new("L", (b, 104), 0)
        ImageDraw.Draw(im).text((x, y), t, font=f, fill=255, anchor="ls")
        return np.asarray(im) > 127
    hoefe = [bild(chr(0xE001 + 2 * k), 12, 25)[G - 12:G + 13] for k in range(len(ZIER))]
    halb = [(int(np.ptp(np.nonzero(h)[1])) / 2, int(np.ptp(np.nonzero(h)[0])) / 2) for h in hoefe]
    alles, belegt, out = bild(zeile, R), np.zeros((104, breit), bool), []
    beutel, zuletzt = [], None
    stellen = [i for i, z in enumerate(zeile) if z.isalnum()]
    rnd.shuffle(stellen)
    voll = {}                                            # je Wort höchstens so viele Symbole, damit man es noch lesen kann
    for i in stellen:
        wort = zeile[:i].count(" ")
        n = len(zeile.split(" ")[wort])
        if voll.get(wort, 0) >= max(1, int(round(0.55 * n))):
            continue
        if not beutel:
            beutel = [k for k, wie in enumerate((3, 2, 2, 1, 1, 1, 1, 2)) for _ in range(wie)]
            rnd.shuffle(beutel)
        beutel.sort(key=lambda k: k == zuletzt)          # nicht zweimal dasselbe hintereinander
        x0 = R + int(round(f.getlength(zeile[:i])))
        eigen = bild(zeile[i], x0)
        ys, xs = np.nonzero(eigen)
        if not len(xs):
            continue
        best = None
        for k in beutel[:3]:
            hof, (hw, hh) = hoefe[k], halb[k]
            for dx, dy in ((-1, -1), (1, -1), (0.15, -1), (-1, 1), (1, 1), (-1, 0.1), (1, 0.1)):
                q = int(np.argmax(xs * dx + ys * dy))    # die Spitze in dieser Richtung
                for ab in (0.55, 0.8, 1.05):
                    x, y = int(round(xs[q] + dx * hw * ab)), int(round(ys[q] + dy * hh * ab))
                    if not (12 <= x < breit - 12 and 14 <= y < 90):
                        continue
                    feld = (slice(y - 12, y + 13), slice(x - 12, x + 13))
                    if (belegt[feld] & hof).any():
                        continue
                    selbst = (eigen[feld] & hof).sum() / hof.sum()
                    fremd = (alles[feld] & hof & ~eigen[feld]).sum() / hof.sum()
                    innen = (eigen[feld] & hof).sum() / eigen.sum()
                    klein = ZIER[k] in ("raute", "funke")
                    if klein and (-6 < y - G < 5 or zeile[i] in "aouAOU" and y < G - 18):
                        continue                         # sonst liest man einen Punkt am Satzende oder ein ä/ö/å
                    if zeile[i] in "ijäöüÄÖÜ" and (eigen[feld] & hof)[:max(0, G - 21 - y + 12)].any():
                        continue                         # die Punkte selbst bleiben ganz
                    luecke = 0 < x - R < breit - 2 * R and not alles[G - 32:G + 8, x - 2:x + 3].any() and y > G - 32
                    kosten = 0.6 * luecke + abs(selbst - 0.12) * 2 + fremd * 4 + innen * 5 + (0.3 if selbst < 0.02 else 0) + rnd.random() * 0.35
                    if best is None or kosten < best[0]:
                        best = (kosten, k, x, y, feld)
        if best and best[0] < 1.0:
            _, k, x, y, feld = best
            beutel.remove(k)
            zuletzt = k
            belegt[feld] |= hoefe[k]
            voll[wort] = voll.get(wort, 0) + 1
            out.append((i, k, x - R, y - G, len(out) % 12))
    if len(_ZIER) > 500:
        _ZIER.clear()
    _ZIER[zeile] = out
    return out


def zier_sichtbar(i, zeile, reveal, start):
    """Wie weit das Symbol am i-ten Zeichen der Zeile schon zu sehen ist (0–255) – es kommt mit seinem Buchstaben."""
    if not reveal:
        return 255
    if reveal[0] == "w":
        w = start[0] + zeile[:i].count(" ")
        return 0 if w >= reveal[1] else 255 if len(reveal) < 3 or w < reveal[2] else 110
    return 255 if start[1] + i < reveal[1] else 0


def cap_yoff(style):
    """v2.33: selbst verschobene Höhe (Anteil der Bildhöhe, − = höher)."""
    try:
        return max(-0.35, min(0.15, float(style.get("yoff") or 0)))
    except (TypeError, ValueError):
        return 0.0


def cap_mitte(style):
    """Wo die Mitte des Textblocks stehen soll (Anteil der Bildhöhe)."""
    return {"mitte": 0.5, "unten": 0.7, "oben": 0.25}.get(style.get("pos") or "mitte", 0.5) + cap_yoff(style)


def cap_masks(text, style, W, H, reveal=None):
    """Setzt den Text nach dem Profil. Gibt (Masken {Rolle: float-Array}, meta) zurück.
    Alle Einblendungs-Stufen (reveal) haben exakt denselben Rahmen.
    v2.31 – Bericht 14.12. 21:01 „Text springt … muss immer an der gleichen Stelle sein, nicht unterschiedlich hoch“:
    (1) EINE Schriftgröße je Stil (wie ein Grafiker: feste Größe, Umbruch nach Breite) statt „jede Zeile füllt die Breite“
    – nur wenn's sonst nicht passt (lange Wörter, zu viele Zeilen), wird diese eine Zeile kleiner.
    (2) Zeilen stehen auf einem Grundlinien-Raster (Abstand aus der Schrift, nicht aus der Tinte – „ja“ und „Hoch“ gleich).
    (3) meta: mid = Mitte des ganzen Blocks (Versalhöhe Zeile 1 bis Grundlinie der letzten, v2.64), rows = Zeilen-Rahmen (Kasten), tref = Satzbreite."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageDraw
    look = style.get("look")
    P = CAP_PROF[look]
    sz_f = max(0.4, min(2.0, float(style.get("size") or 1.0)))
    upr = bool(style.get("upper"))
    kw = cap_wide(P, W, H)                              # v2.45: Querformat füllt die Breite (vorher Block nach der kurzen Seite)
    per = cap_per(P, W, H)
    BW_ = W if (P.get("minref") or W <= H) else min(W, H * (1.15 + 1.2 * kw))
    fx0, fx1, _, _ = text_frame(W, H, bool(style.get("_eng")))
    if W < 0.7 * H and P.get("fx") == "copy":           # Kopierer verschmiert seitlich über die Buchstaben hinaus
        fx0, fx1 = fx0 + 0.025 * W, fx1 - 0.025 * W
    T = min(P["maxw"] * BW_ * min(1.3, sz_f), fx1 - fx0)  # Zielbreite des Blocks – nie über den Satzspiegel (v2.46)
    cap = P["cap"] * (min(W, H) if P.get("minref") or W > H else W) * sz_f * (1 + 0.3 * kw)    # größte Schrift
    sy = P.get("sy", 1.0)
    wsf = P.get("ws", 1.0)
    tref = None
    if P.get("solo"):
        lines, s = solo_satz(text, P, upr, P["cap"] * min(W, H) * sz_f, min(P["maxw"] * W, fx1 - fx0), wsf, W, H)
        keys, sizes = [P["font"]] * len(lines), [s] * len(lines)
    elif P["align"] in ("stack", "mix"):                # jede Zeile so groß, dass sie die Blockbreite füllt (Plakat-Stil)
        lines = cap_lines(text, look, upr, per=per)
        keys = [P["font2"] if r == 1 else P["font"] for _, r in lines]
        nat = [font_load(k, 200).getlength(" ".join(l)) for (l, _), k in zip(lines, keys)]
        sizes = []
        for (l, r), n in zip(lines, nat):
            c = cap if r == 0 else P.get("cap2", 0.2) * (min(W, H) if W > H else W) * sz_f * (1 + 0.3 * kw)
            sizes.append(min(c, 200 * T * (0.92 if r else 1.0) / max(1.0, n)))
        if P["align"] == "mix":                         # v2.37 „Rechtsdrall – miteinander bündig, insgesamt mittig“: Schreibschrift nie
            mw = max([n * s_ / 200.0 for (_, r), n, s_ in zip(lines, nat, sizes) if r == 0] or [0])   # breiter als die Hauptzeile
            for i, ((_, r), n) in enumerate(zip(lines, nat)):                                      # (inkl. 7° Drehung)
                if r == 1 and mw:
                    sizes[i] = min(sizes[i], 0.97 * mw / (n / 200.0 * 0.9925 + 0.098))
    else:
        key = P["font"]
        ref = " ".join(cap_case(w, P["case"], upr) for w in (CAP_REF + " " + CAP_REF).split())[:per[1]].strip()
        f200 = font_load(key, 200)
        Ts = min(P["maxw"] * BW_ * min(1.3, sz_f), 0.8 * W) if P.get("minref") and W < 0.7 * H else T   # v3.5: Untertitel bleiben so groß wie bisher, nur lange Zeilen weichen aus
        s = min(cap, 200 * Ts / max(1.0, f200.getlength(ref)))   # Satzgröße: eine volle Zeile (per[1] Zeichen) füllt die Breite
        tref = min(T, f200.getlength(ref) * s / 200.0)
        maxl = P.get("maxl") or 4
        s0 = s
        Tb = T if P.get("maxl") else min(CAP_LUFT * T, fx1 - fx0)     # so breit darf eine Zeile werden, wenn das eine Zeile spart
        for _ in range(10):
            f = font_load(key, s)
            lines = cap_lines(text, look, upr, (f, wsf, T, Tb), per)
            sp = f.getlength(" ") * wsf
            wmax = max(sum(f.getlength(w) for w in l) + sp * (len(l) - 1) for l, _ in lines)
            if wmax > Tb * 1.001:                       # ein Wort allein ist zu breit → nur dann kleiner
                s *= max(0.5, Tb / wmax)
                continue
            if len(lines) > maxl and s > 0.72 * s0:
                s *= 0.9
                continue
            break
        lines = cap_lines(text, look, upr, (font_load(key, s), wsf, T, Tb), per)
        keys = [key] * len(lines)
        sizes = [s] * len(lines)
    # Höhe begrenzen (mehrere Zeilen in Plakat-Größe würden das halbe Bild zudecken)
    est = sum(s * P.get("hoch", 0.75 if P["case"] == "upper" else 1.0) * sy * (1 + P.get("gap", 0.2)) for s in sizes)
    if est > 0.4 * H and not P.get("solo"):
        sizes = [s * 0.4 * H / est for s in sizes]
    main = max([s for s, (_, r) in zip(sizes, lines) if r == 0] or sizes)
    rend, cnt, tinte = [], (0, 0), 0
    for i_, ((l, r), k, s) in enumerate(zip(lines, keys, sizes)):
        f = font_load(k, s)
        gaps = [f.getlength(" ") * wsf] * (len(l) - 1)
        full, nxt, bl = _cap_line_mask(l, f, gaps, sy, None, cnt)    # nxt = Wörter/Zeichen bis hierher (über alle Zeilen)
        if r == 1 and W < 0.7 * H:                       # v3.5: die Schwünge der Schreibschrift ragen über die gemessene Breite hinaus
            ib = full.rotate(7, resample=Image.BICUBIC, expand=True).getbbox()
            tb = ib[2] - ib[0] if ib else 0
            if tb > fx1 - fx0:
                s *= (fx1 - fx0) / tb
                f, tb = font_load(k, s), fx1 - fx0
                gaps = [f.getlength(" ") * wsf] * (len(l) - 1)
                full, nxt, bl = _cap_line_mask(l, f, gaps, sy, None, cnt)
            tinte = max(tinte, tb)
        up = r == 0 and (P["case"] in ("upper", "marker") or (P["case"] == "lower" and upr)) and not P.get("solo")      # Säule: gleicher Abstand auch in Großbuchstaben
        rend.append([l, r, f, s, gaps, full, cnt, bl, _cap_vref(f, up, " ".join(l) if i_ > 0 else "")])
        cnt = nxt
    BW = max(x[5].width for x in rend)
    if P["align"] == "justify":                         # Blocksatz nur, wenn die Lücken dabei klein bleiben
        for i, x in enumerate(rend):
            l, f, s, full = x[0], x[2], x[3], x[5]
            extra = BW - full.width
            if len(l) >= 3 and i < len(rend) - 1 and 0 < extra <= 0.4 * s * (len(l) - 1):   # v2.31: max. 0,4 × Größe je Lücke
                x[4] = [g + extra / (len(l) - 1) for g in x[4]]
                x[5] = _cap_line_mask(l, f, x[4], sy)[0]
                if abs(x[5].width - BW) > 2:            # Rundung/Unterschneidung: lieber normal gesetzt lassen
                    x[4] = [f.getlength(" ") * wsf] * (len(l) - 1)
                    x[5] = _cap_line_mask(l, f, x[4], sy)[0]
    gap_f = P.get("gap", 0.2)
    pos, base = [], 0.0
    for i, x in enumerate(rend):
        r, s, full, bl, (top, dsc) = x[1], x[3], x[5], x[7], x[8]
        if i == 0:
            base = top * sy
        elif r == 1:                                    # Mix: Schreibschrift greift ins untere Drittel darüber
            # v2.37 „manchmal sind die Abstände zu groß“: nach der echten Tinte statt der Oberlänge der Schrift setzen –
            # Mr Dafoe hat riesige Oberlängen, Wörter ohne hohe Buchstaben („cry“) hingen sonst weit unter der Hauptzeile
            rot = full.rotate(7, resample=Image.BICUBIC, expand=True)      # gedreht wird später – Tinte gedreht messen
            ib = rot.getbbox()
            it = ib[1] - (rot.height - full.height) / 2 if ib else bl - top * sy
            base += -0.08 * rend[i - 1][8][0] * sy + (bl - it)
        else:                                           # Grundlinien-Raster: Unterlänge davor + Durchschuss + Versalhöhe
            base += rend[i - 1][8][1] * sy + gap_f * s + top * sy
        if P["align"] == "left":
            px = 0.0
        elif P["align"] == "justify":                   # v2.29 „Linkstouch“: kurze letzte Zeile unter dem Block mitteln
            px = 0.0 if full.width >= BW - 2 else (BW - full.width) / 2
        elif r == 1:
            px = (BW - full.width) / 2                  # v2.37: bündig mittig unter der Hauptzeile (vorher +3 % nach rechts)
        else:
            px = (BW - full.width) / 2
        pos.append((px, base - bl, base))
    if W < 0.7 * H and max(BW, tinte) > (2 * KNOPF[0] - 1) * W + 1 and not style.get("_eng"):      # v3.5: reicht der Block bis neben die Knöpfe → schmaler setzen
        tief = 1.0 if style.get("pos") == "untertitel" else cap_mitte(style) + 0.5 * (pos[-1][2] / H)
        if tief > KNOPF[1] - 0.02:
            return cap_masks(text, dict(style, _eng=1), W, H, reveal)
    M = int(main * max(0.75, P.get("pad", 0.7) + 0.1)) + 4
    yend = max(py + x[5].height for x, (_, py, _) in zip(rend, pos))
    cw, ch = int(BW + 2 * M + 0.2 * BW), int(yend + 2 * M + P.get("arch", 0) * BW)
    rnd_t = random.Random(zlib.crc32(text.encode("utf-8", "ignore")))
    masks, rows = {}, []
    if P.get("zier"):                                    # Symbole, ihre Höfe und welches wann flackert
        zier, hof, gruppe = (Image.new("L", (cw, ch), 0) for _ in range(3))
    from PIL import ImageChops
    for li, (x, (px, py, base)) in enumerate(zip(rend, pos)):
        l, r, f, s, gaps, full, start, bl, (top, dsc) = x
        if reveal and reveal[0] == "l":                 # v2.30 „2 Zeilen zusammen“: Zeile für Zeile, wie gerappt
            im = full if li < reveal[1] else Image.new("L", full.size, 0)
        else:
            tippt = bool(reveal) and reveal[0] == "t"
            rv = reveal[:3] + (0,) if tippt and r == 1 else reveal       # Schreibschrift läuft über den Strich – dort ohne
            im = _cap_line_mask(l, f, gaps, sy, rv, start, s * 0.9 if tippt and r == 0 else 0)[0] if reveal else full
        if r == 1:                                      # Schreibschrift schräg drüber
            im = im.rotate(7, resample=Image.BICUBIC, expand=True)
            px -= (im.width - full.width) / 2
            py -= (im.height - full.height) / 2
        if r not in masks:
            masks[r] = Image.new("L", (cw, ch), 0)
        tmp = Image.new("L", (cw, ch), 0)
        tmp.paste(im, (int(round(M + 0.1 * BW + px)), int(round(M + py))))
        rows.append((M + base - top * sy, M + base + dsc * sy))
        masks[r] = ImageChops.lighter(masks[r], tmp)
        if P.get("zier") and not (reveal and reveal[0] == "l" and li >= reveal[1]):
            t_, px_ = " ".join(l), s / float(ZIER_RASTER)
            x_ = int(round(M + 0.1 * BW + px)) - f.getbbox(l[0])[0]
            for i, k, zx, zy, g in zier_orte(t_):
                v = zier_sichtbar(i, t_, None if reveal and reveal[0] == "l" else reveal, start)
                if v:
                    wo = (x_ + zx * px_, int(round(M + py)) + bl + zy * px_)
                    for ziel, z_, fuell in ((zier, 0, v), (hof, 1, v), (gruppe, 1, 10 + 20 * g)):
                        ImageDraw.Draw(ziel).text(wo, chr(0xE000 + 2 * k + z_), font=f, fill=fuell, anchor="ls")
    out = {}
    for r, im in masks.items():
        if P.get("tilt"):                               # Sticker: ganzer Block leicht schräg (je Text fest)
            im = im.rotate(rnd_t.choice((-1, 1)) * rnd_t.uniform(2.0, P["tilt"]), resample=Image.BICUBIC)
            rnd_t = random.Random(zlib.crc32(text.encode("utf-8", "ignore")))
        a = np.asarray(im, dtype=np.float32) / 255.0
        if P.get("arch"):                               # Gotik: Bogen nach oben (wie „Sticky“)
            xs = np.linspace(-1, 1, a.shape[1])
            sh = np.round(P["arch"] * BW * (xs ** 2)).astype(int)
            b = np.zeros_like(a)
            for c in np.unique(sh):
                cols = sh == c
                b[c:, cols] = a[:a.shape[0] - c, cols] if c > 0 else a[:, cols]
            a = b
        out[r] = a
    if P.get("zier"):
        out[0] = out[0] * (1 - np.asarray(hof, dtype=np.float32) / 255.0)
        out["zier"], out["gruppe"] = np.asarray(zier, dtype=np.float32) / 255.0, np.asarray(gruppe)
    t0 = rend[0][8][0] * sy
    out_meta = {"main": main, "mid": M + (pos[0][2] - t0 + pos[-1][2]) / 2.0, "lines": len(rend), "rows": rows,
                "lh": (rend[0][8][1] * sy + gap_f * rend[0][3] + t0), "tref": tref}
    return out, out_meta
