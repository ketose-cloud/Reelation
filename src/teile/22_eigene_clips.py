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
    u = "/own/" + urllib.parse.quote(e["file"])
    return {"id": e["id"], "dur": e["dur"], "var": [[e["w"], e["h"], u]], "term": e.get("term") or "eigener Clip",
            "src": e.get("src") or "Eigener Clip", "page": "Datei: " + (e.get("name") or e["file"]),
            "thumb": "/own/" + urllib.parse.quote(e["thumb"]) if e.get("thumb") else "",
            "preview": "/own/" + urllib.parse.quote(e["prev"]) if e.get("prev") else u, "own": True, "guess": bool(e.get("guess"))}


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
# „optimierten Medien/Proxys“ in Schnittprogrammen: H.264, 8 Bit, Rec.709 (SDR), höchstens 1440 px an der kurzen Seite (reicht für
# 1350×1080 und 1080×1920 mit Ausschnitt), Ton AAC. Danach läuft alles wie mit Handy-Videos; das Ergebnis hat die normale Größe.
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


def sdr_chain(col):
    """ffmpeg-Filter: HDR (HLG/PQ) → SDR Rec.709. Mit zscale echte Tonwert-Abbildung (HLG: mobius, PQ: hable), sonst Näherung."""
    if not col.get("hdr"):
        return "colorspace=all=bt709:iall=bt2020:format=yuv420p" if col.get("bt2020") else ""
    tin = "arib-std-b67" if col["hdr"] == "hlg" else "smpte2084"
    if ff_has("filters", "zscale"):
        return ("zscale=tin=%s:min=bt2020nc:pin=bt2020:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
                "tonemap=tonemap=%s:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" % (tin, "mobius" if col["hdr"] == "hlg" else "hable"))
    return "colorspace=all=bt709:iall=bt2020:itrc=bt2020-10:format=yuv420p"     # HLG ist SDR-verträglich – Farben grob umrechnen


def h264_args(q="hq"):
    """Schnellster gute Encoder: Apple-Chip (videotoolbox) wenn da, sonst x264."""
    if ff_has("encoders", "h264_videotoolbox"):
        return ["-c:v", "h264_videotoolbox", "-b:v", "26M" if q == "hq" else "12M", "-allow_sw", "1"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16" if q == "hq" else "18"]


def ff_h264(pre, post, q="hq"):
    """ffmpeg mit H.264 – erst Apple-Chip-Encoder, wenn der scheitert, x264."""
    try:
        run_ff(pre + h264_args(q) + post)
    except Exception as e:
        if "videotoolbox" not in " ".join(h264_args(q)):
            raise
        logline("videotoolbox ging nicht (%s) – nehme x264" % str(e)[-200:])
        run_ff(pre + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16" if q == "hq" else "18"] + post)


def rec_prepare(src, dst, short=1440, audio=True, say=None):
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
    vf = ",".join(x for x in (sdr_chain(col), "scale=%d:%d:flags=lanczos" % (W, H), "setsar=1", "format=yuv420p") if x)
    desc = "%s %d×%d%s%s → H.264 %d×%d" % (codec.upper() if codec != "prores" else "ProRes", sw, sh,
                                          " %d Bit" % col["bits"] if col.get("bits", 8) > 8 else "",
                                          " " + col["hdr"].upper() if col.get("hdr") else "", W, H)
    if say:
        say("Wandle um: %s …" % desc)
    t0 = time.time()
    args = ["-i", src, "-map", "0:v:0"] + (["-map", "0:a:0?"] if audio else []) + ["-vf", vf]
    tail = (["-c:a", "aac", "-b:a", "256k"] if audio else ["-an"]) + ["-movflags", "+faststart",
                                                                       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", dst]
    ff_h264(args, tail)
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


def own_import(tmp, name, src_file=None):
    """Datei vorbereiten: aufrecht drehen, höchstens 2560 px, H.264 ohne Ton, Vorschau + Standbild. Das Original (src_file im
    Ordner Reel-Clips) bleibt unangetastet. → (Eintrag, schon_da) – gleicher Inhalt schon da → der alte Eintrag."""
    os.makedirs(OWN, exist_ok=True)
    digest = file_sha1(tmp)
    with OWN_LOCK:
        old = next((x for x in own_list() if x.get("sha1") == digest), None)
    if old and os.path.isfile(os.path.join(OWN, old["file"])):
        return old, True
    info = media_probe(tmp)
    if not info or info[2] < 0.5:
        raise UserError("„%s“ kann ich nicht als Video lesen." % name)
    w, h, dur, codec, rot = info
    cid = "own_" + digest[:12]
    dst = os.path.join(OWN, cid + ".mp4")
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
            vf = ",".join(x for x in (sdr_chain(col), "scale=%d:%d:flags=lanczos,setsar=1,format=yuv420p" % (W, H)) if x)
            ff_h264(["-i", tmp, "-map", "0:v:0", "-vf", vf], ["-an", "-movflags", "+faststart", dst])
    except Exception:
        try:
            os.remove(dst)
        except OSError:
            pass
        raise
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
    term, guess = name_term(name), False
    if not term:
        term, guess = clip_guess(dst, dur), True
    src = "Pexels (selbst geladen)" if "pexels" in name.lower() else "Pixabay (selbst geladen)" if "pixabay" in name.lower() else "Eigener Clip"
    e = {"id": cid, "file": os.path.basename(dst), "prev": pv if os.path.isfile(os.path.join(OWN, pv)) else "",
         "thumb": th if os.path.isfile(os.path.join(OWN, th)) else "", "w": W, "h": H, "dur": round(dur, 2),
         "term": term or "eigener Clip", "guess": guess, "name": os.path.basename(name)[:120], "src": src, "sha1": digest,
         "added": time.strftime("%Y-%m-%d %H:%M"), "t": time.time(), "src_file": src_file}
    with OWN_LOCK:
        lst = [x for x in own_list() if x["id"] != cid]
        own_save([e] + lst)
    logline("EIGENER CLIP: %s → %s (%dx%d, %.1f s, „%s“%s)" % (name, e["file"], W, H, dur, e["term"], ", Bild-KI geraten" if guess else ""))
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
    known = {e.get("src_file") for e in own_list()}
    for f, st in sorted(files.items(), key=lambda x: x[1].st_mtime):
        key = (f, st.st_size)
        if f in known or f in OWN_BUSY or key in OWN_SKIP:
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


def own_unique(d, name):
    base, ext = os.path.splitext(os.path.basename(name) or "clip.mp4")
    nm, k = base + (ext or ".mp4"), 2
    while os.path.exists(os.path.join(d, nm)):
        nm, k = "%s %d%s" % (base, k, ext or ".mp4"), k + 1
    return nm


def own_watch():
    while True:
        quick = OWN_WAKE.is_set()
        OWN_WAKE.clear()
        try:
            own_scan(1 if quick else 3)
        except Exception as e:
            logline("Ordner Reel-Clips: %r" % e)
        OWN_WAKE.wait(3)
