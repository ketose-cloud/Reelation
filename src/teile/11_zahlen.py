# ---------------------------------------------------------------- Echte Zahlen (v2.3)
# Was wirklich zählt, ist nicht was dir gefällt, sondern was beim Publikum zieht. Für jedes gesendete Video
# kannst du Aufrufe, Likes, Kommentare, Geteilt und Gespeichert eintragen (auch später nachtragen). Jedes Video
# bekommt eine Leistung relativ zu DEINEM Mittel (log-Verhältnis – ein Ausreißer zählt nicht 100×), die als
# Lernsignal auf Look, Schnitt, Anfang, Kamera … wirkt. Ändern sich die Zahlen, wird nur die Differenz gelernt.
STATS = os.path.join(HOME, "stats.json")
STAT_KEYS = ("views", "likes", "comments", "shares", "saves")
_SLOCK = threading.Lock()


def stats_load():
    st = load_json(STATS, {})
    st.setdefault("videos", {})
    if not st.get("backfilled"):                 # gesendete Videos aus der Zeit vor v2.3 nachtragen
        for e in read_events():
            if e.get("type") == "export" and e.get("video"):
                st["videos"].setdefault(os.path.basename(str(e["video"])), {"sent": e.get("t")})
        st["backfilled"] = True
        save_json(STATS, st)
    return st


def stats_sent(name):
    with _SLOCK:
        st = stats_load()
        st["videos"].setdefault(name, {})["sent"] = time.strftime("%Y-%m-%d %H:%M:%S")
        save_json(STATS, st)


def video_features(rec):
    """Merkmale eines Videos aus seinem Rezept – daran wird gemessen, was bei deinem Publikum zieht."""
    o = rec.get("o") or {}
    picks = rec.get("picks") or []
    h = next((p for p in picks if p.get("hookat")), None)
    total = sum(float(p.get("L") or 0) for p in picks)
    cap = o.get("capstyle") or {}
    fx = rec.get("fx") or {}
    f = {"Look": LOOK_NAMES.get(rec.get("look"), rec.get("look")), "Schnitt": CUT_NAMES.get(rec.get("cut"), rec.get("cut")),
         "Tempo": STYLES.get(rec.get("style"), rec.get("style") or "").split(" (")[0],
         "Länge": "unter 15 s" if total < 15 else "15–25 s" if total < 25 else "25–40 s" if total < 40 else "über 40 s",
         "Schnitte": "%s pro Sekunde" % ("unter 0,5" if len(picks) / max(1.0, total) < 0.5 else "0,5–1" if len(picks) / max(1.0, total) < 1 else "über 1")}
    if h:
        f["Anfang"] = INTROS.get(h.get("intro"), (h.get("intro"),))[0]
        f["Hook-Kamera"] = HOOK_CAMS.get(h.get("hookcam"), (h.get("hookcam"),))[0]
    if cap:
        f["Schrift"] = FONTS.get(cap.get("font"), (cap.get("font"),))[0]
        f["Textfarbe"] = cap.get("color")
    if fx:
        f["Tempo-Rampe"] = "ja" if fx.get("ramps") else "nein"
        f["Übergänge"] = "keine" if not fx.get("trans") else "1–2" if fx["trans"] <= 2 else "3+"
    return {k: str(v) for k, v in f.items() if v not in (None, "")}


def perf_factor(feature, value, table=None):
    """Gewicht für die Planung: was bei deinem Publikum besser lief, kommt öfter (×0,7 … ×1,45)."""
    try:
        m, n = (table if table is not None else perf_table()).get(feature, {}).get(value, (0.0, 0))
    except Exception:
        return 1.0
    return max(0.7, min(1.45, math.exp(0.35 * m))) if n else 1.0


def stats_apply():
    """Lernsignal aus den Zahlen: Gewicht = Leistung × 1,2 (gerundet, also höchstens ±3 – so stark wie „gesendet“).
    Nur die Änderung wird gelernt."""
    with _SLOCK:
        st = stats_load()
        sc = perf_scores(st)
        for n, v in st["videos"].items():
            w = int(round(sc.get(n, 0.0) * 1.2))
            d = w - int(v.get("applied") or 0)
            if d:
                learn_video(n, d, "echte Zahlen")
                v["applied"] = w
        save_json(STATS, st)
    return sc


def parse_count(x):
    """„12.345“, „12,3k“, „1,2 Mio“, „4500“ → Zahl. Leer → 0, Unsinn → None."""
    t = str(x if x is not None else "").strip().lower().replace(" ", "").replace("\u00a0", "")
    if not t:
        return 0
    m = re.match(r"^(\d+(?:[.,]\d+)*)(k|tsd\.?|t|m|mio\.?)?$", t)
    if not m:
        return None
    num, suf = m.group(1), m.group(2) or ""
    if suf:
        num = num.replace(".", "").replace(",", ".") if num.count(",") == 1 else num.replace(",", "")
        try:
            return int(round(float(num) * (1000 if suf[0] in "kt" else 1000000)))
        except ValueError:
            return None
    return int(num.replace(".", "").replace(",", ""))


def stats_view():
    """Für die Statistik-Seite: Videos (neueste zuerst) mit Zahlen je Plattform, Kurve, Schnitten, Verlauf + Auswertung."""
    st = stats_load()
    sc = perf_scores(st)
    rows = []
    for n, v in st["videos"].items():
        rec = load_json(recipe_path(rec_name(n)), None) or {}
        fp = load_json(fp_path(n), None) or {}
        plats = {}
        for plat, p in plat_latest(v).items():
            plats[plat] = {"m": p["m"], "t": p.get("t"), "ret": p.get("ret"), "hold": hold3(p, fp.get("dur") or 0),
                           "story": ret_story(fp, p.get("ret")) if fp and p.get("ret") else None}
        stem = n[:-4]
        rows.append(dict({k: v.get(k) for k in STAT_KEYS + ("platform", "sent")}, file=n,
                         score=round(sc[n], 2) if n in sc else None, plats=plats,
                         hist=[{"t": s_["t"], "plat": s_["plat"], "views": s_["m"].get("views")} for s_ in v.get("snaps") or []
                               if s_["m"].get("views") is not None],
                         thumb=("/stat/thumb/%s.jpg" % urllib.parse.quote(stem)) if os.path.isfile(os.path.join(stat_dir("thumbs"), stem + ".jpg")) else "",
                         dur=fp.get("dur"), cuts=fp.get("cuts") or [], caps=fp.get("caps") or [], hook=fp.get("hook"), fp=bool(fp),
                         label="%s · %s" % (LOOK_NAMES.get(rec.get("look"), rec.get("look") or "?"), CUT_NAMES.get(rec.get("cut"), rec.get("cut") or "?"))))
    rows.sort(key=lambda r: str(r.get("sent") or ""), reverse=True)
    return {"videos": rows[:80], "md": "\n".join(stats_md()[1:]), "inbox": inbox_dir_name()}


def stats_md():
    """Abschnitt „Was bei deinem Publikum zieht“ für 🧠, die Statistik-Seite und den Bericht."""
    st = stats_load()
    sc = perf_scores(st)
    rows = perf_rows(st)
    have = sorted(set(r["file"] for r in rows))
    if not have:
        return []
    md = ["", "## Echte Zahlen (%d Videos, %s)" % (len(have), ", ".join("%s %d×" % (SHOT_PLATS.get(p, p), sum(1 for r in rows if r["plat"] == p))
                                                                    for p in sorted(set(r["plat"] for r in rows))))]
    holds = [r["hold"] for r in rows if r["hold"] is not None]
    if holds:
        md.append("- Erste 3 Sekunden: im Mittel bleiben **%.0f %%** dran (bestes Video %.0f %%, schwächstes %.0f %%)"
                  % (100 * sum(holds) / len(holds), 100 * max(holds), 100 * min(holds)))
    drops = []
    for n in have:
        fp = load_json(fp_path(n), None)
        for plat, p in plat_latest(st["videos"][n]).items():
            stry = ret_story(fp, p.get("ret")) if fp and p.get("ret") else None
            if stry:
                drops.append((stry["drop"]["at"], stry["drop"]["pct"], n, plat, stry["drop"]["what"]))
    if drops:
        early = sum(1 for d in drops if d[0] < 2.0)
        md.append("- Größter Absprung: bei %d von %d Kurven in den ersten 2 Sekunden – der Anfang entscheidet" % (early, len(drops))
                  if early * 2 >= len(drops) else "- Größter Absprung liegt meist später (Ø bei %s s)" % dez(sum(d[0] for d in drops) / len(drops)))
        for at, pct, n, plat, what in sorted(drops, key=lambda d: -d[1])[:3]:
            md.append("  - %s (%s): −%.0f %% ab %s s%s" % (n, SHOT_PLATS.get(plat, plat), pct, dez(at), (" – " + ", ".join(what)) if what else ""))
    if len(have) < 2:
        return md + ["- Ab 2 Videos mit Zahlen vergleiche ich – lad noch Screenshots von einem zweiten rein."]
    best = sorted(sc.items(), key=lambda kv: -kv[1])
    if best:
        md.append("- Bestes Video: %s (Leistung %+.1f)" % best[0])
        if len(best) > 2:
            md.append("- Schwächstes: %s (Leistung %+.1f)" % best[-1])
    for feat, d in perf_table(st).items():
        rws = sorted(((m, n, val) for val, (m, n) in d.items()), reverse=True)
        if len(rws) >= 2:
            md.append("- %s: " % feat + ", ".join("%s %+.1f (%d×)" % (val, m, n) for m, n, val in rws))
    ht = hold_table(st)
    lines = []
    for feat in ("Anfang", "Text ab Start", "Erstes Bild", "Erster Schnitt", "Hook-Kamera", "Look", "Schnitt"):
        d = ht.get(feat) or {}
        rws = sorted(((h, n, val) for val, (h, n) in d.items()), reverse=True)
        if len(rws) >= 2:
            lines.append("  - %s: " % feat + ", ".join("%s %.0f %% (%d×)" % (val, 100 * h, n) for h, n, val in rws))
    if lines:
        md += ["- Was die ersten 3 Sekunden hält (Anteil, der dranbleibt):"] + lines
    return md
