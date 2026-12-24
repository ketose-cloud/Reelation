def bar_scan(path, dur):
    """v2.35 – Bericht 15.12. 21:03 („ist das so gewollt, dass es angeschnitten ist?“, Pixabay 232 „Rocket“: 4:3-Archivfilm mit
    eingebrannten Seitenbalken). cropdetect (limit 16) hält graue/verrauschte Balken für Bild, und die Regel „beide Seiten gleich,
    oben/unten nichts“ ließ einseitige oder gemischte Balken durch → die Kamerafahrt schob den Balken ins Video.
    Eigene Messung auf 18 Bildern verteilt über den Clip (192×108 grau): eine Spalte/Zeile ist Balken, wenn sie IMMER fast so dunkel
    ist wie das Dunkelste im Bild (98. Perzentil ≤ Boden + 14) und sich über die Zeit kaum ändert. Dazu muss danach eine echte Kante
    kommen (Bild ≥ Boden + 28 in den nächsten 3 %). Weltall/Nacht: Sterne, Lichter und Bewegung → keine durchgehend gleiche Fläche."""
    W, H = 192, 108
    frames, iw, ih = [], 0, 0
    for frac in (0.08, 0.22, 0.36, 0.5, 0.64, 0.78):
        try:
            ss = max(0.0, min(dur * frac, dur - 1.6))
            r = subprocess.run([FFMPEG, "-hide_banner", "-ss", "%.2f" % ss, "-i", path, "-t", "1.5", "-vf",
                                "fps=2,scale=%d:%d:flags=area,format=gray" % (W, H), "-frames:v", "3", "-an", "-f", "rawvideo", "-"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
            m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", r.stderr.decode("utf-8", "ignore"))
            if m:
                iw, ih = int(m.group(1)), int(m.group(2))
            raw = r.stdout
            frames += [raw[i:i + W * H] for i in range(0, len(raw) - W * H + 1, W * H)]
        except Exception:
            pass
    if len(frames) < 6 or not iw:
        return None
    def pct(v, q):
        v = sorted(v)
        return v[min(len(v) - 1, int(q * len(v)))]
    rows = range(int(H * 0.2), int(H * 0.8))
    cols = range(int(W * 0.2), int(W * 0.8))
    colp = [pct([f[y * W + x] for f in frames for y in rows[::2]], 0.98) for x in range(W)]
    rowp = [pct([f[y * W + x] for f in frames for x in cols[::2]], 0.98) for y in range(H)]
    colm = [[sum(f[y * W + x] for y in rows) / len(rows) for f in frames] for x in range(W)]
    rowm = [[sum(f[y * W + x] for x in cols) / len(cols) for f in frames] for y in range(H)]
    floor = min(min(colp), min(rowp))
    def run(prof, means, idx, n):
        k = 0
        for i in idx:
            if prof[i] <= floor + 14 and max(means[i]) - min(means[i]) <= 8:
                k += 1
            else:
                break
        if k < n * 0.025 or k > n * 0.3:
            return 0
        nxt = [prof[i] for i in idx[k:k + max(2, int(n * 0.03))]]
        return k if nxt and max(nxt) >= floor + 28 else 0
    L = run(colp, colm, list(range(W)), W)
    R = run(colp, colm, list(range(W - 1, -1, -1)), W)
    T = run(rowp, rowm, list(range(H)), H)
    B = run(rowp, rowm, list(range(H - 1, -1, -1)), H)
    if not (L or R or T or B):
        return None
    pad = lambda k, n, size: 0 if not k else min(size // 2, int(round((k / n + 0.006) * size)))   # +0,6 %: weiche Kante mit weg
    x0, x1 = (pad(L, W, iw) + 1) // 2 * 2, iw - pad(R, W, iw)          # gerade Anfänge: Halbbilder/Farbebenen bleiben sauber
    y0, y1 = (pad(T, H, ih) + 1) // 2 * 2, ih - pad(B, H, ih)
    w, h = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    if w < iw * 0.5 or h < ih * 0.5:
        return None
    return "crop=%d:%d:%d:%d" % (w, h, x0, y0)


def frame_fix(path):
    """v2.35 – weitere Bildfehler, die das Framing kaputt machen (Nachricht 15.12.: „schau dir weitere Sachen an, die in die Richtung
    gehen“). Archiv-Material (DV/MPEG-2, 720×480/576) hat oft nicht-quadratische Pixel (SAR 8:9, 32:27 …): ohne Ausgleich wird alles
    gestaucht/gestreckt, weil die Kette am Ende setsar=1 setzt. Und Zeilensprung (Halbbilder) gibt bei Bewegung Kämme.
    Gibt (Pixel-Faktor, zeilensprung) aus „ffmpeg -i“ zurück."""
    try:
        r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        t = r.stderr.decode("utf-8", "ignore")
    except Exception:
        return 1.0, False
    v = re.search(r"Stream #\S+.*?Video: .*", t)
    if not v:
        return 1.0, False
    line = v.group(0)
    k = 1.0
    m = re.search(r"SAR (\d+):(\d+)", line)
    if m and int(m.group(1)) > 0 and int(m.group(2)) > 0:
        k = int(m.group(1)) / float(m.group(2))
        if abs(k - 1) < 0.02 or not 0.5 < k < 2.5:
            k = 1.0
    inter = bool(re.search(r"\b(top first|bottom first|top coded first|bottom coded first)\b", line))
    return k, inter


def fix_chain(path, crop):
    """Zuschnitt + Zeilensprung + Pixel-Ausgleich als eine Kette, die immer mit crop= beginnt (Messungen erwarten das)."""
    k, inter = frame_fix(path)
    if k == 1.0 and not inter:
        return crop, []
    c, said = crop or "crop=iw:ih:0:0", []
    if inter:
        c += ",bwdif=mode=send_frame:deint=interlaced" if ff_has("filters", "bwdif") else ",yadif=mode=send_frame:deint=interlaced"
        said.append("Zeilensprung entfernt")
    if k != 1.0:
        c += ",scale=trunc(iw*%.4f/2)*2:ih,setsar=1" % k
        said.append("Pixel entzerrt (×%.2f)" % k)
    return c, said


def detect_crop(path, dur):
    try:
        c = bar_scan(path, dur)
        if c:
            return c
    except Exception:
        pass
    return detect_crop_old(path, dur)


def detect_crop_old(path, dur):
    """Findet nur echte eingebaute Balken: an 3 Stellen gemessen, auf beiden Seiten gleich breit
    und mindestens 4 % groß. Dunkle Bildinhalte (Weltall, Nacht) werden so nicht angeschnitten."""
    boxes, iw, ih = [], 0, 0
    for frac in (0.2, 0.5, 0.8):
        try:
            ss = max(0.0, min(dur * frac, dur - 2))
            r = subprocess.run([FFMPEG, "-hide_banner", "-ss", "%.2f" % ss, "-i", path, "-t", "1.5",
                                "-vf", "cropdetect=limit=16:round=2:reset=0", "-an", "-f", "null", "-"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
            err = r.stderr.decode("utf-8", "ignore")
            m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", err)
            c = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
            if m and c:
                iw, ih = int(m.group(1)), int(m.group(2))
                boxes.append(tuple(map(int, c[-1])))
        except Exception:
            pass
    if len(boxes) < 2 or not iw:
        return None
    # Gesamtfläche, die irgendwann Bild zeigt: alles außerhalb ist wirklich immer schwarz
    x0 = min(b[2] for b in boxes); y0 = min(b[3] for b in boxes)
    x1 = max(b[2] + b[0] for b in boxes); y1 = max(b[3] + b[1] for b in boxes)
    left, right, top, bottom = x0, iw - x1, y0, ih - y1
    sym = lambda a, b, size: a >= size * 0.04 and b >= size * 0.04 and abs(a - b) <= size * 0.02
    pillar = sym(left, right, iw) and top <= ih * 0.01 and bottom <= ih * 0.01
    letter = sym(top, bottom, ih) and left <= iw * 0.01 and right <= iw * 0.01
    if pillar or letter:
        w, h = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
        return "crop=%d:%d:%d:%d" % (w, h, x0, y0)
    return None
