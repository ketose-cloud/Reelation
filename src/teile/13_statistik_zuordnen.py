# ---- Zuordnung: welcher Screenshot gehört zu welchem Video?
def _zncc(a, b):
    n = len(a)
    ma, mb = sum(a) / float(n), sum(b) / float(n)
    da = [x - ma for x in a]
    db = [x - mb for x in b]
    va, vb = math.sqrt(sum(x * x for x in da)), math.sqrt(sum(x * x for x in db))
    if va < 1e-6 or vb < 1e-6:
        return 0.0
    return sum(x * y for x, y in zip(da, db)) / (va * vb)


def thumb_vec(img, aspect, w=12):
    """Flächen-Mittelung (BOX) wie beim Fingerabdruck (ffmpeg area) – sonst bleiben im Vorschaubild Textkanten übrig,
    die im Fingerabdruck längst verwischt sind."""
    Image = lazy_import("PIL.Image", ["pillow"])
    h = max(6, int(round(w / aspect)))
    im = img.convert("L")
    if im.size[0] > 4 * FP_W:
        im = im.resize((FP_W * 2, max(4, int(round(FP_W * 2 * im.size[1] / float(im.size[0]))))), Image.BOX)
    return list(im.resize((w, h), Image.BOX).getdata()), (w, h)


def vis_score(th_img, fp, frames=None, keep=1.0):
    """Wie gut passt das Vorschaubild zu irgendeinem Bild des Videos? (Ausschnitt auf das Format des Vorschaubilds;
    `keep` < 1: nur der obere Teil zählt, unten steht eine Einblendung der Plattform)"""
    frames = frames if frames is not None else fp_frames(fp)
    tw, tH = th_img.size
    a_t = tw / float(tH)
    th_img = th_img.crop((0, 0, tw, max(4, int(tH * keep)))) if keep < 0.99 else th_img
    tv, (w, h) = thumb_vec(th_img, th_img.size[0] / float(th_img.size[1]))
    st = math.sqrt(sum((x - sum(tv) / len(tv)) ** 2 for x in tv) / len(tv))
    best, at = -1.0, 0
    fw, fh = fp["fw"], fp["fh"]
    a_f = fw / float(fh)
    if a_t > a_f:
        cw, ch = fw, fw / a_t
    else:
        cw, ch = fh * a_t, fh
    # mittig ausgeschnitten (Plattform-Vorschau) – oder oben/unten bündig, wenn ein dunkler Rand nicht mitgefunden wurde
    oys = [(fh - ch) / 2] + ([0.0, fh - ch] if fh - ch > 1 else [])
    boxes = [((fw - cw) / 2, oy, (fw + cw) / 2, oy + ch * keep) for oy in oys]
    Image = lazy_import("PIL.Image", ["pillow"])
    for i, fr in enumerate(frames):
        for box in boxes:
            fv = list(fr.crop(box).resize((w, h), Image.BOX).getdata())
            z = _zncc(tv, fv)
            if z > best:
                best, at = z, i
    ft = fp.get("ft") or []
    return best, (ft[at] if at < len(ft) else at / float(fp.get("fps") or 2)), st


def text_score(words, fp):
    caps = " ".join(c["t"] for c in fp.get("caps") or [])
    A = set(w for w in re.findall(r"[a-zäöüß]{3,}", ntext(" ".join(words))))
    B = set(re.findall(r"[a-zäöüß]{3,}", ntext(caps)))
    if not A or not B:
        return 0.0
    return len(A & B) / float(len(A))


def cand_videos():
    st = stats_load()
    out = []
    for name, v in st["videos"].items():
        fp = load_json(fp_path(name), None)
        if fp:
            out.append((name, v, fp))
    for f in sorted(os.listdir(stat_dir("fp"))):           # auch Videos mit Fingerabdruck, die (noch) nicht gesendet sind
        n = f[:-5] + ".mp4"
        if f.endswith(".json") and n not in st["videos"]:
            fp = load_json(os.path.join(stat_dir("fp"), f), None)
            if fp:
                out.append((n, {}, fp))
    return out


def match_item(it, cands, frames_cache):
    """Punkte je Video: Vorschaubild (Bild-Vergleich), Länge, Datum, Text im Bild / Titel. Höchste Punktzahl gewinnt."""
    scores = []
    for name, v, fp in cands:
        s, why, zv = 0.0, [], None
        if it.get("thumbs"):
            fr = frames_cache.get(name)
            if fr is None:
                fr = frames_cache[name] = fp_frames(fp)
            best = None
            for th in it["thumbs"]:
                z, at, sd = vis_score(th["img"], fp, fr, th.get("keep") or 1.0)
                if best is None or z > best[0]:
                    best = (z, at, sd)
            z, at, sd = best
            zv = z
            wv = 3.0 if sd > 10 else 1.5 if sd > 5 else 0.6     # fast einfarbige Vorschau sagt wenig
            s += wv * max(-0.5, (z - 0.6) / 0.4)                 # gleiches Bild ≈ 0,97+, ähnliches Material ≈ 0,8
            why.append("Bild %.0f%%" % (max(0, z) * 100))
        d = it.get("dur")
        if d:
            dd = abs(float(fp["dur"]) - d)
            if it.get("dur_exact"):
                s += 2.5 if dd < 0.08 else 1.0 if dd < 0.3 else -0.5 if dd < 1.0 else -2.5
            else:
                s += 0.8 if dd < 1.2 else 0 if dd < 2.5 else -1.0
            why.append("Länge %.1f s" % fp["dur"])
        words = sum((th["text"] for th in it.get("thumbs") or []), []) + [it.get("title") or ""]
        ts = text_score(words, fp)
        if ts:
            s += 2.0 * ts
            why.append("Text %.0f%%" % (ts * 100))
        sent = v.get("sent")
        if it.get("posted") and sent:
            try:
                ts_ = time.mktime(time.strptime(sent[:19], "%Y-%m-%d %H:%M:%S"))
            except ValueError:
                ts_ = None
            if ts_:
                dt = (it["posted"] - ts_) / 3600.0
                tol = (it.get("post_tol") or 3600) / 3600.0
                s += -2.0 if dt < -1 - tol else 0.8 if dt < 48 + tol else 0.3 if dt < 24 * 21 else -0.5
        scores.append((round(s, 2), name, why, zv))
    scores.sort(key=lambda c: -c[0])
    return scores


def group_details(shots):
    """Mehrere Screenshots desselben Videos (durchgescrollt) zusammenfassen: gleiche Plattform, kurz nacheinander,
    keine widersprüchlichen Zahlen."""
    groups = []
    for sh in sorted([s for s in shots if s.get("kind") == "detail" and s.get("items")], key=lambda s: s["t"]):
        it = sh["items"][0]
        g = groups[-1] if groups else None
        if g and g["plat"] == sh["plat"] and sh["t"] - g["t1"] < 240:
            clash = any(k in g["m"] and abs(float(g["m"][k]) - float(v_)) > 0.01 * max(1, abs(float(v_)))
                        for k, v_ in it["m"].items() if k in ("views", "reach", "avg_watch", "skip_rate", "completion"))
            if not clash:
                g["m"].update(it["m"])
                g["thumbs"] += it["thumbs"]
                g["shots"].append(sh["id"])
                g["t1"] = sh["t"]
                for k in ("ret", "dur", "dur_exact", "posted", "post_tol"):
                    if it.get(k) and not g.get(k) or (k == "dur" and it.get("dur_exact") and not g.get("dur_exact")):
                        g[k] = it[k]
                continue
        groups.append(dict(it, m=dict(it["m"]), thumbs=list(it["thumbs"]), plat=sh["plat"], kind="detail", shots=[sh["id"]], t=sh["t"], t1=sh["t"]))
    return groups


def shot_review(ids):
    """Für die Oberfläche: Screenshots (schon gelesen) → Einträge mit Vorschlag, welches Video es ist."""
    shots = []
    for sid in ids:
        sh = load_json(os.path.join(stat_dir("shots"), sid + ".json"), None)
        if sh:
            shots.append(sh)
    Image = lazy_import("PIL.Image", ["pillow"])
    for sh in shots:                                       # Vorschaubilder wieder ausschneiden
        img = None
        for it in sh.get("items") or []:
            for th in it.get("thumbs") or []:
                th["sid"] = sh["id"]
                if img is None:
                    img = Image.open(sh["path"]).convert("RGB")
                W, H = img.size
                x, y, w, h = th["box"]
                th["img"] = img.crop((int(x * W), int(y * H), int((x + w) * W), int((y + h) * H)))
    items = group_details(shots)
    for sh in shots:
        if sh.get("kind") == "list":
            for it in sh.get("items") or []:
                items.append(dict(it, plat=sh["plat"], kind="list", shots=[sh["id"]], t=sh["t"]))
    cands, cache, out = cand_videos(), {}, []
    scored = [match_item(it, cands, cache) if cands else [] for it in items]
    def sure_of(sc):
        """Sicher: klar vorn – oder das Bild ist eindeutig (gleiches Bild ≥ 94 %, alle anderen deutlich drunter)."""
        if not sc or sc[0][0] < 2.2:
            return False
        if len(sc) < 2 or sc[0][0] - sc[1][0] >= 0.9:
            return True
        z1, zs = sc[0][3], [c[3] for c in sc[1:] if c[3] is not None]
        return z1 is not None and z1 >= 0.94 and (not zs or z1 - max(zs) >= 0.08)
    for k, it in enumerate(items):
        # Detail ohne klares Bild, aber gleiche Aufrufe wie ein sicher erkannter Listen-Eintrag (kurz davor/danach) → dasselbe Video
        if it["kind"] == "detail" and not sure_of(scored[k]) and it["m"].get("views") is not None:
            twin = [j for j, o in enumerate(items) if o["kind"] == "list" and o["plat"] == it["plat"] and sure_of(scored[j])
                    and o["m"].get("views") == it["m"]["views"] and abs(o["t"] - it["t"]) < 3600]
            names = set(scored[j][0][1] for j in twin)
            if len(names) == 1:
                nm = names.pop()
                scored[k] = sorted([(s_ + (3.0 if n_ == nm else 0), n_, w_ + (["gleiche Aufrufe wie in der Liste"] if n_ == nm else []), z_)
                                    for s_, n_, w_, z_ in scored[k]], key=lambda c: -c[0])
    for k, it in enumerate(items):
        sc = scored[k]
        top = sc[0] if sc else None
        sure = sure_of(sc)
        out.append({"iid": "%s_%d" % (it["shots"][0], k), "plat": it["plat"], "kind": it["kind"], "shots": it["shots"], "t": it["t"],
                    "m": it["m"], "ret": it.get("ret"), "dur": it.get("dur"), "title": it.get("title") or "",
                    "thumb": ("/shot/%s.jpg?b=%s" % (it["thumbs"][0].get("sid") or it["shots"][0], ",".join("%.4f" % v for v in it["thumbs"][0]["box"])))
                    if it.get("thumbs") else "",
                    "pick": top[1] if sure else (top[1] if top and top[0] >= 1.2 else ""), "sure": sure,
                    "cands": [{"file": n, "score": s, "why": " · ".join(w)} for s, n, w, _ in sc[:6]]})
    return out


def shot_ingest(path, mtime=None, orig=""):
    """Screenshot ablegen (nach Inhalt benannt – doppelt reinziehen schadet nicht), lesen, Ergebnis merken."""
    sid = file_sha1(path)[:16]
    d = stat_dir("shots")
    ext = os.path.splitext(path)[1].lower() or ".png"
    dst = os.path.join(d, sid + ext)
    if ext == ".heic":                                     # iPhone-Format → PNG (macOS sips)
        png = os.path.join(d, sid + ".png")
        if not os.path.isfile(png):
            subprocess.run(["sips", "-s", "format", "png", path, "--out", png], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        dst = png
    elif not os.path.isfile(dst):
        shutil.copyfile(path, dst)
    meta = os.path.join(d, sid + ".json")
    old = load_json(meta, None)
    if old and old.get("parser") == SHOT_PARSER:
        return old
    res, toks = parse_shot(dst, mtime)
    for it in res["items"]:
        for th in it["thumbs"]:
            th.pop("img", None)
    res.update(id=sid, path=dst, orig=os.path.basename(orig or path)[:80], parser=SHOT_PARSER, toks=[
        {k: (round(v, 4) if isinstance(v, float) else v) for k, v in t.items()} for t in toks])
    save_json(meta, res)
    logline("SCREENSHOT gelesen: %s → %s/%s, %d Einträge, %d Textstücke%s" % (
        res["orig"], res.get("plat"), res.get("kind"), len(res["items"]), len(toks), (" – " + res["error"]) if res.get("error") else ""))
    return res


SHOT_PARSER = 1
FP_BACKFILL = {"started": False}


def shot_crop(path, b):
    """Screenshot (oder ein Ausschnitt daraus) als kleines JPEG für die Prüfliste."""
    Image = lazy_import("PIL.Image", ["pillow"])
    import io
    im = Image.open(path).convert("RGB")
    W, H = im.size
    if b:
        x, y, w, h = (float(v) for v in b.split(",")[:4])
        im = im.crop((int(x * W), int(y * H), int((x + w) * W), int((y + h) * H)))
    im.thumbnail((360, 720))
    out = io.BytesIO()
    im.save(out, "JPEG", quality=82)
    return out.getvalue()


def shots_md(n=12):
    """Für den Bericht: was ich aus deinen letzten Screenshots gelesen habe (Zahlen + erkannter Text) – damit Claude
    Lesefehler bei echten Screenshots findet."""
    d = os.path.join(STATDIR, "shots")
    if not os.path.isdir(d):
        return ""
    fs = sorted((f for f in os.listdir(d) if f.endswith(".json")), key=lambda f: os.path.getmtime(os.path.join(d, f)), reverse=True)[:n]
    if not fs:
        return ""
    out = ["\n## Letzte Screenshots (Statistik)"]
    for f in fs:
        sh = load_json(os.path.join(d, f), {})
        out.append("- %s → %s/%s, %d Einträge%s" % (sh.get("orig"), sh.get("plat"), sh.get("kind"), len(sh.get("items") or []),
                                                  (" – " + sh["error"]) if sh.get("error") else ""))
        for it in sh.get("items") or []:
            out.append("  - Zahlen %s · Länge %s · Kurve %s · Vorschaubilder %d%s" % (
                json.dumps(it.get("m"), ensure_ascii=False), it.get("dur"), "ja" if it.get("ret") else "nein", len(it.get("thumbs") or []),
                (" · „%s“" % it["title"]) if it.get("title") else ""))
        out.append("  - Text: " + " | ".join("%s@%.2f,%.2f" % (t.get("t"), t.get("x", 0), t.get("y", 0)) for t in (sh.get("toks") or [])[:70]))
    return "\n".join(out) + "\n"


def snap_save(name, it):
    """Zahlen eines Screenshots an ein Video hängen (Verlauf über die Zeit). Gleiche Plattform + gleiche Viertelstunde =
    ein Stand (durchgescrollte Screenshots ergänzen sich)."""
    with _SLOCK:
        st = stats_load()
        v = st["videos"].setdefault(name, {})
        snaps = v.setdefault("snaps", [])
        t = float(it.get("t") or time.time())
        tag = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))
        cur = next((s for s in snaps if s.get("plat") == it["plat"] and abs(s.get("ts", 0) - t) < 900), None)
        if not cur:
            cur = {"plat": it["plat"], "ts": t, "t": tag, "m": {}, "shots": []}
            snaps.append(cur)
        cur["m"].update({k: v_ for k, v_ in (it.get("m") or {}).items() if isinstance(v_, (int, float))})
        if it.get("ret"):
            cur["ret"] = it["ret"]
        cur["shots"] = sorted(set(cur["shots"]) | set(it.get("shots") or []))
        snaps.sort(key=lambda s: s.get("ts", 0))
        v["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
        save_json(STATS, st)
    logline("ZAHLEN (Screenshot) %s → %s: %s" % (it["plat"], name, json.dumps(it.get("m"), ensure_ascii=False)[:300]))


def plat_latest(v):
    """Neuester Stand je Plattform (Feld für Feld – Liste und Detailansicht ergänzen sich). Von Hand Eingetragenes zählt
    für seine Plattform, wenn es dort noch nichts aus Screenshots gibt."""
    out = {}
    for s in sorted(v.get("snaps") or [], key=lambda s: s.get("ts", 0)):
        p = out.setdefault(s["plat"], {"m": {}})
        p["m"].update(s.get("m") or {})
        if s.get("ret"):
            p["ret"] = s["ret"]
        p["t"] = s.get("t")
    if float(v.get("views") or 0) > 0:
        p = out.setdefault(v.get("platform") or "instagram", {"m": {}, "t": v.get("updated")})
        for k in STAT_KEYS:
            if v.get(k) is not None:
                p["m"].setdefault(k, v[k])
    return out


def ret_at(ret, dur, sec):
    """Zuschauer-Anteil (0…1) nach `sec` Sekunden aus der ausgelesenen Kurve."""
    if not ret or not dur:
        return None
    f = sec / float(dur)
    for (f0, p0), (f1, p1) in zip(ret, ret[1:]):
        if f0 <= f <= f1:
            return (p0 + (p1 - p0) * ((f - f0) / (f1 - f0) if f1 > f0 else 0)) / 100.0
    return ret[-1][1] / 100.0 if f > ret[-1][0] else None


def hold3(p, dur):
    """Wie viele bleiben die ersten 3 Sekunden? Instagram: 1 − „Übersprungen“-Rate; sonst aus der Kurve."""
    m = p.get("m") or {}
    if m.get("skip_rate") is not None:
        return max(0.005, min(0.995, 1 - float(m["skip_rate"]) / 100.0))
    h = ret_at(p.get("ret"), dur, 3.0)
    return max(0.005, min(0.995, h)) if h is not None else None


def perf_rows(st):
    """(Video, Plattform) → Aufrufe, Interaktion, Halten – Grundlage für den Vergleich mit deinem eigenen Mittel."""
    rows = []
    for n, v in st.get("videos", {}).items():
        fp = load_json(fp_path(n), None) or {}
        for plat, p in plat_latest(v).items():
            m = p["m"]
            views = float(m.get("views") or 0)
            if views <= 0:
                continue
            if any(m.get(k) is not None for k in ("likes", "comments", "shares", "saves")):
                eng = (float(m.get("likes") or 0) + 2 * float(m.get("comments") or 0) + 3 * float(m.get("shares") or 0) +
                       3 * float(m.get("saves") or 0)) / max(1.0, views)
            elif any(m.get(k) is not None for k in ("like_rate", "comment_rate", "share_rate", "save_rate")):
                eng = (float(m.get("like_rate") or 0) + 2 * float(m.get("comment_rate") or 0) + 3 * float(m.get("share_rate") or 0) +
                       3 * float(m.get("save_rate") or 0)) / 100.0
            else:
                eng = None
            rows.append({"file": n, "plat": plat, "views": views, "eng": eng, "hold": hold3(p, fp.get("dur") or 0),
                         "avgw": (float(m["avg_watch"]) / fp["dur"]) if m.get("avg_watch") and fp.get("dur") else None})
    return rows


def perf_scores(st):
    """Leistung je Video, getrennt pro Plattform gegen DEIN Mittel (TikTok-Aufrufe sind anders als Instagram-Aufrufe):
    log2(Aufrufe/Median) + ½·log2(Interaktion/Median) + 0,8·(logit Halten − Median). Mehrere Plattformen → Mittelwert.
    Begrenzt auf ±2,5."""
    rows = perf_rows(st)
    med = lambda xs: (xs[(len(xs) - 1) // 2] + xs[len(xs) // 2]) / 2.0 if xs else None
    logit = lambda p: math.log(p / (1 - p))
    acc = {}
    for plat in set(r["plat"] for r in rows):
        R = [r for r in rows if r["plat"] == plat]
        if len(R) < 2:
            continue
        mv = med(sorted(r["views"] for r in R))
        me = med(sorted(r["eng"] for r in R if r["eng"] is not None))
        mh = med(sorted(logit(r["hold"]) for r in R if r["hold"] is not None))
        for r in R:
            sc = math.log2(max(1.0, r["views"]) / max(1.0, mv))
            if r["eng"] is not None and me is not None:
                sc += 0.5 * math.log2(max(1e-4, r["eng"]) / max(1e-4, me))
            if r["hold"] is not None and mh is not None:
                sc += 0.8 * (logit(r["hold"]) - mh)
            acc.setdefault(r["file"], []).append(sc)
    return {n: max(-2.5, min(2.5, sum(v) / len(v))) for n, v in acc.items()}


def dez(x, n=1):
    return ("%.*f" % (n, x)).replace(".", ",")


def ret_story(fp, ret, dur=None):
    """Kurve × Schnitt: wo springen die Leute ab, und was läuft da gerade (Hook, Schnitt, Textzeile)?"""
    dur = dur or fp.get("dur")
    if not ret or not dur:
        return None
    pts = [(f * dur, p) for f, p in ret]
    keys = {s: ret_at(ret, dur, s) for s in (1, 2, 3, 5)}
    worst, wt = 0.0, 0.0
    step = max(0.25, dur / 60.0)
    t = 0.0
    while t + 1.0 <= dur:
        a, b = ret_at(ret, dur, t), ret_at(ret, dur, t + 1.0)
        if a is not None and b is not None and a - b > worst:
            worst, wt = a - b, t
        t += step
    what = []
    hk = fp.get("hook")
    if hk and hk[0] <= wt + 0.5 < hk[1] + 0.01:
        what.append("Hook (%s, %s s)" % (INTROS.get(fp.get("intro"), (fp.get("intro") or "?",))[0], dez(hk[1] - hk[0])))
    near = [c for c in fp.get("cuts") or [] if wt - 0.3 <= c <= wt + 1.3]
    if near:
        what.append("Schnitt bei %s" % ", ".join("%s s" % dez(c) for c in near[:3]))
    caps = [c["t"] for c in fp.get("caps") or [] if c["s"] <= wt + 1.0 and c["e"] >= wt]
    if caps:
        what.append("Text „%s“" % caps[0][:40])
    flat = next((round(s, 1) for s, p in pts if p <= pts[-1][1] + 2.0), None)
    return {"hold": {str(k): (round(v * 100, 1) if v is not None else None) for k, v in keys.items()},
            "drop": {"at": round(wt, 1), "pct": round(worst * 100, 1), "what": what}, "flat_from": flat}


def stats_feats(name, rec):
    """Merkmale aus Rezept + Fingerabdruck (Anfang, Text ab Sekunde 0, erstes Bild hell/dunkel …)."""
    f = video_features(rec) if rec else {}
    fp = load_json(fp_path(name), None)
    if fp:
        caps = fp.get("caps") or []
        f["Text ab Start"] = "ja (in der 1. Sekunde)" if caps and caps[0]["s"] < 1.0 else "später/kein Text"
        if fp.get("rgb"):
            lum = sum(fp["rgb"][0]) / 3.0
            f["Erstes Bild"] = "dunkel" if lum < 60 else "mittel" if lum < 130 else "hell"
        if fp.get("cuts"):
            f["Erster Schnitt"] = "vor 1 s" if fp["cuts"][0] < 1 else "1–2,5 s" if fp["cuts"][0] < 2.5 else "nach 2,5 s"
    return f


def perf_table(st=None):
    """Pro Merkmal: mittlere Leistung (geschrumpft Richtung 0, damit 1 Glückstreffer nicht alles kippt) + Anzahl."""
    st = st or stats_load()
    sc = perf_scores(st)
    agg = {}
    for n, v in sc.items():
        rec = load_json(recipe_path(rec_name(n)), None)
        if not rec:
            continue
        for k, val in stats_feats(n, rec).items():
            a = agg.setdefault(k, {}).setdefault(val, [0.0, 0])
            a[0] += v
            a[1] += 1
    return {k: {val: (s_ / (n_ + 2.0), n_) for val, (s_, n_) in d.items()} for k, d in agg.items()}


def hold_table(st=None):
    """Was die ersten 3 Sekunden hält: mittleres Halten je Merkmal (nur Videos mit Übersprungen-Rate oder Kurve)."""
    st = st or stats_load()
    agg = {}
    for r in perf_rows(st):
        if r["hold"] is None:
            continue
        rec = load_json(recipe_path(rec_name(r["file"])), None)
        for k, val in stats_feats(r["file"], rec).items():
            a = agg.setdefault(k, {}).setdefault(val, [])
            a.append(r["hold"])
    return {k: {val: (sum(xs) / len(xs), len(xs)) for val, xs in d.items()} for k, d in agg.items()}


BEDIENT = {"t": time.time()}                              # wann du zuletzt etwas gemacht hast (v2.61: der Selbst-Test wartet auf Pausen)


def record_event(e):
    e = dict(e)
    e["t"] = time.strftime("%Y-%m-%d %H:%M:%S")
    typ = e.get("type")
    if typ == "ui":
        if e.get("akt") or any(isinstance(x, dict) and x.get("k") != "jserr" for x in e.get("items") or []):
            BEDIENT["t"] = time.time()
        # Bedienung aus dem Browser (gesammelt alle paar Sekunden): jede Aktion eine eigene Zeile in events.jsonl
        sid, lines = str(e.get("sid") or "")[:12], []
        for x in [x for x in (e.get("items") or []) if isinstance(x, dict)][:300]:
            y = {k: _clean(v) for k, v in x.items() if k not in ("type", "t", "sid")}
            ts = x.get("ts")
            y.update(type="ui", sid=sid, t=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts / 1000.0)) if isinstance(ts, (int, float)) else e["t"])
            lines.append(y)
        _append_events(lines)
        if lines:
            logline("BEDIENUNG [%s]: %s" % (lines[-1].get("tab") or "-", " · ".join(ui_line(x) for x in lines))[:1500])
        return
    _append_events([e])
    clip = e.get("clip") or {}
    desc = lambda c: "%s %s %.0fs „%s“ %s" % (c.get("id"), src_key(c), float(c.get("dur") or 0), c.get("term", ""), c.get("page", ""))
    if typ in ("select", "deselect", "open"):
        logline({"select": "AUSGEWÄHLT", "deselect": "ABGEWÄHLT", "open": "ANGESEHEN"}[typ] + ": " + desc(clip))
        if typ != "open":
            learn(typ, clip)
    elif typ == "shown":
        for c in e.get("clips") or []:
            learn("shown", c)
        logline("GEZEIGT (%s): %s" % (e.get("term"), ", ".join(c.get("id", "") for c in e.get("clips") or [])))
    elif typ == "refresh":
        for c in e.get("rejected") or []:
            learn("reject", c)
        logline("NEUE GEWÜNSCHT (%s), weggeklickt: %s" % (e.get("term"), ", ".join(desc(c) for c in e.get("rejected") or [])))
    elif typ == "variant_pick":
        with _PLOCK:
            P = load_json(PREFS, {})
            for v in e.get("shown") or []:
                for dim, key in (("v_look", v.get("look")), ("v_style", v.get("style")), ("v_chaos", FX_KEY(v.get("chaos")))):
                    d = P.setdefault(dim, {})
                    d.setdefault(key, [0, 0])[0] += 1
            v = e.get("picked") or {}
            for dim, key in (("v_look", v.get("look")), ("v_style", v.get("style")), ("v_chaos", FX_KEY(v.get("chaos")))):
                P.setdefault(dim, {}).setdefault(key, [0, 0])[1] += 1
            save_json(PREFS, P)
        logline("FAVORIT ⭐ %s (%s) aus: %s" % (v.get("name"), v.get("label"),
                                              " | ".join("%s: %s" % (x.get("name"), x.get("label")) for x in e.get("shown") or [])))
    elif typ == "rating":
        logline("BEWERTUNG %s für %s: %s" % ({"up": "👍", "down": "👎"}.get(e.get("value"), e.get("value")),
                                             e.get("file"), e.get("comment") or "(kein Kommentar)"))
        if e.get("value") in ("up", "down") and e.get("file"):
            learn_video(e["file"], 2 if e["value"] == "up" else -2, "Bewertung")
    elif typ == "ton_versatz":                           # v2.52: rechnet der Browser den Ton-Versatz richtig? (kommt so in den Bericht)
        logline("TON-VERSATZ der Vorschau: Ausgabe %s s, Puffer %s s" % (e.get("out"), e.get("base")))
    elif typ == "export":
        learn_video(e.get("video") or "", 3, "gesendet")
        if e.get("video"):
            stats_sent(os.path.basename(str(e["video"])))
    elif typ == "relook":
        logline("NEU RENDERN gewünscht: %s → Look %s, Schnitt %s (vorher %s / %s)" % (e.get("video"), e.get("look"), e.get("cut"),
                                                                                 e.get("from_look"), e.get("from_cut")))
        learn_video(e.get("video") or "", -1, "Look/Schnitt ersetzt")
        auto_fix_note(e)
    elif typ == "generate":
        pass                                   # steht schon als „=== NEUES VIDEO ===“ im Log
    else:
        logline("EVENT %s: %s" % (typ, json.dumps({k: v for k, v in e.items() if k not in ("t", "type")}, ensure_ascii=False)[:300]))
