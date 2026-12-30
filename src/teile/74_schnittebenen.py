# ---------------------------------------------------------------- Schnittstudio-Videos mit Ebenen (v3.13)
# Nachricht 30.12.: „wenn ich sage, okay, so passt mir das … dass man das dann rendern lässt und dann nochmal die Möglichkeit hat, die Übergänge und Effekte
# drauf zu legen“. Das fertige Bild ohne Text (Masken, Zuschnitt und Farben stecken drin) wird zum Material, jedes Stück aus der Timeline zu einer Einstellung im
# Rezept. Ab da laufen Effekte, Look, Text und Verlauf wie bei jedem anderen Video. Der Ton kommt unverändert aus dem fertigen Video.


def ebenen_bild(f, fps):
    """Bild im Video → Bild auf dem 30er-Raster der Effekte (dieselbe Rundung wie der fps-Filter)."""
    return int(f * 30.0 / fps + 0.5)


def ebenen_stuecke(edl, fps, n):
    """Stücke der Timeline [(von, bis, Effekt, Clip-Nummer)] → [{f0, f1 (30er-Raster), a, b (Zeit im Clip), q, fx, naht}]."""
    aus = []
    for f0, f1, a, cont, j in mini_frames([(x[0], x[1], False) for x in edl], fps, [x[3] for x in edl]):
        f0, f1, fx = f0, min(f1, n), edl[j][2]
        A, B = ebenen_bild(f0, fps), ebenen_bild(f1, fps)
        if B - A < 1:
            continue
        gleich = bool(aus) and (aus[-1]["fx"] or {}).get("m") == (fx or {}).get("m") and (aus[-1]["fx"] or {}).get("c") == (fx or {}).get("c")
        aus.append({"f0": A, "f1": B, "a": round(a, 3), "b": round(a + (f1 - f0) / fps, 3), "q": edl[j][3], "fx": fx, "naht": 1 if cont and gleich else 0})
    return aus


def ebenen_merken(out, o, qs, edl, fps, fps_txt, n, W, H, seed):
    """Rezept zu einem frisch gebauten Schnittstudio-Video. → (Rezept, Einstellungen) oder None."""
    base, name = base_paths(out)[0], os.path.basename(out)
    S = ebenen_stuecke(edl, fps, n)
    if not S or not os.path.isfile(base):
        return None
    mat = os.path.join(TMP, "schnitt_" + name)           # base_… wird bei jedem neuen Look ersetzt, das hier bleibt
    if os.path.exists(mat):
        os.remove(mat)
    try:
        os.link(base, mat)
    except OSError:
        shutil.copyfile(base, mat)
    N, song = S[-1]["f1"], o.get("song") or {}
    own = os.path.basename(str(song.get("id") or "")) == os.path.basename(qs[0]["rec"])
    dat = [q for i, q in enumerate(qs) if q["rec"] not in [x["rec"] for x in qs[:i]]]   # v3.15: näher geholte Stücke zeigen auf denselben Clip
    nr = [next(k for k, x in enumerate(dat) if x["rec"] == q["rec"]) for q in qs]
    quellen = [{"path": mat, "dur": round(N / 30.0, 3), "crop": None, "act": None, "cuts": [], "zooms": [], "term": "Clip %d" % (i + 1), "src": "Eigenes Video",
                "page": "Datei: " + os.path.basename(q["rec"]), "id": "schnitt_" + os.path.splitext(os.path.basename(q["rec"]))[0][:60], "mixlook": "orig"} for i, q in enumerate(dat)]
    picks = []
    for i, s in enumerate(S):
        L = (s["f1"] - s["f0"]) / 30.0
        picks.append({"c": nr[s["q"]], "path": mat, "start": s["f0"] / 30.0, "L": L, "need": L, "speed": 1.0, "ganz": 1, "ab": s["f0"], "wer": i, "naht": s["naht"],
                      "roh": [os.path.basename(qs[s["q"]]["rec"]), s["a"], s["b"]]})
        v = S[i - 1] if i else None
        if v and v["q"] != s["q"] and nr[v["q"]] == nr[s["q"]] and abs(v["b"] - s["a"]) < .07:
            picks[-1]["selbst"] = 1                          # nur näher ran, dieselbe Szene läuft weiter: Übergänge ja, Datamosh nicht (malte sich aus sich selbst)
    k = len(picks)
    rec = {"o": {"mode": "eins", "match": False, "trans": "off", "drop": 0, "cut": "normal", "fxaus": 1, "lofi": "aus", "fertig": {"schnitt": 1}, "_avoid": None, "_pre": 0,
                 "_name": name, "_ton": mat, "_fps": fps_txt, "_seed": seed,
                 "song": {"id": "" if own else song.get("id"), "path": mat, "start": float(song.get("start") or 0), "end": float(song.get("start") or 0) + N / 30.0, "name": song.get("name")},
                 "_song": [os.path.basename(qs[0]["rec"]), song.get("id")]},
           "sources": quellen, "picks": picks, "W": W, "H": H, "stamp": time.strftime("%Y%m%d-%H%M%S"), "vi": 0, "look": "orig", "style": "calm", "chaos": 0,
           "terms": [os.path.splitext(name)[0]], "cut": "normal", "seed": seed, "plan": plan_merken([None] * k, [], [None] * k, [0] * k, [None] * k), "fx": {}}
    save_recipe(name, rec)
    return rec


def ebenen_mitnehmen(alt, neu, P):
    """Schnitt geändert: Effekte wandern mit. Ein Übergang bleibt an seinem Schnitt, wenn dort noch dieselben beiden Stellen aufeinandertreffen,
    ein Effekt in der Szene bleibt an seiner Stelle im Clip. Was es nicht mehr gibt, fällt weg. → Punkte fürs neue Rezept."""
    A, B = alt["picks"], neu["picks"]
    FA, FB = mix_raster(A, None)[0], mix_raster(B, None)[0]
    nah = lambda x, y, d=.07: x[0] == y[0] and abs(x[1] - y[1]) <= d
    kante = lambda X, i: ((X[i - 1]["roh"][0], X[i - 1]["roh"][2]), (X[i]["roh"][0], X[i]["roh"][1]))
    aus = []
    for q in P:
        q = dict(q)
        if q.get("e"):
            d = FB[-1] - FA[-1]
        elif q.get("g") is None and q["f"] == 0:
            d = 0
        else:
            m = q["k"] if "k" in q else q["f"] + (akz_vor(q.get("c")) if q["a"] == "akzente" and q.get("g") is None else 0)
            i = min(range(len(FA) - 1), key=lambda i: abs(FA[i] - m))
            d = None
            if q.get("g") is None and i and abs(FA[i] - m) <= 2:              # sitzt auf einem Schnitt
                K = kante(A, i)
                L = [FB[j] - FA[i] for j in range(1, len(B)) if nah(kante(B, j)[0], K[0]) and nah(kante(B, j)[1], K[1])]
                d = min(L, key=abs) if L else None
            else:                                         # sitzt in einer Szene
                i = max(0, bisect.bisect_right(FA, m) - 1)
                t = A[i]["roh"][1] + (m - FA[i]) / 30.0
                L = [FB[j] + int(round((t - p["roh"][1]) * 30)) - m for j, p in enumerate(B) if p["roh"][0] == A[i]["roh"][0] and p["roh"][1] - .05 <= t < p["roh"][2]]
                d = min(L, key=abs) if L else None
        if d is None:
            continue
        voll = None
        if q.get("g") is not None:                        # ganzer Clip oder ein Teil davon: Ränder neu
            i = max(0, bisect.bisect_right(FA, q["f"]) - 1)
            j = max(0, bisect.bisect_right(FB, q["f"] + d) - 1)
            t = q.get("t") or [None, None]
            voll = (FB[j] if t[0] is None and q["f"] <= FA[i] + 1 else q["f"] + d, FB[j + 1] if t[1] is None and q["b"] >= FA[i + 1] - 1 else q["b"] + d)
            voll = (max(FB[j], voll[0]), min(FB[j + 1], voll[1]))
            if q.get("t"):
                q["t"] = [None if x is None else x + d for x in q["t"]]
            q["g"] = max(FB[j], q["g"] + d) if q.get("t") else FB[j]
        q["f"], q["b"] = voll or (max(0, q["f"] + d), min(FB[-1], q["b"] + d))
        if "k" in q:
            q["k"] += d
        if q["b"] - q["f"] >= 6:
            aus.append(q)
    aus.sort(key=lambda q: q["f"])
    for x, y in zip(aus, aus[1:]):
        x["b"] = min(x["b"], y["f"])
    return [q for q in aus if q["b"] - q["f"] >= 6]


def ebenen_fertig(job, out, qs, edl, fps, fps_txt, n, W, H, seed):
    """Nach dem Bauen: Rezept merken; kam das Video aus einem geänderten Schnitt, die Effekte und den Look von vorher wieder drauflegen."""
    o = job.opts
    try:
        rec = ebenen_merken(out, o, qs, edl, fps, fps_txt, n, W, H, seed)
    except Exception as e:  # noqa – ohne Rezept bleibt das Video trotzdem gut
        logline("Schnitt-Ebenen FEHLER: %r" % e)
        return
    alt = load_json(recipe_path(os.path.basename(str(o.get("von") or "-.mp4"))), None) if rec and o.get("von") else None
    if not alt or (alt.get("o") or {}).get("_song") != rec["o"]["_song"]:
        return
    NA = sum(int(round(p["L"] * 30)) for p in alt["picks"])
    w, offen = alt["o"].get("wirk") or {}, o.get("vonfx")
    P = (w.get("p") or []) if alt["o"].get("mosh") == "mix" else []
    if isinstance(offen, dict) and offen.get("mosh"):    # im Fenster gesetzt, aber noch nicht eingebaut
        P = punkt_rezept((offen.get("wirk") or {}).get("p"), NA) if offen["mosh"] == "mix" else []
    Q, look = ebenen_mitnehmen(alt, rec, P), alt.get("look") if alt.get("look") in LOOK_NAMES else "orig"
    if P:
        job.say("Deine Effekte: %d von %d passen noch zum neuen Schnitt" % (len(Q), len(P)), 97)
    if not Q and look == "orig":
        return
    if Q:
        rec["o"].update(mosh="mix", _passt=2, wirk={"auto": 0, "hand": 1, "sig": None, "p": Q})
    m = load_json(base_paths(out)[1], {})
    rec["o"].update(captions=m.get("captions") or [], capstyle=m.get("capstyle") or {})
    job.rec_sources, job.rec_sources_idx = rec["sources"], {id(s): i for i, s in enumerate(rec["sources"])}
    dateien, job.files = job.files, []
    try:
        render_variant(job, [dict(p, c=rec["sources"][p["c"]]) for p in rec["picks"]], W, H, rec["o"], rec["terms"], 0, rec["stamp"], 0, 1, look, "calm", seed=rec["seed"], plan=rec["plan"])
    except JobCancel:
        raise
    except Exception as e:  # noqa – das Video ohne Effekte steht schon
        logline("Effekte mitnehmen FEHLER: %r" % e)
        job.say("Die Effekte ließen sich nicht mitnehmen, dein Schnitt ist fertig.")
    finally:
        job.files = dateien
        job.file = dateien[0]["file"]
