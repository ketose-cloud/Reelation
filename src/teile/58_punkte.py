# ---------------------------------------------------------------- Effekt-Punkte selbst setzen (v2.95)
# Nachricht 28.12.: „du machst das Video fertig und ich setze danach Punkte, wo ich welchen Effekt gerne hätte, und habe den Effekt in so einem
# Mini-Vorschau-Fenster, damit ich weiß, wie das aussieht.“ Dafür gibt es zu jedem Video eine kleine Fassung ohne Effekte („klar“). Jeder Punkt wird
# darauf einzeln gerechnet und liegt im Fenster über dem laufenden Video; das fertige Video rechnet dieselben Punkte dann in voller Größe.
# Im Fenster heißt ein Punkt {m: Bild, auf dem er sitzt, n: Bilder ab da, a: Effekt, c: Farbe/Art}, im Rezept wie beim Mix {f, b, a, c}.
PUNKT_KURZ = 540
PUNKT_MIN, PUNKT_MAX = 8, 60
FLUSS_VOR = {"sanft": 7}    # v3.8: so viele Bilder vor dem Schnitt fängt der alte Clip an zu zerfließen (sonst 15)
PUNKT_GROSS = MIX_GROSS + WIRK_PERSON
PUNKT_LOCK, KACHEL_LOCK, MASKEN_LOCK = threading.Lock(), threading.Lock(), threading.Lock()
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
        if a not in PUNKT_GROSS + ("akzente",) or not 0 <= m < N - 5:
            continue
        w = None if a == "mosh" else wirk_wahl({"a": a, "c": c})
        dazu = {"s": q["s"]} if q.get("s") in WIRK_KRAFT else {}
        if type(q.get("g")) is int and 0 <= q["g"] <= m:  # v2.98: liegt auf dem ganzen Clip, der bei Bild g anfängt
            dazu["g"] = q["g"]
            t = q.get("t")                                # v3.10: nur ein Teil des Clips, [von, bis], None = bis zum Rand
            if isinstance(t, list) and len(t) == 2 and all(x is None or type(x) is int and 0 <= x <= N for x in t) and t != [None, None]:
                dazu["t"] = t
        if q.get("v"):                                    # Vorschlag der App, noch nicht angefasst
            dazu["v"] = 1
        if q.get("e"):                                    # läuft bis zum letzten Bild
            n = N // 2 if n > N // 2 else max(PUNKT_MIN, n)
            aus.append({"f": max(0, N - (int(math.ceil(AKZ_LANG.get(w[1], .8) * 30)) if a == "akzente" else n)), "b": N, "a": a, "c": w[1] if w else None, "e": 1, **{k: x for k, x in dazu.items() if k not in ("g", "t")}})
            continue
        if a == "mosh" and c == "fluss" and "g" not in dazu:
            aus.append({"f": max(1, m - FLUSS_VOR.get(q.get("s"), 15)), "b": min(N, m + max(PUNKT_MIN, n)), "k": m, "a": a, "c": c, **dazu})
        elif a == "akzente":
            c = w[1] if w[1] in AKZ_NAMEN else "linse"
            f = m - akz_vor(c) if m >= akz_vor(c) and "g" not in dazu else m if "g" in dazu else 0
            m = m if f else 0
            aus.append(dict({"f": f, "b": min(N, m + (max(PUNKT_MIN, n) if "g" in dazu else int(math.ceil(AKZ_LANG[c] * 30)) + 1)), "a": a, "c": c}, **dazu))
        else:
            aus.append({"f": m, "b": min(N, m + max(PUNKT_MIN, n)), "a": a, "c": w[1] if w else None, **dazu})
    aus.sort(key=lambda q: q["f"])
    for x, y in zip(aus, aus[1:]):
        x["b"] = min(x["b"], y["f"])
    return [q for q in aus if q["b"] - q["f"] >= 6]


def punkt_fenster(P):
    """Punkte aus dem Rezept → fürs Fenster."""
    aus = []
    for q in P or []:
        m = q["k"] if "k" in q else q["f"] + (akz_vor(q.get("c")) if q["a"] == "akzente" and q["f"] and q.get("g") is None and not q.get("e") else 0)
        aus.append({"m": m, "n": q["b"] - m, "a": q["a"], "c": q.get("c"), "s": q.get("s"), "g": q.get("g"), "t": q.get("t"), "e": q.get("e"), "v": q.get("v")})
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
            "text": bool(m.get("captions")), "arten": [{"a": "mosh", "c": "fluss", "n": "Datamosh", "vor": 15}] + [{"a": a, "c": None, "n": WIRK_NAMEN.get(a) or FX_MODES[a]} for a in PUNKT_GROSS if a != "mosh"] + [{"a": "akzente", "c": c, "n": AKZ_NAMEN[c], "l": int(math.ceil(AKZ_LANG[c] * 30)) + 1, "vor": akz_vor(c)} for c in AKZ_WAHL]}


def punkt_film(name, schluessel, q):
    """Ein Punkt über dem klaren Video → {vid, f, b, c}: das kleine Video liegt im Fenster genau über diesen Bildern."""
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
    ziel = os.path.join(TMP, "lp_pk_%s.mp4" % hashlib.sha1(json.dumps([os.path.basename(klar), st, text, MOSH_VER, WIRK_VER, "echt"]).encode()).hexdigest()[:18])
    with PUNKT_PLATZ:
        if not os.path.isfile(ziel):
            mosh_video(klar, ziel, st, takt=takt, text=text, nur=(a, b), look=str(rec["o"].get("look") or ""), echt=(rec["W"], rec["H"]))
    return {"vid": "/lp/" + os.path.basename(ziel), "f": a, "b": b, "c": q.get("c")}


KACHEL_KURZ, KACHEL_N, KACHEL_VOR = 216, 66, 20
_KACHEL_BILDER, _KACHEL_MASKEN = {}, {}


class KachelMasken:
    """Die Personen-Masken einer Stelle: einmal gerechnet, alle Kacheln der Personen-Effekte nehmen sie (sonst stünde jede eine halbe Minute leer)."""

    def __init__(self, B, key):
        with MASKEN_LOCK:
            if key not in _KACHEL_MASKEN:
                _KACHEL_MASKEN.clear()
                M, m = [], Matte()
                for b in B:
                    x = m(b)
                    M.append((x, m.cut))
                _KACHEL_MASKEN[key] = M
            self.M = _KACHEL_MASKEN[key]
        self.k, self.cut = 0, False
        self.leer = max(float(x.mean()) for x, _ in self.M) < .012

    def __call__(self, rgb):
        x, self.cut = self.M[min(self.k, len(self.M) - 1)]
        self.k += 1
        return x if x.shape == rgb.shape[:2] else _fx_resize(x, rgb.shape[1], rgb.shape[0])


def _yuv_rgb(d, w, h):
    np = lazy_import("numpy", ["numpy"])
    x = np.frombuffer(d, np.uint8).astype(np.float32)
    n, c = w * h, (w // 2) * (h // 2)
    y = (x[:n].reshape(h, w) - 16) * 1.164
    u, v = (np.repeat(np.repeat(x[n + i * c:n + (i + 1) * c].reshape(h // 2, w // 2) - 128, 2, 0), 2, 1) for i in (0, 1))
    return np.clip(np.stack([y + 1.596 * v, y - .392 * u - .813 * v, y + 2.017 * u], -1), 0, 255).astype(np.uint8)


def kachel_bilder(klar, a):
    """Die Bilder rund um eine Stelle im Speicher – alle Kacheln der Stelle rechnen darauf, ohne das Video nochmal zu lesen."""
    np = lazy_import("numpy", ["numpy"])
    key = (klar, a)
    with KACHEL_LOCK:
        if key not in _KACHEL_BILDER:
            pr = media_probe(klar)
            w, h = pr[0], pr[1]
            r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.4f" % max(0.0, (a - .4) / 30.0), "-i", klar, "-an", "-frames:v", str(KACHEL_VOR + KACHEL_N),
                                "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
            n = len(r) // (w * h * 3)
            while len(_KACHEL_BILDER) >= 3:
                _KACHEL_BILDER.pop(next(iter(_KACHEL_BILDER)))
            _KACHEL_BILDER[key] = np.frombuffer(r[:n * w * h * 3], np.uint8).reshape(n, h, w, 3)
        return _KACHEL_BILDER[key]


_TIPP = {}


def punkt_tipp(name, schluessel):
    """Wo Datamosh gut passen würde → {m} oder {}. Setzt nichts."""
    key = (name, str(schluessel))
    if key not in _TIPP:
        rec, picks = punkt_rez(name)
        F, fremd, _, _ = mix_raster(picks, None)
        wo = [f for f in fremd if 20 <= f <= F[-1] - 26]
        with ThreadPoolExecutor(2) as ex:
            W = list(ex.map(lambda f: mosh_probe(picks[F.index(f)], picks[F.index(f) - 1]), wo))
        w, f = max(zip(W, wo), default=(0, 0))
        _TIPP.clear()
        _TIPP[key] = dict({"m": f, "w": w} if w >= MIX_AB else {}, gleich=[f for f in wo if picks[F.index(f)]["probe"].get("gleich")])
    return _TIPP[key]


def punkt_kacheln(name, schluessel, m, g, arten, ende=False):
    """Alle Effekte an einer Stelle als kleine bewegte Bilder → {img: {"a|c": Bild}}. Gerechnet wird im Speicher und so groß, dass es aussieht wie im
    fertigen Video, verkleinert erst am Schluss. v2.98 rechnete gleich klein: Aus dichten Lichtpunkten wurde Geflacker, das es im Video nicht gab (Nachricht 30.12.)."""
    np = lazy_import("numpy", ["numpy"])
    pil = lazy_import("PIL.Image", ["pillow"])
    klar = os.path.join(TMP, "lp_klar_%s.mp4" % re.sub(r"[^0-9a-f]", "", str(schluessel or "")))
    if not os.path.isfile(klar):
        raise UserError("Die Vorschau ist abgelaufen. Bitte nochmal öffnen.")
    rec, picks = punkt_rez(name)
    W, H = rec["W"], rec["H"]
    F, fremd, _, _ = mix_raster(picks, None)
    m, ganz = max(0, min(F[-1] - 8, int(m or 0))), g is not None
    a = max(0, F[-1] - KACHEL_N) if ende else max(0, m - (4 if ganz else KACHEL_VOR))
    B = kachel_bilder(klar, a)
    n, (h, w) = len(B), B.shape[1:3]
    q_ = KACHEL_KURZ / float(min(w, h))
    kw, kh = int(round(w * q_ / 2)) * 2, int(round(h * q_ / 2)) * 2
    klein = lambda b: pil.fromarray(np.ascontiguousarray(b)).resize((kw, kh), pil.BOX)
    gross = lambda b: np.asarray(pil.fromarray(b).resize((W, H), pil.BICUBIC))
    B0 = [klein(b) for b in kachel_bilder(klar, 0)[:12:2]] if ende else []      # am Ende sieht man auch, wie es wieder von vorn losgeht
    takt = [x * 30 - a for x in (punkt_grid(rec, picks) or {}).get("beats") or []]
    text = wirk_text(load_json(base_paths(os.path.join(OUT, name))[1], {}).get("captions"))
    ab = lambda f: ["-ss", "%.4f" % max(0.0, (f - 0.4) / 30.0), "-i", klar]
    start = max(0, n - 40) if ende else min(m - a, n - 1)
    aus, ohne = {}, []

    def eine(x):
        art, c = str(x.get("a")), x.get("c")
        if art == "mosh":
            mw, mh = mosh_mass(W, H)
            if not ende:
                von_, bis_ = max(1, m - 15), min(a + n, min([f for f in fremd if f > m] + [F[-1]]), m + 42)
                if m not in fremd or von_ <= a or bis_ - m < 8:
                    return None
                f_ = MoshFluss(klar, ab, von_, m, bis_, [m] + [f for f in F if m < f < bis_] + [bis_], w, h, mw, mh, ("30", 30.0), 30, False)
                L = [klein(b) for b in B]
                for k in range(von_ - a, bis_ - a):
                    d = f_.read(w * h * 3 // 2)
                    if len(d) < w * h * 3 // 2:
                        break
                    if k % 2 == 0:
                        L[k] = klein(_yuv_rgb(d, w, h))
                f_.kill()
                f_.wait()
                return L[::2]
            st = mosh_strom((ab(a + start - 1), ""), [(["-i", mosh_rueck(klar, n - start)], "", n - start)], "malen", mw, mh, malen=True)
            r = subprocess.run([FFMPEG, "-v", "quiet", "-f", "h264", "-i", "-", "-vf", "trim=start_frame=1,scale=%d:%d:flags=area,format=rgb24" % (kw, kh), "-f", "rawvideo", "-"], input=st, stdout=subprocess.PIPE).stdout
            M = np.frombuffer(r[:len(r) // (kw * kh * 3) * kw * kh * 3], np.uint8).reshape(-1, kh, kw, 3)
            return [klein(B[k]) if k < start or k - start >= len(M) else pil.fromarray(M[k - start]) for k in range(0, n, 2)] + B0
        wahl = wirk_wahl({"a": art, "c": c or (passt_farbe(art, picks, m) if art != "akzente" else None)})
        if not wahl:
            return None
        n_ = min(len(B), start + 44)
        von = 0 if art == "akzente" else start            # Akzente holen schon vor dem Schnitt aus
        glas = (ab(max(0, m - 90)), "trim=end_frame=%d" % min(90, m)) if art == "brechung" and m >= 15 else (ab((m + F[-1]) // 2), "") if art == "brechung" else None
        mk = KachelMasken(B[von:n_], (klar, a, von)) if wahl[0] in WIRK_PERSON else None
        if mk and mk.leer:
            return "leer"
        echt = wahl[0] in WIRK_ECHT or wahl[1] in WIRK_ECHT
        W_ = Wirkung(wahl[0], wahl[1], W if echt else w, H if echt else h, 30.0, [t - von for t in takt], text, glas=glas, n=n_ - von, schnitte=[start - von], saat=m, ende=ende, look=str(rec["o"].get("look") or ""), masken=mk)
        L = [klein(B[k]) for k in range(0, von, 2)]
        with ThreadPoolExecutor(3) as ex:                 # gemalt wird nebeneinander, vor() braucht die Reihenfolge und jedes Bild
            T = []
            for k in range(von, n_):
                b = gross(B[k]) if echt else B[k]
                z = W_.vor(b)
                if k % 2 == 0:
                    T.append(ex.submit(lambda b, z, k: klein(W_.bild(b, z, k)), b, z, k - von))
            L += [t.result() for t in T]
        return L + B0

    for x in (arten if isinstance(arten, list) else [])[:20]:
        if not isinstance(x, dict):
            continue
        try:
            L = eine(x)
        except Exception as e:  # noqa
            logline("KACHEL %s: %s" % (x, str(e)[-200:]))
            L = None
        if L == "leer":
            ohne.append(x.get("a"))
        elif L:
            P, q = L, io.BytesIO()
            P[0].save(q, "WEBP", save_all=True, append_images=P[1:], duration=[67] * (len(P) - 1) + [400], loop=0, quality=60, method=0)
            aus["%s|%s" % (x.get("a"), x.get("c") or "")] = "data:image/webp;base64," + base64.b64encode(q.getvalue()).decode()
    return {"img": aus, "ohne": ohne}
