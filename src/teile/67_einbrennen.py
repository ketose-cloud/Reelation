def video_size(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", r.stderr.decode("utf-8", "ignore"))
    return (int(m.group(1)), int(m.group(2))) if m else FORMATS["reel"][:2]


LOFI = {"aus": None, "leicht": (3.0, 7), "stark": (4.2, 12)}


CAP_SEAM = 0.12                                          # = CAP_SEAM im Fenster (65_textvorschau.js)


def clean_caps(captions, words=False):
    """[(Text, Start, Ende)] – mit words=True zusätzlich die Wort-Anfänge aus der Erkennung (oder None)."""
    caps = []
    for c in captions or []:
        try:
            t, s_, e = str(c.get("t") or "").strip(), float(c.get("s")), float(c.get("e"))
        except (TypeError, ValueError, AttributeError):
            continue
        if t and e > s_ + 0.05:
            if words:
                ws = None
                try:
                    ws = [float(x) for x in (c.get("w") or [])][:40] or None
                except (TypeError, ValueError):
                    pass
                try:                                    # v2.30: Start der 2. Zeile bei „2 Zeilen zusammen“
                    r2 = float(c["r2"]) if c.get("r2") is not None else None
                except (TypeError, ValueError):
                    r2 = None
                caps.append((t[:240], s_, e, ws, r2))
            else:
                caps.append((t[:120], s_, e))
    # v2.49: nie zwei Zeilen gleichzeitig – überlappt eine die nächste, macht sie Platz (sonst „blieb sie hängen“)
    # v2.52: und kein leeres Bild dazwischen – die Zeitleiste lässt 0,02–0,03 s Luft, das war bei fast jedem Zeilenwechsel EIN Bild ohne
    # Text („abgehackt“, nachgespielt am Bericht vom 24.12.: 12 Blitzer in 20 s). Bis CAP_SEAM Lücke geht die Zeile bis zur nächsten.
    caps.sort(key=lambda c: c[1])
    return [c if k + 1 >= len(caps) or caps[k + 1][1] - c[2] > CAP_SEAM or caps[k + 1][1] - c[1] < 0.05 else (c[0], c[1], caps[k + 1][1]) + tuple(c[3:])
            for k, c in enumerate(caps)]


def lofi_pass(src, dst, level, W, H):
    """Leicht pixelig / low quality wie abgefilmt: klein rechnen, grob komprimieren, wieder hochskalieren."""
    f, q = LOFI[level]
    lw, lh = int(W / f) // 2 * 2, int(H / f) // 2 * 2
    low = os.path.join(TMP, "lofi_%s.avi" % uuid.uuid4().hex[:6])
    try:
        run_ff(["-i", src, "-vf", "scale=%d:%d:flags=area,format=yuv420p" % (lw, lh), "-c:v", "mpeg4", "-q:v", str(q), "-an", low])
        run_ff(["-i", low, "-i", src, "-map", "0:v", "-map", "1:a?", "-vf",
                "scale=%d:%d:flags=bicubic,unsharp=5:5:0.45,setsar=1,format=yuv420p" % (W, H),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "copy", "-movflags", "+faststart", dst])
    finally:
        try:
            os.remove(low)
        except OSError:
            pass


def base_paths(video):
    b = os.path.join(TMP, "base_" + os.path.basename(video))
    return b, b[:-4] + ".json"


def ohne_path(video):
    """v2.56: das Video ohne Text, aber mit Lo-Fi – darüber zeigt das Fenster den Text live, und Text-Änderungen sparen den Lo-Fi-Durchgang."""
    return os.path.join(TMP, "ohne_" + os.path.basename(video))


def bild_ohne_text(video):
    """Welche Datei zeigt dasselbe Bild wie `video`, nur ohne Text? None, wenn es keine gibt."""
    base, meta = base_paths(video)
    p = ohne_path(video) if LOFI.get(load_json(meta, {}).get("lofi") or "aus") else base
    return p if os.path.isfile(p) else None


_SCHLIFF = threading.RLock()


TEXT_STAND = {"nr": 0, "da": 0, "von": 0}                # v2.66: wie weit das Setzen ist (/api/textstand); nr zählt hoch = das davor hört auf

_TEXT_SETZT = threading.Lock()


def text_abbruch():
    TEXT_STAND.update(nr=TEXT_STAND["nr"] + 1, da=0, von=0)
    return TEXT_STAND["nr"]


def text_live(video, captions=None, capstyle=None):
    """v2.56: dieselben Text-Ebenen wie beim Einbrennen – das Fenster legt sie sofort über das Bild ohne Text, eingebrannt wird danach."""
    base, meta = base_paths(video)
    src = bild_ohne_text(video)
    if not src:
        return {"live": False}
    m = load_json(meta, {})
    style = capstyle if capstyle is not None else m.get("capstyle") or {}
    W, H = video_size(base)
    nr = text_abbruch()

    def stand(n, dazu=0):
        if TEXT_STAND["nr"] != nr:
            raise TextAbbruch()
        TEXT_STAND["da"] += n
        TEXT_STAND["von"] += dazu
    with _TEXT_SETZT:                                    # der abgelöste Auftrag hört nach dem laufenden Bild auf, dann ist hier frei
        r = motor_text({"w": W, "h": H, "seed": m.get("seed") or 1, "captions": captions if captions is not None else m.get("captions"), "style": style},
                       src=src, stand=stand)
    return dict(r, live=not any(x.get("flash") is not None or x.get("jit") for x in r["eb"]), w=W, h=H)


def text_merken(video, captions=None, capstyle=None, lofi=None):
    """Text, Stil und Lo-Fi zum Video merken, ohne zu rechnen. Gibt die gemerkten Angaben zurück."""
    meta = base_paths(video)[1]
    m = load_json(meta, {})
    if captions is not None:
        if captions:
            m.pop("captions_aus", None)
        elif m.get("captions"):                          # v3.1: Text ausschalten wirft die Zeilen nicht weg
            m["captions_aus"] = m["captions"]
        m["captions"] = captions
    if capstyle is not None:
        m["capstyle"] = capstyle
    if lofi is not None:
        m["lofi"] = lofi if lofi in LOFI else "aus"
    save_json(meta, m)
    return m


def finish_video(video, captions=None, capstyle=None, lofi=None, seed=None):
    with _SCHLIFF:                                       # Text-Änderungen brennen im Hintergrund ein – nie zwei gleichzeitig
        return _finish_video(video, captions, capstyle, lofi, seed)


def _finish_video(video, captions, capstyle, lofi, seed):
    """Letzter Schliff: Text drauf + Lo-Fi. Die Version ohne beides bleibt als Basis liegen,
    damit Text und Lo-Fi später in Sekunden geändert werden können, ohne neu zu schneiden."""
    base, meta = base_paths(video)
    if not os.path.isfile(base):
        shutil.copyfile(video, base)
    m = text_merken(video, captions, capstyle, lofi)
    if seed is not None or "seed" not in m:
        m["seed"] = seed if seed is not None else random.randint(0, 99999)
    W, H = video_size(base)
    cur = base
    caps = clean_caps(m.get("captions"), words=True)
    ohne = ohne_path(video)
    if LOFI.get(m.get("lofi") or "aus"):               # v2.4: erst Lo-Fi, dann Text – sonst wurde die Schrift mit runtergerechnet (matschig)
        st = os.stat(base)
        sig = [m["lofi"], st.st_size, int(st.st_mtime)]
        if m.get("ohne") != sig or not os.path.isfile(ohne):
            t2 = os.path.join(TMP, "fin_%s_l.mp4" % uuid.uuid4().hex[:6])
            lofi_pass(cur, t2, m["lofi"], W, H)
            os.replace(t2, ohne)
            m["ohne"] = sig
        cur = ohne
    t1 = os.path.join(TMP, "fin_%s_t.mp4" % uuid.uuid4().hex[:6])
    try:
        if caps:
            info = burn_captions(cur, t1, caps, m.get("capstyle") or {}, W, H, m["seed"])
        else:
            shutil.copyfile(cur, t1)
        shutil.move(t1, video)
    finally:
        if os.path.isfile(t1):
            os.remove(t1)
    json.dump(m, open(meta, "w", encoding="utf-8"), ensure_ascii=False)
    return {"lines": len(caps), "lofi": m.get("lofi") or "aus", "boosted": info["boosted"] if caps else 0, "fehlt": info.get("fehlt") if caps else None}


def bg_frames(src, W, H, fps=3):
    """Das Video ganz klein (54 px breit, 3 Bilder/s) als Zahlen – für die Kontrast-Messung unter dem Text."""
    aw = 54
    ah = max(8, int(round(aw * H / float(W))))
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-i", src, "-vf", "fps=%d,scale=%d:%d:flags=area,format=rgb24" % (fps, aw, ah),
                            "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    except Exception:
        return None
    return bg_aus(r.stdout, aw, ah, fps)


def bg_aus(roh, aw, ah, fps):
    """Kleine RGB-Bilder (roh hintereinander) → Helligkeit wie sie legibility_boost braucht."""
    np = lazy_import("numpy", ["numpy"])
    n = aw * ah * 3
    k = len(roh) // n
    if k < 1:
        return None
    a = np.frombuffer(roh[:k * n], dtype=np.uint8).reshape(k, ah, aw, 3).astype(np.float32) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)          # sRGB → linear
    return {"L": lin @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32), "fps": fps, "aw": aw, "ah": ah}


def rel_lum(hexcol):
    def ch(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r_, g_, b_ = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r_) + 0.7152 * ch(g_) + 0.0722 * ch(b_)


def legibility_boost(bg, png, box, a, b, color, look, W, H):
    """Wie schlecht ist die Zeile auf genau diesem Hintergrund lesbar? 0 = gut, 1 = kaum.
    Gemessen wird der Kontrast (WCAG-Verhältnis) zwischen Schriftfarbe und dem Bild direkt unter und neben
    den Buchstaben, über die ganze Zeit der Zeile, plus wie unruhig das Bild dort ist (Muster frisst Schrift)."""
    if not bg:
        return 0.0
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageFilter
    aw, ah, L = bg["aw"], bg["ah"], bg["L"]
    i0, i1 = int(a * bg["fps"]), int(math.ceil(b * bg["fps"]))
    fr = L[max(0, min(i0, len(L) - 1)):max(1, min(i1, len(L)))]
    if not len(fr):
        return 0.0
    try:
        al = Image.open(png).getchannel("A")
    except Exception:
        return 0.0
    if al.size != (W, H):                               # v2.26: Profile speichern nur den Kasten
        full = Image.new("L", (W, H), 0)
        full.paste(al, (int(box[0]), int(box[1])))
        al = full
    cov = al.resize((aw, ah), Image.BOX)
    ring = np.asarray(cov.filter(ImageFilter.MaxFilter(3)), dtype=np.float32) / 255.0   # Buchstaben + direkter Rand
    if ring.sum() < 0.5:
        return 0.0
    wgt = ring / ring.sum()
    if look == "neon":                                  # sichtbar ist vor allem der fast weiße Kern
        color = "#%02x%02x%02x" % tuple(int(int(color[i:i + 2], 16) * 0.22 + 255 * 0.78) for i in (1, 3, 5))
    tl = rel_lum(color)
    hi, lo = np.maximum(fr, tl), np.minimum(fr, tl)
    cr = (hi + 0.05) / (lo + 0.05)
    bad = float((np.clip((4.5 - cr) / 3.0, 0, 1) * wgt).sum(axis=(1, 2)).mean())   # Anteil mit Kontrast < 4,5:1
    m = (fr * wgt).sum(axis=(1, 2))
    busy = float(np.sqrt((((fr - m[:, None, None]) ** 2) * wgt).sum(axis=(1, 2))).mean())   # Unruhe (Std. der Helligkeit)
    thin = 1.35 if look in ("outline", "spaced") else 1.0                                  # dünne Striche brauchen mehr
    return float(max(0.0, min(1.0, (1.25 * bad + 1.6 * max(0.0, busy - 0.1)) * thin - 0.12)))


def flicker_offs(a, b, rnd):
    """Neon-Flackern: beim Einschalten zweimal kurz aus (wie eine anspringende Röhre), danach ab und zu ein
    Aussetzer von 1–2 Bildern. Höchstens 3 Aussetzer pro Sekunde – Grenze für Lichtempfindliche (WCAG 2.3.1)."""
    offs = []
    f = 1 / 30.0
    if b - a >= 1.2:                                   # Zünden: kurzes Doppel-Zucken, nach ≤ 0,25 s ist sie an
        t = a + 2 * f
        offs.append((t, t + 2 * f))
        t = offs[-1][1] + 2 * f
        offs.append((t, t + rnd.choice((2, 3)) * f))
    elif b - a >= 0.5:                                 # kurze Rap-Zeile: nur ein Zucken, sonst fehlt zu viel
        t = a + 2 * f
        offs.append((t, t + 2 * f))
    t = a + 1.0 + rnd.uniform(0.0, 0.6)
    while t < b - 0.3:
        if rnd.random() < 0.65:
            offs.append((t, t + rnd.choice((1, 2)) / 30.0))
            if rnd.random() < 0.3:                     # Doppel-Zucker
                t2 = offs[-1][1] + 2 / 30.0
                offs.append((t2, t2 + 1 / 30.0))
        t += rnd.uniform(0.9, 2.0)
    out = []
    for o in offs:
        if sum(1 for x in out if o[0] - x[0] < 1.0) < 3:
            out.append(o)
    return out


CAP_MIN_DUR = 5 / 6.0      # v2.28 Untertitel-Regeln (Netflix Timed Text Style Guide): jede Einblendung mind. 5/6 s …
CAP_GAP = 0.0              # v2.52: keine 2 Bilder Pause mehr zwischen zwei Zeilen – das blitzte


def caps_norm(caps):
    """Gleiche Regeln für alle Stile: Reihenfolge, Mindestdauer (wenn Platz bis zur nächsten Zeile). Seit v2.52 ohne die 2 Bilder Abstand (blitzte)."""
    caps = sorted(caps, key=lambda c: c[1])
    out = []
    for i, c in enumerate(caps):
        t, s_, e = c[0], c[1], c[2]
        nx = caps[i + 1][1] if i + 1 < len(caps) else None
        if e - s_ < CAP_MIN_DUR:
            e = s_ + CAP_MIN_DUR if nx is None else max(e, min(s_ + CAP_MIN_DUR, nx - CAP_GAP))
        if nx is not None and e > nx - CAP_GAP:
            e = max(s_ + 0.2, nx - CAP_GAP)
        out.append((t, s_, e) + tuple(c[3:]))
    return out


def text_ebenen(caps, style, W, H, seed, work, bg_von, stand=None):
    """Der ganze Text als Bild-Ebenen – dieselben für ffmpeg (burn_captions) und den neuen Bildmotor (v2.51).
    caps = [(Text, Start, Ende[, Wort-Anfänge[, Start 2. Zeile]])], bg_von() liefert das Bild darunter (bg_frames), nur wenn nötig.
    stand(fertig, dazu) meldet den Fortschritt und darf mit TextAbbruch aufhören (v2.66).
    Ebene = {a, b: von/bis in s, seq: [(PNG, Dauer)], stufen: Bildfolge?, x, y, ende: letztes Bild, flash, jit, sway, offs}."""
    try:
        sh = max(-1.0, min(1.0, float(style.get("shift") or 0)))
    except (TypeError, ValueError):
        sh = 0.0
    caps = [(c[0], max(0.0, c[1] + sh), max(0.05, c[2] + sh), [x + sh for x in c[3]] if len(c) > 3 and c[3] else None,
             (c[4] + sh) if len(c) > 4 and c[4] is not None else None) for c in caps]
    if str(style.get("look") or "").startswith("film"):  # Nachricht 14.12.: „wie es war, gar nicht schlecht“ → Regeln nur für Untertitel
        caps = caps_norm(caps)
    if style.get("look") == "fill":                     # v2.38 Vollschreiben: eigener Weg (Seiten statt Einzelzeilen)
        return fill_ebenen(caps, style, W, H, seed, work, bg_von, stand)
    if style.get("look") == "streu":                    # v2.44 Collage: verstreute Wörter, jedes 2.–3. animiert
        return streu_ebenen(caps, style, W, H, seed, work, bg_von, stand)
    rnd = random.Random(seed)
    cols = caption_colors(len(caps), style, rnd)
    mode = style.get("contrast") if style.get("contrast") in ("auto", "stark", "aus") else "auto"
    look = style.get("look") or "vhs"
    prof = look in CAP_PROF
    anim = style.get("anim") if style.get("anim") in CAP_ANIMS else "aus"
    autos = CAP_AUTO_LOOK.get(look, CAP_AUTO)
    auto_col = any(c == ["auto"] for c in cols)
    bg = bg_von() if mode == "auto" or auto_col else None
    stand = stand or (lambda n, dazu=0: None)
    # v2.66 in drei Runden, damit vieles nebeneinander geht: (1) jede Zeile in den möglichen Farben messen, (2) der Reihe nach entscheiden,
    # (3) die endgültigen Bilder rechnen
    zeilen = []
    for i, (t, s, e, ws, row2) in enumerate(caps):
        seq = cols[i]
        parts = [(s, e)] if len(seq) == 1 else [(s, s + (e - s) * 0.5), (s + (e - s) * 0.5, e)]
        for (a, b), col in zip(parts, seq):
            flash = col == "flash"
            c_ = (CAP_FLASH_NEON if look in ("neon", "glow") else CAP_FLASH_BASE) if flash else col
            farben = list(autos) if col == "auto" else [c_]
            plan = cap_reveal_plan(t, style, a, b, ws if len(parts) == 1 else None, row2 if len(parts) == 1 else None) \
                if prof and (anim in ("wort", "mit", "tippen", "pop") or row2 is not None) else [(0.0, None)]
            if look in CAP_FLIMMER:                      # nach einem Farbwechsel steht der Text schon da, nur das Flackern läuft weiter
                plan = flimmer_plan(plan if a == s else [(0.0, None)], look, b - a)
            zeilen.append({"t": t, "s": s, "a": a, "b": b, "i": i, "flash": flash, "farben": farben, "plan": plan, "eine": len(parts) == 1})

    def messen(z, k, n, c2):
        f_ = os.path.join(work, "m%03d_%d.png" % (k, n))
        png, box = caption_png(z["t"], style, W, H, c2, random.Random(cap_seed(z["t"])), f_)
        r = legibility_boost(bg, png, box, z["a"], z["b"], c2, look, W, H)
        os.remove(png)
        return r
    probe = [(z, k, n, c2) for k, z in enumerate(zeilen, start=1) if mode == "auto" or len(z["farben"]) > 1 for n, c2 in enumerate(z["farben"])]
    stand(0, len(probe) + sum(CAP_BOIL[look][0] if look in CAP_BOIL and len(z["plan"]) == 1 and z["eine"] else len({None} | {rv for _, rv in z["plan"]})
                              for z in zeilen))
    werte = {(p[1], p[3]): r for p, r in zip(probe, nebenher([lambda p=p: messen(*p) for p in probe], stand))}
    boosted, prev_auto = [], None
    eb, arbeit, kasten = [], [], []

    def bild(z, c_, bst, name, rv=None, boil_=None):     # Auftrag merken, Pfad gibt es schon
        f_ = os.path.join(work, name)
        arbeit.append(lambda: caption_png(z["t"], style if boil_ is None else dict(style, _boil=boil_), W, H, c_,
                                          random.Random(cap_seed(z["t"])), f_, bst, rv)[1])
        return f_
    for k, z in enumerate(zeilen, start=1):
        a, b, farben, plan = z["a"], z["b"], z["farben"], z["plan"]
        c_ = farben[0]
        if len(farben) > 1:                              # beide Farben probiert, die lesbarere nehmen; knapp → wie davor
            score = {c2: werte[(k, c2)] for c2 in farben}
            c_ = min(farben, key=lambda c2: score[c2])
            if prev_auto in score and prev_auto != c_ and score[prev_auto] - score[c_] < 0.15:
                c_ = prev_auto
            prev_auto = c_
        bst = 0.9 if mode == "stark" else 0.0 if mode == "aus" else werte[(k, c_)]
        if z["flash"] and mode == "auto":
            bst = max(bst, 0.3)                          # Flash wechselt die Farbe – nicht jede ist auf jedem Bild gleich gut
        if bst > 0.05:
            boosted.append(bst)
        haupt = bst if bst > 0.05 else 0.0
        kasten.append(len(arbeit))
        png = bild(z, c_, haupt, "c%03d.png" % k)
        boil = CAP_BOIL.get(look) if len(plan) == 1 and z["eine"] else None
        x = {"a": a, "b": b, "x": 0, "y": 0, "jit": look == "vhs", "sway": look == "gotik", "stufen": False, "ende": png,
             "flash": z["i"] * 3 if z["flash"] else None}
        if boil:                                         # v2.38 Kopierer/Gotik „kochen“: 3 Varianten im Wechsel (nur das Rauschen ändert sich)
            n_v, stp = boil
            files = [png] + [bild(z, c_, bst, "c%03d_b%d.png" % (k, j), None, j) for j in range(1, n_v)]
            n_ = 0
            x["seq"], x["stufen"], tt = [], True, 0.0
            while tt < b - a + 0.1:
                x["seq"].append((files[n_ % n_v], stp))
                tt += stp
                n_ += 1
            x["ende"] = files[(n_ - 1) % n_v]
        elif len(plan) > 1 and (a == z["s"] or look in CAP_FLIMMER):              # Stufen nur am Zeilenanfang (bei Farbwechsel nicht nochmal)
            x["seq"], x["stufen"] = [], True
            schon = {None: png}
            for j, (t0, rv) in enumerate(plan):
                if rv not in schon:
                    schon[rv] = bild(z, c_, bst, "c%03d_%02d.png" % (k, j), rv)
                x["seq"].append((schon[rv], (plan[j + 1][0] - t0) if j + 1 < len(plan) else (b - a - t0 + 0.1)))
        else:
            x["seq"] = [(png, b - a + 0.1)]
        x["offs"] = flicker_offs(a, b, random.Random(cap_seed(z["t"]))) if anim == "flacker" else []
        eb.append(x)
    kaesten = nebenher(arbeit, stand)
    if prof:                                             # Profile: nur der Kasten, an seinen Platz
        for x, n in zip(eb, kasten):
            x["x"], x["y"] = kaesten[n][:2]
    return eb, {"lines": len(caps), "boosted": len(boosted), "max": max(boosted) if boosted else 0.0}


def gleich_gross(seq, ende):
    """v2.85: Alle Bilder einer Ebene auf dieselbe Größe bringen (unten/rechts durchsichtig ergänzt). Wechselt die Größe mitten in der Bildfolge,
    baut ffmpeg alles neu auf und zeigt danach gar keinen Text mehr – ohne Fehlermeldung."""
    from PIL import Image
    namen = {f_ for f_, _ in seq} | {ende or seq[-1][0]}
    masse = {}
    for f_ in namen:
        with Image.open(f_) as im:
            masse[f_] = im.size
    w, h = max(m[0] for m in masse.values()), max(m[1] for m in masse.values())
    for f_, m in masse.items():
        if m != (w, h):
            with Image.open(f_) as im:
                neu = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                neu.paste(im.convert("RGBA"), (0, 0))
            neu.save(f_, "PNG", compress_level=1)


def text_fehlt(src, dst, eb, W, H, n=6):
    """v2.85: Steht der Text wirklich im fertigen Video? Vergleicht bis zu n Ebenen kurz vor ihrem Ende mit dem Bild ohne Text.
    Gibt die Zahl der geprüften und der fehlenden Ebenen zurück, dazu die Messwerte für den Bericht."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    w, h = W // 4, H // 4

    def bild(p, t):
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.3f" % max(0.0, t), "-i", p, "-frames:v", "1", "-vf", "scale=%d:%d:flags=area" % (w, h),
                            "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, stdin=subprocess.DEVNULL, timeout=20)
        a = np.frombuffer(r.stdout, np.uint8)
        return a[:w * h * 3].reshape(h, w, 3).astype(np.float32) if len(a) >= w * h * 3 else None

    def eine(x):                                         # None = nicht messbar, sonst fehlt ja/nein
        t = x["b"] - min(0.1, (x["b"] - x["a"]) / 3)
        for a_, b_ in x.get("offs") or []:               # nicht gerade in einem Flacker-Aussetzer messen
            if a_ - 0.05 <= t <= b_ + 0.05:
                t = a_ - 0.08
        f_, tt = x["seq"][0][0], x["a"]
        for p, d in x["seq"]:
            if tt > t + 1e-6:
                break
            f_, tt = p, tt + max(0.02, d)
        with Image.open(f_) as im:
            voll = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            voll.paste(im.convert("RGBA"), (int(x["x"]), int(x["y"])))
        k = np.asarray(voll.resize((w, h), Image.BOX), dtype=np.float32)
        al = k[..., 3:] / 255.0
        da = al[..., 0] > 0.35
        ohne, mit = bild(src, t), bild(dst, t)
        if da.sum() < 8 or ohne is None or mit is None:
            return None
        soll = float((np.abs(k[..., :3] - ohne) * al)[da].mean())
        ist = float(np.abs(mit - ohne)[da].mean())
        if x.get("flash") is not None:                   # Flash wechselt die Farbe, da zählt nur: es hat sich etwas geändert
            soll = min(soll, 30.0)
        return None if soll < 8 else (ist < 0.35 * soll, "%.2f/%.0f/%.0f" % (t, soll, ist))
    lang = [x for x in eb if x["b"] - x["a"] > 0.15]
    wahl = lang if len(lang) <= n else [lang[round(i * (len(lang) - 1) / (n - 1))] for i in range(n)]
    r = [x for x in nebenher([lambda x=x: eine(x) for x in wahl]) if x is not None]
    return len(r), sum(x[0] for x in r), " ".join(x[1] for x in r)


def text_yuv(f_, px, py, drehen=None):
    """v2.86: Ein Text-Bild fertig zum Auflegen: (Versatz x, Versatz y, [(Deckkraft 0–256, Farbe × Deckkraft) für Y, U, V]) oder None (leer).
    px/py = Platz im Video ungerade? (Farbe liegt nur auf jedem 2. Bildpunkt). drehen = Farbton in Grad für „Flash“."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    with Image.open(f_) as im:
        im = im.convert("RGBA")
        kasten = im.getchannel("A").getbbox()
        if not kasten:
            return None
        x0, y0 = (kasten[0] + px) // 2 * 2 - px, (kasten[1] + py) // 2 * 2 - py         # im Video auf gerade Bildpunkte legen
        x1, y1 = kasten[2] + (kasten[2] - x0) % 2, kasten[3] + (kasten[3] - y0) % 2
        a = np.asarray(im.crop((x0, y0, x1, y1)), dtype=np.float32)
    al = a[..., 3] / 255.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    y = 16 + 0.256788 * r + 0.504129 * g + 0.097906 * b
    u = -0.148223 * r - 0.290993 * g + 0.439216 * b
    v = 0.439216 * r - 0.367788 * g - 0.071427 * b
    if drehen is not None:
        co, si = math.cos(math.radians(drehen)) * 1.15, math.sin(math.radians(drehen)) * 1.15
        u, v = co * u - si * v, si * u + co * v
    klein = lambda m: (m[::2, ::2] + m[1::2, ::2] + m[::2, 1::2] + m[1::2, 1::2]) / 4
    ebenen = []
    for d, w in ((al, al * y), (klein(al), klein(al * (128 + u))), (klein(al), klein(al * (128 + v)))):
        ebenen.append(((256 - np.rint(d * 256)).astype(np.uint16), np.clip(np.rint(w * 256) + 128, 0, 65535 - 255).astype(np.uint16)))
    return x0, y0, ebenen


def text_malen(src, dst, eb, W, H, still=60):
    """v2.86 – „Jetzt will er das Video nicht erstellen“: Der Text wird Bild für Bild selbst aufgelegt. ffmpeg liest und schreibt nur noch. Vorher bekam es bis
    zu 16 Bildfolgen auf einmal; auf dem Mac verlor es dabei Text und blieb danach ganz stehen. Bewegt sich still Sekunden lang nichts, ist Schluss."""
    np = lazy_import("numpy", ["numpy"])
    kopf = subprocess.run([FFMPEG, "-hide_banner", "-i", src], stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=still).stderr.decode("utf-8", "ignore")
    rate, fps = media_fps(src)
    # Die Farb-Angaben des Videos mitnehmen, sonst zeigt der Player danach andere Farben
    m = re.search(r"Video: [^\n]*?yuvj?4\d\dp\w*\(([^)]*)\)", kopf)
    tags = next((x.strip() for x in (m.group(1).split(",") if m else []) if re.search(r"bt|smpte|iec|/", x)), "")
    tags = (tags.split("/") if "/" in tags else [tags] * 3) if tags else []
    param = ["%s=%s" % (n, w) for n, w in zip(("colorspace", "color_primaries", "color_trc"), tags) if w not in ("unknown", "reserved", "")]
    rd = subprocess.Popen([FFMPEG, "-nostdin", "-v", "error", "-i", src, "-an", "-r", rate, "-f", "rawvideo", "-pix_fmt", "yuv420p", "-"],
                          stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    wr = None
    herz, aus = [time.time()], threading.Event()

    def wache():
        while not aus.wait(1.0):
            if time.time() - herz[0] > still:
                for p in (rd, wr):
                    if p:
                        p.kill()
                return
    threading.Thread(target=wache, daemon=True).start()
    fertig, zufall, k = {}, random.Random(5), 0

    def hol(f_, px, py, drehen):
        key = (f_, px, py, drehen)
        if key not in fertig:
            while len(fertig) > 7:
                fertig.pop(next(iter(fertig)))
            fertig[key] = text_yuv(f_, px, py, drehen)
        return fertig[key]
    try:
        with tempfile.TemporaryFile() as fehler:
            wr = subprocess.Popen([FFMPEG, "-nostdin", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "%dx%d" % (W, H), "-r", rate, "-i", "pipe:0",
                                   "-i", src, "-map", "0:v", "-map", "1:a?", "-vf", "setsar=1,setparams=range=tv" + "".join(":" + x for x in param),
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart", dst],
                                  stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=fehler)
            cw, ch = (W + 1) // 2, (H + 1) // 2
            n = W * H + 2 * cw * ch
            try:
                while True:
                    roh = rd.stdout.read(n)
                    if len(roh) < n:
                        break
                    t, bild = k / fps, None
                    for x in eb:
                        if not (x["a"] - 5e-4 <= t < x["b"] - 5e-4) or any(a_ <= t <= b_ for a_, b_ in x.get("offs") or []):
                            continue
                        f_, tt = x["seq"][0][0], 0.0
                        for p, d in x["seq"]:                 # Stufe, die jetzt dran ist (auf das nächste Bild gerundet)
                            if tt > t - x["a"] + 0.5 / 30:
                                break
                            f_, tt = p, tt + max(0.02, d)
                        X, Y = int(x["x"]), int(x["y"])
                        if x.get("jit") and zufall.random() > 0.75:
                            X += int((zufall.random() - 0.5) * 8)
                        if x.get("sway"):
                            Y = int(round(Y + H * 0.0045 * math.sin(2 * math.pi * 0.45 * (t - x["a"]))))
                        dreh = 137.5 * int((t - x["a"]) / CAP_FLASH_STEP + x["flash"]) % 360 if x.get("flash") is not None else None
                        s = hol(f_, X % 2, Y % 2, dreh)
                        if s is None:
                            continue
                        if bild is None:
                            bild = np.frombuffer(bytearray(roh), np.uint8)
                        for (von, bw, bh), (rest, farbe), teil in zip(((0, W, H), (W * H, cw, ch), (W * H + cw * ch, cw, ch)), s[2], (1, 2, 2)):
                            flaeche = bild[von:von + bw * bh].reshape(bh, bw)
                            qx, qy = (X + s[0]) // teil, (Y + s[1]) // teil
                            ax, ay = max(0, -qx), max(0, -qy)
                            ex, ey = min(rest.shape[1], bw - qx), min(rest.shape[0], bh - qy)
                            if ex <= ax or ey <= ay:
                                continue
                            z = flaeche[qy + ay:qy + ey, qx + ax:qx + ex]
                            z[:] = (z * rest[ay:ey, ax:ex] + farbe[ay:ey, ax:ex]) >> 8
                    wr.stdin.write(roh if bild is None else bild.tobytes())
                    herz[0] = time.time()
                    k += 1
                wr.stdin.close()
            except (BrokenPipeError, OSError):               # Schreiber weg: gleich unten mit seiner Meldung
                pass
            code = wr.wait(timeout=still * 2)
            fehler.seek(0)
            dazu = fehler.read()[-400:].decode("utf-8", "ignore")
        if code != 0 or rd.wait(timeout=still) != 0 or not k:
            raise RuntimeError("Text auflegen: nach %d Bildern Schluss (%s) %s" % (k, code, dazu))
    finally:
        aus.set()
        for p in (rd, wr):
            if p and p.poll() is None:
                p.kill()
    return k


def text_ffmpeg(src, dst, eb, H, work):
    """Der Weg bis v2.85: ffmpeg legt alle Ebenen selbst auf. Nur noch Ersatz, falls text_malen nicht geht, und nie länger als 4 Minuten."""
    inputs, fc, cur = ["-i", src], [], "[0:v]"
    for k, x in enumerate(eb, start=1):
        a, b = x["a"], x["b"]
        if x["stufen"]:                            # Bildfolge mit Dauer je Stufe (ffconcat), letzter Eintrag doppelt – sonst zählt seine Dauer nicht
            gleich_gross(x["seq"], x.get("ende"))
            lst = os.path.join(work, "e%03d.txt" % k)
            q = lambda f_: "file '%s'" % f_.replace("'", "'\\''")
            rows = ["ffconcat version 1.0"]
            for f_, d_ in x["seq"]:
                rows += [q(f_), "duration %.4f" % max(0.02, d_)]
            rows.append(q(x.get("ende") or x["seq"][-1][0]))
            with open(lst, "w") as fh:
                fh.write("\n".join(rows) + "\n")
            inputs += ["-f", "concat", "-safe", "0", "-i", lst]
        else:
            # Jede Zeile als Endlos-Bild für genau ihre Dauer, zeitlich an ihren Platz geschoben. (Bis v2.3 kamen nicht-
            # Flash-Zeilen als Einzelbild: das lag bei t=0 – außerhalb von enable – und war danach zu Ende → unsichtbar.)
            inputs += ["-loop", "1", "-framerate", "30", "-t", "%.3f" % x["seq"][0][1], "-i", x["seq"][0][0]]
        if x.get("flash") is not None:
            # Flash in allen Farben: Farbton springt alle 0,34 s um den „goldenen Winkel“ → nie zweimal ähnlich
            fc.append("[%d:v]format=yuva420p,hue=h='137.5*floor(t/%.2f+%d)':s=1.15,tpad=stop_mode=clone:stop_duration=0.2,setpts=PTS+%.3f/TB[h%d]"
                      % (k, CAP_FLASH_STEP, x["flash"], a, k))
        else:
            # v2.32 – Bericht 15.12. „Text hat die ganze Zeit voll geflackert“: Die Bildfolge (ffconcat) hat keine feste Bildrate;
            # beim Wechsel auf das letzte Bild fehlte für EIN Bild der Text (gemessen bei Tippen, Wort für Wort, 2 Zeilen
            # zusammen). fps=30 füllt jede Lücke mit dem letzten Bild.
            # tpad: das letzte Bild hält etwas länger, als die Zeile dauert – sonst ist die Folge ein Bild zu früh aus (eof_action=repeat
            # würde dafür das ganze Video verlängern)
            fc.append("[%d:v]format=yuva420p,%stpad=stop_mode=clone:stop_duration=0.2,settb=1/1000,setpts=PTS+%.3f/TB[h%d]" % (k, "fps=30," if x["stufen"] else "", a, k))
        en = "gte(t,%.3f)*lt(t,%.3f)" % (a, b)     # Ende gehört schon der nächsten Zeile (nie zwei, nie keine)
        if x.get("offs"):
            en += "*not(%s)" % "+".join("between(t,%.3f,%.3f)" % o for o in x["offs"])
        # v2.52: Sichtbar über die POSITION statt über enable – ffmpeg wertet enable schon fürs nächste Bild aus, dadurch war die alte Zeile weg,
        # bevor die neue da war (ein Bild ohne Text bei jedem Zeilenwechsel). x/y rechnet overlay mit der Zeit genau dieses Bilds.
        jit = "%d+(random(0)-0.5)*8*gt(random(1),0.75)" % x["x"] if x.get("jit") else "%d" % x["x"]
        ye = "%d" % x["y"]
        if x.get("sway"):                          # v2.38 „Sticky leicht animiert“: schwebt sanft auf und ab
            ye = "%d+%.1f*sin(2*PI*0.45*(t-%.3f))" % (x["y"], H * 0.0045, a)
        fc.append("%s[h%d]overlay=x='if(%s,%s,-20000)':y='%s':eval=frame:eof_action=pass[o%d]" % (cur, k, en, jit, ye, k))
        cur = "[o%d]" % k
    run_ff(inputs + ["-filter_complex", ";".join(fc), "-map", cur, "-map", "0:a?", "-c:v", "libx264",
                     "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                     "-movflags", "+faststart", dst], 240)


def burn_captions(src, dst, caps, style, W, H, seed=0):
    """Text ins Video: Ebenen rechnen, auflegen, nachsehen. v2.86: Die Kontrolle meldet nur noch (info["fehlt"]), sie hält kein Video mehr auf."""
    work = os.path.join(TMP, "cap_%s" % uuid.uuid4().hex[:6])
    os.makedirs(work, exist_ok=True)
    try:
        eb, info = text_ebenen(caps, style, W, H, seed, work, lambda: bg_frames(src, W, H))
        if not eb:
            shutil.copyfile(src, dst)
            return info
        try:
            text_malen(src, dst, eb, W, H)
        except Exception as e:  # noqa
            logline("Text auflegen ging nicht (%r) – jetzt über ffmpeg" % e)
            info["ersatz"] = True
            text_ffmpeg(src, dst, eb, H, work)
        try:
            n_, f_, werte = text_fehlt(src, dst, eb, W, H)
            if f_:
                info["fehlt"] = (n_, f_)
                logline("TEXT FEHLT vielleicht: %d von %d geprüften Zeilen%s, %s · Zeit/erwartet/gemessen: %s"
                        % (f_, n_, " (über ffmpeg)" if info.get("ersatz") else "", json.dumps(style, ensure_ascii=False), werte))
        except Exception as e:  # noqa
            logline("Text-Kontrolle ging nicht: %r" % e)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return info
