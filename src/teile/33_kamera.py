def ramp_need(L, speed, ramp):
    """Wie viele Sekunden Quellmaterial eine Einstellung mit Tempo-Rampe verbraucht."""
    if not ramp:
        return L * speed
    _, R, s1 = ramp
    return speed * (L - R) + (speed + s1) / 2.0 * R


def ramp_filters(L, speed, ramp):
    """Tempo-Rampe (v2.3): Tempo ändert sich weich (linear über die Zeit des Videos), statt zu springen.
    „up“ = die letzten R Sekunden beschleunigen von speed auf s1 – zieht in den Drop hinein;
    „down“ = die ersten R Sekunden kommen schnell an und bremsen auf speed ab. setpts bildet die Quellzeit T
    auf die Videozeit ab (Umkehrung der quadratischen Kurve); im schnellen Teil werden 3 Bilder gemischt
    (Bewegungsunschärfe wie bei einer echten Kamera), sonst ruckelt es."""
    kind, R, s1 = ramp
    s0, T = speed, "(PTS-STARTPTS)*TB"
    if kind == "up":
        A = max(0.0, L - R)
        k = (s1 - s0) / R
        ex = "if(lt(%s\\,%.4f)\\,%s/%.4f\\,%.4f+(sqrt(%.5f+%.5f*(%s-%.4f))-%.4f)/%.5f)" % (
            T, s0 * A, T, s0, A, s0 * s0, 2 * k, T, s0 * A, s0, k)
        en = "gte(t\\,%.3f)" % (A + R * 0.25)
    else:
        a = (s1 - s0) / (2.0 * R)
        inR = (s1 + s0) / 2.0 * R
        ex = "if(lt(%s\\,%.4f)\\,(%.4f-sqrt(max(0\\,%.5f-%.5f*%s)))/%.5f\\,%.4f+(%s-%.4f)/%.4f)" % (
            T, inR, s1, s1 * s1, 4 * a, T, 2 * a, R, T, inR, s0)
        en = "lt(t\\,%.3f)" % (R * 0.75)
    return ["setpts='(%s)/TB'" % ex,
            "split[ra][rb];[rb]tmix=frames=3[rt];[ra][rt]overlay=enable='%s'" % en]


def subj_expr(subj, L, speed, reverse, axis=1):
    """Motiv-Lage (aus subject_track) als ffmpeg-Ausdruck über die Zeit t der Einstellung → Anteil 0…1 (stückweise linear).
    Unsichere Motive werden zur Mitte gezogen."""
    if not subj or not subj.get("pts"):
        return None
    conf = float(subj.get("conf") or 0)
    if conf < 0.1:
        return None
    w = min(1.0, conf / 0.3) * (1.0 if axis == 1 else 0.5)
    lo, hi = (0.18, 0.82) if axis == 1 else (0.3, 0.7)
    pts = [(float(q[0]), min(hi, max(lo, 0.5 + (float(q[axis]) - 0.5) * w))) for q in subj["pts"]]
    step = max(1, int(len(pts) / 12.0 + 0.999))
    pts = pts[::step] + ([pts[-1]] if (len(pts) - 1) % step else [])
    span = L * speed
    T = "(%.4f-t*%.4f)" % (span, speed) if reverse else "(t*%.4f)" % speed
    if len(pts) == 1:
        return "%.4f" % pts[0][1]
    e = "%.4f" % pts[-1][1]
    for (t0, v0), (t1, v1) in reversed(list(zip(pts, pts[1:]))):
        e = "if(lt(%s\\,%.3f)\\,%.4f+(%.4f)*(%s-%.3f)/%.3f\\,%s)" % (T, t1, v0, v1 - v0, T, t0, max(0.01, t1 - t0), e)
    return "if(lt(%s\\,%.3f)\\,%.4f\\,%s)" % (T, pts[0][0], pts[0][1], e)


def zoom_mid(W, H, z, dx="0", dy="0"):
    """v2.35: Zoom um die Mitte eines W×H-Bilds. Vorher hinter scale(eval=frame) ein crop mit x='(iw-ow)/2' – crop kennt aber nur
    die Größe vom Start (iw ändert sich pro Bild nicht mit), also zoomte alles aus der Ecke oben links und das Bild rutschte schräg weg
    (Hook-Push-in, Zoom-Durchflug, Fokus, Zoom-Punch). Jetzt rechnet crop die Größe pro Bild selbst aus demselben Ausdruck."""
    sw, sh = "2*trunc(%d*(%s)/2)" % (W, z), "2*trunc(%d*(%s)/2)" % (H, z)
    return ["scale=w='%s':h='%s':eval=frame:flags=bicubic" % (sw, sh),
            "crop=%d:%d:x='max(0\\,min(%s-%d\\,(%s-%d)/2+%s))':y='max(0\\,min(%s-%d\\,(%s-%d)/2+%s))'"
            % (W, H, sw, W, sw, W, dx, sh, H, sh, H, dy)]


def seg_filter(W, H, L, speed, look, chaos, rnd, reverse, crop=None, hook=False, edge=None, grade=None, ramp=None, pan=0, subj=None, tight=False):
    """Pro Einstellung: Ausschnitt, Tempo, Kamerabewegung, Look.
    v1.8: „organische“ Kamera statt starrem Ken-Burns – langsamer, weich beschleunigter Schwenk (höchstens ~3 %
    der Bildbreite pro Sekunde) plus ganz leichtes Atmen wie aus der Hand. Die Hook-Einstellung am Anfang
    bekommt stattdessen einen langsamen Push-in (zieht hinein, ohne zu hetzen)."""
    p = []
    if reverse:
        p.append("reverse")
    if crop:
        p.append(crop)
    if ramp:
        p += ramp_filters(L, speed, ramp)
    elif abs(speed - 1) > 0.01:
        p.append("setpts=PTS/%.3f" % speed)
    z = rnd.uniform(1.07, 1.13) * (PUNCH_ZOOM if tight and subj is not None else 1.0)   # v2.15 Ranschnitt: enger
    p.append("scale=%d:%d:force_original_aspect_ratio=increase" % (even(W * z), even(H * z)))
    SX, SY = subj_expr(subj, L, speed, reverse, 1), subj_expr(subj, L, speed, reverse, 2)
    if subj is not None:
        # v2.15: Ausschnitt sitzt auf dem Motiv und folgt ihm (statt Zufallsstelle + Zufallsschwenk). Ohne klares Motiv: Mitte.
        cxe = "iw*(%s)-ow/2" % (SX or "0.5")
        cye = "ih*(%s)-oh/2" % (SY or "0.5")
        if subj.get("u"):                                              # v3.2: Person – passt sie ganz hinein, sitzt sie mittig, sonst bleibt der Kopf im Bild
            cye = "if(lt(ih*%.4f\\,oh*0.86)\\,ih*%.4f-oh/2\\,ih*%.4f-oh*0.07)" % (subj["u"] - subj["o"], (subj["u"] + subj["o"]) / 2, subj["o"])
        aw_, ah_ = W * 0.0022, H * 0.0022
        f1_, f2_, q1, q2 = rnd.uniform(1.1, 2.0), rnd.uniform(2.6, 3.8), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
        wob_ = lambda a, ph: "%.2f*(sin(t*%.2f+%.2f)+0.45*sin(t*%.2f+%.2f))" % (a, f1_, ph, f2_, ph * 1.7)
        cam = (hook if isinstance(hook, str) else "push") if hook else rnd.choice(["push", "hold", "hold"])
        zpost = None
        if tight:
            cam = "hold"                                               # nah: ruhig auf dem Motiv bleiben
        E_ = "(1-cos(PI*min(t/%.3f\\,1)))/2" % max(0.3, L)
        if cam in ("push", "pull"):
            k = rnd.uniform(0.06, 0.09) if hook else rnd.uniform(0.03, 0.05)
            Z = E_ if cam == "push" else "(1-%s)" % E_
            zpost = "1+%.3f*%s" % (k, Z)                               # v2.35: nach dem Ausschnitt, um dessen Mitte (= Motiv)
        elif cam == "drift":                                           # vom Rand her aufs Motiv gleiten
            sd = rnd.choice([-1, 1])
            cxe = "iw*(%s)-ow/2+(iw-ow)*%.3f*(1-%s)" % (SX or "0.5", 0.25 * sd, E_)
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,%s+%s))':y='max(0\\,min(ih-oh\\,%s+%s))'"
                 % (W, H, cxe, wob_(aw_ * (1.3 if cam == "still" else 1), q1), cye, wob_(ah_ * (1.3 if cam == "still" else 1), q2)))
        if zpost:
            p += zoom_mid(W, H, zpost)
        if grade:
            p.append(grade)
        p += edge_filters(W, H, L, edge)
        p += look_chain(look, W, H, rnd, chaos, L)
        p.append("fps=30,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=3")
        return ",".join(p)
    E = "(1-cos(PI*min(t/%.3f\\,1)))/2" % max(0.3, L)          # weich an- und auslaufen
    aw, ah = W * 0.0022, H * 0.0022
    f1, f2, ph1, ph2 = rnd.uniform(1.1, 2.0), rnd.uniform(2.6, 3.8), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
    wob = lambda a, ph: "%.2f*(sin(t*%.2f+%.2f)+0.45*sin(t*%.2f+%.2f))" % (a, f1, ph, f2, ph * 1.7)
    cam = (hook if isinstance(hook, str) else "push") if hook else None
    if cam in ("push", "pull"):
        k = rnd.uniform(0.06, 0.09)
        Z = E if cam == "push" else "(1-%s)" % E                     # rein- bzw. rausziehen
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,(iw-ow)/2+%s))':y='max(0\\,min(ih-oh\\,(ih-oh)/2+%s))'"
                 % (W, H, wob(aw, ph1), wob(ah, ph2)))
        p += zoom_mid(W, H, "1+%.3f*%s" % (k, Z))
    elif cam == "still":                                               # ruhig aus der Hand, nur Atmen
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,(iw-ow)/2+%s))':y='max(0\\,min(ih-oh\\,(ih-oh)/2+%s))'"
                 % (W, H, wob(aw * 1.3, ph1), wob(ah * 1.3, ph2)))
    elif cam == "drift":                                               # langsam seitlich gleiten, über die ganze Breite
        sd = rnd.choice([-1, 1])
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,(iw-ow)*(%.3f+(%.3f)*%s)+%s))':y='max(0\\,min(ih-oh\\,(ih-oh)/2+%s))'"
                 % (W, H, 0.5 - 0.42 * sd, 0.84 * sd, E, wob(aw, ph1), wob(ah, ph2)))
    else:
        d = min(0.4, 0.03 * max(L, 0.3) / (z - 1))                       # Schwenk-Weg relativ zum Spielraum
        x0, y0 = rnd.uniform(0.2, 0.8), rnd.uniform(0.25, 0.75)
        sd = rnd.choice([-1, 1])
        dx, dy = d * (pan or sd) * rnd.uniform(0.5, 1), d * rnd.uniform(-0.5, 0.5)   # pan: Richtung vom Match-Cut
        x0, y0 = min(max(x0, max(0, -dx)), min(1, 1 - dx)), min(max(y0, max(0, -dy)), min(1, 1 - dy))
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,(iw-ow)*(%.3f+(%.3f)*%s)+%s))':y='max(0\\,min(ih-oh\\,(ih-oh)*(%.3f+(%.3f)*%s)+%s))'"
                 % (W, H, x0, dx, E, wob(aw, ph1), y0, dy, E, wob(ah, ph2)))
    if grade:
        p.append(grade)                                               # Farbabgleich vor Übergang + Look
    p += edge_filters(W, H, L, edge)
    p += look_chain(look, W, H, rnd, chaos, L)
    p.append("fps=30,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=3")
    return ",".join(p)


# Übergänge v2.0: keine Überblendung zweier Bilder mehr (das wirkt wie Diashow/PowerPoint), sondern eine
# KAMERABEWEGUNG, die über einen harten Schnitt hinwegläuft – so wie Cutter „unsichtbare Übergänge“ bauen:
# die alte Einstellung reißt weg / zoomt hinein / verschwimmt, Schnitt, die neue kommt aus derselben Bewegung an.
# Alles läuft innerhalb der Einstellung (scale/crop/eq mit Zeitausdruck, Unschärfe stufenweise) – schnell, kein xfade.
EDGE_KINDS = {"whip": "Reißschwenk", "zoom": "Zoom-Durchflug", "focus": "Unschärfe-Schnitt", "flash": "Blitz-Schnitt",
              "glitch": "Glitch-Schnitt", "punch": "Punch-in"}


def edge_filters(W, H, L, edge):
    """Filter für Ein- und Ausgang einer Einstellung. edge = {"in": (art, dauer, richtung), "out": (…)}."""
    if not edge:
        return []
    f, Z, DX, DY, B = [], [], [], [], []
    blur = []                                          # (start, ende, sigmaX, sigmaY)

    def stages(a, b, peak, axis, rising):
        n = 4
        for k in range(n):
            s0, s1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            lvl = peak * ((k + 1) / float(n) if rising else (n - k) / float(n)) ** 1.6
            blur.append((s0, s1, lvl if axis in ("x", "xy") else 0.01, lvl if axis in ("y", "xy") else 0.01))
    for side in ("out", "in"):
        e = edge.get(side)
        if not e:
            continue
        kind, d, dr = e
        d = max(1 / 30.0, min(d, L * 0.45))
        if side == "out":
            a, b = L - d, L
            u = "clip((t-%.4f)/%.4f\\,0\\,1)" % (a, d)        # 0 → 1 bis zum Schnitt
        else:
            a, b = 0.0, d
            u = "(1-clip(t/%.4f\\,0\\,1))" % d               # 1 → 0 nach dem Schnitt
        if kind == "whip":
            Z.append("0.24*%s" % u)
            sg = (-1 if dr in ("l", "u") else 1) * (1 if side == "out" else -1)   # raus und rein in dieselbe Richtung
            (DX if dr in ("l", "r") else DY).append("%d*0.11*pow(%s\\,1.7)" % (sg, u))
            stages(a, b, 46 if dr in ("l", "r") else 40, "x" if dr in ("l", "r") else "y", side == "out")
        elif kind == "zoom":
            Z.append("%s*pow(%s\\,2)" % ("0.65" if side == "out" else "0.45", u))
            stages(a, b, 9, "xy", side == "out")
        elif kind == "focus":
            Z.append("0.05*%s" % u)
            stages(a, b, 26, "xy", side == "out")
            B.append("0.06*%s" % u)
        elif kind == "flash":
            B.append("%s*pow(%s\\,%s)" % ("0.75" if side == "out" else "0.55", u, "1.5" if side == "out" else "2.5"))
        elif kind == "punch":
            Z.append("0.16*pow(%s\\,2.2)" % u)
        elif kind == "glitch":
            for k in range(3):
                s0 = a + d * k / 3.0
                f.append("rgbashift=rh=%d:bh=%d:rv=%d:enable='between(t\\,%.4f\\,%.4f)'"
                         % (-(8 + 6 * k), 8 + 6 * k, 3 * k, s0, s0 + d / 3.0))
            DX.append("%s*%d*(mod(floor(t*60)\\,2)*2-1)*%s" % ("1", int(W * 0.012), u))
    if Z or DX or DY:
        zs = "(1+%s)" % "+".join(Z) if Z else "1"
        dx = "+".join("(%s)*iw" % x for x in DX) or "0"
        dy = "+".join("(%s)*ih" % x for x in DY) or "0"
        f += zoom_mid(W, H, zs, dx.replace("iw", str(W)), dy.replace("ih", str(H)))
    for s0, s1, sx, sy in blur:
        f.append("gblur=sigma=%.2f:sigmaV=%.2f:steps=2:enable='between(t\\,%.4f\\,%.4f)'" % (sx, sy, s0, s1))
    if B:
        f.append("eq=brightness='%s':eval=frame" % "+".join(B))
    return f
