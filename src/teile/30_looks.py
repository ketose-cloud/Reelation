# ---------------------------------------------------------------- Film-LUTs (v2.3)
# Echte 3D-Farbtabellen (.cube, 33³) statt nur eq/colorbalance: eine LUT kann Farben abhängig von Helligkeit UND
# Farbton verbiegen (Schatten türkis, Haut warm, Lichter weich abgerundet, Grün Richtung Oliv) – das macht den
# Unterschied zwischen „Filter drauf“ und „gegradet“. Die Tabellen werden hier selbst berechnet (keine fremden
# Dateien, keine Lizenzfragen) und in ~/ReelGenerator/luts/ zwischengespeichert. Vorbilder: Kino-Kopierfilm,
# Portrait-Negativfilm, Kunstlicht-Film bei Tageslicht, Bleichbad-Entwicklung.
LUT_DIR = os.path.join(HOME, "luts")
LUT_VER = 1
LUT_SIZE = 33


def _lut_apply(name, c, np):
    def luma(x):
        return (x[..., 0] * 0.2126 + x[..., 1] * 0.7152 + x[..., 2] * 0.0722)[..., None]

    def sat(x, k):
        y = luma(x)
        return y + (x - y) * k

    def scurve(x, k):                                       # Kontrast mit weichem Fuß und weicher Schulter
        x = np.clip(x, 0, 1)
        return x + k * (x * x * (3 - 2 * x) - x)

    def split(x, sh, hi):                                   # Farbe in Schatten bzw. Lichter mischen
        y = luma(x)
        return x + (1 - y) ** 2 * np.array(sh) + y ** 2 * np.array(hi)

    def lift(x, b, w):                                      # Film erreicht nie ganz Schwarz/Weiß
        return b + x * (w - b)

    def dominant(x, ch):                                    # wie stark ein Kanal die Farbe bestimmt (0…1)
        o = [i for i in range(3) if i != ch]
        return np.clip((x[..., ch] - np.maximum(x[..., o[0]], x[..., o[1]])) * 3.0, 0, 1)[..., None]
    if name == "kino":
        c = sat(c, 1.06)
        c = scurve(c, 0.55)
        c = split(c, (-0.035, 0.012, 0.04), (0.045, 0.015, -0.045))
        y = luma(c)
        c = y + (c - y) * (1 - 0.4 * y ** 2)               # Lichter entsättigen, wie Kopierfilm
        c = c + dominant(c, 1) * np.array([0.02, -0.03, 0.03])   # Grün → leicht türkis
        c = lift(c, 0.035, 0.955)
    elif name == "portrait":
        c = scurve(c, 0.15)
        c = c * np.array([1.03, 1.0, 0.95])                # warmes Licht
        c = split(c, (0.02, 0.012, -0.005), (0.05, 0.025, -0.035))
        c = sat(c, 0.88)
        c = c + dominant(c, 1) * np.array([0.05, 0.0, -0.03])    # Grün → Oliv/Gelbgrün, Pastell
        c = c + dominant(c, 0) * np.array([0.0, 0.025, 0.015])   # Rot/Haut weicher, Richtung Pfirsich
        c = lift(c, 0.05, 0.97)
    elif name == "kunstlicht":
        c = c * np.array([0.93, 1.0, 1.09])                # Kunstlicht-Film bei Tageslicht: kühl
        c = scurve(c, 0.35)
        c = split(c, (-0.02, 0.02, 0.05), (0.0, 0.015, 0.03))
        c = c + dominant(c, 0) * np.array([0.06, -0.01, -0.02])  # Rot bleibt kräftig (Neon, Rücklichter)
        c = sat(c, 1.05)
        c = lift(c, 0.03, 0.97)
    elif name == "bleich":
        c = sat(c, 0.45)
        c = scurve(c, 0.85)
        c = split(c, (0.0, 0.006, 0.02), (0.01, 0.005, -0.005))
        c = lift(c, 0.02, 0.98)
    return np.clip(c, 0, 1)


def film_lut(name):
    """Pfad zur .cube-Datei (wird beim ersten Mal berechnet) – oder None, wenn numpy fehlt."""
    path = os.path.join(LUT_DIR, "%s_v%d.cube" % (name, LUT_VER))
    if os.path.isfile(path):
        return path
    try:
        np = lazy_import("numpy", ["numpy"])
    except Exception:
        return None
    n = LUT_SIZE
    g = np.linspace(0, 1, n)
    b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")         # .cube: Rot läuft am schnellsten
    c = _lut_apply(name, np.stack([r_, g_, b_], axis=-1).reshape(-1, 3), np)
    os.makedirs(LUT_DIR, exist_ok=True)
    tmp = "%s.%s.part" % (path, uuid.uuid4().hex[:8])          # je Schnitt eine: mehrere rechnen beim allerersten Mal gleichzeitig
    with open(tmp, "w") as f:
        f.write('TITLE "Reelation %s"\nLUT_3D_SIZE %d\n' % (name, n))
        f.write("\n".join("%.5f %.5f %.5f" % tuple(v) for v in c) + "\n")
    os.replace(tmp, path)
    return path


def ff_quote(path):
    """Pfad für einen ffmpeg-Filter in einfache Anführungszeichen setzen."""
    return "'" + path.replace("\\", "/").replace("'", "'\\''") + "'"


def halation(W, H, opacity, tint=None, rgb=False):
    """Lichthof um helle Stellen (Licht streut im Film zurück) – optional rot gefärbt wie bei Kunstlicht-Film.
    Achtung: ohne rgb=True landet ein gefärbter Schein in YUV-Ebenen (verschiebt Farben Richtung Magenta) – Neon Noir,
    Infrarot und Kunstlicht sind genau SO abgestimmt und bleiben so. Neue Looks nehmen rgb=True (echtes Mischen in RGB)."""
    mix = ",colorchannelmixer=rr=1:gg=%.2f:bb=%.2f" % tint if tint else ""
    if rgb:
        return ("format=gbrp,split[ha][hb];[hb]scale=%d:%d,curves=all='0/0 0.68/0 1/1',gblur=sigma=3%s,format=gbrp,scale=%d:%d[hg];"
                "[ha][hg]blend=all_mode=screen:all_opacity=%.2f,format=yuv420p" % (even(W / 4), even(H / 4), mix, W, H, opacity))
    return ("split[ha][hb];[hb]scale=%d:%d,curves=all='0/0 0.68/0 1/1',gblur=sigma=3%s,scale=%d:%d[hg];"
            "[ha][hg]blend=all_mode=screen:all_opacity=%.2f" % (even(W / 4), even(H / 4), mix, W, H, opacity))


def color_stats(path, start, dur, crop=None):
    """Farbe einer Einstellung: Mittelwert R/G/B, Helligkeit + Kontrast (Std.), Farbigkeit – aus 3 Bildern (32×18)."""
    dur = max(0.4, float(dur))
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + \
        "fps=%.4f,scale=32:18:flags=area,format=rgb24" % (3.0 / dur)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, start), "-t", "%.2f" % dur, "-i", path,
                            "-vf", vf, "-frames:v", "3", "-an", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    except Exception:
        return None
    raw = r.stdout
    n = len(raw) // 3
    if n < 32 * 18:
        return None
    R, G, B = raw[0::3], raw[1::3], raw[2::3]
    mr, mg, mb = sum(R) / n / 255.0, sum(G) / n / 255.0, sum(B) / n / 255.0
    Y = [(0.299 * a + 0.587 * b + 0.114 * c) / 255.0 for a, b, c in zip(R, G, B)]
    my = sum(Y) / n
    sy = (sum((y - my) ** 2 for y in Y) / n) ** 0.5
    chroma = sum(max(a, b, c) - min(a, b, c) for a, b, c in zip(R[::4], G[::4], B[::4])) / len(R[::4]) / 255.0
    return {"r": round(mr, 4), "g": round(mg, 4), "b": round(mb, 4), "y": round(my, 4), "sy": round(sy, 4),
            "sat": round(chroma, 4)}


def look_chain(look, W, H, rnd, chaos, seglen=1.0):
    if look == "mix":
        look = rnd.choice(MIX_LOOKS)
    lowres = lambda d: "scale=%d:%d,scale=%d:%d" % (even(W / d), even(H / d), W, H)
    L = {
        "orig": ["null"],                                   # v3.1: gar nichts drüber
        "clean": ["eq=saturation=1.08:contrast=1.03"],
        "roh": [lowres(2.6), "gblur=sigma=0.6", "rgbashift=rh=-2:bh=2",
                "eq=saturation=1.22:contrast=1.06:brightness=0.01", "noise=alls=12:allf=t+u", "vignette=PI/4.5"],
        "vhs": [lowres(4), "gblur=sigma=1.1", "rgbashift=rh=-4:bh=4:rv=1",
                "eq=saturation=1.45:contrast=1.08:brightness=0.03:gamma=1.05", "noise=alls=18:allf=t+u", "vignette=PI/4.5"],
        "dream": [lowres(2.5), "split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.55",
                  "eq=saturation=1.3:brightness=0.02", "noise=alls=12:allf=t+u", "vignette=PI/5"],
        "film": ["eq=contrast=0.92:saturation=0.8:brightness=0.03",
                 "colorbalance=rs=0.06:gs=0.02:bs=-0.06:rh=0.04:bh=-0.04", "noise=alls=20:allf=t+u", "vignette=PI/4"],
        "dusk": [lowres(2), "gblur=sigma=0.7",
                 "curves=all='0/0.07 0.5/0.47 1/0.93'",
                 "colorbalance=rs=0.05:gs=-0.02:bs=0.16:rm=0.03:bm=0.09:rh=-0.02:bh=0.05",
                 "eq=saturation=0.85:contrast=1.04:brightness=-0.03", "noise=alls=9:allf=t+u", "vignette=PI/4"],
        # Organisch (v2.9, Nutzer: „zu unbearbeitet, ich check nicht, was da anders ist“): jetzt Super-8-Heimfilm –
        # warm, Schwarz milchig angehoben, Lichter weich, sichtbares Korn, kräftige Vignette, leichtes Helligkeits-Pumpen.
        "organic": [lowres(2.2), "gblur=sigma=0.6",
                    "curves=all='0/0.07 0.25/0.24 0.5/0.53 0.8/0.84 1/0.93'",
                    "colorbalance=rs=0.08:gs=0.02:bs=-0.09:rm=0.05:bm=-0.05:rh=0.05:gh=0.02:bh=-0.08",
                    "eq=saturation=0.92:contrast=1.04:brightness='0.012*sin(2*PI*t*5.3)+0.008*sin(2*PI*t*11.7)':eval=frame",
                    halation(W, H, 0.3, (0.8, 0.55), rgb=True), "noise=alls=22:allf=t+u", "vignette=PI/3.4"],
        "night": ["eq=saturation=0.75:contrast=1.15:brightness=-0.04",
                  "colorbalance=rs=0.08:bs=0.18:rm=0.05:bm=0.12", "noise=alls=10:allf=t", "vignette=PI/4"],
        # v2.4 „wenige, aber krass verschiedene“: vier Looks, die man auf den ersten Blick auseinanderhält
        # Neon Noir: Schwarz abgesoffen, Schatten türkis, Lichter magenta und glühend
        "neonnoir": ["curves=all='0/0 0.18/0.03 0.5/0.45 0.85/0.93 1/1'",
                     "colorbalance=rs=-0.18:gs=0.04:bs=0.16:rm=-0.04:bm=0.06:rh=0.14:gh=-0.1:bh=0.1",
                     "eq=saturation=1.45:contrast=1.08", halation(W, H, 0.45, (0.25, 0.85)), "noise=alls=8:allf=t", "vignette=PI/3.6"],
        # Schwarzweiß hart: tiefes Schwarz, helle Lichter, grobes Korn
        # v2.17: Schein jetzt in RGB – vorher landete er in den Farbebenen und das „Schwarzweiß“ war lila (G ≈ 17 unter R/B)
        "sw": ["hue=s=0", "curves=all='0/0 0.12/0.02 0.5/0.5 0.88/0.98 1/1'", "eq=contrast=1.22",
               halation(W, H, 0.2, rgb=True), "noise=c0s=22:c0f=t", "vignette=PI/4"],
        # Infrarot (wie Aerochrome-Film): Grün wird pink-rot, Himmel bleibt blau, Haut gelblich
        "infrarot": ["colorchannelmixer=rr=0.6:rg=0.55:rb=0:gr=0.75:gg=0.15:gb=0.1:br=0:bg=0.15:bb=0.85",
                     "eq=saturation=1.6:contrast=1.12", halation(W, H, 0.22, (0.55, 0.8)), "noise=alls=10:allf=t", "vignette=PI/4.5"],
        # Digicam 2003: kleine Auflösung, überbelichtet, kühl, überschärft, Farbrauschen
        # v3.2: helle Clips wurden flächig weiß (Himmel, Wände: 40–55 % vom Bild) – die Lichter laufen jetzt weich aus
        "y2k": [lowres(3), "eq=brightness=0.03:gamma=1.22:saturation=1.35:contrast=1.03",
                "colorbalance=rs=-0.1:gs=0.02:bs=0.14:rm=-0.06:gm=0.04:bm=0.1:rh=-0.04:bh=0.06",
                "curves=all='0/0.05 0.35/0.42 0.7/0.79 0.9/0.94 1/1'",
                "unsharp=5:5:1.8:5:5:0.0", "noise=c0s=5:c1s=18:c2s=18:allf=t"],
    }.get(look)
    if L is None:                                           # Film-LUT-Looks (v2.3)
        lut = film_lut(look if look in FILM_LUTS else "kino")
        L = ["lut3d=file=%s:interp=tetrahedral" % ff_quote(lut)] if lut else ["eq=contrast=1.08:saturation=0.95"]
        L += {"kino": [halation(W, H, 0.16), "noise=alls=8:allf=t", "vignette=PI/5"],
              "portrait": ["gblur=sigma=0.45", halation(W, H, 0.12), "noise=alls=9:allf=t", "vignette=PI/5.5"],
              "kunstlicht": [halation(W, H, 0.34, (0.38, 0.22)), "noise=alls=11:allf=t", "vignette=PI/4.6"],
              "bleich": ["noise=alls=13:allf=t", "vignette=PI/4.3"]}.get(look, [])
    extra = []
    rate = 0.7 if chaos in (True, "on") else (0.45 if seglen <= 2.0 else 0.0) if chaos == "light" else 0
    if rate and rnd.random() < rate:
        fx = {
            "farbe": "hue=h=t*%d" % rnd.choice([120, 240, 360]),            # Farben laufen durch
            "sw": "hue=s=0,eq=contrast=1.35",                                  # hartes Schwarzweiß
            "rgb": "rgbashift=rh=-16:bh=16:gv=6",                              # starker Farbversatz
            "spiegel": "crop=%d:%d:0:0,split[ma][mb];[mb]hflip[mc];[ma][mc]hstack" % (even(W / 2), H),
            "invert": "negate",
            "blitz": "eq=brightness=0.55:enable='lt(t,0.07)'",                 # Blitz am Schnitt
            "flip": "hflip",
        }
        keys = rnd.sample(list(fx), rnd.choice([1, 1, 2]))
        extra += [fx[k] for k in keys]
    return L + extra
