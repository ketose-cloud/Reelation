# ---------------------------------------------------------------- Welcher Effekt passt wohin? (v2.91)
# Nachricht 27.12.: „man hat noch das Gefühl, dass der einfach irgendwas macht“ – selbst setzen will er die Stellen aber nicht. Bisher zählte nur der
# Takt: Das Bild spielte weder bei der Stelle noch beim Effekt eine Rolle. Jetzt wird jede Einstellung gemessen (was bewegt sich, wie viel vom Bild, wie viele
# Umrisse, ruhige Flächen, Haut, Farben) und der Song an jedem Schnitt (Drop, Taktanfang, wird es lauter). Eine Stelle braucht beides.
# Sein gutes Beispiel ist Wasser, das ins nächste Bild fließt: überall Bewegung und Struktur → Datamosh.
PASST_ARTEN = ("mosh", "riss", "punkte", "zeichen", "brechung", "bewegung", "dreiton", "akzente")
# Neue Effekte anhängen: Schlüssel in PASST_ARTEN und hier eine Regel fn(m, vor) → (Punkte 0…1, Grund in ein paar Worten); m/vor = bild_mass()
PASST_REGEL = {"akzente": lambda m, vor: akz_bild(m, vor)}
PASST_AB = 0.34             # so gut muss ein Bild zum Effekt passen, sonst bleibt die Stelle frei


def bild_mass(p):
    """Eine Einstellung in Zahlen (alle 0…1), steht danach im Rezept. None, wenn sie sich nicht lesen lässt."""
    at = [os.path.basename(p["path"]), round(p["start"], 2), round(p["L"], 2)]
    if (p.get("mass") or {}).get("at") == at and "frueh" in p["mass"]:
        return p["mass"]
    np = lazy_import("numpy", ["numpy"])
    crop, S, fps = p["c"].get("crop"), 96, 10
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + "fps=%d,scale=%d:%d:flags=area,format=rgb24" % (fps, S, S)
    r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, p["start"]), "-t", "%.2f" % min(3.0, max(0.5, p["L"] * p.get("speed", 1.0))), "-i", p["path"],
                        "-an", "-vf", vf, "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    n = len(r) // (S * S * 3)
    if n < 3:
        return None
    a = np.frombuffer(r[:n * S * S * 3], np.uint8).reshape(n, S, S, 3).astype(np.float32) / 255.0
    y = a @ np.array((.299, .587, .114), np.float32)
    lo, hi = np.percentile(y, 4), np.percentile(y, 96)
    y = np.clip((y - lo) / max(.18, hi - lo), 0, 1)          # der Look zieht den Kontrast später ohnehin auf
    k = lambda x: x.reshape(x.shape[0], 12, 8, 12, 8).mean((2, 4))
    d = k(np.abs(np.diff(y, axis=0)))                        # Bewegung je Kachel (12×12)
    wo = np.clip((d - .012) / .03, 0, 1)
    gx, gy = np.abs(np.diff(y, axis=2))[:, :-1], np.abs(np.diff(y, axis=1))[:, :, :-1]
    g = np.pad(gx + gy, ((0, 0), (0, 1), (0, 1)))
    st = k(g)
    m = a[n // 2]
    satt = m.max(-1) - m.min(-1)
    haut = float(_skin_mask((m * 255).astype(np.uint8)).mean())
    ymid = y[n // 2]
    hoch = np.clip((np.abs(ymid - .5) - .2) / .2, 0, 1)
    bunt = m.reshape(-1, 3)[satt.ravel() > .18]
    p["mass"] = {"at": at, "breit": round(float(wo.mean()), 3), "stark": round(float(np.clip(np.percentile(d, 92) / .12, 0, 1)), 3),
                 "struktur": round(float(np.clip(st.mean() / .11, 0, 1)), 3), "ruhig": round(float((st[n // 2] < .022).mean()), 3),
                 "haut": round(haut if .02 < haut < .5 else 0.0, 3), "umriss": round(float(hoch.mean() * min(1.0, 3.2 * min((ymid < .5).mean(), (ymid >= .5).mean()))), 3),
                 "hell": round(float(m.mean()), 3), "frueh": round(float(np.clip((np.percentile(d[:14], 92, axis=(1, 2)) - .01) / .03, 0, 1).mean()), 3), "farbe": [round(float(v), 3) for v in (bunt.mean(0) if len(bunt) > 180 else m.mean((0, 1)))],
                 "satt": round(float(satt.mean()), 3), "ende": [round(float(v), 3) for v in a[-1].mean((0, 1))], "anfang": [round(float(v), 3) for v in a[0].mean((0, 1))]}
    return p["mass"]


def passt_bild(art, m, vor=None):
    """Wie gut trägt dieses Bild den Effekt (0…1)? vor = Maße der Einstellung davor. → (Punkte, warum)"""
    if not m:
        return 0.3, ""
    halb = lambda x, a, b: min(1.0, max(0.0, (x - a) / float(b - a)))
    if art in PASST_REGEL:
        return PASST_REGEL[art](m, vor)
    if art == "mosh":                                     # das neue Bild malt mit den Farben des alten: es muss sich viel bewegen, das alte braucht Struktur
        fluss = .75 * halb(m["breit"], .08, .6) + .25 * m["stark"]
        if not vor:
            return fluss * .8, "viel Bewegung"
        kontrast = halb(sum(abs(x - z) for x, z in zip(m["anfang"], vor["ende"])), .06, .5)
        x = (.45 * fluss + .3 * halb(vor["struktur"], .15, .7) + .25 * kontrast) * (.35 + .65 * halb(vor["hell"], .05, .16))
        return x * (.6 + .4 * halb(fluss, .1, .4)), "viel Bewegung" if fluss > .5 else "ganz andere Farben" if kontrast > .5 else "viele Details"
    if art == "riss":                                     # braucht eine große ruhige Fläche UND etwas, das davor stehen bleibt
        r = m["ruhig"]
        return halb(r, .12, .38) * (1 - .8 * halb(r, .72, .95)) * (1 - .4 * m["breit"]), "große ruhige Fläche"
    if art == "bewegung":                                 # etwas bewegt sich vor einem ruhigen Bild; wackelt alles, leuchtet alles
        return m["stark"] * (1 - .85 * halb(m["breit"], .35, .8)) * halb(m["breit"], .02, .12), "bewegt sich vor ruhigem Bild"
    if art == "brechung":
        g = halb(m["haut"], .03, .15) * (1 - .7 * halb(m["struktur"], .6, .95))     # warme Hauswände und Holz haben auch Hautfarbe, aber überall Kanten
        return (.25 + .75 * g) * (.6 + .4 * halb((vor or m)["struktur"], .15, .6)) * (1 - .5 * halb(m["breit"], .5, .9)), "Haut im Bild" if g > .4 else ""
    if art == "dreiton":
        return halb(m["umriss"], .12, .5) * (1 - .4 * halb(m["struktur"], .5, 1)), "klare Umrisse"
    if art == "zeichen":
        return .72 * halb(m["struktur"], .3, .9) * (.6 + .4 * halb(m["hell"], .1, .4)), "viele Details"
    return .85 * halb(m["umriss"], .08, .4) * halb(m["struktur"], .12, .4) * (1 - .6 * halb(m["hell"], .45, .8)), "Licht vor dunklem Grund"      # punkte


def song_schub(path, start, total):
    """→ Funktion Bildnummer → wie viel lauter der Song genau dort wird (0…1; Bass zählt doppelt)."""
    try:
        np = lazy_import("numpy", ["numpy"])
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.3f" % start, "-t", "%.3f" % (total + 1), "-i", path, "-vn", "-ac", "1", "-ar", "6000", "-f", "f32le", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        x = np.frombuffer(r[:len(r) // 800 * 800], np.float32)
        if len(x) < 12000:
            return lambda f: 0.0
        bass = np.convolve(x, np.ones(40) / 40, "same")
        e = np.cumsum(np.concatenate(([0.0], (x.astype(np.float64) ** 2 + 2 * bass.astype(np.float64) ** 2))))

        def schub(f):
            i = int(f * 200)
            u = lambda a, b: (e[min(len(e) - 1, max(0, b))] - e[min(len(e) - 1, max(0, a))]) / 7200.0 + 1e-6
            return min(1.0, max(0.0, 10 * math.log10(u(i, i + 7200) / u(i - 7200, i)) / 6.0)) if 7200 <= i < len(x) - 3000 else 0.0
        return schub
    except Exception as e:  # noqa
        logline("Song-Schub: %r" % e)
        return lambda f: 0.0


def passt_mass(picks, grid, drop, o):
    """Alles, was bild- und songseitig zählt → note(art, f) = (Punkte, Bild-Punkte, warum) für einen Einsatz auf Bild f."""
    with ThreadPoolExecutor(4) as ex:
        M = list(ex.map(bild_mass, picks))
    F = [0]
    for p in picks:
        F.append(F[-1] + int(round(p["L"] * 30)))
    song, downs = o.get("song") or {}, [b * 30 for b in (grid or {}).get("downs") or []]
    schub = song_schub(song["path"], float(song.get("start") or 0), F[-1] / 30.0) if song.get("path") else lambda f: 0.0
    D = float(drop or 0) * 30

    def note(art, f):
        i = next((k for k in range(len(picks)) if F[k] <= f < F[k + 1]), len(picks) - 1)
        if F[i + 1] - F[i] < 14 and i + 1 < len(picks):       # nur ein Blitz lang zu sehen: es zählt, was danach kommt
            i += 1
        neu = i and picks[i]["path"] != picks[i - 1]["path"]
        b, warum = passt_bild(art, M[i], M[i - 1] if neu else None)
        s = schub(f)
        takt = bool(downs) and min(abs(f - d) for d in downs) <= 4
        am = D > 0 and abs(f - D) <= 12
        song_ = min(1.0, .45 + .15 * takt + .45 * am + .4 * s)
        grund = ["am Drop" if am else "Song wird lauter" if s > .4 else "Taktanfang" if takt else "", warum]
        return b * song_, b, " · ".join(x for x in grund if x)
    return note


def passt_farbe(art, picks, f):
    """Dreiton nimmt die Farbe, die im Clip steckt; die anderen haben mit „Szene“ schon ihre passende."""
    if art != "dreiton":
        return WIRK_FARBEN[art][0] if art in WIRK_FARBEN else None
    t = 0
    for p in picks:
        t += int(round(p["L"] * 30))
        if f < t:
            c, s = (p.get("mass") or {}).get("farbe") or (0, 0, 0), (p.get("mass") or {}).get("satt") or 0
            if s < .06:
                return "rot"
            import colorsys
            h = colorsys.rgb_to_hsv(*c)[0] * 360
            return "rot" if h < 14 or h >= 345 else "gold" if h < 65 else "gruen" if h < 165 else "blau" if h < 265 else "pink"
    return "rot"


def passt_plan(picks, grid, drop, note, w):
    """Ein Effekt fürs ganze Video, gesetzt nur, wo Bild und Song ihn tragen. w = {"auto": wievielter Vorschlag, …}; steht der Effekt für genau
    diese Schnitte schon fest, bleibt er (neuer Look = gleicher Effekt). → (Wahl fürs Rezept, Stellen)"""
    sig = zlib.crc32(json.dumps([[os.path.basename(p["path"]), round(p["start"], 2), round(p["L"], 3)] for p in picks]).encode())
    if w.get("sig") == sig and w.get("a") in PASST_ARTEN:
        art = w["a"]
    elif w.get("sig") == sig and w.get("reihe"):             # nochmal antippen = der nächstbeste; nach vieren wieder von vorn
        art = w["reihe"][int(w.get("auto") or 0) % len(w["reihe"])]
    else:
        zuletzt = [x for x in (load_json(CFG, {}).get("last") or {}).get("passt") or [] if x in PASST_ARTEN][-2:]
        L = []
        for a in PASST_ARTEN:
            st = mosh_stellen(picks, grid, drop, "passt", None if a == "mosh" else (a, WIRK_FARBEN[a][0]), lambda f, a=a: note(a, f))
            v = [note(a, s[3][0] if a == "akzente" else s[0])[0] for s in st]
            L.append((max(v or [0]) + .25 * sum(sorted(v)[:-1]) / max(1, len(v) - 1) - .05 * zuletzt.count(a), a))
        L.sort(reverse=True)
        logline("PASSEND: " + ", ".join("%s %.2f" % (a, x) for x, a in L))
        w = {"auto": 0, "reihe": [a for _, a in L[:4]]}
        art = w["reihe"][0]
        try:                                                 # die letzten beiden zählen beim nächsten Video etwas weniger, sonst sieht jedes gleich aus
            c = load_json(CFG, {})
            c.setdefault("last", {})["passt"] = (zuletzt + [art])[-2:]
            save_json(CFG, c)
        except Exception:
            pass
    wahl = None if art == "mosh" else (art, WIRK_FARBEN[art][0])
    st = mosh_stellen(picks, grid, drop, "passt", wahl, lambda f: note(art, f))
    farbe = passt_farbe(art, picks, st[0][0]) if st else None
    if wahl and art != "akzente":                            # Akzente enden von selbst nach einer halben Sekunde
        F = [0]
        for p in picks:
            F.append(F[-1] + int(round(p["L"] * 30)))

        def bis(a, b):                                       # an einem Schnitt aufhören, wenn der nächste Clip den Effekt nicht mehr trägt
            return next((f for f in F if a + 40 <= f < b and note(art, f)[1] < PASST_AB), b)
        st = [(a, bis(a, b), (art, farbe), g) for a, b, _, g in st]
    return {"a": art, "c": farbe, "auto": int(w.get("auto") or 0), "sig": sig, "reihe": w.get("reihe") or [art]}, st
