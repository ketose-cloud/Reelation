# ---------------------------------------------------------------- Datamosh (v2.71)
# Nachricht 25.12.: „will ich unbedingt haben“ (Beispiel: supermosh.github.io, GPL → nichts daraus übernommen, die Technik selbst gebaut).
# Echtes Datamoshing, kein Filter: Ein Video speichert nur selten ganze Bilder, dazwischen steht nur, wohin sich die Blöcke bewegen. Fehlt an
# einem Schnitt das ganze Bild, schiebt die Bewegung der neuen Einstellung die Pixel der alten („Schmelzen“). Wird ein Bewegungs-Bild
# wiederholt, zieht es Schlieren („Ziehen“). Gerechnet wird mit MPEG-4 aus ffmpeg: Einstellung kodieren, Bilder umsortieren, wieder dekodieren.
MOSH_ARTEN = ("beides", "schmelzen", "ziehen")   # die erste gilt, wenn nichts gewählt ist: Schmelzen allein sieht man bei einer Aufnahme am Stück kaum
MOSH_STUFEN = {"drop": "am Drop", "oft": "öfter", "voll": "immer"}
MOSH_KURZ = 544             # kurze Seite beim Rechnen: Blöcke sind im fertigen Bild doppelt so groß, das Bild fließt statt zu bröseln
MOSH_VER = 1                # hochzählen, wenn sich das Aussehen ändert (gemerkte Mini-Stücke rechnen dann neu)


def mosh_mass(W, H):
    k = MOSH_KURZ / float(min(W, H))
    return max(16, int(round(W * k / 16)) * 16), max(16, int(round(H * k / 16)) * 16)


def _mosh_roh(ein, vf, w, h, n, q):
    """Bilder als MPEG-4-Rohstrom: ein ganzes Bild, danach nur noch Bewegung."""
    r = subprocess.run([FFMPEG, "-v", "error"] + ein + ["-an", "-vf", (vf + "," if vf else "") + "scale=%d:%d:flags=area,setsar=1,format=yuv420p" % (w, h),
                        "-frames:v", str(n), "-c:v", "mpeg4", "-q:v", str(q), "-bf", "0", "-g", "9999", "-strict", "-2",
                        "-sc_threshold", "1000000000", "-threads", "1", "-f", "m4v", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode or not r.stdout:
        raise RuntimeError("Datamosh: " + r.stderr.decode("utf-8", "ignore")[-300:])
    return r.stdout


def _mosh_bilder(b):
    """Rohstrom zerlegen → (Kopf, [(ganzes Bild?, Bytes)])."""
    at = [m.start() for m in re.finditer(b"\x00\x00\x01\xb6", b)]
    if not at:
        raise RuntimeError("Datamosh: keine Bilder")
    return b[:at[0]], [(b[i + 4] >> 6 == 0, b[i:j]) for i, j in zip(at, at[1:] + [len(b)])]


def _mosh_regung(ein, vf, n):
    """Wie stark sich jedes Bild gegenüber dem davor ändert (grob, ohne Korn)."""
    np = lazy_import("numpy", ["numpy"])
    r = subprocess.run([FFMPEG, "-v", "error"] + ein + ["-an", "-vf", (vf + "," if vf else "") + "scale=32:32:flags=area,format=gray",
                        "-frames:v", str(n), "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    a = np.frombuffer(r[:len(r) // 1024 * 1024], np.uint8).reshape(-1, 1024).astype(np.float32)
    return [0.0] + [float(x) for x in np.abs(np.diff(a, axis=0)).mean(1)] if len(a) > 1 else [0.0] * max(1, len(a))


def mosh_folge(n, art, regung, fps=30.0):
    """Welches Bewegungs-Bild an welcher Stelle steht. „Ziehen“ hält das bewegteste Bild fest und springt danach zurück in die Zeit –
    die Einstellung bleibt so synchron zum Song. Bei langen Einstellungen alle ~2,2 s wieder."""
    f = list(range(n))
    if art == "schmelzen" or n < 8:
        return f
    t = 0
    while n - t >= 0.4 * fps or t == 0:
        ende = min(n, t + int(2.2 * fps))
        a = t + max(1, int((0.1 if art == "ziehen" else 0.22) * (ende - t)))
        b = max(a + 1, t + int(0.45 * (ende - t)))
        m = max(range(a, min(b, n)), key=lambda i: regung[i] if i < len(regung) else 0.0)
        lang = min(int(0.9 * fps), int(0.5 * (ende - t)))
        for i in range(m, min(n, m + lang)):
            f[i] = m
        t = ende
    return f


def mosh_strom(basis, szenen, art, w, h, fps=30.0):
    """basis = (ffmpeg-Eingabe, Filter) des Bilds, das zerfließt; szenen = [(Eingabe, Filter, Bilder)]. → Rohstrom: erst das Ausgangsbild
    (gehört nicht zum Ergebnis), dann genau so viele Bilder, wie die Szenen zusammen haben."""
    kopf, b0 = _mosh_bilder(_mosh_roh(basis[0], basis[1], w, h, 1, 2))
    aus = [kopf, b0[0][1]]
    for ein, vf, n in szenen:
        reg = _mosh_regung(ein, vf, n)
        if sum(reg) / max(1, len(reg)) < 0.45:           # steht still → es gibt nichts, was schieben könnte: langsam hineinfahren
            vf = (vf + "," if vf else "") + "scale=%d:%d,setsar=1,zoompan=z='1+0.006*on':d=1:x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':s=%dx%d:fps=%.4f" % (w * 2, h * 2, w, h, fps)
        P = _mosh_bilder(_mosh_roh(ein, vf, w, h, n, 6))[1]
        gut = [i for i, x in enumerate(P) if not x[0]]
        if not gut:                                       # nur ein Bild lang: das letzte bleibt stehen
            aus += [aus[-1] if len(aus) > 2 else b0[0][1]] * n
            continue
        for i in mosh_folge(n, art, reg, fps):            # ganze Bilder fallen weg, an ihrer Stelle steht die nächste Bewegung
            aus.append(P[min(gut, key=lambda j: abs(j - i) + (0.5 if j < i else 0))][1])
    return b"".join(aus)


def mosh_dekoder(strom, W, H, fps_txt="30"):
    """Rohstrom → yuv420p-Bilder in fertiger Größe (Prozess, stdout). Das Ausgangsbild vorn ist schon weg."""
    p = subprocess.Popen([FFMPEG, "-v", "quiet", "-f", "m4v", "-framerate", fps_txt, "-i", "-", "-vf",
                          "trim=start_frame=1,setpts=N/(30*TB),scale=%d:%d:flags=bicubic,format=yuv420p" % (W, H), "-r", "30", "-f", "rawvideo", "-"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def rein():
        try:
            p.stdin.write(strom)
            p.stdin.close()
        except OSError:
            pass
    threading.Thread(target=rein, daemon=True).start()
    return p


def farb_angaben(path):
    """Farb-Kennzeichnung eines Videos als ffmpeg-Angaben – durch den Rohbild-Umweg geht sie sonst verloren."""
    t = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.DEVNULL, stderr=subprocess.PIPE).stderr.decode("utf-8", "ignore")
    m = re.search(r"Video: [^\n]*?yuvj?4\d\dp\w*\(([^)]*)\)", t)
    if not m:
        return []
    x = [y.strip() for y in m.group(1).split(",")]
    aus = ["-color_range", "pc" if "pc" in x else "tv"]
    f = next((y for y in x if y not in ("tv", "pc", "progressive") and "first" not in y), "")
    f = f.split("/") if "/" in f else [f] * 3 if f else []
    for k, v in zip(("-colorspace", "-color_primaries", "-color_trc"), f):
        if v and v != "unknown" and not v.startswith("reserved"):
            aus += [k, v]
    return aus


def mosh_video(src, dst, ereignisse, fps=("30", 30.0), filt=None, say=lambda m, p=None: None, takt=None, text=""):
    """Datamosh ins fertig geschnittene Video. ereignisse = [(erstes Bild, Ende-Bild, Art, [Grenzen der Szenen darin])], nicht überlappend.
    Art = eine aus MOSH_ARTEN oder (Wirkung, Farbe) aus 55_wirkung.py; takt = Schläge in Bildern, text = Songtext dafür.
    filt = (Filterliste ab [0:v], letzter Name) läuft im selben Durchgang (Akzente). Ton wird übernommen."""
    pr = media_probe(src)
    W, H = pr[0], pr[1]
    w, h = mosh_mass(W, H)
    gr = W * H * 3 // 2
    ab = lambda f: ["-ss", "%.4f" % max(0.0, (f - 0.4) / fps[1]), "-i", src]
    ev, farbe = {}, farb_angaben(src)
    for k, (a, b, art, gz) in enumerate(ereignisse):
        if not isinstance(art, str):                      # v2.72: Riss, Lichtpunkte, Zeichen, Gravur
            ev[a] = (b, lambda a=a, b=b, art=art: WirkBilder(ab(a), "", b - a, W, H, fps[0], Wirkung(art[0], art[1], W, H, fps[1], [t - a for t in takt or []], text), farbe))
            continue
        g = [a] + [x for x in gz if a < x < b] + [b]
        basis = a - 1 if a > 0 else 0
        strom = mosh_strom((ab(basis), ""), [(ab(x), "", y - x) for x, y in zip(g, g[1:])], art, w, h, fps[1])
        ev[a] = (b, lambda strom=strom: mosh_dekoder(strom, W, H, fps[0]))
        say("Datamosh %d von %d …" % (k + 1, len(ereignisse)))
    fc, cur = filt or ([], "[0:v]")
    tmp = dst + ".mosh.mp4"
    rd = subprocess.Popen([FFMPEG, "-v", "error", "-i", src, "-an", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "%dx%d" % (W, H), "-r", fps[0]] + farbe +
                          ["-i", "-", "-i", src] + (["-filter_complex", ";".join(fc), "-map", cur] if fc else ["-map", "0:v"]) +
                          ["-map", "1:a?", "-c:a", "copy", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", fps[0]]
                          + farbe + ["-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    n, bis, dek, fehlt = 0, -1, None, 0
    try:
        while True:
            x = rd.stdout.read(gr)
            if len(x) < gr:
                break
            if n in ev:
                if dek:
                    dek.kill()
                bis = ev[n][0]
                dek = ev.pop(n)[1]()
            if n < bis:
                y = dek.stdout.read(gr)
                if len(y) == gr:
                    x = y
                else:
                    fehlt += 1
            wr.stdin.write(x)
            n += 1
        wr.stdin.close()
        if wr.wait() != 0:
            raise RuntimeError("Der Effekt ließ sich nicht schreiben")
    finally:
        for p in (rd, dek, wr):
            if p and p.poll() is None:
                p.kill()
            if p:
                p.wait()
    os.replace(tmp, dst)
    logline("BILD-EFFEKT %s: %s%s" % (os.path.basename(dst), ", ".join("%s %.1f–%.1f s" % (e[2] if isinstance(e[2], str) else "/".join(e[2]), e[0] / fps[1], e[1] / fps[1]) for e in ereignisse),
                                   " · %d Bilder fehlten" % fehlt if fehlt else ""))
    return n


def mosh_stellen(picks, grid, drop, stufe, wahl_=None):
    """Wo es im geschnittenen Video zerfließt → [(erstes Bild, Ende-Bild, Art, Szenengrenzen)]. Beginnt immer auf einem Schnitt mit neuem
    Clip und endet auf einem Schnitt oder Schlag: das saubere Bild springt dann im Takt zurück."""
    if stufe not in MOSH_STUFEN or not picks:
        return []
    if wahl_:                                             # v2.72: braucht kein Bild davor, „immer“ heißt wirklich von Anfang bis Ende
        if stufe == "voll":
            return [(0, sum(int(round(p["L"] * 30)) for p in picks), wahl_, [])]
        return [(a, b, wahl_, []) for a, b, _, _ in mosh_stellen(picks, grid, drop, stufe)]
    F, S = [0], []                                        # S = Schnitte, an denen wirklich etwas Neues kommt (kein Ranschnitt)
    for i, p in enumerate(picks):
        if i and not p.get("punch"):
            S.append(F[-1])
        F.append(F[-1] + int(round(p["L"] * 30)))
    N, innen = F[-1], F[1:-1]
    beats = [int(round(b * 30)) for b in (grid or {}).get("beats") or []]
    downs = [int(round(b * 30)) for b in (grid or {}).get("downs") or []]
    if stufe == "voll" and S:                             # nach spätestens ein paar Szenen neu ansetzen, sonst bleibt nur noch Farbbrei
        start = [S[0]]
        for f in S[1:]:
            if f - start[-1] >= 100 and N - f >= 40:
                start.append(f)
        return [(a, b, ("beides", "schmelzen")[k % 2], innen) for k, (a, b) in enumerate(zip(start, start[1:] + [N]))]
    if not S:                                             # ein Clip am Stück: an den Taktanfängen ziehen
        von = [d for d in downs if 30 < d < N - 30][::2] or list(range(60, max(61, N - 30), 120))
    else:
        von = S
    D = int(round(drop * 30)) if drop else 0
    haupt = min(von, key=lambda f: abs(f - D)) if D and min(abs(f - D) for f in von) <= 20 else None
    if haupt is None:                                     # kein Drop: der Schnitt am Taktanfang, der am nächsten an der Mitte liegt
        takt = lambda f: bool(downs) and min(abs(f - d) for d in downs) <= 4
        haupt = min(von, key=lambda f: abs(f - 0.45 * N) + (0 if takt(f) else 45))
    wahl = [haupt]
    if stufe != "drop":
        for f in sorted(von, key=lambda f: 0 if downs and min(abs(f - d) for d in downs) <= 4 else 1):
            if all(abs(f - x) >= 110 for x in wahl) and f >= 20 and N - f >= 40:
                wahl.append(f)
    wahl.sort()
    if stufe == "voll":
        return [(wahl[0], N, "ziehen", innen)]
    aus = []
    for k, f in enumerate(wahl):
        lang = 54 if f == haupt else 40
        grenze = min(N, wahl[k + 1] if k + 1 < len(wahl) else N)
        ziel = [x for x in innen + beats if f + 18 <= x < grenze] + ([grenze] if grenze - f <= lang + 15 else [])
        ende = min(ziel, key=lambda x: abs(x - f - lang) - (8 if x in innen else 0)) if ziel else min(grenze, f + lang)
        if N - ende < 10:
            ende = N
        art = "ziehen" if not S else "beides" if f == haupt else ("schmelzen", "beides")[k % 2]
        aus.append((f, ende, art, innen))
    return aus


def mosh_ohne_fahrt(trans, picks, stellen):
    """Wo es zerfließt, braucht der Schnitt keinen Kamera-Übergang (der Reißschwenk läge sonst unter den Schlieren)."""
    if not stellen:
        return trans
    f, aus = 0, list(trans)
    for i, p in enumerate(picks):
        if any(a <= f < b for a, b, _, _ in stellen):
            aus[i] = None
        f += int(round(p["L"] * 30))
    return aus


# ---- Mini-Schnittplatz: jedes Datamosh-Stück wird eine eigene kleine Videodatei, die das Fenster wie eine Aufnahme liest
MOSH = {"will": [], "lauf": None, "fehler": {}}
MOSH_LOCK = threading.Lock()


def mosh_mini(b):
    """Auftrag aus dem Fenster: b["teile"] = [{rec, crop, a, n, art, vor}] mit vor = {rec, crop, a} (Bild davor), Nummer eines früheren Teils
    oder None. Läuft im Hintergrund, der neueste Auftrag zählt. → je Teil {datei, ix} oder {} (noch nicht fertig)."""
    W, H, fps_txt = int(b["w"]), int(b["h"]), str(b.get("fpsT") or "30")
    if not re.fullmatch(r"\d+(/\d+)?", fps_txt) or not 16 <= W <= 4096 or not 16 <= H <= 4096:
        raise ValueError("Maße")
    fps = float(fps_txt.split("/")[0]) / float(fps_txt.split("/")[1]) if "/" in fps_txt else float(fps_txt)
    teile = []

    def quelle(x):
        rec = os.path.join(SONGS, os.path.basename(str(x.get("rec") or "")))
        pr = media_probe(rec) if os.path.isfile(rec) else None
        if not pr:
            raise UserError("Video nicht gefunden.")
        sw, sh = (pr[1], pr[0]) if pr[4] in (90, 270) else (pr[0], pr[1])
        crop, rot = mini_rahmen(x.get("crop"), sw, sh)
        return rec, os.path.getsize(rec), crop or (sw // 2 * 2, sh // 2 * 2, 0, 0), round(rot, 2), round(float(x.get("a") or 0), 4)
    for x in (b.get("teile") or [])[:60]:
        wahl = wirk_wahl(x.get("wirk"), True)
        t = {"q": quelle(x), "n": max(1, min(20000, int(x["n"]))), "art": wahl or (x.get("art") if x.get("art") in MOSH_ARTEN else MOSH_ARTEN[0]),
             "takt": [int(v) for v in (x.get("takt") or [])[:600]] if wahl else [], "text": str(x.get("text") or "")[:1500] if wahl else "", "W": W, "H": H, "fps": fps, "fpsT": fps_txt}
        v = None if wahl else x.get("vor")
        t["vor"] = teile[v]["datei"] if isinstance(v, int) and 0 <= v < len(teile) else quelle(v) if isinstance(v, dict) else None
        t["vorN"] = teile[v]["n"] if isinstance(v, int) and 0 <= v < len(teile) else 0
        t["datei"] = "mosh_%s.mp4" % hashlib.sha1(repr((MOSH_VER, t["q"], t["n"], t["art"], W, H, fps_txt, t["vor"]) + ((WIRK_VER, t["takt"], t["text"]) if wahl else ())).encode()).hexdigest()[:16]
        teile.append(t)
    with MOSH_LOCK:
        MOSH["will"] = teile
        if b.get("neu"):
            MOSH["fehler"].clear()
        if any(not os.path.isfile(os.path.join(motor_dir(), t["datei"])) for t in teile) and not MOSH["lauf"]:
            MOSH["lauf"] = threading.Thread(target=mosh_lauf, daemon=True)
            MOSH["lauf"].start()
    aus = []
    for t in teile:
        p = os.path.join(motor_dir(), t["datei"])
        da = os.path.isfile(p)
        if da:
            os.utime(p)
        aus.append({"datei": t["datei"], "ix": mp4_index(p)} if da else {})
    return {"teile": aus, "fehler": next((MOSH["fehler"][t["datei"]] for t in teile if t["datei"] in MOSH["fehler"]), "")}


def mosh_lauf():
    while True:
        with MOSH_LOCK:
            t = next((x for x in MOSH["will"] if x["datei"] not in MOSH["fehler"] and not os.path.isfile(os.path.join(motor_dir(), x["datei"]))), None)
            if t is None:
                MOSH["lauf"] = None
                return
        try:
            mosh_stueck(t)
        except Exception as e:  # noqa
            logline("DATAMOSH FEHLER: %s" % str(e)[-500:])
            MOSH["fehler"][t["datei"]] = str(e)[:160] or "ging nicht"


def _mosh_ein(q, n, fps_txt):
    """n Bilder einer Aufnahme ab Zeit a, zugeschnitten – dieselbe Bildauswahl wie mini_cut_graph()."""
    rec, _, crop, rot, a = q
    s = max(0.0, a - 1.0)
    return ["-ss", "%.4f" % s, "-i", rec], ("trim=start=%.4f,setpts=PTS-%.4f/TB,fps=%s:start_time=0,tpad=stop_mode=clone:stop=12,trim=end_frame=%d,setpts=PTS-STARTPTS,%s"
                                             % (max(0.0, a - s - 0.2), a - s, fps_txt, n, crop_chain(*crop, rot)))


def mosh_stueck(t):
    W, H, t0 = t["W"], t["H"], time.time()
    if not isinstance(t["art"], str):                     # v2.72: Riss, Lichtpunkte, Zeichen, Gravur
        ein, vf = _mosh_ein(t["q"], t["n"], t["fpsT"])
        w = Wirkung(t["art"][0], t["art"][1], W, H, t["fps"], t["takt"], t["text"], lambda m, *a: logline(m))
        return mosh_datei(t, WirkBilder(ein, vf, t["n"], W, H, t["fpsT"], w, farb_angaben(t["q"][0])), t["art"][0], t0)
    w, h = mosh_mass(W, H)
    szene = _mosh_ein(t["q"], t["n"], t["fpsT"]) + (t["n"],)
    if isinstance(t["vor"], str):                         # das Stück davor zerfließt auch: an seinem letzten Bild weitermachen
        basis = (["-ss", "%.4f" % max(0.0, (t["vorN"] - 1.4) / t["fps"]), "-i", os.path.join(motor_dir(), t["vor"])], "")
    else:
        basis = _mosh_ein(t["vor"] or t["q"], 1, t["fpsT"])
    art = t["art"] if t["vor"] else "ziehen"              # nichts davor (erstes Stück, gleicher Clip läuft weiter) → nur ziehen
    mosh_datei(t, mosh_dekoder(mosh_strom(basis, [szene], art, w, h, t["fps"]), W, H, t["fpsT"]), art, t0)


def mosh_datei(t, dek, art, t0):
    W, H = t["W"], t["H"]
    ziel = os.path.join(motor_dir(), t["datei"])
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "%dx%d" % (W, H), "-r", t["fpsT"]] + farb_angaben(t["q"][0]) +
                           ["-i", "-", "-vf", "tpad=stop_mode=clone:stop=12", "-frames:v", str(t["n"]), "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-g", "15", "-bf", "0",
                            "-pix_fmt", "yuv420p"] + farb_angaben(t["q"][0]) + ["-movflags", "+faststart", ziel + ".neu.mp4"], stdin=dek.stdout, stderr=subprocess.PIPE)
    finally:
        dek.kill()
        dek.wait()
    if getattr(dek, "fehler", None):
        raise RuntimeError(str(dek.fehler))
    if r.returncode:
        raise RuntimeError(r.stderr.decode("utf-8", "ignore")[-300:])
    os.replace(ziel + ".neu.mp4", ziel)
    motor_putzen("mosh_", max(80, 20 + len(MOSH["will"])))
    logline("BILD-EFFEKT Mini: %d Bilder %s in %.1f s" % (t["n"], art, time.time() - t0))
