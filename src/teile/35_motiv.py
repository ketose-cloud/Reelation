# ---------------------------------------------------------------- Motiv: Wer oder was ist im Bild? (v3.2)
# Gabriel am 29.12.2026: „Totalschaden … schneidest zum Teil so einen Quark zusammen“. Nachgemessen: subject_track() kennt nur Auffälligkeit,
# Bewegung und Hautfarbe. Ein Mann am Rand einer Wiese war ihm egal, der 4:5-Ausschnitt lag in der Mitte auf leerem Gras – und dann schnitt die
# App auch noch nah ran. Jetzt sucht zuerst die Personen-Erkennung (RVM, dieselbe wie bei den Mini-Effekten, 15 MB). Sie findet auch Tiere und
# einzelne Dinge im Vordergrund. Findet sie nichts, gilt weiter subject_track(). Und nah geschnitten wird nur, wenn nah_ok() ja sagt.
MOTIV_LANG = 448                                         # lange Seite, auf der gesucht wird
_MOTIV = {"aus": 0.0, "cache": {}}
_MASSE = {}


def bild_masse(path):
    """Echte Größe eines Clips (Breite, Höhe), gemerkt."""
    if path not in _MASSE:
        try:
            w, h, _, _, rot = media_probe(path)
            _MASSE[path] = (h, w) if abs(int(rot or 0)) % 180 == 90 else (w, h)
        except Exception:
            _MASSE[path] = (0, 0)
    return _MASSE[path]


def _motiv_flecken(np, m):
    """Zusammenhängende Flecken einer Maske → [(Fläche, x, y, oben, unten, links, rechts)] als Anteile."""
    H, W = m.shape
    frei, out = m > 0.5, []
    for y0, x0 in zip(*np.nonzero(frei)):
        if not frei[y0, x0]:
            continue
        st, ys, xs = [(int(y0), int(x0))], [], []
        frei[y0, x0] = False
        while st:
            y, x = st.pop()
            ys.append(y)
            xs.append(x)
            for b, a in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
                if 0 <= b < H and 0 <= a < W and frei[b, a]:
                    frei[b, a] = False
                    st.append((b, a))
        n = len(ys)
        out.append((n / float(H * W), (sum(xs) / n + 0.5) / W, (sum(ys) / n + 0.5) / H,
                    min(ys) / float(H), (max(ys) + 1) / float(H), min(xs) / float(W), (max(xs) + 1) / float(W)))
    return out


def _motiv_person(path, start, dur, crop=None, fps=2):
    """Person oder klares Ding im Vordergrund über die Einstellung → {"pts": [[t, x, y]], "conf", "o": oben, "u": unten} oder None."""
    if time.time() < _MOTIV["aus"]:
        return None
    np = lazy_import("numpy", ["numpy"])
    ses = rvm_model()
    if ses is None:
        _MOTIV["aus"] = time.time() + 900                # ohne Netz nicht bei jeder Einstellung neu versuchen
        return None
    w, h = bild_masse(path)
    if not w or not h:
        return None
    if isinstance(crop, str) and crop.startswith("crop="):
        try:
            cw, ch = [float(v) for v in crop[5:].split(",")[0].split(":")[:2]]
            w, h = cw, ch
        except ValueError:
            pass
        for t in crop.split(",")[1:]:                    # hochkant in die Breite gezogen
            k = re.match(r"scale=trunc\(iw\*([\d.]+)", t)
            w = w * float(k.group(1)) if k else w
    k = MOTIV_LANG / float(max(w, h))
    W, H = max(32, int(w * k / 2) * 2), max(32, int(h * k / 2) * 2)
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + "fps=%d,scale=%d:%d,format=rgb24" % (fps, W, H)
    r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, start), "-t", "%.2f" % max(0.6, dur), "-i", path, "-vf", vf,
                        "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
    n = len(r.stdout) // (W * H * 3)
    if not n:
        return None
    F = np.frombuffer(r.stdout[:n * W * H * 3], dtype=np.uint8).reshape(n, H, W, 3)
    rec, prev, got = [np.zeros((1, 1, 1, 1), np.float32)] * 4, None, []
    gw, gh = max(8, W // 8), max(8, H // 8)
    for i in range(n):
        x = np.ascontiguousarray((F[i].astype(np.float32) / 255.0).transpose(2, 0, 1))[None]
        med = max(0.02, float(np.median(x)))
        if med < 0.42:                                   # dunkles Bild aufhellen, sonst fehlt dunkle Kleidung
            x = x ** np.float32(max(0.45, np.log(0.42) / np.log(med)))
        for _ in range(3 if i == 0 else 1):
            o = ses.run(None, {"src": x, "r1i": rec[0], "r2i": rec[1], "r3i": rec[2], "r4i": rec[3], "downsample_ratio": np.array([0.8], np.float32)})
            rec = o[2:]
        m = o[1][0, 0][:gh * (H // gh), :gw * (W // gw)].reshape(gh, H // gh, gw, W // gw).mean((1, 3))
        best = None
        for f in _motiv_flecken(np, m):
            rand = f[5] <= 0.001 or f[6] >= 0.999
            if f[0] < 0.004 or f[4] - f[3] < 0.1 or (f[3] <= 0.001 and f[4] < 0.25) or f[2] > 0.85 or (rand and not 0.22 <= f[1] <= 0.78):
                continue                                 # Krümel, Köpfe vom Publikum unten, Hand/Vorhang/Säule am Rand
            p = f[0] ** 0.5 * (1 - 0.7 * abs(f[1] - 0.5)) * (1.0 if prev is None else max(0.35, 1 - 2.5 * abs(f[1] - prev[1])))
            if best is None or p > best[0]:
                best = (p, f)
        prev = best[1] if best else prev
        got.append((i / float(fps), best[1] if best else None))
    da = [(t, f) for t, f in got if f]
    if len(da) < max(1, 0.6 * n):
        return None
    pts = [[t, float(np.interp(t, [q[0] for q in da], [q[1][1] for q in da])), 0.5] for t, _ in got]
    v = [q[1] for q in pts]
    med = [sorted(v[max(0, i - 1):i + 2])[len(v[max(0, i - 1):i + 2]) // 2] for i in range(len(v))]
    for _ in range(2):                                   # nachziehen wie ein Kameramann, ohne Vorlauf
        for i in range(1, len(med)):
            med[i] = med[i - 1] + 0.6 * (med[i] - med[i - 1])
        med.reverse()
    ob, un = sorted(q[1][3] for q in da), sorted(q[1][4] for q in da)
    o_, u_ = ob[len(ob) // 5], un[len(un) // 2]
    y = round((o_ + u_) / 2, 4)
    return {"pts": [[round(q[0], 2), round(x, 4), y] for q, x in zip(pts, med)], "conf": 0.9, "o": round(o_, 3), "u": round(max(u_, o_ + 0.02), 3)}


def motiv(path, start, dur, crop=None):
    """Motiv einer Einstellung: erst Person/Ding im Vordergrund, sonst Auffälligkeit (subject_track). Gleiches Format wie subject_track()."""
    key = (path, round(start, 2), round(dur, 2), str(crop))
    if key not in _MOTIV["cache"]:
        try:
            r = _motiv_person(path, start, dur, crop)
        except Exception as e:  # noqa
            logline("Motiv-Suche ging nicht: %r" % e)
            r = None
        if len(_MOTIV["cache"]) > 400:
            _MOTIV["cache"].clear()
        _MOTIV["cache"][key] = r or subject_track(path, start, dur, crop) or {"pts": [], "conf": 0}
    return dict(_MOTIV["cache"][key])


def motiv_teil(m, ab, dur, at):
    """Motiv eines Stücks aus dem der ganzen Szene – so springt der Ausschnitt beim Ranschneiden nicht zur Seite."""
    pts = m.get("pts") or []
    q = [p for p in pts if ab - 0.01 <= p[0] <= ab + dur + 0.3]
    vor = [p for p in pts if p[0] < ab - 0.01]
    q = (vor[-1:] if not q or q[0][0] > ab + 0.05 else []) + q
    return dict(m, pts=[[round(max(0.0, p[0] - ab), 2), p[1], p[2]] for p in q], at=at)


def nah_ok(p, W, H):
    """Darf diese Einstellung enger geschnitten werden? → (ja/nein, Grund). Nur mit klarem Motiv, das nicht schon groß im Bild ist, ohne Wackeln
    und wenn der Clip scharf genug dafür ist."""
    m, c = p.get("motiv") or {}, p["c"]
    w, h = bild_masse(p["path"])
    if w and h and max(W / float(w), H / float(h)) * 1.1 * PUNCH_ZOOM > 2.4:
        return False, "Clip zu klein aufgelöst"
    a, b = int(p["start"] * 4), int((p["start"] + p["L"] * p["speed"]) * 4) + 1
    wa = (c.get("wack") or [])[a:b]
    if wa and sum(wa) / len(wa) > 0.3:
        return False, "Bild wackelt"
    if m.get("u"):
        return (False, "schon nah dran") if m["u"] - m["o"] > 0.85 or m["o"] < 0.04 else (True, "")
    return (True, "") if float(m.get("conf") or 0) >= NAH_CONF else (False, "kein klares Motiv")


def nah_pruefen(picks, W, H, job=None, tag=""):
    """Vor dem Teilen der Szenen: Motiv messen und merken, wo nicht enger geschnitten werden darf (p["weit"])."""
    zu = {}
    for p in picks:
        if p.get("hook") or p.get("hookat") or p.get("intro") or p.get("tight") is not None or p["L"] < 1.1:
            continue
        p["motiv"] = motiv(p["path"], p["start"], max(0.5, p["L"] * p["speed"]), p["c"].get("crop"))
        ok, grund = nah_ok(p, W, H)
        if not ok:
            p["weit"] = True
            zu[grund] = zu.get(grund, 0) + 1
    if zu and job:
        job.say("  Nicht nah rangeschnitten: %s%s" % (", ".join("%d× %s" % (n, g) for g, n in zu.items()), tag))


NAH_CONF = 0.22                                          # darunter ist auch die Auffälligkeit nur geraten
