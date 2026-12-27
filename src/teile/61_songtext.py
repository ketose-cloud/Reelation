# ---------------------------------------------------------------- Songtext-Gedächtnis
# Pro Song (erkannt am Dateinamen, egal wie oft du ihn hochlädst) wird jede fertig bearbeitete Zeile mit
# ihrer Zeit im GANZEN Song gespeichert. Jeder Teil muss nur einmal erkannt/korrigiert werden – mit der
# Zeit liegt der komplette Songtext vor. Gespeichert in ~/ReelGenerator/lyrics/<song>.json.
LYRICS_DIR = os.path.join(HOME, "lyrics")
_LY_LOCK = threading.Lock()
# Wörter, auf denen eine Zeile ungern endet (gehören zum nächsten Wort: „von | der Brücke“ ist schlecht)
FUNC_WORDS = set("""der die das den dem des ein eine einen einem einer eines und oder aber doch denn weil dass wenn als
ob wie mit von vom zu zum zur auf aus in im ins an am ans aufs beim fürs bei für fur nach über uber unter vor hinter neben durch
gegen ohne um bis ich du er sie es wir ihr mein meine meinen meinem dein deine deinen deinem sein seine kein keine the a an and or but
of to in on at for with from by my your his her our their i you we they he she it is i'm im it's its no not just like""".split())
# v2.88: davon die, die am nächsten Wort kleben (Artikel, Präpositionen, mein/dein) – eine Reihe, die auf „die“ oder „auf“ endet, liest sich kaputt
ENG_WORDS = set("""der die das den dem des ein eine einen einem einer eines von vom zu zum zur auf aus in im ins an am ans aufs beim fürs bei für fur
über uber unter vor hinter neben durch gegen ohne um mein meine meinen meinem dein deine deinen deinem sein seine kein keine all alle
the a an of to in on at for with from by my your his her our their""".split())
# v2.88: damit fängt ein neuer Satzteil an / damit hängt eine Zeile an der davor / damit ist eine Zeile noch nicht fertig (dazu FUNC_WORDS).
# Gilt fürs Zusammenlegen von Zeilen im Fenster (satzGruppen) und für die Seiten von „Vollschreiben“
SATZ_AN = set("""und aber doch denn ich du wir ihr sie er ey yo oh okay jetzt heute damals früher hab kannst sag i you we they but""".split())
SATZ_WEITER = set("""zu auf in im ins beim am an ohne für mit von vom aus um dass ob oder als wie so to for with without of on at that or than""".split())
SATZ_OFFEN = set("""war waren ist sind bin bist wird will was nicht schon noch immer so mehr sich is was were not
fucking fuckng fuckin""".split())


def file_sha1(path):
    import hashlib
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def song_key(sid):
    """Stabiler Schlüssel für einen Song: Dateiname ohne Endung (Upload-Zeitstempel egal)."""
    sid = os.path.basename(str(sid or ""))
    meta = load_json(os.path.join(SONGS, sid + ".json"), {})
    name = meta.get("name") or re.sub(r"^\d{8}-\d{6}_", "", sid)
    key = re.sub(r"[^a-z0-9äöüß]+", "-", os.path.splitext(name)[0].lower()).strip("-")[:60] or "song"
    return key, name


def song_duration(sid):
    import wave
    try:
        with wave.open(os.path.join(SONGS, os.path.basename(sid) + ".preview.wav"), "rb") as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return 0.0


def _merge_iv(ivs):
    out = []
    for a, b in sorted((float(a), float(b)) for a, b in ivs if b > a):
        if out and a <= out[-1][1] + 0.3:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [[round(a, 2), round(b, 2)] for a, b in out]


def lyrics_load(sid):
    key, name = song_key(sid)
    d = load_json(os.path.join(LYRICS_DIR, key + ".json"), {})
    d.setdefault("lines", [])
    d.setdefault("covered", [])
    d.setdefault("name", name)
    return key, d


def lyrics_text(d):
    """Ganzer bekannter Songtext (deine Schreibweise, deine Zeilen) – für die Erkennung als Vorlage."""
    own = "\n".join(re.sub(r"\s*/\s*", " ", l["t"]) for l in sorted(d.get("lines") or [], key=lambda l: l["s"]))
    pasted = (d.get("pasted") or "").strip()
    return pasted if len(pasted) > len(own) else own


def lyrics_bonds():
    """Aus allen gespeicherten, von dir bearbeiteten Zeilen: welche Wortpaare du zusammenlässt (+) oder trennst (−),
    und wie viele Wörter deine Zeilen im Schnitt haben."""
    bond, lens = {}, []
    try:
        files = [f for f in os.listdir(LYRICS_DIR) if f.endswith(".json")]
    except OSError:
        files = []
    for f in files:
        ls = sorted(load_json(os.path.join(LYRICS_DIR, f), {}).get("lines") or [], key=lambda l: l["s"])
        for i, l in enumerate(ls):
            if not l.get("u"):
                continue
            ws = [norm_word(w) for w in re.sub(r"/", " ", l["t"]).split() if norm_word(w)]
            lens.append(len(ws))
            for a, b in zip(ws, ws[1:]):
                bond[a + "|" + b] = bond.get(a + "|" + b, 0) + 1
            nx = ls[i + 1] if i + 1 < len(ls) else None
            if nx and nx["s"] - l["e"] < 0.5 and ws:
                nws = [norm_word(w) for w in nx["t"].split() if norm_word(w)]
                if nws:
                    k = ws[-1] + "|" + nws[0]
                    bond[k] = bond.get(k, 0) - 1
    top = dict(sorted(bond.items(), key=lambda x: -abs(x[1]))[:3000])
    return {"bond": top, "avg": round(sum(lens) / len(lens), 2) if lens else 0, "n": len(lens)}


def lyrics_region(sid, start, end):
    key, d = lyrics_load(sid)
    start, end = float(start), float(end)
    lines = []
    for l in sorted(d["lines"], key=lambda l: l["s"]):
        if l["e"] <= start + 0.05 or l["s"] >= end - 0.05:
            continue
        o_ = {"t": l["t"], "s": round(max(0.0, l["s"] - start), 2), "e": round(min(end - start, l["e"] - start), 2), "u": l.get("u") or 0}
        if l.get("w"):
            o_["w"] = [round(max(0.0, x - start), 3) for x in l["w"]]
        if l.get("m"):
            o_["m"] = 1
        if l.get("a"):
            o_["a"] = l["a"]
        if l.get("q"):
            o_["q"] = l["q"]
        lines.append(o_)
    cov = [[round(max(a, start) - start, 2), round(min(b, end) - start, 2)] for a, b in d["covered"] if b > start and a < end]
    frac = sum(b - a for a, b in cov) / max(0.1, end - start)
    dur, ddur = song_duration(sid), float(d.get("dur") or 0)
    return {"key": key, "name": d["name"], "lines": lines, "covered": cov, "frac": round(min(1.0, frac), 3),
            "text": lyrics_text(d), "pasted": d.get("pasted") or "", "parts": len(d["covered"]),
            "total_lines": len(d["lines"]), "stimme": stimme_info(sid), "dur_mismatch": bool(ddur and dur and abs(dur - ddur) > 1.0)}


def lyrics_store(sid, start, end, lines, pasted=None, edited=False):
    """Zeilen eines Ausschnitts ins Song-Gedächtnis legen (ersetzt, was dort vorher stand)."""
    start, end = float(start), float(end)
    with _LY_LOCK:
        key, d = lyrics_load(sid)
        new = []
        for l in lines or []:
            t = re.sub(r"\s+", " ", str(l.get("t") or "")).strip()[:200]
            try:
                s, e = float(l["s"]) + start, float(l["e"]) + start
            except (KeyError, TypeError, ValueError):
                continue
            if t and e > s:
                n_ = {"t": t, "s": round(s, 2), "e": round(e, 2), "u": 1 if edited or l.get("u") else 0}
                try:                                      # v2.49: Wortzeiten mitspeichern – vorher war „Wort für Wort“ nach dem Wiederkommen nur geschätzt
                    if l.get("w"):
                        n_["w"] = [round(float(x) + start, 3) for x in l["w"]][:40]
                except (TypeError, ValueError):
                    pass
                if l.get("m"):
                    n_["m"] = 1
                if l.get("a") in (1, 2):                  # v2.53: Wörter liegen auf der Stimme
                    n_["a"] = l["a"]
                if l.get("q"):                            # v2.56: Nummern der unsicheren Wörter
                    n_["q"] = [int(x) for x in l["q"][:40] if str(x).isdigit()]
                new.append(n_)

        def inside(l):      # liegt eine alte Zeile überwiegend in diesem Ausschnitt?
            ov = min(l["e"], end) - max(l["s"], start)
            return ov > 0.5 * (l["e"] - l["s"])
        keep = [l for l in d["lines"] if not inside(l)]
        for l in new:       # angeschnittene Zeilen am Rand nicht doppelt speichern
            if not any(min(l["e"], k["e"]) - max(l["s"], k["s"]) > 0.5 * (l["e"] - l["s"]) for k in keep):
                keep.append(l)
        d["lines"] = sorted(keep, key=lambda l: l["s"])
        d["covered"] = _merge_iv(d["covered"] + [[start, end]])
        if pasted is not None and len(pasted.strip()) > 20:
            d["pasted"] = pasted.strip()[:20000]
        d["dur"] = round(song_duration(sid), 2) or d.get("dur") or 0
        d["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
        os.makedirs(LYRICS_DIR, exist_ok=True)
        save_json(os.path.join(LYRICS_DIR, key + ".json"), d)
    return key, len(new), len(d["lines"])


def split_two(words):
    """Beste Stelle für einen Umbruch in zwei Zeilen: möglichst gleich breit, nie nach „der/von/und …“."""
    best, bi = None, 1
    tot = sum(len(w) for w in words) + len(words) - 1
    for i in range(1, len(words)):
        left = sum(len(w) for w in words[:i]) + i - 1
        c = abs(2 * left - tot) / max(1, tot) * 4
        if norm_word(words[i - 1]) in FUNC_WORDS:
            c += 3
        if re.search(r"[,;:.!?]$", words[i - 1]):
            c -= 1.5
        if best is None or c < best:
            best, bi = c, i
    return [" ".join(words[:bi]), " ".join(words[bi:])]
