def build(job):
    o, cfg = job.opts, load_json(CFG, {})
    if o.get("fertig"):
        return build_fertig(job)
    if os.environ.get("REELGEN_NO_CLIP") != "1":
        clip_start(job.say)
        msg = {"ready": "Bild-KI aktiv: Texttafeln, Abspann und Logos werden gemieden, der Hook passt zum Begriff",
               "loading": "Bild-KI lädt noch im Hintergrund – dieses Video noch ohne"}.get(CLIP_STATE["state"])
        if msg:
            job.say(msg)
    terms = [t.strip() for t in re.split(r"[,\n;]+", o.get("terms", "")) if t.strip()][:12]
    fmt = o.get("format", "wide")
    W, H = FORMATS.get(fmt, FORMATS["wide"])[:2]
    total = None if str(o.get("length") or "auto") == "auto" else max(5.0, min(120.0, float(o.get("length"))))
    song = o.get("song") or None
    if song:
        song["path"] = os.path.join(SONGS, os.path.basename(str(song.get("id") or "")))
        if not os.path.isfile(song["path"]):
            raise UserError("Song-Datei nicht gefunden. Bitte den Song nochmal reinziehen.")
        song["start"] = max(0.0, float(song.get("start") or 0))
        song["end"] = float(song.get("end") or 0)
        total = max(3.0, min(180.0, song["end"] - song["start"]))
        job.say("Song-Ausschnitt: %.1f s ab %d:%04.1f" % (total, song["start"] // 60, song["start"] % 60))
    tempo = o.get("tempo") if o.get("tempo") in STYLES else "mid"
    try:
        drop = float(o.get("drop") or 0)
    except ValueError:
        drop = 0
    try:
        bpm = float(o.get("bpm") or 0)
    except ValueError:
        bpm = 0
    grid = beat_grid(song, total) if song else None
    if grid:
        if not bpm or abs(bpm - grid["bpm"]) <= 1.5 or o.get("bpm_auto", True):
            bpm = grid["bpm"]
        drop = snap_drop(drop, grid)
        job.say("Takt (KI): %.1f BPM, %d Schläge im Ausschnitt – Schnitte rasten auf die echten Beats ein" % (grid["bpm"], len(grid["beats"])))
    look = o.get("look", "vhs")
    rnd = random.Random()
    mode = o.get("mode")
    nsel = len([c for c in (o.get("selected") or []) if isinstance(c, dict)])
    if mode == "auto":
        # Anzahl der Clips entscheidet: 1 Clip = eine durchgehende Einstellung, ab 2 = Schnitte im Takt
        mode = "eins" if nsel == 1 else "multi"
        o["mode"] = mode
        tempo, fx = ("calm", "off") if mode == "eins" else CUTS.get(o.get("cut"), CUTS["normal"])
        # v2.17: neue Videos wählen den Look selbst nach dem Material („auto“); nur ein ausdrücklich gesetzter Look bleibt
        look = o.get("look") if o.get("lookFix") and o.get("look") in PICK_LOOKS else "auto"
        job.say("%s · Look: %s" % ("Eine Einstellung (1 Clip)" if mode == "eins" else "%d Clips, Schnitt: %s" % (nsel or (int(o["clips"]) if str(o.get("clips") or "").isdigit() else 5), CUT_NAMES.get(o.get("cut"), "Normal")),
                                    "wird nach deinem Material gewählt" if look == "auto" else LOOK_NAMES.get(look, look)))
    elif mode in MODES:
        look, tempo, fx = MODES[mode]
    else:
        fx = o.get("fx") or ("on" if o.get("chaos") else "off")
    chaos = {"on": "on", "light": "light"}.get(fx, 0)
    slowmo = bool(o.get("slowmo"))
    # Varianten: (Look, Schnitt-Stil, Chaos, Name)
    if o.get("variants"):
        variants = choose_variants(look, tempo, fx, rnd)
    elif fx == "both":
        variants = [(look, tempo, 0, "Normal"), (look, tempo, "on", "Chaos")]
    else:
        variants = [(look, tempo, chaos, "")]

    sel = [c for c in (o.get("selected") or []) if isinstance(c, dict) and c.get("var") and c.get("id")]
    if sel:
        for c in sel:
            c["dur"] = float(c.get("dur") or 0)
            c["var"] = [tuple(v) for v in c["var"]]
            c["id"] = re.sub(r"[^\w-]", "_", str(c["id"]))[:80]
        if mode == "eins" and len(sel) > 1:
            job.say("Eine Einstellung: nehme nur deinen ersten Clip (%s)" % sel[0].get("term", ""), 10)
            sel = sel[:1]
        job.say("%d ausgewählte Clips" % len(sel), 10)
        nsrc, inter = len(sel), sel
    else:
        if not terms:
            raise UserError("Bitte mindestens einen Suchbegriff eingeben.")
        pools = search_all(job, terms, o, cfg, W, H)
        active = [t for t in pools if pools[t]]
        if not active:
            raise UserError("Zu den Suchbegriffen wurde nichts gefunden. Probier englische Begriffe, "
                            "z. B. „purple sky“, „crows“, „city lights night“.")

        # 2) Wenige Quellclips auswählen (abwechselnd aus allen Suchbegriffen)
        nsrc = max(2, min(12, int(o.get("clips") or 5)))
        used = set(load_json(USED, []))
        order = active[:]
        rnd.shuffle(order)
        if clip_ready():                                 # Bild-KI: Vorschaubilder prüfen, bevor geladen wird
            clip_score_thumbs([c for t in order for c in pools[t][:24]], limit=96)
            cs_ = load_json(CLIP_SCORES, {})
            drop = 0
            for t in order:                              # Archiv-Vorschaubilder sind oft die Titelkarte → dort nur weich
                keep = [c for c in pools[t] if src_key(c) == "Internet" or clip_penalty((cs_.get(c["id"]) or [0, 0, 0])[2]) < 0.8]
                if len(keep) >= 3:
                    drop += len(pools[t]) - len(keep)
                    pools[t] = keep
            if drop:
                job.say("  Bild-KI: %d Treffer mit Text/Screenshot/Abspann im Vorschaubild aussortiert" % drop)
        for t in order:
            pools[t] = rank(pools[t])
            pools[t].sort(key=lambda c: c["id"] in used)
        iters = {t: iter([c for c in pools[t] if c["dur"] >= 3]) for t in order}
        inter, ids = [], set()
        while len(inter) < nsrc + 8 and iters:
            for t in list(iters):
                c = next(iters[t], None)
                if c is None:
                    del iters[t]
                elif c["id"] not in ids:
                    ids.add(c["id"])
                    inter.append(c)
        if not inter:
            raise UserError("Keine passenden Clips gefunden. Probier andere Suchbegriffe.")

    # 3) Laden (fehlgeschlagene Clips werden durch Reserve ersetzt)
    def dl(c):
        if str(c.get("id") or "").startswith("own_"):    # v2.20: eigener Clip liegt schon da
            p = own_path(c["id"])
            if not p:
                raise UserError("Eigener Clip „%s“ ist nicht mehr da." % (c.get("term") or c["id"]))
            os.utime(p)
            return p
        v = pick_variant(c, W, H)
        path = os.path.join(CLIPS, "%s_%dx%d.mp4" % (c["id"], v[0], v[1]))
        download(v[2], path)
        return path

    job.say("Lade %d Clips …" % min(nsrc, len(inter)), 12)
    sources, queue = [], inter[:]
    while len(sources) < nsrc and queue:
        batch = [queue.pop(0) for _ in range(min(nsrc - len(sources), len(queue)))]
        with ThreadPoolExecutor(4) as ex:
            futs = [(c, ex.submit(dl, c)) for c in batch]
        for c, f in futs:
            try:
                c = dict(c)
                c["path"] = f.result()
                sources.append(c)
            except Exception as e:
                job.say("  Clip übersprungen (%s): %s" % (c["src"], str(e)[:90]))
                logline("Download-Fehler %s: %r" % (c.get("page"), e))
        job.progress = 12 + 38.0 * len(sources) / nsrc
    if not sources:
        raise UserError("Kein Clip ließ sich laden. Prüf deine Internetverbindung.")
    farben_warten(job, [s["path"] for s in sources])
    def analyze(s):
        s["crop"] = detect_crop(s["path"], s["dur"])
        bar = bool(s["crop"])
        s["crop"], said = fix_chain(s["path"], s["crop"])
        if said:
            job.say("  %s: %s" % (s["term"], ", ".join(said)))
        if fmt == "squash":                              # v2.22: hochkant ins Breitbild → in die Breite ziehen statt Streifen
            k = squash_stretch(s["path"], s["crop"])
            if k:
                s["crop"] = (s["crop"] or "crop=iw:ih:0:0") + ",scale=trunc(iw*%.3f/2)*2:ih,setsar=1" % k
                job.say("  %s: hochkant → in die Breite gezogen (×%.1f), damit alles drauf ist" % (s["term"], k))
        if bar:
            job.say("  Balken am Rand entfernt (%s)" % s["term"])
        s["cuts"] = []
        s["wack"] = []
        s["act"] = measure_activity(s["path"], s.get("crop"), cuts_out=s["cuts"], wackel_out=s["wack"])
        zoom_messen(s, job)
        ende_ab(s, job)
        if s["act"] and float(s.get("dur") or 0) > len(s["act"]) / 4.0 + 5:
            s["dur"] = round(len(s["act"]) / 4.0, 2)    # lange Filme: nur im gemessenen Teil schneiden (v2.3 – sonst blind, z. B. Abspann)
        if s["cuts"]:
            job.say("  %s: %d harte Schnitte im Material erkannt – Einstellungen werden nicht darüber gelegt" % (s["term"], len(s["cuts"])))
        if s["act"]:
            dead = sum(1 for x in s["act"] if x < 1.2) / 4.0
            if dead >= 1.5:
                job.say("  %s: ca. %.0f s ohne viel Bewegung – die Stellen werden gemieden" % (s["term"], dead))
        if clip_ready():
            bad = apply_clip_scan(s, clip_scan(s, s.get("term") or ""))
            if bad >= 1:
                job.say("  %s: ca. %.0f s Texttafel/Abspann/Screenshot/Schwarzbild erkannt (Bild-KI) – die Stellen werden gemieden"
                        % (s["term"], bad))
    for s in sources:
        analyze(s)
    swaps = 0                                            # Clips, die fast nur aus Text/Abspann bestehen, gegen Reserve tauschen
    for k, s in enumerate(list(sources)):
        if s.get("clean", 1.0) >= 0.35 or sel or swaps >= 3:
            continue
        while queue and swaps < 3:
            c = dict(queue.pop(0))
            try:
                c["path"] = dl(c)
            except Exception:
                continue
            analyze(c)
            swaps += 1
            if c.get("clean", 1.0) >= 0.35:
                job.say("  Bild-KI: Clip „%s“ war fast nur Text/Abspann/Screenshot – durch einen anderen ersetzt" % s["term"])
                sources[sources.index(s)] = c
                break
    if not sel and len(sources) > 1:                     # bleibt einer fast unbrauchbar: lieber weglassen, wenn genug andere da sind
        good = [s for s in sources if s.get("clean", 1.0) >= 0.35]
        if len(good) < 2:                                # sonst nur, was praktisch ganz Abspann/Schwarzbild ist
            good = [s for s in sources if s.get("clean", 1.0) > 0.15]
        if good and len(good) < len(sources):
            job.say("  Bild-KI: %d Clip(s) mit fast nur Text/Abspann weggelassen" % (len(sources) - len(good)))
            sources = good
    for s in sources:
        s["mixlook"] = rnd.choice(MIX_LOOKS)
        s["last"] = None
    job.say("  %d Clips: %s" % (len(sources), ", ".join(s["term"] for s in sources)))
    if mode == "eins" and len(sources) == 1 and total and sources[0]["dur"] < total * 0.8:
        s0 = sources[0]
        reps = max(1, int(math.ceil(total / (2 * max(1.0, s0["dur"] - 0.2)))))
        boom = os.path.join(TMP, "boom_%s.mp4" % re.sub(r"\W", "", str(s0.get("id", "x")))[:40])
        try:
            run_ff(["-i", s0["path"], "-filter_complex",
                    "[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,loop=%d:32767:0,setpts=N/FRAME_RATE/TB[v]" % (reps - 1),
                    "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", boom])
            s0["path"], s0["dur"] = boom, s0["dur"] * 2 * reps
            job.say("  Clip kürzer als dein Ausschnitt → läuft vor und zurück (Bumerang) statt in Zeitlupe")
        except Exception as e:
            logline("Bumerang fehlgeschlagen: %r" % e)

    stamp = time.strftime("%Y%m%d-%H%M%S")
    job.rec_sources = [{k: v for k, v in s_.items() if k in ("path", "dur", "crop", "act", "cuts", "zooms", "term", "src", "page", "id", "mixlook", "clean", "from0")} for s_ in sources]
    job.rec_sources_idx = {id(s_): i for i, s_ in enumerate(sources)}
    job.rec_ctx = {"total": total, "bpm": bpm, "drop": drop, "slowmo": slowmo}
    plans = {}
    alook = None
    say_wishes(job, sources, set_wishes(sources, clean_caps(o.get("captions")), first=bool(sel)), bool(sel))
    for vi, (vlook, vstyle, vchaos, vname) in enumerate(variants):
        if vstyle not in plans:   # gleicher Stil = gleiche Schnitte (fairer Vergleich Normal/Chaos)
            vtotal = total or organic_length(sources, vstyle, bpm, rnd)
            if not total:
                job.say("  Länge %s: %.1f s (organisch, endet auf vollem 8-Takt-Abschnitt)" % (STYLES[vstyle].split(" (")[0], vtotal))
            intro = pick_intro(rnd, vtotal, vstyle, len(sources))
            plans[vstyle] = plan_best(sources, vtotal, vstyle, bpm, slowmo, fx == "on" and not o.get("variants"), rnd, drop, intro,
                                      grid, cap_starts(o), job,
                                      kraft=song_kraft(song["path"], float(song.get("start") or 0), vtotal) if song and song.get("path") else None)
            say_intro(job, plans[vstyle])
        if vlook == "auto":
            # v2.17: bewertet genau die Stellen, die im Video landen (die längsten Einstellungen) – nicht irgendwo im Clip
            if not alook:
                big = sorted(plans[vstyle], key=lambda q: -q["L"])[:6]
                alook, why = auto_look(sources, W, H, pts=[(q["c"], q["start"] + q["L"] * q.get("speed", 1.0) * 0.5) for q in big])
                job.say("Look automatisch: %s (%s)" % (LOOK_NAMES.get(alook, alook), why))
                o["_autolook"] = alook                   # v2.43: steht im Rezept → „gleich wieder weggemacht“ zählt gegen den Look
            vlook = alook
        render_variant(job, plans[vstyle], W, H, o, terms, vchaos, stamp, vi, len(variants),
                       vlook, vstyle, vname)
    _finish_build(job, [p for pl in plans.values() for p in pl])


PUNCH_P = {"flow": 0.45, "mid": 0.32, "burst": 0.12, "hook": 0.25, "fast": 0.2, "slow": 0.4}
PUNCH_ZOOM = 1.32        # Ranschnitt: so viel enger als die normale Einstellung


def punch_split(picks, style, grid, bpm, rnd):
    """v2.15 – Bericht 08.12. 19:15: „sieht jedes Mal genau gleich aus“. Mit 2 Clips lief es immer A-B-A-B (Ping-Pong).
    Ein Cutter macht stattdessen Ranschnitte: Die Einstellung läuft weiter, auf einem Schlag wird nur enger auf das Motiv
    geschnitten (oder umgekehrt von nah auf weit). Die Zeit im Clip springt nicht – es ist kein Sprung im selben Clip,
    sondern ein Wechsel der Einstellungsgröße. Teilt dafür einzelne lange Einstellungen (nie Hook/Anfang) auf einem Schlag.
    Gibt (neue Liste, Anzahl) zurück."""
    if len(picks) < 2:
        return picks, 0
    nclips = len({p["path"] for p in picks})
    base = PUNCH_P.get(style, 0.25) * (1.3 if nclips == 2 else 1.0)
    beats = [b - CUT_LEAD for b in ((grid or {}).get("beats") or [])]
    ib = 60.0 / (bpm if bpm and bpm > 0 else 120)
    out, t0, n, last = [], 0.0, 0, False
    for p in picks:
        L = p["L"]
        cut = None
        if (not last and not p.get("hook") and not p.get("hookat") and not p.get("intro") and p.get("tight") is None and not p.get("weit") and not p.get("zoom") and not p.get("keep")
                and L >= 1.15 and rnd.random() < base):
            lo, hi = t0 + max(0.5, L * 0.3), t0 + L - max(0.5, L * 0.3)
            cand = [b for b in beats if lo <= b <= hi] if beats else \
                [t0 + k * ib for k in range(1, int(L / ib) + 1) if lo <= t0 + k * ib <= hi]
            if cand:
                cut = min(cand, key=lambda b: abs(b - (t0 + L / 2)) + rnd.uniform(0, ib * 0.6))
        if cut is None:
            out.append(p)
            last = False
        else:
            aL, sp = round(cut - t0, 3), p["speed"]
            bL = round(L - aL, 3)
            dur = float(p["c"].get("dur") or 0)
            tight2 = rnd.random() < 0.75                 # meist weit → nah, manchmal nah → weit
            keep = {k: v for k, v in p.items() if k not in ("mot", "cstat", "subj", "motiv")}
            b_st = round(p["start"] + aL * sp, 3)
            ma, mb = ({"subj": motiv_teil(p["motiv"], v * sp, l_ * sp, [round(s_, 2), round(max(l_ * sp, 0.5), 2)])} if p.get("motiv") else {}
                      for v, l_, s_ in ((0, aL, p["start"]), (aL, bL, b_st)))
            out.append(dict(keep, L=aL, need=round(min(aL * sp + 0.3, dur - p["start"]), 3), tight=not tight2, **ma))
            out.append(dict(keep, L=bL, start=b_st, need=round(min(max(p["need"] - aL * sp, bL * sp + 0.3), dur - b_st), 3),
                            tight=tight2, punch=True, **mb))
            n += 1
            last = True
        t0 += L
    return out, n


def render_variant(job, picks, W, H, o, terms, chaos, stamp, vi, nv, look="dream", style="mid", vname="", seed=None, dry=False, plan=None):
    # Seed wird im Rezept gemerkt: „neuer Look“ = gleiche Übergänge (fairer Vergleich), „neuer Schnitt“ = neuer Seed
    seed_given = seed is not None
    if not seed_given:                                    # v2.97: ein neuer Schnitt ist nur Schnitt – Übergänge, Blitze und Chaos setzt du selbst als Effekt
        o["trans"], chaos = "off", 0
        o.pop("_fx", None)
        o.pop("_fxr", None)
    seed = seed if seed_given else zlib.crc32(stamp.encode()) + vi + random.randrange(1 << 20)
    rnd = random.Random(seed)
    work = os.path.join(TMP, "%s_%d" % (job.id, vi))
    segs = []
    label = "%s · %s%s" % (LOOK_NAMES.get(look, look), STYLES.get(style, style).split(" (")[0], FX_NAMES.get(chaos, ""))
    tag = " [%s: %s]" % (vname, label) if nv > 1 else ""
    level = "off" if o.get("mode") == "eins" else (o.get("trans") or "dezent")
    total = sum(p["L"] for p in picks)
    grid = beat_grid(o.get("song"), total) if o.get("song") else None
    try:
        drop = float(o.get("drop") or 0) if o.get("song") else 0.0
    except (TypeError, ValueError):
        drop = 0.0
    drop = snap_drop(drop, grid) if drop else 0.0
    mem = intro_memory()
    if not seed_given and o.get("mode") != "eins":
        nah_pruefen(picks, W, H, job if vi == 0 and not dry else None, tag)
    if not seed_given and o.get("mode") != "eins" and any(p.get("grid") for p in picks):   # v2.23: Takt in der Szene
        picks, nsc = scene_split(list(picks), style, random.Random(zlib.crc32(stamp.encode()) ^ 0x5CE))
        nscn = sum(1 for i, p in enumerate(picks) if not p.get("punch"))
        job.say("  Szenen: %d Szenen, darin %d Ranschnitte im Takt (statt ständig den Clip zu wechseln)%s" % (nscn, nsc, tag))
    if not seed_given and o.get("mode") != "eins":       # v2.15: Ranschnitte (eigener Zufall – rnd bleibt wie vorher)
        picks, npun = punch_split(list(picks), style, grid, float(o.get("bpm") or 0) or (grid or {}).get("bpm") or 120,
                                     random.Random(zlib.crc32(stamp.encode()) ^ 0xC07))   # Varianten: gleiche Schnitte
        if npun:
            job.say("  Ranschnitte: %d× läuft die Einstellung weiter, nur enger aufs Motiv (statt A-B-A-B)%s" % (npun, tag))
    for p in picks:                                       # v3.2: das gemessene Motiv gilt gleich für die Kamera
        m_ = p.pop("motiv", None)
        p.pop("weit", None)
        if m_ and "subj" not in p:
            p["subj"] = dict(m_, at=[round(p["start"], 2), round(max(p["L"] * p["speed"], 0.5), 2)])
    fest = plan_holen(plan, len(picks))                   # v2.56: gleicher Schnitt → gleiche Übergänge, Akzente, Rampen und Farben wie gemerkt
    if fest:
        trans, acc, ramps, pans, grades = fest
        cont, match = 0, False
    else:
        match = o.get("match", True) and len(picks) > 2
        pans, cont = [0] * len(picks), 0
        if match:
            for p in picks:                                  # einmal messen, steht danach im Rezept
                if "mot" not in p:
                    p["mot"] = motion_profile(p["path"], p["start"], p["need"], p["c"].get("crop"))
            h = next((i for i, p in enumerate(picks) if p.get("hookat")), 0)
            # v2.10: eigener Zufall für das Tauschen – sonst lief rnd beim ersten Rendern anders als bei „neuer Look“
            # (gleicher Seed, aber ohne Tauschen) und Übergänge/Akzente waren nach dem ersten Look-Wechsel andere
            nsw = 0 if seed_given else match_order(picks, random.Random(seed ^ 0x5EED), lock=set(range(h + 1)) |
                                                     {j for i, p in enumerate(picks) if p.get("punch") for j in (i - 1, i)} |
                                                     {i for i, p in enumerate(picks) if p.get("wished") or p.get("pin0") or p.get("keep")})
            for _ in range(int(o.get("_pre") or 0) if seed_given else 0):
                idx = [i for i in range(len(picks)) if i > h]     # v2.12: Video von vor v2.10 – Zufall wie beim ersten
                rnd.shuffle(idx)                                  # Rendern verbrauchen (dort mischte match_order mit rnd)
            vx = lambda i, side: ((picks[i].get("mot") or {}).get(side) or (0.0, 0.0))[0]
            for i in range(1, len(picks)):
                a, b = vx(i - 1, "e"), vx(i, "a")
                if abs(a) >= 0.04 and abs(b) >= 0.04 and a * b > 0:
                    cont += 1
                elif abs(a) >= 0.06 and abs(b) < 0.04:
                    pans[i] = -1 if a > 0 else 1             # ruhige Einstellung: virtuelle Kamera nimmt die Bewegung mit
                    cont += 1
            if cont:
                job.say("  Match-Cuts: an %d %s läuft die Bewegung weiter%s%s"
                        % (cont, "Schnitt" if cont == 1 else "Schnitten", " (%d %s dafür getauscht)" % (nsw, "Einstellung" if nsw == 1 else "Einstellungen") if nsw else "", tag))
        if not seed_given:                                   # im Rezept merken → gleicher Seed = exakt gleiche Übergänge
            o["_avoid"] = mem[-1].get("trans") if mem else None
            if o.get("mode") != "eins" and level != "off":   # v2.35: Handschrift (eigener Zufall – rnd bleibt wie vorher)
                o["_fx"], o["_fxr"] = pick_hand(random.Random(seed ^ 0xF0F0), chaos, mem)
        hand, recent = o.get("_fx"), tuple(o.get("_fxr") or ())
        if hand and vi == 0 and not dry:
            job.say("  Handschrift: %s" % FX_HANDS.get(hand, (hand,))[0])
        trans = plan_transitions(picks, style, chaos, level, rnd, grid, look, drop, avoid=o.get("_avoid"), hand=hand, recent=recent)
        for i, p in enumerate(picks):                        # Ranschnitt = harter Schnitt, keine Kamerafahrt drüber
            if p.get("punch") and i < len(trans):
                trans[i] = None
        if match:
            for i, t in enumerate(trans):                    # Reißschwenk in die Richtung, in die das Bild schon läuft
                if t and t[0] == "whip" and i > 0:
                    v = ((picks[i - 1].get("mot") or {}).get("e") or (0.0, 0.0))[0]
                    if abs(v) >= 0.05:
                        trans[i] = (t[0], t[1], t[2], "l" if v > 0 else "r")
        if not seed_given and vi == 0 and not o.get("fertig"):
            h = next((i for i, p in enumerate(picks) if p.get("hookat")), 0)
            acc = plan_accents(picks, trans, grid, drop, style, chaos, level, rnd, hand, recent)
            remember_intro({"intro": picks[h].get("intro"), "cam": picks[h].get("hookcam"),
                            "trans": (trans[h + 1] or [None])[0] if h + 1 < len(trans) else None, "hookL": picks[h]["L"],
                            "fx": hand, "kinds": sorted({t[0] for t in trans if t} | {a[1] for a in acc})})
        else:
            acc = plan_accents(picks, trans, grid, drop, style, chaos, level, rnd, hand, recent)
        ramps = plan_ramps(picks, drop, style, chaos, rnd, grid, float(o.get("bpm") or 120)) if level != "off" else [None] * len(picks)
        ramps = [None if p.get("zoom") else r_ for p, r_ in zip(picks, ramps)]      # v2.58: gefilmter Zoom läuft im eigenen Tempo
        for i, rp in enumerate(ramps):                       # genug Material für die schnellere Stelle?
            if rp:
                p, need = picks[i], ramp_need(picks[i]["L"], picks[i]["speed"], rp)
                dur = float(p["c"].get("dur") or 0)
                if dur and need + 0.3 > dur:
                    ramps[i] = None
                elif dur and p["start"] + need + 0.3 > dur:
                    st = max(0.0, dur - need - 0.3)
                    if any(j != i and q["path"] == p["path"] and st < q["start"] + q["L"] * q["speed"] + 0.5
                           and q["start"] < st + need + 0.5 for j, q in enumerate(picks)):
                        ramps[i] = None                      # zurückschieben würde eine schon gezeigte Stelle wiederholen
                    else:
                        picks[i] = dict(p, start=st)
        if any(ramps):
            tt = [0.0] + cut_times(picks)
            job.say("  Tempo-Rampe: %s%s" % (", ".join("%s @%.1fs (bis %.1f×)" % ("rein in den Schnitt" if r_[0] == "up" else "raus aus dem Schnitt",
                                                                                 tt[i] + (picks[i]["L"] - r_[1] if r_[0] == "up" else 0), r_[2])
                                                        for i, r_ in enumerate(ramps) if r_), tag))
        grades = [None] * len(picks)
        if o.get("match", True) and len(picks) > 1:
            for p in picks:                                  # einmal messen, steht danach im Rezept
                if "cstat" not in p:
                    p["cstat"] = color_stats(p["path"], p["start"], p["need"], p["c"].get("crop"))
            grades, ng = match_grades(picks)
            if ng:
                job.say("  Farben angeglichen: %d von %d Einstellungen (Weißabgleich, Helligkeit, Kontrast)%s" % (ng, len(picks), tag))
        for i, p in enumerate(picks):                        # v3.1: behaltene Clips sehen genauso aus wie vorher
            if p.get("keep") and "kgr" in p:
                grades[i], pans[i] = p["kgr"], p.get("kpan") or 0
    ntr = sum(1 for t in trans if t)
    if ntr:
        tt = cut_times(picks)
        job.say("  %d Übergänge: %s%s" % (ntr, ", ".join("%s @%.1fs" % (EDGE_KINDS.get(t[0], t[0]), tt[i - 1])
                                                       for i, t in enumerate(trans) if t), tag))
    if acc:
        kinds = {"punch": "Zoom-Punch", "leak": "Licht-Leck", "flash": "Blitz", "shake": "Wackler"}
        cnt = {}
        for _, kd, _ in acc:
            cnt[kinds[kd]] = cnt.get(kinds[kd], 0) + 1
        job.say("  Akzente auf dem Beat: %s%s" % (", ".join("%d× %s" % (v, k) for k, v in cnt.items()), tag))
    if dry:
        return
    if not seed_given and o.get("mosh") not in MOSH_STUFEN:       # neuer Schnitt: behaltene Effekte und ein paar schlichte Übergänge als Vorschlag
        neu = mix_start(picks, o, grid)
        if any(q.get("v") for q in neu):
            job.say("  Vorschläge: %s%s" % (", ".join("%s @%.1fs" % (AKZ_NAMEN[q["c"]], (q["f"] + akz_vor(q["c"])) / 30.0) for q in neu if q.get("v")), tag))
    wahl = wirk_wahl(o.get("wirk"))                       # v2.73: Riss, Lichtpunkte oder Zeichen statt Datamosh
    wo_alt, note, o["_wo"] = o.get("_wo") or [], None, []
    fest_ = o.get("mosh") == "mix" and bool((o.get("wirk") or {}).get("p"))       # v2.95: die Punkte stehen schon (neuer Look, selbst gesetzt)
    if o.get("mosh") in MOSH_STUFEN and o.get("_passt") and not fest_:  # v2.91: Bild und Song entscheiden, wo es passt (Rezepte von früher: wie damals)
        job.say("  Sucht, wo der Effekt hinpasst …%s" % tag)
        note = passt_mass(picks, grid, drop, o)
        if o["_passt"] >= 2:                              # v2.94: Datamosh rechnet jede Stelle erst klein vor
            note = mix_note(picks, note)
    if fest_ or note and o["mosh"] == "mix":
        o["wirk"], stellen = mix_plan(picks, grid, drop, note, o.get("wirk") or {})
        wahl, o["_wo"] = None, mix_wo(o["wirk"]["p"], stellen, note)
        for x in o["_wo"] if fest_ else []:              # der Grund von damals gilt weiter
            x["t"] = next((y.get("t") or "" for y in wo_alt if y.get("n") == x["n"] and y.get("a") == x["a"]), "")
        job.say("  %s: %s%s" % ("Deine Effekte" if o["wirk"].get("hand") else "Mix", ", ".join("%.1f s %s" % (x["a"], x["n"]) for x in o["_wo"]) or "keine Stelle gefunden", tag))
    elif note and o["mosh"] == "passt":
        o["wirk"], stellen = passt_plan(picks, grid, drop, note, o.get("wirk") or {})
        wahl = wirk_wahl(o["wirk"])
    else:
        stellen = mosh_stellen(picks, grid, drop, o.get("mosh"), wahl, note and (lambda f: note(wahl[0] if wahl else "mosh", f)))   # v2.71: Datamosh
        if note and o["_passt"] >= 2:
            stellen = mix_kurz(stellen, picks, grid)
    if note and o["mosh"] != "mix":
        o["_wo"] = [{"a": round(a / 30.0, 2), "b": round(b / 30.0, 2), "t": "" if o["mosh"] == "voll" else akz_grund(w_, note, g) if w_[0] == "akzente" else note(wahl[0] if wahl else "mosh", a)[2],
                     **({"k": w_[1]} if w_[0] == "akzente" else {})}
                    for a, b, w_, g in stellen]
    if stellen and o["mosh"] != "mix":
        def dazu(k, w_):
            t = o["_wo"][k]["t"] if o["_wo"] else AKZ_NAMEN.get(w_[1], "") if w_[0] == "akzente" else ""
            return " (%s)" % t if t else ""
        job.say("  %s %s: %s%s" % (WIRK_NAMEN[wahl[0] if wahl else "mosh"], MOSH_STUFEN[o["mosh"]], ", ".join("%.1f–%.1f s%s" % (a / 30.0, b / 30.0, dazu(k, w_)) for k, (a, b, w_, _) in enumerate(stellen)), tag))
    acc_ = acc
    if o.get("mosh") == "mix":                            # was der Mix trägt, braucht keine Kamera-Akzente obendrauf
        acc_ = mix_ohne_akzente(acc, stellen)
    fahrt = trans if wahl and wahl[0] != "akzente" else mosh_ohne_fahrt(trans, picks, stellen)         # `trans` bleibt im Rezept, damit „Datamosh aus“ alles zurückbringt
    os.makedirs(work, exist_ok=True)
    eigen = bool(fest) or not seed_given                  # alte Rezepte (vor v2.56) rechnen weiter wie damals
    p0, pw = 50 + 45.0 * vi / nv, 45.0 / nv
    for i, p in enumerate(picks):
        job.say("Schnitt %d/%d (%s)%s" % (i + 1, len(picks), p["c"]["term"], tag), p0 + pw * i / len(picks))
        if eigen:                                        # v2.56: je Einstellung eigener Zufall, fertige Stücke werden wiederverwendet
            out = stueck(stueck_args(p, i, len(picks), W, H, look, chaos, seed, (fahrt, acc_, ramps, pans, grades)))
            segs.append(out)
            job.credits.append("%s · %s" % (p["c"]["src"], p["c"]["page"]))
            continue
        start = p["start"]
        rev = bool(chaos) and rnd.random() < (0.2 if chaos in (True, "on") else 0.08)
        seglook = p["c"].get("mixlook", "dream") if look == "mix" else look
        segL = p["L"]
        if p.get("hook") or p.get("tight") is not None or ramps[i] or (match and max(abs(v) for v in ((p.get("mot") or {}).get("a") or (0, 0)) + ((p.get("mot") or {}).get("e") or (0, 0))) >= 0.04):
            rev = False                                  # rückwärts würde die Bewegungsrichtung umdrehen
        edge = {}
        if fahrt[i]:
            edge["in"] = (fahrt[i][0], fahrt[i][2], fahrt[i][3])
        if i + 1 < len(picks) and fahrt[i + 1]:
            edge["out"] = (fahrt[i + 1][0], fahrt[i + 1][1], fahrt[i + 1][3])
        at_ = [round(start, 2), round(max(segL * p["speed"], 0.5), 2)]
        if (p.get("subj") or {}).get("at") != at_:      # v2.15: Motiv suchen (steht danach im Rezept)
            p["subj"] = dict(subject_track(p["path"], start, at_[1], p["c"].get("crop")) or {"pts": [], "conf": 0}, at=at_)
        vf = seg_filter(W, H, segL, p["speed"], seglook, chaos if not p.get("hook") else 0, rnd, rev, p["c"].get("crop"),
                        (p.get("hookcam") or True) if p.get("hook") else False, edge, grades[i], ramps[i], pans[i],
                        subj=p.get("subj") or {}, tight=bool(p.get("tight")))
        # letzter Schnitt: kein Ausblenden am Ende (Video soll sauber loopen)
        out = os.path.join(work, "s%03d.mp4" % i)
        args = ["-ss", "%.2f" % start, "-t", "%.2f" % (max(p["need"], ramp_need(segL, p["speed"], ramps[i])) + 0.3), "-i", p["path"],
                "-frames:v", str(int(round(segL * 30))), "-vf", vf, "-an", "-r", "30",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out]
        try:
            run_ff(args)
        except RuntimeError:
            run_ff(["-ss", "0", "-i", p["path"]] + args[6:])  # Fallback ohne Sprung
        segs.append(out)
        job.credits.append("%s · %s" % (p["c"]["src"], p["c"]["page"]))

    # 5) Zusammenfügen
    job.say("Füge zusammen …%s" % tag, p0 + pw)
    lst = os.path.join(work, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for s in segs:
            f.write("file '%s'\n" % s.replace("'", "'\\''"))
    name = "%s_%s%s.mp4" % (slug(terms[0] if terms else picks[0]["c"].get("term", "reel")), stamp,
                             "_" + slug(vname + "-" + label) if nv > 1 else "")
    name = o.get("_name") or name                        # v3.13: Schnittstudio behält seinen Namen
    final = os.path.join(OUT, name)
    roh = os.path.join(TMP, "neu_%s" % name)            # v2.56: das alte Video bleibt bis zuletzt abspielbar
    padf = "scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1" if o.get("pad916") and H < W else None
    fc = []
    args, cur = ["-f", "concat", "-safe", "0", "-i", lst], "[0:v]"     # Übergänge stecken schon in den Einstellungen
    afc, cur = accent_filters(cur, acc_, W, H, total, look if look != "mix" else "dusk")
    fc += afc
    if padf:
        fc.append("%s%s[xp]" % (cur, padf))
        cur = "[xp]"
    if stellen:                                          # zerfließen lassen und die Akzente im selben Durchgang; Song und Text kommen danach
        run_ff(args + ["-c", "copy", roh])
        takt_, text_, sag = [b * 30 for b in (grid or {}).get("beats") or []], wirk_text(o.get("captions")), lambda m, p=None: job.say(m + tag, p0 + pw)
        if fc or not eigen or not mosh_teile(segs, picks, stellen, roh, takt_, text_, look, sag):
            mosh_video(roh, roh, stellen, filt=(fc, cur) if fc else None, say=sag, takt=takt_, text=text_, look=look)
    elif fc:
        run_ff(args + ["-filter_complex", ";".join(fc), "-map", cur, "-c:v", "libx264", "-preset", "veryfast",
                       "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30", "-movflags", "+faststart", roh])
    else:
        run_ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", roh])
    shutil.rmtree(work, ignore_errors=True)
    song = o.get("song")
    if o.get("_ton"):                                    # v3.13: Schnittstudio – der Ton ist schon fertig, das Bild geht zurück in seine eigene Bildrate
        a, b = (int(x) for x in (o["_fps"].split("/") + ["1"])[:2])
        tmpf, n30 = roh[:-4] + ".audio.mp4", sum(int(round(p["L"] * 30)) for p in picks)
        bild = ["-c:v", "copy"] if a == 30 * b else ["-vf", "fps=%s:start_time=0,tpad=stop_mode=clone:stop=2" % o["_fps"], "-frames:v", str(int(n30 * a / (30.0 * b) + 0.5)),
                                                      "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p"]
        run_ff(["-i", roh, "-i", o["_ton"], "-map", "0:v", "-map", "1:a?"] + bild + ["-c:a", "copy", "-movflags", "+faststart", tmpf])
        os.replace(tmpf, roh)
    elif song and song.get("path"):
        job.say("Lege deinen Song drunter …%s" % tag)
        vdur = sum(p["L"] for p in picks)
        tmpf = roh[:-4] + ".audio.mp4"
        run_ff(["-i", roh, "-ss", "%.3f" % song["start"], "-t", "%.3f" % vdur, "-i", song["path"],
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                "-af", "afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.03" % max(0, vdur - 0.03),
                "-shortest", "-movflags", "+faststart", tmpf])
        os.replace(tmpf, roh)
    os.replace(roh, base_paths(final)[0])
    lofi = o.get("lofi") or "leicht"
    if o.get("captions") or LOFI.get(lofi):
        job.say("Letzter Schliff: %s …%s" % (" + ".join(x for x in ("Text" if o.get("captions") else "", "Lo-Fi" if LOFI.get(lofi) else "") if x), tag))
    r = finish_video(final, o.get("captions") or [], o.get("capstyle") or {}, lofi, seed=o["_seed"] if o.get("_seed") is not None else zlib.crc32(stamp.encode()) % 100000 + vi)
    if r["lines"]:
        job.say("  %d Textzeilen eingeblendet" % r["lines"] + (" · %d davon mit Schatten/Abdunklung, weil der Hintergrund hell oder unruhig ist"
                                                               % r["boosted"] if r.get("boosted") else ""))
    if r.get("fehlt"):
        job.say("  ⚠️ Schau kurz nach, ob der ganze Text im Video steht (%d von %d geprüften Zeilen unsicher)" % (r["fehlt"][1], r["fehlt"][0]))
    try:
        with open(final[:-4] + "_quellen.txt", "w", encoding="utf-8") as f:
            f.write("Clips in %s\n\n" % name + "\n".join(sorted(set(job.credits))) + "\n")
    except Exception:
        pass
    stuecke_putzen()
    save_recipe(name, {"o": {k: v for k, v in o.items() if k not in ("selected", "captions", "lyrics")},
                       "sources": job.rec_sources, "picks": [dict(p, c=job.rec_sources_idx[id(p["c"])]) for p in picks],
                       "W": W, "H": H, "stamp": stamp, "vi": vi, "look": look, "style": style, "chaos": chaos,
                       "terms": terms, "cut": o.get("cut") or "normal", "seed": seed,
                       "plan": plan_merken(trans, acc, ramps, pans, grades) if eigen else None,
                       "fx": {"trans": ntr, "ramps": sum(1 for r_ in ramps if r_), "match": cont, "graded": sum(1 for g in grades if g)}})
    job.files.append({"file": name, "label": label, "name": vname, "look": look, "style": style, "chaos": chaos})
    job.file = job.files[0]["file"]
    job.say("Fertig: %s" % name)
