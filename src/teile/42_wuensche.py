# v2.19 – Bericht 10.12.: „wenn ich Clip 1 und 2 auswähle, soll er mit Clip 1 anfangen – das ist meistens, was ich zuerst sage“
# und „am liebsten erkennt er, was im Bild ist, und passt es an den Text an“. Jeder Clip bekommt Wünsche `wish` =
# [(von, bis, stärke)] in Video-Zeit; der Schnittplan nimmt dort bevorzugt diesen Clip (plan_phrase/plan_picks), der Hook
# auch (choose_hook), plan_score belohnt Treffer, match_order tauscht sie nicht weg.
# Text → Bild: Wörter werden ins Englische übersetzt (LYRIC_EN, CLIP versteht kein Deutsch – „Handy“ landete beim Auto),
# dann mit CLIP gegen den Suchbegriff des Clips (stärkstes Signal, gemessen: richtiger Begriff z ≈ 2,7–5, andere ≈ 0,5–1,9)
# und gegen Bilder aus dem Clip verglichen (je Clip gegen IDEA_VOCAB normiert – sonst gewinnt immer derselbe Clip).
LYRIC_EN = {
    "handy": "phone", "handys": "phone", "telefon": "phone", "iphone": "phone", "smartphone": "phone", "phone": "phone",
    "geld": "money", "guap": "money", "cash": "money", "kohle": "money", "knete": "money", "para": "money", "racks": "money",
    "bands": "money", "scheine": "money", "euro": "money", "euros": "money", "money": "money", "patte": "money", "flous": "money",
    "auto": "car", "autos": "car", "wagen": "car", "karre": "car", "benz": "car", "mercedes": "car", "bmw": "car", "audi": "car",
    "porsche": "sports car", "lambo": "sports car", "ferrari": "sports car", "bentley": "luxury car", "rolls": "luxury car",
    "maybach": "luxury car", "car": "car", "whip": "car", "lane": "highway", "autobahn": "highway", "highway": "highway",
    "rennen": "race", "race": "race", "racing": "race", "drift": "drift", "motorrad": "motorcycle", "bike": "motorcycle",
    "himmel": "sky", "sky": "sky", "stern": "star", "sterne": "stars", "star": "star", "stars": "stars", "mond": "moon",
    "moon": "moon", "sonne": "sun", "sun": "sun", "sonnenuntergang": "sunset", "sunset": "sunset", "wolke": "cloud",
    "wolken": "clouds", "regen": "rain", "rain": "rain", "gewitter": "lightning", "blitz": "lightning", "sturm": "storm",
    "polarlicht": "aurora", "nordlicht": "aurora", "polarisierst": "aurora", "meer": "ocean", "ozean": "ocean", "ocean": "ocean",
    "see": "lake", "wasser": "water", "water": "water", "welle": "wave", "wellen": "waves", "strand": "beach", "beach": "beach",
    "insel": "island", "palme": "palm tree", "palmen": "palm trees", "pool": "pool", "feuer": "fire", "fire": "fire",
    "flamme": "flame", "flammen": "flames", "rauch": "smoke", "smoke": "smoke", "nebel": "fog", "schnee": "snow", "snow": "snow",
    "eis": "ice", "berg": "mountain", "berge": "mountains", "wald": "forest", "baum": "tree", "blume": "flower",
    "blumen": "flowers", "rose": "rose", "rosen": "roses", "wüste": "desert", "nacht": "night", "night": "night",
    "stadt": "city", "city": "city", "straße": "street", "strasse": "street", "street": "street", "brücke": "bridge",
    "bridge": "bridge", "hood": "street", "block": "street", "club": "club", "party": "party", "bühne": "stage",
    "tanzen": "dancing", "tanz": "dance", "dance": "dance", "herz": "heart", "heart": "heart", "kuss": "kiss", "kiss": "kiss",
    "tränen": "tears", "träne": "tear", "blut": "blood", "augen": "eyes", "auge": "eye", "eyes": "eyes", "lippen": "lips",
    "haare": "hair", "hair": "hair", "gesicht": "face", "hand": "hand", "hände": "hands", "mädchen": "girl", "girl": "girl",
    "baby": "girl", "frau": "woman", "bh": "lingerie", "dessous": "lingerie", "kleid": "dress", "gold": "gold",
    "kette": "gold chain", "chain": "gold chain", "uhr": "watch", "rolex": "luxury watch", "diamant": "diamond",
    "diamanten": "diamonds", "diamond": "diamond", "diamonds": "diamonds", "ice": "diamonds", "schmuck": "jewelry",
    "ring": "ring", "safe": "safe", "tresor": "safe", "champagner": "champagne", "flasche": "bottle", "wein": "wine",
    "lean": "purple drink", "becher": "cup", "zigarette": "cigarette", "kippe": "cigarette", "joint": "smoke", "weed": "weed",
    "flugzeug": "airplane", "jet": "private jet", "privatjet": "private jet", "boot": "boat", "yacht": "yacht",
    "zug": "train", "bahn": "train", "train": "train", "hund": "dog", "dog": "dog", "katze": "cat", "pferd": "horse",
    "vogel": "bird", "vögel": "birds", "fisch": "fish", "hai": "shark", "löwe": "lion", "tiger": "tiger", "wolf": "wolf",
    "schlange": "snake", "snake": "snake", "hirsch": "deer", "reh": "deer", "ball": "ball", "fußball": "soccer",
    "fussball": "soccer", "basketball": "basketball", "skate": "skateboard", "longboard": "skateboard", "gym": "gym",
    "schuhe": "sneakers", "sneaker": "sneakers", "sneakers": "sneakers", "spiegel": "mirror", "kamera": "camera",
    "fernseher": "television", "laptop": "laptop", "macbook": "laptop", "computer": "computer", "kerze": "candle",
    "licht": "light", "lichter": "lights", "neon": "neon lights", "laser": "laser", "tempel": "temple", "kirche": "church",
    "haus": "house", "villa": "villa", "penthouse": "penthouse", "fenster": "window", "bett": "bed", "dach": "rooftop",
}


def _word_set(text):
    return [w.replace("*", "") for w in re.findall(r"[a-zäöüß*]+", str(text or "").lower()) if len(w.replace("*", "")) >= 2]


_WISH_BASE = {}


def _clip_wish_scores(sources, queries):
    """CLIP: pro Anfrage (englisches Bildwort) und Clip ein z-Wert = Begriff + 0,6 × Bild, je Clip gegen IDEA_VOCAB normiert.
    → {anfrage: [z je Clip]} oder None ohne Bild-KI."""
    m = clip_ready()
    if not m or not queries:
        return None
    try:
        with _CLIP_LOCK:
            B = m.texts(["a photo of a %s" % v for v in IDEA_VOCAB])
            T = m.texts(["a photo of a %s" % (s_.get("term") or "thing") for s_ in sources])
            ims = []
            for s_ in sources:
                key = (s_.get("path"), round(float(s_.get("dur") or 0), 1))
                if key not in _WISH_BASE:
                    d = float(s_.get("dur") or 0)
                    fr = [f for f in clip_frames(s_["path"], [d * q for q in (0.15, 0.35, 0.55, 0.75)], s_.get("crop")) if f is not None]
                    e = m.images(fr).mean(0) if fr else None
                    _WISH_BASE[key] = None if e is None else e / e.norm()
                ims.append(_WISH_BASE[key])
            Q = m.texts(["a photo of a %s" % q for q in queries])

            def z(E):
                bb = E @ B.T
                return ((E @ Q.T) - bb.mean(1, keepdim=True)) / bb.std(1, keepdim=True)
            zt = z(T)                                    # Clips × Anfragen
            out = {}
            ok = [i for i, e in enumerate(ims) if e is not None]
            zi = z(m.torch.stack([ims[i] for i in ok])) if ok else None
            for qi, q in enumerate(queries):
                row = []
                for ci in range(len(sources)):
                    v = float(zt[ci, qi])
                    if zi is not None and ci in ok:
                        v += 0.6 * float(zi[ok.index(ci), qi])
                    row.append(v)
                out[q] = row
            return out
    except Exception as e:
        logline("Text ↔ Bild: %r" % e)
        return None


def set_wishes(sources, caps, first=True):
    """Wünsche an die Clips hängen (siehe oben). caps = [(text, von, bis)] in Video-Zeit. → Liste (zeile, clip) fürs Log."""
    for s_ in sources:
        s_["wish"] = []
        s_.pop("first", None)
    if len(sources) < 2:
        return []
    if first:                                            # Anfang = dein erster Clip (Reihenfolge der Auswahl)
        sources[0]["wish"].append((0.0, 0.01, 1.0))
        sources[0]["first"] = True                       # v2.23: hat am Anfang Vorrang vor Textzeilen-Wünschen
    lines = [(t, a, e, [LYRIC_EN[w] for w in _word_set(t) if w in LYRIC_EN]) for t, a, e in caps or []]
    tw = [set(_word_set(s_.get("term"))) for s_ in sources]
    sc = _clip_wish_scores(sources, sorted({q for *_, qs in lines for q in qs}))
    hits = []
    for t, a, e, qs in lines:
        best = None
        for w in _word_set(t):                           # Wort steht wörtlich im Suchbegriff („Longboard“, „Bentley“)
            if len(w) >= 4:
                ks = [i for i, ws in enumerate(tw) if any(x.startswith(w) or w.startswith(x) for x in ws if len(x) >= 4)]
                if len(ks) == 1:
                    best = (9.0, ks[0])
        for q in qs:
            if sc:
                row = sc[q]
                o = sorted(range(len(row)), key=lambda i: -row[i])
                if row[o[0]] >= 2.4 and row[o[0]] - row[o[1]] >= 0.9 and (best is None or row[o[0]] > best[0]):
                    best = (row[o[0]], o[0])
            else:                                        # ohne Bild-KI: Übersetzung steckt im Suchbegriff („phone“ ⊂ „smartphone“)
                ks = [i for i, ws in enumerate(tw) if any(q.split()[-1] in x for x in ws)]
                if len(ks) == 1 and best is None:
                    best = (5.0, ks[0])
        if best:
            sources[best[1]]["wish"].append((a, e, 0.85))
            hits.append((t, sources[best[1]].get("term") or "?"))
    return hits


def say_wishes(job, sources, hits, first):
    if len(sources) < 2:
        return
    if first:
        job.say("  Anfang mit deinem ersten Clip (%s)" % (sources[0].get("term") or "Clip 1"))
    if hits:
        job.say("  Text ↔ Bild: " + " · ".join("„%s“ → %s" % (t[:28], c) for t, c in hits[:6]) + (" …" if len(hits) > 6 else ""))


def wish_of(s_, T, L):
    """Wie sehr soll Clip s_ im Zeitraum T … T+L laufen? 0 … 1 (Anteil des kürzeren Stücks × Stärke)."""
    best = 0.0
    for a, b, w in s_.get("wish") or ():
        ov = min(b, T + L) - max(a, T)
        if ov > 0:
            best = max(best, w * min(1.0, ov / max(0.01, min(b - a, L))))
    return best


def wish_score(picks):
    """Für plan_score: je Einstellung +1, wenn der gewünschte Clip läuft, −1, wenn ein anderer gewünscht war."""
    cs = list({id(p["c"]): p["c"] for p in picks}.values())
    if not any(c.get("wish") for c in cs):
        return 0.0
    T, sc = 0.0, 0.0
    for p in picks:
        own = wish_of(p["c"], T, p["L"])
        other = max([wish_of(c, T, p["L"]) for c in cs if c is not p["c"]] or [0.0])
        sc += own - other
        T += p["L"]
    return sc


# v2.97 – Bericht 28.12.: „ich habe 6 Videos reingezogen und er bringt dieses eine in den ersten 5, 6, 7 Sekunden 4-mal“. Ab 5 Clips
# lief die Planung noch wie vor v2.23 (je Takt-Schnitt neu gewürfelt, nur nicht zweimal direkt hintereinander), und jede spätere
# Reparatur nahm irgendeinen Clip mit Platz. Jetzt zählen alle Schritte gleich, was man sieht: Kommt ein Clip zu früh wieder?
def zu_frueh(folge, n):
    """folge = Clip je Einstellung (Pfade), n = Zahl der Clips. Höher = schlechter: 1 je Clip, der wiederkommt, obwohl noch einer fehlt,
    1 je A-B-A, 0,5 je A-B-C-A ab 5 Clips. Bei zwei Clips immer 0 (dort geht nur Abwechseln)."""
    if n < 3:
        return 0.0
    lauf = [x for i, x in enumerate(folge) if not i or folge[i - 1] != x]
    zuletzt, sc = {}, 0.0
    for i, x in enumerate(lauf):
        if x in zuletzt:
            d = i - zuletzt[x]
            sc += (1.0 if len(zuletzt) < n else 0.0) + (1.0 if d == 2 else 0.5 if d == 3 and n >= 5 else 0.0)
        zuletzt[x] = i
    return sc


def nach_abstand(sources, picks, i):
    """Ersatz-Clips für Einstellung i: zuerst die, bei denen am wenigsten zu früh wiederkommt, dann die längsten."""
    n, folge = len(sources), [p["path"] for p in picks]
    return sorted(sources, key=lambda s_: (zu_frueh(folge[:i] + [s_["path"]] + folge[i + 1:], n), -float(s_.get("dur") or 0)))


def mark_wished(picks):
    T = 0.0
    for p in picks:
        if wish_of(p["c"], T, p["L"]) >= 0.5:
            p["wished"] = True
        T += p["L"]
    return picks
