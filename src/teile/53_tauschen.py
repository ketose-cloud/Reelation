# ---------------------------------------------------------------- Einstellung tauschen (v2.56)
# Bis v2.55 gab es bei einem schwachen Schnitt nur „Neu mischen“ – alles andere war dann auch weg. Jetzt lässt sich eine einzelne Einstellung
# gegen gleich lange Stellen tauschen oder ihr Inhalt verschieben (Slip); der Rest bleibt Bild für Bild gleich. Dafür liegen die fertig
# gerechneten Stücke in tmp/stuecke (Name = Prüfsumme der ffmpeg-Angaben) und der Effekt-Plan (Übergänge, Akzente, Rampen, Farben) im Rezept.
STUECKE = os.path.join(TMP, "stuecke")
STUECKE_MAX = 3e9
STUECK_LOCK = threading.Lock()
STUECK_LAEUFT = {}


def stueck_key(args):
    st = os.stat(args[args.index("-i") + 1])
    return hashlib.sha1(json.dumps([args, st.st_size, int(st.st_mtime)]).encode()).hexdigest()[:20]


def stueck(args):
    """Eine Einstellung rechnen (args = ffmpeg ohne Zieldatei) oder die schon fertige nehmen. Gibt den Pfad zurück."""
    os.makedirs(STUECKE, exist_ok=True)
    k = stueck_key(args)
    p = os.path.join(STUECKE, k + ".mp4")
    with STUECK_LOCK:
        lk = STUECK_LAEUFT.setdefault(k, threading.Lock())
    with lk:                                             # Vorschlag und Video dürfen dasselbe Stück nicht doppelt rechnen
        if os.path.isfile(p):
            os.utime(p)
            return p
        t = p[:-4] + ".neu.mp4"
        try:
            run_ff(args + [t])
        except RuntimeError:
            run_ff(["-ss", "0", "-i", args[args.index("-i") + 1]] + args[6:] + [t])       # Rückfall ohne Sprung
        os.replace(t, p)
    with STUECK_LOCK:
        STUECK_LAEUFT.pop(k, None)
    return p


def stuecke_putzen(grenze=STUECKE_MAX, tage=1):
    """Älter als ein Tag oder über der Grenze → weg (lässt sich jederzeit neu rechnen). Gibt die freien Bytes zurück."""
    now, frei, summe = time.time(), 0, 0
    fs = []
    for f in (os.listdir(STUECKE) if os.path.isdir(STUECKE) else []):
        p = os.path.join(STUECKE, f)
        try:
            fs.append((os.path.getmtime(p), os.path.getsize(p), p))
        except OSError:
            pass
    for t, n, p in sorted(fs, reverse=True):
        summe += n
        if summe > grenze or now - t > tage * 86400:
            try:
                os.remove(p)
                frei += n
            except OSError:
                pass
    return frei


def plan_merken(trans, acc, ramps, pans, grades):
    return {"trans": trans, "acc": acc, "ramps": ramps, "pans": pans, "grades": grades}


def plan_holen(plan, n):
    """Der Effekt-Plan aus dem Rezept (JSON kennt keine Tupel) – None, wenn er nicht zu den Schnitten passt."""
    if not plan or any(len(plan.get(k) or []) != n for k in ("trans", "ramps", "pans", "grades")):
        return None
    tup = lambda x: tuple(x) if x else None
    return [tup(x) for x in plan["trans"]], [tuple(x) for x in plan["acc"]], [tup(x) for x in plan["ramps"]], plan["pans"], plan["grades"]


def stueck_rnd(seed, i):
    """Eigener Zufall je Einstellung (Kamera, Korn): eine getauschte Einstellung ändert so nichts an den anderen."""
    return random.Random((int(seed) & 0xffffffff) * 1009 + i)


def stueck_args(p, i, n, W, H, look, chaos, seed, plan):
    """ffmpeg-Angaben für Einstellung i – dieselben fürs Video und für die Vorschläge."""
    trans, _, ramps, pans, grades = plan
    rnd, L = stueck_rnd(*(p.get("rz") or (seed, i))), p["L"]
    if p.get("ganz"):                                    # v3.1: fertiges Video – kein Schnitt, keine Kamera, nur der Look
        vf = ",".join([x for x in (p["c"].get("crop"), "scale=%d:%d" % (W, H)) if x] + look_chain(look, W, H, rnd, 0, L)
                      + ["fps=30,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=3"])
        return ["-ss", "0", "-t", "%.2f" % (p["need"] + 0.3), "-i", p["path"], "-frames:v", str(int(round(L * 30))), "-vf", vf, "-an", "-r", "30",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p"]
    rev = bool(chaos) and rnd.random() < (0.2 if chaos in (True, "on") else 0.08)
    mot = p.get("mot") or {}
    if p.get("hook") or p.get("zoom") or p.get("tight") is not None or ramps[i] or max(abs(v) for v in tuple(mot.get("a") or (0, 0)) + tuple(mot.get("e") or (0, 0))) >= 0.04:
        rev = False                                      # rückwärts würde die Bewegungsrichtung umdrehen
    edge = {}
    if trans[i]:
        edge["in"] = (trans[i][0], trans[i][2], trans[i][3])
    if i + 1 < n and trans[i + 1]:
        edge["out"] = (trans[i + 1][0], trans[i + 1][1], trans[i + 1][3])
    at = [round(p["start"], 2), round(max(L * p["speed"], 0.5), 2)]
    if (p.get("subj") or {}).get("at") != at:            # v2.15: Motiv suchen (steht danach im Rezept)
        p["subj"] = dict(subject_track(p["path"], p["start"], at[1], p["c"].get("crop")) or {"pts": [], "conf": 0}, at=at)
    # v2.56: Schwarzweiß, Spiegeln, Negativ, Farbdurchlauf je Einstellung nur noch bei „Hart“ (Salven + Chaos). „Normal“ streute sie auf fast
    # jede zweite kurze Einstellung – das wirkte zufällig.
    wild = chaos if chaos in (True, "on") and not p.get("hook") else 0
    vf = seg_filter(W, H, L, p["speed"], p["c"].get("mixlook", "dream") if look == "mix" else look, wild, rnd, rev,
                    p["c"].get("crop"), (p.get("hookcam") or True) if p.get("hook") else False, edge, grades[i], ramps[i], pans[i],
                    subj=p.get("subj") or {}, tight=bool(p.get("tight")))
    return ["-ss", "%.2f" % p["start"], "-t", "%.2f" % (max(p["need"], ramp_need(L, p["speed"], ramps[i])) + 0.3), "-i", p["path"],
            "-frames:v", str(int(round(L * 30))), "-vf", vf, "-an", "-r", "30",
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p"]


def tausch_gruppen(picks):
    """Was für dich EINE Einstellung ist: ein Clip läuft durch, auch wenn dazwischen enger geschnitten wird (Ranschnitt)."""
    g = []
    for i, p in enumerate(picks):
        if p.get("punch") and g:
            g[-1][1] = i + 1
        else:
            g.append([i, i + 1])
    return g


def _tausch_rez(name):
    rec = load_json(recipe_path(name if os.path.isfile(recipe_path(name)) else rec_name(name)), None)
    if not rec or (rec.get("o") or {}).get("mode") == "eins" or not plan_holen(rec.get("plan"), len(rec.get("picks") or [])):
        return None
    if not all(os.path.isfile(s_["path"]) for s_ in rec["sources"]):
        return None
    return rec


def tausch_weg(rec, g):
    """Wie viel vom Clip Gruppe g am Stück braucht: Versatz je Einstellung + Gesamtlänge in Clip-Zeit."""
    ramps, o, off = rec["plan"]["ramps"], 0.0, []
    for i in range(*g):
        p = rec["picks"][i]
        off.append(o)
        o += ramp_need(p["L"], p["speed"], ramps[i])
    return off, o


def tausch_setzen(rec, k, c, start):
    """Gruppe k zeigt jetzt Clip c ab start – Länge, Tempo, Übergänge und Effekte bleiben. Ändert rec["picks"], gibt die Nummern zurück."""
    g = tausch_gruppen(rec["picks"])[k]
    off, weg = tausch_weg(rec, g)
    s_ = rec["sources"][c]
    dur = float(s_.get("dur") or 0)
    if weg > dur + 0.05:
        raise UserError("Der Clip ist dafür zu kurz.")
    start = max(0.0, min(float(start), dur - weg))
    for i, d in zip(range(*g), off):
        p = {q: v for q, v in rec["picks"][i].items() if q not in ("mot", "cstat", "subj", "pin0", "zoom", "wished", "alt")}
        p.update(c=c, path=s_["path"], start=round(start + d, 3))
        p["need"] = round(min(p["L"] * p["speed"] + 0.3, max(0.1, dur - p["start"])), 3)
        rec["picks"][i] = p
    return list(range(*g))


def tausch_farben(rec, idx):
    """Farbabgleich nur für die neuen Einstellungen (gegen dieselben Nachbarn wie vorher) – die anderen behalten ihren."""
    if not rec["o"].get("match", True) or len(rec["picks"]) < 2:
        return
    for i in idx:
        p = rec["picks"][i]
        p["cstat"] = color_stats(p["path"], p["start"], p["need"], rec["sources"][p["c"]].get("crop"))
    neu, _ = match_grades(rec["picks"])
    for i in idx:
        rec["plan"]["grades"][i] = neu[i]


def klein_bild(p, t, vor="", b=200):
    """Ein kleines Standbild als data-URL ("" wenn es nicht geht)."""
    r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0, t), "-i", p, "-frames:v", "1", "-vf", vor + "scale=%d:-2" % b, "-q:v", "5",
                        "-f", "image2pipe", "-c:v", "mjpeg", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    return "data:image/jpeg;base64," + base64.b64encode(r.stdout).decode() if r.stdout else ""


def tausch_liste(name):
    """Die Einstellungen eines Videos für die Leiste darunter: Zeit, Begriff, kleines Bild."""
    rec = _tausch_rez(name)
    if not rec:
        return {"shots": []}
    out, t = [], 0.0
    P = rec["picks"]
    v = bild_ohne_text(os.path.join(OUT, name))
    for k, g in enumerate(tausch_gruppen(P)):
        L = sum(P[i]["L"] for i in range(*g))
        s_ = rec["sources"][P[g[0]]["c"]]
        out.append({"k": k, "a": round(t, 3), "b": round(t + L, 3), "term": s_.get("term") or "", "c": P[g[0]]["c"], "start": P[g[0]]["start"],
                    "weg": round(tausch_weg(rec, g)[1], 3), "keep": bool(P[g[0]].get("keep")), "dur": round(float(s_.get("dur") or 0), 2)})
        t += L
    if v:
        with ThreadPoolExecutor(4) as ex:
            for x, im in zip(out, ex.map(lambda x: klein_bild(v, (x["a"] + x["b"]) / 2), out)):
                x["img"] = im
    return {"shots": out, "ratio": rec["W"] / float(rec["H"]), "clips": len({s_["path"] for s_ in rec["sources"]})}


def tausch_ideen(name, k, n=4):
    """Bis zu n gleich lange Stellen für Einstellung k: zuerst andere Clips, viel Bewegung, nichts doppelt, kein harter Schnitt im Material."""
    rec = _tausch_rez(name)
    if not rec:
        return {"error": "Zu diesem Video fehlen die Bau-Infos."}
    P, G = rec["picks"], tausch_gruppen(rec["picks"])
    if not 0 <= k < len(G):
        return {"error": "Einstellung nicht gefunden."}
    g = G[k]
    _, weg = tausch_weg(rec, g)
    ramps = rec["plan"]["ramps"]
    used = {}
    for i, p in enumerate(P):
        if not g[0] <= i < g[1]:
            used.setdefault(p["path"], []).append((p["start"], p["start"] + ramp_need(p["L"], p["speed"], ramps[i])))
    jetzt = (P[g[0]]["path"], P[g[0]]["start"])
    neben = {P[i]["path"] for i in (g[0] - 1, g[1]) if 0 <= i < len(P)}
    je = []
    seen = set()
    for c, s_ in enumerate(rec["sources"]):
        dur = float(s_.get("dur") or 0)
        if s_["path"] in seen or weg > dur + 0.02:
            continue
        seen.add(s_["path"])
        act = s_.get("act")
        top = (sorted(act)[int(len(act) * 0.75)] or 1.0) if act else 1.0
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.0
        st = max(0.25, (dur - weg - lead) / 400.0)
        got, x = [], lead
        while x <= dur - weg + 1e-6:
            if not any(x < b + 0.2 and a < x + weg + 0.2 for a, b in used.get(s_["path"], ())) \
                    and not (s_["path"] == jetzt[0] and abs(x - jetzt[1]) < weg * 0.7 + 0.3) and not crosses_cut(s_, x, weg):
                got.append((min(1.3, window_activity(act, x, weg) / top), round(x, 2)))
            x += st
        got.sort(reverse=True)
        best = []
        for w_, x in got:                                # mehrere je Clip nur, wenn sie wirklich etwas anderes zeigen
            if all(abs(x - y) > weg + 0.5 for _, y in best):
                best.append((w_, x))
            if len(best) >= n:
                break
        # gleicher Clip wie direkt daneben = Sprung im selben Clip → nur, wenn sonst zu wenig da ist
        je.append((s_["path"] in neben, s_["path"] == jetzt[0], -(best[0][0] if best else 0), c, best))
    je.sort(key=lambda q: q[:3])
    out = [{"c": c, "start": x, "alt": 1} for c, x in (P[g[0]].get("alt") or [])[-2:]]
    for r in range(n):
        for nb, _, _, c, best in je:
            if r < len(best) and len(out) < n and (not nb or len(je) < 3 or r > 0):
                out.append({"c": c, "start": best[r][1]})
    for nb, _, _, c, best in je:                         # zu wenig: dann auch den Nachbar-Clip
        if best and len(out) < n and not any(q["c"] == c and q["start"] == best[0][1] for q in out):
            out.append({"c": c, "start": best[0][1]})
    def dazu(q):
        s_ = rec["sources"][q["c"]]
        q.update(term=s_.get("term") or "", dur=round(float(s_.get("dur") or 0), 2),
                 img=klein_bild(s_["path"], q["start"] + weg / 2, s_["crop"] + "," if s_.get("crop") else ""))
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(dazu, out))
    return {"ideen": out, "weg": round(weg, 3)}


def tausch_stueck(name, k, c, start):
    """Vorschlag k fertig gerechnet – genau das Stück, das beim Nehmen ins Video kommt."""
    rec = _tausch_rez(name)
    if not rec:
        raise UserError("Zu diesem Video fehlen die Bau-Infos.")
    idx = tausch_setzen(rec, int(k), int(c), start)
    tausch_farben(rec, idx)
    P = [dict(p, c=rec["sources"][p["c"]]) for p in rec["picks"]]
    plan = plan_holen(rec["plan"], len(P))
    segs = [stueck(stueck_args(P[i], i, len(P), rec["W"], rec["H"], rec["look"], rec["chaos"], rec["seed"], plan)) for i in idx]
    if len(segs) == 1:
        out = segs[0]
    else:
        out = os.path.join(STUECKE, "g_%s.mp4" % hashlib.sha1("|".join(segs).encode()).hexdigest()[:18])
        if not os.path.isfile(out):
            lst = out[:-4] + ".txt"
            with open(lst, "w", encoding="utf-8") as f:
                f.writelines("file '%s'\n" % s.replace("'", "'\\''") for s in segs)
            run_ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out[:-4] + ".neu.mp4"])
            os.replace(out[:-4] + ".neu.mp4", out)
            os.remove(lst)
    return {"vid": "/stueck/" + os.path.basename(out), "start": rec["picks"][idx[0]]["start"]}


def tausch_streifen(name, c):
    """Zwölf Bilder über den ganzen Clip – zum Verschieben des Inhalts. c = -1: über das fertige Video, für die Leiste ohne Einstellungen."""
    if c == -1:
        f = video_path(name)
        pr = media_probe(f) if f else None
        return film_streifen(f, pr[2], "", int(os.path.getmtime(f))) if pr else None
    rec = load_json(recipe_path(name if os.path.isfile(recipe_path(name)) else rec_name(name)), None)
    if not rec or not 0 <= c < len(rec["sources"]):
        return None
    s_ = rec["sources"][c]
    return film_streifen(s_["path"], float(s_.get("dur") or 0), s_.get("crop"))


def film_streifen(path, dur, crop, stand=""):
    out = os.path.join(TMP, "ts_%s.jpg" % hashlib.sha1(("%s|%.2f|%s%s" % (path, dur, crop, stand)).encode()).hexdigest()[:14])
    if not os.path.isfile(out):
        crop = crop + "," if crop else ""
        teile = [out[:-4] + "_%d.jpg" % i for i in range(12)]

        def eins(i):
            run_ff(["-ss", "%.2f" % (dur * (i + 0.5) / 12), "-i", path, "-frames:v", "1", "-vf",
                    crop + "scale=160:90:force_original_aspect_ratio=increase,crop=160:90", "-q:v", "4", teile[i]])
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(eins, range(12)))
        run_ff(sum((["-i", t] for t in teile), []) + ["-filter_complex", "hstack=inputs=12", "-frames:v", "1", "-q:v", "4", out])
        for t in teile:
            os.remove(t)
    return os.path.basename(out)


def tausch_bild(name, c, t):
    rec = _tausch_rez(name)
    if not rec or not 0 <= c < len(rec["sources"]):
        return {"img": ""}
    s_ = rec["sources"][c]
    return {"img": klein_bild(s_["path"], t, s_["crop"] + "," if s_.get("crop") else "", 480)}


def tausch_anwenden(rec, liste):
    """Alle gewünschten Tausche ins Rezept schreiben; die vorige Stelle bleibt als Vorschlag gemerkt."""
    neu = []
    for t in liste[:40]:
        g = tausch_gruppen(rec["picks"])[int(t["k"])]
        p = rec["picks"][g[0]]
        war = [q for q in (p.get("alt") or []) + [[p["c"], round(p["start"], 2)]] if q != [int(t["c"]), round(float(t["start"]), 2)]][-3:]
        neu += tausch_setzen(rec, int(t["k"]), int(t["c"]), t["start"])
        rec["picks"][g[0]]["alt"] = war
    tausch_farben(rec, neu)
    rec["getauscht"] = int(rec.get("getauscht") or 0) + len(liste)
    return neu
