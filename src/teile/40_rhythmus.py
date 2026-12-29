# ---------------------------------------------------------------- Schnitt
def even(x):
    return int(round(x / 2.0)) * 2


STYLES = {"calm": "Ruhig (alle 2–4 Takte)", "slow": "Langsam", "mid": "Mittel", "fast": "Schnell", "hook": "Hook (ruhig → Drop → schnell)",
          "flow": "Fluss (lange, ruhige Einstellungen)", "burst": "Salven (harte schnelle Schnitte)"}


def plan_rhythm(total, tempo, bpm, rnd, drop=None):
    """Schnittrhythmus im Takt. Stile:
    slow/mid/fast  normale Schnitte, lange Halter, gelegentliche Salven
    hook           vor dem Drop nur lange Einstellungen, danach schnell mit Salven
    flow           lange Einstellungen (für Überblendungen)
    burst          fast nur harte schnelle Schnitte und Salven"""
    if tempo not in STYLES:
        tempo = "mid"
    b = 60.0 / (bpm if bpm and bpm > 0 else 120)

    def fit(base):
        while base * b < 0.3:
            base *= 2
        return base

    if tempo == "hook":
        # Drop: angegebene Sekunde oder ca. 35 % der Länge, auf den nächsten Takt (4 Schläge) gerundet
        d = drop if drop and 0 < drop < total else total * 0.35
        bar = 4 * b
        d = max(bar, round(d / bar) * bar)
    L = []
    while sum(L) < total - 0.05:
        t = sum(L)
        r = rnd.random()
        if tempo == "calm":
            L.append(fit(4) * rnd.choice([2, 2, 3, 4]) * b)   # 2–4 Takte pro Einstellung, keine Salven
        elif tempo == "flow":
            L.append(fit(4) * rnd.choice([2, 2, 3, 4]) * b)
        elif tempo == "burst":
            base = fit(1)
            if r < 0.35 and len(L) > 1:
                half = base / 2.0 if base * b / 2 >= 0.18 else base
                L += [half * b] * rnd.choice([4, 6, 8])
            elif r < 0.45:
                L.append(base * 4 * b)
            else:
                L.append(base * rnd.choice([1, 1, 2]) * b)
        elif tempo == "hook" and t < d - 0.01:
            seg = fit(4) * rnd.choice([2, 2, 4]) * b
            L.append(min(seg, d - t))                    # genau auf den Drop schneiden
        else:
            base = fit({"slow": 4, "mid": 2, "fast": 1, "hook": 1}[tempo])
            if r < (0.25 if tempo == "hook" else 0.15) and len(L) > 1:
                half = base / 2.0 if base * b / 2 >= 0.2 else base
                L += [half * b] * 4                      # Salve: 4 schnelle Schnitte
            elif r < 0.35:
                L.append(base * 4 * b)                   # langer Halter
            else:
                L.append(base * rnd.choice([1, 2, 2]) * b)
    while len(L) > 1 and sum(L) - L[-1] >= total:
        L.pop()
    L[-1] = total - (sum(L) - L[-1])
    if L[-1] < 0.25 and len(L) > 1:
        L[-2] += L.pop()
    return L


def plan_lengths(total, tempo, bpm, rnd):
    L = []
    if bpm and bpm > 0:
        b = 60.0 / bpm
        opts = {"slow": [8, 8, 4], "mid": [4, 4, 2, 8], "fast": [2, 2, 1, 4]}[tempo]
        while sum(L) < total - 0.05:
            k = rnd.choice(opts)
            while k * b < 0.4:
                k *= 2
            L.append(k * b)
    else:
        lo, hi = {"slow": (2.8, 5.0), "mid": (1.4, 2.8), "fast": (0.6, 1.4)}[tempo]
        while sum(L) < total - 0.05:
            L.append(rnd.uniform(lo, hi))
    over = sum(L) - total
    if over > 0:
        L[-1] -= over
        if L[-1] < 0.35 and len(L) > 1:
            L[-2] += L.pop()
    return L


# v2.13 – Bericht 07.12. 01:43: „der lässt eiskalt ein Video nach dem anderen ein paar Sekunden laufen – das ist nicht mal
# cutten“. Gemessen: „Normal“ hatte im Schnitt 3–5 s pro Einstellung (bei 62 BPM 5 s), weil in TAKTEN gerechnet wurde (2 Takte
# bei 81 BPM = 5,9 s); „Hart“ 0,5–0,8 s, dazwischen nichts. Jetzt: Puls = Schlag (oder 2 Schläge bei schnellen Songs), so dass
# er 0,55–1,15 s lang ist → Normal ≈ 1,5–2 s, Weich ≈ 3 s, Hart ≈ 1 s, egal wie schnell der Song ist. Geschnitten wird in
# Phrasen von 8 Pulsen mit Mustern, wie Cutter sie benutzen (Halten → Aufbauen, schneller werden in die nächste Phrase,
# Salven). Muster wiederholen sich nicht direkt; vor dem Drop wird beschleunigt, auf dem Drop gehalten.
PHRASES = {
    "mid": [([2, 2, 2, 2], 3.0), ([4, 2, 2], 2.0), ([2, 2, 4], 2.0), ([1, 1, 2, 2, 2], 2.0), ([2, 2, 2, 1, 1], 2.5),
            ([3, 3, 2], 1.5), ([2, 1, 1, 4], 1.5), ([4, 4], 0.6), ([2, 2, 1, 1, 1, 1], 1.0), ([3, 1, 2, 2], 1.0)],
    "flow": [([4, 4], 3.0), ([5, 3], 1.0), ([4, 2, 2], 1.5), ([2, 2, 4], 1.5), ([6, 2], 1.0), ([3, 5], 0.8), ([4, 3, 1], 0.6)],
    "burst": [([1, 1, 1, 1, 2, 2], 2.0), ([2, 1, 1, 2, 1, 1], 2.5), ([2, 2, 1, 1, 1, 1], 2.0), ([1, 1, 2, 1, 1, 2], 1.5),
              ([4, 1, 1, 1, 1], 1.0), ([0.5, 0.5, 0.5, 0.5, 1, 1, 2, 2], 0.8), ([2, 2, 2, 0.5, 0.5, 0.5, 0.5], 0.8),
              ([1, 1, 1, 1, 1, 1, 1, 1], 0.7)],
}
PHRASE_ACCEL = {"mid": ([2, 2, 2, 1, 1], [2, 2, 1, 1, 1, 1], [4, 2, 1, 1]), "flow": ([4, 2, 2], [6, 1, 1]),
                "burst": ([2, 2, 2, 0.5, 0.5, 0.5, 0.5], [1, 1, 1, 1, 0.5, 0.5, 0.5, 0.5, 1, 1])}
PHRASE_HOLD = {"mid": ([4, 2, 2], [4, 4], [3, 1, 2, 2]), "flow": ([6, 2], [5, 3]), "burst": ([4, 1, 1, 1, 1], [2, 2, 1, 1, 1, 1])}
SHOT_MAX = 5.5      # v2.14: längste geplante Einstellung (Sekunden)
ASL_TARGET = {"mid": 1.8, "flow": 3.2, "burst": 1.1}


def pulse_len(bpm):
    """Schnitt-Puls in Sekunden: ein Schlag, bei schnellen Songs zwei (immer auf dem Takt, aber 0,55–1,15 s lang)."""
    b = 60.0 / (bpm if bpm and bpm > 0 else 120)
    k = 1.0
    while b * k < 0.55:
        k *= 2
    while b * k > 1.15 and k > 0.5:
        k /= 2
    return b * k


def phrase_lengths(total, bpm, style, rnd, drop=0):
    """Einstellungslängen in Phrasen à 8 Pulsen (siehe PHRASES). Gesamtlänge stimmt genau, Drop liegt auf einem Schnitt."""
    st = style if style in PHRASES else "mid"
    P = pulse_len(bpm)
    pats, w = [x[0] for x in PHRASES[st]], [x[1] for x in PHRASES[st]]
    secs = [total]
    if drop and 2 * P < drop < total - 2 * P:
        d = round(drop / P) * P
        secs = [d, total - d]
    out, last = [], None
    for si, sec in enumerate(secs):
        n = sec / P                                       # Pulse in diesem Abschnitt (der Rest landet im letzten Schnitt)
        got, k = 0.0, 0
        while got < n - 0.25:
            left = n - got
            if si == 1 and k == 0:
                pat = list(rnd.choice(PHRASE_HOLD[st]))   # auf dem Drop: erst mal stehen lassen
            elif left <= 8.01 and len(secs) == 2 and si == 0 and n >= 6:
                pat = list(rnd.choice(PHRASE_ACCEL[st]))  # in den Drop hinein schneller werden
            else:
                cand = [(p_, w_) for p_, w_ in zip(pats, w) if p_ != last] or list(zip(pats, w))
                pat = list(rnd.choices([c[0] for c in cand], [c[1] for c in cand])[0])
            last = pat
            if sum(pat) > left:                           # letzte, angeschnittene Phrase: hinten abschneiden
                if left < 8 and len(secs) == 2 and si == 0:
                    acc, keep = 0.0, []                   # vor dem Drop das ENDE behalten (die Beschleunigung)
                    for x in reversed(pat):
                        if acc + x > left + 0.01:
                            break
                        keep.insert(0, x)
                        acc += x
                    if left - acc > 0.25:
                        keep.insert(0, left - acc)
                    pat = keep or [left]
                else:
                    keep, acc = [], 0.0
                    for x in pat:
                        if acc + x > left + 0.01:
                            break
                        keep.append(x)
                        acc += x
                    if left - acc > 0.25:
                        keep.append(left - acc)
                    pat = keep or [left]
            for x in pat:                                 # v2.14: keine Einstellung über ~5,5 s (8 Pulse = bis 9 s)
                while x * P > SHOT_MAX and x >= 2:
                    h_ = math.ceil(x / 2.0)
                    out.append(h_ * P)
                    x -= h_
                out.append(x * P)
            got += sum(pat)
            k += 1
        if out:
            out[-1] += sum(secs[:si + 1]) - sum(out)      # Rundung: Abschnitt endet genau auf dem Drop / am Ende
    while len(out) > 1 and out[-1] < 0.3:
        out[-2] += out.pop()
    return [round(x, 4) for x in out if x > 0.01]


def hook_lengths(lengths, bar, drop=0):
    """Erste Einstellung länger halten (1–2 Takte, ca. 2–4,5 s): ein Bild, das hookt – danach baut es sich auf."""
    if len(lengths) < 3 or sum(lengths) < 8:
        return lengths
    nb = 2 if bar <= 2.3 else 1
    target = min(4.6, max(2.0, nb * bar))
    if drop and drop < target + 1.0:
        return lengths
    L = list(lengths)
    while L[0] < target - 0.05 and len(L) > 2:
        L[0] += L.pop(1)
    return L


# v2.23 – Bericht 10.12. 22:30: „die Reihenfolge und Sinnhaftigkeit – Tunnel ganz kurz, dann Medieval, so kurz, dass man nichts
# checkt, dann wieder Tunnel … so würde ein Mensch nie entscheiden“. Vorher wurde für JEDEN Takt-Schnitt neu gewürfelt, welcher Clip
# kommt (bei 3 Clips: 15 Szenenwechsel in 19 s). Jetzt zwei Ebenen wie beim Cutter: SZENEN (welcher Clip läuft, 2–4 s bei Normal,
# erster Auftritt ≥ READ_MIN, Clips in deiner Reihenfolge eingeführt, zurück nur zum am längsten nicht gesehenen) und darin der
# RHYTHMUS (die Takt-Schnitte bleiben, werden aber zu Ranschnitten im selben Clip – scene_split() beim Rendern, Zeit läuft weiter).
SCENE_LEN = {"mid": (2.0, 3.8), "flow": (3.0, 5.2), "burst": (1.3, 2.6)}
READ_MIN = 1.5           # so lange braucht ein neues Bild, bis man es versteht
SPLIT_P = {"mid": 0.55, "flow": 0.12, "burst": 0.85}
SCENE_JE = {"mid": 1.2, "flow": 1.0, "burst": 2.2}       # v3.1: so viele Szenen je Clip sollen in den Ausschnitt passen (ab 5 Clips)
SCENE_MIN = {"burst": 1.0}                               # „Schnell“ darf nach dem ersten Auftritt unter READ_MIN


def song_kraft(path, start, total):
    """v2.56 – wie laut ist der Song wo? → Funktion Zeit → Faktor für die Szenenlänge: laute Teile 0,75 (schneller), ruhige 1,25. Bei
    gleichmäßig lauten Stellen (unter 3 dB Unterschied) None: dann entscheidet wie bisher nur der Takt."""
    try:
        np = lazy_import("numpy", ["numpy"])
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.3f" % start, "-t", "%.3f" % total, "-i", path, "-vn", "-ac", "1", "-ar", "8000",
                            "-f", "f32le", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        x = np.frombuffer(r.stdout, dtype=np.float32)
        n = len(x) // 2000                               # vier Werte je Sekunde, über 2 s geglättet
        if n < 12:
            return None
        e = (x[:n * 2000].reshape(n, 2000) ** 2).mean(1)
        db = 10 * np.log10(np.convolve(np.pad(e, 4, mode="edge"), np.ones(9) / 9, mode="valid") + 1e-7)
        lo, hi = np.percentile(db, 10), np.percentile(db, 90)
        if hi - lo < 3.0:
            return None
        k = np.clip((db - lo) / (hi - lo), 0, 1)
        logline("SONG-ENERGIE: %.1f dB Unterschied → Szenen in ruhigen Teilen länger, in lauten kürzer" % (hi - lo))
        return lambda t: float(1.25 - 0.5 * k[min(n - 1, max(0, int((t + 1.0) * 4)))])
    except Exception as e:  # noqa
        logline("Song-Energie: %r" % e)
        return None


def scene_faktor(n, total, style):
    """v2.97 – viele Clips: Szenen so weit kürzen, dass (fast) jeder Clip einmal drankommt, bevor einer wiederkommt."""
    lo, hi = SCENE_LEN.get(style, SCENE_LEN["mid"])
    return min(1.0, max(0.6, total / (SCENE_JE.get(style, 1.2) * n) / ((lo + hi) / 2.0))) if n >= 5 else 1.0


def scene_blocks(lens, at, drop, style, rnd, kraft=None, faktor=1.0):
    """Takt-Raster (lens) zu Szenen bündeln. → [(Länge, [innere Schnitt-Offsets])]. Kurze Anfangsbilder (cold) und der Hook
    bleiben einzeln; am Drop beginnt immer eine neue Szene, kurz davor werden Szenen kürzer (Steigerung in den Drop).
    v2.97: Nach einem langen Anfangsbild sind die nächsten zwei Szenen kurz (erst halten, dann schneller)."""
    lo, hi = SCENE_LEN.get(style, SCENE_LEN["mid"])
    first = (at + 1) if at is not None else 0
    out = [(L, []) for L in lens[:first]]
    cur, T = [], sum(lens[:first])
    halten = at == 0 and bool(lens) and lens[0] >= 2.2
    tgt = lambda t: rnd.uniform(lo, hi) * faktor * (0.6 if (halten and len(out) in (1, 2)) or drop and drop - 2.6 < t < drop - 0.05 else kraft(t) if kraft else 1.0)
    target, t0 = None, T
    for L in lens[first:]:
        at_drop = bool(drop) and abs(T - drop) < 0.06
        if cur and (at_drop or sum(cur) >= target):
            out.append((sum(cur), cur))
            cur = []
        if not cur:
            t0 = T
            target = max(SCENE_MIN.get(style, READ_MIN) if len(out) > 2 else READ_MIN, tgt(t0))
        cur.append(L)
        T += L
    if cur:
        if out and sum(cur) < 0.9 and len(out) > first and not (drop and abs(t0 - drop) < 0.06):
            pl, pg = out.pop()
            cur = pg + cur if pg else [pl] + cur
        out.append((sum(cur), cur))
    res = []
    for L, parts in out:
        offs, acc = [], 0.0
        for x in parts[:-1]:
            acc += x
            offs.append(round(acc, 3))
        res.append((round(L, 4), offs))
    return res


def scene_split(picks, style, rnd):
    """Szenen auf ihren Takt-Schnitten teilen: gleiche Zeit im Clip, abwechselnd weit/nah (Ranschnitt). → (Liste, Anzahl)."""
    pr, out, n = SPLIT_P.get(style, 0.5), [], 0
    for p in picks:
        offs = p.get("grid") or []
        if not offs or p.get("hook") or p.get("hookat") or p.get("intro") or p.get("tight") is not None or p.get("weit"):   # weit: v3.2, kein Motiv zum Ranschneiden
            out.append(p)
            continue
        cuts, last = [], 0.0
        for o in offs:
            if o - last >= 0.55 and p["L"] - o >= 0.55 and rnd.random() < pr:
                cuts.append(o)
                last = o
        if not cuts:
            out.append(p)
            continue
        keep = {k: v for k, v in p.items() if k not in ("mot", "cstat", "subj", "grid", "motiv")}
        tight, prev, dur, sp = rnd.random() < 0.3, 0.0, float(p["c"].get("dur") or 0), p["speed"]
        for k, o in enumerate(cuts + [p["L"]]):
            st = round(p["start"] + prev * sp, 3)
            L = round(o - prev, 3)
            q = dict(keep, L=L, start=st, need=round(min(L * sp + 0.3, max(0.3, dur - st)), 3), tight=tight)
            if k:
                q["punch"] = True
            if p.get("motiv"):
                q["subj"] = motiv_teil(p["motiv"], prev * sp, L * sp, [round(st, 2), round(max(L * sp, 0.5), 2)])
            out.append(q)
            tight, prev = not tight, o
        n += len(cuts)
    return out, n
