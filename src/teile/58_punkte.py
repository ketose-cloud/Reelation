# ---------------------------------------------------------------- Effekt-Punkte selbst setzen (v2.95)
# Nachricht 28.12.: „du machst das Video fertig und ich setze danach Punkte, wo ich welchen Effekt gerne hätte, und habe den Effekt in so einem
# Mini-Vorschau-Fenster, damit ich weiß, wie das aussieht.“ Dafür gibt es zu jedem Video eine kleine Fassung ohne Effekte („klar“). Jeder Punkt wird
# darauf einzeln gerechnet und liegt im Fenster über dem laufenden Video; das fertige Video rechnet dieselben Punkte dann in voller Größe.
# Im Fenster heißt ein Punkt {m: Bild, auf dem er sitzt, n: Bilder ab da, a: Effekt, c: Farbe/Art}, im Rezept wie beim Mix {f, b, a, c}.
PUNKT_KURZ = 540
PUNKT_MIN, PUNKT_MAX = 12, 40
PUNKT_LOCK = threading.Lock()
PUNKT_PLATZ = threading.Semaphore(2)


def punkt_rez(name):
    rec = load_json(recipe_path(name if os.path.isfile(recipe_path(name)) else rec_name(name)), None)
    if not rec or not plan_holen(rec.get("plan"), len(rec.get("picks") or [])):
        raise UserError("Bei diesem Video geht das nicht. Einmal „Neu mischen“, dann schon.")
    if not all(os.path.isfile(s_["path"]) for s_ in rec["sources"]):
        raise UserError("Die Clips zu diesem Video sind nicht mehr da.")
    return rec, [dict(p, c=rec["sources"][p["c"]]) for p in rec["picks"]]


def punkt_rezept(liste, N):
    """Punkte aus dem Fenster → Punkte fürs Rezept. Alles wird geprüft; bei Überschneidung gewinnt der spätere Punkt."""
    aus = []
    for q in (liste if isinstance(liste, list) else [])[:PUNKT_MAX]:
        try:
            m, n, a, c = int(q["m"]), int(q.get("n") or MIX_LANG), str(q["a"]), q.get("c")
        except (KeyError, TypeError, ValueError):
            continue
        if a not in MIX_GROSS + ("akzente",) or not 0 <= m < N - 5:
            continue
        w = None if a == "mosh" else wirk_wahl({"a": a, "c": c})
        if a == "akzente":
            c = w[1] if w[1] in AKZ_ARTEN else "linse"
            f = m - AKZ_VOR if m >= AKZ_VOR else 0
            m = m if f else 0
            aus.append({"f": f, "b": min(N, m + int(math.ceil(AKZ_LANG[c] * 30)) + 1), "a": a, "c": c})
        else:
            aus.append({"f": m, "b": min(N, m + max(PUNKT_MIN, n)), "a": a, "c": w[1] if w else None})
    aus.sort(key=lambda q: q["f"])
    for x, y in zip(aus, aus[1:]):
        x["b"] = min(x["b"], y["f"])
    return [q for q in aus if q["b"] - q["f"] >= 6]


def punkt_fenster(P):
    """Punkte aus dem Rezept → fürs Fenster."""
    aus = []
    for q in P or []:
        m = q["f"] + (AKZ_VOR if q["a"] == "akzente" and q["f"] else 0)
        aus.append({"m": m, "n": q["b"] - m, "a": q["a"], "c": q.get("c")})
    return aus


def punkte_jetzt(rec, picks, grid):
    """Was gerade im Video steckt, als Punkte – auch wenn es ein einzelner Effekt war."""
    o = rec["o"]
    if o.get("mosh") not in MOSH_STUFEN:
        return []
    if o["mosh"] == "mix":
        return list((o.get("wirk") or {}).get("p") or [])
    w = wirk_wahl(o.get("wirk"))
    if o.get("_wo"):
        st = [(int(round(x["a"] * 30)), int(round(x["b"] * 30)), x.get("k")) for x in o["_wo"]]
    else:
        drop = float(o.get("drop") or 0) if str(o.get("drop") or "").replace(".", "", 1).isdigit() else 0
        st = [(a, b, art[1] if w and w[0] == "akzente" else None) for a, b, art, _ in mosh_stellen(picks, grid, snap_drop(drop, grid), o["mosh"], w)]
    aus = []
    for a, b, k in st:
        art = w[0] if w else "mosh"
        aus.append({"f": a, "b": b, "a": art, "c": (k if k in AKZ_ARTEN else "linse") if art == "akzente" else w[1] if w else None})
    return aus


def punkt_grid(rec, picks):
    try:
        return beat_grid(rec["o"].get("song"), sum(p["L"] for p in picks))
    except Exception as e:  # noqa
        logline("Punkte ohne Takt: %r" % e)
        return None


def punkt_klar(rec, picks, P):
    """Das Video ohne Effekte, klein und mit Song → Pfad. Die Einstellungen liegen meist noch fertig in tmp/stuecke."""
    o, W, H = rec["o"], rec["W"], rec["H"]
    trans, acc, ramps, pans, grades = plan_holen(rec["plan"], len(picks))
    stellen = mix_stellen(P, picks)
    trans, acc = mosh_ohne_fahrt(trans, picks, stellen), mix_ohne_akzente(acc, stellen)
    A = [stueck_args(p, i, len(picks), W, H, rec["look"], rec["chaos"], rec["seed"], (trans, acc, ramps, pans, grades)) for i, p in enumerate(picks)]
    song = o.get("song") or {}
    ton = song.get("path") if os.path.isfile(song.get("path") or "") else None
    ziel = os.path.join(TMP, "lp_klar_%s.mp4" % hashlib.sha1(json.dumps([[stueck_key(a) for a in A], acc, ton, song.get("start"), PUNKT_KURZ]).encode()).hexdigest()[:16])
    with PUNKT_LOCK:
        if os.path.isfile(ziel):
            os.utime(ziel)
            return ziel
        with ThreadPoolExecutor(3) as ex:
            S = list(ex.map(stueck, A))
        lst = ziel[:-4] + ".txt"
        with open(lst, "w", encoding="utf-8") as f:
            f.write("".join("file '%s'\n" % s.replace("'", "'\\''") for s in S))
        total = sum(p["L"] for p in picks)
        fc, cur = accent_filters("[0:v]", acc, W, H, total, rec["look"] if rec["look"] != "mix" else "dusk")
        w, h = punkt_mass(W, H)
        fc = list(fc) + ["%sscale=%d:%d:flags=area,setsar=1[klar]" % (cur, w, h)]
        run_ff(["-f", "concat", "-safe", "0", "-i", lst] + (["-ss", "%.3f" % float(song.get("start") or 0), "-t", "%.3f" % total, "-i", ton] if ton else []) +
               ["-filter_complex", ";".join(fc), "-map", "[klar]"] + (["-map", "1:a", "-c:a", "aac", "-b:a", "160k", "-shortest"] if ton else []) +
               ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "15", "-pix_fmt", "yuv420p", "-r", "30", "-movflags", "+faststart", ziel + ".neu.mp4"])
        os.replace(ziel + ".neu.mp4", ziel)
        os.remove(lst)
    return ziel


def punkt_mass(W, H):
    k = min(1.0, PUNKT_KURZ / float(min(W, H)))
    return int(round(W * k / 2)) * 2, int(round(H * k / 2)) * 2


def punkte_info(name):
    """Alles, was das Fenster zum Setzen braucht."""
    rec, picks = punkt_rez(name)
    grid = punkt_grid(rec, picks)
    P = punkte_jetzt(rec, picks, grid)
    F, fremd, beats, _ = mix_raster(picks, grid)
    klar = punkt_klar(rec, picks, P)
    m = load_json(base_paths(os.path.join(OUT, name))[1], {})
    return {"N": F[-1], "F": F[:-1], "fremd": fremd, "beats": beats, "p": punkt_fenster(P), "klar": "/lp/" + os.path.basename(klar), "schluessel": os.path.basename(klar)[8:-4],
            "text": bool(m.get("captions")), "arten": [{"a": a, "c": None, "n": WIRK_NAMEN[a]} for a in MIX_GROSS] + [{"a": "akzente", "c": c, "n": AKZ_NAMEN[c], "l": int(math.ceil(AKZ_LANG[c] * 30)) + 1} for c in AKZ_ARTEN]}


def punkt_film(name, schluessel, q):
    """Ein Punkt über dem klaren Video → {vid, img, f, b, c}: das kleine Video liegt im Fenster genau über diesen Bildern, img läuft in der Kachel."""
    rec, picks = punkt_rez(name)
    klar = os.path.join(TMP, "lp_klar_%s.mp4" % re.sub(r"[^0-9a-f]", "", str(schluessel or "")))
    if not os.path.isfile(klar):
        raise UserError("Die Vorschau ist abgelaufen. Bitte nochmal öffnen.")
    F, _, _, _ = mix_raster(picks, None)
    q = dict(q if isinstance(q, dict) else {})
    if not q.get("c") and q.get("a") not in ("mosh", "akzente"):
        q["c"] = passt_farbe(q.get("a"), picks, int(q.get("m") or 0))
    st = mix_stellen(punkt_rezept([q], F[-1]), picks)
    if not st:
        raise UserError("Hier ist kein Platz dafür.")
    a, b, art, _ = st[0]
    text = wirk_text(load_json(base_paths(os.path.join(OUT, name))[1], {}).get("captions"))
    grid = punkt_grid(rec, picks)
    takt = [x * 30 for x in (grid or {}).get("beats") or []]
    ziel = os.path.join(TMP, "lp_pk_%s.mp4" % hashlib.sha1(json.dumps([os.path.basename(klar), st, text, MOSH_VER]).encode()).hexdigest()[:18])
    with PUNKT_PLATZ:
        if not os.path.isfile(ziel):
            mosh_video(klar, ziel, st, takt=takt, text=text, nur=(a, b))
        img = punkt_kachel(ziel)
    return {"vid": "/lp/" + os.path.basename(ziel), "img": img, "f": a, "b": b, "c": q.get("c")}


def punkt_kachel(p, breit=168):
    """Kleines bewegtes Bild (WebP) – 14 Videos gleichzeitig schafft WebKit nicht."""
    w_ = p[:-4] + ".webp"
    if not os.path.isfile(w_):
        pil = lazy_import("PIL.Image", ["pillow"])
        pr = media_probe(p)
        h = max(2, int(round(breit * pr[1] / float(pr[0]))))
        r = subprocess.run([FFMPEG, "-v", "error", "-i", p, "-vf", "fps=12,scale=%d:%d:flags=area,format=rgb24" % (breit, h), "-frames:v", "40", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        g = breit * h * 3
        B = [pil.frombytes("RGB", (breit, h), r[i:i + g]) for i in range(0, len(r) - g + 1, g)]
        if not B:
            return ""
        B[0].save(w_, "WEBP", save_all=True, append_images=B[1:], duration=[83] * (len(B) - 1) + [500], loop=0, quality=62, method=1)
    with open(w_, "rb") as f:
        return "data:image/webp;base64," + base64.b64encode(f.read()).decode()
