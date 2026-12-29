# v2.22 – Bericht 10.12. 21:58: „vertikales Video für die Smash-Geschichte – hat es gar nicht gescheit verzerrt. Der kann es ja in
# die Breite verzerren und dann minimal noch stauchen, damit es witzig reinpasst“. Vorher: Ausschnitt füllt 16:9 → bei 9:16 blieb
# ein Streifen von 32 % der Höhe (Gesichter weg). Jetzt erst waagrecht strecken (Faktor (16/9 ÷ Seitenverhältnis)^0,8, bei 9:16
# ×2,5 – im Vergleichsbogen mit 0/0,5/0,65/0,8/1,0 der beste: ganze Szene drin, deutlich verzerrt), der Rest wird beschnitten.
# Steht im „crop“ des Clips → Bewegungsmessung, Motiv-Kamera, Bild-KI und Neu-Rendern sehen dasselbe Bild.
SQUASH_STRETCH = 0.8


def squash_stretch(path, crop=None):
    info = media_probe(path)
    if not info:
        return None
    w, h = (info[1], info[0]) if info[4] in (90, 270) else (info[0], info[1])
    m = re.match(r"crop=(\d+):(\d+)", crop or "")
    if m:
        w, h = int(m.group(1)), int(m.group(2))
    a = w / float(h or 1)
    for f in re.findall(r"scale=trunc\(iw\*([\d.]+)/2\)\*2:ih", crop or ""):   # v2.35: Pixel-Ausgleich mitrechnen
        a *= float(f)
    if a >= 0.9:
        return None
    return round((16 / 9.0 / a) ** SQUASH_STRETCH, 3)


# v2.22 – „einen Clip von Anfang an laufen lassen – wo ich den Anfang definitiv haben muss, weil danach verschickte Sachen passieren“.
# Clip mit „from0“ (Schalter ⏮ in „Deine Auswahl“): seine erste Einstellung im Video beginnt bei Sekunde 0 des Clips, die anderen
# Einstellungen dieses Clips werden dahinter neu gelegt (relay_clip, vorwärts). Auch wenn es der Hook ist.
def pin_start(picks, sources, rnd, job=None):
    for c in sources:
        if not c.get("from0"):
            continue
        idx = [i for i, p in enumerate(picks) if p["path"] == c["path"]]
        if not idx or picks[idx[0]]["start"] < 0.05:
            if idx:
                picks[idx[0]]["pin0"] = True
            continue
        f = idx[0]
        items = [{"w": picks[k]["L"] * picks[k]["speed"], "glue": n > 0 and k == idx[n - 1] + 1,   # direkt danach: läuft nahtlos weiter
                  "fixed": 0.0 if k == f else None} for n, k in enumerate(idx)]
        st = relay_clip(picks[f]["c"], items, rnd)
        if st:
            for k, x in zip(idx, st):
                picks[k] = dict(picks[k], start=x)
        else:                                            # passt nicht anders: nur die erste setzen, die anderen bleiben
            picks[f] = dict(picks[f], start=0.0)
        picks[f]["pin0"] = True
        if job:
            job.say("  %s läuft ab der ersten Sekunde (wie gewünscht)" % (c.get("term") or "Clip"))
    return picks


# v2.58 – ein Zoom, den du selbst gefilmt hast (zoom_moves), gehört ganz ins Video: kurz davor rein, durchlaufen lassen, danach raus.
ZOOM_VOR, ZOOM_NACH = 0.35, 0.4


def _zoom_legen(c, picks, idx, paare, rnd):
    """Einstellungen eines Clips so legen, dass jede (Einstellung, Zoom) in paare den Zoom ganz zeigt. → neue Einstellungen oder None."""
    dur, neu, wo = float(c.get("dur") or 0), {k: dict(picks[k]) for k in idx}, dict(paare)
    for vor in (ZOOM_VOR, 0.6, 0.15, 0.9):
        items = []
        for n, k in enumerate(idx):
            p, z = neu[k], wo.get(k)
            sp, fest = picks[k]["speed"], picks[k]["start"] if picks[k].get("pin0") else None
            if z:
                dz = z["b"] - z["a"]
                sp = max(sp, (dz + 0.3) / p["L"])        # knapp: die Stelle läuft etwas schneller, statt den Zoom abzuschneiden
                w = p["L"] * sp
                if sp > 1.6:
                    return None
                v = min(vor, max(0.1, w - dz - 0.1))
                fest = max(0.0, min(z["a"] - v, dur - w - 0.1))
                if fest > z["a"] or fest + w < z["b"]:
                    return None
            p["speed"] = round(sp, 3)
            items.append({"w": p["L"] * sp, "glue": n > 0 and k == idx[n - 1] + 1, "fixed": fest})
        f = [(it["fixed"], it["fixed"] + it["w"]) for it in items if it["fixed"] is not None]
        if any(b0 < a1 + 0.05 for (_, a1), (b0, _) in zip(f, f[1:])):
            continue                                     # überlappt oder läuft rückwärts
        st = relay_clip(c, items, rnd)
        if not st:
            continue
        for k, x in zip(idx, st):
            neu[k].update(start=round(x, 3), need=round(min(neu[k]["L"] * neu[k]["speed"] + 0.4, max(0.3, dur - x)), 3))
        if any(b == a + 1 and same_clip_jump(neu[a], neu[b]) for a, b in zip(idx, idx[1:])):
            continue
        if any(crosses_cut(c, neu[k]["start"], neu[k]["L"] * neu[k]["speed"]) for k in idx):
            continue                                     # lieber kein ganzer Zoom als ein fremder Schnitt mitten in der Einstellung
        for k in wo:
            neu[k].update(pin0=True, zoom=True)
            neu[k].pop("grid", None)                     # kein Ranschnitt mitten im Zoom
            if neu[k].get("hook"):
                neu[k]["hookcam"] = "still"              # deine Kamera bewegt sich schon
        return neu
    return None


def _zoom_einzeln(c, picks, idx, zs):
    """v2.59: Passt der Zoom nicht in die Reihenfolge vorwärts durch den Clip (knappes Material), nur EINE Einstellung verschieben – so,
    dass sie den Zoom ganz zeigt und keine Stelle doppelt kommt. → {Nummer: Einstellung} oder None."""
    dur, best = float(c.get("dur") or 0), None
    for z in zs:
        for k in idx:
            p = picks[k]
            w = p["L"] * p["speed"]
            if p.get("pin0") or w < z["b"] - z["a"] + 0.2 or k - 1 in idx or k + 1 in idx:
                continue                                 # Nachbar aus demselben Clip → würde springen
            for n in range(int(max(0.0, dur - w - 0.1) / 0.05) + 1):
                x = n * 0.05
                if x > z["a"] - 0.1 or x + w < z["b"] + 0.1 or any(x - 0.02 < q < x + w + 0.02 for q in c.get("cuts") or ()):
                    continue
                if any(x < picks[q]["start"] + picks[q]["L"] * picks[q]["speed"] + 0.05 and picks[q]["start"] < x + w + 0.05 for q in idx if q != k):
                    continue
                d = abs(z["a"] - ZOOM_VOR - x) - abs(z["k"])
                if best is None or d < best[0]:
                    best = (d, k, x, w)
    if not best:
        return None
    _, k, x, w = best
    p = dict(picks[k], start=round(x, 3), need=round(min(w + 0.4, max(0.3, dur - x)), 3), pin0=True, zoom=True)
    for q in ("grid", "mot", "cstat", "subj"):
        p.pop(q, None)
    if p.get("hook"):
        p["hookcam"] = "still"
    return {k: p}


def pin_zoom(picks, sources, rnd, job=None):
    """Möglichst alle gefilmten Zooms ins Video: jeder bekommt eine Einstellung, die ohnehin diesen Clip zeigt (Schnitte im Takt bleiben)."""
    for c in sources:
        zs = c.get("zooms") or []
        idx = [i for i, p in enumerate(picks) if p["path"] == c["path"]]
        if not zs or not idx:
            continue
        frei = [k for k in idx if not picks[k].get("pin0")]
        best = None
        for m in range(min(len(zs), len(frei), 3), 0, -1):
            wahl = [list(zip(ks, z)) for z in itertools.combinations(zs, m) for ks in itertools.combinations(frei, m)]
            rnd.shuffle(wahl)
            wahl.sort(key=lambda w: -sum(abs(z["k"]) for _, z in w))
            for w in wahl[:60]:
                best = _zoom_legen(c, picks, idx, w, rnd)
                if best:
                    break
            if best:
                break
        if not best:
            best, m = _zoom_einzeln(c, picks, idx, zs), 1
        if best:
            for k, p in best.items():
                picks[k] = p
            if job:
                job.say("  %s: %s ganz im Video" % (c.get("term") or "Clip", "dein Zoom ist" if m == 1 else "%d deiner Zooms sind" % m))
        elif job:
            job.say("  %s: für deinen Zoom war keine Einstellung lang genug" % (c.get("term") or "Clip"))
    return picks


def organic_length(sources, style, bpm, rnd, lo=15.0, hi=40.0):
    """Länge nach Material und Stil, eingerastet auf volle 8-Takt-Abschnitte (32 Schläge)."""
    b = 60.0 / (bpm if bpm and bpm > 0 else 120)
    material = sum(min(float(s.get("dur") or 0), 25.0) for s in sources)
    factor = {"flow": 1.3, "slow": 1.2, "hook": 1.0, "mid": 1.0, "fast": 0.85, "burst": 0.75}.get(style, 1.0)
    want = max(lo, min(hi, material * 1.3 * factor * rnd.uniform(0.85, 1.15)))
    for unit in (32 * b, 16 * b, 4 * b):          # 8 Takte, sonst 4 Takte, sonst 1 Takt
        cands = [k * unit for k in range(1, 400) if lo - 0.01 <= k * unit <= hi + 0.01]
        if cands:
            return min(cands, key=lambda x: abs(x - want))
    return want


def best_start(s, need, rnd, avoid=()):
    """Startpunkt mit viel Bewegung, möglichst nicht dort, wo der Clip schon lief."""
    hi = max(0.3, s["dur"] - need - 0.3)
    cands = [rnd.uniform(0.3, hi) for _ in range(24)] + [0.3]
    act = s.get("act")
    top = (sorted(act)[int(len(act) * 0.75)] or 1.0) if act else 1.0

    cands += [c + 0.05 for c in s.get("cuts") or () if 0.3 <= c + 0.05 <= hi]   # direkt nach einem Schnitt beginnen

    def score(x):
        a = min(1.0, window_activity(act, x, max(0.5, need - 0.9)) / top) if act else 0.5
        fresh = min(1.0, min([abs(x - u) for u in avoid] or [99]) / max(2.0, need))
        return a + 0.4 * fresh - (1.5 if crosses_cut(s, x, need) else 0.0)
    return max(cands, key=score)


def frame_aesthetics(path, t, crop=None):
    """Grobe Bild-Ästhetik eines Standbilds (64×36), angelehnt an die Forschung (siehe docs/SCHNITT-RECHERCHE.md):
    Farbigkeit (Hasler & Süsstrunk 2003), Kontrast/Figur-Grund (Verarbeitungsflüssigkeit, Reber et al. 2004),
    mittlere Detaildichte statt leer oder chaotisch (umgekehrtes U, Berlyne / Nadal et al. 2010) und
    vernünftige Belichtung. Ergebnis 0…1 – oder None, wenn das Bild nicht gelesen werden kann."""
    W, H = 64, 36
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + "scale=%d:%d,format=rgb24" % (W, H)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, t), "-i", path, "-frames:v", "1", "-vf", vf,
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        raw = r.stdout
    except Exception:
        return None
    n = W * H
    if len(raw) < n * 3:
        return None
    R, G, B = raw[0:n * 3:3], raw[1:n * 3:3], raw[2:n * 3:3]
    Y = [0.299 * r_ + 0.587 * g_ + 0.114 * b_ for r_, g_, b_ in zip(R, G, B)]
    rg = [r_ - g_ for r_, g_ in zip(R, G)]
    yb = [0.5 * (r_ + g_) - b_ for r_, g_, b_ in zip(R, G, B)]

    def ms(v):
        m = sum(v) / len(v)
        return m, (sum((x - m) ** 2 for x in v) / len(v)) ** 0.5
    mrg, srg = ms(rg)
    myb, syb = ms(yb)
    colorful = (srg ** 2 + syb ** 2) ** 0.5 + 0.3 * (mrg ** 2 + myb ** 2) ** 0.5
    my, contrast = ms(Y)
    grad = sum(abs(Y[i] - Y[i + 1]) + abs(Y[i] - Y[i + W]) for i in range(n - W - 1)) / (n - W - 1)
    expo = 1.0 if 40 <= my <= 200 else max(0.0, 1 - min(abs(my - 40), abs(my - 200)) / 40.0)
    mid = max(0.0, 1 - abs(grad - 14.0) / 14.0)          # Detail: nicht leer (≈0), nicht Rauschen (≫28)
    return round(0.32 * min(1, colorful / 55.0) + 0.3 * min(1, contrast / 55.0) + 0.23 * mid + 0.15 * expo, 3)


def choose_hook(picks, sources, rnd):
    """Die erste Einstellung ist der Hook: sie steht länger und soll das schönste/spannendste Bild sein.
    Probiert pro Clip ein paar Stellen und nimmt die mit der besten Bild-Ästhetik (ruhige Bewegung erlaubt)."""
    h = next((i for i, p in enumerate(picks[:6]) if p.get("hookat")), 0)
    if len(picks) < 2 or picks[h]["L"] < 1.8:
        return picks
    p0 = picks[h]
    is_hook = p0.get("intro") != "build"                # „ohne Hook“: schönste Stelle ja, aber keine Hook-Kamera
    L, sp = p0["L"], p0["speed"]
    need = L * sp + 1.0
    best = None
    T_h = sum(p["L"] for p in picks[:h])                 # v2.19: Hook aus dem gewünschten Clip (dein Clip 1 / passt zum Text)
    nah = {id(s_): zu_frueh([p["path"] for p in picks[:h]] + [s_["path"]] + [p["path"] for p in picks[h + 1:]], len(sources))
           for s_ in sources}                            # v2.97: das schönste Bild, aber nicht aus einem Clip, der eben erst lief
    gut = [s_ for s_ in sources if nah[id(s_)] <= min(nah.get(id(p0["c"]), 0.0), min(nah.values()) + 0.5)]
    want = [s_ for s_ in sources if wish_of(s_, T_h, L) >= 0.5 and float(s_.get("dur") or 0) >= need + 0.6]
    if T_h < 0.05 and any(s_.get("first") for s_ in want):
        want = [s_ for s_ in want if s_.get("first")]
    for s_ in (want[:1] or gut or sources):
        dur = float(s_.get("dur") or 0)
        if dur < need + 0.6:
            continue
        hi = dur - need - 0.3
        lo = min(12.0, dur * 0.03) if dur > 120 else 0.3
        cands = [lo + (hi - lo) * min(0.97, max(0.03, f + rnd.uniform(-0.12, 0.12))) for f in (0.15, 0.45, 0.75)]  # jedes Mal andere Stellen
        if any(crosses_cut(s_, st, L * sp + 0.4) for st in cands):   # v3.2: schon geschnittener Clip → in ein Stück ohne Schnitt legen
            gr = [lo] + [c for c in s_.get("cuts") or () if lo < c < dur - 0.05] + [dur - 0.05]
            lang = sorted(((b - a, a) for a, b in zip(gr, gr[1:]) if b - a >= L * sp + 0.12), reverse=True)[:3]
            cands = [a + 0.05 + rnd.random() * max(0.0, w - L * sp - 0.12) for w, a in lang] or cands
        act = s_.get("act")
        if act:
            top = sorted(act)[int(len(act) * 0.75)] or 1.0
        for st in cands:
            cross = crosses_cut(s_, st, L * sp)
            if cross and not want:                       # gewünschter Clip (Clip 1 / Text): lieber mit Schnitt als gar nicht
                continue
            a = frame_aesthetics(s_["path"], st + L * sp * 0.5, s_.get("crop"))
            if a is None:
                continue
            liv = min(1.0, window_activity(act, st, L * sp) / top) if act else 0.6
            sc = a * (0.75 + 0.25 * liv) * rnd.uniform(0.88, 1.12) * (0.5 if cross else 1.0)
            j = clip_judge_at(s_, [st + L * sp * 0.3, st + L * sp * 0.7], s_.get("term") or "")
            if j:                                        # Bild-KI: keine Texttafel als Hook, lieber schön + passend
                pb = max(clip_penalty(x["bad"]) for x in j)
                ae = sum(x["aes"] for x in j) / len(j)
                rel = sum(x["rel"] for x in j) / len(j)
                sc *= (1 - 0.85 * pb) * max(0.8, min(1.25, 1 + 0.12 * (ae - 4.5))) * max(0.85, min(1.15, 1 + 2 * (rel - 0.22)))
            if best is None or sc > best[0]:
                best = (sc, s_, st, a)
    if best:
        _, s_, st, a = best
        need = min(need, max(L * sp, float(s_.get("dur") or 0) - st - 0.02))
        q = dict(p0, c=s_, path=s_["path"], start=st, need=need, hook=is_hook, aesth=a)
        picks = picks[:h] + [q] + picks[h + 1:]
        for j in (h - 1, h + 1):                         # Nachbarn nicht aus derselben Stelle schneiden
            if 0 <= j < len(picks) and picks[j]["c"] is s_ and abs(picks[j]["start"] - st) < need:
                picks[j] = dict(picks[j], start=min(max(0.0, float(s_.get("dur") or 0) - picks[j]["need"] - 0.3), st + need + 0.5))
    else:
        picks[h] = dict(p0, hook=is_hook)
    return picks


def polish_picks(picks, rnd, job=None):
    """Tote Bilder vermeiden: jede längere Einstellung bekommt eine Stichprobe (Ästhetik in der Mitte).
    Ist das Bild fast leer (schwarz, Abspann, Testbild …), werden andere Stellen im selben Clip probiert."""
    fixed = 0
    for i, p in enumerate(picks):
        if p.get("hook") or p["L"] < 1.0:
            continue
        s_, vis = p["c"], p["L"] * p["speed"]
        dur = float(s_.get("dur") or 0)
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.3      # lange Archiv-Rollen: Vorspann/Startband meiden

        def look_at(st):          # zwei Stichproben – ein schönes Bild in der Mitte rettet keinen leeren Anfang
            v = [frame_aesthetics(s_["path"], st + vis * f, s_.get("crop")) for f in (0.2, 0.75)]
            v = [x for x in v if x is not None]
            if not v:
                return None
            j = clip_judge_at(s_, [st + vis * 0.5]) if clip_ready() else None
            pb = clip_penalty(j[0]["bad"]) if j else 0.0  # Bild-KI: Texttafel/Abspann/Logo zählt wie ein leeres Bild
            return min(v) * (1 - 0.8 * pb)
        a = look_at(p["start"])
        if a is None or (a >= 0.33 and p["start"] >= lead):
            continue
        hi = dur - p["need"] - 0.3
        if hi <= lead + 0.5:
            continue
        best = (a if p["start"] >= lead else -1, p["start"])
        for _ in range(4):
            st = rnd.uniform(lead, hi)
            if crosses_cut(s_, st, vis + 0.4):
                continue
            b = look_at(st)
            if b is not None and b > best[0] + 0.08:
                best = (b, st)
        if best[1] != p["start"]:
            picks[i] = dict(p, start=best[1])
            fixed += 1
    if fixed and job:
        job.say("  %d fast leere Stellen (schwarz/Abspann%s) durch bessere ersetzt" % (fixed, "/Texttafel – Bild-KI" if clip_ready() else ""))
    return picks


def remember_look(look, mode=None):
    """v2.8 – Bericht 20:16: „den organischen Look mach ich immer weg“. Neue Videos starteten mit dem Look vom letzten
    BAUEN – auch wenn du danach jedes Mal umgestellt hast. Jetzt merkt sich das Programm den Look, den du zuletzt
    gewählt oder gesendet hast, als Start für das nächste Video."""
    if look not in LOOK_NAMES or look == "mix":
        return
    c = load_json(CFG, {})
    last = c.setdefault("last", {})
    last["lookEins" if mode == "eins" else "lookMulti"] = look
    save_json(CFG, c)


def plan_score(picks, style="mid", nclips=0):
    """v2.8 – Wie würde ein Cutter diesen Schnittplan finden? Höher = besser. Bewertet nur, was man sieht:
    Clip-Sprünge, ungleich gebremste Einstellungen, tote Stellen, Mini-Schnitte ohne Grund, doppelte Stellen, Rücksprünge."""
    n = len(picks)
    if not n:
        return -99.0
    sc = 1.2 * wish_score(picks)                         # v2.19: dein Clip 1 vorne, Bild passt zum Text
    sc -= 3.0 * sum(same_clip_jump(a, b) for a, b in zip(picks, picks[1:]))
    sc -= 1.2 * zu_frueh([p["path"] for p in picks], nclips)       # v2.97: derselbe Clip kommt zu schnell wieder
    sp = [round(p["speed"], 2) for p in picks]
    base = max(set(sp), key=lambda v: (sum(1 for x in sp if abs(x - v) < 0.01), v))
    sc -= 0.5 * sum(max(0.0, base - x) / 0.1 for x in sp)          # einzelne gebremste Einstellungen sieht man
    acts = []
    for p in picks:
        act = p["c"].get("act")
        if act:
            top = sorted(act)[int(len(act) * 0.75)] or 1.0
            acts.append(min(1.0, window_activity(act, p["start"], max(0.5, p["L"] * p["speed"])) / top))
    if acts:
        sc += 2.0 * sum(acts) / len(acts)
    h = next((i for i, p in enumerate(picks) if p.get("hookat")), -1)
    if style in ("mid", "flow", "slow", "calm"):
        sc -= 0.4 * sum(1 for i, p in enumerate(picks) if p["L"] < 0.5 and i > h)   # Mini-Schnitte nach dem Anfang
        sc -= 0.3 * sum(1 for i, p in enumerate(picks) if p["L"] > 6.5 and i != h)  # sehr lange Standbilder
    tgt = ASL_TARGET.get(style)
    if tgt and any(p.get("scene") for p in picks):       # v2.23: Szenen sind länger, der Takt kommt über scene_split
        tgt = sum(SCENE_LEN.get(style, SCENE_LEN["mid"])) / 2.0
    body = [p["L"] for i, p in enumerate(picks) if i != h]
    if tgt and body:                                     # v2.13: Tempo des Schnitts passt zum Stil (Umpacken kann zusammenlegen)
        sc -= 1.2 * abs(math.log((sum(body) / len(body)) / tgt))
        sc -= 0.4 * sum(1 for x in body if x > 2.4 * tgt)
    by = {}
    for i, p in enumerate(picks):
        by.setdefault(p["path"], []).append(i)
    for idx in by.values():
        iv = [(picks[i]["start"], picks[i]["start"] + picks[i]["L"] * picks[i]["speed"], i) for i in idx]
        for a, b in zip(iv, iv[1:]):
            if b[0] < a[0] - 0.1 and h not in (a[2], b[2]):
                sc -= 0.3                                # Rücksprung in der Zeit
        for j, a in enumerate(iv):
            for b in iv[j + 1:]:
                if min(a[1], b[1]) - max(a[0], b[0]) > 0.04:
                    sc -= 3.0                            # dieselbe Stelle zweimal
    return sc


def schnitt_frei(picks, bpm, grid, rnd, job=None):
    """v3.2: Bleibt eine Einstellung über einem fremden Schnitt liegen (der Clip ist selbst schon geschnitten und kein Stück lang genug), wird sie auf
    einem Schlag geteilt, jedes Teil aus einem Stück ohne Schnitt. Dann wechselt das Bild im Takt statt irgendwo. Geht das nicht, bleibt sie."""
    takt = 60.0 / (bpm if bpm and bpm > 0 else 120)
    while takt < 0.45:
        takt *= 2
    out, T, n = [], 0.0, 0
    for i, p in enumerate(picks):
        L, sp, c = p["L"], p["speed"], p["c"]
        t0, T = T, T + L
        teile = None
        if not p.get("zoom") and not p.get("pin0") and L >= 1.2 and crosses_cut(c, p["start"], L * sp):
            dur = float(c.get("dur") or 0)
            belegt = sorted((q["start"] - 0.1, q["start"] + q["L"] * q["speed"] + 0.1) for k, q in enumerate(picks) if k != i and q["path"] == p["path"])
            stuecke = []
            gr = [0.1] + [x for x in c.get("cuts") or () if 0.1 < x < dur - 0.05] + [dur - 0.05]
            for a, b in zip(gr, gr[1:]):
                x = a + 0.05
                for u, v in belegt + [(b - 0.05, b)]:
                    if min(u, b - 0.05) - x >= 0.6 * sp:
                        stuecke.append((x, min(u, b - 0.05)))
                    x = max(x, v)
            schlag = [b - CUT_LEAD - t0 for b in grid["beats"]] if grid else [k * takt for k in range(1, int(L / takt) + 1)]
            schlag = [round(round(x * 30) / 30.0, 4) for x in schlag if 0.55 <= x <= L - 0.55]
            for m in (1, 2, 3):
                wahl = [w for w in itertools.islice(itertools.combinations(schlag, m), 400) if all(b - a >= 0.55 for a, b in zip(w, w[1:]))]
                rnd.shuffle(wahl)
                wahl.sort(key=lambda w: max(b - a for a, b in zip((0.0,) + w, w + (L,))))        # möglichst gleich lange Teile
                for w in wahl[:40]:
                    laen, frei, lage = [b - a for a, b in zip((0.0,) + w, w + (L,))], list(stuecke), {}
                    for k in sorted(range(len(laen)), key=lambda k: -laen[k]):
                        geht = [g for g in frei if g[1] - g[0] >= laen[k] * sp]
                        if not geht:
                            break
                        g = min(geht, key=lambda g: (abs(g[0] - p["start"]), g[0]))
                        frei.remove(g)
                        lage[k] = g[0] + rnd.random() * (g[1] - g[0] - laen[k] * sp)
                    if len(lage) < len(laen):
                        continue
                    teile = []
                    for k, l_ in enumerate(laen):
                        q = {x: y for x, y in p.items() if x != "grid" and not (k and x in ("hook", "hookat", "hookcam", "intro", "aesth"))}
                        q.update(L=round(l_, 4), start=round(lage[k], 3))
                        q["need"] = round(max(l_ * sp, min(l_ * sp + 0.3, dur - lage[k] - 0.02)), 3)
                        teile.append(q)
                    if (out and same_clip_jump(out[-1], teile[0])) or (i + 1 < len(picks) and same_clip_jump(teile[-1], picks[i + 1])):
                        teile = None
                        continue
                    break
                if teile:
                    break
        n += bool(teile)
        out += teile or [p]
    if n and job:
        job.say("  %d× im Takt geteilt, weil der Clip dort selbst schon geschnitten ist" % n)
    return out


def plan_best(sources, total, style, bpm, slowmo, speedups, rnd, drop, intro, grid, anchors, job=None, n=6, budget=8.0, kraft=None, alt=None):
    """v2.8 – Bericht 20:16: „ist bisher Glücksspiel, ob richtig cool oder mega AI und kacke geschnippelt“. Statt EINEN
    Schnittplan zu würfeln, werden mehrere gewürfelt, schnell durchgerechnet (Verteilen, Abwechseln) und wie von einem
    Cutter bewertet (`plan_score`). Nur der beste geht weiter in Hook-Suche, Feinschliff und Rendern. Neu mischen = neue
    Kandidaten, also trotzdem jedes Mal anders – aber nie der schlechteste Wurf."""
    t0, cands = time.time(), []
    for k in range(n):
        r_ = random.Random(rnd.random())
        reihe = mix_reihe(sources, r_) if alt else sources       # v3.1: Neu mischen führt die Clips in anderer Reihenfolge ein
        pk = snap_to_beats(plan_picks(reihe, total, style, bpm, slowmo, speedups, r_, drop, intro, kraft), grid, total, anchors, drop)
        try:
            test = unique_windows([dict(p) for p in pk], sources, random.Random(r_.random()), None)
            sc = plan_score(test, style, len(sources)) - (MIX_ANDERS * mix_gleich(test, alt) if alt else 0)
        except Exception as e:                           # Bewertung darf nie das Video kosten
            logline("plan_score: %r" % e)
            sc = -50.0
        cands.append((sc, k, pk))
        if time.time() - t0 > budget and cands:
            break
    cands.sort(key=lambda c: (-c[0], c[1]))
    sc, k, picks = cands[0]
    if job and len(cands) > 1:
        job.say("  Schnittplan: bester von %d Entwürfen (Bewertung %.1f, schwächster %.1f)" % (len(cands), sc, cands[-1][0]))
    picks = choose_hook(picks, sources, rnd)
    picks = polish_picks(picks, rnd, job)
    picks = pin_zoom(pin_start(unique_windows(picks, sources, rnd, job), sources, rnd, job), sources, rnd, job)
    return mark_wished(schnitt_frei(picks, bpm, grid, rnd, job))


def plan_phrase(sources, total, bpm, slowmo, rnd, intro=None, drop=0, style="mid", kraft=None):
    """Ab 2 Clips (bis v2.96 nur bis 4): ruhige, musikalische Montage. Schnitte auf Taktgrenzen (meist 2 Takte),
    Clips wechseln sich ab und laufen dabei weiter statt wild zu springen – wirkt wie von Hand geschnitten."""
    bar = 4 * 60.0 / (bpm if bpm and bpm > 0 else 120)
    lens = phrase_lengths(total, bpm, style, rnd, drop)  # v2.13: Puls statt Takt (vorher 2 Takte = bei 81 BPM 5,9 s)
    lens, at = shape_intro(lens, bar, intro, rnd, drop)
    order = sorted(sources, key=lambda x: -float(x.get("dur") or 0))
    for s in order:
        s["pos"], s["usedw"] = None, []
    # v2.8: Wenig Material (Bericht 20:16: 10 s + 16 s für 20,6 s) → EIN Tempo für alles, leicht langsamer. Vorher wurden
    # einzelne Einstellungen zufällig bis ×0,55 gebremst, damit alles reinpasst – das wirkte zusammengeschustert.
    mat = sum(max(0.0, float(x.get("dur") or 0) - 0.6) for x in order) or 1.0
    uni = 1.0
    if slowmo and total / mat > 0.55:
        uni = max(0.75, min(1.0, round(0.65 * mat / total / 0.05) * 0.05))
    picks, prev, T = [], None, 0.0
    solo = at if at is not None and (intro or {}).get("kind") != "build" else None   # „ohne Hook“: von Anfang an bündeln
    blocks = scene_blocks([x for x in lens if x > 0.05], solo, drop, style, rnd, kraft,
                          scene_faktor(len(sources), total, style))   # v2.23: Szenen statt Einzelschnitte
    first = (solo + 1) if solo is not None else 0
    seen, intro_q = {}, [x for x in sources]            # Einführen in deiner Reihenfolge (Clip 1 zuerst)
    for bi, (L, offs) in enumerate(blocks):
        pool = [x for x in order if x is not prev] or order
        if bi == 0 and any(x.get("first") for x in pool):     # v2.23: Clip 1 macht immer den Anfang
            pool = [x for x in pool if x.get("first")]
        fresh = [x for x in intro_q if x in pool and id(x) not in seen]
        if bi >= first and fresh and (L >= READ_MIN - 0.05 or len(seen) < 1) and \
                not any(wish_of(x, T, L) >= 0.5 for x in pool if x not in fresh):
            s = fresh[0]                                 # noch nicht gezeigt → jetzt einführen
        elif len(pool) == 1:
            s = pool[0]
        else:                                            # zurück zum am längsten nicht gesehenen (mit etwas Zufall + Wünschen)
            if L < READ_MIN - 0.05 and bi >= first:      # kurze Szene: nur Bekanntes, nichts Neues einführen
                pool = [x for x in pool if id(x) in seen] or pool
            left = [max(0.5, float(x.get("dur") or 0) - (x["pos"] or 0)) for x in pool]
            age = [bi - seen.get(id(x), -3) for x in pool]
            s = rnd.choices(pool, [(a ** 2) * min(1.0, lf / 3.0) * rnd.uniform(0.8, 1.25) * (1 + 30 * wish_of(x, T, L))
                                   for a, lf, x in zip(age, left, pool)])[0]
        seen[id(s)] = bi
        T += L
        prev = s
        speed = uni if uni < 1.0 else (0.8 if slowmo and style != "burst" and L >= 2.5 and rnd.random() < 0.25 else 1.0)
        need = L * speed + 0.6
        if need > s["dur"] - 0.2:
            speed = max(0.6, (s["dur"] - 0.8) / L)
            need = L * speed + 0.4
        st = s["pos"]
        if st is None or st + need > s["dur"] - 0.2 or crosses_cut(s, st, need):
            st = best_start(s, need, rnd, s["usedw"])     # Anfang bzw. neuer Abschnitt mit viel Bewegung
        st = max(0.0, min(st, s["dur"] - need - 0.1))
        s["usedw"].append(st)
        s["pos"] = st + L * speed                       # nächstes Mal geht's dort weiter
        q = {"c": s, "L": round(L, 3), "speed": speed, "need": need, "path": s["path"], "start": st, "phrase": True, "scene": True}
        if offs:
            q["grid"] = offs
        picks.append(q)
    return mark_intro(picks, (min(at, len(picks) - 1) if at is not None else None), intro)


def plan_picks(sources, total, style, bpm, slowmo, speedups, rnd, drop=0, intro=None, kraft=None):
    if style in ("mid", "flow", "burst") and len(sources) >= 2:
        return plan_phrase(sources, total, bpm, slowmo, rnd, intro, drop, style, kraft)
    """Schnittfolge: zufällig springen, nie zweimal derselbe Clip direkt hintereinander,
    außer als bewusster Rücksprung (Stotterer)."""
    for s in sources:
        s["last"], s["usedw"] = None, []
    rstyle = style
    if len(sources) <= 2 and style in ("mid", "fast"):
        rstyle = {"mid": "slow", "fast": "mid"}[style]   # wenig Material → weniger, längere Schnitte
    raw = (phrase_lengths(total, bpm, style, rnd, drop) if style in PHRASES      # v2.13: auch bei 1 oder 5+ Clips
           else plan_rhythm(total, rstyle, bpm, rnd, drop))
    b = 60.0 / (bpm if bpm and bpm > 0 else 120)
    cap = max(2 * 4 * b, 3.0)                     # höchstens ~2 Takte am Stück
    if style != "flow":
        r2 = []
        for x in raw:
            while x > cap + 0.01:
                r2.append(cap); x -= cap
            r2.append(x)
        raw = r2
    raw, at = shape_intro(raw, 4 * b, intro, rnd, drop) if intro else (hook_lengths(raw, 4 * b, drop), 0)
    if len(sources) == 1 and style in ("calm", "slow", "flow"):
        raw, at = [total], 0   # nur ein Clip gewählt: eine durchgehende Einstellung ohne Schnitt
    cuts, acc = [0], 0.0
    for x in raw:
        acc += x
        cuts.append(int(round(acc * 30)))
    lengths = [(cuts[i + 1] - cuts[i]) / 30.0 for i in range(len(raw)) if cuts[i + 1] > cuts[i]]
    picks, prev, T = [], None, 0.0
    for L in lengths:
        T0, T = T, T + L
        # v2.7: „zeigt beim ersten Schnitt das gleiche Video ein paar Sekunden später – macht keinen Sinn, wirkt KI“.
        # Absichtliche Sprünge/Stotterer im selben Clip gibt es nur noch, wenn es nur einen Clip gibt.
        stutter = len(sources) == 1 and style != "flow" and prev is not None and prev["last"] is not None and rnd.random() < 0.12
        if stutter:
            s = prev
        else:
            pool = [x for x in sources if x is not prev] or sources
            s = rnd.choices(pool, [min(30.0, max(3.0, float(x.get("dur") or 10))) * x.get("clean", 1.0) * (1 + 30 * wish_of(x, T0, L))
                                   for x in pool])[0]   # lange Clips öfter, Abspann-Rollen seltener; v2.19: Wunsch (Clip 1, Text)
        speed = rnd.choice([0.5, 0.6, 0.75]) if slowmo and L >= 1.0 and rnd.random() < 0.4 else 1.0
        if speedups and rnd.random() < 0.2:
            speed = rnd.choice([1.6, 2.0])
        need = L * speed + 1.0
        if s["dur"] < need + 0.6:
            speed = max(0.25, (s["dur"] - 1.4) / L)
            need = L * speed + 0.9
        vis = L * speed + 0.4                # tatsächlich sichtbarer Teil (need enthält Reserve)
        if stutter and s.get("act"):
            st0 = max(0.0, min(s["last"], s["dur"] - need - 0.3))
            top = sorted(s["act"])[int(len(s["act"]) * 0.75)] or 1.0
            if window_activity(s["act"], st0, max(0.5, need - 0.9)) < 0.45 * top:
                stutter = False          # Rücksprung würde in eine tote Stelle laufen
        if stutter and crosses_cut(s, max(0.0, min(s["last"], s["dur"] - need - 0.3)), vis):
            stutter = False
        if stutter:
            start = max(0.0, min(s["last"], s["dur"] - need - 0.3))
        else:
            hi = max(0.3, s["dur"] - need - 0.3)
            cands = [rnd.uniform(0.3, hi) for _ in range(24)]
            cands += [c + 0.05 for c in s.get("cuts") or () if 0.3 <= c + 0.05 <= hi]
            act = s.get("act")
            if act:
                top = sorted(act)[int(len(act) * 0.75)] or 1.0
                capped = [min(v, top * 1.5) for v in act]      # harte Schnitte im Clip nicht überbewerten
                def score(x):
                    fresh = min(1.0, min([abs(x - u) for u in s["usedw"]] or [99]) / max(2.0, need))
                    rep = 0.45 if fresh < 0.5 else 0.0             # fast gleiche Stelle wie schon benutzt
                    return (min(1.0, window_activity(capped, x, max(0.5, need - 0.9)) / top) + 0.25 * fresh - rep
                            - (1.5 if crosses_cut(s, x, vis) else 0.0))
                start = max(cands, key=score)
            else:
                start = max(cands, key=lambda x: min([abs(x - u) for u in s["usedw"]] or [999]) - (999 if crosses_cut(s, x, vis) else 0))
            s["usedw"].append(start)
        s["last"] = start
        picks.append({"c": s, "L": L, "speed": speed, "need": need, "path": s["path"], "start": start})
        prev = s
    return mark_intro(picks, at, intro)


FX_NAMES = {"light": " · Effekte leicht", "on": " · Chaos", True: " · Chaos"}
FX_KEY = lambda c: {"light": "leicht", "on": "stark", True: "stark"}.get(c, "aus")
CUTS = {"weich": ("flow", "off"), "normal": ("mid", "light"), "hart": ("burst", "on")}
CUT_NAMES = {"weich": "Weich", "normal": "Normal", "hart": "Hart"}
MODES = {"eins": ("roh", "calm", "off"), "signature": ("vhs", "mid", "light"), "hart": ("vhs", "burst", "on"), "dreamy": ("dusk", "flow", "off")}
LOOK_NAMES = {"orig": "Original", "roh": "VHS dezent", "organic": "Super 8", "dream": "Traum", "vhs": "VHS", "film": "Film", "night": "Nacht", "dusk": "Dusk", "clean": "Clean", "mix": "Mix",
              "kino": "Kino-Print", "portrait": "Portrait-Film", "kunstlicht": "Kunstlicht 800", "bleich": "Bleichbad",
              "neonnoir": "Neon Noir", "sw": "Schwarzweiß hart", "infrarot": "Infrarot", "y2k": "Digicam 2003"}


def choose_variants(look, tempo, fx, rnd):
    """A = dein Modus. B = gleicher Schnitt, anderer Look. C = gleicher Look, anderer Schnitt bzw. andere
    Effekt-Stärke. So siehst du genau, was eine einzelne Änderung bewirkt. Gewichtet nach deinen Favoriten."""
    P = load_json(PREFS, {})

    def w(dim, key):
        sh, se = P.get(dim, {}).get(key, [0, 0])
        return (se + 1.0) / (sh + 2.0)

    chaos = {"on": "on", "light": "light"}.get(fx, 0)
    looks = [l for l in PICK_LOOKS if l != look]
    styles = [t for t in ("mid", "fast", "hook", "burst", "flow", "slow") if t != tempo]
    lk = rnd.choices(looks, [w("v_look", l) for l in looks])[0]
    if rnd.random() < 0.5:
        st, ch = rnd.choices(styles, [w("v_style", t) for t in styles])[0], chaos
    else:
        levels = [c for c in (0, "light", "on") if c != chaos]
        st, ch = tempo, rnd.choices(levels, [w("v_chaos", FX_KEY(c)) for c in levels])[0]
    return [(look, tempo, chaos, "A"), (lk, tempo, chaos, "B"), (look, st, ch, "C")]
