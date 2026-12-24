# v2.4: „bei den Looks gerne reduzieren, dafür paar krasse unterschiedliche“ – 8 statt 12. Deine Favoriten (Dusk,
# Organisch, VHS) + ein Film-Look + vier neue, die sich deutlich unterscheiden. Alte Looks rendern weiter (alte Rezepte).
# v2.15 – Bericht 08.12. 19:15: „nur 3, 4 richtig gute Stile für das Video“. Ausgesucht nach deinen Daten: Wahl-Quote
# Schwarzweiß hart 70 %, Kino-Print 70 %, Dusk 68 %, Digicam 2003 50 % (am öftesten gesendet, 3×). Super 8 hast du 13× ersetzt,
# VHS bekam ein 👎. Die anderen Looks bleiben in look_chain, damit alte Rezepte weiter rendern.
PICK_LOOKS = ["y2k", "kino", "dusk", "sw"]

# v2.17 – Bericht 08.12. 20:38: „die ganze Zeit Digicam“ (neue Videos nahmen den zuletzt gewählten Look) und „anhand der Footage
# entscheiden, welcher Filter am sinnvollsten, am ästhetischsten wäre“. Jedes neue Video startet jetzt mit „auto“:
# ein paar Bilder aus deinen Clips werden in allen vier Looks gerendert und bewertet.
AUTO_LOOK_PROMPTS = {   # wofür ein Look gemacht ist – CLIP vergleicht die Bilder mit diesen Beschreibungen
    "y2k": ["people outdoors on a sunny day", "friends having fun at a party", "a busy city street in daylight",
            "sports or a skateboarder in action", "a colorful toy or object"],
    "kino": ["a city at night with street lights", "a moody portrait of a person in low light", "a car driving at night",
             "neon lights in the dark", "a person walking alone in the rain"],
    "dusk": ["a sunset", "ocean waves and the sea", "clouds in the sky", "a calm landscape in nature", "mountains and hills"],
    "sw": ["a black and white photograph", "architecture with hard shadows", "a gritty urban street scene",
           "a high contrast portrait", "smoke and silhouettes"],
}
AUTO_AES_BIAS = {"y2k": -0.24, "kino": 0.48, "dusk": 0.02, "sw": -0.26}
AUTO_LOOK_WHY = {"y2k": "Tageslicht/Alltag/Action", "kino": "Nacht/Stadt/Personen", "dusk": "Himmel/Landschaft/Natur",
                 "sw": "Archiv/Kontrast/Architektur"}


def _skin_mask(a):
    """Hautton-Maske (YCbCr-Bereich wie in subject_track) für ein H×W×3-uint8-Bild."""
    f = a.astype("float32")
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    Y = 0.299 * R + 0.587 * G + 0.114 * B
    cb = 128 - 0.168736 * R - 0.331264 * G + 0.5 * B
    cr = 128 + 0.5 * R - 0.418688 * G - 0.081312 * B
    return (cb >= 77) & (cb <= 127) & (cr >= 135) & (cr <= 173) & (Y > 45) & (Y < 235)


def _skin_ok(a, m):
    """Anteil der Haut-Pixel, die noch nach Haut aussehen: R ≥ G ≥ B (warm), nicht grau, nicht übersättigt."""
    f = a.astype("float32")[m]
    if not len(f):
        return 1.0
    R, G, B = f[:, 0], f[:, 1], f[:, 2]
    ok = (R >= G - 2) & (G >= B - 6) & (R - B >= 12) & (R - B <= 120)
    return float(ok.mean())


def auto_fix_note(e):
    """v2.43: Look eines Videos, das „auto“ bekommen hat, gleich ersetzt → merken (je Video einmal, die letzten 40)."""
    try:
        v, lk, fr = rec_name(os.path.basename(str(e.get("video") or ""))), e.get("look"), e.get("from_look")
        if not v or not lk or lk == fr:
            return
        rec = load_json(recipe_path(v), None) or {}
        al = (rec.get("o") or {}).get("_autolook")
        if not al or al != fr:
            return
        c = load_json(CFG, {})
        fx = c.get("autoFix") or {}
        if v in fx:
            return
        fx[v] = [al, lk]
        c["autoFix"] = dict(list(fx.items())[-40:])
        save_json(CFG, c)
        logline("AUTO-LOOK ersetzt: %s → %s (%s)" % (al, lk, v))
    except Exception as ex:
        logline("Auto-Look merken: %r" % ex)


def auto_look(sources, W, H, say=lambda m: None, rnd=None, pts=None):
    """Wählt den Look, der zu deinem Material passt (v2.17). Jeder der vier Looks wird auf ein paar Bilder aus deinen Clips
    gerendert und bekommt Punkte für:
    1. Licht und Farbe des Materials: fast schwarzweiß → S/W; dunkel → kein überbelichteter Digicam-Look.
    2. Sieht es noch normal aus? Haut muss hautfarben bleiben (nicht lila/blau, S/W ausgenommen), Lichter dürfen
       nicht ausfressen, Schatten nicht großflächig absaufen – jeweils verglichen mit dem Original.
    3. Inhalt (nur mit Bild-KI): CLIP vergleicht die Bilder mit Beschreibungen, wofür jeder Look gemacht ist
       (Nacht/Stadt → Kino-Print, Himmel/Meer/Landschaft → Dusk, Tageslicht/Party/Sport → Digicam, Kontrast/Architektur → S/W).
    4. Wie schön (nur mit Bild-KI): LAION-Ästhetik der gerenderten Fassung, abzüglich dessen, was der Schätzer einem Look
       sowieso immer gibt.
    5. Deine gelernte Vorliebe – und gegen „immer das Gleiche“: Abzug für die Looks der letzten Videos; liegen zwei Looks
       knapp beieinander, wird zwischen ihnen gewürfelt.
    Gibt (look, grund) zurück."""
    rnd = rnd or random.Random()
    np = lazy_import("numpy", ["numpy"])
    seen = None
    pts = [(s_, t) for s_, t in (pts or []) if isinstance(s_, dict) and os.path.isfile(s_.get("path") or "")]
    for s_ in ([] if pts else sources[:5]):
        d = float(s_.get("dur") or 0)
        if d <= 0 or not os.path.isfile(s_.get("path") or ""):
            continue
        for f in ((0.35,) if len(sources) >= 3 else (0.3, 0.68)):
            pts.append((s_, min(d - 0.3, max(0.2, d * f))))
    score = {lk: 0.0 for lk in PICK_LOOKS}
    why = []
    if not pts:
        return rnd.choice(PICK_LOOKS), "kein Material zum Messen"
    raw = [clip_frames(s_["path"], [t], s_.get("crop"))[0] for s_, t in pts]

    def graded(args):
        lk, (s_, t) = args
        vf = seg_filter(216, 384, 1.0, 1.0, lk, 0, random.Random(7), False, s_.get("crop"), subj={}) + "," + CLIP_VF
        try:
            r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % t, "-i", s_["path"], "-frames:v", "1", "-vf", vf,
                                "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        except Exception:
            return None
        return np.frombuffer(r.stdout, dtype=np.uint8).reshape(224, 224, 3) if len(r.stdout) == 224 * 224 * 3 else None
    jobs = [(lk, p) for lk in PICK_LOOKS for p in pts]
    with ThreadPoolExecutor(4) as ex:
        gr = dict(zip([(lk, i) for lk in PICK_LOOKS for i in range(len(pts))], ex.map(graded, jobs)))
    # 1. Licht und Farbe
    ok_raw = [a for a in raw if a is not None]
    if ok_raw:
        st = np.stack(ok_raw).astype("float32")
        Y = float((0.299 * st[..., 0] + 0.587 * st[..., 1] + 0.114 * st[..., 2]).mean())
        # v2.43 – Bericht 19.12.: „wählt super oft den Schwarz-Weiß-Modus“. Vorher zählte die mittlere Farbigkeit (< 14 = „fast ohne
        # Farbe“) – dunkles Material (schwarzer Maybach bei Nacht) hat aber automatisch wenig Farbe. Jetzt: Anteil der farbigen Pixel unter
        # den hellen. Gemessen an 61 Clips: echte S/W-Filme 0,0 %, die falsch erkannten Farb-Clips 13–83 %.
        mx = st.max(-1)
        ch = mx - st.min(-1)
        S = float(ch.mean())
        br = mx > 50
        colf = float(((ch > 14) & (ch > 0.18 * mx))[br].mean()) if br.any() else 1.0
        if colf < 0.03:
            score["sw"] += 1.2
            score["y2k"] -= 0.5
            score["dusk"] -= 0.2
            why.append("Material ohne Farbe")
        elif colf < 0.08:
            score["sw"] += 0.3
        if Y < 70:
            score["y2k"] -= 0.8
            score["kino"] += 0.25
            why.append("eher dunkel")
        elif Y > 125 and S >= 28:
            score["y2k"] += 0.2
    # 2. Sieht es noch normal aus?
    skin_n = 0
    for i, a in enumerate(raw):
        if a is None:
            continue
        Yr = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
        m = _skin_mask(a)
        frac = float(m.mean())
        use_skin = 0.02 <= frac <= 0.45 and _skin_ok(a, m) > 0.6
        skin_n += use_skin
        for lk in PICK_LOOKS:
            g = gr.get((lk, i))
            if g is None:
                continue
            Yg = 0.299 * g[..., 0] + 0.587 * g[..., 1] + 0.114 * g[..., 2]
            blown = float((Yg > 247).mean() - (Yr > 247).mean())
            crushed = float((Yg < 10).mean() - (Yr < 10).mean())
            pen = 2.0 * max(0.0, blown - 0.04) + 0.8 * max(0.0, crushed - 0.15)
            if use_skin and lk != "sw":
                pen += 1.2 * max(0.0, _skin_ok(a, m) - _skin_ok(g, m) - 0.1)
            elif use_skin:
                # v2.43: S/W war hier ausgenommen – und gewann deshalb immer, sobald Haut im Bild war (alle 6 S/W-Wahlen im Bericht 19.12.).
                # Haut ganz ohne Farbe ist auch nicht „normal“, nur weniger schlimm als lila Haut. Echtes S/W-Material hat keine Haut-Pixel.
                pen += 0.7 * max(0.0, _skin_ok(a, m) - 0.1)
            score[lk] -= pen / len(ok_raw)
    if skin_n:
        why.append("Haut im Bild")
    # 3. + 4. Bild-KI
    m = clip_ready()
    if m and ok_raw:
        try:
            torch = m.torch
            with _CLIP_LOCK:
                im = m.images(ok_raw)
                prompts = [(lk, p) for lk in PICK_LOOKS for p in AUTO_LOOK_PROMPTS[lk]]
                pr = torch.softmax((im @ m.texts([p for _, p in prompts]).T) * 100, 1).mean(0)
                for lk in PICK_LOOKS:
                    score[lk] += 2.0 * (float(sum(pr[i] for i, (k, _) in enumerate(prompts) if k == lk)) - 0.25)
                seen = prompts[int(pr.argmax())]
                aes = {}
                for lk in PICK_LOOKS:
                    arr = [gr[(lk, i)] for i in range(len(pts)) if gr.get((lk, i)) is not None]
                    if arr:
                        aes[lk] = float(((m.images(arr) @ m.aes_w.T).squeeze(1) + m.aes_b).mean())
                if len(aes) == len(PICK_LOOKS):
                    # LAION mag manche Looks grundsätzlich mehr (Kino-Print dunkel + kontrastreich ≈ +0,5, Digicam
                    # überbelichtet ≈ −0,25, gemessen an 12 Clips) – zählt nur, was auf DIESEM Material besser ist als sonst
                    mu = sum(aes.values()) / len(aes)
                    for lk in PICK_LOOKS:
                        score[lk] += 0.8 * (aes[lk] - mu - AUTO_AES_BIAS.get(lk, 0))
        except Exception as e:
            logline("Auto-Look Bild-KI: %r" % e)
    # 5. Vorliebe + Abwechslung
    P = load_json(PREFS, {}).get("v_look") or {}
    for lk in PICK_LOOKS:
        if lk in P:
            score[lk] += 0.5 * (_rate(P[lk]) - 0.6)
    cfg = load_json(CFG, {})
    hist = (cfg.get("last") or {}).get("autoLooks") or []
    for i, lk in enumerate(hist[-3:][::-1]):
        if lk in score:
            score[lk] -= (0.25, 0.12, 0.06)[i]
    # v2.43: was du nach der Auto-Wahl gleich wieder wegmachst, kommt seltener (Quote der letzten 30 Auto-Wahlen)
    ah = cfg.get("autoHist") or []
    fix = [v[0] for v in (cfg.get("autoFix") or {}).values() if isinstance(v, list) and v]
    for lk in PICK_LOOKS:
        n_fix = fix.count(lk)
        if n_fix:
            score[lk] -= min(0.9, 1.2 * n_fix / (ah.count(lk) + 2))
    order = sorted(PICK_LOOKS, key=lambda k: -score[k])
    close = [k for k in order if score[order[0]] - score[k] < 0.15]
    if len(close) > 1 and "sw" in close:
        close.remove("sw")                       # v2.43: knapp → nie S/W würfeln (der krasseste Look braucht einen klaren Grund)
    look = rnd.choice(close) if len(close) > 1 else close[0]
    if seen and seen[0] == look:
        why.append("Bild-KI sieht: „%s“" % seen[1])
    logline("Auto-Look: " + ", ".join("%s %.2f" % (k, score[k]) for k in order) + (" → knapp, gewürfelt: %s" % look if len(close) > 1 else
                                                                                   " → knapp, %s statt S/W" % look if look != order[0] else ""))
    try:
        c = load_json(CFG, {})
        c.setdefault("last", {})["autoLooks"] = (hist + [look])[-6:]
        c["autoHist"] = ((c.get("autoHist") or []) + [look])[-30:]
        save_json(CFG, c)
    except Exception:
        pass
    return look, "passt zu %s" % AUTO_LOOK_WHY[look] + (" · " + " · ".join(why) if why else "")
