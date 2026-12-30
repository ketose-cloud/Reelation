# ---------------------------------------------------------------- Lernen aus deinem Verhalten
PREFS = os.path.join(HOME, "prefs.json")
EVENTS = os.path.join(HOME, "events.jsonl")
_PLOCK = threading.Lock()


def src_key(c):
    return (c.get("src") or "?").split(" ")[0]


def dur_key(c):
    d = float(c.get("dur") or 0)
    return "<8s" if d < 8 else "8-20s" if d < 20 else "20-60s" if d < 60 else ">60s"


def aspect_key(c):
    try:
        w, h = max(c["var"], key=lambda v: v[0] * v[1])[:2]
        return "hoch" if h > w else "quer"
    except Exception:
        return "?"


def learn(ev, c=None):
    """Zählt pro Merkmal, wie oft etwas gezeigt und wie oft es gewählt wurde."""
    if not c:
        return
    with _PLOCK:
        P = load_json(PREFS, {})
        for dim, key in (("src", src_key(c)), ("dur", dur_key(c)), ("aspect", aspect_key(c)), ("id", c.get("id"))):
            d = P.setdefault(dim, {})
            sh, se = d.get(key, [0, 0])
            if ev == "shown":
                sh += 1
            elif ev == "select":
                se += 1
            elif ev == "deselect":
                se = max(0, se - 1)
            elif ev == "reject":
                sh += 1  # weggeklickt = zählt wie nochmal gezeigt ohne Wahl
            d[key] = [sh, se]
        save_json(PREFS, P)


def rank(cands):
    """Sortiert Vorschläge nach deinem bisherigen Geschmack. Oft übersprungene Clips rutschen nach hinten,
    fliegen aber nie raus – man kann immer durch alle Treffer blättern (v1.8)."""
    P = load_json(PREFS, {})

    def rate(dim, key):
        d = P.get(dim, {})
        tot_sh = sum(v[0] for v in d.values()) or 1
        tot_se = sum(v[1] for v in d.values())
        base = (tot_se + 1.0) / (tot_sh + 4.0)
        sh, se = d.get(key, [0, 0])
        return ((se + base * 4) / (sh + 4)) / base

    cs_ = load_json(CLIP_SCORES, {}) if os.path.isfile(CLIP_SCORES) else {}
    seen = [cs_[c["id"]] for c in cands if c.get("id") in cs_]
    m_rel = sum(x[0] for x in seen) / len(seen) if seen else 0.0
    m_aes = sum(x[1] for x in seen) / len(seen) if seen else 0.0
    out = []
    for c in cands:
        sh, se = P.get("id", {}).get(c["id"], [0, 0])
        sc = rate("src", src_key(c)) * rate("dur", dur_key(c)) * rate("aspect", aspect_key(c))
        if c.get("id") in cs_ and len(seen) >= 4:     # Bild-KI (v2.3): passt zum Begriff, schön, keine Texttafel
            rel, aes, bad = cs_[c["id"]][:3]
            sc *= max(0.45, min(1.8, 1 + 8 * (rel - m_rel))) * max(0.7, min(1.35, 1 + 0.18 * (aes - m_aes))) * (1 - 0.7 * clip_penalty(bad))
        if sh and not se:
            sc *= 0.5 if sh < 3 else 0.2
        if c.get("dur", 0) > 300:
            sc *= 0.6          # lange Archiv-Filme: oft Vorspann/Text, schwer zu beurteilen
        if "rk" in c:          # v2.4: die Quelle sortiert nach Relevanz/Beliebtheit – das ist Wissen, kein Zufall
            sc *= (1 + float(c["rk"]) / 20.0) ** -0.5
        sc *= random.uniform(0.82, 1.18)     # vorher 0,6–1,4: die ersten Clips wirkten zufällig
        out.append((sc, c))
    out.sort(key=lambda x: -x[0])
    return [c for _, c in out]


_ELOCK = threading.Lock()
UI_WORDS = {"click": "Klick", "set": "eingestellt", "play": "▶", "pause": "⏸", "ended": "⏹ zu Ende", "seeked": "⤳ gespult",
            "hide": "Fenster verlassen", "show": "Fenster zurück", "jserr": "JS-FEHLER", "dwell": "verweilt"}


def _clean(v, n=300):
    if isinstance(v, str):
        return v[:n]
    if isinstance(v, (int, float, bool)) or v is None:
        return v
    return str(v)[:n]


def _append_events(lines):
    with _ELOCK:
        try:
            if os.path.isfile(EVENTS) and os.path.getsize(EVENTS) > 20 * 1024 * 1024:   # alte Daten aufheben, nicht löschen
                os.replace(EVENTS, EVENTS[:-6] + "-" + time.strftime("%Y%m%d-%H%M%S") + ".jsonl")
            with open(EVENTS, "a", encoding="utf-8") as f:
                for e in lines:
                    f.write(json.dumps(e, ensure_ascii=False) + "\n")
        except Exception:
            pass


def ui_line(x):
    k = x.get("k")
    w = UI_WORDS.get(k, k)
    if k == "click":
        return "%s „%s“%s" % (w, x.get("el"), (" in %s" % x["where"]) if x.get("where") else "")
    if k == "set":
        return "%s=%s" % (x.get("el"), json.dumps(x.get("v"), ensure_ascii=False)[:60])
    if k in ("play", "pause", "seeked", "ended"):
        return "%s %s @%ss" % (w, x.get("v"), x.get("at"))
    if k == "dwell":
        return "%s %ss in „%s“" % (w, x.get("v"), x.get("el"))
    return "%s %s" % (w, x.get("msg") or "")


def learn_video(name, weight, why):
    """Starkes Signal für ein ganzes Video: gesendet (+3), 👍 (+2), 👎 (−2), Look ersetzt (−1).
    Wirkt auf Look/Schnitt/Effekte/Format (Varianten-Vorschläge) und auf die benutzten Clips/Quellen (Suche)."""
    rec = load_json(recipe_path(rec_name(os.path.basename(str(name)))), None) if str(name).endswith(".mp4") else None
    if not rec or ((rec.get("o") or {}).get("fertig") or {}).get("schnitt"):       # v3.13: selbst geschnitten, sagt nichts über Schnitt und Look der App
        return
    with _PLOCK:
        P = load_json(PREFS, {})

        def bump(dim, key, w):
            if key in (None, ""):
                return
            d = P.setdefault(dim, {}).setdefault(str(key), [0, 0])
            d[0] += abs(w)
            if w > 0:
                d[1] += w
        for dim, key in (("v_look", rec.get("look")), ("v_style", rec.get("style")), ("v_chaos", FX_KEY(rec.get("chaos"))),
                         ("v_cut", rec.get("cut")), ("v_format", "%sx%s" % (rec.get("W"), rec.get("H")))):
            bump(dim, key, weight)
        for src in rec.get("sources") or []:
            bump("id", src.get("id"), 1 if weight > 0 else -1)
            bump("src", src_key(src), 1 if weight > 0 else -1)
        save_json(PREFS, P)
    logline("GELERNT (%s, %+d): %s · Look %s · Schnitt %s · %d Clips" % (why, weight, name, rec.get("look"), rec.get("cut"),
                                                                      len(rec.get("sources") or [])))
