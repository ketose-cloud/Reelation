# ---------------------------------------------------------------- Mini auf dem neuen Bildmotor (v2.51)
# Vorschau und Export rechnen dasselbe im Fenster (skript/81_motor_effekte.js, 82_motor_mini.js). Der Server liefert dafür: das
# Bilder-Verzeichnis der Aufnahme, die Personen-Masken (einmal gerechnet, danach für jeden Effekt, jede Farbe und den Export da),
# den Text als fertige Bild-Ebenen (text_ebenen – derselbe Code wie beim Einbrennen) und packt am Ende Bild + Ton zusammen.
MASKE = {"will": None, "lauf": None, "fehler": "", "nr": 0}
MASKE_DA = {}                                               # Schlüssel → {Bildnummer: Lage der Person, Farben}
MASKE_LOCK = threading.Lock()


def motor_aufnahme(sid):
    """Alles, was das Fenster zum Lesen der Aufnahme braucht."""
    rec = os.path.join(SONGS, os.path.basename(sid))
    pr = media_probe(rec) if os.path.isfile(rec) else None
    ix = mp4_index(rec) if pr else None
    if not ix or not ix["desc"]:
        return {"error": "nicht direkt lesbar"}
    if (ix["w"], ix["h"]) != (pr[0], pr[1]) or ix["rot"] != pr[4] % 360 and (360 - ix["rot"]) % 360 != pr[4] % 360:
        return {"error": "Bildmaße passen nicht"}           # z. B. nicht-quadratische Pixel → alter Weg
    f = media_fps(rec)
    return {"ix": ix, "fps": f[1], "fpsT": f[0]}


def maske_ordner(key):
    d = os.path.join(motor_dir(), "m_" + key)
    if key not in MASKE_DA:
        os.makedirs(d, exist_ok=True)
        da = {}
        try:
            with open(os.path.join(d, "info.jsonl"), encoding="utf-8") as f:
                for z in f:
                    i, x = json.loads(z)
                    if os.path.isfile(os.path.join(d, "%d.z" % i)):
                        da[i] = x
        except (OSError, ValueError):
            pass
        MASKE_DA[key] = da
    return d


def maske_auftrag(b):
    """Welche Bilder eine Maske brauchen. b["teile"] = je Clip {rec, crop, runs: Stücke in Reihenfolge}, W×H = fertige Größe.
    Läuft im Hintergrund; ein neuer Auftrag löst den alten ab."""
    W, H, teile = int(b["w"]), int(b["h"]), []
    for x in (b.get("teile") or [])[:40]:
        rec = os.path.join(SONGS, os.path.basename(str(x.get("rec") or "")))
        pr = media_probe(rec) if os.path.isfile(rec) else None
        if not pr:
            return {"error": "Video nicht gefunden."}
        sw, sh = (pr[1], pr[0]) if pr[4] in (90, 270) else (pr[0], pr[1])
        crop, rot = mini_rahmen(x.get("crop"), sw, sh)
        crop = crop or (sw // 2 * 2, sh // 2 * 2, 0, 0)
        key = hashlib.sha1(repr((os.path.basename(rec), os.path.getsize(rec), crop, round(rot, 2), W, H, 1)).encode()).hexdigest()[:14]
        runs = [[int(i) for i in r][:20000] for r in (x.get("runs") or [])[:300] if r]
        teile.append({"key": key, "rec": rec, "crop": crop, "rot": rot, "W": W, "H": H, "runs": runs})
    with MASKE_LOCK:
        for x in teile:
            maske_ordner(x["key"])
            os.utime(os.path.join(motor_dir(), "m_" + x["key"]))
        MASKE["nr"] += 1
        MASKE["will"] = {"teile": teile, "nr": MASKE["nr"]}
        MASKE["fehler"] = ""
        if not (MASKE["lauf"] and MASKE["lauf"].is_alive()):
            MASKE["lauf"] = threading.Thread(target=maske_lauf, daemon=True)
            MASKE["lauf"].start()
    alle = {(x["key"], i) for x in teile for r in x["runs"] for i in r}
    return {"keys": [x["key"] for x in teile], "da": sum(1 for k, i in alle if i in MASKE_DA.get(k, {})), "von": len(alle), "fehler": MASKE["fehler"]}


def maske_offen(w):
    """Das nächste Stück, dem noch Masken fehlen: (Clip, Bilder) oder None."""
    for x in (w or {}).get("teile") or []:
        da = MASKE_DA.get(x["key"], {})
        for r in x["runs"]:
            if any(i not in da for i in r):
                return x, r
    return None


def maske_lauf():
    try:
        while True:
            w = MASKE["will"]
            t = maske_offen(w)
            if t is None:
                with MASKE_LOCK:
                    if MASKE["will"] is w:
                        MASKE["lauf"] = None
                        break
                continue
            maske_stueck(w, *t)
    except Exception as e:  # noqa
        import traceback
        logline("MASKEN FEHLER: " + traceback.format_exc()[-700:])
        MASKE["fehler"], MASKE["lauf"] = str(e)[:200] or "ging nicht", None


def maske_info(m, bild):
    """Was die Effekte über die Gestalt wissen müssen: oben/unten, Mitte (0..1) und die zwei Farben der Szene (Nachzieher)."""
    np = lazy_import("numpy", ["numpy"])
    H, W = m.shape
    ys, xs = np.nonzero(m[::4, ::4] > 0.5)
    d = {"y0": 0.0, "y1": 1.0, "cx": 0.5, "cy": 0.5, "da": bool(len(ys))}
    if len(ys):
        zl = np.nonzero(m.max(1) > 0.5)[0]
        d.update(y0=round(float(zl[0]) / H, 4), y1=round(float(zl[-1]) / H, 4), cx=round(float(xs.mean()) * 4 / W, 4), cy=round(float(ys.mean()) * 4 / H, 4))
    d["pal"] = [[round(float(v), 4) for v in z] for z in fx_palette(bild[::4, ::4].astype(np.float32) / 255.0, m[::4, ::4])]
    return d


def maske_stueck(auftrag, w, run):
    """Ein Stück ohne harten Schnitt der Reihe nach (das Netz merkt sich die Bilder davor). Bricht ab, sobald etwas anderes dran ist."""
    np = lazy_import("numpy", ["numpy"])
    key, d = w["key"], maske_ordner(w["key"])
    da, W, H = MASKE_DA[key], w["W"], w["H"]
    zeit = sorted(s[2] for s in mp4_index(w["rec"])["s"])
    p0 = next(k for k, i in enumerate(run) if i not in da)
    soll = [i for i in run[max(0, p0 - 8):] if 0 <= i < len(zeit)]      # 8 Bilder Anlauf, wenn der Anfang schon da ist
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", w["rec"]], capture_output=True).stderr.decode("utf-8", "ignore")
    st = re.search(r"start: (-?[\d.]+)", r)
    i = soll[0]
    halb = (zeit[i] - zeit[i - 1]) / 2e6 if i else 0.0
    rd = subprocess.Popen([FFMPEG, "-v", "error", "-ss", "%.5f" % max(0.0, zeit[i] / 1e6 - halb - (float(st.group(1)) if st else 0.0)), "-i", w["rec"], "-an", "-vf",
                           "%s,scale=%d:%d:flags=lanczos,setsar=1,setpts=N/(30*TB)" % (crop_chain(*w["crop"], w["rot"]), W, H), "-r", "30",
                           "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    matte, will, n, t0 = Matte(lambda m, *a: logline(m)), set(soll), 0, time.time()
    try:
        with open(os.path.join(d, "info.jsonl"), "a", encoding="utf-8") as log:
            while i <= soll[-1]:
                buf = rd.stdout.read(W * H * 3)
                if len(buf) < W * H * 3:
                    for q in soll:                          # Video zu Ende: die letzten Bilder bekommen die letzte Maske
                        if q >= i and q not in da and da:
                            letzte = max(da)
                            shutil.copyfile(os.path.join(d, "%d.z" % letzte), os.path.join(d, "%d.z" % q))
                            da[q] = da[letzte]
                    break
                if i in will:
                    bild = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
                    m = matte(bild)
                    if i not in da:
                        p = os.path.join(d, "%d.z" % i)
                        with open(p + ".neu", "wb") as f:
                            f.write(zlib.compress((m * 255 + 0.5).astype(np.uint8).tobytes(), 1))
                        os.replace(p + ".neu", p)
                        info = maske_info(m, bild)
                        log.write(json.dumps([i, info]) + "\n")
                        log.flush()
                        da[i] = info
                        n += 1
                i += 1
                v = MASKE["will"]
                if v is not auftrag:                        # neuer Auftrag: weiter, wenn dieses Stück noch gebraucht wird
                    if not any(x["key"] == key and run in x["runs"] for x in v["teile"]):
                        break
                    auftrag = v
    finally:
        rd.kill()
        rd.wait()
        if n:
            logline("Masken: %d Bilder in %.1f s (%d×%d)" % (n, time.time() - t0, W, H))


def maske_paket(key, idx):
    """Mehrere Masken auf einmal: Länge des Kopfs (4 Byte), Kopf als JSON [[Nr., Bytes, Lage], …], dann die Daten."""
    if not re.fullmatch(r"[0-9a-f]{14}", key or ""):
        return None
    d, da = maske_ordner(key), MASKE_DA[key]
    kopf, teile = [], []
    for i in idx[:64]:
        if i in da:
            try:
                with open(os.path.join(d, "%d.z" % i), "rb") as f:
                    x = f.read()
            except OSError:
                da.pop(i, None)
                continue
            kopf.append([i, len(x), da[i]])
            teile.append(x)
    k = json.dumps(kopf).encode()
    return struct.pack(">I", len(k)) + k + b"".join(teile)


def motor_putzen(art, bleiben=3):
    """Zwischendateien des Motors: nur die neuesten Ordner je Art behalten."""
    d = motor_dir()
    o = sorted((os.path.join(d, f) for f in os.listdir(d) if f.startswith(art)), key=os.path.getmtime, reverse=True)
    for p in o[bleiben:]:
        MASKE_DA.pop(os.path.basename(p)[2:], None)
        shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else os.remove(p)


def motor_text(b, src=None, stand=None):
    """Der ganze Text als Bild-Ebenen fürs Fenster. bg = kleine Bilder aus der Vorschau (54 px breit, 3/s) für den Lesbarkeits-Test."""
    from PIL import Image
    W, H, seed = int(b["w"]), int(b["h"]), int(b.get("seed") or 1)
    caps, style = clean_caps(b.get("captions"), words=True), b.get("style") if src else mini_stil(b.get("style"))
    roh, bw, bh = base64.b64decode(b.get("bg") or ""), int(b.get("bw") or 54), int(b.get("bh") or 1)
    key = hashlib.sha1(repr((W, H, seed, caps, sorted(style.items(), key=str), [src, os.path.getmtime(src)] if src else hashlib.sha1(roh).hexdigest(), VERSION)).encode()).hexdigest()[:14]
    d = os.path.join(motor_dir(), "t_" + key)
    fertig = os.path.join(d, "ebenen.json")
    if os.path.isfile(fertig):
        os.utime(d)
        return load_json(fertig, {})
    os.makedirs(d, exist_ok=True)
    t0, eb, info = time.time(), [], {}
    if caps:
        eb, info = text_ebenen(caps, style, W, H, seed, d, lambda: bg_frames(src, W, H) if src else bg_aus(roh, bw, bh, 3) if roh else None, stand)
    out = []

    def bild(p):                                            # auf die Tinte zuschneiden: weniger Speicher auf dem Grafikchip
        im = Image.open(p)
        bb = im.getchannel("A").getbbox() if im.mode == "RGBA" else (0, 0) + im.size
        bb = bb or (0, 0, 2, 2)
        if (bb[2] - bb[0]) * (bb[3] - bb[1]) < 0.9 * im.size[0] * im.size[1]:
            im.crop(bb).save(p, compress_level=1)
        else:
            bb = (0, 0) + im.size
        return ["/motor/t_%s/%s" % (key, os.path.basename(p)), bb[0], bb[1], bb[2] - bb[0], bb[3] - bb[1]]
    alle = list(dict.fromkeys(p for x in eb for p in [f_ for f_, _ in x["seq"]] + ([x["ende"]] if x.get("ende") else [])))
    masse = dict(zip(alle, nebenher([lambda p=p: bild(p) for p in alle], stand and (lambda n: stand(0)))))
    for x in eb:
        t, st = 0.0, []
        for f_, d_ in x["seq"]:
            st.append([round(t, 4)] + masse[f_])
            t += max(0.02, d_)
        if x["stufen"] and x.get("ende") and x["ende"] != x["seq"][-1][0]:
            st.append([round(t, 4)] + masse[x["ende"]])
        out.append({"a": round(x["a"], 4), "b": round(x["b"], 4), "x": x["x"], "y": x["y"], "st": st, "flash": x.get("flash"),
                    "jit": 1 if x.get("jit") else 0, "sway": 1 if x.get("sway") else 0, "offs": x.get("offs") or []})
    r = {"key": key, "eb": out, "boosted": info.get("boosted", 0), "seed": seed}
    save_json(fertig, r)
    motor_putzen("t_", 4)
    logline("MOTOR Text: %d Ebenen, %d Bilder in %.1f s (%s)" % (len(out), len(masse), time.time() - t0, style.get("look")))
    return r


def mini_stil(style):
    style = dict(style or {})
    return style if style.get("look") else {"look": "film", "color": "auto", "size": 1.0, "pos": "untertitel", "contrast": "auto", "anim": "aus"}


def motor_lut(name):
    """Film-Farben für den Grafikchip: Kantenlänge (4 Byte), dann N³×3 float32, Rot läuft am schnellsten (wie in der .cube)."""
    np = lazy_import("numpy", ["numpy"])
    p = film_lut(name)
    n, z = 0, []
    for t in open(p, encoding="utf-8", errors="ignore"):
        if t.startswith("LUT_3D_SIZE"):
            n = int(t.split()[1])
        elif re.match(r"\s*-?[\d.]", t):
            z.append([float(v) for v in t.split()[:3]])
    return struct.pack("<I", n) + np.asarray(z, "<f4").tobytes()


def motor_farbe(rid, soll):
    """Farbprobe: stehen in der H.264-Datei genau die Zahlen, die das Fenster geschickt hat (Rec. 709, begrenzter Bereich)?"""
    np = lazy_import("numpy", ["numpy"])
    p = os.path.join(motor_dir(), os.path.basename(rid))
    r = subprocess.run([FFMPEG, "-v", "error", "-f", "h264", "-i", p, "-f", "rawvideo", "-"], capture_output=True)
    os.remove(p)
    w, h = 326, 160                                          # krumme Breite: Safari verschob dort die Zeilen (v2.78)
    n = w * h * 3 // 2
    a = np.frombuffer(r.stdout[4 * n:5 * n], np.uint8).astype(float)
    if len(a) != n:
        return {"ok": False, "ab": 255.0}
    Y, U, V = a[:w * h].reshape(h, w), a[w * h:w * h * 5 // 4].reshape(h // 2, w // 2), a[w * h * 5 // 4:].reshape(h // 2, w // 2)
    ab = 0.0
    for i, z in enumerate(soll):
        x, y = i % 4 * 40, i // 4 * 40
        ist = Y[2 * y + 20:2 * y + 60, 2 * x + 20:2 * x + 60].mean(), U[y + 10:y + 30, x + 10:x + 30].mean(), V[y + 10:y + 30, x + 10:x + 30].mean()
        ab = max([ab] + [abs(p_ - q_) for p_, q_ in zip(ist, z)])
    return {"ok": bool(soll and ab < 3.0), "ab": round(float(ab), 2)}


def motor_probe(datei, mo, fps):
    """Zeigt die fertige Datei dasselbe wie die Vorschau? Größte mittlere Abweichung (0–255) aus drei kleinen Bildern, dazu die Bildzahl."""
    np = lazy_import("numpy", ["numpy"])
    pr = mo.get("probe") or {}
    w, h, ab = int(pr.get("w") or 54), int(pr.get("h") or 0), 0.0
    for n, b in pr.get("b") or []:
        r = subprocess.run([FFMPEG, "-v", "error", "-i", datei, "-an", "-vf", "select=eq(n\\,%d),scale=%d:%d:flags=area,format=rgb24" % (int(n), w, h),
                            "-frames:v", "1", "-f", "rawvideo", "-"], capture_output=True).stdout
        soll = np.frombuffer(base64.b64decode(b), np.uint8).astype(float)
        if len(r) != len(soll):
            return 255.0
        d = (np.frombuffer(r, np.uint8).astype(float) - soll).reshape(h, w, 3)[:h // 6 * 6, :w // 6 * 6]
        ab = max(ab, float(np.abs(d.reshape(h // 6, 6, w // 6, 6, 3).mean((1, 3))).mean()))        # Flächen vergleichen, keine feinen Kanten
    d = media_probe(datei)
    return ab if d and abs(d[2] - int(mo["n"]) / fps) < 0.15 else 255.0


def mini_motor(job):
    """Das Bild kommt fertig gerechnet aus dem Fenster (H.264, einmal ohne und einmal mit Text) – hier nur Ton dazu und ablegen."""
    o, mo = job.opts, job.opts["motor"]
    rec = os.path.join(SONGS, os.path.basename(str(o.get("rec") or "")))
    song = o.get("song") or {}
    sp = os.path.join(SONGS, os.path.basename(str(song.get("id") or "")))
    roh = [os.path.join(motor_dir(), os.path.basename(str(mo.get(k) or ""))) for k in ("ohne", "mit")]
    if not os.path.isfile(rec) or not os.path.isfile(sp) or not os.path.isfile(roh[0]):
        raise UserError("Aufnahme oder Song fehlt.")
    fps, dur = media_fps(rec), media_probe(rec)[2]
    n = int(mo["n"])
    L, s0 = n / fps[1], float(song.get("start") or 0)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    name = "%s_mini_%s_1.mp4" % (slug(re.sub(r"^\d{8}-\d{6}_", "", os.path.splitext(os.path.basename(rec))[0])), stamp)
    out = os.path.join(OUT, name)
    base, meta = base_paths(out)
    job.say("Ton dazu …", 92)
    qs = mini_quellen(o)
    aud = mini_edl(o.get("aud"), dur)
    pre = ["-r", fps[0], "-f", "h264", "-i"]
    copy = ["-c:v", "copy", "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=%d"
            % (1 if mo.get("voll") else 0), "-c:a", "aac", "-b:a", "256k", "-t", "%.3f" % L, "-movflags", "+faststart"]
    if os.path.basename(rec) == os.path.basename(sp):
        fc = ";".join(mini_ton_graph([(a, b) for a, b, *_ in aud] or [(s0, s0 + L)], L))
        run_ff(pre + [roh[0], "-i", sp, "-filter_complex", fc, "-map", "0:v", "-map", "[aud]"] + copy + [base])
    else:
        run_ff(pre + [roh[0], "-ss", "%.3f" % s0, "-t", "%.3f" % L, "-i", sp, "-map", "0:v", "-map", "1:a", "-af", mini_ton(L)] + copy + [base])
    ab = motor_probe(base, mo, fps[1])
    if ab > 10:
        os.remove(base)
        raise RuntimeError("Datei passt nicht zur Vorschau (Abweichung %.1f)" % ab)
    if mo.get("mit") and os.path.isfile(roh[1]):
        run_ff(pre + [roh[1], "-i", base, "-map", "0:v", "-map", "1:a", "-c:v", "copy"] + copy[2:4] + ["-c:a", "copy", "-movflags", "+faststart", out])
    else:
        shutil.copyfile(base, out)
    for p in roh:
        if os.path.isfile(p):
            os.remove(p)
    edl = mini_edl(o.get("edl"), [q["dur"] for q in qs])
    style = mini_stil(o.get("capstyle"))
    save_json(meta, {"mini": {"rec": os.path.basename(rec), "clips": list(dict.fromkeys(os.path.basename(q["rec"]) for q in qs)), "song": song, "segs": [[a, b, False] for a, b, *_ in edl], "sync": bool(o.get("sync")), "fmt": o.get("fmt"),
                              "grade": o.get("grade") or "original", "move": o.get("move"), "fps": round(fps[1], 3), "motor": 1},
                     "captions": o.get("captions") or [], "capstyle": style, "lofi": "aus", "seed": int(mo.get("seed") or 1)})
    a0, (bw, bh) = edl[0][0] if edl else 0.0, video_size(base)
    job.files.append({"file": name, "name": "Video 1", "label": "ab %s im Video%s" % (fmt_t(a0), " · lippensynchron" if o.get("sync") else ""), "a": a0})
    job.file = name
    record_event({"type": "mini", "rec": os.path.basename(rec), "song": song.get("id"), "L": round(L, 2), "fmt": o.get("fmt"), "motor": 1,
                  "at": a0, "synced": int(bool(o.get("sync"))), "videos": 1, "capstyle": style.get("look")})
    logline("MOTOR Export: %s" % json.dumps(dict(mo.get("info") or {}, abweichung=round(ab, 2)), ensure_ascii=False)[:600])
    ebenen_fertig(job, out, qs, edl, fps[1], fps[0], n, bw, bh, int(mo.get("seed") or 1))
    job.say("Fertig: 1 Video", 100)
