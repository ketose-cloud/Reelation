# ---------------------------------------------------------------- Mini-Musikvideo (v2.27, umgebaut v2.29)
# v2.27 hatte den Ton der Aufnahme als Song genommen. Bericht 14.12. 19:06: „Totalschaden/Missverständnis – ich konnte gar keinen
# Song auswählen. Die Videos sollen ohne Ton ablaufen, und wie bei dem anderen Modul wird der Song draufgelegt an der Stelle und dann
# der Text dazu.“ Jetzt: Aufnahme (Bild) → Song + Stelle → Text (wie Reel) → Clips in 5:4 (oder 4:5) mit deinem Song drunter.
# Läuft der Song beim Dreh im Hintergrund (Playback), findet audio_sync() die Stelle im Take → lippensynchron. Mehrere Takes
# (harte Schnitte im Video) → je Take, der die Stelle abdeckt, ein eigenes Video („Video mit 4 möglichen Clips → gleich die 4“).
MINI_FMT = {"45": (1080, 1350, "4:5 hochkant"), "54": (1350, 1080, "5:4 quer"), "169": (1920, 1080, "16:9 quer"),
            "239": (1920, 804, "2,39:1 Cinemascope"), "11": (1080, 1080, "1:1 Quadrat"), "916": (1080, 1920, "9:16 Reel")}
MINI_MAX = 6


def audio_env(path, a0=0.0, dur=None, sr=8000, hop=80):
    """Einsatz-Kurve (spektraler Fluss) mit 100 Werten pro Sekunde – robust gegen Hall/Lautstärke, gut zum Synchronisieren."""
    import wave
    np = lazy_import("numpy", ["numpy"])
    wav = os.path.join(TMP, "env_%s.wav" % uuid.uuid4().hex[:8])
    try:
        run_ff((["-ss", "%.3f" % a0] if a0 else []) + (["-t", "%.3f" % dur] if dur else []) +
               ["-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", wav])
        with wave.open(wav, "rb") as wf:
            x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    finally:
        try:
            os.remove(wav)
        except OSError:
            pass
    n = 256
    if len(x) < n * 4:
        return np.zeros(0, np.float32)
    k = (len(x) - n) // hop
    idx = np.arange(n)[None, :] + hop * np.arange(k)[:, None]
    S = np.log1p(30 * np.abs(np.fft.rfft(x[idx] * np.hanning(n)[None, :], axis=1)))
    flux = np.maximum(0, np.diff(S, axis=0)).sum(axis=1)
    flux = flux - np.convolve(flux, np.ones(31) / 31, mode="same")          # langsame Lautstärke-Änderungen raus
    return ((flux - flux.mean()) / (flux.std() + 1e-6)).astype(np.float32)


def audio_sync(foot_env, song_env):
    """Wo im Song liegt dieser Take? → (Versatz in s: Songzeit = Takezeit + Versatz, Sicherheit z)."""
    np = lazy_import("numpy", ["numpy"])
    if len(foot_env) < 300 or len(song_env) < len(foot_env):
        return None, 0.0
    n = 1 << int(np.ceil(np.log2(len(song_env) + len(foot_env))))
    c = np.fft.irfft(np.fft.rfft(song_env, n) * np.conj(np.fft.rfft(foot_env, n)), n)[:len(song_env) - len(foot_env) // 2]
    i = int(np.argmax(c))
    z = float((c[i] - np.median(c)) / (c.std() + 1e-6))
    return i / 100.0, z


def sync_runs(foot_env, song_env, chunk=6.0, hop=2.0, zmin=6.5):
    """Läuft der Song im Video mit? 6-s-Stücke einzeln suchen, Stücke mit gleichem Versatz (±0,12 s) zu Läufen zusammenfassen.
    Unabhängig von Bildschnitten (Kamera-Schnitte mitten im Playback stören nicht). → [(von, bis, Versatz)], Songzeit = Videozeit + Versatz."""
    hits = []
    n, h = int(chunk * 100), int(hop * 100)
    for i in range(0, max(1, len(foot_env) - n + 1), h):
        off, z = audio_sync(foot_env[i:i + n], song_env)
        if off is not None and z >= zmin:
            hits.append((i / 100.0, off - i / 100.0, z))
    runs = []
    for t, off, z in hits:
        if runs and abs(runs[-1]["off"] - off) <= 0.12 and t - runs[-1]["b"] <= hop + 0.01:
            r = runs[-1]
            r["b"], r["offs"] = t + chunk, r["offs"] + [off]
        else:
            runs.append({"a": t, "b": t + chunk, "off": off, "offs": [off]})
    out = []
    for r in runs:
        if len(r["offs"]) >= 2 or (r["b"] - r["a"]) >= len(foot_env) / 100.0 - 0.5:   # ein einzelner Treffer allein zählt nur, wenn das ganze Video so kurz ist
            o = sorted(r["offs"])[len(r["offs"]) // 2]
            out.append((round(r["a"], 2), round(r["b"], 2), round(o, 3)))
    return out


def mini_runs(rec, sp, cuts=None):
    """Song-Läufe im Video [(von, bis, Versatz)] (Songzeit = Videozeit + Versatz), Grenzen an Bildschnitte gelegt."""
    try:
        runs = sync_runs(audio_env(rec), audio_env(sp))
    except Exception as e:
        logline("Mini: Synchronisieren ging nicht (%r)" % e)
        return []
    if cuts is None:
        cuts = []
        try:
            measure_activity(rec, None, 4, cuts)
        except Exception:
            pass
    snap = []                                           # Lauf-Grenzen sind grob (6-s-Stücke) → an echte Bildschnitte in der Nähe legen
    for a, b, off in runs:
        ca = [c for c in cuts if a - 0.5 <= c <= a + 4.5]
        cb = [c for c in cuts if b - 4.5 <= c <= b + 0.5]
        snap.append((min(ca, key=lambda c: abs(c - a)) if ca else a, min(cb) if cb else b, off))
    runs = [(a, b, off) for a, b, off in snap if b - a >= 2]
    for a, b, off in runs:
        logline("Mini Sync: Video %.1f–%.1f ↔ Song %.1f–%.1f" % (a, b, a + off, b + off))
    return runs


def rec_ton(rec):
    """v2.55: Lautstärke des Clips für die Ansicht „Stellen raussuchen“ – 20 Werte je Sekunde, 0–99. Kein Ton → leer."""
    p = rec + ".ton.json"
    if os.path.isfile(p):
        return load_json(p, [])
    out = []
    try:
        np = lazy_import("numpy", ["numpy"])
        x = np.frombuffer(subprocess.run([FFMPEG, "-v", "error", "-i", rec, "-vn", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout, np.int16)
        n = len(x) // 400
        if n:
            v = np.abs(x[:n * 400].astype(np.float32)).reshape(n, 400).max(1)
            if v.max() > 150:                           # fast stumm zählt als „kein Ton“
                out = [int(q) for q in np.clip(v / v.max() * 99, 0, 99)]
        save_json(p, out)
    except Exception as e:
        logline("Lautstärke des Clips: %r" % e)
    return out


def mini_takes(dur, cuts):
    """Takes = Abschnitte zwischen harten Schnitten (mind. 1,5 s)."""
    pts = [0.0] + [c for c in sorted(cuts) if 0.5 < c < dur - 0.5] + [dur]
    out = []
    for a, b in zip(pts, pts[1:]):
        if b - a >= 1.5:
            out.append((round(a, 3), round(b, 3)))
        elif out:
            out[-1] = (out[-1][0], round(b, 3))
    return out or [(0.0, dur)]


def mini_plan(dur, takes, L, s0, syncs, n="auto"):
    """Je Take ein Fenster der Länge L. syncs[i] = Versatz (Song = Take + Versatz) oder None.
    Gibt [{"segs": [(a, b, rückwärts)], "sync": bool, "take": i}] zurück."""
    plans = []
    for i, (a, b) in enumerate(takes):
        off = syncs[i] if i < len(syncs) else None
        if off is not None:
            fa = s0 - off                               # Stelle im Take, an der der Song-Ausschnitt beginnt
            if fa >= a - 0.08 and fa + L <= b + 0.08:
                plans.append({"segs": [(max(a, fa), min(b, fa + L), False)], "sync": True, "take": i})
                continue
        if b - a >= L:
            st = a + min(0.6, (b - a - L) / 2) + max(0.0, (b - a - L - 1.2) / 2) * 0.5   # nicht den Anfang (Kamera läuft an)
            plans.append({"segs": [(st, st + L, False)], "sync": False, "take": i})
    plans.sort(key=lambda p: (not p["sync"], p["take"]))
    if not plans:                                       # kein Take lang genug → der Reihe nach füllen, zur Not Bumerang
        segs, t = [], 0.0
        for a, b in takes:
            if t >= L:
                break
            d = min(b - a, L - t)
            segs.append((a, a + d, False))
            t += d
        while t < L - 0.05 and segs:
            a, b, r = segs[-1]
            d = min(b - a, L - t)
            segs.append((b - d, b, not r) if not r else (a, a + d, False))
            t += d
        plans = [{"segs": segs, "sync": False, "take": 0}]
    return plans[:1] if n == "1" else plans[:MINI_MAX]


def mini_crop(path, a, L, sw, sh, ratio):
    """Fester Ausschnitt (ruhig, kein Schwenk) im Seitenverhältnis ratio, so dass das Motiv drin ist – eher Richtung Mitte."""
    x, y = 0.5, 0.45
    try:
        tr = subject_track(path, a, L, None, fps=2)
        if tr and tr.get("conf", 0) >= 0.1 and tr.get("pts"):
            xs = sorted(p[1] for p in tr["pts"])
            ys = sorted(p[2] for p in tr["pts"])
            x, y = 0.5 + (xs[len(xs) // 2] - 0.5) * 0.75, ys[len(ys) // 2]
    except Exception as e:
        logline("Mini: Motiv nicht gefunden (%r)" % e)
    if sw / sh > ratio:                                 # zu breit → links/rechts weg
        cw, ch = int(sh * ratio) // 2 * 2, sh // 2 * 2
        cx, cy = int(max(0, min(sw - cw, x * sw - cw / 2))), 0
    else:                                               # zu hoch → oben/unten weg, Motiv etwas über der Mitte (Platz für Text)
        cw, ch = sw // 2 * 2, int(sw / ratio) // 2 * 2
        cx, cy = 0, int(max(0, min(sh - ch, y * sh - ch * 0.42)))
    return cw, ch, cx, cy


# v2.32 – Bericht 15.12.: „minimaler Zoom rein oder raus, dass ein Standbild sich minimalst bewegt anfühlt – cinematisch ganz leicht“.
# 3,5 % über die ganze Stelle, weich ein- und ausklingend (Kosinus). Gerechnet in doppelter Größe und danach verkleinert: so wandert
# das Bild in halben Pixeln statt in ganzen – kein Ruckeln bei so langsamer Bewegung.
# v2.35 – Bericht 15.12. 18:54: „man sieht einfach nicht, dass das reinzoomt“. Gemessen: 3,5 % über 19 s = 0,2 % pro Sekunde,
# und der Kosinus stand am Anfang/Ende fast still → unsichtbar. Jetzt nach Länge: ~0,42 %/s, 6–10 % gesamt (19 s → 8 %), und
# 60 % linear + 40 % Kosinus – die Bewegung ist ab dem ersten Bild da, klingt nur weich aus. JS-Probe rechnet genauso (zoomAt).
MINI_MOVES = {"aus": 0.0, "rein": 1.0, "raus": -1.0}


def mini_zoom(L):
    return min(0.10, max(0.06, 0.0042 * L))


def mini_move(OW, OH, L, move, fps=("30", 30.0)):
    A = MINI_MOVES.get(move, 0.0) * mini_zoom(L)
    if not A:
        return "scale=%d:%d:flags=lanczos" % (OW, OH)
    # v2.35: vorher scale(eval=frame)+crop – crop rechnete die Mitte mit der Größe vom Start (iw ändert sich nicht mit), der Zoom
    # lief also aus der Ecke oben links (gemessen: Kante links der Mitte wanderte nach innen statt nach außen). Jetzt perspective
    # (pro Bild, Bruchteil-Pixel, kubisch): mittig, Unruhe Ø 0,13 px/Bild (zoompan 0,21 – kennt nur ganze Pixel), schneller als vorher.
    # Fehlt perspective im ffmpeg → zoompan in 1,5-facher Größe.
    u = "min(1\\,in/%.3f)" % (max(0.5, L) * fps[1])
    e = "(0.6*%s+0.4*(0.5-0.5*cos(PI*%s)))" % (u, u)
    z = "(1+%.4f*%s)" % (A, e) if A > 0 else "(1+%.4f*(1-%s))" % (-A, e)
    if ff_has("filters", "perspective"):
        m = "(0.5-0.5/%s)" % z
        lo, hi = "%s*" + m, "%s*(1-" + m + ")"
        pts = [(lo, lo), (hi, lo), (lo, hi), (hi, hi)]
        corner = ":".join("x%d='%s':y%d='%s'" % (k, px % "W", k, py % "H") for k, (px, py) in enumerate(pts))
        return "scale=%d:%d:flags=lanczos,perspective=%s:interpolation=cubic:sense=source:eval=frame" % (OW, OH, corner)
    W2, H2 = 2 * int(OW * 0.75), 2 * int(OH * 0.75)
    return ("scale=%d:%d:flags=bicubic,zoompan=z='%s':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=%dx%d:fps=%s"
            % (W2, H2, z, OW, OH, fps[0]))


def mini_keep(at, L, cuts, dur, own=False):
    """v2.38 – „ab hier kommt eine Stelle, Cut setzen, nochmal Cut, das rauslöschen, dann klippt es nach vorne“: Stücke des Videos ab `at`
    ohne die rausgeschnittenen Bereiche. Mit Song: so lange weiter, bis die Song-Stelle (L) voll ist. Mit Ton aus dem Video (own): Ton und
    Bild verlieren dieselben Stücke, das Video wird kürzer."""
    cs = sorted((max(at, float(a)), float(b)) for a, b in cuts if float(b) - float(a) > 0.04)
    segs, t, need = [], at, L
    stop = at + L if own else dur
    for a, b in cs:
        if a >= stop or (not own and need <= 1e-3):
            break
        if a > t:
            take = (a - t) if own else min(a - t, need)
            segs.append((t, t + take))
            need -= take
        t = max(t, b)
    if own and t < at + L:
        segs.append((t, at + L))
    elif not own and need > 1e-3 and t < dur:
        segs.append((t, min(dur, t + need)))
    return [(a, b, False) for a, b in segs if b - a > 0.04]


def crop_chain(cw, ch, cx, cy, rot=0.0):
    """Zuschnitt cw×ch ab (cx, cy); v2.42 mit Neigung: der Rahmen ist um `rot` Grad (im Uhrzeigersinn) um seine Mitte gedreht –
    Bild gegen den Uhrzeigersinn drehen, damit er gerade steht. Rand außerhalb des Videos wird schwarz."""
    if abs(rot) < 0.05:
        return "crop=%d:%d:%d:%d" % (cw, ch, cx, cy)
    D = int(math.ceil(math.hypot(cw, ch) / 2.0)) * 2 + 4
    mx, my = cx + cw / 2.0, cy + ch / 2.0
    return ("pad=iw+%d:ih+%d:%d:%d:color=black,crop=%d:%d:%d:%d,rotate=%.6f:ow=%d:oh=%d:c=black,crop=%d:%d:%d:%d"
            % (2 * D, 2 * D, D, D, D, D, int(round(mx + D - D / 2.0)), int(round(my + D - D / 2.0)), -math.radians(rot), D, D,
               cw, ch, (D - cw) // 2, (D - ch) // 2))


def mini_quellen(o):
    """v2.55 – „mehrere Clips reinladen und hin- und herschneiden“: alle Clips des Schnittplatzes, der erste ist der Haupt-Clip (Bildrate, Name)."""
    out, probe = [], {}                                 # v3.15: ein näher geholtes Stück ist derselbe Clip nochmal mit eigenem Rahmen
    for c_ in (o.get("clips") or [{"id": o.get("rec"), "crop": o.get("crop")}])[:440]:
        p = os.path.join(SONGS, os.path.basename(str(c_.get("id") or "")))
        if p not in probe:
            probe[p] = media_probe(p) if os.path.isfile(p) else None
        pr = probe[p]
        if not pr:
            raise UserError("Einen deiner Clips finde ich nicht mehr." if out or o.get("clips") else "In dieser Datei finde ich kein Video.")
        sw, sh = (pr[1], pr[0]) if pr[4] in (90, 270) else (pr[0], pr[1])
        crop, rot = mini_rahmen(c_.get("crop"), sw, sh)
        out.append({"rec": p, "sw": sw, "sh": sh, "dur": pr[2], "crop": crop, "rot": rot})
    return out


def mini_edl(raw, dur):
    """v2.41: Timeline vom Schnittplatz = [[von, bis, Effekt, Clip], …] (Zeit im Video), höchstens 400 Stücke (v2.47: auch kurze Reste zwischen
    V1 und V2). dur = Länge des Videos, v2.55 bei mehreren Clips die Liste ihrer Längen. → [(von, bis, Effekt, Clip-Nummer)]"""
    out, durs = [], dur if isinstance(dur, (list, tuple)) else [dur]
    for c_ in (raw or [])[:400]:
        try:
            q_ = int(c_[3]) if len(c_) > 3 and c_[3] else 0
            a_, b_ = max(0.0, float(c_[0])), min(float(durs[q_]), float(c_[1]))
        except (TypeError, ValueError, IndexError):
            continue
        fx = c_[2] if len(c_) > 2 and isinstance(c_[2], dict) and c_[2].get("m") in FX_MODES else None   # v2.42: Effekt je Stück
        if b_ - a_ >= 0.01:
            out.append((round(a_, 3), round(b_, 3), fx, q_))
    return out


def mini_fill(edl, L, dur, own):
    """Mit Song: Timeline genau L lang – zu lang wird hinten gekappt, zu kurz läuft das letzte Stück weiter (wie die Vorschau zeigt),
    reicht das Video nicht, kommt die Timeline nochmal von vorn. Mit Ton aus dem Video: so lang wie die Stücke zusammen."""
    if own:
        return [(a, b, False) for a, b, *_ in edl], round(sum(x[1] - x[0] for x in edl), 3), \
            [(a, b, False, fx, q) for a, b, fx, q in edl]
    durs = dur if isinstance(dur, (list, tuple)) else [dur]
    segs, t = [], 0.0
    for a, b, fx, q in edl:
        if t >= L - 1e-3:
            break
        take = min(b - a, L - t)
        segs.append((a, a + take, fx, q))
        t += take
    if t < L - 1e-3:
        a, b, fx, q = segs[-1]
        ext = min(durs[q], b + (L - t)) - b
        if ext > 0.02:
            segs[-1] = (a, b + ext, fx, q)
            t += ext
        k = 0
        while t < L - 1e-3 and k < 400:
            a, b, fx, q = edl[k % len(edl)]
            take = min(b - a, L - t)
            segs.append((a, a + take, fx, q))
            t += take
            k += 1
    segs = [x for x in segs if x[1] - x[0] > 0.02]
    return [(a, b, False) for a, b, *_ in segs], L, [(a, b, False, fx, q) for a, b, fx, q in segs]


def mini_frames(segs, fps, clip=None):
    """v2.49 – „ich hab das Gefühl, die Cuts springen“: gemessen lag der Bildschnitt bis zu 2 Bilder neben der Stelle, an der der Effekt
    umschaltet (jedes Stück brachte seinen Rundungsrest mit, `fps` rundete danach nochmal). Jetzt steht für jedes Stück fest, welche Bilder
    ihm gehören. Rückgabe [(erstes Bild, Ende-Bild, Startzeit im Video, geht nahtlos weiter?)]."""
    out, t = [], 0.0
    for j, (a, b, rev) in enumerate(segs):
        f0, f1 = int(t * fps + 0.5), int((t + b - a) * fps + 0.5)   # wie Math.round im Fenster (round() rundet x,5 zur geraden Zahl)
        cont = bool(j and not rev and not segs[j - 1][2] and abs(segs[j - 1][1] - a) < 0.02 and not (clip and clip[j] != clip[j - 1]))
        a_ = a + f0 / fps - t                             # genau auf dem Bildraster ablesen → nahtlose Stücke laufen ohne Ruck durch
        t += b - a
        if f1 > f0:
            out.append((f0, f1, max(0.0, a_), cont, j))
    return out


def mini_cut_graph(segs, frames, fps_txt, clip=None, bild=None, ein=None):
    """Filtergraph dazu: jedes Stück liefert exakt seine Bilder (reicht das Video nicht, bleibt das letzte stehen).
    v2.55: clip[j] = Eingabe des Stücks, bild[clip] = dessen Zuschnitt auf die fertige Größe (verschiedene Clips → erst dann aneinander).
    v3.15: ein[clip] = Nummer der Datei – derselbe Clip mit mehreren Rahmen wird nur einmal gelesen."""
    fc = []
    for i, (f0, f1, a, _, j) in enumerate(frames):
        b, rev, n = segs[j][1], segs[j][2], f1 - f0
        q = clip[j] if clip else 0
        fc.append("[%d:v]trim=start=%.4f:end=%.4f,setpts=PTS-%.4f/TB,fps=%s:start_time=0,tpad=stop_mode=clone:stop=12,trim=end_frame=%d%s,setpts=PTS-STARTPTS%s[s%d]"
                  % (ein[q] if ein else q, max(0.0, a - 0.2), b + 0.2, a, fps_txt, n, ",reverse" if rev else "", "," + bild[q] if bild else "", i))
    fc.append("%sconcat=n=%d:v=1:a=0[cat]" % ("".join("[s%d]" % i for i in range(len(frames))), len(frames)))
    return fc


def mini_rahmen(c, sw, sh):
    """Rahmen aus der Oberfläche (Anteile, Neigung in Grad im Uhrzeigersinn) → ((Breite, Höhe, x, y) in Pixeln oder None, Neigung).
    v3.15: c["n"] = [Vergrößerung, x, y] – ein Stück näher geholt, x/y = Mitte im Rahmen (Anteile). Gedreht darf er übers Bild ragen (crop_chain füllt auf)."""
    crop, rot = None, 0.0
    try:
        x_, y_, w_, h_ = [max(0.0, min(1.0, float(c[k]))) for k in ("x", "y", "w", "h")]
        if w_ > 0.05 and h_ > 0.05:
            crop = (int(min(w_, 1 - x_) * sw) // 2 * 2, int(min(h_, 1 - y_) * sh) // 2 * 2, int(x_ * sw), int(y_ * sh))
    except (KeyError, TypeError, ValueError):
        pass
    try:                                                # v2.42
        rot = max(-45.0, min(45.0, float((c or {}).get("r") or 0)))
    except (TypeError, ValueError, AttributeError):
        pass
    try:
        z, nx, ny = [float(v) for v in c["n"]]
        if z > 1.0:
            z = min(4.0, z)
            w, h, x, y = crop or (sw // 2 * 2, sh // 2 * 2, 0, 0)
            dx, dy, r = (min(1 - .5 / z, max(.5 / z, nx)) - .5) * w, (min(1 - .5 / z, max(.5 / z, ny)) - .5) * h, math.radians(rot)
            mx, my = x + w / 2.0 + math.cos(r) * dx - math.sin(r) * dy, y + h / 2.0 + math.sin(r) * dx + math.cos(r) * dy
            cw, ch = max(16, int(w / z) // 2 * 2), max(16, int(h / z) // 2 * 2)
            x, y = int(round(mx - cw / 2.0)), int(round(my - ch / 2.0))
            crop = (cw, ch, x, y) if abs(rot) >= 0.05 else (cw, ch, max(0, min(sw - cw, x)), max(0, min(sh - ch, y)))
    except (KeyError, TypeError, ValueError):
        pass
    return crop, rot


def mini_groesse(fmt, crop, sw, sh):
    """(Format, Breite, Höhe, Name) des fertigen Videos."""
    fmt = fmt if fmt in MINI_FMT or fmt == "frei" else "54"   # Nachricht 12.12.: „horizontal 5:4, cinematic“
    if fmt in MINI_FMT:
        return (fmt,) + tuple(MINI_FMT[fmt])
    r_ = (crop[0] / float(crop[1])) if crop else sw / float(sh)   # frei: kurze Seite 1080, lange höchstens 1920
    OW, OH = (1080 * r_, 1080) if r_ >= 1 else (1080, 1080 / r_)
    k_ = min(1.0, 1920.0 / max(OW, OH))
    OW, OH = int(OW * k_) // 2 * 2, int(OH * k_) // 2 * 2
    return fmt, OW, OH, "frei %d×%d" % (OW, OH)


def mini_ton(L):
    return "afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.03" % max(0, L - 0.03)


def mini_ton_graph(aud, L, von=1):
    """v2.38/2.41: Ton aus dem Video, dieselben Stücke wie auf V1 → Filterketten bis [aud]."""
    fc = ["[%d:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS[t%d]" % (von, a, b, j) for j, (a, b) in enumerate(aud)]
    return fc + ["%sconcat=n=%d:v=0:a=1,%s[aud]" % ("".join("[t%d]" % j for j in range(len(aud))), len(aud), mini_ton(L))]


def build_mini(job):
    o = job.opts
    rec = os.path.join(SONGS, os.path.basename(str(o.get("rec") or "")))
    if not os.path.isfile(rec):
        raise UserError("Erst dein Video reinziehen (Schritt Aufnahme).")
    song = o.get("song") or {}
    sp = os.path.join(SONGS, os.path.basename(str(song.get("id") or "")))
    if not os.path.isfile(sp):
        raise UserError("Erst einen Song wählen und die Stelle ziehen (Schritt Song).")
    s0, s1 = float(song.get("start") or 0), float(song.get("end") or 0)
    L = s1 - s0
    if L < 2:
        raise UserError("Die Stelle im Song ist zu kurz.")
    qs = mini_quellen(o)                                # v2.30: Rahmen selbst gesetzt (Anteile des Bilds) – „zuschneiden in 16:9, 5:4 … oder frei“
    rec, (sw, sh, dur, crop, rot) = qs[0]["rec"], [qs[0][k] for k in ("sw", "sh", "dur", "crop", "rot")]
    fmt, OW, OH, fname = mini_groesse(o.get("fmt"), crop, sw, sh)
    caps = clean_caps(o.get("captions"), words=True)
    style = dict(o.get("capstyle") or {})
    if not style.get("look"):
        style = {"look": "film", "color": "auto", "size": 1.0, "pos": "untertitel", "contrast": "auto", "anim": "aus"}
    job.say("Aufnahme %d×%d, %.1f s · Song-Stelle %.1f–%.1f s (%.1f s) · %d Textzeilen · %s"
            % (sw, sh, dur, s0, s1, L, len(caps), fname), 5)
    at = o.get("at")
    own = os.path.basename(rec) == os.path.basename(sp)  # v2.38: Ton aus dem Video selbst
    edl = mini_edl(o.get("edl"), [q["dur"] for q in qs])
    segfx = []
    if edl:                                             # v2.41: Timeline aus dem Schnittplatz – Stücke in deiner Reihenfolge
        segs_, L, segfx = mini_fill(edl, L, [q["dur"] for q in qs], own)
        plans = [{"segs": segs_, "sync": bool(o.get("sync")), "take": 0}]
        at = segs_[0][0]
        dn = list(dict.fromkeys(q["rec"] for q in qs))
        job.say("Timeline: %d Stück%s – %s" % (len(edl), "" if len(edl) == 1 else "e",
                                               ", ".join("%s%s–%s" % ("Clip %d " % (dn.index(qs[q]["rec"]) + 1) if len(dn) > 1 else "", fmt_t(a), fmt_t(b)) for a, b, _, q in edl[:8])), 15)
    elif at is not None:                                  # v2.30: Stelle im Video hast du selbst gewählt (Fenster auf dem Filmstreifen)
        at = max(0.0, min(float(at), max(0.0, dur - L)))
        plans = mini_plan(dur, [(0.0, dur)], L, s0, [None], "1") if dur < L else \
            [{"segs": [(at, at + L, False)], "sync": bool(o.get("sync")), "take": 0}]
        job.say("Stelle im Video: %s–%s%s" % (fmt_t(at), fmt_t(min(dur, at + L)), " (lippensynchron)" if o.get("sync") else ""), 15)
        xcut = []
        for c_ in (o.get("cut") or [])[:40]:
            try:
                a_, b_ = float(c_[0]), float(c_[1])
            except (TypeError, ValueError, IndexError):
                continue
            if b_ - a_ > 0.04:
                xcut.append((a_, b_))
        if xcut and dur >= L:
            segs_ = mini_keep(at, L, xcut, dur, own)
            if segs_:
                plans = [{"segs": segs_, "sync": bool(o.get("sync")) and own, "take": 0}]
                if own:
                    L = round(sum(b - a for a, b, _ in segs_), 3)
                job.say("Rausgeschnitten: %s" % ", ".join("%s–%s" % (fmt_t(a), fmt_t(b)) for a, b in xcut), 16)
    else:
        cuts = []
        try:
            measure_activity(rec, None, 4, cuts)
        except Exception as e:
            logline("Mini: Bewegung nicht messbar (%r)" % e)
        takes = mini_takes(dur, cuts)
        job.say("%d Take%s im Video" % (len(takes), "" if len(takes) == 1 else "s"), 12)
        runs = mini_runs(rec, sp, cuts)
        if runs:
            job.say("Song im Video erkannt – %d Take%s laufen lippensynchron" % (len(runs), "" if len(runs) == 1 else "s"), 18)
        # Takes = Song-Läufe + der Rest zwischen ihnen (nach Bildschnitten); Läufe bringen ihren Versatz mit
        rest, t = [], 0.0
        for a, b, _ in runs:
            if a - t >= 1.5:
                rest += [(max(x, t), min(y, a)) for x, y in takes if min(y, a) - max(x, t) >= 1.5]
            t = max(t, b)
        rest += [(max(x, t), y) for x, y in takes if y - max(x, t) >= 1.5]
        allt = sorted([(a, min(b, dur), off) for a, b, off in runs] + [(a, b, None) for a, b in rest])
        takes, syncs = [(a, b) for a, b, _ in allt], [off for _, _, off in allt]
        plans = mini_plan(dur, takes, L, s0, syncs, o.get("n") or "auto")
    job.say("Plan: %d Video%s" % (len(plans), "" if len(plans) == 1 else "s"), 20)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    base = slug(re.sub(r"^\d{8}-\d{6}_", "", os.path.splitext(os.path.basename(rec))[0]))
    seed = int(o.get("seed") or random.randint(1, 99999))
    lut = film_lut("kino") if o.get("grade") == "kino" else None
    move = o.get("move") if o.get("move") in MINI_MOVES else "aus"
    fps, nach = media_fps(rec), []
    for k, pl in enumerate(plans):
        p0 = 20 + 78 * k / len(plans)
        name = "%s_mini_%s_%d.mp4" % (base, stamp, k + 1)
        out = os.path.join(OUT, name)
        segs = pl["segs"]
        job.say("Video %d/%d: Ausschnitt suchen …" % (k + 1, len(plans)), p0)
        cw, ch, cx, cy = crop or mini_crop(rec, segs[0][0], min(L, segs[0][1] - segs[0][0]), sw, sh, OW / OH)
        vf = "%s,%s,setsar=1" % (crop_chain(cw, ch, cx, cy, rot), mini_move(OW, OH, L, move, fps))
        if lut:                                         # „Kino“: Film-Farben zu 70 % + leichte Vignette
            vf += ",split[g0][g1];[g1]lut3d=file=%s:interp=tetrahedral[g2];[g0][g2]blend=all_mode=normal:all_opacity=0.7,vignette=PI/5" % ff_quote(lut)
        job.say("Video %d/%d: %s%s …" % (k + 1, len(plans), " + ".join("%s–%s%s" % (fmt_t(a), fmt_t(b), " rückwärts" if r else "")
                                                                         for a, b, r in segs), " (lippensynchron)" if pl["sync"] else ""),
                p0 + 25 / len(plans))
        clip = [x[4] for x in segfx] if len({x[4] for x in segfx}) > 1 or any(x[4] for x in segfx) else None
        if clip:                                        # v2.55: jeder Clip mit eigenem Zuschnitt, danach gleiche Größe für alle
            bild = ["%s,scale=%d:%d:flags=lanczos,setsar=1,format=yuv420p" % (crop_chain(*(q["crop"] or mini_crop(q["rec"], 0.0, min(8.0, q["dur"]), q["sw"], q["sh"], OW / OH)), q["rot"]), OW, OH)
                    for q in qs]
            vf = vf.replace(crop_chain(cw, ch, cx, cy, rot) + ",", "", 1)
        frames = mini_frames(segs, fps[1], clip)
        dat = list(dict.fromkeys(q["rec"] for q in (qs if clip else qs[:1])))   # jede Datei nur einmal öffnen
        fc = mini_cut_graph(segs, frames, fps[0], clip, bild if clip else None, [dat.index(q["rec"]) for q in qs] if clip else None)
        fc.append("[cat]%s,format=yuv420p[v]" % vf)
        ein = [x for d in dat for x in ("-i", d)]
        if own and (len(segs) > 1 or o.get("aud") or abs(segs[0][0] - s0) > 0.02):   # v2.38/2.41: Ton aus dem Video mit denselben Stücken wie das Bild
            aud = [(a, b, False) for a, b, *_ in mini_edl(o.get("aud"), dur)] or segs   # v2.47: V2 legt nur Bild drüber, der Ton bleibt der von V1
            fc += mini_ton_graph([(a, b) for a, b, _ in aud], L, len(ein) // 2)
            fcs = ";".join(fc)
            ff_h264(ein + ["-i", sp, "-filter_complex", fcs, "-map", "[v]", "-map", "[aud]", "-t", "%.3f" % L],
                    ["-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], q="out")
        else:
            fcs = ";".join(fc)
            ff_h264(ein + ["-ss", "%.3f" % s0, "-t", "%.3f" % L, "-i", sp, "-filter_complex", fcs, "-map", "[v]", "-map", "%d:a" % (len(ein) // 2),
                     "-t", "%.3f" % L],
                    ["-c:a", "aac", "-b:a", "256k", "-af", mini_ton(L), "-movflags", "+faststart", out], q="out")
        _, meta = base_paths(out)
        save_json(meta, {"mini": {"rec": os.path.basename(rec), "clips": list(dict.fromkeys(os.path.basename(q["rec"]) for q in qs)), "song": song, "segs": segs, "sync": pl["sync"], "fmt": fmt,
                                  "grade": o.get("grade") or "original", "move": move, "fps": round(fps[1], 3)}})
        pieces = [(f0, f1, segfx[j][3] if j < len(segfx) else None, cont) for f0, f1, _, cont, j in frames]
        zer = [(f0, f1, fx["c"] if fx.get("c") in MOSH_MASKE else (fx.get("c") if fx.get("c") in MOSH_ARTEN else MOSH_ARTEN[0]) if f0 and not cont else "ziehen", []) for f0, f1, fx, cont in pieces if fx and fx["m"] == "mosh"]
        zer = sorted(zer + [(f0, f1, wirk_wahl({"a": fx["m"], "c": fx.get("c")}, True), []) for f0, f1, fx, cont in pieces if fx and fx["m"] in WIRK_FARBEN], key=lambda e: e[0])   # v2.73
        pieces = [(f0, f1, None if fx and fx["m"] in WIRK_NAMEN else fx, cont) for f0, f1, fx, cont in pieces]
        masken = {}
        for i, (f0, f1, _, cont, j) in enumerate(frames):   # v3.7: welcher Clip die Person bzw. die Umgebung füllt – dieselbe Regel wie im Fenster (mmAndere)
            if any(z[0] == f0 and z[2] in MOSH_MASKE for z in zer):
                nr = segfx[j][4] if j < len(segfx) and segfx[j][4] else 0
                cj = frames[i - 1][4] if i else j
                cv = segfx[cj][4] if cj < len(segfx) and segfx[cj][4] else 0
                fremd = lambda x: qs[x]["rec"] != qs[nr]["rec"]
                an = cv if fremd(cv) else next((x for x in range(len(qs)) if fremd(x)), nr)
                za = segs[cj][1] - 1 / fps[1] if an == cv and fremd(cv) else max(0.0, qs[an]["dur"] / 2 - 1.5) if an != nr else (segs[j][0] + qs[nr]["dur"] / 2) % max(0.1, qs[nr]["dur"])
                qu = lambda x, a: (qs[x]["rec"], 0, qs[x]["crop"] or (cw, ch, cx, cy) if x == 0 else qs[x]["crop"] or mini_crop(qs[x]["rec"], 0.0, min(8.0, qs[x]["dur"]), qs[x]["sw"], qs[x]["sh"], OW / OH), qs[x]["rot"], max(0.0, a))
                masken[f0] = (qu(nr, segs[j][0]), qu(an, za))
        if zer:                                         # v2.71: Datamosh (im Fenster rechnet das mosh_mini())
            mosh_video(out, out, zer, fps, say=lambda m, p=None: job.say("Video %d/%d: %s" % (k + 1, len(plans), m), p0 + 28 / len(plans)),
                       takt=[b * fps[1] for b in ((beat_grid(song, L) or {}).get("beats") or [])] if not own else None, text=wirk_text(o.get("captions")), malen=True, masken=masken)
        fxl = [(FX_MODES[p_[2]["m"]], p_[0] / fps[1], p_[1] / fps[1]) for p_ in pieces if p_[2]]
        if fxl:                                         # v2.41/2.42: Effekte mit Personen-Maske, je Stück ein eigener
            job.say("Video %d/%d: Effekte – %s …" % (k + 1, len(plans), ", ".join("%s %s–%s" % (m_, fmt_t(a_), fmt_t(b_)) for m_, a_, b_ in fxl[:6])),
                    p0 + 30 / len(plans))
            fx_video(out, out, pieces, fps, job.say, p0 + 30 / len(plans), p0 + 55 / len(plans))
        if caps:
            job.say("Video %d/%d: Text drauf (%d Zeilen) …" % (k + 1, len(plans), len(caps)), p0 + 55 / len(plans))
        finish_video(out, o.get("captions") or [], style, "aus", seed=seed + k)
        if not any(r for _, _, r in segs):
            eb_ = [(a, b, segfx[j][3] if j < len(segfx) else None, segfx[j][4] if j < len(segfx) and segfx[j][4] else 0) for j, (a, b, _) in enumerate(segs)]
            nach.append((out, eb_, seed + k))
        job.files.append({"file": name, "name": "Video %d" % (k + 1),
                          "label": "ab %s im Video%s" % (fmt_t(segs[0][0]), " · lippensynchron" if pl["sync"] else ""), "a": segs[0][0]})
    job.file = job.files[0]["file"]
    for out, eb_, sd_ in nach:                            # v3.13: Schnitte merken, damit danach Übergänge und Effekte drauf können
        ebenen_fertig(job, out, qs, eb_, fps[1], fps[0], int(L * fps[1] + 0.5), OW, OH, sd_)
    record_event({"type": "mini", "rec": os.path.basename(rec), "song": song.get("id"), "L": round(L, 2), "fmt": fmt,
                  "at": at, "synced": sum(1 for p_ in plans if p_["sync"]), "videos": len(job.files), "capstyle": style.get("look")})
    job.say("Fertig: %d Video%s" % (len(job.files), "" if len(job.files) == 1 else "s"), 100)


def fmt_t(t):
    return "%d:%04.1f" % (int(t) // 60, t - 60 * (int(t) // 60))


def run_mini(job):
    logline("=== MINI-VIDEO === " + json.dumps({k: v for k, v in job.opts.items() if k not in ("captions", "motor")}, ensure_ascii=False)[:600])
    job_wache(job)
    try:
        fertig = False
        if job.opts.get("motor"):                           # v2.51: Bild kommt fertig aus dem Fenster; passt etwas nicht → bisheriger Weg
            try:
                mini_motor(job)
                fertig = True
            except JobCancel:
                raise
            except Exception:  # noqa
                import traceback
                logline("MOTOR FEHLER Export: " + traceback.format_exc()[-900:])
                job.files.clear()
                job.say("Nehme den bisherigen Weg …", 10)
        if not fertig:
            build_mini(job)
        job.state, job.progress = "done", 100
    except JobCancel:
        job.state, job.error = "cancelled", "Abgebrochen."
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:  # noqa
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Fehler: %s" % e
    logline("ERGEBNIS: " + (job.error or "Fertig: %s" % ", ".join(f["file"] for f in job.files)))
