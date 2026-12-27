# ---------------------------------------------------------------- Tech-Video (v2.68)
# Bericht 25.12. 22:37 + Beispielbild: „ich arbeite in Ableton und in FL Studio … damit du mir solche Ansichten bauen kannst“.
# Hier: Projektdateien lesen (.als = gepacktes XML, .flp = Ereignis-Strom), Spuren Rollen geben (Kick, Bass, Melodie …), das Projekt
# auf den fertigen Song legen und am Ende Bild + Ton packen. Gezeichnet wird im Fenster (skript/83_….js).
# Alle Zeiten sind Sekunden ab Projekt-Anfang; Songzeit = Projektzeit · k + off.
STUDIO = os.path.join(HOME, "studio")
STUDIO_VER = 1                 # hochzählen, wenn die Leser mehr können: gespeicherte Projekte werden dann neu gelesen
ST_ROLLEN = ("drums", "bass", "akkorde", "melodie", "fx", "stimme", "aus")
ST_ARTEN = [                   # Reihenfolge zählt: „TRIANGLE + OPEN HAT“ ist ein Hat, „808 Kick“ eine Kick, „+bass“ ein Bass
    ("drums", "kick", r"kick|\bkik\b|bass ?drum|\bbd\b"),
    ("drums", "snare", r"snare|\bsnr\b|clap|\brim|snap|\bsd\b"),
    ("drums", "hat", r"hi ?-?hats?\b|\bhats?\b|open ?hat|\bhh\b|cymbal|crash|\bride\b|shaker|tambourine"),
    ("bass", "", r"808|\bbass|\bsub\b|reese|subbass"),
    ("drums", "perc", r"perc|\btoms?\b|conga|bongo|cowbell|triangle|woodblock|\bdrum"),
    ("fx", "", r"\bs?fx\b|riser|sweep|impact|effect|noise|uplifter|downlifter|transition|reverse|sirene?\b"),
]
ST_STIMME = r"_rec\b|\brec\b|\bvox\b|voc|stimme|gesang|\bmain ?\d*\b|\bads?\b|ad ?-?libs?|\bhook\b|\bverse\b|\bdoubles?\b|acapella"
ST_FARBE = {"drums": "#ff5a1f", "bass": "#3b6cff", "akkorde": "#12a594", "melodie": "#a24bff", "fx": "#e0a100", "stimme": "#e8348b", "aus": "#8a8a8a"}


def _st_name(s):
    """Lesbarer Spurname: ohne Ableton-Nummer, Kit-Kennungen und Tonart-Klammern („+808 - King [C] - @kit_“ → „808 - King“)."""
    s = re.sub(r"\s*-?\s*@[\w.]+_(?=\s|$)|^@[^\s_]+_|^@\S+\s*-\s*|\s*\[[A-G][#b]?m?\]", "", str(s or "").strip()).strip(" +-_")
    return re.sub(r"\s+", " ", s.replace("_", " "))[:48] or "Spur"


def _st_rolle(sp, gruppe=""):
    """(Rolle, Schlagzeug-Art) aus Name, Sample-Ordner, Gruppe und – wenn das nichts sagt – aus den Tönen selbst."""
    name, pfad = sp["name"].lower(), sp.get("pfad", "").lower().replace("\\", "/")
    g = gruppe.lower()
    if not sp["midi"] and (re.search(ST_STIMME, name) or re.search(ST_STIMME, g)):
        return "stimme", ""
    for text in (name, "/".join(pfad.split("/")[-2:-1])):
        for rolle, art, m in ST_ARTEN:
            if text and re.search(m, text):
                return rolle, art
    if not sp["midi"]:
        return ("aus", "") if re.fullmatch(r"audio( [\d ]*(\[.*)?)?", name) else ("fx", "")   # namenlose Spur = geparkte Datei
    n = sp["noten"]
    if not n:
        return "aus", ""
    if re.search(r"drum|percussion", g) and len({x[2] for x in n}) <= 2:
        return "drums", "perc"
    tief = sorted(x[2] for x in n)[len(n) // 2]
    if re.search(r"\bbass|808", g) or tief < 43:
        return "bass", ""
    zugleich = collections.Counter(round(x[0], 2) for x in n)
    return ("akkorde", "") if len(n) / len(zugleich) >= 1.9 else ("melodie", "")


GM_ART = {35: "Kick", 36: "Kick", 37: "Rim", 38: "Snare", 39: "Clap", 40: "Snare", 42: "Hi-Hat", 44: "Hi-Hat", 46: "Open Hat", 49: "Crash", 51: "Ride", 57: "Crash"}


def _st_fertig(app, titel, bpm, takt, spuren, zeit, ende):
    """Gemeinsamer Schluss beider Leser: Schläge → Sekunden, Rollen, Reihenfolge. spuren: Zeiten noch in Vierteln."""
    aus = []
    for s in spuren:
        sp = {"name": _st_name(s["name"]), "pfad": s.get("pfad", ""), "midi": bool(s["midi"]), "farbe": s.get("farbe") or "",
              "noten": sorted([round(zeit(a), 4), round(max(0.02, zeit(a + d) - zeit(a)), 4), int(k), int(v)] for a, d, k, v in s["noten"]),
              "clips": [[round(zeit(a), 3), round(zeit(b), 3)] for a, b in sorted(s["clips"])]}
        if not sp["noten"] and not sp["clips"]:
            continue
        sp["rolle"], sp["art"] = _st_rolle(sp, s.get("gruppe", ""))
        if s.get("stumm"):
            sp["rolle"] = "aus"
        del sp["pfad"]
        aus.append(sp)
    if not aus:
        raise UserError("In dem Projekt liegt nichts in der Anordnung (Arrangement). Session-Clips kann ich nicht zeigen.")
    letzte = max([x[0] + x[1] for s in aus if s["midi"] for x in s["noten"]] or [0])
    for s in aus:                                         # Reste hinter dem Song (geparkte Aufnahmen) und Einzeldateien ohne Namen
        if letzte and not s["midi"] and s["clips"] and s["clips"][0][0] > letzte + 1:
            s["rolle"] = "aus"
    for s in aus:                                         # drei Mal „Vital“ → Vital 1, 2, 3
        gleich = [x for x in aus if x["name"] == s["name"]]
        if len(gleich) > 1:
            for i, x in enumerate(gleich):
                x["name"] = "%s %d" % (x["name"], i + 1)
    ordnung = {r: i for i, r in enumerate(ST_ROLLEN)}
    arten = {"kick": 0, "snare": 1, "hat": 2, "perc": 3, "": 4}
    aus.sort(key=lambda s: (ordnung[s["rolle"]], arten[s["art"]]))
    for i, s in enumerate(aus):
        s["id"] = i
    zaehler, nenner = takt
    je = zaehler * 4.0 / nenner
    da = [s for s in aus if s["rolle"] != "aus"] or aus
    dauer = max([x[0] + x[1] for s in da for x in s["noten"]] + [c[1] for s in da if not s["midi"] for c in s["clips"]] + [0.1])
    takte, schlaege, b = [], [], 0.0
    while b <= ende + je and len(schlaege) < 6000:
        if abs(b / je - round(b / je)) < 1e-6:
            takte.append(round(zeit(b), 4))
        schlaege.append(round(zeit(b), 4))
        b += 4.0 / nenner
    return {"ver": STUDIO_VER, "app": app, "name": titel, "bpm": round(bpm, 2), "takt": [zaehler, nenner], "dauer": round(dauer, 3),
            "takte": takte, "schlaege": schlaege, "spuren": aus}


def _st_zeit(punkte):
    """Tempo-Verlauf [(Viertel, BPM)] (dazwischen gerade Linien wie in Ableton) → Funktion Viertel → Sekunden."""
    p = [(0.0, punkte[0][1])] + [(b, v) for b, v in punkte if b > 0]
    for i in range(len(punkte)):                          # Wert genau bei 0, wenn der Verlauf davor beginnt
        if punkte[i][0] <= 0:
            p[0] = (0.0, punkte[i][1])
    summe = [0.0]

    def stueck(b0, v0, b1, v1, b):
        if b1 <= b0 or abs(v1 - v0) < 1e-6:
            return (b - b0) * 60.0 / v0
        m = (v1 - v0) / (b1 - b0)
        return 60.0 / m * math.log((v0 + m * (b - b0)) / v0)
    for (b0, v0), (b1, v1) in zip(p, p[1:]):
        summe.append(summe[-1] + stueck(b0, v0, b1, v1, b1))
    ab = [x[0] for x in p]

    def zeit(b):
        i = max(0, bisect.bisect_right(ab, b) - 1)
        if i + 1 < len(p):
            return summe[i] + stueck(p[i][0], p[i][1], p[i + 1][0], p[i + 1][1], b)
        return summe[i] + (b - p[i][0]) * 60.0 / p[i][1]
    return zeit


ALS_FARBEN = ("#ff94a6 #ffa529 #cc9927 #f7f47c #bffb00 #1aff2f #25ffa8 #5cffe8 #8bc5ff #5480e4 #92a7ff #d86ce4 #e553a0 #ffffff #ff3636 #f66c03 #99724b "
              "#fff034 #87ff67 #3dc300 #00bfaf #19e9ff #10a4ee #007dc0 #886ce4 #b677c6 #ff39d4 #d0d0d0").split()


def als_lesen(roh, titel):
    """Ableton Live (ab 8): Spuren mit allen Tönen und Clips der Anordnung."""
    import gzip
    import xml.etree.ElementTree as ET
    if roh[:2] == b"\x1f\x8b":
        with gzip.GzipFile(fileobj=io.BytesIO(roh)) as g:
            roh = g.read(600 * 1024 ** 2 + 1)
        if len(roh) > 600 * 1024 ** 2:
            raise UserError("Das Projekt ist zu groß zum Lesen.")
    if b"<!DOCTYPE" in roh[:2000] or b"<!ENTITY" in roh[:2000]:
        raise UserError("Das ist kein Ableton-Projekt.")
    live = ET.fromstring(roh).find("LiveSet")
    if live is None or live.find("Tracks") is None:
        raise UserError("Das ist kein Ableton-Projekt.")

    def wert(e, weg, d=None):
        x = e.find(weg) if e is not None else None
        return x.get("Value", d) if x is not None else d
    haupt = live.find("MainTrack")
    haupt = live.find("MasterTrack") if haupt is None else haupt
    tempo = haupt.find(".//Mixer/Tempo") if haupt is not None else None
    bpm = float(wert(tempo, "Manual", 120))
    ziel = tempo.find("AutomationTarget").get("Id") if tempo is not None and tempo.find("AutomationTarget") is not None else None
    kurve = [(0.0, bpm)]
    for env in haupt.iter("AutomationEnvelope") if haupt is not None else ():
        if ziel and wert(env, ".//PointeeId") == ziel:
            k = [(float(x.get("Time")), float(x.get("Value"))) for x in env.iter("FloatEvent")]
            kurve = k or kurve
    ts = int(float(wert(haupt, ".//Mixer/TimeSignature/Manual", 201)))
    takt = (ts % 99 + 1, 2 ** (ts // 99))
    zeit = _st_zeit(kurve)
    namen, stumm, eltern = {}, {}, {}
    for t in live.find("Tracks"):
        i = t.get("Id")
        nm = wert(t, "Name/UserName", "")                # leer = Ableton stellt selbst die Spurnummer davor („16-808“)
        namen[i] = nm or re.sub(r"^\d+-", "", wert(t, "Name/EffectiveName", ""))
        stumm[i] = wert(t, "./DeviceChain/Mixer/Speaker/Manual", "true") == "false"
        eltern[i] = wert(t, "TrackGroupId", "-1")
    spuren, ende = [], 0.0
    for t in live.find("Tracks"):
        if t.tag not in ("MidiTrack", "AudioTrack"):
            continue
        g, weg, aus = eltern[t.get("Id")], [], stumm[t.get("Id")]
        while g in namen and len(weg) < 12:
            weg.append(namen[g])
            aus, g = aus or stumm[g], eltern[g]
        farbe = wert(t, "Color") or wert(t, "ColorIndex")
        sp = {"name": namen[t.get("Id")], "gruppe": weg[0] if weg else "", "midi": t.tag == "MidiTrack", "stumm": aus, "noten": [], "clips": [],
              "farbe": ALS_FARBEN[int(farbe) % len(ALS_FARBEN)] if (farbe or "").isdigit() else ""}
        sample = t.find(".//DeviceChain/Devices//SampleRef/FileRef/Path")
        if sample is not None and sp["midi"]:
            sp["pfad"] = sample.get("Value", "")
        for c in t.findall("./DeviceChain/MainSequencer//ArrangerAutomation/Events/*"):
            if c.tag not in ("MidiClip", "AudioClip") or wert(c, "Disabled") == "true":
                continue
            a, b = float(wert(c, "CurrentStart", 0)), float(wert(c, "CurrentEnd", 0))
            if b - a < 0.02:
                continue
            sp["clips"].append((a, b))
            ende = max(ende, b)
            if c.tag == "AudioClip":
                continue
            l0, l1, rel = (float(wert(c, "Loop/" + k, 0)) for k in ("LoopStart", "LoopEnd", "StartRelative"))
            laenge = l1 - l0
            fenster, x, von = [], a, l0 + rel             # (Clip-Zeit ab, Inhalt von, Inhalt bis)
            if wert(c, "Loop/LoopOn") == "true" and laenge > 0.01:
                while x < b - 1e-6 and len(fenster) < 4000:
                    fenster.append((x, von, min(l1, von + b - x)))
                    x += max(0.01, l1 - von)
                    von = l0
            else:
                fenster.append((a, von, von + b - a))
            for kt in c.iter("KeyTrack"):
                ton = int(float(wert(kt, "MidiKey", 60)))
                for n in kt.iter("MidiNoteEvent"):
                    if n.get("IsEnabled") == "false":
                        continue
                    p, d, v = float(n.get("Time")), float(n.get("Duration")), float(n.get("Velocity", 100))
                    for x, von, bis in fenster:
                        if von - 1e-6 <= p < bis - 1e-6:
                            sp["noten"].append((x + p - von, max(0.01, min(d, bis - p)), ton, v))
        pads = {}
        for br in t.iter("DrumBranch"):                   # Drum Rack: jedes Pad wird eine eigene Spur
            r = wert(br, ".//BranchInfo/ReceivingNote")
            if r is not None:
                pads.setdefault(128 - int(float(r)), wert(br, "Name/EffectiveName", "") or wert(br, "Name/UserName", ""))
        spuren += _st_pads(sp, pads)
    return _st_fertig("Ableton Live", titel, kurve[0][1] if len(kurve) == 1 else bpm, takt, spuren, zeit, ende)


def _st_pads(sp, pads):
    """Ein Schlagzeug auf einer Spur (Drum Rack, FPC) → je Klang eine Spur, sonst wären Kick und Hat nicht zu unterscheiden."""
    toene = {n[2] for n in sp["noten"]}
    if not pads and len(toene) > 1 and re.search(r"drum|\bfpc\b|\bkit\b|battery", sp["name"].lower()) and all(k in GM_ART for k in toene):
        pads = GM_ART
    if not pads or len(toene) < 2:
        if len(toene) == 1 and pads.get(next(iter(toene))):
            sp["name"] = pads[next(iter(toene))]
        return [sp]
    je = {}
    for n in sp["noten"]:
        nm = pads.get(n[2]) or "Drum %d" % n[2]
        je.setdefault(nm, dict(sp, name=nm, gruppe="drums", pfad="", noten=[]))["noten"].append(n)
    return list(je.values())


def _flp_ereignisse(b):
    p, n = 0, len(b)
    while p < n:
        i = b[p]
        p += 1
        if i < 64 or i == 172:                            # 172 hat trotz seiner Nummer nur ein Byte
            s = 1
        elif i < 128:
            s = 2
        elif i < 192:
            s = 4
        else:
            s = sh = 0
            while p < n:
                x = b[p]
                p += 1
                s |= (x & 127) << sh
                sh += 7
                if x < 128:
                    break
        if p + s > n:
            return
        yield i, b[p:p + s]
        p += s


def _flp_schritt(b):
    """Länge eines Playlist-Eintrags (je nach FL-Version 32, 60, 80, 88 … Bytes): die kleinste, bei der überall die Marke 20480 steht."""
    for s in range(32, 260, 4):
        if len(b) % s == 0 and all(b[k + 4:k + 6] == b"\x00\x50" for k in range(0, len(b), s)):
            return s
    return 0


def flp_lesen(roh, titel):
    """FL Studio (ab 12): Kanäle mit den Tönen aller Patterns, wie sie in der Playlist liegen; Audio-Clips als Balken."""
    if roh[:4] != b"FLhd" or len(roh) < 22:
        raise UserError("Das ist kein FL-Studio-Projekt.")
    ppq = struct.unpack("<H", roh[12:14])[0] or 96
    p = 8 + struct.unpack("<I", roh[4:8])[0]
    if roh[p:p + 4] != b"FLdt":
        raise UserError("Das ist kein FL-Studio-Projekt.")
    kan, pat, listen, spurname = {}, {}, {}, {}
    ch, pn, arr, mixer, spur, bpm, takt, unicode_ = None, 0, 0, False, 0, 0.0, [4, 4], False

    def text(b):
        t = b.decode("utf-16-le", "replace") if unicode_ else b.decode("latin-1")
        return t.split("\0")[0].strip()
    for i, b in _flp_ereignisse(roh[p + 8:]):
        v = int.from_bytes(b, "little") if len(b) <= 4 else 0
        if i == 199:
            unicode_ = int((re.findall(rb"\d+", b) or [b"0"])[0]) >= 12 or b"\0" in b[1:4]
        elif i == 156:
            bpm = v / 1000.0
        elif i == 66 and not bpm:
            bpm = float(v)
        elif i in (17, 18):
            takt[i - 17] = v or 4
        elif i == 236:
            mixer = True
        elif i == 64:
            ch = v
            kan.setdefault(ch, {"name": "", "typ": 0, "an": 1, "pfad": "", "farbe": ""})
        elif i == 65:
            pn = v
        elif i == 224:
            pat.setdefault(pn, []).extend(struct.unpack_from("<IHHIHHBBBBBBBB", b, k) for k in range(0, len(b) - 23, 24))
        elif i == 99:
            arr, spur = v, 0
        elif i == 233:
            listen[arr] = b
        elif i == 238:
            spur += 1
        elif i == 239:
            spurname[(arr, spur)] = text(b)
        elif ch is not None and not mixer and ch in kan:
            k = kan[ch]
            if i == 21:
                k["typ"] = v
            elif i == 0:
                k["an"] = v
            elif i == 128:
                k["farbe"] = "#%02x%02x%02x" % (v & 255, v >> 8 & 255, v >> 16 & 255)
            elif i == 203 or (i in (192, 201) and not k["name"]):
                k["name"] = text(b) or k["name"]
            elif i == 196:
                k["pfad"] = text(b)
    arr = max(listen, key=lambda a: len(listen[a])) if listen else 0
    liste = listen.get(arr) or b""
    sch = _flp_schritt(liste)
    if not sch:
        raise UserError("In der Playlist dieses Projekts liegt nichts (oder die FL-Version kenne ich noch nicht).")
    bpm = bpm or 120.0
    spuren, ende = {}, 0.0
    for o in range(0, len(liste), sch):
        pos, _, was, lang, spur, _ = struct.unpack_from("<IHHIHH", liste, o)
        a, laenge = pos / ppq, lang / ppq
        ende = max(ende, a + laenge)
        if was < 20480:                                   # Audio-Clip (Automation bleibt weg)
            k = kan.get(was)
            if not k or k["typ"] != 4 or not k["an"]:
                continue
            nr = 499 - spur
            stimme = re.search(ST_STIMME, (k["name"] + " " + k["pfad"].split("/")[-1]).lower())
            key = ("spur", nr) if stimme else ("ton", was)
            nm = "Vocals" if stimme else k["name"]
            s = spuren.setdefault(key, {"name": nm, "midi": False, "noten": [], "clips": [], "farbe": k["farbe"], "pfad": k["pfad"],
                                        "gruppe": "vox" if stimme else ""})
            s["clips"].append((a, a + laenge))
            continue
        von, bis = struct.unpack_from("<II", liste, o + 24) if sch >= 32 else (0xFFFFFFFF, 0xFFFFFFFF)
        von = 0 if von in (0xFFFFFFFF, 0xBF800000) else von
        dabei = set()
        for n in pat.get(was - 20480, []):
            d, c = n[0] - von, n[2]
            k = kan.get(c)
            if not k or not k["an"] or d < 0 or d >= lang:
                continue
            s = spuren.setdefault(("kanal", c), {"name": k["name"], "midi": True, "noten": [], "clips": [], "farbe": k["farbe"], "pfad": k["pfad"]})
            s["noten"].append((a + d / ppq, min(n[3] or ppq / 8.0, lang - d) / ppq, n[4], n[11]))
            if c not in dabei:
                dabei.add(c)
                s["clips"].append((a, a + laenge))
    fertig = []
    stimmen = [k for k in spuren if k[0] == "spur"]
    for k, s in spuren.items():
        if k[0] == "spur" and len(stimmen) > 1:
            s["name"] = "Vocals %d" % (sorted(stimmen).index(k) + 1)
        fertig += _st_pads(s, {})
    return _st_fertig("FL Studio", titel, bpm, tuple(takt), fertig, _st_zeit([(0.0, bpm)]), ende)


def studio_lesen(pfad, name):
    """.als, .flp oder ein .zip, in dem eins davon liegt."""
    with open(pfad, "rb") as f:
        roh = f.read()
    titel = os.path.splitext(os.path.basename(name))[0]
    if roh[:4] == b"PK\x03\x04":
        import zipfile
        with zipfile.ZipFile(io.BytesIO(roh)) as z:
            drin = [i for i in z.infolist() if i.filename.lower().endswith((".als", ".flp")) and "/Backup/" not in i.filename
                    and not os.path.basename(i.filename).startswith("._") and i.file_size < 600 * 1024 ** 2]
            if not drin:
                raise UserError("In dem ZIP liegt kein Ableton- oder FL-Projekt.")
            i = max(drin, key=lambda i: i.date_time)
            roh, titel = z.read(i), os.path.splitext(os.path.basename(i.filename))[0]
    try:
        return flp_lesen(roh, titel) if roh[:4] == b"FLhd" else als_lesen(roh, titel)
    except UserError:
        raise
    except Exception as e:
        logline("TECH Datei nicht lesbar: %s %r" % (name, e))
        raise UserError("„%s“ konnte ich nicht lesen. Ist es ein Ableton- (.als) oder FL-Projekt (.flp)?" % os.path.basename(name))


def studio_kurven(path):
    """Einsatz-Kurven des Songs in drei Lagen (unten, Mitte, oben), 100 Werte je Sekunde."""
    import wave
    np = lazy_import("numpy", ["numpy"])
    wav = os.path.join(TMP, "env_%s.wav" % uuid.uuid4().hex[:8])
    try:
        run_ff(["-i", path, "-vn", "-ac", "1", "-ar", "22000", "-c:a", "pcm_s16le", wav])
        with wave.open(wav, "rb") as wf:
            x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    finally:
        if os.path.isfile(wav):
            os.remove(wav)
    n, hop = 1024, 220
    x = np.concatenate([np.zeros(n // 2, np.float32), x, np.zeros(n, np.float32)])      # Fenstermitte = Zeitpunkt
    k, fen, S = (len(x) - n) // hop, np.hanning(n).astype(np.float32), []
    for a in range(0, k, 2000):
        idx = np.arange(n)[None, :] + hop * np.arange(a, min(k, a + 2000))[:, None]
        S.append(np.log1p(30 * np.abs(np.fft.rfft(x[idx] * fen, axis=1))).astype(np.float32))
    S = np.concatenate(S)
    hz = 22000 / n
    out = []
    for lo, hi in ((25, 160), (160, 4000), (5000, 11000)):
        f = np.maximum(0, np.diff(S[:, int(lo / hz):int(hi / hz) + 1], axis=0, prepend=S[:1, int(lo / hz):int(hi / hz) + 1])).sum(axis=1)
        out.append(f)
    return np.stack(out)


def _st_norm(f):
    np = lazy_import("numpy", ["numpy"])
    f = f - np.convolve(f, np.ones(61) / 61, mode="same")
    return (f / (f.std() + 1e-6)).clip(-2, 6).astype(np.float32)


ST_LAG = -0.004                 # gemessene Verzögerung der Einsatz-Kurve gegen den echten Anschlag


def studio_legen(pr, kurven, songbpm=0.0):
    """Wo liegt das Projekt im fertigen Song? Einsätze der Noten gegen Einsätze im Ton, je Lage. → {off, k, z, sicher}
    z = Abstand der besten Stelle vom Rest (in Streuungen); Wiederholungen (Loops) entscheidet der einfachere Versatz."""
    np = lazy_import("numpy", ["numpy"])
    lage = {"kick": (1.0, .5, .1), "snare": (.1, 1.0, .5), "hat": (0, .1, 1.0), "perc": (0, .5, .4)}
    N = kurven.shape[1]
    ton = np.stack([_st_norm(f) for f in kurven])
    beste = []
    ks = [1.0]
    if songbpm > 20:
        q = pr["bpm"] / songbpm
        while q > 1.42:
            q /= 2
        while q < 0.71:
            q *= 2
        if abs(q - 1) > 0.006:
            ks.append(q)                                  # Song wurde schneller oder langsamer exportiert
    for k in ks:
        M = int(pr["dauer"] * k * 100) + 100
        zug = np.zeros((3, M), np.float32)
        for s in pr["spuren"]:
            if s["rolle"] in ("aus", "stimme", "fx") or not s["noten"]:
                continue
            g = lage.get(s["art"]) or ((1.0, .3, 0) if s["rolle"] == "bass" else (.05, .7, .2))
            for t, _, _, v in s["noten"]:
                i = int(round(t * k * 100))
                if 0 <= i < M:
                    for j in range(3):
                        zug[j, i] = max(zug[j, i], g[j] * (0.4 + 0.6 * min(1, v / 100)))
        if zug.max() <= 0:
            return {"off": 0.0, "k": 1.0, "z": 0.0, "sicher": False}
        kern = np.exp(-0.5 * (np.arange(-4, 5) / 1.6) ** 2)
        n = 1 << int(np.ceil(np.log2(N + M)))
        c = np.zeros(n)
        for j in range(3):
            if zug[j].max() > 0:
                f = np.convolve(zug[j], kern, mode="same")
                c += np.fft.irfft(np.fft.rfft(ton[j], n) * np.conj(np.fft.rfft(f - f.mean(), n)), n) / (np.sqrt((f ** 2).sum()) + 1e-6)
        c = np.concatenate([c[-M:], c[:N]])               # Index i → Versatz (i − M) / 100
        off = (np.arange(len(c)) - M) / 100.0
        dabei = np.minimum(N, off * 100 + M) - np.maximum(0, off * 100)      # gemeinsame Länge
        c = np.where(dabei >= min(N, M) * 0.35, c, c.min())
        streu = 1.4826 * np.median(np.abs(c - np.median(c))) + 1e-6
        z = (c - np.median(c)) / streu
        takt = (pr["takte"][1] - pr["takte"][0]) * k if len(pr["takte"]) > 1 else 2.0
        gipfel = [i for i in np.argsort(z)[::-1][:400] if z[i] >= z.max() * 0.93]
        best = max(gipfel, key=lambda i: z[i] / z.max() + (0.05 if abs(off[i]) < 0.08 else 0.02 if abs(off[i] / takt - round(off[i] / takt)) * takt < 0.03 else 0))
        i = best + int(np.argmax(c[max(0, best - 3):best + 4])) - min(3, best)
        fein = 0.0
        if 0 < i < len(c) - 1:
            a, m, b = c[i - 1], c[i], c[i + 1]
            fein = float(0.5 * (a - b) / (a - 2 * m + b)) if a - 2 * m + b < 0 else 0.0
        beste.append((float(z[i]), float(off[i] + max(-1, min(1, fein)) / 100.0 - ST_LAG), k))
    z, o, k = max(beste, key=lambda x: x[0] - (1.5 if x[2] != 1.0 else 0))
    return {"off": round(o, 3), "k": round(k, 6), "z": round(z, 1), "sicher": z >= (4.2 if k == 1.0 else 6)}      # an vier echten Songs: richtig 5,3–10, falsches Projekt 2,4–3,0


def studio_pfad(sid):
    os.makedirs(STUDIO, exist_ok=True)
    return os.path.join(STUDIO, song_key(sid)[0] + ".json")


def studio_stand(sid):
    """Gemerktes Projekt zum Song (oder None). Kann der Leser inzwischen mehr, wird die aufgehobene Datei neu gelesen."""
    p = studio_pfad(sid)
    d = load_json(p, None)
    if d and d.get("projekt", {}).get("ver") != STUDIO_VER and d.get("datei"):
        q = os.path.join(STUDIO, os.path.basename(d["datei"]))
        try:
            neu = studio_lesen(q, d.get("datname") or q)
            alt = {s["name"]: s for s in d["projekt"]["spuren"] if s.get("hand")}
            for s in neu["spuren"]:
                if s["name"] in alt:
                    s.update({x: alt[s["name"]][x] for x in ("rolle", "art", "hand")})
            d["projekt"] = neu
            save_json(p, d)
        except Exception as e:
            logline("TECH Projekt neu lesen: %r" % e)
    return d


def studio_setzen(sid, tmp, name, bpm=0.0):
    """Projektdatei zum Song: lesen, auf den Song legen, merken."""
    sp = os.path.join(SONGS, os.path.basename(str(sid or "")))
    if not os.path.isfile(sp):
        raise UserError("Erst einen Song wählen.")
    pr = studio_lesen(tmp, name)
    t0 = time.time()
    lage = studio_legen(pr, studio_kurven(sp), bpm)
    p = studio_pfad(sid)
    datei = os.path.basename(p)[:-5] + (os.path.splitext(name)[1].lower()[:5] or ".als")
    shutil.copyfile(tmp, os.path.join(STUDIO, datei))
    d = {"projekt": pr, "datei": datei, "datname": os.path.basename(name), "lage": lage, "auto": dict(lage)}
    save_json(p, d)
    logline("TECH Projekt: %s · %s BPM · %d Spuren · %d Töne · Versatz %+.3f s · Tempo ×%.4f · z %.1f%s (%.1f s)" % (
        pr["app"], pr["bpm"], len(pr["spuren"]), sum(len(s["noten"]) for s in pr["spuren"]), lage["off"], lage["k"], lage["z"],
        "" if lage["sicher"] else " · UNSICHER", time.time() - t0))
    record_event({"type": "studio", "app": pr["app"], "spuren": [[s["name"], s["rolle"], s["art"], len(s["noten"])] for s in pr["spuren"]][:60], "lage": lage})
    return d


def studio_aendern(b):
    """Von Hand: Versatz, Rolle je Spur, Projekt entfernen."""
    p = studio_pfad(b.get("song"))
    if b.get("weg"):
        for d in ([load_json(p, {}).get("datei")] if os.path.isfile(p) else []):
            if d and os.path.isfile(os.path.join(STUDIO, os.path.basename(d))):
                os.remove(os.path.join(STUDIO, os.path.basename(d)))
        if os.path.isfile(p):
            os.remove(p)
        return {}
    d = load_json(p, None)
    if not d:
        return {}
    if b.get("off") is not None:
        d["lage"] = dict(d["lage"], off=round(float(b["off"]), 3), hand=1)
    for i, r in (b.get("rollen") or {}).items():
        rolle, _, art = str(r).partition(":")
        if rolle in ST_ROLLEN and str(i).isdigit():
            for s in d["projekt"]["spuren"]:
                if s["id"] == int(i):
                    s.update(rolle=rolle, art=art if art in ("kick", "snare", "hat", "perc") else "", hand=1)
    save_json(p, d)
    return d


def studio_ton(sid, a, b):
    """Song-Stelle in Stereo (44,1 kHz) – für Spektrum, Vektor und Pegel im Bild."""
    sp = os.path.join(SONGS, os.path.basename(str(sid or "")))
    if not os.path.isfile(sp):
        raise UserError("Song nicht gefunden.")
    p = os.path.join(TMP, "tech_%s.wav" % uuid.uuid4().hex[:8])
    try:
        run_ff(["-ss", "%.3f" % max(0, a), "-t", "%.3f" % max(0.2, min(200.0, b - a)), "-i", sp, "-vn", "-ac", "2", "-ar", "44100", "-c:a", "pcm_s16le", p])
        with open(p, "rb") as f:
            return f.read()
    finally:
        if os.path.isfile(p):
            os.remove(p)


def studio_bild(o):
    """H.264 aus dem Fenster unverändert übernehmen und als Rec. 709 kennzeichnen."""
    return ["-c:v", "copy", "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=%d"
            % (1 if o.get("voll") else 0)]


def studio_pruefen(o):
    """v2.80: Kommt das Bild so in der Datei an, wie das Fenster es gemalt hat? (Safari hat 5:4 schon einmal schräg gespeichert.)"""
    roh = os.path.join(motor_dir(), os.path.basename(str(o.get("roh") or "")))
    if not os.path.isfile(roh):
        return {"ok": False, "ab": "Datei fehlt"}
    fps, mp4 = int(o.get("fps") or 60), roh + ".mp4"
    try:
        run_ff(["-r", str(fps), "-f", "h264", "-i", roh] + studio_bild(o) + [mp4])
        ab = motor_probe(mp4, o, fps)
    except (RuntimeError, OSError, ValueError) as e:
        logline("TECH-VIDEO: Prüfung ging nicht (%r)" % e)
        return {"ok": True, "ab": None}
    finally:
        if os.path.isfile(mp4):
            os.remove(mp4)
    logline("TECH-VIDEO: Datei gegen Vorschau, Abweichung %.1f" % ab)
    if ab > 14:
        os.remove(roh)
    return {"ok": bool(ab <= 14), "ab": round(float(ab), 1)}


def studio_bauen(job):
    """Das Bild kommt fertig aus dem Fenster (H.264) – hier kommt der Ton in voller Güte dazu."""
    o = job.opts
    song = o.get("song") or {}
    sp = os.path.join(SONGS, os.path.basename(str(song.get("id") or "")))
    roh = os.path.join(motor_dir(), os.path.basename(str(o.get("roh") or "")))
    if not os.path.isfile(sp) or not os.path.isfile(roh):
        raise UserError("Song oder Bild fehlt. Bau das Video nochmal.")
    fps, n, s0 = int(o.get("fps") or 60), int(o.get("n") or 0), float(song.get("start") or 0)
    L = n / float(fps)
    name = "%s_tech_%s.mp4" % (slug(os.path.splitext(song_key(song.get("id"))[1])[0]), time.strftime("%Y%m%d-%H%M%S"))
    out = os.path.join(OUT, name)
    job.say("Ton dazu …", 94)
    run_ff(["-r", str(fps), "-f", "h264", "-i", roh, "-ss", "%.3f" % s0, "-t", "%.3f" % L, "-i", sp, "-map", "0:v", "-map", "1:a", "-af", mini_ton(L),
            *studio_bild(o), "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-t", "%.3f" % L, "-movflags", "+faststart", out])
    os.remove(roh)
    save_recipe(name, {"tech": {k: o.get(k) for k in ("song", "fmt", "ansicht", "farbe", "dreh", "text", "titel", "fps", "clips", "regler")}, "segs": [], "sources": []})
    save_json(base_paths(out)[1], {"tech": 1, "captions": o.get("captions") or [], "capstyle": {}, "lofi": "aus"})
    job.files.append({"file": name, "name": "Tech-Video", "label": str(o.get("ansicht") or "")})
    job.file = name
    record_event({"type": "tech", "song": song.get("id"), "L": round(L, 2), "fmt": o.get("fmt"), "ansicht": o.get("ansicht"), "farbe": o.get("farbe"),
                  "text": bool(o.get("text")), "fps": fps, "sek": o.get("sek")})
    job.say("Fertig", 100)


def studio_clip(cid):
    """Eigenes Video für den Stil „Spur“: Adresse und Bilder-Verzeichnis, damit das Fenster es Bild für Bild lesen kann."""
    p = own_path(str(cid or ""))
    if not p:
        return {"error": "Den Clip gibt es nicht mehr."}
    try:
        ix = mp4_index(p)
    except (struct.error, KeyError, IndexError, OSError) as e:
        logline("TECH-VIDEO: Clip nicht lesbar (%r)" % e)
        ix = None
    if not ix or not ix["desc"]:
        return {"error": "Dieses Video lässt sich nicht direkt lesen."}
    return {"url": "/own/" + urllib.parse.quote(os.path.basename(p)), "ix": ix}


PUNKTE_VER = 1


def studio_punkte(cid):
    """v2.84: Markante Stellen (Ecken) im Clip, von Bild zu Bild verfolgt: {F: [je Bild [[Nummer, x, y] …]]}, x und y 0 … 1. Höchstens die ersten 60 s.
    Gleiche Nummer = gleiche Stelle. Harris-Ecken auf 240 Punkten Breite, zugeordnet wird die nächste Ecke; einmal je Clip, danach aus der Datei."""
    p = own_path(str(cid or ""))
    if not p:
        return {"error": "Den Clip gibt es nicht mehr."}
    ziel = os.path.join(STUDIO, "punkte_%s_%d.json" % (re.sub(r"\W", "", str(cid)), PUNKTE_VER))
    alt = load_json(ziel, None)
    if alt:
        return alt
    np = lazy_import("numpy", ["numpy"])
    t0, probe = time.time(), media_probe(p)
    bw, bh = probe[0], probe[1]
    if probe[4] in (90, 270, -90):
        bw, bh = bh, bw
    k = 240.0 / max(bw, bh)
    w, h = max(48, int(bw * k) // 2 * 2), max(48, int(bh * k) // 2 * 2)
    pr = subprocess.Popen([FFMPEG, "-hide_banner", "-loglevel", "error", "-t", "60", "-i", p, "-an", "-vsync", "0", "-vf", "scale=%d:%d:flags=area,format=gray" % (w, h),
                           "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    Z, F, alt, nr = 10, [], [], 2181000
    gw, gh = w // Z, h // Z

    def weich(a):                                          # Mittel über 5 × 5
        for ax in (0, 1):
            c = np.cumsum(np.pad(a, [(3, 2) if i == ax else (0, 0) for i in (0, 1)], mode="edge"), axis=ax)
            a = (np.take(c, range(5, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 5), ax)) / 5
        return a
    try:
        while True:
            roh = pr.stdout.read(w * h)
            if len(roh) < w * h:
                break
            a = np.frombuffer(roh, np.uint8).reshape(h, w).astype(np.float32)
            gy, gx = np.gradient(a)
            A, B, C = weich(gx * gx), weich(gy * gy), weich(gx * gy)
            r = A * B - C * C - .05 * (A + B) ** 2
            r[:6], r[-6:], r[:, :6], r[:, -6:] = 0, 0, 0, 0
            # beste Ecke je Feld, die 60 stärksten zählen
            q = r[:gh * Z, :gw * Z].reshape(gh, Z, gw, Z).transpose(0, 2, 1, 3).reshape(-1, Z * Z)
            i, v = q.argmax(1), q.max(1)
            frei = [(float(f % gw * Z + i[f] % Z), float(f // gw * Z + i[f] // Z)) for f in np.argsort(-v)[:60] if v[f] > 50]
            neu = []
            for n, x, y in alt:
                if not frei:
                    break
                j = min(range(len(frei)), key=lambda j: (frei[j][0] - x) ** 2 + (frei[j][1] - y) ** 2)
                if (frei[j][0] - x) ** 2 + (frei[j][1] - y) ** 2 < 36:
                    e = frei.pop(j)
                    neu.append((n, x + (e[0] - x) * .5, y + (e[1] - y) * .5))
            for e in frei:
                nr += 1
                neu.append((nr, e[0], e[1]))
            alt = neu
            F.append([[n, round((x + .5) / w, 4), round((y + .5) / h, 4)] for n, x, y in neu])
    finally:
        pr.stdout.close()
        pr.kill()
        pr.wait()
    r = {"F": F}
    os.makedirs(STUDIO, exist_ok=True)
    save_json(ziel, r)
    logline("TECH-VIDEO: %d Bilder verfolgt in %.1f s" % (len(F), time.time() - t0))
    return r


def run_studio(job):
    logline("=== TECH-VIDEO === " + json.dumps({k: v for k, v in job.opts.items() if k != "captions"}, ensure_ascii=False)[:500])
    job_wache(job)
    try:
        studio_bauen(job)
        job.state, job.progress = "done", 100
    except JobCancel:
        job.state, job.error = "cancelled", "Abgebrochen."
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:  # noqa
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Fehler: %s" % e
    logline("ERGEBNIS: " + (job.error or "Fertig: %s" % job.file))
