# ---------------------------------------------------------------- Collage (v2.44)
# Nachricht 19.12. + 6 TikTok-Bilder („souly archive“): dunkelrote, weiche, halb durchsichtige Schrift, die Wörter VERSTREUT übers Bild –
# schmal und hoch gestreckt („sie sagt“, „flüssig“ senkrecht gezogen), einzelne riesig in Versalien („YAYA“, „JAJA“), gedehnte Wörter breit
# („waaaater.“), ab und zu eines senkrecht („wuuuh“). Mehrere Zeilen stehen zusammen auf einer Seite. „Jedes zweite bis dritte Wort ist
# animiert, aber jedes Mal anders – mal von der Seite, mal einzelne Buchstaben“ → STREU_ANIMS, nie zweimal dieselbe hintereinander.
# Eigener Weg wie Vollschreiben: Vollbild-PNG je Stufe (Wort kommt / Bild einer Animation), ffconcat je Seite.
STREU_RED = "#7e0a10"
STREU_ANIMS = ("slide", "drop", "letters", "pop", "stretch", "focus", "smear")
STREU_GAP = 1.6          # so lange Pause → neue Seite
STREU_WORDS = (6, 5)     # höchstens so viele Wörter je Seite (hoch, quer)


def streu_color(style):
    m = style.get("color") or "auto"
    if m in CAP_SOLID:
        return CAP_SOLID[m]
    if m == "eigen" and re.match(r"^#[0-9a-fA-F]{6}$", str(style.get("custom") or "")):
        return style["custom"]
    if m in CAP_PALETTES:
        return CAP_PALETTES[m][0]
    return STREU_RED


def _streu_long(w):
    """gedehntes Wort wie „waaaater“ / „wuuuh“ (gleicher Buchstabe ≥ 3× hintereinander)."""
    return re.search(r"([a-zäöüß])\1\1", w.lower()) is not None


def _streu_chant(w):
    """Silben-Wiederholung wie „jaja“, „yaya“, „nanana“ → riesig in Versalien."""
    return re.match(r"^(\w{1,3})\1+[.!?]?$", w.lower()) is not None


def streu_layout(items, W, H, style, rnd):
    """Eine Seite: Zeilen → Stücke (1–3 Wörter) mit Art, Größe und Platz. items = [(wörter, zeiten)]."""
    g = fill_geo(W, H, style)
    x0, x1, top, bot = g["x0"], g["x1"], g["top"], g["bot"]
    ref = g["ref"] / min(W, H * 0.75) * min(W, H * 1.3)  # quer größer (Beispiel 16:9: Wörter ¼–⅓ der Bildhöhe)
    up = bool(style.get("upper"))
    chunks = []
    for words, times in items:
        i, n = 0, len(words)
        whole = n <= 5 and len(" ".join(words)) <= 22 and rnd.random() < 0.25
        solo = [_streu_long(x) or _streu_chant(x) for x in words]
        if any(solo):
            whole = False
        while i < n:
            k = n - i if whole else min(n - i, rnd.choices((1, 2, 3), (0.45, 0.4, 0.15))[0])
            if solo[i]:
                k = 1                                    # gedehnte/wiederholte Wörter stehen allein
            elif any(solo[i:i + k]):
                k = solo[i:i + k].index(True)
            chunks.append({"w": words[i:i + k], "t": times[i:i + k]})
            i += k
    big_done = False
    has_chant = any(len(c["w"]) == 1 and _streu_chant(c["w"][0]) and len(c["w"][0]) <= 7 for c in chunks)
    for c in chunks:
        one = len(c["w"]) == 1
        w = c["w"][0]
        r = rnd.random()
        if one and _streu_chant(w) and len(w) <= 7 and not big_done:
            kind, big_done = "big", True                 # höchstens EIN Riesenwort je Seite
        elif one and _streu_long(w) and len(w) >= 5:
            kind = "vert" if rnd.random() < 0.35 and len(w) <= 9 else "wide"
        elif one and 2 <= len(w) <= 6 and not big_done and not has_chant and r < 0.22:
            kind, big_done = "big", True
        elif one and 3 <= len(w) <= 8 and r < 0.4:
            kind = "vert" if rnd.random() < 0.3 else "norm"
        else:
            kind = "norm"
        c["kind"] = kind
        c["font"] = "archivow" if kind == "wide" else "archivon"
        c["sx"] = 1.0
        # Größen nach den Beispielen (Anteil der kurzen Bildseite): normale Stücke 12–21 % hoch, riesige bis 60 %
        if kind == "big":
            c["sy"], c["cap"], c["up"] = rnd.uniform(2.3, 3.0), rnd.uniform(0.45, 0.6) * ref, True
        elif kind == "wide":
            c["sy"], c["cap"], c["up"] = rnd.uniform(0.75, 0.95), rnd.uniform(0.08, 0.11) * ref, up
        elif kind == "vert":
            c["sy"], c["cap"], c["up"] = rnd.uniform(1.4, 1.9), rnd.uniform(0.11, 0.15) * ref, up
        else:
            c["sy"], c["cap"], c["up"] = rnd.uniform(1.6, 2.5), rnd.uniform(0.12, 0.21) * ref, up
        if c["up"]:
            c["w"] = [x.upper() for x in c["w"]]
    placed, n = [], len(chunks)
    for k, c in enumerate(chunks):
        best = None
        for shrink in range(4):                          # passt es nirgends ohne Überlappen → kleiner und nochmal
            for _ in range(8):                           # Größe so lange verkleinern, bis das Stück in die Fläche passt
                f = font_load(c["font"], 100)
                hb = f.getbbox("H")
                c["S"] = max(10.0, c["cap"] / max(1.0, hb[3] - hb[1]) * 100 / c["sy"])
                streu_measure(c)
                ik = c["ink"]
                if ik[2] - ik[0] <= (x1 - x0) * 0.98 and ik[3] - ik[1] <= (bot - top) * 0.96:
                    break
                c["cap"] *= 0.82
            ik = c["ink"]
            bw, bh = ik[2] - ik[0], ik[3] - ik[1]
            gm = min(W, H) * 0.015                       # Luft zwischen den Wörtern
            yt = top + (bot - top) * (k + 0.5) / max(1, n)
            xt = x0 + (x1 - x0) * (0.3 if k % 2 == 0 else 0.7)
            prev = placed[-1] if placed else None
            best = None
            for _ in range(160):
                x = rnd.uniform(x0, max(x0, x1 - bw))
                y = rnd.uniform(top, max(top, bot - bh))
                ovr = 0.0                                 # Anteil am kleineren der beiden – ein kleines Wort unter einem großen zählt voll
                for (px, py, pw, ph) in placed:
                    ix = max(0.0, min(x + bw + gm, px + pw) - max(x - gm, px))
                    iy = max(0.0, min(y + bh + gm, py + ph) - max(y - gm, py))
                    ovr += ix * iy / max(1.0, min(bw * bh, pw * ph))
                sc = -30.0 * ovr - 1.1 * abs(y + bh / 2 - yt) / (bot - top) \
                    - 0.5 * abs(x + bw / 2 - xt) / (x1 - x0) + rnd.uniform(0, 0.25)
                if prev:                                  # Lesereihenfolge: nicht über und nicht links neben das vorige Stück
                    above = y + bh < prev[1] + prev[3] * 0.35
                    rowov = min(y + bh, prev[1] + prev[3]) - max(y, prev[1]) > 0.3 * min(bh, prev[3])
                    if above or (rowov and x + bw / 2 < prev[0] + prev[2] / 2):
                        sc -= 1.5
                if best is None or sc > best[0]:
                    best = (sc, x, y, ovr)
            if best[3] < 0.03:
                break
            c["cap"] *= 0.8
        ik = c["ink"]
        c["x"], c["y"] = best[1] - ik[0], best[2] - ik[1]
        placed.append((best[1], best[2], ik[2] - ik[0], ik[3] - ik[1]))
    # Animationen: jedes 2.–3. Wort, nie dieselbe zweimal hintereinander
    wait, prev = rnd.choice((0, 1)), None
    for c in chunks:
        c["an"] = []
        for _ in c["w"]:
            if wait <= 0:
                a = rnd.choice([x for x in STREU_ANIMS if x != prev])
                prev, wait = a, rnd.choice((1, 1, 2))
                c["an"].append((a, rnd.choice((-1, 1)), rnd.uniform(0.22, 0.32)))
            else:
                wait -= 1
                c["an"].append(None)
    return chunks


def streu_measure(c):
    """Maße eines Stücks: Wort-Abstände, Polster, Kasten (nach Streckung/Drehung)."""
    f = font_load(c["font"], c["S"])
    asc, desc = f.getmetrics()
    c["pad"] = pad = c["S"] * 0.3
    c["xs"] = [f.getlength(" ".join(c["w"][:j]) + (" " if j else "")) for j in range(len(c["w"]))]
    tw = f.getlength(" ".join(c["w"]))
    ew, eh = (tw + 2 * pad) * c["sx"], (asc + desc + 2 * pad) * c["sy"]
    c["ew"], c["eh"] = ew, eh
    c["box"] = (eh, ew) if c["kind"] == "vert" else (ew, eh)
    b = f.getbbox(" ".join(c["w"]), anchor="ls")          # echte Tinte – der Schriftkasten ist mit Polster viel größer
    ix0, iy0, ix1, iy1 = (pad + b[0]) * c["sx"], (pad + asc + b[1]) * c["sy"], (pad + b[2]) * c["sx"], (pad + asc + b[3]) * c["sy"]
    c["ink"] = (iy0, ew - ix1, iy1, ew - ix0) if c["kind"] == "vert" else (ix0, iy0, ix1, iy1)


_STREU_PIECE = {}


def streu_piece(c, j, nl=None):
    """Maske (float, 0–1) eines Wortes im Stück, gestreckt und gedreht; nl = nur die ersten Buchstaben."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageDraw
    w = c["w"][j] if nl is None else c["w"][j][:nl]
    key = (c["font"], round(c["S"], 1), round(c["sx"], 3), round(c["sy"], 3), c["kind"], w, c["w"][j])
    m = _STREU_PIECE.get(key)
    if m is not None:
        return m
    f = font_load(c["font"], c["S"])
    asc, desc = f.getmetrics()
    pad = c["pad"]
    full = f.getlength(c["w"][j])
    im = Image.new("L", (max(1, int(full + 2 * pad)), max(1, int(asc + desc + 2 * pad))), 0)
    if w:
        ImageDraw.Draw(im).text((pad, pad + asc), w, font=f, fill=255, anchor="ls")
    im = im.resize((max(1, int(im.width * c["sx"])), max(1, int(im.height * c["sy"]))), Image.BICUBIC)
    if c["kind"] == "vert":
        im = im.rotate(90, expand=True)
    m = np.asarray(im, dtype=np.float32) / 255.0
    if len(_STREU_PIECE) > 3000:
        _STREU_PIECE.clear()
    _STREU_PIECE[key] = m
    return m


def streu_frame(chunks, t, W, H, color, boost=0.0, hk=0.45):
    """Vollbild-RGBA der Seite zur Zeit t (Seiten-Zeit = Song-Zeit)."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageFilter
    M = np.zeros((H, W), np.float32)
    for c in chunks:
        for j, ta in enumerate(c["t"]):
            if t < ta - 1e-4:
                continue
            an = c["an"][j]
            p = 1.0
            if an:
                p = max(0.0, min(1.0, (t - ta) / an[2]))
            e = 1 - (1 - p) ** 3
            kind = an[0] if an and p < 1 else None
            nl = None
            if kind == "letters":
                nl = max(1, int(np.ceil(len(c["w"][j]) * p)))
            piece = streu_piece(c, j, nl)
            ph, pw = piece.shape
            lx = c["xs"][j] * c["sx"]
            if c["kind"] == "vert":
                px, py = c["x"], c["y"] + c["ew"] - lx - ph
            else:
                px, py = c["x"] + lx, c["y"]
            alpha, dx, dy, kx, ky, ax, ay, blur = 1.0, 0.0, 0.0, 1.0, 1.0, 0.5, 0.5, 0.0
            if kind == "slide":
                dx, alpha = (1 - e) * an[1] * 0.4 * W, min(1.0, p * 2)
            elif kind == "drop":
                dy, alpha = -(1 - e) * 0.16 * H * an[1], min(1.0, p * 2)
            elif kind == "pop":
                kx = ky = 1 + 0.8 * (1 - e)
                alpha = min(1.0, p * 1.6)
            elif kind == "stretch":
                ky, ay = 0.12 + 0.88 * e, 1.0
                if c["kind"] == "vert":
                    kx, ky, ax, ay = ky, 1.0, 0.0, 0.5
            elif kind == "focus":
                blur, alpha = (1 - e) * c["S"] * 0.22, 0.25 + 0.75 * e
            elif kind == "smear":
                kx, ax, alpha = 1 + 2.2 * (1 - e), (0.0 if an[1] > 0 else 1.0), 0.4 + 0.6 * e
            if kx != 1.0 or ky != 1.0 or blur > 0.3:
                im = Image.fromarray((piece * 255).astype(np.uint8), "L")
                if kx != 1.0 or ky != 1.0:
                    nw, nh = max(1, int(pw * kx)), max(1, int(ph * ky))
                    im = im.resize((nw, nh), Image.BILINEAR)
                    px -= (nw - pw) * ax
                    py -= (nh - ph) * ay
                if blur > 0.3:
                    im = im.filter(ImageFilter.GaussianBlur(blur))
                piece_ = np.asarray(im, dtype=np.float32) / 255.0
            else:
                piece_ = piece
            X, Y = int(round(px + dx)), int(round(py + dy))
            h_, w_ = piece_.shape
            a0, b0 = max(0, -Y), max(0, -X)
            a1, b1 = min(h_, H - Y), min(w_, W - X)
            if a1 <= a0 or b1 <= b0:
                continue
            reg = M[Y + a0:Y + a1, X + b0:X + b1]
            np.maximum(reg, piece_[a0:a1, b0:b1] * alpha, out=reg)
    im = Image.fromarray((M * 255).astype(np.uint8), "L")
    r = max(1.2, min(W, H) * 0.0045)                     # weich wie im Beispiel (abgefilmt, unscharf)
    core = np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255.0
    halo = np.asarray(im.filter(ImageFilter.GaussianBlur(min(W, H) * 0.014)), dtype=np.float32) / 255.0
    rgb = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0
    out = np.zeros((H, W, 4), np.float32)
    a_core = np.clip(core * 0.8, 0, 1)                   # halb durchsichtig – das Bild schimmert durch
    a_halo = np.clip(halo * (0.4 + 0.5 * boost), 0, 1)
    a = a_core + a_halo * (1 - a_core)
    dark = rgb * hk                                      # Schein dunkler als die Schrift (rotes Glühen im Wasser)
    out[..., :3] = (rgb * a_core[..., None] + dark * (a_halo * (1 - a_core))[..., None]) / np.maximum(a, 1e-4)[..., None]
    out[..., 3] = a
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


def streu_bg_lum(bg, p, W, H):
    """Mittlere Helligkeit (linear) des Videos unter den Wörtern einer Seite, während sie steht."""
    L, fps, aw, ah = bg["L"], bg["fps"], bg["aw"], bg["ah"]
    i0 = max(0, min(len(L) - 1, int(p["a"] * fps)))
    i1 = max(i0 + 1, min(len(L), int(p["b"] * fps) + 1))
    vals = []
    for c in p["chunks"]:
        ik = c["ink"]
        x0 = max(0, int((c["x"] + ik[0]) / W * aw))
        x1 = min(aw, max(x0 + 1, int((c["x"] + ik[2]) / W * aw) + 1))
        y0 = max(0, int((c["y"] + ik[1]) / H * ah))
        y1 = min(ah, max(y0 + 1, int((c["y"] + ik[3]) / H * ah) + 1))
        reg = L[i0:i1, y0:y1, x0:x1]
        if reg.size:
            vals.append(float(reg.mean()))
    return sum(vals) / len(vals) if vals else None


def streu_pages(caps, W, H, style, seed=0):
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
        items.append((words, times, s, e))
    pages, cur = [], []
    for it in items:
        nw = sum(len(x[0]) for x in cur)
        if cur and (it[2] - cur[-1][3] > STREU_GAP or nw + len(it[0]) > STREU_WORDS[W > H] or len(cur) >= 2):
            pages.append(cur)
            cur = []
        cur.append(it)
    if cur:
        pages.append(cur)
    out = []
    for k, pg in enumerate(pages):
        rnd = random.Random((seed or 7) * 7919 + k * 31 + zlib.crc32(" ".join(w for it in pg for w in it[0]).encode()) % 997)
        out.append({"chunks": streu_layout([(it[0], it[1]) for it in pg], W, H, style, rnd),
                    "a": pg[0][1][0], "end": pg[-1][3]})
    for j, p in enumerate(out):
        nxt = out[j + 1]["a"] if j + 1 < len(out) else 1e9
        p["b"] = max(p["a"] + 0.2, min(nxt - 0.02, p["end"] + 0.8))
    return out


def streu_steps(page):
    """Zeitpunkte, an denen sich die Seite ändert: jedes Wort + jedes Bild einer laufenden Animation (30 fps)."""
    ts = set()
    for c in page["chunks"]:
        for ta, an in zip(c["t"], c["an"]):
            ts.add(round(ta, 4))
            if an:
                k = 1
                while k / 30.0 < an[2] + 1e-6:
                    ts.add(round(ta + k / 30.0, 4))
                    k += 1
                ts.add(round(ta + an[2] + 0.001, 4))
    out = []
    for t in sorted(ts):
        if t >= page["b"]:
            break
        if out and t - out[-1] < 1 / 60.0:
            continue
        out.append(t)
    return out


def burn_streu(src, dst, caps, style, W, H, seed=0):
    pages = streu_pages(caps, W, H, style, seed)
    work = os.path.join(TMP, "streu_%s" % uuid.uuid4().hex[:6])
    os.makedirs(work, exist_ok=True)
    col0 = streu_color(style)
    bst = 0.9 if style.get("contrast") == "stark" else 0.0
    auto = (style.get("color") or "auto") == "auto" and style.get("contrast") != "aus"
    bg = bg_frames(src, W, H) if auto and pages else None
    inputs, fc, cur, nimg, lit = ["-i", src], [], "[0:v]", 0, 0
    try:
        for k, p in enumerate(pages, start=1):
            steps = streu_steps(p)
            if not steps:
                continue
            col, hk = col0, 0.45
            L = streu_bg_lum(bg, p, W, H) if bg else None
            if L is not None and L < 0.14:               # dunkles Bild: Dunkelrot ginge unter → heller, Schein nicht dunkler
                q = max(0.0, min(1.0, (0.14 - L) / 0.11))
                a_, b_ = [int(col0[i:i + 2], 16) for i in (1, 3, 5)], (0xe8, 0x2a, 0x30)
                col = "#%02x%02x%02x" % tuple(int(round(x + (y - x) * q)) for x, y in zip(a_, b_))
                hk, lit = 0.45 + 0.5 * q, lit + 1
            lst = os.path.join(work, "p%03d.txt" % k)
            rows, last = ["ffconcat version 1.0"], None
            for j, t0 in enumerate(steps):
                f_ = os.path.join(work, "p%03d_%04d.png" % (k, j))
                streu_frame(p["chunks"], t0, W, H, col, bst, hk).save(f_, compress_level=1)
                nimg += 1
                d_ = (steps[j + 1] - t0) if j + 1 < len(steps) else (p["b"] - t0 + 0.1)
                rows += ["file '%s'" % f_.replace("'", "'\\''"), "duration %.4f" % max(0.02, d_)]
                last = f_
            rows.append("file '%s'" % last.replace("'", "'\\''"))
            open(lst, "w").write("\n".join(rows) + "\n")
            n_in = len([x for x in inputs if x == "-i"])
            inputs += ["-f", "concat", "-safe", "0", "-i", lst]
            a = steps[0]
            fc.append("[%d:v]format=yuva420p,fps=30,setpts=PTS+%.3f/TB[h%d]" % (n_in, a, k))
            fc.append("%s[h%d]overlay=x=0:y=0:eof_action=pass:enable='between(t,%.3f,%.3f)'[o%d]" % (cur, k, a, p["b"], k))
            cur = "[o%d]" % k
        if cur == "[0:v]":
            shutil.copyfile(src, dst)
        else:
            run_ff(inputs + ["-filter_complex", ";".join(fc), "-map", cur, "-map", "0:a?", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                             "-movflags", "+faststart", dst])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    anims = [a[0] for p in pages for c in p["chunks"] for a in c["an"] if a]
    logline("Collage: %d Seiten (%d heller wegen dunklem Bild), %d Bilder, Animationen: %s" % (len(pages), lit, nimg,
            ", ".join("%s %d" % (a, anims.count(a)) for a in STREU_ANIMS if anims.count(a))))
    return {"lines": len(caps), "pages": len(pages), "boosted": 0, "max": 0.0}


def streu_preview(text, style, W, H, dur, ws=None):
    """Vorschau: eine Zeile als Seite, mit allen Animationsbildern."""
    pages = streu_pages([(text, 0.0, float(dur), ws)], W, H, style, zlib.crc32(text.encode()) % 1000 + 1)
    if not pages:
        return []
    p = pages[0]
    col = streu_color(style)
    bst = 0.9 if style.get("contrast") == "stark" else 0.0
    return [(t0 - p["a"], streu_frame(p["chunks"], t0, W, H, col, bst)) for t0 in streu_steps(p)]
