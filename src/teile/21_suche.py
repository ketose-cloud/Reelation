def search_term(job, t, o, cfg, W, H, page=1):
    """Eine Seite Treffer zu einem Begriff aus allen eingeschalteten Quellen → (Clips, gibt_es_mehr)."""
    use_pb = o.get("pixabay", True) and cfg.get("pixabay")
    use_px = o.get("pexels", True) and cfg.get("pexels")
    c, more = [], False
    for name, fn in (("Pixabay", use_pb and (lambda: search_pixabay(cfg["pixabay"], t, page=page))),
                     ("Pexels", use_px and (lambda: search_pexels(cfg["pexels"], t, "portrait" if H > W else "landscape", page=page))),
                     ("Internet Archive", o.get("archive") and (lambda: search_archive(t, page=page))),
                     ("Wikimedia", o.get("wikimedia") and (lambda: search_wikimedia(t, page=page)))):
        if not fn:
            continue
        try:
            got, m = fn()
            for k, x in enumerate(got):                  # Platz in der Trefferliste der Quelle (= deren Relevanz) merken
                x["rk"] = k + (page - 1) * max(12, len(got))
            c += got
            more = more or m
        except UserError:
            raise
        except Exception as e:
            job.say("  %s nicht erreichbar (%s)" % (name, e))
    return [x for x in c if x["dur"] >= 2], more


# v2.43 – Bericht 19.12.: „zu manchen Themen einfach keine coolen Videos, z. B. Rolls-Royce Cullinan – kaum was“. Freie Archive haben
# selten ein bestimmtes Modell (Markenrecht, kaum jemand lädt so was hoch). Kommt zu wenig, sucht er automatisch eine Stufe allgemeiner
# mit (Modell → Marke → Kategorie) und zeigt das als eigene Reihe darunter.
BROADER = {
    "cullinan": "rolls royce", "phantom": "rolls royce", "wraith": "rolls royce", "spectre": "rolls royce", "ghost rolls": "rolls royce",
    "rolls royce": "luxury car", "rolls": "luxury car", "rr": "luxury car",
    "maybach": "mercedes", "s klasse": "mercedes", "s-klasse": "mercedes", "s class": "mercedes", "amg": "mercedes", "g63": "g class",
    "g wagon": "g class", "g-wagon": "g class", "g klasse": "g class", "g-klasse": "g class", "g class": "suv", "mercedes": "luxury car",
    "benz": "luxury car", "bentayga": "bentley", "continental gt": "bentley", "bentley": "luxury car",
    "urus": "lamborghini", "huracan": "lamborghini", "aventador": "lamborghini", "lambo": "lamborghini", "lamborghini": "sports car",
    "sf90": "ferrari", "f40": "ferrari", "ferrari": "sports car", "911": "porsche", "gt3": "porsche", "cayenne": "porsche",
    "taycan": "porsche", "porsche": "sports car", "m3": "bmw", "m4": "bmw", "m5": "bmw", "bmw": "car", "rs6": "audi", "r8": "audi",
    "audi": "car", "tesla": "electric car", "mclaren": "sports car", "bugatti": "sports car", "koenigsegg": "sports car",
    "aston martin": "sports car", "range rover": "suv", "escalade": "suv", "luxury car": "car", "sports car": "car", "supercar": "sports car",
    "rolex": "luxury watch", "audemars": "luxury watch", "patek": "luxury watch", "richard mille": "luxury watch", "ap": "luxury watch",
    "tag heuer": "watch", "luxury watch": "watch", "cartier": "jewelry", "vvs": "diamonds", "cuban link": "gold chain",
    "louis vuitton": "luxury fashion", "gucci": "luxury fashion", "prada": "luxury fashion", "balenciaga": "fashion",
    "lv": "luxury fashion", "luxury fashion": "fashion", "jordans": "sneakers", "jordan": "sneakers", "nike": "sneakers",
    "yeezy": "sneakers", "dior": "luxury fashion", "hennessy": "cognac", "dom perignon": "champagne", "moet": "champagne",
    "ace of spades": "champagne", "yacht": "boat", "jet": "airplane", "privatjet": "private jet", "private jet": "airplane",
}
SEARCH_FEW = 8


def broader_term(t):
    """Eine Stufe allgemeiner: bekanntes Modell/Marke → nächste Stufe, sonst bei mehreren Wörtern das letzte weglassen."""
    k = re.sub(r"[-_]+", " ", t.lower()).strip()
    k = re.sub(r"\s+", " ", k)
    if k in BROADER:
        return BROADER[k]
    ws = k.split()
    for n in range(len(ws) - 1, 0, -1):              # „schwarzer urus nachts“ → „urus“ (bekanntes Stück im Begriff, hinten zuerst)
        for i in range(len(ws) - n, -1, -1):
            sub = " ".join(ws[i:i + n])
            if sub in BROADER:
                return sub
    return ""


def search_all(job, terms, o, cfg, W, H):
    use_pb = o.get("pixabay", True) and cfg.get("pixabay")
    use_px = o.get("pexels", True) and cfg.get("pexels")
    use_ia = bool(o.get("archive"))
    use_wm = bool(o.get("wikimedia"))
    if not (use_pb or use_px or use_ia or use_wm):
        raise UserError("Trag deinen Pixabay-Schlüssel ein (oben unter „Schlüssel“) "
                        "oder hak Internet Archive / Wikimedia an.")
    pools, job.more = {}, {}
    for i, t in enumerate(terms):
        job.say("Suche „%s“ …" % t, 2 + 8.0 * i / len(terms))
        pools[t], job.more[t] = search_term(job, t, o, cfg, W, H, 1)
        job.say("  %d Clips gefunden" % len(pools[t]))
        if not pools[t]:                                 # Tippfehler/Zusammengeschrieben („Streetrace“): nächstbester Begriff
            b1 = broader_term(t)                         # v2.43: erst allgemeiner (Cullinan → Rolls-Royce), dann ähnliche Begriffe
            for alt in [x for x in (b1, b1 and broader_term(b1)) if x] + related_terms(t, [], 3):
                got, more = search_term(job, alt, o, cfg, W, H, 1)
                if got:
                    job.say("  Nichts zu „%s“ – ich zeige stattdessen „%s“ (%d Clips)" % (t, alt, len(got)))
                    del pools[t], job.more[t]
                    pools[alt], job.more[alt] = got, more
                    break
    for t in list(pools):                                # v2.43: wenig gefunden → eine Stufe allgemeiner dazu (höchstens 2 Stufen)
        if len(pools[t]) >= SEARCH_FEW:
            continue
        alt, n_have = t, len(pools[t])
        for _ in range(2):
            alt = broader_term(alt)
            if not alt or alt in pools or alt.lower() in (x.lower() for x in terms):
                break
            got, more = search_term(job, alt, o, cfg, W, H, 1)
            if got:
                job.say("  Wenig zu „%s“ (%d) – dazu allgemeiner: „%s“ (%d Clips)" % (t, n_have, alt, len(got)))
                pools[alt], job.more[alt] = got, more
                if len(got) >= SEARCH_FEW:
                    break
    active = [t for t in pools if pools[t]]
    if not active:
        raise UserError("Zu den Suchbegriffen wurde nichts gefunden. Probier englische Begriffe, "
                        "z. B. „purple sky“, „crows“, „city lights night“.")

    return pools


def slim_clips(cs):
    keep = ("id", "dur", "var", "term", "src", "page", "thumb", "preview")
    return [{k: c.get(k, "") for k in keep} for c in rank([c for c in cs if c["dur"] >= 3])]


# v2.4: Begriffs-Ideen. Datamuse (englische Wortassoziationen) lieferte Unsinn („race“ → households, laps;
# „purple“ → anthers, centimeter). Jetzt: eigene Liste von Suchbegriffen, die bei Stock-Footage für Musikvideos
# wirklich gute Treffer bringen – mit Bild-KI nach Bedeutungsnähe sortiert, sonst über Themen (auch deutsche Wörter).
IDEA_THEMES = {
    "nacht": ("night nacht city stadt neon dark dunkel club street straße urban tokyo light licht",
              ["neon signs", "city lights at night", "rain on window", "night highway", "tunnel lights", "car interior at night",
               "light trails", "rooftop at night", "empty parking garage", "street lamp", "subway train", "taxi at night",
               "night drive", "skyline at night", "gas station at night", "tokyo street", "wet street reflections"]),
    "auto": ("car auto race rennen racing drift speed tempo highway autobahn street motor fahren drive lane wagen bmw porsche",
             ["drifting car", "burnout smoke", "sports car", "speedometer", "race track", "motorcycle", "drag race",
              "tire smoke", "car headlights", "supercar", "highway timelapse", "car chase", "steering wheel",
              "street racing", "night race", "exhaust flames", "car wheel spinning", "dashboard at night"]),
    "luxus": ("money geld cash rich reich gold diamond diamant luxury luxus jewelry schmuck chain kette watch uhr ice safe bling earring ohrring",
              ["money", "cash counting", "gold chain", "diamonds", "jewelry", "luxury watch", "champagne", "yacht",
               "private jet", "penthouse", "designer sneakers", "gold bars", "sparkling diamond", "earrings close up"]),
    "stimmung": ("sad traurig alone allein lonely rain regen smoke rauch fog nebel dream traum mood melancholy emotional heart herz cry",
                 ["smoke", "cigarette smoke", "fog", "rain", "lonely man", "silhouette", "slow motion water", "rain drops",
                  "foggy forest", "dark clouds", "candle flame", "empty room", "window light"]),
    "himmel": ("sky himmel star stern stars sterne space weltall galaxy moon mond sun sonne sunset cloud wolke polar aurora nordlicht",
               ["stars timelapse", "milky way", "aurora borealis", "moon", "sunset", "golden hour", "clouds timelapse",
                "galaxy", "nebula", "planet earth from space", "rocket launch", "astronaut", "lightning storm", "pink sky", "blue hour"]),
    "abstrakt": ("abstract abstrakt dreamy trippy psychedelic color farbe purple lila pink vapor vaporwave glitch magic magie liquid flüssig",
                 ["ink in water", "light leaks", "bokeh", "lens flare", "glitch", "kaleidoscope", "liquid metal", "holographic",
                  "prism light", "particles", "lava lamp", "colored smoke", "purple smoke", "neon purple", "chrome liquid", "oil and water"]),
    "party": ("party club dance tanzen concert konzert crowd menge stage bühne festival laser rave bass",
              ["laser lights", "stage lights", "disco ball", "crowd at concert", "club dancing", "strobe lights", "dj mixing",
               "confetti", "fireworks", "pool party", "smoke machine"]),
    "natur": ("nature natur mountain berg berge water wasser ocean meer sea see waterfall wasserfall desert wüste volcano vulkan lava ice eis snow schnee forest wald earth erde deep tief",
              ["mountains", "waterfall", "desert", "volcano", "lava", "glacier", "ice cave", "jungle", "ocean waves",
               "underwater", "jellyfish", "storm waves", "canyon", "drone shot mountains", "crystal cave", "deep sea"]),
    "tiere": ("animal tier wolf lion löwe tiger snake schlange eagle adler shark hai horse pferd dog hund bird vogel",
              ["wolf", "lion", "tiger", "snake", "eagle", "shark", "black panther", "horse running", "birds flying", "butterfly"]),
    "strasse": ("street straße hood ghetto graffiti skate basketball sport ball court training gym sweat schweiß fitness bridge brücke concrete beton",
                ["graffiti", "skateboard", "basketball court", "street basketball", "street dance", "breakdance", "train station",
                 "bridge at night", "concrete", "brutalist architecture", "stairs", "alley", "boxing", "gym workout", "sweat close up"]),
    "retro": ("retro vintage old alt vhs 80s 90s film analog tv fernseher arcade cassette kassette y2k",
              ["vhs footage", "old film", "retro arcade", "tv static", "film burn", "vintage car", "cassette tape", "old tv",
               "polaroid", "1990s home video"]),
    "feuer": ("fire feuer flame flamme hot heiß burn brennen explosion spark funken energy energie hell hölle",
              ["fire", "flames", "sparks", "explosion", "smoke bomb", "burning paper", "fire in slow motion", "embers"]),
    "reise": ("travel reise country land asia asien cambodia kambodscha thailand vietnam japan beach strand palm palme island insel temple tempel miami",
              ["temple", "jungle temple", "rice fields", "tuk tuk", "street food market", "palm trees", "beach", "tropical island",
               "drone shot city", "airplane window", "boat on river", "floating market", "monks walking"]),
}
IDEA_VOCAB = sorted({t for _, (_, ts) in IDEA_THEMES.items() for t in ts})
_IDEA_HUB = {}
IDEA_STOP = set("""video videos footage background backgrounds stock 4k hd uhd free nature landscape abstract
beautiful view scene shot clip motion movement outdoor outdoors day light color colors blue green red white black
the and of a in on with people person man woman men women slow""".split())


def related_terms(term, hits, n=3):
    """2–6 Suchbegriffe, die zum Begriff passen UND gutes Material liefern: kuratierte Liste + Schlagwörter der Treffer
    (nur, was mehrfach vorkommt). Mit Bild-KI nach Bedeutungsnähe (CLIP-Text) und abwechslungsreich ausgewählt."""
    term = (term or "").strip()
    words = set(re.findall(r"\w+", term.lower()))
    if not words:
        return []

    def ok(w):
        w = w.strip().lower()
        ws = set(w.split())
        return len(w) >= 3 and w not in IDEA_STOP and not ws <= words and w != term.lower() and len(ws) <= 3
    cnt = {}
    for c in hits or []:
        for tag in str(c.get("tags") or "").lower().split(","):
            tag = tag.strip()
            if ok(tag):
                cnt[tag] = cnt.get(tag, 0) + 1
    tags = [t for t, k in sorted(cnt.items(), key=lambda x: -x[1]) if k >= 2][:15]
    cands = list(dict.fromkeys([t for t in IDEA_VOCAB if ok(t)] + tags))
    def match(w, trig):                                  # „autorennen“ → auto, „streetrace“ → race; nicht „diamond“ → mond
        return w in trig or any(len(t) >= 4 and (w.startswith(t) or w.endswith(t)) for t in trig)
    score = {th: sum(1 for w in words if match(w, trig.split())) for th, (trig, _) in IDEA_THEMES.items()}
    hit = sorted((th for th in score if score[th]), key=lambda th: -score[th])
    themed = {t for th in hit for t in IDEA_THEMES[th][1]}
    m = clip_ready()
    if m and cands:
        try:
            with _CLIP_LOCK:
                q = m.texts([term])[0]
                E = m.texts(cands)
                if _IDEA_HUB.get("_k") != tuple(cands):
                    S = E @ E.T                                  # „Allerwelts“-Wörter (money, fire …) sind jedem nah:
                    S.fill_diagonal_(-1.0)                       # um ihre mittlere Nähe zu den Nachbarn bereinigen (CSLS)
                    _IDEA_HUB.clear()
                    _IDEA_HUB.update({t: float(v) for t, v in zip(cands, S.topk(min(10, len(cands) - 1), dim=1).values.mean(1))})
                    _IDEA_HUB["_k"] = tuple(cands)
            sim = [2 * float(x) - _IDEA_HUB.get(t, 0.0) for t, x in zip(cands, E @ q)]
            out = []
            while len(out) < n:                              # nah am Begriff, aber nicht fünfmal dasselbe
                best, bv = None, -9.0
                for k, t in enumerate(cands):
                    if t in out:
                        continue
                    red = max((float(E[k] @ E[cands.index(o)]) for o in out), default=0.0)
                    v = sim[k] + (0.12 if t in themed else 0.0) + (0.04 if t in tags else 0.0) - 0.5 * max(0.0, red - 0.75)
                    if v > bv:
                        best, bv = t, v
                if best is None:
                    break
                out.append(best)
            return out
        except Exception as e:
            logline("Begriffs-Ideen (Bild-KI): %r" % e)
    rnd = random.Random(term.lower())
    pool = []
    for th in hit:                                       # bestes Thema zuerst, darin gemischt
        ms = [t for t in IDEA_THEMES[th][1] if ok(t) and t not in pool]
        rnd.shuffle(ms)
        pool += ms
    out = list(dict.fromkeys(tags[:1] + pool + tags[1:]))
    if not out:
        out = [t for t in IDEA_VOCAB if ok(t)]
        rnd.shuffle(out)
    return out[:n]
