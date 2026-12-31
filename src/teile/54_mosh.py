# ---------------------------------------------------------------- Datamosh (v2.71, neu gerechnet in v2.74)
# Nachricht 25.12.: „will ich unbedingt haben“ (Beispiel: supermosh.github.io von Nino Filiu).
# Echtes Datamoshing, kein Filter: Ein Video speichert nur selten ganze Bilder, dazwischen steht nur, wohin sich die Blöcke bewegen. Fehlt an
# einem Schnitt das ganze Bild, malt die Bewegung der neuen Einstellung mit den Pixeln der alten („Schmelzen“). Wird ein Bewegungs-Bild
# wiederholt, zieht es Schlieren („Ziehen“).
# Nachricht 26.12.: „bei weitem nicht so cool wie das, was er selber gemacht hatte“. Zwei Gründe: MPEG-4 schiebt grobe 16er-Blöcke, und das Video
# floss in sich selbst. Jetzt H.264 wie bei ihm (Blöcke bis 4×4, weiche Kanten: das neue Motiv wird aus dem alten Bild gemalt), nur an
# Schnitten zu einem ANDEREN Clip und bis zum nächsten Schnitt.
MOSH_ARTEN = ("beides", "schmelzen", "ziehen")   # die erste gilt, wenn nichts gewählt ist: Schmelzen allein sieht man bei einer Aufnahme am Stück kaum
MOSH_MASKE = ("umher", "innen")     # v3.7, nur Mini: Datamosh um die Person herum bzw. nur in ihr
MOSH_UEBER = ("fluss", "ecke")      # v3.18: der Übergang von Clip zu Clip, Sog aus der Mitte oder aus der Ecke
MOSH_STUFEN = {"drop": "am Drop", "oft": "öfter", "voll": "immer", "passt": "wo es passt", "mix": "Mix"}
MOSH_KURZ = 864             # kurze Seite beim Rechnen: fein genug zum Malen, Pinselstriche noch gut zu sehen
MOSH_STILL = 1.2            # so wenig ändert sich eine ruhige Einstellung je Bild (0…255) – darunter fährt eine Kamera mit
MOSH_VER = 7                # hochzählen, wenn sich das Aussehen ändert (gemerkte Mini-Stücke rechnen dann neu)
# Am Ende springt es hart ins saubere Bild, wie bei echtem Datamosh, wenn das nächste ganze Bild kommt. Klötze (v2.94: „hässlich, pixelig“) und eine weiche
# Überblendung (v2.98: „wieder so komische Fades“) sind beide durchgefallen – nicht wieder einbauen.
MOSH_KRAFT = {"sanft": 24, "krass": 37}      # v2.98: je gröber die neue Szene gespeichert ist, desto länger bleiben die alten Farben stehen (sonst 30)
MOSH_X264 = ("ref=1:bframes=0:keyint=infinite:scenecut=0:weightp=0:threads=1:slices=1:sliced-threads=0:mbtree=0:rc-lookahead=0:"
             "me=umh:subme=7:merange=48:partitions=all")          # jedes Bild baut nur auf dem Bild direkt davor auf → Bilder lassen sich umhängen


def mosh_mass(W, H):
    k = min(1.0, MOSH_KURZ / float(min(W, H)))
    return max(16, int(round(W * k / 16)) * 16), max(16, int(round(H * k / 16)) * 16)


def _mosh_roh(ein, vf, w, h, n, q, echt=False):
    """Bilder als H.264-Rohstrom: ein ganzes Bild, danach nur noch Bewegung."""
    r = subprocess.run([FFMPEG, "-v", "error"] + ein + ["-an", "-vf", (vf + "," if vf else "") + "scale=%d:%d:flags=area,setsar=1,format=yuv420p" % (w, h),
                        "-frames:v", str(n), "-c:v", "libx264", "-profile:v", "high", "-level", "5.1", "-preset", "medium", "-crf", str(q),
                        "-x264-params", MOSH_X264 + (":constrained-intra=1" if echt else ""), "-f", "h264", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode or not r.stdout:
        raise RuntimeError("Datamosh: " + r.stderr.decode("utf-8", "ignore")[-300:])
    return r.stdout


class _Bits:
    """Liest den Anfang eines H.264-Pakets Bit für Bit."""

    def __init__(self, b):
        self.b, self.p = b, 0

    def u(self, n):
        v = 0
        for _ in range(n):
            v = v * 2 + (self.b[self.p >> 3] >> (7 - (self.p & 7)) & 1)
            self.p += 1
        return v

    def ue(self):
        n = 0
        while not self.u(1):
            n += 1
        return (1 << n) - 1 + (self.u(n) if n else 0)


def _nal_frei(b):
    """Füll-Bytes (00 00 03) raus."""
    return re.sub(b"\x00\x00\x03", b"\x00\x00", b)


def _mosh_bilder(b):
    """Rohstrom zerlegen → (SPS, PPS, [Bild-Pakete], Bits der Bildnummer). Das erste Paket ist das ganze Bild, danach kommt nur Bewegung."""
    at = [m.start() for m in re.finditer(b"\x00\x00\x01", b)]
    N = [b[i + 3:j].rstrip(b"\x00") for i, j in zip(at, at[1:] + [len(b)])]
    art = lambda *k: [x for x in N if x and x[0] & 31 in k]
    if not art(7) or not art(8) or not art(5):
        raise RuntimeError("Datamosh: keine Bilder")
    r = _Bits(_nal_frei(art(7)[0]))
    r.u(8)
    profil = r.u(8)
    r.u(16)
    r.ue()
    if profil >= 100:
        r.ue(), r.ue(), r.ue(), r.u(2)
    return art(7)[0], art(8)[0], art(1, 5), r.ue() + 4


def _mosh_nummer(x, bits, nr):
    """Bildnummer im Paket neu setzen: Der Dekoder soll glauben, die umgehängten Bilder folgten lückenlos aufeinander."""
    y = bytearray(_nal_frei(x))
    r = _Bits(y)
    r.u(8), r.ue(), r.ue(), r.ue()
    for k in range(bits):
        q = r.p + k
        m = 128 >> (q & 7)
        y[q >> 3] = y[q >> 3] | m if nr >> (bits - 1 - k) & 1 else y[q >> 3] & ~m
    return re.sub(b"\x00\x00(?=[\x00-\x03])", b"\x00\x00\x03", bytes(y))


def _mosh_regung(ein, vf, n):
    """Wie stark sich jedes Bild gegenüber dem davor ändert (grob, ohne Korn)."""
    np = lazy_import("numpy", ["numpy"])
    r = subprocess.run([FFMPEG, "-v", "error"] + ein + ["-an", "-vf", (vf + "," if vf else "") + "scale=32:32:flags=area,format=gray",
                        "-frames:v", str(n), "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    a = np.frombuffer(r[:len(r) // 1024 * 1024], np.uint8).reshape(-1, 1024).astype(np.float32)
    return [0.0] + [float(x) for x in np.abs(np.diff(a, axis=0)).mean(1)] if len(a) > 1 else [0.0] * max(1, len(a))


def _mosh_wind(ein, vf, n):
    """v3.13: Wohin wandert das ganze Bild von Bild zu Bild? → n × (rechts, unten) in Prozent der Breite. Nachricht 30.12.: „erst in eine Richtung und dann kurz
    nochmal in eine andere“ – alles, was selbst schiebt, richtet sich seitdem danach."""
    np = lazy_import("numpy", ["numpy"])
    r = subprocess.run([FFMPEG, "-v", "error"] + ein + ["-an", "-vf", (vf + "," if vf else "") + "scale=72:72:flags=area,format=gray", "-frames:v", str(n), "-f", "rawvideo", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    g = np.frombuffer(r[:len(r) // 5184 * 5184], np.uint8).reshape(-1, 72, 72).astype(np.float32) / 255
    o = np.zeros((max(1, n), 2), np.float32)
    for i in range(1, min(n, len(g))):
        u, v = _fluss(g[i - 1], g[i])
        y, x = np.gradient(g[i - 1])
        w = np.hypot(x, y) + 1e-4
        o[i] = (u * w).sum() / w.sum() / .72, (v * w).sum() / w.sum() / .72
    return o


def _mosh_seite(ein, vf):
    """Nichts bewegt sich: Dann wischt es das Motiv durchs Bild statt hinaus. 1 = nach links (es steht rechts), −1 = nach rechts."""
    np = lazy_import("numpy", ["numpy"])
    r = subprocess.run([FFMPEG, "-v", "error"] + ein + ["-an", "-vf", (vf + "," if vf else "") + "scale=72:72:flags=area,format=gray", "-frames:v", "1", "-f", "rawvideo", "-"],
                       stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
    if len(r) < 5184:
        return 1
    y, x = np.gradient(np.frombuffer(r[:5184], np.uint8).reshape(72, 72).astype(np.float32))
    k = np.hypot(x, y)
    return 1 if float((k * np.arange(72)).sum() / (k.sum() + 1e-6)) > 35.5 else -1


MOSH_WIND = 0.12            # ab so viel Prozent der Breite je Bild hat ein Bild eine Richtung


def _wind_mit(a, b):
    """Gehen zwei Bewegungen in dieselbe Richtung? −1 = genau entgegen … 1 = genau mit, 0 = eine davon steht."""
    x, y = math.hypot(*a), math.hypot(*b)
    return float((a[0] * b[0] + a[1] * b[1]) / (x * y) * min(1.0, x / (2 * MOSH_WIND)) * min(1.0, y / (2 * MOSH_WIND))) if x > 1e-6 and y > 1e-6 else 0.0


def _mosh_an(fps):
    """So viele Bilder fährt die Kamera, bis der neue Clip ganz da ist."""
    return int(round(.8 * fps))


def mosh_folge(n, art, regung, fps=30.0, wind=None, fahrt=False, ab=0):
    """Welches Bewegungs-Bild an welcher Stelle steht. „Ziehen“ hält ein bewegtes Bild fest und springt danach zurück in die Zeit –
    die Einstellung bleibt so synchron zum Song. Bei langen Einstellungen alle ~2,2 s wieder. Festgehalten wird eins, das dahin zieht, wo es danach
    auch weitergeht (wind); geht das nicht, zieht es nur kurz. fahrt = die Bewegung kommt von der eigenen Kamera (_mosh_fahrt)."""
    f = list(range(n))
    if art in ("schmelzen", "malen") or n < 8:
        return f
    t, vorher = 0, (0.0, 0.0)
    while n - t >= 0.4 * fps or t == 0:
        ende = min(n, t + int(2.2 * fps))
        a = t + max(1, int((0.1 if art == "ziehen" else 0.22) * (ende - t)))
        a = max(a, min(ab, ende - 3)) if t == 0 else a         # erst wenn der neue Clip da ist, wird gezogen
        b = max(a + 1, t + int(0.45 * (ende - t)))
        lang = min(int((0.9 if art == "ziehen" else 0.4) * fps), int(0.5 * (ende - t)))
        if fahrt:
            m, lang = min(t + _mosh_ruck(fps), n - 1), min(lang, int(MOSH_WISCH * fps)) if art == "ziehen" else lang
        elif wind is None:
            m = max(range(a, min(b, n)), key=lambda i: regung[i] if i < len(regung) else 0.0)
        else:
            stark, beste = max([regung[i] for i in range(a, min(b, n, len(regung)))] or [0]) or 1.0, None
            for i in range(a, min(b, n, len(regung), len(wind))):
                for q in (1.0, .7, .45, .25):
                    los = i + max(1, int(lang * q))
                    danach = wind[los:min(n, los + int(.5 * fps))]
                    note = regung[i] / stark + .6 * q + 1.6 * min(0.0, _wind_mit(wind[i], danach.mean(0)) if len(danach) else 0.0) + .8 * min(0.0, _wind_mit(wind[i], vorher))
                    if beste is None or note > beste[0]:
                        beste = note, i, los - i
            m, lang = beste[1:] if beste else (a, lang)
            vorher = wind[m]
        for i in range(m, min(n, m + lang)):
            f[i] = m
        t = ende
    return f


MOSH_WISCH = .6             # so viele Sekunden wischt es über einem ruhigen Bild: länger schiebt das Motiv ganz hinaus


def _mosh_ruck(fps):
    return max(2, int(round(.12 * fps)))


def _mosh_fahrt(n, fps, hin):
    """Weg der Kamera über einem ruhigen Bild beim „Ziehen“ (0…1, als ffmpeg-Ausdruck): alle 2,2 s ein Ruck, den mosh_folge() festhält, danach läuft er aus. Immer in
    dieselbe Richtung – bis v3.12 schwankte sie hin und her, und der Wischer kam nach einer Sekunde zurück. hin = 1: das Bild wandert nach links."""
    s, lang = int(2.2 * fps), int(MOSH_WISCH * fps)
    k = min(10, max(1, int(math.ceil(n / float(s)))))     # nach so vielen Rucken ist der Rand erreicht (gut 20 s), erst dann geht es zurück
    ruck, a = min(.065, .6 / k), _mosh_ruck(fps)
    T = min(1.0 / k, ruck * (1 + 4 * fps / 30.0))         # Weg je Ruck samt Auslaufen
    weg = "%.4f*gte(mod(on,%d),%d)+%.4f*(1-exp(-max(0,mod(on,%d)-%d)/%.2f))" % (ruck, s, a, T - ruck, s, a + lang - 1, max(.5, (T - ruck) / ruck))
    j, v = "mod(floor(on/%d),%d)" % (s, 2 * k), (1 - k * T) / 2
    p = "%.4f+if(lt(%s,%d),%s*%.4f+%s,(%d-%s)*%.4f-(%s))" % (v, j, k, j, T, weg, 2 * k, j, T, weg)
    return p if hin > 0 else "1-(%s)" % p


def mosh_strom(basis, szenen, art, w, h, fps=30.0, malen=False, grob=30, davor=None):
    """basis = (ffmpeg-Eingabe, Filter) des Bilds, das zerfließt; szenen = [(Eingabe, Filter, Bilder)]. → Rohstrom: erst das Ausgangsbild
    (gehört nicht zum Ergebnis), dann genau so viele Bilder, wie die Szenen zusammen haben.
    malen: Bewegt sich im neuen Clip wenig, blieb das alte Bild einfach stehen. Seit v3.18 fährt deshalb eine Kamera aus ihm heraus (mosh_sog); bis dahin fing er
    unscharf an und wurde scharf, das sah aus wie eine Blende.
    davor = wie eine Szene: die letzten Bilder vor dem Schnitt. Steht die neue Szene still, wischt es dahin weiter, wohin sich das Bild davor bewegt hat."""
    sps, pps, b0, bits = _mosh_bilder(_mosh_roh(basis[0], basis[1], w, h, 1, 12))
    aus, nr = [sps, pps, b0[0]], 0

    with ThreadPoolExecutor(4) as ex:
        W_ = list(ex.map(lambda x: _mosh_wind(*x) if x else None, [davor] + [tuple(x) for x in szenen]))
        reg_ = list(ex.map(lambda x: _mosh_regung(*x), szenen))
    hin, links = [], 0                                    # wohin die Kamera je Szene fährt: mit der Bewegung im Bild, sonst weiter wie davor
    if W_[0] is not None and abs(float(W_[0][1:, 0].mean() if len(W_[0]) > 1 else 0)) > MOSH_WIND:
        links = -1 if W_[0][1:, 0].mean() > 0 else 1
    for x, sz in zip(W_[1:], szenen):
        u = float(x[1:, 0].mean()) if len(x) > 1 else 0.0
        links = (-1 if u > 0 else 1) if abs(u) > MOSH_WIND else links or _mosh_seite(*sz[:2])
        hin.append(links)

    def eine(k):
        ein, vf, n = szenen[k]
        reg = reg_[k]
        still = sum(reg) / max(1, len(reg)) < MOSH_STILL
        vf = (vf + "," if vf else "") + "hqdn3d=3:2:5:4"      # Korn weg: sonst hält der Encoder Rauschen für Bewegung und das Bild wird schmutzig
        if malen:                                         # v3.18: Kamera fährt aus dem neuen Clip heraus und kommt genau im sauberen Bild an
            vf += "," + mosh_sog(w, h, fps, min(n, _mosh_an(fps)), 3.0, .5, .42) if k == 0 else ""
        elif still:                                       # steht fast still → es gibt nichts, was schieben könnte: eine Kamera fährt mit,
            # so zeichnen sich die Umrisse des neuen Bilds ins alte
            vf += (",scale=%d:%d,setsar=1,zoompan=z=1.3:d=1:x='(iw-iw/zoom)*(%s)':y='(ih-ih/zoom)*0.5':s=%dx%d:fps=%.4f,gblur=sigma=%.2f"
                   % (w * 2, h * 2, _mosh_fahrt(n, fps, hin[k]), w, h, fps, 3 * min(w, h) / 864.0))     # weich, sonst zeichnet jedes Blatt Schmutz ins alte Bild
        return reg, still and not malen, _mosh_bilder(_mosh_roh(ein, vf, w, h, n, grob))
    with ThreadPoolExecutor(4) as ex:
        fertig = list(ex.map(eine, range(len(szenen))))
    for (ein, vf, n), wind, (reg, fahrt, (_, pps, P, _)) in zip(szenen, W_[1:], fertig):
        if len(P) < 2:                                    # nur ein Bild lang: das letzte bleibt stehen
            P = [None, aus[-1] if len(aus) > 3 else b0[0]]
        else:
            aus.append(pps)
        for i in mosh_folge(n, art, reg, fps, wind, fahrt, _mosh_an(fps) if malen else 0):            # das ganze Bild vorn fällt weg, an seiner Stelle steht die erste Bewegung
            nr = (nr + 1) % (1 << bits)
            x = P[max(1, min(len(P) - 1, i))]
            nr = nr if x[0] & 31 == 1 else 0
            aus.append(_mosh_nummer(x, bits, nr) if nr or x[0] & 31 == 1 else x)
    return b"".join(b"\x00\x00\x00\x01" + x for x in aus)


def mosh_dekoder(strom, W, H, fps_txt="30", form="format=yuv420p"):
    """Rohstrom → yuv420p-Bilder in fertiger Größe (Prozess, stdout). Das Ausgangsbild vorn ist schon weg."""
    p = subprocess.Popen([FFMPEG, "-v", "quiet", "-f", "h264", "-framerate", fps_txt, "-i", "-", "-vf",
                          "trim=start_frame=1,setpts=N/(30*TB),scale=%d:%d:flags=bicubic%s" % (W, H, form if form[0] == ":" else "," + form), "-r", "30", "-f", "rawvideo", "-"],
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE)

    def rein():
        try:
            p.stdin.write(strom)
            p.stdin.close()
        except OSError:
            pass
    threading.Thread(target=rein, daemon=True).start()
    return p


def mosh_abschnitte(n, takt, fps):
    """Bei langen Stücken verläuft das alte Bild irgendwann zu Brei → nach gut drei Sekunden kommt auf einem Schlag ein frisches."""
    g = [0]
    while n - g[-1] > 4.4 * fps:
        z = g[-1] + 3.2 * fps
        g.append(int(next((t for t in takt or [] if z <= t <= z + 1.2 * fps), z)))
    return g + [n]


def mosh_quellen(q, anzahl):
    """Aus welchen Bildern der andere Clip kommt: je Abschnitt ein Stück weiter, am Ende wieder von vorn."""
    d = max(0.1, ((media_probe(q[0]) or (0, 0, 1.0))[2] or 1.0) - 0.5)
    return [q[:4] + (round((q[4] + 1.7 * j) % d, 4),) for j in range(anzahl)]


class MoshMaske:
    """Datamosh mit Personen-Maske (v3.7): „umher“ = die Person bleibt sauber und die Umgebung wird aus einem anderen Clip gemalt, „innen“ = umgekehrt.
    Läuft in WirkBilder: vor() der Reihe nach, bild() nebeneinander."""

    def __init__(self, art, q, andere, n, W, H, fps, fps_txt, takt, farben):
        self.art, self.q, self.W, self.H, self.fps, self.fps_txt = art, q, W, H, fps, fps_txt
        self.g = mosh_abschnitte(n, takt, fps)
        self.andere = mosh_quellen(andere, len(self.g) - 1)
        self.farbe = ":in_color_matrix=%s:in_range=%s,format=rgb24" % ("bt709" if "bt709" in farben else "bt601", "pc" if "pc" in farben else "tv")
        self.k, self.dek, self.y, self.da, self.matte = 0, None, None, 0.0, Matte()

    def vor(self, a):
        np = lazy_import("numpy", ["numpy"])
        if self.k in self.g[:-1]:
            j, w, h = self.g.index(self.k), *mosh_mass(self.W, self.H)
            von, bis = self.g[j], self.g[j + 1]
            self.zu()
            szene = _mosh_ein(self.q[:4] + (self.q[4] + von / self.fps,), bis - von, self.fps_txt) + (bis - von,)
            self.dek = mosh_dekoder(mosh_strom(_mosh_ein(self.andere[j], 1, self.fps_txt), [szene], "schmelzen", w, h, self.fps, malen=True), self.W, self.H, self.fps_txt, self.farbe)
        self.k += 1
        b = self.dek.stdout.read(a.size)
        if len(b) == a.size:
            self.y = np.frombuffer(b, np.uint8).reshape(a.shape)
        m = self.matte(a)
        self.da = max(self.da, float(m.mean()))
        return m, self.y if self.y is not None else a

    def bild(self, a, x, k):
        np = lazy_import("numpy", ["numpy"])
        m, y = x[0][..., None], x[1].astype(np.float32)
        a = a.astype(np.float32)
        return (np.clip(y + (a - y) * m if self.art == "umher" else a + (y - a) * m, 0, 255) + 0.5).astype(np.uint8)

    def zu(self):
        if self.k >= self.g[-1] and self.da < 0.004:
            logline("DATAMOSH Maske: keine Person gefunden")
        if self.dek:
            self.dek.kill()
            self.dek.wait()
            self.dek = None


def mosh_masken_bilder(art, q, andere, n, W, H, fps, fps_txt, takt):
    farben = farb_angaben(q[0])
    ein, vf = _mosh_ein(q, n, fps_txt)
    return WirkBilder(ein, vf, n, W, H, fps_txt, MoshMaske(art, q, andere, n, W, H, fps, fps_txt, takt, farben), farben)


def mosh_rueck(src, n):
    """Die ersten Bilder eines Videos rückwärts als kleine Datei: Läuft das Ende darüber aus, kommt es genau beim Anfang an → Pfad."""
    ziel = os.path.join(TMP, "rueck_%s.mp4" % hashlib.sha1(json.dumps([os.path.abspath(src), os.path.getmtime(src), os.path.getsize(src), n]).encode()).hexdigest()[:16])
    if not os.path.isfile(ziel):
        neu = "%s.%x.mp4" % (ziel[:-4], threading.get_ident())
        run_ff(["-i", src, "-an", "-vf", "trim=start_frame=1:end_frame=%d,reverse,setpts=N/30/TB" % (n + 1), "-r", "30", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "10", "-g", "1", "-pix_fmt", "yuv420p", neu])
        os.replace(neu, ziel)
    return ziel


class MoshSchleife:
    """Datamosh am Ende: Der Anfang des Videos malt sich in das letzte Bild, mit dem ersten Bild der Schleife ist es sauber. Benutzt wie ein Dekoder."""

    def __init__(self, src, basis, n, W, H, w, h, fps, grob):
        r = ["-i", mosh_rueck(src, n)]
        self.dek = mosh_dekoder(mosh_strom((basis, ""), [(r, "", n)], "malen", w, h, fps[1], malen=True, grob=grob), W, H, fps[0])
        self.rd = subprocess.Popen([FFMPEG, "-v", "error"] + r + ["-an", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
        self.stdout = self

    def read(self, gr):
        a, b = self.dek.stdout.read(gr), self.rd.stdout.read(gr)
        return a if len(a) == gr else b

    def poll(self):
        return None

    def kill(self):
        for p in (self.dek, self.rd):
            if p.poll() is None:
                p.kill()

    def wait(self):
        self.dek.wait()
        self.rd.wait()


MOSH_SOG = {"sanft": 2.4, "krass": 4.6}         # so nah fängt die Kamera im neuen Clip an (sonst 3,4)

def mosh_merk(wer, a, b, *mehr):
    """Pfad, unter dem der fertige Strom eines Übergangs liegt. Vorschau und fertiges Video rechnen aus denselben Einstellungen, also bekommen sie denselben Strom.
    Einzeln gerechnet sieht jede Fassung anders aus: Schon winzige Unterschiede im Bild ändern, wohin alles zerfließt. wer = (Namen der Einstellungen, erste Bilder + Ende)."""
    namen, F = wer
    da = [(namen[i], F[i] - a) for i in range(len(namen)) if F[i + 1] > a - 1 and F[i] < b]
    return os.path.join(STUECKE, "mosh_%s.264" % hashlib.sha1(json.dumps([MOSH_VER, da, b - a, mehr]).encode()).hexdigest()[:20])


MOSH_WEIT = 38               # so weit (0…255) dürfen die Farben am Ende daneben liegen


def mosh_sog(w, h, fps, n, z0, cx, cy, ab=0):
    """v3.18: Die Kamera beginnt nah am neuen Clip und fährt in n Bildern heraus. Alles, was dabei neu ins Bild kommt, muss der Encoder ganz neu schreiben: Dort stehen
    die echten Pixel des neuen Clips, der Rest ist das alte Bild, das mitgeschoben wird. Am Ende steht sie genau im sauberen Bild, deshalb braucht es keine Blende.
    cx/cy = der Punkt, der stehen bleibt; ab = so viele Bilder ist sie schon unterwegs."""
    z = "pow(%.3f,pow(max(0,1-(on+%d)/%d),1.7))" % (z0, ab, max(1, n - 1))
    return "scale=%d:%d:flags=bicubic,setsar=1,zoompan=z='%s':d=1:x='(iw-iw/zoom)*%.2f':y='(ih-ih/zoom)*%.2f':s=%dx%d:fps=%.4f" % (w * 2, h * 2, z, cx, cy, w, h, fps)


def mosh_fluss(ab, a, grenzen, W, H, w, h, fps, art="fluss", kraft="", merk=None):
    """Datamosh als Übergang, rein (v3.18). Nachricht 31.12.: „dass das Datamosh selber ist ja der Übergang, da braucht man dann nicht nochmal ein Blenden“. Bis v3.17 fing
    der neue Clip unscharf an und kam danach eine Sekunde lang Stelle für Stelle weich durch – beides nicht wieder einbauen.
    Bild a…Schnitt: der alte Clip zieht Schlieren. Ab dem Schnitt gibt es kein ganzes Bild mehr, nur noch die Bewegung des neuen Clips auf den Pixeln des alten.
    Danach springt es hart ins saubere Bild. grenzen = [Schnitt, weitere Schnitte im neuen Clip, Ende]. art = „fluss“ (Sog aus der Mitte) oder „ecke“. → Dekoder"""
    if merk and os.path.isfile(merk):
        os.utime(merk)
        with open(merk, "rb") as f:
            return mosh_dekoder(f.read(), W, H, fps[0])
    np = lazy_import("numpy", ["numpy"])
    k, b = grenzen[0], grenzen[-1]
    korn, vor = "scale=540:-2:flags=area,hqdn3d=3:2:5:4", k - a      # beide Fassungen (Vorschau, fertiges Video) rechnen aus gleich großen Bildern
    sps, pps, b0, bits = _mosh_bilder(_mosh_roh(ab(a - 1), "", w, h, 1, 12))
    aus, teile = [sps, pps, b0[0]], []
    wind = _mosh_wind(ab(a - 1), "", vor + 1)
    if vor:                                               # die stärkste Bewegung gleich am Anfang läuft einfach weiter
        reg = _mosh_regung(ab(a - 1), "", vor + 1)
        m = max(range(1, min(6, len(reg))), key=lambda i: reg[i], default=1)
        teile.append((ab(a - 1), korn, vor + 1, list(range(1, m + 1)) + [m] * (vor - m)))
    c = .5, .42
    if art == "ecke":                                     # das neue Motiv kommt aus der Ecke gegenüber; hatte das alte Bild schon eine Richtung, geht es darin weiter
        u = float(wind[1:, 0].mean()) if len(wind) > 1 else 0.0
        c = (1.0 if u > 0 else 0.0) if abs(u) > 2 * MOSH_WIND else 0.0 if _mosh_seite(ab(b - 1), "") > 0 else 1.0, 0.0
    for x, y in zip(grenzen, grenzen[1:]):
        teile.append((ab(x), korn + "," + mosh_sog(w, h, fps[1], b - k, MOSH_SOG.get(kraft, 3.4), *c, ab=x - k), y - x, list(range(y - x))))

    def kette(q):
        """Der ganze Übergang als Strom + wie weit die Farben am Ende vom neuen Clip weg sind."""
        rein, x, nr = q < 0, list(aus), 0                 # rein = neue Blöcke richten sich nie nach den alten Pixeln daneben: Farben stimmen genau, dafür weniger gemalt
        for t in teile:
            _, pps, P, _ = _mosh_bilder(_mosh_roh(t[0], t[1], w, h, t[2], abs(q), rein))
            if len(P) > 1:
                x.append(pps)
            for i in t[3]:
                nr = (nr + 1) % (1 << bits)
                x.append(_mosh_nummer(P[max(1, min(len(P) - 1, i))] if len(P) > 1 else x[-1], bits, nr))
        x = b"".join(b"\x00\x00\x00\x01" + y for y in x)
        r = subprocess.run([FFMPEG, "-v", "quiet", "-f", "h264", "-i", "-", "-vf", "trim=start_frame=%d,scale=16:16:flags=area,format=rgb24" % (b - a), "-frames:v", "1", "-f", "rawvideo", "-"],
                           input=x, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout
        return x, float(np.abs(np.frombuffer(r, np.uint8).astype(np.float32) - ziel).mean()) if len(r) == 768 == ziel.size else 99.0

    # Die alten Farben ziehen in den neuen Clip hinein. Meist sieht das gemalt aus, manchmal läuft es fast ins Schwarze. Wohin, lässt sich nicht vorhersagen: also mehrere
    # rechnen und die nehmen, die dem neuen Clip am Ende am nächsten kommt. Hilft keine, dann die mit genauen Farben.
    ziel = np.frombuffer(subprocess.run([FFMPEG, "-v", "error"] + ab(b - 1) + ["-an", "-vf", "scale=16:16:flags=area,format=rgb24", "-frames:v", "1", "-f", "rawvideo", "-"],
                                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL).stdout, np.uint8).astype(np.float32)
    with ThreadPoolExecutor(4) as ex:
        L = list(ex.map(kette, (30, 27, 33, -30)))
    x, weit = min(L[:3], key=lambda z: z[1])
    x = L[3][0] if weit > min(MOSH_WEIT, .4 * float(ziel.mean())) else x       # dunkle Clips: dort fällt schon weniger auf
    if merk:
        os.makedirs(STUECKE, exist_ok=True)
        t = "%s.%s" % (merk, uuid.uuid4().hex[:8])
        with open(t, "wb") as f:
            f.write(x)
        os.replace(t, merk)
    return mosh_dekoder(x, W, H, fps[0])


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


def mosh_video(src, dst, ereignisse, fps=("30", 30.0), filt=None, say=lambda m, p=None: None, takt=None, text="", malen=False, nur=None, look="", echt=None, masken=None, info=None, wer=None):
    """Datamosh ins fertig geschnittene Video. ereignisse = [(erstes Bild, Ende-Bild, Art, [Grenzen der Szenen darin])], nicht überlappend.
    Art = eine aus MOSH_ARTEN oder (Wirkung, Farbe) aus 55_wirkung.py; takt = Schläge in Bildern, text = Songtext dafür.
    filt = (Filterliste ab [0:v], letzter Name) läuft im selben Durchgang (Akzente). Ton wird übernommen.
    nur = (von, bis): schreibt nur diese Bilder, ohne Ton (Vorschau eines Punkts). echt = Maße des fertigen Videos: Die Vorschau rechnet darin und
    verkleinert erst danach, sonst sehen Punkte, Zeichen und Blöcke anders aus als im Ergebnis.
    wer = (Namen der Einstellungen, ihre ersten Bilder + Ende): damit teilen sich Vorschau und Video dasselbe Datamosh, siehe mosh_merk().
    info = dict: bekommt bei Personen-Effekten „person“ = größter Anteil der Person am Bild."""
    pr = media_probe(src)
    W, H = pr[0], pr[1]
    eW, eH = echt or (W, H)
    w, h = mosh_mass(eW, eH)
    gr = W * H * 3 // 2
    ab = lambda f: ["-ss", "%.4f" % max(0.0, (f - 0.4) / fps[1]), "-i", src]
    ev, farbe = {}, farb_angaben(src)
    for k, (a, b, art, gz) in enumerate(ereignisse):
        glas = None
        if art[0] == "brechung":                          # v2.75: das Glas ist der Clip davor, sonst eine Stelle weit weg im Video
            von, n_ = (max(0, a - 90), min(90, a)) if a >= 15 else ((a + b) // 2, 90)
            glas = (ab(von), "trim=end_frame=%d" % n_)
        if not isinstance(art, str):                      # v2.73: Riss, Lichtpunkte, Zeichen, Gravur
            gw, gh = (eW, eH) if art[0] in WIRK_ECHT or art[1] in WIRK_ECHT else (W, H)
            ev[a] = (b, lambda a=a, b=b, art=art, glas=glas, gz=gz, gw=gw, gh=gh: WirkBilder(ab(a), "", b - a, gw, gh, fps[0], Wirkung(art[0], art[1], gw, gh, fps[1], [t - a for t in takt or []], text, glas=glas, n=b - a, schnitte=[g_ - a for g_ in gz], saat=a, kraft=art[2] if len(art) > 2 else "",
                                                                                                             ende="ende" in art, hin=-1 if "links" in art else 1, look=look), farbe, (W, H)))
            continue
        if art in MOSH_MASKE:                             # v3.7: masken = {erstes Bild: (Aufnahme dieses Stücks, anderer Clip)}
            ev[a] = (b, lambda a=a, b=b, art=art: mosh_masken_bilder(art, *masken[a], b - a, W, H, fps[1], fps[0], [t - a for t in takt or []]))
            continue
        g = [a] + [x for x in gz if a < x < b] + [b]
        art, _, kraft = art.partition(":")
        if art == "schleife":
            ev[a] = (b, lambda a=a, b=b, kraft=kraft: MoshSchleife(src, ab(a - 1), b - a, W, H, w, h, fps, MOSH_KRAFT.get(kraft, 30)))
            say("Datamosh %d von %d …" % (k + 1, len(ereignisse)))
            continue
        if art in MOSH_UEBER:                             # v3.8: gz = [Schnitt, weitere Schnitte im neuen Clip]
            k_, z = gz[0], [x for x in gz[1:] if gz[0] < x < b]
            ev[a] = (b, lambda a=a, b=b, k_=k_, z=z, art=art, kraft=kraft: mosh_fluss(ab, a, [k_] + z + [b], W, H, w, h, fps, art, kraft, mosh_merk(wer, a, b, k_ - a, art, kraft, w, h) if wer else None))
            say("Datamosh %d von %d …" % (k + 1, len(ereignisse)))
            continue
        basis = a - 1 if a > 0 else 0
        strom = mosh_strom((ab(basis), ""), [(ab(x), "", y - x) for x, y in zip(g, g[1:])], art, w, h, fps[1], malen=art == "malen" or malen and art != "ziehen", grob=MOSH_KRAFT.get(kraft, 30), davor=(ab(max(0, a - 9)), "", min(9, a)) if a > 2 else None)
        ev[a] = (b, lambda strom=strom: mosh_dekoder(strom, W, H, fps[0]))
        say("Datamosh %d von %d …" % (k + 1, len(ereignisse)))
    fc, cur = filt or ([], "[0:v]")
    tmp = dst + ".mosh.mp4"
    rd = subprocess.Popen([FFMPEG, "-v", "error"] + (ab(nur[0]) if nur else ["-i", src]) + ["-an", "-pix_fmt", "yuv420p", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    wr = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "yuv420p", "-s", "%dx%d" % (W, H), "-r", fps[0]] + farbe +
                          ["-i", "-"] + ([] if nur else ["-i", src]) + (["-filter_complex", ";".join(fc), "-map", cur] if fc else ["-map", "0:v", "-vf", "setsar=1"] if nur else ["-map", "0:v"]) +
                          ([] if nur else ["-map", "1:a?", "-c:a", "copy"]) + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "19" if nur else "18", "-pix_fmt", "yuv420p", "-r", fps[0]]
                          + farbe + ["-movflags", "+faststart", tmp], stdin=subprocess.PIPE)
    n, bis, dek, fehlt = nur[0] if nur else 0, -1, None, 0
    try:
        while True:
            x = rd.stdout.read(gr)
            if len(x) < gr or nur and n >= nur[1]:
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
    if info is not None and getattr(getattr(dek, "w", None), "matte", None):
        info["person"] = dek.w.person
    if nur:
        return n - nur[0]
    logline("BILD-EFFEKT %s: %s%s" % (os.path.basename(dst), ", ".join("%s %.1f–%.1f s" % (e[2] if isinstance(e[2], str) else "/".join(e[2]), e[0] / fps[1], e[1] / fps[1]) for e in ereignisse),
                                   " · %d Bilder fehlten" % fehlt if fehlt else ""))
    return n


def mosh_teile(segs, picks, stellen, roh, takt, text, look, say=lambda m, p=None: None):
    """Wie mosh_video(), rechnet aber nur die Einstellungen neu, in denen ein Effekt steckt; alle anderen bleiben, wie sie sind (Kopie). Ein fertiges Teil
    wird gemerkt: Kommt ein Effekt dazu, ist nur dessen Einstellung dran. roh = alle Einstellungen aneinander. → True, wenn es geklappt hat."""
    F, _, _, _ = mix_raster(picks, None)
    L, i = [], 0                                          # [Pfad] oder [(erste, letzte Einstellung), Stellen]
    while i < len(segs):
        k, S = i, []
        while k < len(segs):                              # so viele Einstellungen zusammen, wie ein Effekt überspannt
            neu = [e for e in stellen if e not in S and F[i] <= e[0] < F[k + 1]]
            S += neu
            if all(e[1] <= F[k + 1] for e in S):
                break
            k += 1
        L.append(((i, min(k, len(segs) - 1)), S))
        i = k + 1
    namen, fertig = [os.path.basename(s) for s in segs], [0]

    def teil(x):
        (a, b), S = x
        if not S:
            return segs[a]
        ziel = os.path.join(STUECKE, "fx_%s.mp4" % hashlib.sha1(json.dumps([VERSION, MOSH_VER, namen, a, b, S, takt, text, look]).encode()).hexdigest()[:20])
        if not os.path.isfile(ziel):
            t = ziel[:-4] + ".%s.mp4" % uuid.uuid4().hex[:8]
            try:
                if mosh_video(roh, t, S, takt=takt, text=text, look=look, nur=(F[a], F[b + 1]), wer=(namen, F)) != F[b + 1] - F[a]:
                    raise RuntimeError("Bilder fehlen")
                os.replace(t, ziel)
            finally:
                if os.path.exists(t):
                    os.remove(t)
        fertig[0] += 1
        say("Effekte %d von %d …" % (fertig[0], sum(1 for y in L if y[1])))
        return ziel
    lst, neu = roh + ".txt", roh + ".teile.mp4"
    try:
        with ThreadPoolExecutor(2) as ex:
            P = list(ex.map(teil, L))
        def kopf(p):                                      # Bildmaße, Stufe und Grundqualität müssen gleich sein; Farb-Angaben dürfen abweichen wie bisher auch
            d = base64.b64decode((mp4_index(p) or {}).get("desc") or "")
            n = int.from_bytes(d[6:8], "big")
            return d[8:19], d[8 + n:]
        if len({kopf(p) for p in P}) != 1:
            raise RuntimeError("Teile passen nicht zusammen")
        with open(lst, "w", encoding="utf-8") as f:
            f.writelines("file '%s'\n" % p.replace("'", "'\\''") for p in P)
        run_ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", neu])
        n = len((mp4_index(neu) or {"s": []})["s"])
        if n != F[-1]:
            raise RuntimeError("%d statt %d Bilder" % (n, F[-1]))
        os.replace(neu, roh)
        logline("BILD-EFFEKT in %d von %d Einstellungen: %s" % (sum(b - a + 1 for (a, b), S in L if S), len(segs), ", ".join("%s %.1f s" % (e[2] if isinstance(e[2], str) else "/".join(e[2]), e[0] / 30.0) for e in stellen)))
        return True
    except (RuntimeError, OSError, ValueError, struct.error) as e:
        logline("Effekt in Teilen ging nicht (%s) – rechnet das ganze Video" % str(e)[-200:])
        return False
    finally:
        for p in (lst, neu):
            if os.path.exists(p):
                os.remove(p)


def mosh_stellen(picks, grid, drop, stufe, wahl_=None, note=None):
    """Wo es im geschnittenen Video zerfließt → [(erstes Bild, Ende-Bild, Art, Szenengrenzen)]. Beginnt immer auf einem Schnitt mit neuem
    Clip und endet auf einem Schnitt oder Schlag: das saubere Bild springt dann im Takt zurück. note = passt_mass() (v2.91): Bild und Song
    entscheiden, welche Schnitte es werden; ohne (ältere Rezepte) wie bisher nur der Takt."""
    if stufe not in MOSH_STUFEN or not picks:
        return []
    if wahl_ and wahl_[0] == "akzente":
        return akz_stellen(picks, grid, drop, stufe, wahl_[1], note)
    if wahl_:                                             # v2.73: braucht kein Bild davor, „immer“ heißt wirklich von Anfang bis Ende
        if stufe == "voll":
            return [(0, sum(int(round(p["L"] * 30)) for p in picks), wahl_, [])]
        return [(a, b, wahl_, []) for a, b, _, _ in mosh_stellen(picks, grid, drop, stufe, None, note)]
    F, S = [0], []                                        # S = Schnitte zu einem anderen Clip: ein Video, das in sich selbst fließt, sieht nach nichts aus
    for i, p in enumerate(picks):
        if i and p.get("path") != picks[i - 1].get("path"):
            S.append(F[-1])
        F.append(F[-1] + int(round(p["L"] * 30)))
    N, innen = F[-1], F[1:-1]
    beats = [int(round(b * 30)) for b in (grid or {}).get("beats") or []]
    downs = [int(round(b * 30)) for b in (grid or {}).get("downs") or []]
    if not S:                                             # ein Clip am Stück: an den Taktanfängen ziehen
        von = [d for d in downs if 30 < d < N - 30][::2] or list(range(60, max(61, N - 30), 120))
        if stufe == "voll":
            return [(von[0], N, "ziehen", innen)]
    elif stufe == "voll":                                 # jeder Clip malt mit den Farben des vorigen; nach gut 5 s neu ansetzen, sonst wird es ein dunkler Brei
        start = [S[0]]
        for f in S[1:]:
            if f - start[-1] >= 160 and N - f >= 50:
                start.append(f)
        return [(a, b, "schmelzen", innen) for a, b in zip(start, start[1:] + [N])]
    else:
        dunkel = {b for p, b in zip(picks, F[1:]) if (p.get("cstat") or {}).get("y", 1) < 0.14}      # aus einem fast schwarzen Bild lässt sich nichts malen
        von = [f for f in S if N - f >= 24 and f not in dunkel] or S
    D = int(round(drop * 30)) if drop else 0
    haupt = min(von, key=lambda f: abs(f - D)) if D and min(abs(f - D) for f in von) <= 45 else None
    if note and (haupt is None or stufe == "passt"):
        haupt = max(von, key=lambda f: note(f)[0] * (1.0 if 20 <= f <= N - 40 else .5))
    if haupt is None:                                     # kein Drop: der Schnitt am Taktanfang, der am nächsten an der Mitte liegt
        takt = lambda f: bool(downs) and min(abs(f - d) for d in downs) <= 4
        haupt = min(von, key=lambda f: abs(f - 0.45 * N) + (0 if takt(f) else 45))

    def ende(f, lang):
        """Bis zu einem Schnitt: springt das Bild mitten in der Einstellung zurück, wirkt es wie ein Fehler."""
        x = next((x for x in S + [N] if x - f >= lang), N) if S else N
        if x - f > 170:                                   # sehr lange Einstellung: auf einem Schlag aufhören
            x = min([b for b in beats if f + lang <= b < N - 10] or [min(N, f + lang)], key=lambda b: abs(b - f - lang - 20))
        return N if N - x < 12 else x
    aus = [(haupt, ende(haupt, 80 if S else 50), "beides" if S else "ziehen", innen)]
    if stufe != "drop":
        reihe = sorted(von, key=lambda f: 0 if downs and min(abs(f - d) for d in downs) <= 4 else 1)
        if note:                                          # die besten zuerst; wo das Bild den Effekt nicht trägt, bleibt es sauber
            reihe = sorted(von, key=lambda f: -note(f)[0])
        viel = max(1, int(round(N / 210.0)))              # „passend“: höchstens alle 7 s einer, sonst nutzt er sich ab
        for f in reihe:
            if stufe == "passt" and len(aus) >= viel:
                break
            if note and note(f)[1] < PASST_AB and (stufe == "passt" or len(aus) >= max(2, viel)):      # „öfter“ heißt aber mindestens so oft
                continue
            e = ende(f, 50 if S else 40)
            if f >= 20 and all(e + 30 <= a or f >= b + 30 for a, b, _, _ in aus):       # dazwischen ist das Bild kurz sauber
                aus.append((f, e, "schmelzen" if S else "ziehen", innen))
    return sorted(aus, key=lambda x: x[0])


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
        mk = not wahl and x.get("art") in MOSH_MASKE       # v3.7
        if mk:
            t["art"], t["takt"] = x["art"], [int(v) for v in (x.get("takt") or [])[:600]]
        t["glas"] = quelle(x["glas"]) if (mk or wahl and wahl[0] == "brechung") and isinstance(x.get("glas"), dict) else t["q"] if mk else None
        v = None if wahl or mk else x.get("vor")
        t["vor"] = teile[v]["datei"] if isinstance(v, int) and 0 <= v < len(teile) else quelle(v) if isinstance(v, dict) else None
        t["vorN"] = teile[v]["n"] if isinstance(v, int) and 0 <= v < len(teile) else 0
        t["datei"] = "mosh_%s.mp4" % hashlib.sha1(repr((MOSH_VER, t["q"], t["n"], t["art"], W, H, fps_txt, t["vor"]) + ((WIRK_VER, t["takt"], t["text"], t["glas"]) if wahl else ("maske", t["takt"], t["glas"]) if mk else ())).encode()).hexdigest()[:16]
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
    if not isinstance(t["art"], str):                     # v2.73: Riss, Lichtpunkte, Zeichen, Gravur
        ein, vf = _mosh_ein(t["q"], t["n"], t["fpsT"])
        w = Wirkung(t["art"][0], t["art"][1], W, H, t["fps"], t["takt"], t["text"], lambda m, *a: logline(m), glas=_mosh_ein(t["glas"], 90, t["fpsT"]) if t.get("glas") else None, n=t["n"], saat=int(t["q"][4] * 10))
        return mosh_datei(t, WirkBilder(ein, vf, t["n"], W, H, t["fpsT"], w, farb_angaben(t["q"][0])), t["art"][0], t0)
    if t["art"] in MOSH_MASKE:
        return mosh_datei(t, mosh_masken_bilder(t["art"], t["q"], t["glas"], t["n"], W, H, t["fps"], t["fpsT"], t["takt"]), t["art"], t0)
    w, h = mosh_mass(W, H)
    szene = _mosh_ein(t["q"], t["n"], t["fpsT"]) + (t["n"],)
    if isinstance(t["vor"], str):                         # das Stück davor zerfließt auch: an seinem letzten Bild weitermachen
        d = lambda k: (["-ss", "%.4f" % max(0.0, (t["vorN"] - k - .4) / t["fps"]), "-i", os.path.join(motor_dir(), t["vor"])], "")
        basis, davor = d(1), d(9) + (min(9, t["vorN"]),)
    else:
        q = t["vor"] or t["q"]
        k = min(8, int(q[4] * t["fps"]))
        basis, davor = _mosh_ein(q, 1, t["fpsT"]), _mosh_ein(q[:4] + (q[4] - k / t["fps"],), k + 1, t["fpsT"]) + (k + 1,)
    art = t["art"] if t["vor"] else "ziehen"              # nichts davor (erstes Stück, gleicher Clip läuft weiter) → nur ziehen
    mosh_datei(t, mosh_dekoder(mosh_strom(basis, [szene], art, w, h, t["fps"], malen=art != "ziehen", davor=davor), W, H, t["fpsT"]), art, t0)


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
