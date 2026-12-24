# ---------------------------------------------------------------- Neuer Bildmotor (v2.50, Vorbereitung)
# Bisher entstehen Vorschau (Browser) und fertiges Video (ffmpeg) auf zwei Wegen – daher sahen sie manchmal verschieden aus.
# Der neue Motor rechnet beides im Fenster auf dem Grafikchip (src/seite/skript/80_motor.js). Der Server liefert nur das
# Bilder-Verzeichnis der MP4 (kein Fremdpaket nötig) und packt am Ende Bild und Ton in eine Datei.
def _mp4_boxen(b, a, e):
    while a + 8 <= e:
        n, k = struct.unpack(">I4s", b[a:a + 8])
        h = 8
        if n == 1:
            n, h = struct.unpack(">Q", b[a + 8:a + 16])[0], 16
        elif n == 0:
            n = e - a
        if n < h or a + n > e:
            return
        yield k.decode("latin-1"), a + h, a + n
        a += n


def _mp4_moov(path):
    """Der Kopf der Datei (moov) – der Rest (mdat, evtl. Gigabytes) wird übersprungen."""
    size, a = os.path.getsize(path), 0
    with open(path, "rb") as f:
        while a + 8 <= size:
            f.seek(a)
            kopf = f.read(16)
            n, k = struct.unpack(">I4s", kopf[:8])
            h = 8
            if n == 1:
                n, h = struct.unpack(">Q", kopf[8:16])[0], 16
            elif n == 0:
                n = size - a
            if n < h:
                break
            if k == b"moov":
                f.seek(a + h)
                return f.read(n - h)
            a += n
    return None


def mp4_index(path):
    """Bilder-Verzeichnis der ersten Videospur: {w, h, codec, desc, fps, rot, s: [[Byte, Länge, Zeit in µs, Schlüsselbild], …]} in
    Dekodier-Reihenfolge. Zeiten wie im Player (Schnittliste „elst“ eingerechnet). None = kein lesbares MP4/MOV."""
    b = _mp4_moov(path)
    if not b:
        return None

    def kind(a, e, *weg):
        for k in weg:
            r = next(((x, y) for n, x, y in _mp4_boxen(b, a, e) if n == k), None)
            if not r:
                return None
            a, e = r
        return a, e

    def u32(p, n=1):
        return struct.unpack(">%dI" % n, b[p:p + 4 * n])

    mv = kind(0, len(b), "mvhd")
    mts = u32(mv[0] + (20 if b[mv[0]] else 12))[0] if mv else 1000
    for name, a, e in _mp4_boxen(b, 0, len(b)):
        if name != "trak":
            continue
        hd = kind(a, e, "mdia", "hdlr")
        if not hd or b[hd[0] + 8:hd[0] + 12] != b"vide":
            continue
        md, st, tk = kind(a, e, "mdia", "mdhd"), kind(a, e, "mdia", "minf", "stbl"), kind(a, e, "tkhd")
        ts = u32(md[0] + (20 if b[md[0]] else 12))[0]
        box = {k: x for k, x, _ in _mp4_boxen(b, *st)}
        ende = {k: y for k, _, y in _mp4_boxen(b, *st)}
        # Art des Videos + Startdaten für den Dekoder
        p = box["stsd"] + 8
        n, art = struct.unpack(">I4s", b[p:p + 8])
        art = art.decode("latin-1")
        w, h = struct.unpack(">HH", b[p + 32:p + 36])
        codec, desc = art, b""
        for k, x, y in _mp4_boxen(b, p + 86, p + n):
            if k == "avcC":
                desc, codec = b[x:y], "avc1.%02x%02x%02x" % tuple(b[x + 1:x + 4])
            elif k == "hvcC":
                desc, c = b[x:y], b[x + 1]
                komp = int("{:032b}".format(u32(x + 2)[0])[::-1], 2)
                enge = list(b[x + 6:x + 12])
                while enge and not enge[-1]:
                    enge.pop()
                codec = "%s.%s%d.%X.%s%d%s" % (art if art in ("hvc1", "hev1") else "hvc1", ["", "A", "B", "C"][c >> 6], c & 31, komp,
                                               "H" if c >> 5 & 1 else "L", b[x + 12], "".join(".%X" % i for i in enge))
        # Größen, Zeiten, Schlüsselbilder, Lage in der Datei
        x = box["stsz"]
        fest, anz = u32(x + 4, 2)
        gr = [fest] * anz if fest else list(u32(x + 12, anz))
        dts, t, x = [], 0, box["stts"]
        for i in range(u32(x + 4)[0]):
            c, d = u32(x + 8 + 8 * i, 2)
            for _ in range(c):
                dts.append(t)
                t += d
        pts = dts[:]
        if "ctts" in box:
            x, j = box["ctts"], 0
            for i in range(u32(x + 4)[0]):
                c, d = struct.unpack(">Ii", b[x + 8 + 8 * i:x + 16 + 8 * i])
                for _ in range(c):
                    if j < len(pts):
                        pts[j] += d
                    j += 1
        key = set(range(anz))
        if "stss" in box:
            x = box["stss"]
            key = {i - 1 for i in u32(x + 8, u32(x + 4)[0])}
        if "co64" in box:
            x = box["co64"]
            bl = struct.unpack(">%dQ" % u32(x + 4)[0], b[x + 8:ende["co64"]][:8 * u32(x + 4)[0]])
        else:
            x = box["stco"]
            bl = u32(x + 8, u32(x + 4)[0])
        x = box["stsc"]
        sc = [u32(x + 8 + 12 * i, 2) for i in range(u32(x + 4)[0])] + [(len(bl) + 1, 0)]
        off, j = [], 0
        for (von, je), (bis, _) in zip(sc, sc[1:]):
            for c in range(von - 1, min(bis - 1, len(bl))):
                q = bl[c]
                for _ in range(je):
                    if j < anz:
                        off.append(q)
                        q += gr[j]
                        j += 1
        # Schnittliste: leerer Anfang schiebt nach hinten, Startzeit im Material nach vorn
        vor = 0
        el = kind(a, e, "edts", "elst")
        if el:
            v1, x = b[el[0]], el[0] + 8
            for i in range(u32(el[0] + 4)[0]):
                d, m = struct.unpack(">Qq", b[x:x + 16]) if v1 else struct.unpack(">Ii", b[x:x + 8])
                x += 20 if v1 else 12
                if m < 0:
                    vor += d / float(mts)
                else:
                    vor -= m / float(ts)
                    break
        ma = struct.unpack(">4i", b[tk[0] + (52 if b[tk[0]] else 40):][:8] + b[tk[0] + (64 if b[tk[0]] else 52):][:8])
        rot = int(round(math.degrees(math.atan2(ma[1], ma[0])))) % 360
        n = min(len(off), len(pts), len(gr))
        if not n:
            return None
        ord_ = sorted(pts[:n])
        fps = (n - 1) * ts / float(ord_[-1] - ord_[0]) if n > 1 and ord_[-1] > ord_[0] else 30.0
        return {"w": w, "h": h, "codec": codec, "desc": base64.b64encode(desc).decode(), "fps": round(fps, 4), "rot": rot, "n": n,
                "s": [[off[i], gr[i], int(round((pts[i] / float(ts) + vor) * 1e6)), int(i in key)] for i in range(n)]}
    return None


def motor_dir():
    d = os.path.join(TMP, "motor")
    os.makedirs(d, exist_ok=True)
    return d


def motor_material():
    """Womit der Test läuft: deine letzten Aufnahmen, sonst fertige Videos, sonst ein erzeugtes Testbild."""
    c = []
    for f in os.listdir(SONGS):
        if f.endswith(".json") and not f.endswith(".beats.json") and os.path.isfile(os.path.join(SONGS, f[:-5])):
            if load_json(os.path.join(SONGS, f), {}).get("mini"):
                c.append((1, os.path.getmtime(os.path.join(SONGS, f[:-5])), "/song/", os.path.join(SONGS, f[:-5]), "Aufnahme"))
    c += [(0, os.path.getmtime(os.path.join(OUT, f)), "/v/", os.path.join(OUT, f), "fertiges Video") for f in os.listdir(OUT) if f.endswith(".mp4")]
    res = []
    for _, _, weg, p, art in sorted(c, reverse=True)[:12]:
        try:
            ix = mp4_index(p)
        except (struct.error, KeyError, IndexError, OSError) as e:
            logline("MOTOR: %s nicht lesbar (%r)" % (art, e))
            continue
        if ix and ix["desc"] and ix["n"] >= 90:
            res.append({"url": weg + urllib.parse.quote(os.path.basename(p)), "art": art, "ix": ix})
        if len(res) == 2:
            break
    p = os.path.join(motor_dir(), "testbild.mp4")
    if not os.path.isfile(p):
        run_ff(["-f", "lavfi", "-i", "testsrc2=s=1080x1350:r=30:d=8", "-vf", "noise=alls=12:allf=t", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "18", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", p])
    res.append({"url": "/motor/testbild.mp4", "art": "Testbild", "ix": mp4_index(p)})
    return res


def motor_mux(roh, fps, name="test.mp4"):
    """H.264-Bilder aus dem Fenster (Annex B) → MP4, ohne neu zu rechnen."""
    d = motor_dir()
    h, out = os.path.join(d, "roh.h264"), os.path.join(d, os.path.basename(name))
    with open(h, "wb") as f:
        f.write(roh)
    run_ff(["-r", "%.5f" % fps, "-f", "h264", "-i", h, "-c:v", "copy", "-bsf:v", "h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1",
            "-movflags", "+faststart", out])
    os.remove(h)
    return {"url": "/motor/" + os.path.basename(out), "ix": mp4_index(out)}


def mac_info():
    d = {"macos": (platform.mac_ver()[0] or platform.platform()), "bauart": platform.machine()}
    if sys.platform == "darwin":
        for k, s in (("chip", "machdep.cpu.brand_string"), ("ram", "hw.memsize")):
            r = subprocess.run(["sysctl", "-n", s], capture_output=True, text=True)
            d[k] = r.stdout.strip()
        d["ram"] = "%d GB" % round(int(d["ram"] or 0) / 1024.0 ** 3)
    return d


def motor_merken(r):
    """Ergebnis ins Log und in die Einstellungen – so steht es im Bericht für Claude."""
    r = dict(r, zeit=time.strftime("%Y-%m-%d %H:%M"), mac=mac_info(), version=VERSION)
    logline("MOTOR-TEST: " + json.dumps(r, ensure_ascii=False)[:6000])
    c = load_json(CFG, {})
    c["motor_test"] = r
    save_json(CFG, c)


def motor_md():
    r = load_json(CFG, {}).get("motor_test")
    out = "\n## Test des neuen Bildmotors\n```json\n%s\n```\n" % json.dumps(r, ensure_ascii=False, indent=1) if r else ""
    try:                                                    # v2.51: wie Vorschau und Export wirklich gelaufen sind (Tempo, Rückfälle, Masken)
        with open(LOGFILE, encoding="utf-8", errors="replace") as f:
            z = [t.rstrip()[:700] for t in f if re.search(r" (MOTOR|MASKEN|Masken|EVENT mini_motor)\b(?!-TEST)", t)][-60:]
    except OSError:
        z = []
    return out + ("\n## Neuer Bildmotor im Einsatz\n```\n%s\n```\n" % "\n".join(z) if z else "")
