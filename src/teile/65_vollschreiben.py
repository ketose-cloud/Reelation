# v2.38 – Nachricht 17.12. + 2 Beispielbilder (TikTok, „xoxo404 – schülerVZ“): „ein Modus, der den Text so groß hinschreibt, oben anfängt
# und die Seite langsam vollschreibt – pam, pam, pam – und sich dadurch die Abstände verschieben. Nicht mit Swoosh, die Worte kommen einfach
# rein.“ + „gerne variieren: ein bisschen größer, ein bisschen kleiner – den Bildschirm gut füllen“.
# Aufbau: mehrere Textzeilen bilden eine SEITE (bis sie voll ist oder ≥ 2,5 s Pause). Jedes Wort erscheint hart zu seiner Zeit. Gesetzt wird
# jede Stufe NEU: fertige Zeilen im Blocksatz über die volle Breite, die gerade wachsende Zeile linksbündig – wird sie voll, springt sie in den
# Blocksatz (das „Verschieben“ aus dem Beispiel). Größe je Seite aus FILL_SIZES (Anteil der Bildbreite bei 9:16), gewählt nach Füllgrad
# (~90 %), nie dieselbe wie die Seite davor. Schrift + Effekt wie „Blocksatz“ (Arimo, leicht weich), die Lieblings-Schrift.
# v2.54 – Bericht 25.12. 01:24: „in der Vorschau riesiger Text … und jetzt schreibt er einfach den ganzen Bildschirm nur so voll“. Nachgebaut: die
# Vorschau plante jede Zeile EINZELN (riesig), das Video packte bis zu 45 Wörter klein auf eine Seite. Jetzt gibt es EINEN Seitenplan
# (fill_plan) in fester Bezugsgröße, Vorschau und Video skalieren ihn nur noch – gleicher Text = gleiche Seiten, überall.
# Eine Seite = eine Zeile (kurze/schnelle auch mal zwei zusammen, nie mehr als FILL_WORDS Wörter). Umbruch: alle Möglichkeiten durchgerechnet,
# die breiteste Zeile füllt immer die Breite; gewinnt, was groß ist, das Bild füllt, keine Löcher hat und anders groß ist als die Seite davor.
FILL_WORDS = 7
FILL_SMAX = 0.62         # größte Schrift (Anteil von fill_geo.ref)
FILL_LOCH = 0.8          # Blocksatz nur, wenn die Lücken kleiner bleiben (Anteil der Schriftgröße) – sonst normale Abstände
FILL_FONT = "arimosub"
FILL_GAP = 2.5


def fill_geo(W, H, style, eng=False):
    x0, x1, top, bot = text_frame(W, H, eng)
    try:
        yoff = max(-0.1, min(0.1, float(style.get("yoff") or 0)))
    except (TypeError, ValueError):
        yoff = 0.0
    top, bot = top + yoff * H, bot + yoff * H
    try:
        k = max(0.6, min(1.5, float(style.get("size") or 1)))
    except (TypeError, ValueError):
        k = 1.0
    col = (x1 - x0) / (0.93 * W)                         # Schrift mit der schmaleren Spalte mitskalieren (Wörter je Zeile wie bisher)
    return {"x0": x0, "x1": x1, "top": max(0, top), "bot": min(H, bot), "ref": min(W, H * 0.75) * k * col}


def plan_mass(W, H):
    """Bezugsgröße für den Seitenplan: nur das Seitenverhältnis zählt, damit Vorschau (400 px) und Video (1080 px) gleich umbrechen."""
    return 1000, max(200, int(round(100.0 * H / W)) * 10)


def cap_items(caps):
    """[(Text, Start, Ende[, Wort-Anfänge])] → [[Wörter, Zeiten, Start, Ende]]."""
    items = []
    for c in caps:
        t, s, e = c[0], c[1], c[2]
        ws = c[3] if len(c) > 3 else None
        words = t.replace("/", " ").split()
        if not words:
            continue
        if ws and len(ws) == len(words):
            times = [max(s, float(x)) for x in ws]
        else:
            times = [s + (e - s) * 0.8 * j / len(words) for j in range(len(words))]
        items.append([words, times, s, e])
    return items


def seiten_ende(pages):
    """Eine Seite steht bis zur nächsten, höchstens 0,8 s nach dem Gesang (ohne Lücke dazwischen – sonst blitzt es)."""
    for j, p in enumerate(pages):
        nxt = pages[j + 1]["a"] if j + 1 < len(pages) else 1e9
        p["b"] = max(p["a"] + 0.04, min(nxt, p["end"] + 0.8))
    return pages


def fill_satz(words, g, k, prev, rnd, bonus=0.0):
    """Bester Umbruch für eine Seite: (Punkte, Größe, Zeilen als Wortzahlen, Blockbreite)."""
    f = font_load(FILL_FONT, 200)
    wl = [f.getlength(w) / 200.0 for w in words]
    sp, bb = f.getlength(" ") / 200.0, f.getbbox("H")
    capr = (bb[3] - bb[1]) / 200.0
    width, hoch, n = g["x1"] - g["x0"], g["bot"] - g["top"], len(words)
    best = None
    for m in range(1 << (n - 1)):
        lens, c = [], 1
        for j in range(n - 1):
            if m >> j & 1:
                lens.append(c)
                c = 1
            else:
                c += 1
        lens.append(c)
        i, br = 0, []
        for c in lens:
            br.append(sum(wl[i:i + c]) + (c - 1) * sp)
            i += c
        mx, nl = max(br), len(lens)
        S = min(width / mx, hoch / (capr + (nl - 1) * 1.1 + 0.1), FILL_SMAX * g["ref"] / k)
        big, voll = S * k / g["ref"], S * (capr + (nl - 1) * 1.1) / hoch
        flat = [1 - x / mx for x in br[:-1]] + [0.4 * (1 - br[-1] / mx)]
        pt = 3.0 * min(big, 0.5) + 1.4 * voll - 0.9 * sum(flat) / nl + 1.3 * min(1.0, S * mx / width) + bonus + rnd.uniform(0, 0.15)
        i = 0
        for c, x in zip(lens[:-1], br):                  # v2.88: keine Reihe endet auf „die/auf/mein“, kein kurzes Wort allein mitten im Text („zu“)
            i += c
            w = norm_word(words[i - 1])
            pt -= 0.4 if w in ENG_WORDS else 0.05 if w in FUNC_WORDS else 0
            pt -= 0.3 if c == 1 and i > 1 and x < 0.45 * mx else 0
        if prev and abs(math.log(S / prev)) < 0.16:      # nicht zweimal dieselbe Größe
            pt -= 0.35
        if best is None or pt > best[0]:
            best = (pt, S, lens, S * mx)
    return best


def fill_plan(caps, W, H, style):
    """Der Seitenplan in Bezugsgröße (plan_mass): [{S, lines, words: [(Wort, Zeit)], a, b, end, x, y, bw}]."""
    g = fill_geo(W, H, style)
    try:
        k = max(0.6, min(1.0, float(style.get("size") or 1)))
    except (TypeError, ValueError):
        k = 1.0
    ge = fill_geo(W, H, style, True)

    def satz(words, *rest):                              # v3.5: geht die Seite bis neben die Knöpfe, dieselbe Seite in der schmaleren Spalte
        r = fill_satz(words, g, k, *rest)
        capH, lh = fill_metrics(r[1] * k)[1:]
        h = capH + (len(r[2]) - 1) * lh
        return r + (g,) if W >= 0.7 * H or (g["top"] + g["bot"] + h) / 2 <= KNOPF[1] * H or (W + r[3] * k) / 2 <= KNOPF[0] * W \
            else fill_satz(words, ge, k, *rest) + (ge,)
    items = []
    for it in cap_items(caps):                           # sehr lange Zeile → an der größten Pause nahe der Mitte teilen
        while len(it[0]) > FILL_WORDS + 1:
            w, t = it[0], it[1]
            n = len(w)
            j = max(range(max(2, n // 2 - 1), min(n - 1, n // 2 + 2)), key=lambda q: t[q] - t[q - 1] - 0.05 * abs(q - n / 2.0))
            j = min(j, FILL_WORDS)
            items.append([w[:j], t[:j], it[2], t[j]])
            it = [w[j:], t[j:], t[j], it[3]]
        items.append(it)
    pages, i, prev = [], 0, None
    while i < len(items):
        rnd = random.Random(zlib.crc32(" ".join(items[i][0]).lower().encode("utf-8", "ignore")))
        words, c = items[i][0], [(satz(items[i][0], prev, rnd), 1)]
        if i + 1 < len(items) and items[i + 1][2] - items[i][3] < 0.4 and len(words) + len(items[i + 1][0]) <= FILL_WORDS:
            kurz = items[i + 1][1][0] - items[i][1][0] < 0.8     # so schnell vorbei, dass eine eigene Seite nur zuckt
            a_, b_ = norm_word(words[-1]), norm_word(items[i + 1][0][0])
            # v2.88: zusammen nur, was zusammengehört – sonst steht „noch schwindelfrei jetzt …“ auf einer Seite und der Satz ist zerschnitten
            passt = b_ not in SATZ_AN and (b_ in SATZ_WEITER or a_ in SATZ_OFFEN or a_ in FUNC_WORDS)
            sehr = items[i + 1][1][0] - items[i][1][0] < 0.5
            c.append((satz(words + items[i + 1][0], prev, rnd, 1.0 if sehr or kurz and passt else 0.3 if passt else -0.8), 2))
        (_, S, lens, bw, gs), n = max(c, key=lambda q: q[0][0])
        pw = [(w, t) for it in items[i:i + n] for w, t in zip(it[0], it[1])]
        lines, q = [], 0
        for ln in lens:
            lines.append([w for w, _ in pw[q:q + ln]])
            q += ln
        f = font_load(FILL_FONT, 200)                    # Blocksatz je Zeile hier entscheiden, nicht beim Zeichnen (sonst je Bildgröße anders)
        loch = [(bw / S - sum(f.getlength(w) for w in ln) / 200.0) / (len(ln) - 1) if len(ln) > 1 else 9 for ln in lines]
        block = [x <= (FILL_LOCH if j < len(lines) - 1 else 0.45) for j, x in enumerate(loch)]
        prev = S
        S *= k
        f, capH, lh = fill_metrics(S)
        h = capH + (len(lines) - 1) * lh
        pages.append({"S": S, "lines": lines, "block": block, "words": pw, "a": pw[0][1], "end": items[i + n - 1][3], "bw": bw * k,
                      "x": (gs["x0"] + gs["x1"] - bw * k) / 2.0, "y": g["top"] + max(0.0, (g["bot"] - g["top"] - h) / 2.0)})
        i += n
    return seiten_ende(pages)


def fill_pages(caps, W, H, style):
    """Seitenplan in Bildgröße – derselbe für Vorschau und Video."""
    W0, H0 = plan_mass(W, H)
    q = W / float(W0)
    return [dict(p, S=p["S"] * q, x=p["x"] * q, y=p["y"] * q, bw=p["bw"] * q) for p in fill_plan(caps, W0, H0, style)]


def fill_metrics(S):
    f = font_load(FILL_FONT, S)
    bb = f.getbbox("H")
    return f, bb[3] - bb[1], S * 1.1                   # Versalhöhe, Zeilenabstand (eng wie im Beispiel)


def fill_image(p, n, W, H, color, boost=0.0, rnd=None):
    """Eine Stufe der Seite: die ersten n Wörter. Fertige Zeilen im Blocksatz, die wachsende linksbündig. Vollbild-RGBA."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageDraw
    S = p["S"]
    f, capH, lh = fill_metrics(S)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    sp = f.getlength(" ")
    for li, voll in enumerate(p["lines"]):
        ln = voll[:max(0, n)]
        n -= len(voll)
        if not ln:
            break
        wl = [f.getlength(w) for w in ln]
        gap = sp
        if len(ln) == len(voll) and p["block"][li]:
            gap = (p["bw"] - sum(wl)) / (len(ln) - 1)
        x, y = p["x"], p["y"] + capH + li * lh
        for w, wd in zip(ln, wl):
            d.text((x, y), w, font=f, fill=255, anchor="ls")
            x += wd + gap
    m = np.asarray(im, dtype=np.float32) / 255.0
    rgba = cap_fx({0: m}, "soft", S * 0.55, color, boost, rnd or random.Random(1))
    return Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA")


def fill_steps(page):
    """Zeitpunkte, an denen sich die Seite ändert: [(zeit, anzahl_wörter)] (gleichzeitige Wörter = eine Stufe)."""
    out = []
    for n, (_, t) in enumerate(page["words"], start=1):
        if out and t - out[-1][0] < 1 / 30.0:
            out[-1] = (out[-1][0], n)
        else:
            out.append((t, n))
    return out


def fill_ebenen(caps, style, W, H, seed, work, bg_von, stand=None):
    """Vollschreiben als Bild-Ebenen (siehe text_ebenen)."""
    pages = fill_pages(caps, W, H, style)
    mode = style.get("contrast") if style.get("contrast") in ("auto", "stark", "aus") else "auto"
    col0 = caption_colors(1, style, random.Random(seed))[0][0]
    bg = bg_von() if mode == "auto" or col0 == "auto" else None
    eb, boosted, arbeit = [], [], []
    for k, p in enumerate(pages, start=1):
        alle = len(p["words"])
        rs = random.Random(seed * 100 + k)
        full = os.path.join(work, "p%03d.png" % k)
        if col0 == "auto":                               # Weiß oder Schwarz – was auf dieser Seite besser lesbar ist
            score = {}
            for c2 in CAP_AUTO:
                fill_image(p, alle, W, H, c2, 0.0, rs).save(full)
                score[c2] = legibility_boost(bg, full, (0, 0, W, H), p["a"], p["b"], c2, "soft", W, H)
            col = min(CAP_AUTO, key=lambda c2: score[c2])
        else:
            col = CAP_FLASH_BASE if col0 == "flash" else col0
        fill_image(p, alle, W, H, col, 0.0, rs).save(full)
        bst = 0.9 if mode == "stark" else 0.0 if mode == "aus" else legibility_boost(bg, full, (0, 0, W, H), p["a"], p["b"], col, "soft", W, H)
        if bst > 0.05:
            boosted.append(bst)
        steps, seq = fill_steps(p), []
        for j, (t0, n) in enumerate(steps):
            f_ = os.path.join(work, "p%03d_%03d.png" % (k, j))
            arbeit.append(lambda p=p, n=n, col=col, bst=bst, f_=f_: fill_image(p, n, W, H, col, bst).save(f_, compress_level=1))
            seq.append((f_, (steps[j + 1][0] - t0) if j + 1 < len(steps) else (p["b"] - t0 + 0.1)))
        eb.append({"a": p["a"], "b": p["b"], "seq": seq, "stufen": True, "x": 0, "y": 0})
        if stand:
            stand(0)
    if stand:
        stand(0, len(arbeit))
    nebenher(arbeit, stand)
    return eb, {"lines": len(caps), "pages": len(pages), "boosted": len(boosted), "max": max(boosted) if boosted else 0.0}


def seiten_vorschau(caps, at, style, W, H):
    """v2.54: Vorschau für Vollschreiben und Collage – die ECHTEN Seiten aus dem ganzen Text, so wie das Video sie bekommt.
    caps wie clean_caps(words=True), at = Start der Zeile. Gibt [(Zeit ab Zeilenstart, Schlüssel, Bild-Funktion)], sichtbar bis (ab Zeilenstart)."""
    fill = style.get("look") == "fill"
    pages = (fill_pages if fill else streu_pages)(caps, W, H, style)
    ende = min([c[1] for c in caps if c[1] > at + 0.004] or [1e9])
    bst = 0.9 if style.get("contrast") == "stark" else 0.0
    if fill:
        col = caption_colors(1, style, random.Random(0))[0][0]
        col = CAP_AUTO[0] if col in ("auto", "flash") else col
    else:
        col = streu_color(style)
    out, vor, bis = [], None, 0.0
    for p in pages:
        if p["a"] >= ende - 0.004 or p["b"] <= at:
            continue
        sig = repr((sorted((k, repr(v)) for k, v in p.items() if k not in ("a", "b", "end", "words", "chunks")),
                    [(w, round(t - p["a"], 2)) for w, t in p["words"]] if fill else
                    [(c["w"], c["x"], c["y"], c["S"], c["an"], [round(t - p["a"], 2) for t in c["t"]]) for c in p["chunks"]], W, H, col, bst))
        for x in (fill_steps(p) if fill else [(t, None) for t in streu_steps(p)]):
            e = (x[0] - at, (sig, x[1] if fill else round(x[0] - p["a"], 3)),
                 (lambda p=p, n=x[1]: fill_image(p, n, W, H, col, bst)) if fill else (lambda p=p, t=x[0]: streu_frame(p["chunks"], t, W, H, col, bst)))
            if x[0] < at - 0.004:
                vor = e                                  # steht schon, wenn die Zeile anfängt (zweite Zeile einer Seite)
            elif x[0] < ende - 0.004:
                out.append(e)
        bis = p["b"] - at
    if vor and (not out or out[0][0] > 0.004):
        out.insert(0, (0.0,) + vor[1:])
    return out, bis
