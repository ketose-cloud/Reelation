# ---------------------------------------------------------------- Gleiche Songs erkennen (v3.3)
# „eine Erkennung, dass wir die Songs, wo ich das Video schon benutzt habe, irgendwie zusammentut und erkennt, was gleich ist“,
# „immer zusammennehmen, bzw. die aktuellere Datei, wenn ich einen Song neu hinzufüge“ (V2, Remix, neuer Master):
# ein Eintrag je Song. Erkannt am Ton (derselbe Song in einer anderen Datei oder in einem Clip), bei Fassungen auch am Namen,
# weil ein Remix in anderem Tempo am Ton nicht zu erkennen ist. Der Eintrag spielt die zuletzt geladene Datei.
# Alles passiert beim Lesen: Das Song-Gedächtnis auf der Platte bleibt je Datei, ein Irrtum kann also keinen Text verderben.
GLEICH_DATEI = os.path.join(HOME, "songs_gleich.json")
GLEICH_BILDER = os.path.join(HOME, "gleich")          # Klangbilder, rund 0,5 MB je Song
GLEICH_VER = 1
GLEICH_AB = 0.42         # Übereinstimmung eines 8-s-Stücks: gleiche Musik 0,45–1,0 (auch mit Hall und Rauschen), fremde bis 0,32, nur ähnliche Drums bis 0,45
GLEICH_SONG = 0.5        # zwei Songs sind Fassungen voneinander, wenn so viel vom kürzeren im anderen vorkommt
GLEICH = {"rechnet": False, "nr": 0}
_GL_WACH = threading.Event()


def gleich_dateien():
    """Was in der Song-Liste stehen kann: [(id, ist Clip)] – von jedem Namen nur die neueste Datei, wie die Liste selbst."""
    return [(x["id"], False) for x in _songs_roh()] + [(x["id"], True) for x in _aufnahmen_roh()]


FASSUNG = re.compile(r"\b(v(er(sion)?)?\s*\d+([.,]\d+)*|(re)?master(ed|ing)?\s*\d*|(re)?mix(down|ed)?\s*\d*|final\s*\d*|demo\s*\d*|edit|rough|"
                     r"bounce\s*\d*|instrumental|acapella|kopie|copy|neu|neue|alt|sped up|slowed|clean|explicit|fassung\s*\d*)\b")


def gleich_name(name):
    """Songname ohne Fassung: „Neumann V2“, „Neumann (Master 3)“ und „Neumann Remix“ sind alle „neumann“."""
    n = re.sub(r"[^a-z0-9äöüß.,]+", " ", os.path.splitext(name)[0].lower())
    k = re.sub(r"[^a-z0-9äöüß]+", " ", FASSUNG.sub(" ", n)).strip()
    return k or n.strip()


def gleich_bild(path):
    """Klangbild einer Datei: 50 Zeilen je Sekunde, 32 Tonhöhen-Bänder, ohne Lautstärke und Klangfärbung (Handy-Mikro, Master)."""
    import wave
    np = lazy_import("numpy", ["numpy"])
    wav = os.path.join(TMP, "gl_%s.wav" % uuid.uuid4().hex[:8])
    try:
        run_ff(["-i", path, "-vn", "-t", "900", "-ac", "1", "-ar", "8000", "-c:a", "pcm_s16le", wav])
        with wave.open(wav, "rb") as w:
            x = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    finally:
        try:
            os.remove(wav)
        except OSError:
            pass
    n, h = 512, 160
    k = (len(x) - n) // h
    if k < 300 or float(np.abs(x).max()) < 0.003:        # unter 6 s oder still
        return None
    S = np.empty((k, n // 2 + 1), np.float32)
    for i in range(0, k, 4000):                          # in Stücken, sonst braucht ein langer Clip viel Speicher
        ix = np.arange(n)[None, :] + h * np.arange(i, min(k, i + 4000))[:, None]
        S[i:i + 4000] = np.abs(np.fft.rfft(x[ix] * np.hanning(n)[None, :], axis=1))
    ed = np.geomspace(150, 3600, 33) / 8000 * n
    B = np.stack([S[:, int(a):max(int(a) + 1, int(b))].mean(axis=1) for a, b in zip(ed, ed[1:])], axis=1)
    L = np.log(B + float(np.median(B)) * 0.1 + 1e-5)
    glatt = np.ones(75) / 75
    rand = np.convolve(np.ones(k), glatt, "same")
    L = L - np.stack([np.convolve(L[:, i], glatt, "same") / rand for i in range(32)], axis=1)
    return (L / (L.std(axis=0) + 1e-6)).astype(np.float32)


def gleich_paar(a, b, clip):
    """Läuft a in b? (Klangbilder) → None oder {"l": [[von, bis, Versatz]], "p": Punkte}; Zeit in b = Zeit in a + Versatz.
    a wird in 8-s-Stücken (alle 4 s) gesucht; mehrere Stücke mit demselben Versatz sind ein Lauf, ein einzelner Treffer zählt nicht."""
    np = lazy_import("numpy", ["numpy"])
    if a is None or b is None:
        return None
    n, h = min(400, len(a)), 200
    if len(b) < n:
        return None
    N = 1 << int(np.ceil(np.log2(len(b) + n)))
    F = np.fft.rfft(b, N, axis=0)
    sq = np.concatenate([[0], np.cumsum((b.astype(np.float64) ** 2).sum(axis=1))])
    norm = sq[n:] - sq[:-n]
    laeufe = []
    for i in range(0, len(a) - n + 1, h):
        c = a[i:i + n]
        r = np.fft.irfft((F * np.conj(np.fft.rfft(c, N, axis=0))).sum(axis=1), N)[:len(b) - n + 1] / np.sqrt((c ** 2).sum() * norm + 1e-3)
        j = int(r.argmax())
        if r[j] < GLEICH_AB:
            continue
        t, off, p = i / 50.0, (j - i) / 50.0, float(r[j])
        for z in laeufe:
            if abs(z[2] - off) <= 0.07 and t <= z[1] + h / 50.0:      # ein Stück dazwischen darf fehlen (Rede drüber)
                z[1], z[3], z[4] = t + n / 50.0, z[3] + p, z[4] + 1
                break
        else:
            laeufe.append([t, t + n / 50.0, off, p, 1])
    kurz = len(a) < n + h                                # Clip unter 12 s: ein Stück, dafür deutlicher
    laeufe = [z for z in laeufe if (z[4] >= (2 if clip else 3)) or (clip and kurz and z[3] >= 0.55)]
    if not laeufe:
        return None
    if not clip:                                         # Song gegen Song: der größte Teil muss mit EINEM Versatz durchlaufen. Zwei
        haupt = max(laeufe, key=lambda z: z[3])[2]       # Songs auf demselben Beat springen dagegen von Schleife zu Schleife
        if sum(z[1] - z[0] for z in laeufe if abs(z[2] - haupt) <= 0.07) < GLEICH_SONG * min(len(a), len(b)) / 50.0:
            return None
    return {"l": [[round(x, 2) for x in z[:3]] for z in sorted(laeufe)], "p": round(sum(z[3] for z in laeufe), 2)}


def gleich_rechnen(halt=lambda: False):
    """Alles vergleichen, was noch nicht verglichen ist. halt() → True: Pause, nächstes Mal geht es dort weiter."""
    d = load_json(GLEICH_DATEI, {})
    if d.get("ver") != GLEICH_VER:
        d = {"ver": GLEICH_VER, "paare": {}}
    P, D = d["paare"], gleich_dateien()
    da = {s for s, _ in D}
    alt = len(P)
    P = {k: v for k, v in P.items() if set(k.split("|")) <= da}
    offen = []
    for i, (a, ca) in enumerate(D):
        for b, cb in D[:i]:                              # Songs stehen vorn: a ist der Clip, sobald einer dabei ist
            if "%s|%s" % (a, b) not in P and "%s|%s" % (b, a) not in P:
                offen.append((a, b, ca))
    if not offen:
        if len(P) != alt:
            save_json(GLEICH_DATEI, {"ver": GLEICH_VER, "paare": P})
        return True
    bilder, t0, neu = {}, time.time(), 0

    def bild(s):
        if s not in bilder:
            np = lazy_import("numpy", ["numpy"])
            v = os.path.join(SONGS, s) + ".preview.wav"
            v = v if os.path.isfile(v) else os.path.join(SONGS, s)
            c = os.path.join(GLEICH_BILDER, s + ".npy")
            try:                                         # einmal je Datei rechnen: So ist ein neuer Song in 1–2 s verglichen
                if os.path.isfile(c) and os.path.getmtime(c) >= os.path.getmtime(os.path.join(SONGS, s)):
                    bilder[s] = np.load(c).astype(np.float32)
                else:
                    bilder[s] = gleich_bild(v)
                    if bilder[s] is not None:
                        os.makedirs(GLEICH_BILDER, exist_ok=True)
                        np.save(c, bilder[s].astype(np.float16))
            except Exception:                            # Clip ohne Ton
                bilder[s] = None
        return bilder[s]
    for f in os.listdir(GLEICH_BILDER) if os.path.isdir(GLEICH_BILDER) else []:
        if f[:-4] not in da:
            os.remove(os.path.join(GLEICH_BILDER, f))
    fertig = True
    for a, b, clip in offen:
        if halt():
            fertig = False
            break
        try:
            r = gleich_paar(bild(a), bild(b), clip)
        except Exception as e:  # noqa
            logline("GLEICHE SONGS: %s gegen %s ging nicht (%r)" % (a, b, e))
            r = None
        P["%s|%s" % (a, b)] = r
        if r:
            neu += 1
            logline("GLEICHER SONG: %s = %s · %s · Punkte %.1f" % (song_key(a)[1], song_key(b)[1], ", ".join(
                "%.1f–%.1f s ab %.1f s" % (x, y, x + o) for x, y, o in r["l"][:4]), r["p"]))
    save_json(GLEICH_DATEI, {"ver": GLEICH_VER, "paare": P})
    if neu:
        GLEICH["nr"] += 1
    logline("GLEICHE SONGS: %d Vergleiche in %.0f s, %d Treffer%s" % (len(offen), time.time() - t0, neu, "" if fertig else " (Pause)"))
    return fertig


def gleich_loop():
    """Im Hintergrund: kurz nach dem Start und nach jedem Laden. Wartet, solange etwas gebaut oder erkannt wird."""
    time.sleep(6)
    laeuft = lambda: any(j.state == "running" for j in list(JOBS.values()))  # noqa
    while True:
        _GL_WACH.clear()
        try:
            GLEICH["rechnet"] = True
            while not (not laeuft() and gleich_rechnen(laeuft)):
                time.sleep(5)
        except Exception as e:  # noqa
            logline("GLEICHE SONGS: ging nicht (%r)" % e)
        GLEICH["rechnet"] = False
        _GL_WACH.wait()


def _gl_kette(l1, l2):
    """a → b und b → c hintereinander: Läufe von a nach c."""
    out = []
    for a, b, o in l1:
        for a2, b2, o2 in l2:
            x, y = max(a, a2 - o), min(b, b2 - o)
            if y - x > 1:
                out.append([x, y, o + o2])
    return out


def gleich_zu(roh=None):
    """{id: (Kopf, [[von, bis, Versatz]])} – wer in der Liste unter wem steht. Der Kopf ist die zuletzt geladene Song-Datei,
    ohne Song-Datei der längste Clip. Ohne Läufe (Remix in anderem Tempo) gehört es nur dem Namen nach zusammen."""
    P = load_json(GLEICH_DATEI, {}).get("paare") or {}
    songs, clips = roh or (_songs_roh(), _aufnahmen_roh())
    dabei, zu = [], {}                                   # dabei: (id, Name ohne Fassung oder None bei Clips)

    def paar(a, b):
        r = P.get("%s|%s" % (a, b))
        if r:
            return r["p"], r["l"]
        r = P.get("%s|%s" % (b, a))
        return (r["p"], [[x + o, y + o, -o] for x, y, o in r["l"]]) if r else None
    for x, nm in [(x, gleich_name(x["name"])) for x in sorted(songs, key=lambda x: -x["neu"])] + \
                 [(x, None) for x in sorted(clips, key=lambda x: -(x.get("dur") or 0))]:
        best = None
        for y, ny in dabei:
            r = paar(x["id"], y) or ((0, []) if nm and nm == ny else None)
            if r and (best is None or r[0] > best[0]):
                best = (r[0], y, r[1])
        if best:
            y = best[1]
            k, weiter = zu.get(y, (y, None))
            direkt = paar(x["id"], k) if k != y else None
            zu[x["id"]] = (k, direkt[1] if direkt else best[2] if weiter is None else _gl_kette(best[2], weiter))
        dabei.append((x["id"], nm))
    return zu


def _gl_schieben(iv, laeufe):
    """Zeitspannen aus einem Clip in Song-Zeit – nur, was dort überwiegend mitläuft."""
    out = []
    for a, b in iv if laeufe else []:
        r = max(laeufe, key=lambda r: min(b, r[1]) - max(a, r[0]))
        x, y = max(a, r[0] - 4), min(b, r[1] + 4)        # Läufe sind auf rund 4 s genau
        if y - x > 0.5 * (b - a) and x + r[2] >= -0.5:
            out.append([round(max(0.0, x + r[2]), 2), round(y + r[2], 2)])
    return out


def gleich_liste(songs, clips):
    """Songs und Clips für die Auswahl: wer dazugehört, bekommt „zu“, sein Kopf zählt alle Textstellen zusammen."""
    zu = gleich_zu((songs, clips))
    alle = {x["id"]: x for x in songs + clips}
    for i, (k, laeufe) in zu.items():
        x, kopf = alle[i], alle.get(k)
        if not kopf:
            continue
        x["zu"] = k
        da = _gl_schieben(x["stellen"], laeufe)
        for a, b in da:
            kopf["stellen"] = stelle_dazu(kopf["stellen"], a, b)
        kopf["mehr"] = kopf.get("mehr", 0) + len(x["stellen"]) - len(da)    # Stellen, die es so nur in der anderen Fassung gibt
        kopf["t"] = max(kopf["t"], x["t"])
    return songs, clips


def gleich_text(sid):
    """Text, den dieselbe Musik in einer anderen Datei schon hat, in der Zeit dieser Datei: (Zeilen, fertige Bereiche)."""
    zu = gleich_zu()
    kopf, eigen = zu.get(sid, (sid, [[0, 1e6, 0.0]]))
    lines, cov = [], []
    for i in [kopf] + [x for x, (k, _) in zu.items() if k == kopf]:
        if i == sid:
            continue
        laeufe = zu[i][1] if i in zu else [[0, 1e6, 0.0]]
        d = lyrics_load(i)[1]
        for a, b, o in laeufe:
            for a2, b2, o2 in eigen:                     # erst in Song-Zeit, dann in die Zeit dieser Datei
                von, bis, s = max(a + o, a2 + o2), min(b + o, b2 + o2), o - o2
                if bis - von < 1:
                    continue
                for l in d["lines"]:
                    if l["s"] + o >= von - 4 and l["e"] + o <= bis + 4 and l["s"] + s >= -0.1:
                        n = dict(l, s=max(0.0, l["s"] + s), e=l["e"] + s)
                        if l.get("w"):
                            n["w"] = [w + s for w in l["w"]]
                        lines.append(n)
                cov += [[max(x + o, von - 4) - o2, min(y + o, bis + 4) - o2] for x, y in d["covered"]
                        if min(y + o, bis + 4) - max(x + o, von - 4) > 0.5]
    return lines, cov


def gleich_dazu(sid, d):
    """Song-Gedächtnis fürs Anzeigen ergänzen: eigener Text gewinnt immer, dazu kommt nur, was an der Stelle noch fehlt."""
    try:
        lines, cov = gleich_text(os.path.basename(str(sid or "")))
    except Exception as e:  # noqa
        logline("GLEICHE SONGS: Text holen ging nicht (%r)" % e)
        return d
    if not lines:
        return d
    d = dict(d, lines=list(d["lines"]))
    for l in lines:
        m = (l["s"] + l["e"]) / 2
        if any(a <= m <= b for a, b in d["covered"]) or any(min(l["e"], k["e"]) - max(l["s"], k["s"]) > 0.3 * (l["e"] - l["s"]) for k in d["lines"]):
            continue
        d["lines"].append(l)
    d["covered"] = _merge_iv(d["covered"] + [[max(0, a), b] for a, b in cov])
    return d
