# ---------------------------------------------------------------- Eigene Clips (v2.20)
# Bericht 10.12.: „Bentley gibt's in unseren Bibliotheken nicht, bei Pexels 10.000 – aber die API-Schlüssel sind gesperrt“
# (pexels.com: „New API key issuance is currently paused“). Runterladen von Hand ist erlaubt → eigene Videos reinziehen.
# Liegen in ~/ReelGenerator/eigene/ (das Aufräumen fasst den Ordner nie an), Liste in eigene/eigene.json.
OWN = os.path.join(HOME, "eigene")
OWN_JSON = os.path.join(OWN, "eigene.json")
OWN_LOCK = threading.Lock()
# v2.21 – „am einfachsten: von Pexels direkt in einen Ordner speichern, und er zeigt es mir bei meinen eigenen Clips“. Der Ordner
# ~/Downloads/Reel-Clips ist die Sammlung: was drin liegt, ist ein eigener Clip; reingezogene Videos landen auch dort; im Finder
# gelöscht = weg. eigene/ hält nur die vorbereiteten Fassungen (gedreht, ≤ 2560 px) + Vorschauen.
OWN_INBOX_DEFAULT = os.path.expanduser("~/Downloads/Reel-Clips")
VID_EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi")
OWN_BUSY, OWN_SKIP = set(), set()
OWN_WAKE = threading.Event()      # v2.43: „↻ Neu laden“ weckt den Ordner-Abgleich sofort
OWN_STOP = set("""pexels pixabay mixkit coverr videvo stock video videos clip clips footage free uhd fhd hd sd qhd fps mp4 mov m4v
webm final copy kopie img mvi dsc vid pxl export edit edited new neu und and the der die das ein eine of in on at by from
production productions studio""".split())


def own_list():
    return [x for x in load_json(OWN_JSON, []) if isinstance(x, dict) and x.get("id")]


def own_save(lst):
    os.makedirs(OWN, exist_ok=True)
    save_json(OWN_JSON, lst)


def own_path(cid):
    e = next((x for x in own_list() if x["id"] == cid), None)
    p = os.path.join(OWN, os.path.basename(e["file"])) if e else None
    return p if p and os.path.isfile(p) else None


def own_clip(e):
    """Listeneintrag → Clip, wie ihn die Oberfläche und build() kennen."""
    v = "?v=%d" % e["farb"] if e.get("hdr") else ""      # neu gerechnet → das Fenster darf nicht das alte Bild aus dem Speicher nehmen
    u = "/own/" + urllib.parse.quote(e["file"]) + v
    return {"id": e["id"], "dur": e["dur"], "var": [[e["w"], e["h"], u]], "term": e.get("term") or "eigener Clip",
            "src": e.get("src") or "Eigener Clip", "page": "Datei: " + (e.get("name") or e["file"]),
            "thumb": "/own/" + urllib.parse.quote(e["thumb"]) + v if e.get("thumb") else "",
            "preview": "/own/" + urllib.parse.quote(e["prev"]) + v if e.get("prev") else u, "own": True, "guess": bool(e.get("guess"))}


def name_term(name):
    """Begriff aus dem Dateinamen: „bentley-continental-gt-at-night.mp4“ → „bentley continental gt night“ (ohne Zahlen, Füllwörter)."""
    toks = [w for w in re.split(r"[^a-zA-Z0-9äöüÄÖÜß]+", os.path.splitext(os.path.basename(name))[0].lower()) if w]
    ws, skip = [], False
    for w in toks:
        if w == "pexels":                                # „pexels-cottonbro-5765454“: direkt danach kommt der Fotograf
            skip = True
            continue
        if any(ch.isdigit() for ch in w):                # Nummern, 4k, 2160p, 3840x2160, 25fps
            skip = False
            continue
        if skip:
            skip = False
            continue
        if len(w) >= 3 and w not in OWN_STOP:
            ws.append(w)
    return " ".join(ws[:4])


def media_probe(path):
    """(Breite, Höhe, Dauer, Codec, Drehung) aus „ffmpeg -i“ (ffprobe gibt es mit imageio-ffmpeg nicht)."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    t = r.stderr.decode("utf-8", "ignore")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t)
    v = re.search(r"Stream #\S+.*?Video: (\w+).*?, (\d{2,5})x(\d{2,5})", t)
    if not m or not v:
        return None
    rot = re.search(r"rotat\w* *:? *(?:of )?(-?\d+)", t)          # „displaymatrix: rotation of -90.00 degrees“ / „rotate: 90“
    return (int(v.group(2)), int(v.group(3)), int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)),
            v.group(1), int(rot.group(1)) % 360 if rot else 0)


# v2.28 – Bericht 14.12.: „ProRes-Video ließ sich nicht reinladen“ (handling_1_00103174.mov, Upload-Grenze 300 MB, kein Log).
# Profi-Material (ProRes, 10 Bit, HDR/HLG vom iPhone, 4K) wird beim Laden EINMAL in eine Arbeitskopie umgewandelt – wie die
# „optimierten Medien/Proxys“ in Schnittprogrammen: H.264, 8 Bit, Rec.709 (SDR), seit v3.14 volles 4K (kurze Seite bis 2160 px,
# vorher 1440: beim Ranholen wurde es weich), Ton AAC. Danach läuft alles wie mit Handy-Videos; das Ergebnis hat die normale Größe.
_FF_CAPS = {}


def ff_has(kind, name):
    """Kann dieses ffmpeg den Filter/Encoder? (imageio-ffmpeg auf dem Mac hat nicht alles, z. B. zscale oder videotoolbox.)"""
    if kind not in _FF_CAPS:
        try:
            r = subprocess.run([FFMPEG, "-hide_banner", "-" + kind], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
            _FF_CAPS[kind] = r.stdout.decode("utf-8", "ignore")
        except Exception:
            _FF_CAPS[kind] = ""
    return re.search(r"\s%s\s" % re.escape(name), _FF_CAPS[kind]) is not None


def media_fps(path):
    """v2.49: Bildrate fürs Mini-Video = die deiner Aufnahme („fps“ als Bruch-Text, Zahl). Vorher immer 30: bei 24/25er-Material stand
    jedes 5. Bild doppelt – das ruckelt sichtbar. 50/60 → halbiert, alles Krumme (Handy, Bildschirmaufnahme) → 30."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    m = re.search(r"Video: .*?([\d.]+) fps", r.stderr.decode("utf-8", "ignore"))
    f = float(m.group(1)) if m else 30.0
    f = f / 2 if 47 < f < 61 else f
    for v, t in ((23.976, "24000/1001"), (24.0, "24"), (25.0, "25"), (29.97, "30000/1001")):
        if abs(f - v) < 0.012:
            return t, (float(t.split("/")[0]) / float(t.split("/")[1]) if "/" in t else float(t))
    return "30", 30.0


def media_color(path):
    """Farb-Infos des ersten Videostreams: {bits, hdr ('hlg'|'pq'|None), prim, codec}."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    t = r.stderr.decode("utf-8", "ignore")
    v = re.search(r"Stream #\S+.*?Video: (\w+)[^,]*, (\w+)(?:\(([^)]*)\))?", t)
    if not v:
        return {}
    pix, tags = v.group(2), (v.group(3) or "")
    bits = 10 if re.search(r"p1[0-6]|10le|12le|16le", pix) else 8
    hdr = "hlg" if "arib-std-b67" in tags else "pq" if "smpte2084" in tags else None
    return {"codec": v.group(1), "pix": pix, "bits": bits, "hdr": hdr, "bt2020": "bt2020" in tags}


HDR_VER = 3          # hochzählen, wenn sich die Umrechnung ändert → eigene HDR-Clips werden einmal neu vorbereitet
HDR_KURVE = ((0, 0.2, 0.4, 0.6, 0.75, 0.9, 1), (0, 0.17, 0.39, 0.61, 0.76, 0.905, 1))     # HLG-Signal → normales Signal


def hdr_lut(art):
    """v2.58 – Bericht 25.12. „immer noch so komisch überbelichtet“: HLG/PQ → normales Video als Farbtabelle (.cube), auf jedem ffmpeg gleich.
    v2.57 legte normales Weiß (203 Nits) fast auf Weiß. Das iPhone belichtet Himmel, Wasser und helle Wände aber darüber → alles brannte aus.
    HLG ist so gebaut, dass das Signal auch auf einem normalen Schirm stimmt: Helligkeit bleibt deshalb fast 1:1 (HDR_KURVE, etwas mehr
    Kontrast), nur die Farben werden umgerechnet. Mittel aus zwei Wegen: farbtreu (Himmel wird lila) und je Kanal (Sonnenlicht wird grau)."""
    path = os.path.join(LUT_DIR, "hdr_%s_v%d.cube" % (art, HDR_VER))
    if os.path.isfile(path):
        return path
    np = lazy_import("numpy", ["numpy"])
    n = 65
    g = np.linspace(0, 1, n)
    b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")     # .cube: Rot läuft am schnellsten
    e = np.stack([r_, g_, b_], axis=-1).reshape(-1, 3)
    LUM20, LUM = np.array([0.2627, 0.6780, 0.0593]), np.array([0.2126, 0.7152, 0.0722])
    M = np.array([[1.6605, -0.5876, -0.0728], [-0.1246, 1.1329, -0.0083], [-0.0182, -0.1006, 1.1187]]).T                 # BT.2020 → Rec.709

    def signal(s):                                       # Szenenlicht 0…1 → HLG-Signal
        return np.where(s <= 1 / 12.0, np.sqrt(3 * np.maximum(s, 0)), 0.17883277 * np.log(np.maximum(12 * s - 0.28466892, 1e-9)) + 0.55991073)

    if art == "hlg":
        s = np.where(e <= 0.5, e * e / 3.0, (np.exp((e - 0.55991073) / 0.17883277) + 0.28466892) / 12.0)
        nits = 1000.0 * s * (np.maximum(s @ LUM20, 1e-9) ** 0.2)[:, None]        # Anzeige-Kennlinie für einen 1000-Nits-Schirm
    else:                                                # PQ: über 1000 Nits ist Schluss, dann derselbe Weg wie HLG
        p_ = np.power(e, 1 / 78.84375)
        nits = np.minimum(1000.0, 10000.0 * np.power(np.maximum(p_ - 0.8359375, 0) / (18.8515625 - 18.6875 * p_), 1 / 0.1593017578125))
        y = np.maximum(nits @ LUM20, 1e-6) / 1000.0
        e = np.clip(signal(nits / 1000.0 / (y ** (1 / 6.0))[:, None]), 0, 1)

    # feine Stützstellen: weiche Kurve durch HDR_KURVE (Steigung an den Punkten = Mittel der Nachbarn)
    kx, ky = (np.array(v, dtype=float) for v in HDR_KURVE)
    d = np.gradient(ky, kx)
    fx = np.linspace(0, 1, 512)
    i = np.clip(np.searchsorted(kx, fx, side="right") - 1, 0, len(kx) - 2)
    h = kx[i + 1] - kx[i]
    u = (fx - kx[i]) / h
    fy = (2 * u ** 3 - 3 * u ** 2 + 1) * ky[i] + (u ** 3 - 2 * u ** 2 + u) * h * d[i] + (3 * u ** 2 - 2 * u ** 3) * ky[i + 1] + (u ** 3 - u ** 2) * h * d[i + 1]

    def kurve(x):
        return np.power(np.clip(np.interp(x, fx, fy), 0, 1), 2.2)

    def fertig(c, y):                                    # Farben außerhalb von Rec.709 weich Richtung Grau holen statt abschneiden
        y = y[:, None]
        q = c - y
        k = np.maximum(q.max(axis=1, keepdims=True) / np.maximum(1 - y, 1e-4), -q.min(axis=1, keepdims=True) / np.maximum(y, 1e-6))
        r = np.where(k <= 0.75, 1.0, (0.75 + 0.25 * (1 - np.exp(-(np.maximum(k, 0.75) - 0.75) / 0.25))) / np.maximum(k, 1e-6))
        return np.power(np.clip(y + q * r, 0, 1), 1 / 2.2)

    c = nits @ M                                         # Weg 1: Farbton bleibt, nur die Helligkeit folgt der Kurve
    y = np.maximum(c @ LUM, 1e-3)
    y1 = kurve(signal(np.power(y / 1000.0, 1 / 1.2)))
    treu = fertig(c * (y1 / y)[:, None], y1)
    c = kurve(e) @ M                                     # Weg 2: jeder Kanal einzeln, wie ein normaler Schirm HLG zeigt
    y = np.maximum(c @ LUM, 1e-6)
    c = (treu + fertig(y[:, None] + (c - y[:, None]) * 1.1, y)) / 2
    os.makedirs(LUT_DIR, exist_ok=True)
    tmp = path + ".part%d" % threading.get_ident()
    with open(tmp, "w") as f:
        f.write("LUT_3D_SIZE %d\n" % n)
        f.write("\n".join("%.5f %.5f %.5f" % tuple(v) for v in c) + "\n")
    os.replace(tmp, path)
    return path


def sdr_chain(col):
    """ffmpeg-Filter: HDR (HLG/PQ) → SDR Rec.709 über hdr_lut()."""
    if not col.get("hdr"):
        return "colorspace=all=bt709:iall=bt2020:format=yuv420p" if col.get("bt2020") else ""
    return ("scale=in_color_matrix=bt2020:in_range=tv:out_range=pc,format=gbrp16le,lut3d=file=%s:interp=tetrahedral,"
            "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setparams=color_primaries=bt709:color_trc=bt709:colorspace=bt709:range=tv"
            % ff_quote(hdr_lut(col["hdr"])))


def h264_args(q="hq", mb=26):
    """Schnellster gute Encoder: Apple-Chip (videotoolbox) wenn da, sonst x264."""
    if ff_has("encoders", "h264_videotoolbox"):
        return ["-c:v", "h264_videotoolbox", "-b:v", "%dM" % mb if q == "hq" else "12M", "-allow_sw", "1"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16" if q == "hq" else "18"]


def ff_h264(pre, post, q="hq", mb=26):
    """ffmpeg mit H.264 – erst Apple-Chip-Encoder, wenn der scheitert, x264."""
    try:
        run_ff(pre + h264_args(q, mb) + post)
    except Exception as e:
        if "videotoolbox" not in " ".join(h264_args(q)):
            raise
        logline("videotoolbox ging nicht (%s) – nehme x264" % str(e)[-200:])
        run_ff(pre + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16" if q == "hq" else "18"] + post)


def rec_prepare(src, dst, short=2160, audio=True, say=None):
    """Arbeitskopie für Profi-Material. Gibt (Pfad, Beschreibung) zurück; normales H.264-SDR bleibt unangetastet."""
    pr = media_probe(src)
    if not pr:
        raise UserError("In dieser Datei finde ich kein Video.")
    w, h, dur, codec, rot = pr
    col = media_color(src)
    sw, sh = (h, w) if rot in (90, 270) else (w, h)
    if codec == "h264" and col.get("bits", 8) == 8 and not col.get("hdr") and not col.get("bt2020") and min(sw, sh) <= 2160 \
            and src.lower().endswith((".mp4", ".mov", ".m4v")):
        return src, ""
    k = min(1.0, float(short) / max(1, min(sw, sh)))
    W, H = int(sw * k) // 2 * 2, int(sh * k) // 2 * 2
    vf = ",".join(x for x in ("scale=%d:%d:flags=lanczos" % (W, H), sdr_chain(col), "setsar=1", "format=yuv420p") if x)
    desc = "%s %d×%d%s%s → H.264 %d×%d" % (codec.upper() if codec != "prores" else "ProRes", sw, sh,
                                          " %d Bit" % col["bits"] if col.get("bits", 8) > 8 else "",
                                          " " + col["hdr"].upper() if col.get("hdr") else "", W, H)
    if say:
        say("Wandle um: %s …" % desc)
    t0 = time.time()
    args = ["-i", src, "-map", "0:v:0"] + (["-map", "0:a:0?"] if audio else []) + ["-vf", vf]
    tail = (["-c:a", "aac", "-b:a", "256k"] if audio else ["-an"]) + ["-movflags", "+faststart",
                                                                       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", dst]
    ff_h264(args, tail, mb=55 if min(W, H) > 1600 else 26)    # v3.14: volles 4K (vorher 1440), damit Ranholen scharf bleibt
    desc += " (%.0f s)" % (time.time() - t0)
    logline("ARBEITSKOPIE: %s ← %s" % (desc, os.path.basename(src)))
    return dst, desc


def clip_guess(path, dur, crop=None):
    """Was ist drauf? Bestes Wort aus IDEA_VOCAB per Bild-KI – nur ein Vorschlag, du kannst es ändern."""
    clip_start()
    for _ in range(60):                                  # lädt gerade (z. B. kurz nach dem Start) → bis 30 s warten
        if clip_ready() or CLIP_STATE["state"] != "loading":
            break
        time.sleep(0.5)
    m = clip_ready()
    if not m:
        return ""
    try:
        fr = [f for f in clip_frames(path, [dur * q for q in (0.2, 0.5, 0.8)], crop) if f is not None]
        if not fr:
            return ""
        with _CLIP_LOCK:
            im = m.images(fr).mean(0)
            T = m.texts(["a photo of %s" % v for v in IDEA_VOCAB])
            s = T @ (im / im.norm())
        return IDEA_VOCAB[int(s.argmax())]
    except Exception as e:
        logline("Eigener Clip, Bild-KI: %r" % e)
        return ""


def own_inbox():
    d = (load_json(CFG, {}).get("own_dir") if os.path.exists(CFG) else "") or OWN_INBOX_DEFAULT
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        d = os.path.join(OWN, "Reel-Clips")
        os.makedirs(d, exist_ok=True)
    return d


def own_import(tmp, name, src_file=None, neu=None):
    """Datei vorbereiten: aufrecht drehen, höchstens 2560 px, H.264 ohne Ton, Vorschau + Standbild. Das Original (src_file im
    Ordner Reel-Clips) bleibt unangetastet. → (Eintrag, schon_da) – gleicher Inhalt schon da → der alte Eintrag.
    neu = alter Eintrag: denselben Clip neu vorbereiten (Begriff, Reihenfolge und Dateiname bleiben)."""
    os.makedirs(OWN, exist_ok=True)
    digest = file_sha1(tmp)
    with OWN_LOCK:
        old = next((x for x in own_list() if x.get("sha1") == digest), None)
    if old and not neu and os.path.isfile(os.path.join(OWN, old["file"])):
        return old, True
    info = media_probe(tmp)
    if not info or info[2] < 0.5:
        raise UserError("„%s“ kann ich nicht als Video lesen." % name)
    w, h, dur, codec, rot = info
    cid = "own_" + digest[:12]
    ziel = os.path.join(OWN, cid + ".mp4")
    dst = os.path.join(OWN, ".neu_" + cid + ".mp4")      # erst fertig rechnen, dann an seinen Platz
    if rot in (90, 270):
        w, h = h, w
    sc = min(1.0, 2560.0 / max(w, h))
    W, H = even(w * sc), even(h * sc)
    col = media_color(tmp)                               # v2.28: ProRes/10 Bit/HDR (iPhone HLG) → SDR, sonst falsche Farben
    try:
        if codec == "h264" and sc >= 1.0 and not rot and col.get("bits", 8) == 8 and not col.get("hdr") and not col.get("bt2020") \
                and tmp.lower().endswith((".mp4", ".m4v", ".mov")):
            run_ff(["-i", tmp, "-map", "0:v:0", "-c:v", "copy", "-an", "-movflags", "+faststart", dst])
        else:
            vf = ",".join(x for x in ("scale=%d:%d:flags=lanczos,setsar=1" % (W, H), sdr_chain(col), "format=yuv420p") if x)
            ff_h264(["-i", tmp, "-map", "0:v:0", "-vf", vf], ["-an", "-movflags", "+faststart", "-color_primaries", "bt709", "-color_trc", "bt709",
                                                              "-colorspace", "bt709", dst])
    except Exception:
        try:
            os.remove(dst)
        except OSError:
            pass
        raise
    os.replace(dst, ziel)
    dst = ziel
    info = media_probe(dst) or (W, H, dur, "h264", 0)
    W, H, dur = info[0], info[1], info[2]
    pv, th = cid + "_prev.mp4", cid + "_thumb.jpg"
    t0 = max(0.0, min(dur * 0.3, dur - 6))
    pw = 360 if W >= H else 202
    try:
        run_ff(["-ss", "%.2f" % t0, "-i", dst, "-t", "6", "-vf", "scale=%d:-2" % pw, "-an", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OWN, pv)])
        run_ff(["-ss", "%.2f" % (t0 + 0.5), "-i", dst, "-frames:v", "1", "-vf", "scale=%d:-2" % (pw * 2), "-q:v", "4", os.path.join(OWN, th)])
    except Exception as e:
        logline("Eigener Clip Vorschau: %s" % str(e)[-200:])
    term, guess = (neu.get("term"), bool(neu.get("guess"))) if neu else (name_term(name), False)
    if not term:
        term, guess = clip_guess(dst, dur), True
    src = "Pexels (selbst geladen)" if "pexels" in name.lower() else "Pixabay (selbst geladen)" if "pixabay" in name.lower() else "Eigener Clip"
    e = {"id": cid, "file": os.path.basename(dst), "prev": pv if os.path.isfile(os.path.join(OWN, pv)) else "",
         "thumb": th if os.path.isfile(os.path.join(OWN, th)) else "", "w": W, "h": H, "dur": round(dur, 2),
         "term": term or "eigener Clip", "guess": guess, "name": os.path.basename(name)[:120], "src": src, "sha1": digest,
         "added": time.strftime("%Y-%m-%d %H:%M"), "t": time.time(), "src_file": src_file, "hdr": col.get("hdr") or "",
         "farb": HDR_VER}
    with OWN_LOCK:
        lst = own_list()
        if neu:
            e.update({k: neu[k] for k in ("added", "t") if k in neu})
            own_save([e if x["id"] == cid else x for x in lst])
        else:
            own_save([e] + [x for x in lst if x["id"] != cid])
    logline("EIGENER CLIP%s: %s → %s (%dx%d, %.1f s, „%s“%s%s)" % (" neu gerechnet" if neu else "", name, e["file"], W, H, dur, e["term"],
                                                                 ", Bild-KI geraten" if guess else "", ", HDR (%s) → normal" % e["hdr"].upper() if e["hdr"] else ""))
    return e, False


def own_forget(cid, why="entfernt"):
    """Eintrag + vorbereitete Fassung weg (das Original im Ordner fasst das nicht an)."""
    with OWN_LOCK:
        lst = own_list()
        e = next((x for x in lst if x["id"] == cid), None)
        if not e:
            return None
        own_save([x for x in lst if x["id"] != cid])
    for k in ("file", "prev", "thumb"):
        try:
            if e.get(k):
                os.remove(os.path.join(OWN, os.path.basename(e[k])))
        except OSError:
            pass
    logline("EIGENER CLIP %s: %s" % (why, e.get("src_file") or e.get("name")))
    return e


def own_remove(cid):
    """🗑 in der App: Original aus Reel-Clips in den Papierkorb (zurücklegbar), vorbereitete Fassung weg."""
    e = next((x for x in own_list() if x["id"] == cid), None)
    if not e:
        return False
    if e.get("src_file"):
        p = os.path.join(own_inbox(), os.path.basename(e["src_file"]))
        OWN_BUSY.add(e["src_file"])
        try:
            if os.path.isfile(p):
                to_trash(p)
        finally:
            OWN_BUSY.discard(e["src_file"])
    own_forget(cid, "in den Papierkorb")
    return True


def own_scan(settle=3):
    """Ordner Reel-Clips abgleichen: neue Videos vorbereiten, im Finder gelöschte vergessen. Läuft alle 3 s im Hintergrund.
    settle = so lange muss die Datei unverändert sein (Neu laden: 1 s)."""
    d = own_inbox()
    files = {}
    for f in os.listdir(d):
        if f.startswith(".") or not f.lower().endswith(VID_EXT):
            continue                                     # .crdownload/.download/.part (lädt noch) haben andere Endungen
        try:
            st = os.stat(os.path.join(d, f))
        except OSError:
            continue
        if st.st_size >= 50000 and time.time() - st.st_mtime >= settle:   # erst, wenn die Datei fertig geschrieben ist
            files[f] = st
    lst = own_list()
    for e in lst:
        sf = e.get("src_file")
        if sf and sf not in OWN_BUSY and not os.path.exists(os.path.join(d, sf)):
            own_forget(e["id"], "im Finder gelöscht")
        elif not sf and os.path.isfile(os.path.join(OWN, e["file"])):
            # aus v2.20 (nur hochgeladen): die vorbereitete Fassung in den Ordner legen, damit alles an einem Ort ist
            nm = own_unique(d, e.get("name") or e["file"])
            shutil.copy2(os.path.join(OWN, e["file"]), os.path.join(d, nm))
            with OWN_LOCK:
                l2 = own_list()
                for x in l2:
                    if x["id"] == e["id"]:
                        x["src_file"] = nm
                own_save(l2)
    for f, st in sorted(files.items(), key=lambda x: x[1].st_mtime):
        key = (f, st.st_size)
        if f in OWN_BUSY or key in OWN_SKIP or any(e.get("src_file") == f for e in own_list()):
            continue
        OWN_BUSY.add(f)
        try:
            e, dup = own_import(os.path.join(d, f), f, src_file=f)
            if dup:
                if e.get("src_file") and os.path.exists(os.path.join(d, e["src_file"])):
                    OWN_SKIP.add(key)                    # dieselbe Datei liegt zweimal im Ordner → einmal reicht
                    logline("EIGENER CLIP doppelt im Ordner: %s = %s" % (f, e["src_file"]))
                else:
                    with OWN_LOCK:
                        l2 = own_list()
                        for x in l2:
                            if x["id"] == e["id"]:
                                x["src_file"] = f
                        own_save(l2)
            else:
                record_event({"type": "own_add", "id": e["id"], "dur": e["dur"], "term": e["term"], "via": "ordner"})
        except Exception as ex:
            OWN_SKIP.add(key)
            logline("EIGENER CLIP FEHLER %s: %s" % (f, str(ex)[-300:]))
        finally:
            OWN_BUSY.discard(f)


def own_farben():
    """v2.57: Clips, die mit einer alten HDR-Umrechnung vorbereitet wurden (iPhone), einmal neu rechnen – alles andere nur abhaken."""
    d = own_inbox()
    for e in own_list():
        if e.get("farb") == HDR_VER or not e.get("src_file"):
            continue
        p = os.path.join(d, e["src_file"])
        if not os.path.isfile(p):
            continue
        try:
            if media_color(p).get("hdr"):
                own_import(p, e.get("name") or e["src_file"], src_file=e["src_file"], neu=e)
                continue
        except Exception as ex:                          # klappt es nicht, bleibt die alte Fassung – nicht alle 3 s nochmal versuchen
            logline("EIGENER CLIP neu rechnen ging nicht (%s): %s" % (e["src_file"], str(ex)[-200:]))
        with OWN_LOCK:
            own_save([dict(x, farb=HDR_VER) if x["id"] == e["id"] else x for x in own_list()])


def farben_warten(job, paths, t=240.0):
    """v2.59 – Bericht 25.12. 06:48: „Neu mischen“ lief los, während zwei von drei iPhone-Clips noch neu gerechnet wurden. Mitten im Video
    kämen so alte und neue Farben zusammen. Nur die Clips dieses Videos zählen, und nach t Sekunden geht es in jedem Fall weiter."""
    files, d, end, gesagt = {os.path.basename(p) for p in paths}, own_inbox(), time.time() + t, False
    offen = lambda: [e for e in own_list() if e["file"] in files and e.get("farb") != HDR_VER and e.get("src_file")
                     and os.path.isfile(os.path.join(d, e["src_file"]))]
    while offen() and time.time() < end:
        if job.cancel:
            raise JobCancel()
        if not gesagt:
            job.say("Deine iPhone-Clips bekommen gerade neue Farben – gleich geht es los …")
            gesagt = True
            OWN_WAKE.set()
        time.sleep(0.5)


def own_unique(d, name):
    base, ext = os.path.splitext(os.path.basename(name) or "clip.mp4")
    nm, k = base + (ext or ".mp4"), 2
    while os.path.exists(os.path.join(d, nm)):
        nm, k = "%s %d%s" % (base, k, ext or ".mp4"), k + 1
    return nm


class Gezogen(list):
    """Merkliste von pywebview (paths += Dateien) – hier weiß man zusätzlich, was zusammen losgelassen wurde."""
    gruppe, zeit = (), 0.0

    def __iadd__(self, neu):
        neu = list(neu)
        self.gruppe, self.zeit = tuple(p for _, p in neu), time.time()
        del self[:-500]
        self.extend(neu)
        return self


def gezogen_an():
    """v2.65: pywebview merkt sich die echten Pfade reingezogener Dateien nur, wenn jemand sie haben will."""
    try:
        from webview.dom import _dnd_state
        _dnd_state["paths"] = Gezogen(_dnd_state["paths"])
        _dnd_state["num_listeners"] += 1
    except Exception as e:  # noqa – andere pywebview-Fassung: dann wird wie früher kopiert
        logline("Reingezogene Clips: Pfade unbekannt (%r) – es wird kopiert" % e)


def gezogen_gruppe(files):
    """Alle Videos, die gerade zusammen ins Fenster gezogen wurden. Nur was wirklich gezogen wurde, nie ein Pfad aus der Anfrage:
    Mindestens eine Datei, die das Fenster nennt (Name + Größe), muss dabei sein."""
    try:
        from webview.dom import _dnd_state
        g = _dnd_state["paths"]
        if not isinstance(g, Gezogen) or time.time() - g.zeit > 30:
            return []
        da = [p for p in g.gruppe if p.lower().endswith(VID_EXT) and os.path.isfile(p)]
        if not {_zieh_key(os.path.basename(p), os.path.getsize(p)) for p in da} & {_zieh_key(n, s) for n, s in files}:
            return []
        g.gruppe = ()
        return da
    except Exception as e:  # noqa
        logline("Reingezogene Clips: %r" % e)
        return []


def _zieh_key(name, size):
    return unicodedata.normalize("NFC", name), size


OWN_FEHLER = []                    # was beim Vorbereiten schiefging – das Fenster holt es mit /api/own ab
_ZIEH_SEM = threading.Semaphore(2)     # zwei Clips gleichzeitig vorbereiten


def own_ziehen(files):
    """v2.65 – „nicht kopiert, sondern reingezogen“ (AirDrop landet in Downloads): Originale nach Reel-Clips verschieben.
    v2.89 – „nur 1 auf einmal“: alle sofort verschieben, vorbereitet wird im Hintergrund; das Fenster zeigt für jeden eine Kachel.
    files = [(Name, Größe)] aus dem Fenster → {"n", "von", "da": schon vorhandene Clips, "rest": Nummern, die das Fenster hochladen muss}."""
    pfade, d = gezogen_gruppe(files), own_inbox()
    logline("REINGEZOGEN: %d Dateien im Fenster, %d vom Finder" % (len(files), len(pfade)))
    keys = {_zieh_key(os.path.basename(p), os.path.getsize(p)) for p in pfade}
    res = {"n": 0, "von": [], "da": [], "rest": [i for i, (n, s) in enumerate(files) if _zieh_key(n, s) not in keys]}
    gesehen = set()
    for p in pfade:
        name, von = os.path.basename(p), os.path.dirname(p)
        drin = os.path.realpath(von) == os.path.realpath(d)
        try:
            digest = file_sha1(p)
            old = next((x for x in own_list() if x.get("sha1") == digest), None)
            if old and old.get("src_file") and os.path.isfile(os.path.join(d, old["src_file"])):
                res["da"].append(own_clip(old))          # liegt schon im Ordner, das zweite Exemplar bleibt, wo es ist
                continue
            if digest in gesehen:
                continue
            gesehen.add(digest)
            nm = name if drin else own_unique(d, name)
            if nm in OWN_BUSY:                           # der Ordner-Abgleich bereitet sie gerade vor, sie erscheint von selbst
                continue
            OWN_BUSY.add(nm)
            art = "drin" if drin else "kopieren"
            # Speicherkarte, externe Platte, Verknüpfung, eigener Datenordner: dort bleibt das Original
            if not drin and not os.path.islink(p) and os.stat(p).st_dev == os.stat(d).st_dev \
                    and not os.path.realpath(p).startswith(os.path.realpath(HOME) + os.sep):
                try:
                    os.rename(p, os.path.join(d, nm))
                    art = "verschoben"
                    logline("EIGENER CLIP verschoben: %s → %s" % (p, nm))
                    if os.path.basename(von) not in res["von"]:
                        res["von"].append(os.path.basename(von))
                except OSError as e:
                    logline("EIGENER CLIP verschieben ging nicht (%s): %s" % (name, e))
            res["n"] += 1
            threading.Thread(target=_zieh_lauf, args=(p, d, nm, art), daemon=True).start()
        except OSError as e:
            logline("EIGENER CLIP FEHLER %s: %s" % (name, e))
            OWN_FEHLER.append("„%s“ lässt sich nicht lesen." % name)
    return res


def _zieh_lauf(p, d, nm, art):
    """Eine reingezogene Datei im Hintergrund vorbereiten. Klappt es nicht, liegt das Original wieder am alten Ort."""
    name, ziel = os.path.basename(p), os.path.join(d, nm)
    with _ZIEH_SEM:
        try:
            if art == "kopieren":
                tmp = os.path.join(d, ".upload_%s%s" % (uuid.uuid4().hex[:8], os.path.splitext(nm)[1]))
                try:
                    shutil.copy2(p, tmp)
                    os.replace(tmp, ziel)
                finally:
                    if os.path.exists(tmp):
                        os.remove(tmp)
            e, dup = own_import(ziel, name, src_file=nm)
            if dup:
                with OWN_LOCK:
                    own_save([dict(x, src_file=nm) if x["id"] == e["id"] else x for x in own_list()])
            record_event({"type": "own_add", "id": e["id"], "dur": e["dur"], "term": e["term"], "dup": dup, "via": "gezogen"})
        except Exception as ex:
            logline("EIGENER CLIP FEHLER %s: %s" % (name, str(ex)[-300:]))
            OWN_FEHLER.append(str(ex) if isinstance(ex, UserError) else "„%s“ ließ sich nicht vorbereiten." % name)
            try:
                if art == "verschoben" and not os.path.exists(p):
                    os.rename(ziel, p)
                elif art == "kopieren" and os.path.exists(ziel):
                    os.remove(ziel)
            except OSError as e2:
                logline("EIGENER CLIP zurücklegen ging nicht (%s): %s" % (name, e2))
        finally:
            OWN_BUSY.discard(nm)


def own_watch():
    while True:
        quick = OWN_WAKE.is_set()
        OWN_WAKE.clear()
        try:
            own_scan(1 if quick else 3)
            own_farben()
        except Exception as e:
            logline("Ordner Reel-Clips: %r" % e)
        OWN_WAKE.wait(3)
