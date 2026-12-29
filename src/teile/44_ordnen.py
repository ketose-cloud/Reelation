def pack_all(picks, sources, rnd):
    """Letzter sauberer Ausweg (v2.6, „am Ende wiederholt sich bisschen“): Wenn Schritt für Schritt kein Platz mehr frei
    ist, obwohl insgesamt genug Material da ist, ALLE Einstellungen neu verteilen – größte zuerst in die Abschnitte
    zwischen harten Schnitten (aller Clips), darin in Video-Reihenfolge. Reicht es nicht, laufen alle gleichmäßig
    etwas langsamer (nie unter halbe Geschwindigkeit). Gibt die Anzahl gebremster Einstellungen zurück, sonst None."""
    segs0 = []
    for s_ in sources:
        dur = float(s_.get("dur") or 0)
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.15
        b = sorted(set([lead, dur - 0.05] + [c for c in s_.get("cuts") or () if lead < c < dur - 0.05]))
        segs0 += [(s_, a_, b_) for a_, b_ in zip(b, b[1:]) if b_ - a_ > 0.4]
    for f in (1.0, 0.92, 0.85, 0.78, 0.7, 0.62, 0.55):
        sp = [max(0.5, p["speed"] * f) for p in picks]
        w = [p["L"] * sp[i] + 0.12 for i, p in enumerate(picks)]
        segs = [[s_, a_, b_, []] for s_, a_, b_ in segs0]
        ok = True
        for i in sorted(range(len(picks)), key=lambda i: -w[i]):
            home = picks[i]["path"]
            fit = [g for g in segs if (g[2] - g[1]) - sum(w[k] for k in g[3]) >= w[i] - 0.001]
            if not fit:
                ok = False
                break
            # am liebsten im eigenen Clip, sonst dort, wo am wenigsten übrig bleibt (Platz für die Großen)
            folge = [p["path"] for p in picks]
            for g_ in segs:
                for k in g_[3]:
                    folge[k] = g_[0]["path"]
            g = min(fit, key=lambda g: (g[0]["path"] != home, zu_frueh(folge[:i] + [g[0]["path"]] + folge[i + 1:], len(sources)), (g[2] - g[1]) - sum(w[k] for k in g[3])))
            g[3].append(i)
        if not ok:
            continue
        slowed = 0
        for s_, a_, b_, js in segs:
            js.sort()
            slack = (b_ - a_) - sum(w[k] for k in js)
            x = a_ + slack * rnd.uniform(0.1, 0.9) / max(1, len(js)) if js else a_
            for k in js:
                p = picks[k]
                slowed += sp[k] < p["speed"] - 1e-6
                dur = float(s_.get("dur") or 0)
                q = {kk: v for kk, v in p.items() if not (kk in ("mot", "cstat") and (s_ is not p["c"] or sp[k] != p["speed"]))}
                picks[k] = dict(q, c=s_, path=s_["path"], speed=round(sp[k], 3), start=round(x, 3),
                                need=min(max(p["need"], w[k]), dur - x))
                x += w[k] + slack * rnd.uniform(0.1, 0.9) / max(1, len(js))
                x = min(x, b_ - sum(w[j] for j in js[js.index(k) + 1:]))
        return slowed
    return None


def same_clip_jump(a, b):
    """Zwei Einstellungen hintereinander aus demselben Clip, die NICHT nahtlos weiterlaufen und nicht durch einen harten
    Schnitt im Clip getrennt sind (= andere Szene) – das sieht man sofort als sinnlosen Sprung."""
    if a["path"] != b["path"]:
        return False
    ea = a["start"] + a["L"] * a["speed"]
    if -0.05 <= b["start"] - ea <= 0.25:
        return False
    lo, hi = sorted((a["start"], b["start"]))
    return not any(lo + 0.05 < c < hi + 0.05 for c in a["c"].get("cuts") or ())


def relay_clip(c, items, rnd, gap=0.3, step=0.1):  # noqa: C901
    """Legt Einstellungen in EINEM Clip neu hin – in Video-Reihenfolge vorwärts durch die Zeit. items: dicts mit
    w (sichtbare Länge), fixed (Startpunkt, der bleiben muss, z. B. Hook – ein Hindernis, um das herum gelegt wird)
    und glue (läuft nahtlos an die vorige an). Dynamische Programmierung auf einem 0,1-s-Raster: die Reihenfolge
    bleibt, gesucht wird die Lage mit der meisten Bewegung (etwas Zufall, damit „Neu mischen“ variiert).
    → Startpunkte oder None, wenn es nicht passt."""
    dur = float(c.get("dur") or 0)
    lead = min(12.0, dur * 0.03) if dur > 120 else 0.15
    end = dur - 0.05
    act = c.get("act")
    walls = [(it["fixed"] - gap, it["fixed"] + it["w"] + 0.15 + gap) for it in items if it["fixed"] is not None]
    fi = [m for m, it in enumerate(items) if it["fixed"] is None]
    if not fi:
        return [it["fixed"] for it in items]
    blocks = []                                          # nahtlos verbundene Einstellungen = ein Block
    for m in fi:
        if blocks and items[m]["glue"] and items[m - 1]["fixed"] is None and blocks[-1][-1] == m - 1:
            blocks[-1].append(m)
        else:
            blocks.append([m])
    P = int((end - lead) / step) + 1
    if P <= 0:
        return None
    if sum(it["w"] for it in items) + 0.15 > end - lead:
        return None
    NEG = float("-inf")
    prev_best, prev_arg, choice, W_prev = None, None, [], 0.0
    for bi, bl in enumerate(blocks):
        offs, o = [], 0.0
        for m in bl:
            offs.append(o)
            o += items[m]["w"]
        W = o
        f = [NEG] * P
        back = [-1] * P
        need = (W_prev + 0.15 + gap) if bi else 0.0
        for i in range(P):
            x = lead + i * step
            if x + W + 0.15 > end + 1e-6:
                break
            if any(x < w1 and x + W + 0.15 > w0 for w0, w1 in walls):
                continue
            if any(crosses_cut(c, x + of, items[m]["w"]) for of, m in zip(offs, bl)):
                continue
            if bi:
                j = int(math.floor((x - need - lead) / step + 1e-6))
                if j < 0 or prev_best[j] == NEG:
                    continue
                base, back[i] = prev_best[j], prev_arg[j]
            else:
                base = 0.0
            sc = sum(window_activity(act, x + of, max(0.5, items[m]["w"])) for of, m in zip(offs, bl)) if act else 1.0
            f[i] = base + sc * (0.9 + 0.2 * rnd.random())
        best, arg, cb, ca = [NEG] * P, [-1] * P, NEG, -1
        for i in range(P):                               # bestes Ende bis Rasterpunkt i
            if f[i] > cb:
                cb, ca = f[i], i
            best[i], arg[i] = cb, ca
        choice.append((bl, offs, back))
        prev_best, prev_arg, W_prev = best, arg, W
    if prev_best[-1] == NEG:                             # knapp: wie beim dichten Packen nur 0,15 s Abstand
        if gap > 0:
            return relay_clip(c, items, rnd, 0.0, step)
        return relay_clip(c, items, rnd, 0.0, 0.02) if step > 0.03 and dur < 60 else None   # feineres Raster
    starts = [it["fixed"] for it in items]
    i = prev_arg[-1]
    for bl, offs, back in reversed(choice):
        x = lead + i * step
        for of, m in zip(offs, bl):
            starts[m] = round(x + of, 3)
        i = back[i]
    for m in range(len(items)):                          # nahtlos an den Hook anschließen, wenn dort Platz ist
        if items[m]["fixed"] is not None or not items[m]["glue"] and not (m + 1 < len(items) and items[m + 1]["glue"]):
            continue
        w = items[m]["w"]
        for k_, x in ((m - 1, None), (m + 1, None)):
            if not 0 <= k_ < len(items) or items[k_]["fixed"] is None:
                continue
            if k_ == m - 1 and items[m]["glue"]:
                x = items[k_]["fixed"] + items[k_]["w"]
            elif k_ == m + 1 and items[k_]["glue"]:
                x = items[k_]["fixed"] - w
            if x is None or x < lead or x + w + 0.15 > end or crosses_cut(c, x, w):
                continue
            if all(x + w + 0.15 <= starts[q] - 0.001 or x >= starts[q] + items[q]["w"] + 0.15 - 0.001
                   for q in range(len(items)) if q not in (m, k_)) and \
                    all(q <= m or starts[q] >= x for q in range(len(items)) if items[q]["fixed"] is None and q != m) and \
                    all(q >= m or starts[q] <= x for q in range(len(items)) if items[q]["fixed"] is None and q != m):
                starts[m] = round(x, 3)
                break
    return starts


def relabel(picks, sources, rnd, locked, tries=80):  # noqa: C901
    """Letzter Ausweg (v2.7), wenn Tauschen/Umziehen nicht reicht – typisch bei zwei kurzen Clips, die fast ganz
    gebraucht werden: Clips neu auf die Einstellungen verteilen (abwechselnd, A B A B), jeden Clip vorwärts durch
    die Zeit neu legen. Passt das Material nicht, läuft eine Einstellung nahtlos in der nächsten weiter (wirkt wie
    ein Schnitt innerhalb derselben Einstellung, nicht wie ein Sprung). Gibt die Zahl reparierter Stellen zurück."""
    n = len(picks)
    srcs = {s_["path"]: s_ for s_ in sources}
    for p in picks:
        srcs.setdefault(p["path"], p["c"])
    paths = list(srcs)
    cur = [p["path"] for p in picks]

    def layout(lab):
        res = {}
        for path in set(lab):
            idx = [k for k in range(n) if lab[k] == path]
            items = [{"w": picks[k]["L"] * picks[k]["speed"],
                      "fixed": picks[k]["start"] if locked(k) else None,
                      "glue": k > 0 and lab[k - 1] == path} for k in idx]
            st = relay_clip(srcs[path], items, rnd)
            if st is None and not any(it["glue"] for it in items) and all(cur[k] == path for k in idx) and \
                    sum(cur[k] == path for k in range(n)) == len(idx):
                st = [picks[k]["start"] for k in idx]    # Clip bleibt wie er ist
            if st is None:
                return None
            res.update(zip(idx, st))
        return res
    cands = [cur]
    for t in range(tries):                               # abwechselnd vorwärts und rückwärts aufbauen (Hook in der Mitte)
        order = range(n) if t % 2 == 0 else range(n - 1, -1, -1)
        step = 1 if t % 2 == 0 else -1
        lab, cap = [None] * n, {pa: float(srcs[pa].get("dur") or 0) for pa in paths}
        for i in order:
            if locked(i):
                lab[i] = cur[i]
            else:
                prv = lab[i - step] if 0 <= i - step < n else None
                nxt = cur[i + step] if 0 <= i + step < n and locked(i + step) else None
                ch = [pa for pa in paths if pa != prv and pa != nxt] or [pa for pa in paths if pa != prv] or paths
                wts = [max(0.1, cap[pa]) * (1.5 if pa == cur[i] else 1.0) * (0.5 + rnd.random()) for pa in ch]
                lab[i] = ch[wts.index(max(wts))]
            cap[lab[i]] -= picks[i]["L"] * picks[i]["speed"] + 0.45
        cands.append(lab)
    best, seen = None, set()
    keyed = sorted(((sum(lab[k] == lab[k - 1] for k in range(1, n)), zu_frueh(lab, len(paths)),
                     sum(a != b for a, b in zip(lab, cur))), lab)
                   for lab in cands)
    tries_left = 14                                      # Rechenzeit begrenzen (lange Archivfilme)
    for key, lab in keyed:
        if tuple(lab) in seen:
            continue
        seen.add(tuple(lab))
        res = layout(lab)
        if res is not None:
            best = (key, lab, res)
            break
        tries_left -= 1
        if tries_left <= 0 and tuple(cur) in seen:
            break
        if tries_left <= 0:                              # wenigstens die jetzige Verteilung (nahtlos) probieren
            res = layout(cur)
            best = (None, cur, res) if res is not None else None
            break
    if best is None:
        return 0
    before = sum(same_clip_jump(picks[k - 1], picks[k]) for k in range(1, n))
    old = list(picks)
    _, lab, res = best
    for k in range(n):
        p, s_ = picks[k], srcs[lab[k]]
        if locked(k):
            continue
        dur = float(s_.get("dur") or 0)
        picks[k] = dict({kk: v for kk, v in p.items() if kk not in ("mot", "cstat")}, c=s_, path=lab[k], start=res[k],
                        need=min(max(p["need"], p["L"] * p["speed"] + 0.15), dur - res[k]))
    after = sum(same_clip_jump(picks[k - 1], picks[k]) for k in range(1, n))
    if after >= before:
        picks[:] = old
        return 0
    return before - after


def keep_sequence(picks, sources, rnd, span, place, crosses, used):  # noqa: C901
    """v2.7 – so wie ein Cutter mit wenigen Clips arbeitet: (1) nie zweimal derselbe Clip direkt hintereinander
    (Tauschen gleich langer Einstellungen → Takt bleibt; sonst in einen anderen Clip umziehen; sonst nahtlos
    weiterlaufen lassen), (2) innerhalb eines Clips geht es vorwärts durch die Zeit. Gibt (Reparaturen, Umsortiert) zurück."""
    n = len(picks)
    if n < 2 or len({p["path"] for p in picks}) < 2:
        return 0, 0, 0                                   # v2.15 fix: drei Werte (1 Clip stürzte ab)
    locked = lambda i: bool(picks[i].get("hook") or picks[i].get("hookat"))

    def bad_at(i):
        return 0 < i < n and same_clip_jump(picks[i - 1], picks[i])

    def total_bad():
        return sum(bad_at(i) for i in range(1, n))

    def swap(a, b):
        pa, pb = picks[a], picks[b]
        picks[a] = dict(pb, L=pa["L"], need=pb["need"])
        picks[b] = dict(pa, L=pb["L"], need=pa["need"])
    fixed = 0
    for _ in range(3 * n):
        bads = [i for i in range(1, n) if bad_at(i)]
        if not bads:
            break
        i = bads[0]
        cur = total_bad()
        best = None
        for t in (i, i - 1):                             # die zweite oder die erste der beiden tauschen
            if locked(t):
                continue
            for j in range(n):
                if j in (t,) or locked(j) or abs(picks[j]["L"] - picks[t]["L"]) > 0.035 or picks[j]["path"] == picks[t]["path"]:
                    continue
                swap(t, j)
                nb = total_bad()
                swap(t, j)
                if nb < cur and (best is None or nb < best[0]):
                    best = (nb, t, j)
        if best:
            swap(best[1], best[2])
            fixed += 1
            continue
        t = i if not locked(i) else i - 1                # umziehen in einen Clip, der weder davor noch danach dran ist
        if locked(t):
            break
        p = picks[t]
        used.clear()                                     # belegte Stellen frisch, ohne die umziehende Einstellung
        for k, q in enumerate(picks):
            if k != t:
                used.setdefault(q["path"], []).append((q["start"], q["start"] + span(q)))
        nb_paths = {picks[k]["path"] for k in (t - 1, t + 1) if 0 <= k < n}
        moved = False
        for s_ in nach_abstand(sources, picks, t):
            if s_["path"] in nb_paths:
                continue
            x = place(s_, p, span(p), 0.0)
            if x is not None:
                picks[t] = dict({k: v for k, v in p.items() if k not in ("mot", "cstat")}, c=s_, path=s_["path"], start=round(x, 3),
                                need=min(max(p["need"], span(p)), float(s_.get("dur") or 0) - x))
                moved = True
                break
        if not moved:                                    # nahtlos an die vorige anschließen (wirkt wie eine Einstellung)
            a = picks[t - 1] if t == i else picks[t + 1]
            if t == i:
                x = a["start"] + a["L"] * a["speed"]
            else:
                x = a["start"] - p["L"] * p["speed"]
            dur = float(p["c"].get("dur") or 0)
            w = p["L"] * p["speed"]
            others = [q for k, q in enumerate(picks) if k not in (t, i - 1 if t == i else i) and q["path"] == p["path"]]
            if 0.1 <= x and x + w <= dur - 0.05 and not crosses(p["c"], x, w) and \
                    all(x + w <= q["start"] or x >= q["start"] + q["L"] * q["speed"] for q in others):
                picks[t] = dict(p, start=round(x, 3), need=min(max(p["need"], w + 0.1), dur - x))
                moved = True
        if not moved:
            break
        fixed += 1
    if any(bad_at(i) for i in range(1, n)):
        fixed += relabel(picks, sources, rnd, locked)
    i = 1
    while i < len(picks):                                # v2.8 letzter Ausweg: Sprung schlucken – die vorige läuft länger
        if not same_clip_jump(picks[i - 1], picks[i]) or locked(i):
            i += 1
            continue
        a_, b_ = picks[i - 1], picks[i]
        dur = float(a_["c"].get("dur") or 0)
        L = a_["L"] + b_["L"]
        w = L * a_["speed"]
        others = [q for k, q in enumerate(picks) if k not in (i - 1, i) and q["path"] == a_["path"]]
        if a_["start"] + w <= dur - 0.05 and not crosses(a_["c"], a_["start"], w) and \
                all(a_["start"] + w + 0.15 <= q["start"] or a_["start"] >= q["start"] + q["L"] * q["speed"] + 0.15 for q in others):
            picks[i - 1:i + 1] = [dict({kk: v for kk, v in a_.items() if kk not in ("mot", "cstat")}, L=round(L, 4),
                                       need=min(max(a_["need"], w + 0.15), dur - a_["start"]))]
            fixed += 1
            n = len(picks)
            continue
        i += 1
    # (2) vorwärts durch die Zeit: die Einstellungen eines Clips in Video-Reihenfolge neu legen (der Hook bleibt)
    chrono = 0
    for path in sorted({p["path"] for p in picks}):
        idx = [k for k in range(n) if picks[k]["path"] == path]
        st = [picks[k]["start"] for k in idx if not locked(k)]
        if len(st) < 2 or all(a <= b + 0.1 for a, b in zip(st, st[1:])):
            continue
        c = picks[idx[0]]["c"]
        items = [{"w": picks[k]["L"] * picks[k]["speed"], "fixed": picks[k]["start"] if locked(k) else None,
                  "glue": k > 0 and picks[k - 1]["path"] == path and not same_clip_jump(picks[k - 1], picks[k])} for k in idx]
        new = relay_clip(c, items, rnd)
        if new is None:
            continue
        act = c.get("act")
        if act:                                          # nicht in tote Stellen rutschen
            old_a = sum(window_activity(act, picks[k]["start"], max(0.5, it["w"])) for k, it in zip(idx, items))
            new_a = sum(window_activity(act, x, max(0.5, it["w"])) for x, it in zip(new, items))
            if new_a < 0.85 * old_a:
                continue
        before, snap = total_bad(), {k: picks[k] for k in idx}
        dur = float(c.get("dur") or 0)
        for k, x in zip(idx, new):
            if locked(k):
                continue
            p = picks[k]
            picks[k] = dict({kk: v for kk, v in p.items() if kk not in ("mot", "cstat")}, start=x,
                            need=min(max(p["need"], span(p)), dur - x))
        if total_bad() > before:                         # nahtlose Übergänge nicht kaputt machen
            for k in idx:
                picks[k] = snap[k]
            continue
        chrono += 1
    # (3) v2.8: Läuft ein Clip über einen Schnitt nahtlos weiter, ist das ein Schein-Schnitt (gleiches Bild, nur die Kamera
    # ruckt) – das sieht man als Fehler. Dann lieber kein Schnitt: beide werden eine Einstellung.
    merged, k = 0, 1
    while k < len(picks):
        a, b = picks[k - 1], picks[k]
        if a["path"] == b["path"] and not same_clip_jump(a, b) and abs(a["speed"] - b["speed"]) < 0.01 and \
                not locked(k) and -0.05 <= b["start"] - (a["start"] + a["L"] * a["speed"]) <= 0.25 and \
                not any(a["start"] + 0.05 < cu < b["start"] + b["L"] * b["speed"] - 0.05 for cu in a["c"].get("cuts") or ()) and \
                not (locked(k - 1) and a["L"] + b["L"] > HOOK_MAX):     # v2.14: Hook nicht über 5 s wachsen lassen
            dur = float(a["c"].get("dur") or 0)
            L = round(a["L"] + b["L"], 4)
            m = dict({kk: v for kk, v in a.items() if kk not in ("mot", "cstat")}, L=L,
                     need=min(max(a["need"], L * a["speed"] + 0.15), dur - a["start"]))
            for kk in ("intro", "hookcam"):
                if b.get(kk) and not m.get(kk):
                    m[kk] = b[kk]
            picks[k - 1:k + 1] = [m]
            merged += 1
            continue
        k += 1
    used.clear()
    for q in picks:
        used.setdefault(q["path"], []).append((q["start"], q["start"] + span(q)))
    return fixed, chrono, merged


def unique_windows(picks, sources, rnd, job=None, gap=0.3):  # noqa: C901
    """Bericht 06.12.: „es darf nicht genau die gleiche Einstellung im gleichen Clip nochmal kommen“. Jede Stelle im
    Quellmaterial wird höchstens einmal gezeigt (mit Abstand). Überschneidet sich eine Einstellung mit einer schon
    benutzten, sucht sie sich eine freie Stelle (viel Bewegung, kein harter Schnitt, nah an der alten), sonst einen
    anderen Clip. Der Hook wird zuerst verteilt – er behält immer seine Stelle."""
    used, moved, swapped, left, merged, lefts = {}, 0, 0, 0, 0, []
    gap = [gap]
    order = sorted(range(len(picks)), key=lambda i: (not picks[i].get("hook"), i))

    def span(p):
        return p["L"] * p["speed"] + 0.15

    def free(path, a, w):
        return all(a + w + gap[0] <= u0 or a >= u1 + gap[0] for u0, u1 in used.get(path, ()))

    def place(s_, p, w, near):
        dur = float(s_.get("dur") or 0)
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.15
        hi = dur - w - 0.05                              # Reserve hinter dem sichtbaren Teil ist nicht nötig
        if hi < lead:
            return None
        act = s_.get("act")
        top = (sorted(act)[int(len(act) * 0.75)] or 1.0) if act else 1.0
        edges = [lead] + [u1 + gap[0] for u0, u1 in used.get(s_["path"], ())] + [u0 - gap[0] - w for u0, u1 in used.get(s_["path"], ())]
        xs = [lead + k * 0.1 for k in range(int((hi - lead) / 0.1) + 1)] + [hi] + [e for e in edges if lead <= e <= hi] + \
             [c + 0.05 for c in s_.get("cuts") or () if lead <= c + 0.05 <= hi]
        ok = [x for x in xs if free(s_["path"], x, w) and not crosses_cut(s_, x, w)]
        if not ok:
            return None

        def waste(x):                                    # kleine Reste zwischen zwei Einstellungen sind verschenktes Material
            iv = sorted(list(used.get(s_["path"], ())) + [(x, x + w)])
            k = iv.index((x, x + w))
            lo_ = iv[k - 1][1] + gap[0] if k else lead
            hi_ = iv[k + 1][0] - gap[0] if k + 1 < len(iv) else dur - 0.05
            return sum(g for g in (x - lo_, hi_ - (x + w)) if 0.05 < g < 1.2)
        return max(ok, key=lambda x: (min(1.0, window_activity(act, x, max(0.5, w - 0.2)) / top) if act else 0.5)
                   - 0.015 * abs(x - near) - 0.35 * waste(x) + rnd.uniform(0, 0.03))
    owner = {}                                           # (pfad, start) → Index der Einstellung

    def repack(s_, extra, keep_hook=True):
        """Platz reicht, ist aber zerstückelt: alle Einstellungen dieses Clips neu verteilen (Hook bleibt stehen).
        Größte zuerst in die Abschnitte zwischen harten Schnitten, darin in der alten Reihenfolge."""
        dur = float(s_.get("dur") or 0)
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.15
        mine = [j for (pth, _), j in owner.items() if pth == s_["path"]]
        fixed = [(picks[j]["start"], picks[j]["start"] + span(picks[j])) for j in mine if picks[j].get("hook") and keep_hook]
        movable = [j for j in mine if not (picks[j].get("hook") and keep_hook)] + [extra]
        bounds = sorted(set([lead, dur - 0.05] + [c for c in s_.get("cuts") or () if lead < c < dur - 0.05]))
        segs = []
        for a_, b_ in zip(bounds, bounds[1:]):
            pts = [a_, b_]
            for f0, f1 in fixed:
                if f0 < b_ and f1 > a_:
                    pts += [f0 - gap[0], f1 + gap[0]]
            pts = sorted(min(b_, max(a_, x_)) for x_ in pts)
            segs += [[pts[k], pts[k + 1], []] for k in range(0, len(pts) - 1, 2) if pts[k + 1] - pts[k] > 0.3]
        for j in sorted(movable, key=lambda j: -span(picks[j])):
            w_ = span(picks[j])
            fit = [g for g in segs if (g[1] - g[0]) - sum(span(picks[k]) + gap[0] for k in g[2]) >= w_ - 0.001]
            if not fit:
                return None
            min(fit, key=lambda g: (g[1] - g[0]) - sum(span(picks[k]) + gap[0] for k in g[2]))[2].append(j)
        out = {}
        for a_, b_, js in segs:
            js.sort(key=lambda j: picks[j]["start"])
            slack = (b_ - a_) - sum(span(picks[k]) for k in js) - gap[0] * max(0, len(js) - 1)
            x_ = a_ + slack * rnd.uniform(0.2, 0.8) if js else a_   # nicht alles an den Anfang quetschen
            for j in js:
                out[j] = round(x_, 3)
                x_ += span(picks[j]) + gap[0]
        return out

    def take(j, x):
        p_ = picks[j]
        dur = float(p_["c"].get("dur") or 0)
        picks[j] = dict(p_, start=x, need=min(max(p_["need"], span(p_)), dur - x))
    for i in order:
        p = picks[i]
        w = span(p)
        if free(p["path"], p["start"], w):
            used.setdefault(p["path"], []).append((p["start"], p["start"] + w))
            owner[(p["path"], p["start"])] = i
            continue
        x = place(p["c"], p, w, p["start"])
        rp = (repack(p["c"], i) or repack(p["c"], i, keep_hook=False)) if x is None else None
        if rp:
            for j, x_ in rp.items():
                if j != i:
                    owner.pop((picks[j]["path"], picks[j]["start"]), None)
                take(j, x_)
                if j != i:
                    owner[(picks[j]["path"], picks[j]["start"])] = j
            used[p["path"]] = [(picks[j]["start"], picks[j]["start"] + span(picks[j])) for (pth, _), j in owner.items() if pth == p["path"]]
            p = picks[i]
            moved += 1
        elif x is not None:
            picks[i] = p = dict(p, start=round(x, 3), need=min(p["need"], float(p["c"].get("dur") or 0) - x))
            moved += 1
        else:
            alt = None
            for s_ in nach_abstand(sources, picks, i):
                if s_ is p["c"] or float(s_.get("dur") or 0) < w + 0.5:
                    continue
                x = place(s_, p, w, 0.0)
                if x is not None:
                    alt = (s_, x)
                    break
                old = picks[i]                           # zerstückelt? Probehalber dorthin umziehen und neu verteilen
                picks[i] = dict(p, c=s_, path=s_["path"])
                rp = repack(s_, i)
                picks[i] = old
                if rp:
                    alt = (s_, rp)
                    break
            if alt:
                s_, x = alt
                rp = x if isinstance(x, dict) else {i: x}
                picks[i] = dict({k: v for k, v in p.items() if k not in ("mot", "cstat")}, c=s_, path=s_["path"])
                for j, x_ in rp.items():
                    if j != i:
                        owner.pop((picks[j]["path"], picks[j]["start"]), None)
                    take(j, round(x_, 3))
                    if j != i:
                        owner[(picks[j]["path"], picks[j]["start"])] = j
                used[s_["path"]] = [(picks[j]["start"], picks[j]["start"] + span(picks[j])) for (pth, _), j in owner.items() if pth == s_["path"]]
                p = picks[i]
                swapped += 1
            else:
                slow = None                              # letzter Ausweg: etwas langsamer abspielen, braucht weniger Material
                for f in (0.85, 0.75, 0.65):
                    q = dict(p, speed=round(max(0.5, p["speed"] * f), 3))
                    for s_ in [p["c"]] + [z for z in sources if z is not p["c"]]:
                        x = place(s_, q, span(q), p["start"] if s_ is p["c"] else 0.0)
                        if x is not None:
                            slow = (s_, q, x)
                            break
                    if slow:
                        break
                if slow:
                    s_, q, x = slow
                    picks[i] = p = dict({k: v for k, v in q.items() if k not in ("mot", "cstat")}, c=s_, path=s_["path"], start=round(x, 3),
                                        need=min(max(q["need"], span(q)), float(s_.get("dur") or 0) - x))
                    w = span(p)
                    moved += 1
                else:
                    lefts.append(i)
                    continue
        used.setdefault(p["path"], []).append((p["start"], p["start"] + w))
        owner[(p["path"], p["start"])] = i
    gap[0] = 0.0                                        # knapp: direkt anschließend weiterlaufen ist okay (wie nach einem Zwischenschnitt)
    for i in list(lefts):
        p = picks[i]
        for f in (1.0, 0.85, 0.7, 0.55):
            q = dict(p, speed=round(max(0.5, p["speed"] * f), 3))
            hit = next(((s_, x) for s_ in [p["c"]] + [z for z in sources if z is not p["c"]]
                        for x in [place(s_, q, span(q), p["start"])] if x is not None), None)
            if hit:
                s_, x = hit
                picks[i] = p = dict({k: v for k, v in q.items() if k not in ("mot", "cstat")}, c=s_, path=s_["path"], start=round(x, 3),
                                    need=min(max(q["need"], span(q)), float(s_.get("dur") or 0) - x))
                used.setdefault(s_["path"], []).append((p["start"], p["start"] + span(p)))
                lefts.remove(i)
                moved += 1
                break
    packed = None
    if lefts:                                            # zerstückelt statt zu wenig Material: alles neu verteilen
        snap = [dict(p) for p in picks]
        packed = pack_all(picks, sources, rnd)
        if packed is None:
            picks[:] = snap
        else:
            lefts = []
            used = {}
            for p in picks:
                used.setdefault(p["path"], []).append((p["start"], p["start"] + span(p)))
    for i in sorted(lefts, reverse=True):               # gar kein Platz: Schnitt weglassen, Nachbar läuft einfach länger
        p, done = picks[i], False
        for j, back in ((i - 1, False), (i + 1, True)):
            if not 0 <= j < len(picks) or j in lefts:
                continue
            q = picks[j]
            if (q.get("hook") or q.get("hookat") or p.get("hook") or p.get("hookat")) and q["L"] + p["L"] > HOOK_MAX:
                continue                                 # v2.14: Bericht 08.12. „Hook 7.7 s“ – lieber der andere Nachbar
            ext = p["L"] * q["speed"]
            a0 = q["start"] - ext if back else q["start"]
            w2 = span(q) + ext
            dur = float(q["c"].get("dur") or 0)
            others = [(u0, u1) for u0, u1 in used.get(q["path"], ()) if abs(u0 - q["start"]) > 0.001]
            if a0 >= 0.1 and a0 + w2 <= dur - 0.05 and not crosses_cut(q["c"], a0, w2) and \
                    all(a0 + w2 + gap[0] <= u0 or a0 >= u1 + gap[0] for u0, u1 in others):
                used[q["path"]] = others + [(a0, a0 + w2)]
                picks[j] = dict(q, L=round(q["L"] + p["L"], 4), start=round(a0, 3), need=min(dur - a0, q["need"] + ext))
                for k in ("hookat", "intro", "hookcam"):
                    if p.get(k) and not picks[j].get(k):
                        picks[j][k] = p[k]
                del picks[i]
                merged += 1
                done = True
                break
        if not done:
            left += 1
    fixed_n, chrono, glued = keep_sequence(picks, sources, rnd, span, place, crosses_cut, used)
    merged += glued
    if job and (moved or swapped or left or merged or packed is not None or fixed_n):
        bits = (["%d an eine freie Stelle verschoben" % moved] if moved and packed is None else []) + \
               (["alle Einstellungen neu verteilt" + (", %d etwas langsamer" % packed if packed else "")] if packed is not None else []) + \
               (["%d aus einem anderen Clip" % swapped] if swapped else []) + \
               (["%d Schnitt%s weggelassen (Nachbar läuft länger)" % (merged, "" if merged == 1 else "e")] if merged else []) + \
               (["%d ließ sich nicht trennen – mehr oder längere Clips helfen" % left] if left else []) + \
               (["Clips wechseln sich ab (%d× nachgebessert)" % fixed_n] if fixed_n else [])
        job.say("  Keine Stelle doppelt: " + " · ".join(bits))
    return picks
