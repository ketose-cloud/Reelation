def cut_times(picks):
    t, out = 0.0, []
    for p in picks[:-1]:
        t += p["L"]
        out.append(t)
    return out


def phrase_marks(grid, n_cuts_times):
    """Welche Schnitte liegen auf einem Taktanfang bzw. auf dem Anfang einer 4-Takt-Phrase?"""
    downs = (grid or {}).get("downs") or []
    tol = 0.14
    res = []
    for t in n_cuts_times:
        k = min(range(len(downs)), key=lambda i: abs(downs[i] - t)) if downs else -1
        on = k >= 0 and abs(downs[k] - t) <= tol
        res.append((on, on and k % 4 == 0))
    return res


EDGE_BY_LOOK = {   # Gewichte pro Look: ruhige Looks eher Unschärfe/Zoom, VHS eher Reißschwenk/Blitz
    "organic": {"whip": 3, "zoom": 2, "focus": 3, "flash": 1},
    "dream": {"focus": 4, "zoom": 3, "whip": 1, "flash": 1},
    "dusk": {"focus": 3, "zoom": 3, "whip": 2, "flash": 1},
    "film": {"whip": 3, "flash": 3, "focus": 2, "zoom": 1},
    "night": {"zoom": 3, "flash": 2, "whip": 2, "focus": 2},
    "vhs": {"whip": 3, "flash": 3, "zoom": 2, "focus": 1},
    "roh": {"whip": 3, "flash": 2, "zoom": 2, "focus": 1},
    "clean": {"whip": 3, "zoom": 3, "focus": 1, "flash": 1},
    "kino": {"whip": 3, "focus": 3, "zoom": 2, "flash": 1},
    "portrait": {"focus": 4, "zoom": 2, "whip": 2, "flash": 1},
    "kunstlicht": {"zoom": 3, "whip": 3, "flash": 2, "focus": 2},
    "bleich": {"whip": 3, "flash": 3, "zoom": 2, "focus": 1},
    "neonnoir": {"flash": 3, "zoom": 3, "whip": 2, "focus": 1},
    "sw": {"whip": 3, "flash": 3, "zoom": 2, "focus": 1},
    "infrarot": {"focus": 3, "zoom": 3, "whip": 2, "flash": 1},
    "y2k": {"whip": 3, "zoom": 3, "flash": 2, "focus": 1},
}
EDGE_DUR = {"whip": (0.17, 0.20), "zoom": (0.23, 0.30), "focus": (0.30, 0.36), "flash": (0.07, 0.22),
            "glitch": (0.10, 0.13), "punch": (0, 0.30)}


# v2.35 – Nachricht 15.12.: „die Cuts sind nice, aber hin und wieder zieht er diese Effekte rein – wenn er das bei jedem Video macht,
# ist es voll auffällig, generated shit. Ein Mensch ist dynamisch, passt es dem Takt an und variiert. Variation ist das Zauberwort.“
# Gezählt (104 Videos aus den Berichten): Blitz-Schnitt + Zoom-Durchflug = 2/3 aller Übergänge, Zoom-Punch 73 von 105 Akzenten,
# jedes 4. Video exakt dieselbe Kombination wie das davor. Jetzt bekommt jedes neue Video EINE Handschrift (wie ein Cutter, der sich
# pro Edit für ein Vokabular entscheidet und es durchzieht), gewählt mit Gedächtnis (intros.json „fx“), Effektarten der letzten zwei
# Videos werden seltener. Steht im Rezept (`_fx`, `_fxr`) → gleicher Seed = gleiches Video; alte Rezepte ohne `_fx` rendern wie bisher.
FX_HANDS = {"pur": ("Pur – nur harte Schnitte im Takt", 1.8), "druck": ("Druck – kurze Punches auf den starken Schlägen", 1.5),
            "fluss": ("Fluss – die Kamera trägt über die Schnitte", 1.5), "licht": ("Licht – Blitze und Lichtlecks", 1.1),
            "mix": ("Gemischt, sparsam", 1.0)}


def pick_hand(rnd, chaos, mem):
    keys = list(FX_HANDS)
    w = [fresh_weight(k, FX_HANDS[k][1] * (0.5 if k == "pur" and chaos else 1.0), "fx", mem) for k in keys]
    hand = rnd.choices(keys, w)[0]
    recent = sorted({k for x in mem[-2:] for k in (x.get("kinds") or [])})
    return hand, recent


def plan_transitions(picks, style, chaos, level, rnd, grid=None, look="vhs", drop=0, avoid=None, hand=None, recent=()):
    """Pro Schnitt: harter Schnitt (meistens) oder ein Kamera-Übergang (EDGE_KINDS) über den Schnitt hinweg.
    Weniger ist mehr: nur an Phrasen-Grenzen (4 Takte), aus dem Hook heraus und auf dem Drop – nie in Salven,
    nie zweimal dieselbe Art hintereinander, mindestens ~2,5 s Abstand. Rückgabe pro Schnitt i (zwischen i-1 und i):
    None oder (art, dauer_raus, dauer_rein, richtung)."""
    n = len(picks)
    trans = [None] * n
    if level == "off" or n < 2:
        return trans
    pal = dict(EDGE_BY_LOOK.get(look if look in EDGE_BY_LOOK else "vhs"))
    if chaos:
        pal["glitch"] = 3 if chaos in (True, "on") else 1
    if hand:                                             # v2.35: Vokabular der Handschrift, Kürzliches seltener
        pal = {"fluss": {"whip": 3, "focus": 3, "zoom": 1}, "licht": {"flash": 4, "focus": 1}}.get(hand, pal)
        pal = {k: v * (0.35 if k in recent else 1.0) for k, v in pal.items()}
    phrase_k = {"pur": 0.0, "druck": 0.0, "fluss": 1.25, "licht": 0.8, "mix": 0.7}.get(hand, 1.0)
    drop_k = {"pur": 0.0, "druck": 0.15, "fluss": 0.85, "licht": 0.6, "mix": 0.6}.get(hand, 0.85)
    times = cut_times(picks)
    marks = phrase_marks(grid, times)
    last_t, prev = -9.0, None
    dirs = rnd.sample(["l", "r", "l", "r", "u"], 5)
    h = next((k for k, p in enumerate(picks[:6]) if p.get("hookat")), 0)
    intro = picks[h].get("intro") or ("hold_move" if picks[h].get("hook") else None)
    for i in range(1, n):
        a, b = picks[i - 1]["L"], picks[i]["L"]
        t = times[i - 1]
        on_bar, on_phrase = marks[i - 1]
        if not grid:
            on_bar, on_phrase = min(a, b) >= 1.2, min(a, b) >= 1.2 and rnd.random() < 0.35
        at_drop = bool(drop) and abs(t - drop) < 0.2
        if min(a, b) < 0.55 or (t - last_t < 2.5 and not at_drop):
            continue
        if at_drop:
            chance, choices = drop_k, ({"zoom": 3, "flash": 3, "whip": 1} if not hand or hand in ("druck", "mix") else pal)
        elif i == h + 1 and intro == "hold_move":       # der „Swoosh“ aus dem Hook – aber nie zweimal gleich
            chance, choices = 1.0, {k: v for k, v in pal.items() if k in ("zoom", "whip", "focus", "flash") and k != avoid}
        elif i == h + 1 and intro in ("hold_cut", "build"):
            continue                                     # bewusst harter Schnitt aus dem Hook
        elif i <= h and intro == "cold":
            continue                                     # Kaltstart: schnelle harte Schnitte
        elif on_phrase:
            chance, choices = (0.65 if level == "viel" else 0.45 if style in ("flow", "calm") else 0.38) * phrase_k, pal
        elif on_bar and level == "viel" and phrase_k:
            chance, choices = 0.2 * min(1.0, phrase_k), pal
        else:
            continue
        if rnd.random() >= chance:
            continue
        cand = [(k, w) for k, w in choices.items() if k != prev] or list(choices.items())
        kind = rnd.choices([k for k, _ in cand], [w for _, w in cand])[0]
        dout, din = EDGE_DUR[kind]
        j = rnd.uniform(0.9, 1.15) if not hand else rnd.uniform(0.75, 1.3)   # nie zweimal exakt gleich lang
        dr = dirs[i % len(dirs)] if kind == "whip" else ""
        trans[i] = (kind, round(min(dout * j, 0.4 * a), 3), round(min(din * j, 0.4 * b), 3), dr)
        last_t, prev = t, kind
    return trans


RAMP_CHANCE = {"burst": 0.7, "fast": 0.65, "hook": 0.6, "mid": 0.5, "slow": 0.35, "flow": 0.3, "calm": 0.2}


def plan_ramps(picks, drop, style, chaos, rnd, grid=None, bpm=120.0):
    """Tempo-Rampen (v2.3) – der Klassiker aus Musikvideos: die Einstellung vor dem Drop wird auf den letzten
    1–2 Schlägen immer schneller und „zieht“ in den Drop; manchmal kommt die Drop-Einstellung schnell an und
    bremst auf normal ab. Länge der Rampe = ganze Schläge, damit sie mit der Musik atmet. Bei „Hart“/Chaos
    selten auch an einer späteren Phrasen-Grenze. Nie zweimal direkt hintereinander, nie bei Rückwärts-Clips."""
    n = len(picks)
    ramps = [None] * n
    if n < 2:
        return ramps
    bpm_ = (grid or {}).get("bpm") or bpm or 120.0
    beat = 60.0 / max(40.0, min(220.0, float(bpm_)))
    unit = beat * (2 if beat < 0.42 else 1)
    times = cut_times(picks)
    cands = []
    if drop:
        d = min(range(1, n), key=lambda i: abs(times[i - 1] - drop))
        if abs(times[d - 1] - drop) < 0.2:
            cands.append((d, RAMP_CHANCE.get(style, 0.45)))
    if style in ("burst", "fast") or chaos in (True, "on"):
        marks = phrase_marks(grid, times)
        late = [i for i in range(2, n) if times[i - 1] > 5 and marks[i - 1][1] and all(abs(i - c) > 2 for c, _ in cands)]
        if late:
            cands.append((rnd.choice(late), 0.35))
    for d, ch in cands:
        if rnd.random() >= ch:
            continue
        a, b = picks[d - 1], picks[d]
        R = min(unit * rnd.choice([1, 1, 2]), 0.6 * a["L"])
        if R >= 0.3 and not ramps[d - 2 if d >= 2 else 0]:
            ramps[d - 1] = ("up", round(R, 3), round(a["speed"] * rnd.uniform(2.6, 3.6), 3))
        if rnd.random() < 0.5 and b["L"] >= 0.9 and not b.get("hook"):
            R2 = min(unit * rnd.choice([1, 2]), 0.5 * b["L"])
            if R2 >= 0.3:
                ramps[d] = ("down", round(R2, 3), round(b["speed"] * rnd.uniform(2.2, 3.0), 3))
    return ramps


LEAK_COLORS = {"organic": (255, 170, 110), "dusk": (255, 110, 150), "film": (255, 150, 60), "dream": (255, 225, 190), "vhs": (255, 70, 140),
               "roh": (255, 130, 80), "night": (90, 140, 255), "clean": (255, 200, 140), "kino": (255, 160, 90),
               "portrait": (255, 190, 150), "kunstlicht": (255, 80, 60), "bleich": (240, 240, 230),
               "neonnoir": (255, 40, 200), "sw": (240, 240, 240), "infrarot": (255, 90, 160), "y2k": (180, 220, 255)}


def plan_accents(picks, trans, grid, drop, style, chaos, level, rnd, hand=None, recent=()):
    """Akzente direkt auf dem Schnitt statt Überblendung: kurzer Zoom-Punch, Licht-Leck / Blitz, Wackler.
    Nicht auf jeden Schnitt (das wirkt maschinell) – stark auf dem Drop, deutlich an Phrasen-Anfängen,
    sonst nur ab und zu. Rückgabe: [(Zeit, Art, Stärke)]."""
    if level == "off" or len(picks) < 2:
        return []
    k = 1.5 if level == "viel" else 1.0
    times = cut_times(picks)
    marks = phrase_marks(grid, times)
    if hand:
        return hand_accents(picks, trans, marks, times, grid, drop, chaos, k, rnd, hand, recent)
    acc, prev_salvo = [], False
    for i, t in enumerate(times, start=1):
        if trans[i]:
            continue
        a, b = picks[i - 1]["L"], picks[i]["L"]
        on_bar, on_phrase = marks[i - 1]
        salvo = min(a, b) < 0.6
        if drop and abs(t - drop) < 0.2:
            acc += [(t, "punch", 0.11 * k), (t, "shake", 1.0), (t, "flash", 0.3)]
        elif salvo:
            if not prev_salvo:
                acc.append((t, "punch", 0.05 * k))
            elif rnd.random() < 0.3:
                acc.append((t, "punch", 0.025 * k))
        elif on_phrase and rnd.random() < 0.6:
            acc.append((t, "punch", 0.05 * k))
            if chaos and rnd.random() < 0.5:
                acc.append((t, "flash", 0.14))
        elif (on_bar or not grid) and rnd.random() < (0.35 if level == "viel" else 0.15):
            acc.append((t, "punch", (0.03 + 0.02 * rnd.random()) * k))
        prev_salvo = salvo
    return acc


def hand_accents(picks, trans, marks, times, grid, drop, chaos, k, rnd, hand, recent):
    """v2.35: Akzente nach der Handschrift. Nur auf Takt-Akzenten (Drop, Phrasen-Anfang), Stärke jedes Mal anders,
    nie dieselbe Kombination auf dem Drop. Salven (Mini-Schnitte) bekommen nur bei „Druck“ einen Punch."""
    acc, used, prev_salvo = [], 0, False
    vary = lambda a, b: a + (b - a) * rnd.random()
    rk = lambda kind: 0.5 if kind in recent else 1.0
    for i, t in enumerate(times, start=1):
        if trans[i]:
            continue
        a, b = picks[i - 1]["L"], picks[i]["L"]
        on_bar, on_phrase = marks[i - 1]
        salvo = min(a, b) < 0.6
        if drop and abs(t - drop) < 0.2:
            if hand == "pur":
                if rnd.random() < 0.45:
                    acc.append((t, "punch", vary(0.03, 0.06) * k))
            elif hand == "druck":
                acc.append((t, "punch", vary(0.08, 0.13) * k))
                if rnd.random() < 0.5:
                    acc.append((t, "shake", vary(0.6, 1.1)))
            elif hand == "fluss":
                if rnd.random() < 0.4:
                    acc.append((t, "punch", vary(0.04, 0.07) * k))
            elif hand == "licht":
                acc.append((t, rnd.choices(["flash", "leak"], [rk("flash"), rk("leak")])[0], vary(0.22, 0.34)))
            else:
                opts = [("punch", vary(0.06, 0.11) * k), ("shake", vary(0.6, 1.0)), ("flash", vary(0.2, 0.3))]
                for kd, sv in rnd.sample(opts, rnd.choice([1, 1, 2])):
                    acc.append((t, kd, sv))
        elif hand == "druck" and salvo:
            if not prev_salvo and rnd.random() < 0.6:
                acc.append((t, "punch", vary(0.03, 0.055) * k))
        elif on_phrase and not salvo and used < 4:
            p = {"pur": 0.0, "druck": 0.6 * rk("punch"), "fluss": 0.0, "licht": 0.55, "mix": 0.3}[hand]
            if rnd.random() < p:
                if hand == "druck":
                    acc.append((t, "punch", vary(0.035, 0.07) * k))
                elif hand == "licht":
                    acc.append((t, rnd.choices(["flash", "leak"], [rk("flash"), rk("leak")])[0], vary(0.1, 0.2)))
                else:
                    kd = rnd.choices(["punch", "flash"], [rk("punch"), rk("flash") * (2 if chaos else 1)])[0]
                    acc.append((t, kd, vary(0.03, 0.05) * k if kd == "punch" else vary(0.1, 0.16)))
                used += 1
        prev_salvo = salvo
    return acc


def accent_filters(cur, acc, W, H, total, look):
    """ffmpeg-Filter für die Akzente (alles in einem Durchgang, ausgewertet pro Bild)."""
    if not acc:
        return [], cur
    fc = []
    pun = [(t, s) for t, kd, s in acc if kd == "punch"]
    shk = [(t, s) for t, kd, s in acc if kd == "shake"]
    fl = [(t, s) for t, kd, s in acc if kd == "flash"]
    lk = [(t, s) for t, kd, s in acc if kd == "leak"]
    out = cur
    if pun:
        # Punch: springt auf 1+s und federt in ~0,25 s zurück
        P = "+".join("%.3f*exp(-(t-%.3f)*11)*gte(t\\,%.3f)" % (s, t, t) for t, s in pun)
        S = "+".join("%.1f*sin(t*71)*exp(-(t-%.3f)*7)*gte(t\\,%.3f)" % (W * 0.012 * s, t, t) for t, s in shk) or "0"
        fc.append("%s%s,setsar=1[ac1]" % (out, ",".join(zoom_mid(W, H, "1+" + P, S, "0.6*(%s)" % S))))
        out = "[ac1]"
    if fl:
        B = "+".join("%.3f*exp(-(t-%.3f)*16)*gte(t\\,%.3f)" % (s, t, t) for t, s in fl)
        fc.append("%seq=brightness='%s':eval=frame[ac2]" % (out, B))
        out = "[ac2]"
    if lk:
        # Licht-Leck: weiches, warmes Licht wandert kurz durchs Bild (klein berechnet, groß gezogen)
        r, g, b = LEAK_COLORS.get(look, LEAK_COLORS["dusk"])
        I = "+".join("%.2f*exp(-pow((T-%.3f)/0.22\\,2))" % (s, t) for t, s in lk)
        G = "exp(-(pow(X/W-0.5-0.55*sin(T*1.3)\\,2)*2.2+pow(Y/H-0.35+0.25*cos(T*0.9)\\,2)*1.6))"
        en = "+".join("between(t\\,%.3f\\,%.3f)" % (t - 0.6, t + 0.6) for t, s in lk)
        fc.append("color=c=black:s=36x64:r=30:d=%.3f,format=rgb24,geq=r='min(255\\,%d*(%s)*%s)':g='min(255\\,%d*(%s)*%s)':b='min(255\\,%d*(%s)*%s)',"
                  "scale=%d:%d:flags=bilinear,setsar=1,format=gbrp[lkl]" % (total + 0.5, r, I, G, g, I, G, b, I, G, W, H))
        fc.append("%ssetsar=1,format=gbrp[lkm]" % out)
        fc.append("[lkm][lkl]blend=all_mode=screen:shortest=1:enable='%s',format=yuv420p[ac3]" % en)
        out = "[ac3]"
    return fc, out
