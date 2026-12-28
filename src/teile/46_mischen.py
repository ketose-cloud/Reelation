# ---------------------------------------------------------------- Neu mischen (v3.0)
# „Neu mischen“ soll deutlich etwas anderes bringen, und was du behalten willst, bleibt genau da stehen, wo es ist. Bis v2.98 führte jeder Entwurf die
# Clips in derselben Reihenfolge ein; bei „Ruhig“ lag deshalb in 80 % der Zeit wieder derselbe Clip an derselben Stelle.
MIX_ANDERS = 6.0


def mix_reihe(sources, rnd):
    """Neue Reihenfolge ab Clip 2. Clip 1 macht weiter den Anfang, den hast du dir ausgesucht."""
    kopf, rest = [s for s in sources if s.get("first")], [s for s in sources if not s.get("first")]
    rnd.shuffle(rest)
    return kopf + rest


def mix_folge(picks):
    """[(von, bis, Clip-Pfad, Start im Clip, Tempo)] über die Zeit."""
    out, t = [], 0.0
    for p in picks:
        out.append((t, t + p["L"], p["path"], p["start"], p["speed"]))
        t += p["L"]
    return out


def mix_gleich(picks, alt):
    """Wie viel vom Video genauso aussieht wie vorher: gleicher Clip zur gleichen Zeit zählt 1, gleiche Stelle darin doppelt."""
    neu, ges, n = mix_folge(picks), sum(p["L"] for p in picks), 0.0
    for a, b, pf, st, sp in neu:
        for a2, b2, pf2, st2, sp2 in alt:
            u = min(b, b2) - max(a, a2)
            if u > 0 and pf == pf2:
                m = max(a, a2)
                n += u * (2.0 if abs(st + (m - a) * sp - st2 - (m - a2) * sp2) < 0.5 else 1.0)
    return n / max(0.1, ges)


def mix_behalten(rec, ks):
    """Die behaltenen Einstellungen (Nummern wie in der Leiste) mit allem, was ihr Aussehen ausmacht: [(von, bis, [Einstellungen])]."""
    G, plan, t, zeit = tausch_gruppen(rec["picks"]), rec.get("plan") or {}, 0.0, []
    for p in rec["picks"]:
        zeit.append(t)
        t += p["L"]
    out = []
    for k in sorted({int(x) for x in ks if isinstance(x, (int, float)) and 0 <= int(x) < len(G)}):
        g, ps = G[k], []
        for i in range(*g):
            p = dict(rec["picks"][i], c=rec["sources"][rec["picks"][i]["c"]], keep=1, rzi=i)
            p.pop("grid", None)
            p.setdefault("tight", False)
            p.setdefault("rz", [rec.get("seed") or 0, i])
            for q, w in (("kgr", "grades"), ("kpan", "pans")):
                if len(plan.get(w) or []) == len(rec["picks"]):
                    p[q] = plan[w][i]
            ps.append(p)
        out.append((zeit[g[0]], zeit[g[1] - 1] + ps[-1]["L"], ps))
    return out


def _mix_stueck(p, a, b):
    """Einstellung p, aber nur von a bis b (Sekunden ab ihrem Anfang)."""
    q = {k: v for k, v in p.items() if k not in ("mot", "cstat", "subj", "wished")}
    q.update(L=round(b - a, 4), start=round(p["start"] + a * p["speed"], 3))
    q["need"] = round(q["L"] * q["speed"] + 0.3, 3)
    if p.get("grid"):
        q["grid"] = [round(x - a, 3) for x in p["grid"] if a + 0.55 <= x <= b - 0.55]
    return q


MIX_KURZ = 0.75


def mix_einsetzen(picks, fest, sources, rnd):
    """Der neue Plan läuft um die behaltenen Einstellungen herum. Die bleiben auf ihre Zeit und ihre Stelle im Clip genau, der neue Schnitt wird an ihren
    Rändern gekürzt; was dabei zu kurz würde, geht an die Nachbarin. Keine Stelle aus einem behaltenen Clip kommt nochmal vor."""
    if not fest:
        return picks
    ende, T, frei, t = sum(p["L"] for p in picks), [], [], 0.0
    for a, b, _ in fest:
        if a - t > 0.02:
            frei.append((t, a))
        t = b
    if ende - t > 0.02:
        frei.append((t, ende))
    for x, y in frei:
        teile, u = [], 0.0
        for p in picks:
            a, b = max(x, u), min(y, u + p["L"])
            if b - a > 1e-3:
                teile.append([p, a - u, b - u])
            u += p["L"]
        while len(teile) > 1:                            # Reste an die Nachbarin geben
            k = min(range(len(teile)), key=lambda i: teile[i][2] - teile[i][1])
            w = teile[k][2] - teile[k][1]
            if w >= MIX_KURZ:
                break
            j = k - 1 if k and (k + 1 == len(teile) or teile[k - 1][2] - teile[k - 1][1] <= teile[k + 1][2] - teile[k + 1][1]) else k + 1
            teile[j][2 if j < k else 1] += w if j < k else -w
            del teile[k]
        T.append((x, [_mix_stueck(p, a, b) for p, a, b in teile]))
    T += [(a, ps) for a, _, ps in fest]
    out = [p for _, ps in sorted(T, key=lambda z: z[0]) for p in ps]
    return _mix_verteilen(out, sources, rnd)


def _mix_plaetze(p, s_, act):
    """Stellen, an denen Einstellung p im Clip s_ ohne harten Schnitt Platz hat: [(Güte 0…1, Start, Tempo)]. Langsamer nur, wenn der Clip sonst nicht reicht."""
    dur, out = float(s_.get("dur") or 0) - 0.03, []
    for sp in (p["speed"], 0.8 * p["speed"], 0.62 * p["speed"]):
        w = p["L"] * sp
        if dur >= w:
            schritt = max(0.2, (dur - w) / 40.0)
            xs = [round(k * schritt, 3) for k in range(int((dur - w) / schritt) + 1)] + [round(dur - w, 3)]
            xs = [x for x in xs if not crosses_cut(s_, x, w)]
            g = [window_activity(act, x, max(0.5, w)) if act else 0.0 for x in xs]
            m = max(g + [1e-6])
            out += [(v / m, x, sp) for v, x in zip(g, xs)]
        if sp < 0.7:
            break
    return out


def _mix_verteilen(out, sources, rnd, versuche=30):
    """Clips für die neuen Einstellungen zwischen den behaltenen. Mehrere Durchgänge, der beste gewinnt: keine Stelle doppelt, kein Sprung im selben Clip,
    keiner kommt zu früh wieder. Reicht das Material nicht, läuft ein Clip lieber nahtlos weiter als dieselbe Stelle nochmal zu zeigen."""
    n = len(sources)
    neu = [i for i, p in enumerate(out) if not p.get("keep")]
    platz = {(i, k): _mix_plaetze(out[i], s_, s_.get("act")) for i in neu for k, s_ in enumerate(sources)}
    ende = lambda q: q["start"] + q["L"] * q["speed"]
    best = None
    for v in range(versuche):
        cur, summe = [p if p.get("keep") else None for p in out], 0.0
        for i in neu:
            p, wahl = out[i], []
            vor, nach = cur[i - 1] if i else None, cur[i + 1] if i + 1 < len(out) else None
            for k, s_ in enumerate(sources):
                pf = s_["path"]
                belegt = [(q["start"], ende(q)) for q in cur if q and q["path"] == pf]
                xs = [(g, x, sp, 0) for g, x, sp in platz[i, k]]
                w = p["L"] * p["speed"]
                if vor and vor["path"] == pf:                # nahtlos weiter bzw. nahtlos in die behaltene hinein
                    w_ = p["L"] * vor["speed"]
                    if ende(vor) + w_ <= float(s_.get("dur") or 0) - 0.03 and not crosses_cut(s_, ende(vor), w_):
                        xs.append((0.5, round(ende(vor), 3), vor["speed"], 1))
                if nach and nach["path"] == pf:
                    w_ = p["L"] * nach["speed"]
                    if nach["start"] >= w_ and not crosses_cut(s_, nach["start"] - w_, w_):
                        xs.append((0.5, round(nach["start"] - w_, 3), nach["speed"], 2))
                frueh = zu_frueh([q["path"] for q in cur[:i] if q] + [pf] + ([nach["path"]] if nach else []), n)
                for g, x, sp, naht in xs:
                    w = p["L"] * sp
                    ko = 0.6 * (1 - g) + 6.0 * (1 - sp / p["speed"] if not naht and sp < p["speed"] else 0) + frueh + rnd.uniform(0, 0.8)
                    doppelt = sum(max(0.0, min(x + w, b) - max(x, a)) for a, b in belegt)
                    if doppelt > 0.02:
                        ko += 25.0 + 10.0 * doppelt
                    elif not naht and any(x < b + 0.1 and x + w > a - 0.1 for a, b in belegt):
                        ko += 0.5
                    if vor and vor["path"] == pf and n > 1:
                        ko += 2.0 if naht == 1 else 8.0
                    if nach and nach["path"] == pf and n > 1:
                        ko += 2.0 if naht == 2 else 8.0
                    if pf == p["path"]:
                        ko -= 0.5
                        if abs(x - p["start"]) < 0.3:
                            ko -= 0.5
                    wahl.append((ko, k, x, sp))
            if not wahl:
                cur[i] = p
                summe += 60.0
                continue
            ko, k, x, sp = min(wahl)
            s_, summe = sources[k], summe + ko
            cur[i] = dict(p, c=s_, path=s_["path"], start=x, speed=sp, need=round(min(p["L"] * sp + 0.3, float(s_.get("dur") or 0) - x), 3))
            if s_["path"] != p["path"] or abs(x - p["start"]) > 0.01:
                for q in ("pin0", "zoom", "ab0"):
                    cur[i].pop(q, None)
        if best is None or summe < best[0]:
            best = (summe, cur)
    return best[1]
