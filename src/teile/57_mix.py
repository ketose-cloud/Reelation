# ---------------------------------------------------------------- Mix (v2.94)
# Nachricht 28.12.: „Datamosh wird an Stellen eingesetzt, wo es einfach dämlich ist … so eine Mix-Funktion wäre geil, jetzt ist es voll overwhelming, ein
# Haufen Effekte“. Im Bericht dazu: Datamosh lief 9,5 von 22 Sekunden, einmal 3,5 s am Stück und über den nächsten Schnitt hinweg.
# Jetzt: ein Knopf, viele kurze Momente. Wenige große Effekte (jeder höchstens einmal, da wo Bild und Song ihn tragen) und dazwischen Akzente,
# mit sauberem Bild dazwischen. Die Punkte stehen einzeln im Rezept (o.wirk.p), so lassen sie sich später auch von Hand ändern.
MIX_GROSS = ("mosh", "riss", "punkte", "zeichen", "brechung", "bewegung", "dreiton")
MIX_AB = 0.42                # so gut muss das Bild einen großen Effekt tragen; darunter gibt es dort höchstens einen Akzent
MIX_LANG = 45                # so viele Bilder dauert ein großer Effekt etwa, danach endet er auf einem Schlag oder Schnitt
MIX_LUFT = 34                # mindestens so viele Bilder ist es zwischen zwei Punkten sauber


def mosh_probe(p, vor):
    """Rechnet das Zerfließen von `vor` nach `p` klein vor und sieht nach, ob es etwas wird: Erkennt man das neue Motiv, sind die Farben noch die alten,
    ist es kein grauer oder schwarzer Brei? → 0…1 (steht danach im Rezept)."""
    ab = lambda x, t: round(max(0.0, x["start"] + t * x.get("speed", 1.0)), 2)
    at = [os.path.basename(vor["path"]), ab(vor, vor["L"] - .1), os.path.basename(p["path"]), ab(p, 0)]
    if (p.get("probe") or {}).get("at") == at and "gleich" in p["probe"]:
        return p["probe"]["w"]
    np = lazy_import("numpy", ["numpy"])
    n, g = 34, (288, 288)

    def ein(x, t):
        crop = x["c"].get("crop")
        return ["-ss", "%.2f" % t, "-i", x["path"]], (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + "fps=30,scale=%d:%d:flags=area,setsar=1" % g
    try:
        strom = mosh_strom(ein(vor, at[1]), [ein(p, at[3]) + (n,)], "malen", g[0], g[1], malen=True)
        r = [subprocess.run([FFMPEG, "-v", "quiet"] + q + ["-an", "-vf", vf + "scale=96:96:flags=area,format=rgb24", "-frames:v", str(n + 1), "-f", "rawvideo", "-"],
                            input=s, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
             for q, vf, s in ((["-f", "h264", "-i", "-"], "", strom), (ein(p, at[3])[0], ein(p, at[3])[1] + ",", None))]
        M, B = (np.frombuffer(x[:len(x) // 27648 * 27648], np.uint8).reshape(-1, 96, 96, 3).astype(np.float32) for x in r)
        w = mosh_note(M[1:], B)
        x = min(len(M), len(B)) - 1
        gleich = float(np.abs(M[0].mean((0, 1)) - B[x].mean((0, 1))).max()) < 26 and float(np.abs(M[0] - B[x]).mean()) < 48      # v3.8: drei Koala-Clips in Grün: der Übergang sah aus wie ein Clip in sich selbst
    except Exception as e:  # noqa
        logline("Datamosh-Probe: %s" % str(e)[-200:])
        w, gleich = 0.3, False
    p["probe"] = {"at": at, "w": round(w, 3), "gleich": gleich}
    return p["probe"]["w"]


def mosh_note(M, B):
    np = lazy_import("numpy", ["numpy"])
    K = [k for k in (20, 24, 28, 31) if k < min(len(M), len(B))]
    if not K:
        return 0.0

    def kanten(y):
        y = _w_kasten(_w_kasten(y, 1, 0), 1, 1)
        return np.stack([np.diff(y, axis=0)[:, :-1], np.diff(y, axis=1)[:-1]])
    halb = lambda x, a, b: min(1.0, max(0.0, (x - a) / float(b - a)))
    neu = weit = tief = 0.0
    for k in K:
        m, b = _fx_luma(M[k]), _fx_luma(B[k])
        x, y = kanten(m), kanten(b)
        neu += float((x * y).sum() / math.sqrt(float((x * x).sum() * (y * y).sum()) + 1e-3)) / len(K)
        weit += float(np.abs(M[k] - B[k]).mean()) / len(K)
        tief += float(np.percentile(m, 95) - np.percentile(m, 5)) / len(K)
    frueh = float(np.abs(M[min(10, len(M) - 1)] - M[0]).mean())       # passiert gleich am Schnitt etwas, oder steht das alte Bild erst mal nur da?
    return halb(neu, .1, .55) * halb(weit, 12, 34) * halb(tief, 45, 110) * (.5 + .5 * halb(frueh, 3, 14))


def mix_raster(picks, grid):
    """→ (Schnitte in Bildern, davon die zu einem anderen Clip, Schläge, Taktanfänge)"""
    F, fremd = [0], []
    for i, p in enumerate(picks):
        if i and p.get("wer", p.get("path")) != picks[i - 1].get("wer", picks[i - 1].get("path")):      # v3.13: im Schnittstudio ist jedes Stück ein eigener Clip
            fremd.append(F[-1])
        F.append(F[-1] + int(round(p["L"] * 30)))
    r = lambda k: [int(round(b * 30)) for b in (grid or {}).get(k) or []]
    return F, fremd, r("beats"), r("downs")


def mix_mosh_da(picks, F, fremd):
    """Schnitte, an denen Datamosh etwas zu tun hat: nicht dort, wo dasselbe Bild einfach weiterläuft (Schnittstudio, nur geteilt)."""
    return [f for f in fremd if not picks[F.index(f)].get("naht") and not picks[F.index(f)].get("selbst")]


def mix_bis(f, F, fremd, beats, lang=MIX_LANG):
    """Ein großer Effekt endet kurz darauf auf einem Schlag oder Schnitt – nie über den nächsten Clip hinweg, außer der kommt sofort."""
    N = F[-1]
    bis = next((x for x in fremd if x - f >= 24), N)
    x = [b for b in beats + F if f + 26 <= b <= f + lang + 21 and b <= bis] or [min(bis, f + lang)]
    e = min(x, key=lambda b: abs(b - f - lang))
    return N if N - e < 10 else e


def mix_ohne_akzente(acc, stellen):
    """Was ein Punkt trägt, braucht keine Kamera-Akzente obendrauf. Der volle Plan bleibt im Rezept, falls der Punkt später weg ist."""
    return [x for x in acc if not any(a - 8 <= x[0] * 30 <= b + 8 for a, b, _, _ in stellen)]


def mix_frei(o, picks=None):
    """Neu gemischt oder anderer Schnitt: Der neue Schnitt ist sauber (v2.98). Die alten Stellen passen dort nicht mehr; samt Effekten kommt die alte
    Fassung über „Frühere Fassungen“ zurück. Was auf behaltenen Clips liegt (`keep` in picks), wandert mit ihnen mit."""
    w = o.get("wirk")
    o.pop("_halt", None)
    if o.get("mosh") == "mix" and isinstance(w, dict):
        if picks:
            o["_halt"] = mix_halt(w.get("p"), picks)
        o["mosh"], o["wirk"] = "aus", None


def _mix_wer(p):
    return [os.path.basename(str(p.get("path"))), round(float(p.get("start") or 0), 2)]


def mix_halt(punkte, picks):
    """Effekte auf behaltenen Clips → [[Punkt, Clip, Clip davor, Abstand]]. Ein Übergang bleibt nur, wenn beide Clips bleiben, einer am Anfang oder Ende mit dem ersten bzw. letzten Clip."""
    F, _, _, _ = mix_raster(picks, None)
    aus = []
    for q in punkt_fenster(punkte):
        if q.get("e") or q["m"] == 0 and q.get("g") is None:
            if picks and picks[-1 if q.get("e") else 0].get("keep"):
                aus.append([q, None, None, 0])
            continue
        i = max(0, bisect.bisect_right(F, q["m"] + 2) - 1)
        if i >= len(picks) or not picks[i].get("keep"):
            continue
        schnitt = q.get("g") is None and i and abs(F[i] - q["m"]) <= 2
        if not schnitt or picks[i - 1].get("keep"):
            aus.append([q, _mix_wer(picks[i]), _mix_wer(picks[i - 1]) if schnitt else None, q["m"] - F[i]])
    return aus


def mix_wieder(halt, picks):
    """Gemerkte Effekte in den neuen Schnitt legen → Punkte fürs Rezept."""
    F, fremd, _, _ = mix_raster(picks, None)
    aus = []
    for q, wer, davor, ab in halt or []:
        q = dict(q)
        if wer:
            i = next((i for i, p in enumerate(picks) if _mix_wer(p) == wer and (not davor or i and _mix_wer(picks[i - 1]) == davor)), None)
            if i is None:
                continue
            weg, q["m"] = F[i] + ab - q["m"], F[i] + ab
            if q.get("t"):                                # liegt nur auf einem Teil: rückt mit dem Clip mit
                q["t"] = [None if x is None else max(0, x + weg) for x in q["t"]]
                q["g"], ende = q["m"], min([f for f in fremd if f > q["m"]] + [F[-1]])
                q["n"] = min(ende, q["t"][1] or ende) - q["m"]
            elif q.get("g") is not None:                  # liegt auf dem ganzen Clip, wie lang der auch jetzt ist
                q["g"] = q["m"] = max([0] + [f for f in fremd if f <= F[i]])
                q["n"] = min([f for f in fremd if f > q["m"]] + [F[-1]]) - q["m"]
        aus.append(q)
    return punkt_rezept(aus, F[-1])


VOR_LUFT = 120               # mindestens so viele Bilder zwischen zwei Vorschlägen
VOR_ARTEN = {"punch": 5, "blitz": 4, "leck": 2}      # so oft steckten sie in den Videos, die Gabriel gesendet hat


def vorschlaege(picks, o, grid=None, belegt=()):
    """Nach dem Schnitt höchstens drei schlichte Akzente, die der Schnitt früher selbst gesetzt hat: Zoom-Punch, Blitz-Schnitt, Licht-Leck. Nur auf
    Clipwechseln, die auf einem Taktanfang liegen oder wo der Song lauter wird; manchmal nur einer oder keiner. → Punkte fürs Rezept (v = Vorschlag)"""
    song = o.get("song") or {}
    F, fremd, _, downs = mix_raster(picks, grid)
    N = F[-1]
    r = random.Random(zlib.crc32(json.dumps([_mix_wer(p) + [round(p["L"], 3)] for p in picks]).encode()))
    schub = song_schub(song["path"], float(song.get("start") or 0), N / 30.0) if song.get("path") else lambda f: 0.0
    L = []
    for f in fremd:
        if not 24 <= f <= N - 30:
            continue
        k = min(range(len(downs)), key=lambda i: abs(downs[i] - f)) if downs else -1
        eins = abs(downs[k] - f) <= 3 if k >= 0 else True   # ohne Takt-Erkennung zählt jeder Schnitt, sonst kämen nie Vorschläge
        w = (.4 if eins else 0) + (.2 if eins and k % 4 == 0 else 0) + .6 * schub(f)
        if w >= .35:
            L.append((w * r.uniform(.75, 1.25), f))
    mem = intro_memory()[:-1][-2:]                        # der letzte Eintrag ist dieses Video
    zuvor = [set(x.get("vor") or ()) for x in mem]
    zahl = min(r.choices((0, 1, 2, 3), (1, 3, 4, 3))[0], 1 + N // 240)
    aus = []
    for w, f in sorted(L, reverse=True):
        if len(aus) >= zahl:
            break
        p = picks[F.index(f)]
        hell = (p.get("cstat") or {}).get("y", .4)
        G = {c: g * (.1 if any(q["c"] == c for q in aus) else 1) * math.prod(.5 if c in z else 1 for z in zuvor) for c, g in VOR_ARTEN.items()
             if not (c == "punch" and p.get("zoom")) and not (c != "punch" and hell > .6) and sum(q["c"] == c for q in aus) < 2}      # auf hellen Bildern sieht man das Licht nicht
        if not G:
            continue
        c = r.choices(list(G), list(G.values()))[0]
        a, b = f - akz_vor(c), f + int(math.ceil(AKZ_LANG[c] * 30)) + 1
        if a >= 0 and b <= N and all(abs(f - q["f"]) >= VOR_LUFT for q in aus) and all(b <= q["f"] or a >= q["b"] for q in belegt):
            aus.append(dict({"f": a, "b": b, "a": "akzente", "c": c, "v": 1}, **({} if w > .55 else {"s": "sanft"})))
    m = intro_memory()
    if m:                                                 # damit das nächste Video nicht wieder dasselbe bekommt
        m[-1]["vor"] = sorted({q["c"] for q in aus})
        try:
            save_json(INTRO_MEM, m)
        except OSError:
            pass
    return sorted(aus, key=lambda q: q["f"])


def mix_start(picks, o, grid=None):
    """Neuer Schnitt: Effekte auf behaltenen Clips zurücklegen, dazu die Vorschläge (nicht bei „Keine Effekte“)."""
    P = mix_wieder(o.pop("_halt", None), picks)
    if not o.get("fxaus"):
        P = sorted(P + vorschlaege(picks, o, grid, P), key=lambda q: q["f"])
    if P:
        o["mosh"], o["_passt"], o["wirk"] = "mix", 2, {"auto": 0, "hand": 1, "sig": None, "p": P}
    return P


def mix_kurz(stellen, picks, grid):
    """„Drop“ und „Öfter“ mit einem einzelnen Effekt: gleich kurz wie im Mix; Datamosh malt und heilt aus."""
    F, fremd, beats, _ = mix_raster(picks, grid)
    aus = []
    for a, b, w, g in stellen:
        if isinstance(w, str):
            w = "ziehen" if w == "ziehen" else "malen"
        aus.append((a, b if w[0] == "akzente" else min(b, mix_bis(a, F, fremd, beats)), w, g))
    return aus


def mix_note(picks, note):
    """note() aus passt_mass(), aber Datamosh zählt nach seiner Proberechnung statt nach Vermutungen."""
    F, fremd, _, _ = mix_raster(picks, None)
    K = [F.index(f) for f in fremd]
    with ThreadPoolExecutor(3) as ex:
        W = dict(zip(fremd, ex.map(lambda i: mosh_probe(picks[i], picks[i - 1]), K)))

    def neu(art, f):
        p, b, warum = note(art, f)
        if art == "bewegung" and f in F[:-1]:             # regt sich erst später etwas, wäre das Bild so lange schwarz
            x = (picks[F.index(f)].get("mass") or {}).get("frueh", 1.0)
            return p * x, b * x, warum
        if art != "mosh" or not fremd:
            return p, b, warum
        w = W.get(f, 0.0)
        return (p / b if b > .01 else .5) * w, w, " · ".join(x for x in (warum.split(" · ")[0] if warum.split(" · ")[0] in ("am Drop", "Song wird lauter", "Taktanfang") else "", "neues Motiv in alten Farben") if x)
    return neu


def mix_plan(picks, grid, drop, note, w):
    """→ (Wahl fürs Rezept, Stellen wie mosh_stellen()). w["auto"] = wievielter Vorschlag: jeder verteilt anders. Steht der Mix schon
    fest, bleibt er (neuer Look = gleicher Mix)."""
    F, fremd, beats, downs = mix_raster(picks, grid)
    N, auto = F[-1], int(w.get("auto") or 0)
    sig = zlib.crc32(json.dumps([[os.path.basename(p["path"]), round(p["start"], 2), round(p["L"], 3)] for p in picks]).encode())
    if w.get("p"):                                        # neuer Look, Einstellung getauscht, selbst gesetzt: Punkte bleiben (weg sind sie nach mix_frei())
        P = w["p"]
        if w.get("hand") and w.get("sig") not in (None, sig):       # v2.95: selbst gesetzt, danach neu gemischt → auf den nächsten Schnitt in der Nähe
            Q = punkt_fenster(P)
            for q in Q:
                s = min(F[1:-1] or [q["m"]], key=lambda x: abs(x - q["m"]))
                q["m"] = s if abs(s - q["m"]) <= 15 else q["m"]
            P = punkt_rezept(Q, N)
        w = dict(w, sig=sig, p=P)
        return w, mix_stellen(P, picks)
    r = random.Random(sig + 7919 * auto)
    alt = [q for q in w.get("alt") or [] if isinstance(q, list)] if w.get("sig") == sig else []      # was die Vorschläge davor schon hatten: [Bild, Effekt]
    zuletzt = [x for x in (load_json(CFG, {}).get("last") or {}).get("passt") or [] if x in MIX_GROSS][-4:]
    wo = [f for f in (fremd or F[1:-1]) if 20 <= f <= N - 26]
    if len(wo) < 3:                                       # wenige Schnitte: auch auf Taktanfängen
        wo = sorted(set(wo) | {d for d in downs if 30 < d < N - 30 and all(abs(d - f) > 20 for f in wo)}) or list(range(60, max(61, N - 30), 90))
    P, belegt = [], lambda a, b: any(a < y + MIX_LUFT and b > x - MIX_LUFT for x, y, _, _ in P)
    L = []
    for f in wo:
        for a in MIX_GROSS:
            if a == "mosh" and fremd and f not in fremd:
                continue
            x, b, _ = note(a, f)
            if b >= MIX_AB:
                L.append((x * r.uniform(.85, 1.15) - .07 * zuletzt.count(a) - .3 * alt.count([f, a]) - .12 * sum(q[1] == a for q in alt), f, a))
    L.sort(reverse=True)
    viel = max(1, int(round(N / 270.0)))                  # alle 9 Sekunden ein großer Effekt, dazwischen Akzente
    for _, f, a in L:
        if len(P) >= viel:
            break
        e = mix_bis(f, F, fremd, beats)
        if e - f >= 20 and all(a != q[2] for q in P) and not belegt(f, e) and all(abs(f - q[0]) >= 120 for q in P):
            P.append((f, e, a, None if a == "mosh" else passt_farbe(a, picks, f)))
    gross = [q[2] for q in P]
    arten = []
    for f in sorted(wo, key=lambda f: -note("akzente", f)[0] * r.uniform(.75, 1.25)):
        if len(P) >= max(2, int(round(N / 110.0))):
            break
        m = picks[max(0, bisect.bisect_right(F, f + 2) - 1) if f + 2 < N else -1].get("cstat")
        reihe = [a for a in r.sample(AKZ_ARTEN, len(AKZ_ARTEN)) if a != "tafel"]
        gut = [a for a in reihe if akz_passt(a, m) and arten.count(a) < 2] or reihe
        a = min(gut, key=arten.count)
        e = min(N, f + int(math.ceil(AKZ_LANG[a] * 30)) + 1)
        if not belegt(f - AKZ_VOR, e):
            arten.append(a)
            P.append((f - AKZ_VOR, e, "akzente", a))
    P.sort()
    logline("MIX %d: %s | beste: %s" % (auto + 1, ", ".join("%.1f %s" % (q[0] / 30.0, q[2] if q[2] != "akzente" else q[3]) for q in P), ", ".join("%s@%.1f %.2f" % (a, f / 30.0, x) for x, f, a in L[:8])))
    try:                                                  # beim nächsten Video sind andere dran
        c = load_json(CFG, {})
        c.setdefault("last", {})["passt"] = (zuletzt + gross)[-4:]
        save_json(CFG, c)
    except Exception:
        pass
    punkte = [{"f": f, "b": e, "a": a, "c": c} for f, e, a, c in P]
    return {"auto": auto, "sig": sig, "p": punkte, "alt": (alt + [[q[0], q[2]] for q in P if q[2] != "akzente"])[-12:]}, mix_stellen(punkte, picks)


def mix_stellen(punkte, picks):
    """Punkte aus dem Rezept → Stellen für mosh_video(). Alles wird geprüft: Zeiten im Video, keine Überschneidung."""
    F, fremd, _, _ = mix_raster(picks, None)
    N, aus = F[-1], []
    for q in sorted((q for q in punkte or [] if isinstance(q, dict)), key=lambda q: int(q.get("f") or 0)):
        a, b = max(0, int(q.get("f") or 0)), min(N, int(q.get("b") or 0))
        if aus and a < aus[-1][1]:
            a = aus[-1][1]
        if b - a < 6:
            continue
        if q.get("a") == "mosh" and q.get("c") in MOSH_UEBER and not q.get("e"):      # v3.8: nur zwischen zwei verschiedenen Clips, nie in sich selbst
            k = min((f for f in mix_mosh_da(picks, F, fremd) if a < f < b), key=lambda f: abs(f - int(q.get("k") or f)), default=None)
            if k is not None:
                aus.append((a, b, q["c"] + (":" + q["s"] if q.get("s") in WIRK_KRAFT else ""), [k] + [f for f in F if k < f < b]))
            continue
        if q.get("a") == "mosh":
            aus.append((a, b, ("schleife" if q.get("e") and b == N else "malen" if a in fremd else "ziehen") + (":" + q["s"] if q.get("s") in WIRK_KRAFT else ""), F[1:]))
            continue
        w = wirk_wahl({"a": q.get("a"), "c": q.get("c")})
        if w:
            w = w + (q["s"],) if q.get("s") in WIRK_KRAFT else w
            t = int(q.get("f") or 0) + akz_vor(w[1]) if a else 0         # Bild des Treffers
            dazu = "ende" if q.get("e") and b == N else "links" if w[1] == "schwenk" and mix_links(picks, F, t) else ""
            if w[0] == "akzente" and dazu:
                w = w + (("",) if len(w) < 3 else ()) + (dazu,)
            aus.append((a, b, w, [a if q.get("g") is not None else min(b - 1, max(a, t))] if w[0] == "akzente" else []))
    return aus


def mix_links(picks, F, f):
    """Läuft das Bild an diesem Schnitt nach links? Dann fährt der Reißschwenk auch dorthin."""
    i = max(0, bisect.bisect_right(F, f + 2) - 1)
    x = lambda p, k: ((p.get("mot") or {}).get(k) or (0.0, 0.0))[0]
    v = x(picks[i - 1], "e") + x(picks[i], "a") if 0 < i < len(picks) else 0.0
    return v < 0 if abs(v) >= .04 else i % 2 == 0


def mix_wo(punkte, stellen, note):
    """Für die Liste unter dem Video: wo, was, warum."""
    aus = []
    for a, b, w, g in stellen:
        art = "mosh" if isinstance(w, str) else w[0]
        warum = note(art, g[0] if art == "akzente" and g else a)[2] if note else ""
        aus.append({"a": round(a / 30.0, 2), "b": round(b / 30.0, 2), "n": AKZ_NAMEN.get(w[1], "") if art == "akzente" else WIRK_NAMEN.get(art) or FX_MODES[art], "t": warum})
    return aus
