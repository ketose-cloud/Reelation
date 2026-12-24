# ---------------------------------------------------------------- Auswertung: was ich über dich gelernt habe
def read_events(limit=200000):
    out = []
    try:
        with open(EVENTS, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    except OSError:
        pass
    return out[-limit:]


def _rate(d):
    sh, se = d
    return (se + 0.5) / (sh + 2.0)


def build_insights():
    """Liest alles mit, was du getan hast (events.jsonl, prefs.json, Rezepte) und zieht Schlüsse daraus.
    Ergebnis: Markdown für die Oberfläche und ~/ReelGenerator/insights.md (für Claude lesbar)."""
    from collections import Counter, defaultdict
    ev = read_events()
    P = load_json(PREFS, {})
    T = Counter(e.get("type") for e in ev)
    ui = [e for e in ev if e.get("type") == "ui"]
    days = sorted({str(e.get("t", ""))[:10] for e in ev if e.get("t")})
    md, concl = [], []
    built = max(T["generate"], sum(1 for line in tail_log(200000) if "=== NEUES VIDEO ===" in line))
    sent = [e.get("video") for e in ev if e.get("type") == "export"]
    ups = [e for e in ev if e.get("type") == "rating" and e.get("value") == "up"]
    downs = [e for e in ev if e.get("type") == "rating" and e.get("value") == "down"]
    md += ["# Was ich über dich gelernt habe", "",
           "_Stand %s · %d Aktionen an %d Tagen (%s bis %s)_" % (time.strftime("%d.%m.%Y %H:%M"), len(ev), len(days),
                                                                days[0] if days else "–", days[-1] if days else "–"), "",
           "## Überblick",
           "- Videos gebaut: **%d** · gesendet: **%d** · 👍 %d · 👎 %d" % (built, len(sent), len(ups), len(downs)),
           "- Clips angesehen: %d · ausgewählt: %d · „neue Clips“ verlangt: %d" % (T["open"], T["select"], T["refresh"]),
           "- Neu gerendert (Look/Schnitt getauscht): %d · Texte erkannt: %d · Text geändert: %d" % (T["relook"], T["transcribed"], T["recaption"] + T["finish"])]
    try:
        lyr = [load_json(os.path.join(LYRICS_DIR, f), {}) for f in os.listdir(LYRICS_DIR) if f.endswith(".json")]
    except OSError:
        lyr = []
    if lyr:
        md.append("- 📚 Song-Gedächtnis: %d Songs, %d Textzeilen gespeichert (%s)" % (
            len(lyr), sum(len(d.get("lines") or []) for d in lyr),
            ", ".join("%s: %d Zeilen" % (os.path.splitext(d.get("name") or "?")[0], len(d.get("lines") or [])) for d in lyr[:6])))
    if built:
        r = len(sent) / float(built)
        concl.append("Du sendest %.0f %% deiner gebauten Videos weiter%s." % (100 * r, " – die Trefferquote ist hoch" if r >= 0.5 else
                                                                            " – die meisten Versuche verwirfst du, ich sollte gezielter vorschlagen"))
    # ---- Gewinner: was du sendest / gut bewertest
    win, lose = Counter(), Counter()
    win_cut, win_fmt = Counter(), Counter()
    for v in sent:
        rec = load_json(recipe_path(rec_name(os.path.basename(str(v)))), None) if v else None
        if rec:
            win[LOOK_NAMES.get(rec.get("look"), rec.get("look"))] += 1
            win_cut[CUT_NAMES.get(rec.get("cut"), rec.get("cut"))] += 1
            win_fmt["%sx%s" % (rec.get("W"), rec.get("H"))] += 1
    replaced = Counter(LOOK_NAMES.get(e.get("from_look"), e.get("from_look")) for e in ev if e.get("type") == "relook" and e.get("from_look"))
    chosen = Counter(LOOK_NAMES.get(e.get("look"), e.get("look")) for e in ev if e.get("type") == "relook" and e.get("look"))
    for e in downs:
        rec = load_json(recipe_path(rec_name(os.path.basename(str(e.get("file") or "")))), None)
        if rec:
            lose[LOOK_NAMES.get(rec.get("look"), rec.get("look"))] += 1
    md += ["", "## Looks & Schnitt"]
    if win:
        md.append("- Gesendet mit Look: " + ", ".join("%s (%d×)" % x for x in win.most_common()))
        md.append("- Gesendet mit Schnitt: " + ", ".join("%s (%d×)" % x for x in win_cut.most_common()))
        md.append("- Formate der gesendeten Videos: " + ", ".join("%s (%d×)" % x for x in win_fmt.most_common()))
        concl.append("Dein Gewinner-Look ist **%s** (%d× gesendet)." % win.most_common(1)[0])
    if chosen:
        md.append("- Beim Neu-Rendern gewählt: " + ", ".join("%s (%d×)" % x for x in chosen.most_common()))
    if replaced:
        md.append("- Weg-gerendert (gefiel nicht): " + ", ".join("%s (%d×)" % x for x in replaced.most_common()))
        lk, n = replaced.most_common(1)[0]
        if n >= 2:
            concl.append("Den Look **%s** ersetzt du oft (%d×) – ich schlage ihn seltener vor." % (lk, n))
    if lose:
        md.append("- 👎 bei Look: " + ", ".join("%s (%d×)" % x for x in lose.most_common()))
    vl = P.get("v_look") or {}
    if vl:
        md.append("- Gelernte Look-Vorliebe (Wahl-Quote): " + ", ".join("%s %.0f %%" % (LOOK_NAMES.get(k, k), 100 * _rate(v))
                                                                      for k, v in sorted(vl.items(), key=lambda kv: -_rate(kv[1]))))
    # ---- Clips & Quellen
    md += ["", "## Clips & Suche"]
    for dim, title in (("src", "Quelle"), ("dur", "Cliplänge"), ("aspect", "Ausrichtung")):
        d = {k: v for k, v in (P.get(dim) or {}).items() if v[0] >= 5}
        if not d:
            continue
        nice = {"Internet": "Internet Archive", "Wikimedia": "Wikimedia Commons", "hoch": "Hochformat", "quer": "Querformat"}
        rates = sorted(((nice.get(k, k), _rate(v), v) for k, v in d.items()), key=lambda x: -x[1])
        md.append("- %s – Wahl-Quote: %s" % (title, ", ".join("%s %.0f %% (%d/%d)" % (k, 100 * r, v[1], v[0]) for k, r, v in rates)))
        if len(rates) >= 2 and rates[-1][1] > 0 and rates[0][1] / rates[-1][1] >= 1.8:
            concl.append("Bei der %s nimmst du **%s** deutlich lieber als %s (%.1f× so oft)." % (title, rates[0][0], rates[-1][0], rates[0][1] / rates[-1][1]))
    terms, sel_terms, refresh_terms = Counter(), Counter(), Counter()
    for e in ev:
        if e.get("type") == "shown" and e.get("term"):
            terms[e["term"].lower()] += 1
        elif e.get("type") == "select":
            sel_terms[str((e.get("clip") or {}).get("term") or "").lower()] += 1
        elif e.get("type") == "refresh" and e.get("term"):
            refresh_terms[e["term"].lower()] += 1
    if terms:
        md.append("- Häufigste Suchbegriffe: " + ", ".join("„%s“ (%d)" % x for x in terms.most_common(15)))
    if sel_terms:
        md.append("- Begriffe, aus denen du am meisten auswählst: " + ", ".join("„%s“ (%d)" % x for x in sel_terms.most_common(10) if x[0]))
    bad = [(t, n) for t, n in refresh_terms.most_common(8) if n >= 3]
    if bad:
        md.append("- Hier verlangst du oft neue Clips (wenig Passendes): " + ", ".join("„%s“ (%d×)" % x for x in bad))
        concl.append("Bei „%s“ findest du selten Passendes (%d× neue Clips verlangt) – verwandte Begriffe oder andere Quellen probieren." % bad[0])
    # ---- Song & Takt
    songs = [e for e in ev if e.get("type") == "song"]
    ai = [e for e in ev if e.get("type") == "beats_ai"]
    regions = [e for e in ev if e.get("type") == "song_region"]
    if songs or ai:
        md += ["", "## Song & Takt", "- Songs geladen: %d · KI-Takt erkannt: %d" % (len(songs), len(ai))]
        bpms = [float(e.get("bpm")) for e in ai if e.get("bpm")]
        if bpms:
            md.append("- Tempo deiner Songs (KI): " + ", ".join("%.0f" % b for b in bpms[-10:]) + " BPM")
        if regions:
            lens = sorted(float(e.get("end", 0)) - float(e.get("start", 0)) for e in regions)
            md.append("- Typische Ausschnittlänge: %.1f s (Median aus %d Einstellungen)" % (lens[len(lens) // 2], len(lens)))
    # ---- Bedienung
    if ui:
        clicks = Counter(str(e.get("el")) for e in ui if e.get("k") == "click")
        sets, txedits = defaultdict(Counter), []
        for e in ui:
            if e.get("k") == "set":
                el = str(e.get("el"))
                if el.startswith(("Textzeile", "Zeile geteilt", "Zeilen verbunden", "Zeile gelöscht")):
                    txedits.append((el.split(" ")[0] if el.startswith("Textzeile") else el, str(e.get("v"))))
                else:
                    sets[el][json.dumps(e.get("v"), ensure_ascii=False)[:120]] += 1
        tabt = Counter()
        prev = None
        for e in ui:
            ts = e.get("ts")
            if isinstance(ts, (int, float)) and prev and isinstance(prev.get("ts"), (int, float)) and prev.get("sid") == e.get("sid"):
                gap = (ts - prev["ts"]) / 1000.0
                if 0 < gap < 120 and prev.get("k") != "hide":
                    tabt[str(prev.get("tab") or "-")] += gap
            prev = e
        watch = defaultdict(float)
        start = {}
        for e in ui:
            if e.get("k") == "play":
                start[e.get("v")] = e.get("at") or 0
            elif e.get("k") in ("pause", "ended") and e.get("v") in start:
                watch[e.get("v")] += max(0.0, float(e.get("at") or 0) - float(start.pop(e.get("v")) or 0))
        md += ["", "## Bedienung", "- Sitzungen im Browser: %d · erfasste Aktionen: %d" % (len({e.get("sid") for e in ui}), len(ui))]
        if tabt:
            md.append("- Zeit pro Schritt: " + ", ".join("%s %d min" % (k, round(v / 60)) for k, v in tabt.most_common()))
        if clicks:
            md.append("- Meistgeklickt: " + ", ".join("„%s“ (%d)" % x for x in clicks.most_common(12)))
        for el, c in sorted(sets.items(), key=lambda kv: -sum(kv[1].values()))[:10]:
            md.append("- Einstellung `%s`: " % el + ", ".join("%s (%d×)" % x for x in c.most_common(4)))
        if watch:
            top = sorted(watch.items(), key=lambda kv: -kv[1])[:6]
            md.append("- Am längsten angeschaut: " + ", ".join("%s (%d s)" % (k, v) for k, v in top))
        if txedits:
            kinds = Counter(k for k, _ in txedits)
            md += ["", "## Deine Text-Korrekturen", "- " + ", ".join("%s: %d×" % kv for kv in kinds.most_common())]
            md += ["- %s: „%s“" % (k, v[:140]) for k, v in txedits[-15:]]
            if kinds.get("Zeile geteilt", 0) + kinds.get("Zeilen verbunden", 0) >= 3:
                concl.append("Du teilst/verbindest Textzeilen oft von Hand – daraus lerne ich, welche Wörter bei dir zusammenbleiben.")
        errs = [e for e in ui if e.get("k") == "jserr"]
        if errs:
            md.append("- ⚠️ Fehler in der Oberfläche: %d (zuletzt: %s)" % (len(errs), errs[-1].get("msg")))
    # ---- Deine Worte
    words, verdict = [], {}
    for e in ev:
        if e.get("type") != "rating":
            continue
        if e.get("value") in ("up", "down"):
            verdict[e.get("file")] = e["value"]
        if e.get("comment"):
            v = e.get("value") if e.get("value") in ("up", "down") else verdict.get(e.get("file"))
            words.append((e.get("t"), {"up": "👍", "down": "👎"}.get(v, "💬"), e.get("comment"), e.get("file") or ""))
    if words:
        md += ["", "## Was du gesagt hast"] + ["- %s %s „%s“ _(%s)_" % w for w in words[-25:]]
    errs = [line for line in tail_log(3000) if "ERGEBNIS: " in line and "Fertig" not in line]
    if errs:
        md += ["", "## Zuletzt schiefgegangen"] + ["- " + line.strip()[:200] for line in errs[-5:]]
    try:
        smd = stats_md()
    except Exception as e:
        smd = ["", "## Echte Zahlen", "- Auswertung ging nicht: %r" % e]
    if smd:
        md += smd
        tops = []
        for line in smd:
            m = re.match(r"^- ([^:]+): (.+?) ([+-]\d+\.\d) \((\d+)×\)", line)
            if m and float(m.group(3)) >= 0.2 and int(m.group(4)) >= 2:
                tops.append("%s **%s**" % (m.group(1), m.group(2)))
        if tops:
            concl.append("Bei deinem Publikum zieht laut deinen Zahlen: " + ", ".join(tops[:4]) + " – davon plane ich jetzt mehr ein.")
    if not concl:
        concl.append("Noch zu wenig Daten für Schlüsse – nach ein paar gesendeten oder bewerteten Videos wird es konkreter.")
    md[4:4] = ["## Schlüsse", ""] + ["- " + c for c in concl] + [""]
    text = "\n".join(md) + "\n"
    try:
        with open(os.path.join(HOME, "insights.md"), "w", encoding="utf-8") as f:
            f.write(text)
    except OSError:
        pass
    return {"md": text, "conclusions": concl}


def tail_log(n):
    try:
        with open(LOGFILE, encoding="utf-8", errors="replace") as f:
            return f.readlines()[-n:]
    except OSError:
        return []


def write_claude_report():
    """Eine Datei mit allem, was Claude braucht, um dich zu verstehen: Auswertung + letzte Aktionen + Einstellungen."""
    ins = build_insights()
    cfg = load_json(CFG, {})
    d = os.path.join(HOME, "berichte")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "claude-bericht-%s.md" % time.strftime("%Y%m%d-%H%M"))
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Reelation v%s – Bericht für Claude\n\n" % VERSION)
        f.write("> Nur lokal erzeugt. Enthält keine API-Schlüssel.\n\n")
        f.write(ins["md"] + "\n## Letzte Einstellungen\n```json\n%s\n```\n" % json.dumps(cfg.get("last") or {}, ensure_ascii=False, indent=1))
        f.write("\n## Gelernte Gewichte (prefs.json, ohne Clip-IDs)\n```json\n%s\n```\n" % json.dumps(
            {k: v for k, v in load_json(PREFS, {}).items() if k != "id"}, ensure_ascii=False, indent=1))
        f.write(shots_md())
        f.write(motor_md())
        f.write("\n## Letzte 1500 Log-Zeilen\n```\n%s```\n" % "".join(tail_log(1500)))
    logline("BERICHT FÜR CLAUDE: %s" % path)
    return path
