# v2.2: Der Anfang darf nicht bei jedem Video gleich sein (sonst merkt man sofort das Programm). Mehrere Arten
# zu starten + Hook-Kamera, gewichtet zufällig; was in den letzten Videos dran war, wird seltener (intros.json).
INTROS = {"hold_move": ("Langer Hook + Kamera-Übergang", 2.5), "hold_cut": ("Langer Hook + harter Schnitt", 2.0),
          "short": ("Kurzer Hook", 2.0), "cold": ("Kaltstart: schnelle Schnitte, dann Hook", 2.0),
          "build": ("Ohne Hook, direkt im Takt", 1.2)}
HOOK_CAMS = {"push": ("fährt langsam rein", 3.0), "pull": ("zieht langsam raus", 2.0),
             "drift": ("gleitet seitlich", 2.0), "still": ("steht ruhig", 1.2)}
INTRO_MEM = os.path.join(HOME, "intros.json")


def intro_memory():
    m = load_json(INTRO_MEM, [])
    return m if isinstance(m, list) else []


def remember_intro(entry):
    m = intro_memory()[-19:] + [entry]
    try:
        save_json(INTRO_MEM, m)
    except Exception:
        pass


def fresh_weight(key, base, field, mem):
    """Basisgewicht, aber seltener, wenn es eben erst dran war."""
    last = [x.get(field) for x in mem[-3:]]
    if last and last[-1] == key:
        return base * 0.12
    return base * (0.5 if key in last else 1.0)


def pick_intro(rnd, total, style, nsrc=3):
    mem = intro_memory()
    kinds = [k for k in INTROS
             if not (k == "cold" and (total < 12 or style in ("calm", "flow", "slow") or nsrc < 2))
             and not (k in ("hold_move", "hold_cut") and total < 9)]
    base = {k: INTROS[k][1] * (1.6 if k == "cold" and style in ("fast", "burst", "hook") else 1.0) for k in kinds}
    try:
        tab = perf_table()                               # echte Zahlen: was bei deinem Publikum lief, kommt öfter
    except Exception:
        tab = {}
    kind = rnd.choices(kinds, [fresh_weight(k, base[k], "intro", mem) * perf_factor("Anfang", INTROS[k][0], tab) for k in kinds])[0]
    cams = list(HOOK_CAMS)
    cam = rnd.choices(cams, [fresh_weight(k, HOOK_CAMS[k][1], "cam", mem) * perf_factor("Hook-Kamera", HOOK_CAMS[k][0], tab) for k in cams])[0]
    return {"kind": kind, "cam": cam}


HOOK_MAX = 5.0       # v2.14: so lang darf der Hook nach dem Zusammenlegen höchstens werden (geplant: ≤ 4,8 s)


def shape_intro(lens, bar, intro, rnd, drop=0):
    """Längen am Anfang je nach Intro umbauen. Rückgabe: (neue Längen, Index der Hook-Einstellung oder None).
    Die Schnitte danach bleiben, wo sie waren (sie liegen ja schon auf dem Takt)."""
    kind = (intro or {}).get("kind") or "hold_move"
    total = sum(lens)
    if len(lens) < 3 or total < 8 or kind == "build":
        return list(lens), (0 if kind == "build" else None)
    beat = bar / 4.0
    pick = lambda opts, lo, hi, dflt: rnd.choice([k * bar for k in opts if lo <= k * bar <= hi] or [dflt])
    if kind in ("hold_move", "hold_cut"):
        prefix, at = [pick((1, 1.5, 2, 3), 2.4, 4.8, min(4.6, 2 * bar))], 0   # v2.13: max 4,8 s (vorher 7,2 – bei 81 BPM 6,3 s Hook)
    elif kind == "short":
        prefix, at = [pick((0.5, 1), 1.3, 3.4, bar)], 0
    else:                                                # Kaltstart: 2–4 schnelle Bilder auf den Schlägen, dann der Hook
        unit = beat * (2 if beat < 0.42 else 1)
        quick = [u * unit for u in rnd.choice([[1, 1, 2], [2, 1, 1], [1, 1, 1, 1], [2, 2], [1, 2, 1]])]
        prefix = quick + [pick((1, 1.5, 2), 2.2, 4.8, min(4.6, 2 * bar))]
        at = len(quick)
    T0 = sum(prefix)
    if T0 > total - 2.0 or (drop and drop < T0 + 0.5):
        return list(lens), 0                             # passt nicht (zu kurz / Drop zu früh) → wie gehabt
    cuts, acc = [], 0.0
    for x in lens[:-1]:
        acc += x
        cuts.append(acc)
    rest = [c for c in cuts if c > T0 + 0.45]
    pts = [T0] + rest + [total]
    return prefix + [pts[i + 1] - pts[i] for i in range(len(pts) - 1)], at


def say_intro(job, picks):
    h = next((i for i, p in enumerate(picks[:6]) if p.get("hookat")), None)
    if h is None or len(picks) < 2:
        return
    p = picks[h]
    txt = "  Anfang: %s" % INTROS.get(p.get("intro"), ("?",))[0]
    if p.get("hook"):
        txt += " · Hook %.1f s, Kamera %s (%s)%s" % (p["L"], HOOK_CAMS.get(p.get("hookcam"), ("?",))[0], p["c"]["term"],
                                                       " · Bild-Ästhetik %.2f" % p["aesth"] if p.get("aesth") is not None else "")
    job.say(txt)


def mark_intro(picks, at, intro):
    """Merkt sich am Clip, wo der Hook sitzt und wie der Anfang gebaut ist (steht so auch im Rezept)."""
    if at is not None and 0 <= at < len(picks):
        picks[at] = dict(picks[at], hookat=True, intro=(intro or {}).get("kind") or "hold_move",
                         hookcam=(intro or {}).get("cam") or "push")
    return picks
