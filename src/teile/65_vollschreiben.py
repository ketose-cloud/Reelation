# v2.38 – Nachricht 17.12. + 2 Beispielbilder (TikTok, „xoxo404 – schülerVZ“): „ein Modus, der den Text so groß hinschreibt, oben anfängt
# und die Seite langsam vollschreibt – pam, pam, pam – und sich dadurch die Abstände verschieben. Nicht mit Swoosh, die Worte kommen einfach
# rein.“ + „gerne variieren: ein bisschen größer, ein bisschen kleiner – den Bildschirm gut füllen“.
# Aufbau: mehrere Textzeilen bilden eine SEITE (bis sie voll ist oder ≥ 2,5 s Pause). Jedes Wort erscheint hart zu seiner Zeit. Gesetzt wird
# jede Stufe NEU: fertige Zeilen im Blocksatz über die volle Breite, die gerade wachsende Zeile linksbündig – wird sie voll, springt sie in den
# Blocksatz (das „Verschieben“ aus dem Beispiel). Größe je Seite aus FILL_SIZES (Anteil der Bildbreite bei 9:16), gewählt nach Füllgrad
# (~90 %), nie dieselbe wie die Seite davor. Schrift + Effekt wie „Blocksatz“ (Arimo, leicht weich), die Lieblings-Schrift.
FILL_SIZES = (0.28, 0.22, 0.18, 0.15, 0.125)
FILL_BIG = (0.62, 0.55, 0.48, 0.42, 0.36, 0.31)   # v2.40: ab und zu eine kurze Zeile riesig (3–4 Wörter füllen das Bild)
FILL_BIG_P = 0.4
FILL_FONT = "arimosub"
FILL_GAP = 2.5


def fill_geo(W, H, style):
    x0, x1, top, bot = text_frame(W, H)                 # v2.46: seitlich Abstand, oben/unten knapp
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


def fill_lines(words, f, width):
    sp = f.getlength(" ")
    lines, cur, cw = [], [], 0.0
    for w in words:
        wd = f.getlength(w)
        need = wd if not cur else cw + sp + wd
        if cur and need > width:
            lines.append(cur)
            cur, cw = [w], wd
        else:
            cur.append(w)
            cw = need
    if cur:
        lines.append(cur)
    return lines


def fill_metrics(S):
    f = font_load(FILL_FONT, S)
    bb = f.getbbox("H")
    return f, bb[3] - bb[1], S * 1.1                   # Versalhöhe, Zeilenabstand (eng wie im Beispiel)


def fill_pages(caps, W, H, style, seed=0):
    """caps → Seiten [{S, words: [(wort, zeit)], a, b}]."""
    g = fill_geo(W, H, style)
    width = g["x1"] - g["x0"]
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
    rnd = random.Random(seed or 7)
    pages, i, prev = [], 0, None
    while i < len(items):
        big = fill_big(items[i], g, width) if prev != "big" and rnd.random() < FILL_BIG_P else None
        if big:
            pw = list(zip(items[i][0], items[i][1]))
            pages.append({"S": big, "words": pw, "a": pw[0][1], "end": items[i][3], "big": True})
            prev, i = "big", i + 1
            continue
        cands = []
        for sf in FILL_SIZES:
            S = sf * g["ref"]
            f, capH, lh = fill_metrics(S)
            maxl = max(1, int((g["bot"] - g["top"] - capH) // lh) + 1)
            k, words = i, []
            while k < len(items):
                if k > i and items[k][2] - items[k - 1][3] > FILL_GAP:
                    break
                if any(f.getlength(w) > width for w in items[k][0]):
                    break
                trial = words + items[k][0]
                if len(fill_lines(trial, f, width)) > maxl:
                    break
                words, k = trial, k + 1
            if k == i:
                continue
            lns = fill_lines(words, f, width)
            nl = len(lns)
            wpl = len(words) / float(nl)                  # wie im Beispiel: 2–3 Wörter je Zeile, groß
            # v2.46: Blocksatz-Lücken wie ein Grafiker klein halten (schmalerer Satzspiegel → sonst „frag      ich“)
            gaps = [(width - sum(f.getlength(w) for w in ln)) / (len(ln) - 1) for ln in lns[:-1] if len(ln) >= 2]
            gpen = sum(max(0.0, g / S - 1.1) for g in gaps) / max(1, len(gaps)) + (0.4 if any(len(ln) == 1 for ln in lns[:-1]) else 0)
            score = -2.5 * abs(nl / float(maxl) - 0.92) - 0.3 * max(0.0, wpl - 3.0) + 0.05 * min(k - i, 2) \
                + rnd.uniform(0, 0.2) - (0.3 if sf == prev else 0) - 0.5 * gpen
            cands.append((score, sf, k))
        if not cands:                                    # eine Zeile allein ist zu lang → bei kleinster Größe teilen
            sf = FILL_SIZES[-1]
            S = sf * g["ref"]
            f, capH, lh = fill_metrics(S)
            maxl = max(1, int((g["bot"] - g["top"] - capH) // lh) + 1)
            ws_, ts_ = items[i][0], items[i][1]
            n = 1
            while n < len(ws_) and len(fill_lines(ws_[:n + 1], f, width)) <= maxl:
                n += 1
            if n < len(ws_):
                items.insert(i + 1, [ws_[n:], ts_[n:], ts_[n], items[i][3]])
                items[i] = [ws_[:n], ts_[:n], items[i][2], ts_[n] - 0.02]
            cands = [(0, sf, i + 1)]
        _, sf, k = max(cands)
        pw = [(w, t) for it in items[i:k] for w, t in zip(it[0], it[1])]
        pages.append({"S": sf * g["ref"], "words": pw, "a": pw[0][1], "end": items[k - 1][3]})
        prev, i = sf, k
    for j, p in enumerate(pages):                       # stehen lassen bis zur nächsten Seite (höchstens 0,8 s nach dem Gesang)
        nxt = pages[j + 1]["a"] if j + 1 < len(pages) else 1e9
        p["b"] = max(p["a"] + 0.2, min(nxt - 0.02, p["end"] + 0.8))
        p["y"] = fill_top(p, g, width)
    return pages


def fill_big(item, g, width):
    """Kurze Zeile (≤ 4 Wörter, ≥ 0,6 s) riesig: größte Größe, bei der jedes Wort passt und die Zeilen ins Bild gehen."""
    words = item[0]
    if len(words) > 5 or item[3] - item[2] < 0.6:
        return None
    for sf in FILL_BIG:
        S = sf * g["ref"]
        f, capH, lh = fill_metrics(S)
        maxl = max(1, int((g["bot"] - g["top"] - capH) // lh) + 1)
        if any(f.getlength(w) > width for w in words):
            continue
        lns = fill_lines(words, f, width)
        gaps = [(width - sum(f.getlength(w) for w in ln)) / (len(ln) - 1) for ln in lns[:-1] if len(ln) >= 2]
        if gaps and max(gaps) > 1.3 * S:                 # v2.46: kein „girl,      I“ – lieber eine Stufe kleiner
            continue
        if len(lns) <= min(maxl, 4):
            return S
    return None


def fill_top(p, g, width):
    """v2.40 (Bericht 17.12.: „leicht nach oben versetzt“): die FERTIGE Seite steht senkrecht mittig in der Fläche –
    vorher klebte sie oben. Aus der fertigen Seite gerechnet, damit beim Wachsen nichts springt."""
    f, capH, lh = fill_metrics(p["S"])
    nl = len(fill_lines([w for w, _ in p["words"]], f, width))
    h = capH + (nl - 1) * lh
    return g["top"] + max(0.0, (g["bot"] - g["top"] - h) / 2.0)


def fill_image(words, S, W, H, style, color, boost=0.0, rnd=None, top=None):
    """Eine Stufe: die ersten Wörter der Seite, neu gesetzt. Vollbild-RGBA."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageDraw
    g = fill_geo(W, H, style)
    f, capH, lh = fill_metrics(S)
    width = g["x1"] - g["x0"]
    lines = fill_lines(words, f, width)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    sp = f.getlength(" ")
    for li, ln in enumerate(lines):
        y = (g["top"] if top is None else top) + capH + li * lh
        wl = [f.getlength(w) for w in ln]
        last = li == len(lines) - 1
        gap = sp if last or len(ln) < 2 else (width - sum(wl)) / (len(ln) - 1)
        x = g["x0"]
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


def burn_fill(src, dst, caps, style, W, H, seed=0):
    pages = fill_pages(caps, W, H, style, seed)
    work = os.path.join(TMP, "fill_%s" % uuid.uuid4().hex[:6])
    os.makedirs(work, exist_ok=True)
    mode = style.get("contrast") if style.get("contrast") in ("auto", "stark", "aus") else "auto"
    col0 = caption_colors(1, style, random.Random(seed))[0][0]
    bg = bg_frames(src, W, H) if mode == "auto" or col0 == "auto" else None
    inputs, fc, cur, boosted = ["-i", src], [], "[0:v]", []
    try:
        for k, p in enumerate(pages, start=1):
            allw = [w for w, _ in p["words"]]
            rs = random.Random(seed * 100 + k)
            full = os.path.join(work, "p%03d.png" % k)
            if col0 == "auto":                               # Weiß oder Schwarz – was auf dieser Seite besser lesbar ist
                score = {}
                for c2 in CAP_AUTO:
                    fill_image(allw, p["S"], W, H, style, c2, 0.0, rs, p["y"]).save(full)
                    score[c2] = legibility_boost(bg, full, (0, 0, W, H), p["a"], p["b"], c2, "soft", W, H)
                col = min(CAP_AUTO, key=lambda c2: score[c2])
            else:
                col = CAP_FLASH_BASE if col0 == "flash" else col0
            fill_image(allw, p["S"], W, H, style, col, 0.0, rs, p["y"]).save(full)
            bst = 0.9 if mode == "stark" else 0.0 if mode == "aus" else legibility_boost(bg, full, (0, 0, W, H), p["a"], p["b"], col, "soft", W, H)
            if bst > 0.05:
                boosted.append(bst)
            steps = fill_steps(p)
            lst = os.path.join(work, "p%03d.txt" % k)
            rows = ["ffconcat version 1.0"]
            last = None
            for j, (t0, n) in enumerate(steps):
                f_ = os.path.join(work, "p%03d_%03d.png" % (k, j))
                fill_image(allw[:n], p["S"], W, H, style, col, bst, rs, p["y"]).save(f_, compress_level=1)
                d_ = (steps[j + 1][0] - t0) if j + 1 < len(steps) else (p["b"] - t0 + 0.1)
                rows += ["file '%s'" % f_.replace("'", "'\\''"), "duration %.4f" % max(0.02, d_)]
                last = f_
            rows.append("file '%s'" % last.replace("'", "'\\''"))
            open(lst, "w").write("\n".join(rows) + "\n")
            inputs += ["-f", "concat", "-safe", "0", "-i", lst]
            fc.append("[%d:v]format=yuva420p,fps=30,setpts=PTS+%.3f/TB[h%d]" % (k, p["a"], k))
            fc.append("%s[h%d]overlay=x=0:y=0:eof_action=pass:enable='between(t,%.3f,%.3f)'[o%d]" % (cur, k, p["a"], p["b"], k))
            cur = "[o%d]" % k
        if not pages:
            shutil.copyfile(src, dst)
        else:
            run_ff(inputs + ["-filter_complex", ";".join(fc), "-map", cur, "-map", "0:a?", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                             "-movflags", "+faststart", dst])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return {"lines": len(caps), "pages": len(pages), "boosted": len(boosted), "max": max(boosted) if boosted else 0.0}


def fill_preview(text, style, W, H, dur, ws=None):
    """Vorschau: eine Zeile als Seite, die sich Wort für Wort füllt."""
    words = text.replace("/", " ").split()
    if not words:
        return []
    pages = fill_pages([(text, 0.0, float(dur), ws)], W, H, style)
    col = caption_colors(1, style, random.Random(0))[0][0]
    col = CAP_AUTO[0] if col in ("auto", "flash") else col
    out, t_base = [], pages[0]["a"] if pages else 0.0
    for p in pages[:1]:
        allw = [w for w, _ in p["words"]]
        for t0, n in fill_steps(p):
            out.append((t0 - t_base, fill_image(allw[:n], p["S"], W, H, style, col, 0.9 if style.get("contrast") == "stark" else 0.0, None, p["y"])))
    return out
