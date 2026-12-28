HALLU = re.compile(r"untertitel|zdf|amara|vielen dank f(ü|ue)rs zuschauen|thanks for watching|subscribe|abonnier|we.ll be right back", re.I)
HALLU_GANZ = re.compile(r"^\W*(musik|music|applaus|applause|instrumental)\W*$", re.I)   # v2.97: steht so allein da, wenn kaum Stimme zu hören ist
WHISPER_MODELS = {}


def lazy_import(mod, pkgs, job=None, msg=None):
    """Importiert ein Paket; fehlt es, wird es einmalig installiert (ohne Neustart)."""
    import importlib
    try:
        return importlib.import_module(mod)
    except ImportError:
        pass
    if job and msg:
        job.say(msg)
    if not pip_install(pkgs):
        raise UserError("Konnte %s nicht installieren. Schick mir das Terminal-Fenster." % ", ".join(pkgs))
    import site
    try:
        site.addsitedir(site.getusersitepackages())
    except Exception:
        pass
    importlib.invalidate_caches()
    return importlib.import_module(mod)


def norm_word(w):
    return re.sub(r"[^\w']+", "", w.lower().replace("’", "'"))


def align_lyrics(words, lyrics):
    """Erkannte Wörter (mit Zeiten) auf deinen eingefügten Songtext legen: Schreibweise von dir, Timing von der Erkennung."""
    import difflib
    lyr, brk = [], set()
    for line in lyrics.strip().splitlines():
        ws = [w for w in line.split() if norm_word(w)]
        lyr += ws
        if ws:
            brk.add(len(lyr) - 1)              # Zeilenende im Songtext = natürliche Pause
    if not lyr or not words:
        return words
    a, b = [norm_word(w["w"]) for w in words], [norm_word(w) for w in lyr]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    blocks = [m for m in sm.get_matching_blocks() if m.size]
    if not blocks or sum(m.size for m in blocks) < max(2, len(words) * 0.25):
        return words                       # passt nicht zusammen → Erkennung behalten
    # Bereich im Songtext, der im Ausschnitt vorkommt (erste bis letzte Übereinstimmung)
    j0 = max(0, blocks[0].b - blocks[0].a)
    j1 = min(len(lyr), blocks[-1].b + blocks[-1].size + (len(a) - blocks[-1].a - blocks[-1].size))
    times = {}
    for m in blocks:
        for k in range(m.size):
            times[m.b + k] = (words[m.a + k]["s"], words[m.a + k]["e"], m.a + k)
    t_first, t_last = words[0]["s"], words[-1]["e"]
    out, j, la = [], j0, -1
    while j < j1:
        if j in times:
            s, e, la = times[j]
            out.append({"w": lyr[j], "s": s, "e": e, "br": j in brk})
            j += 1
            continue
        k = j
        while k < j1 and k not in times:
            k += 1
        na = times[k][2] if k in times else len(words)
        # Zeitspanne der erkannten (aber anders geschriebenen) Wörter zwischen den Treffern
        ps = words[la + 1]["s"] if la + 1 < na else (out[-1]["e"] if out else t_first)
        ns = words[na - 1]["e"] if na - 1 > la else (times[k][0] if k in times else t_last)
        n = k - j
        step = max(0.08, (ns - ps) / max(1, n))
        for q in range(n):
            out.append({"w": lyr[j + q], "s": ps + q * step, "e": ps + (q + 1) * step, "br": (j + q) in brk})
        j = k
    return out or words


def tidy_words(words):
    """Whisper hängt Pausen gern an ein Wort an (Wort „beginnt“ schon in der Stille oder hört erst
    viel später auf). Solche überlangen Wörter auf eine realistische Sprechdauer kürzen –
    und zwar an der Seite, an der das Wort am Nachbarn „klebt“. So erscheint Text nicht in Pausen."""
    out = [dict(w) for w in words]
    for i, w in enumerate(out):
        est = 0.16 + 0.07 * max(1, len(norm_word(w["w"])))
        d = w["e"] - w["s"]
        if d <= 2.0 * est:
            continue
        prev_e = out[i - 1]["e"] if i else 0.0
        next_s = out[i + 1]["s"] if i + 1 < len(out) else w["e"] + 9
        glued_before = w["s"] - prev_e < 0.06
        glued_after = next_s - w["e"] < 0.06
        keep = 1.5 * est
        if glued_before and (not glued_after or (i == 0 and w["s"] < 0.15)):
            w["s"] = round(w["e"] - keep, 3)      # Start lag zu früh (in der Pause davor)
        else:
            w["e"] = round(w["s"] + keep, 3)      # Ende lag zu spät (in der Pause danach)
    return out


# v2.24 – Bericht 11.12.: „bei den Lyrics muss ich immer noch viel Hand anlegen – Slang und Verständlichkeit“. Ausgewertet: 102
# Korrekturen, fast jede nur einmal („Takoya → Tag Heuer“, „schau dich → shawty“, „meinem → meim“) – eine Ersetzungsliste bringt
# nichts. Whisper soll stattdessen VORHER wissen, wie du redest: Hotwords = dein Wortschatz (Wörter, die du in Korrekturen neu
# geschrieben hast, zählen dreifach; dazu Wörter aus allen von dir bearbeiteten Zeilen), und bei neuen Songs deine Zeilen aus anderen
# Songs als Schreibweise-Vorlage (Whisper übernimmt Stil und Schreibweise des Prompts: „meim“, „spieln“, „is“).
LEX_SKIP = set("""ich du er sie es wir ihr nicht auch noch schon mal dann jetzt hier da was wer wie so ja nein mehr
immer alles alle ganz gar nur sein bin bist ist sind war hab habe hat haben mach macht machen geht gehen kommt kommen will kann
mir dir mich dich uns euch ihm ihn neu neue neues neuer genau viel viele nett davor danach warn musste muss wow yeah okay oh ey
schwarz weiß gut gute guten heute morgen nacht tag""".split())


def lyric_lexicon(limit=36):
    """Dein Wortschatz für die Erkennung (häufigste zuerst, Schreibweise wie bei dir)."""
    from collections import Counter
    cnt, case = Counter(), {}

    def add(text, w8):
        for raw in re.findall(r"[A-Za-zÄÖÜäöüß*'][\wÄÖÜäöüß*'-]*", str(text or "")):
            k = raw.lower().strip("'-")
            if len(k) < 3 or k in LEX_SKIP or k in FUNC_WORDS or k.isdigit():
                continue
            cnt[k] += w8
            case.setdefault(k, Counter())[raw] += 1
    try:
        files = [f for f in os.listdir(LYRICS_DIR) if f.endswith(".json")]
    except OSError:
        files = []
    for f in files:
        for l in load_json(os.path.join(LYRICS_DIR, f), {}).get("lines") or []:
            if l.get("u"):
                add(re.sub(r"/", " ", l.get("t") or ""), 1)
    for e in read_events(60000):
        if e.get("type") == "ui" and e.get("k") == "set" and str(e.get("el") or "").startswith("Textzeile") and " → " in str(e.get("v") or ""):
            a, b = str(e["v"]).split(" → ", 1)
            old = {w.lower() for w in a.split()}
            add(" ".join(w for w in b.split() if w.lower() not in old), 3)     # was Whisper falsch hatte, zählt mehr
    best = [k for k, n in cnt.most_common() if n >= 2][:limit]
    return [case[k].most_common(1)[0][0] for k in best]


def style_prompt(exclude_key=None, chars=320):
    """Deine bearbeiteten Zeilen aus ANDEREN Songs (neueste zuerst) – für Songs ohne eigenes Gedächtnis."""
    out = []
    try:
        files = sorted((f for f in os.listdir(LYRICS_DIR) if f.endswith(".json")),
                       key=lambda f: -os.path.getmtime(os.path.join(LYRICS_DIR, f)))
    except OSError:
        files = []
    for f in files:
        if exclude_key and f[:-5] == exclude_key:
            continue
        for l in sorted(load_json(os.path.join(LYRICS_DIR, f), {}).get("lines") or [], key=lambda l: l.get("s", 0)):
            if l.get("u"):
                out.append(re.sub(r"\s*/\s*", " ", l.get("t") or ""))
        if sum(len(x) + 1 for x in out) > chars:
            break
    return " ".join(out)[-chars:]


GROSS = "large-v2"                                       # v2.56: tritt im Selbst-Test gegen das jetzige Modell an


def whisper_wahl():
    """Das Modell für „Sehr genau“: das große nur, wenn es an deinen Korrekturen messbar besser war."""
    t = load_json(CFG, {}).get("modell_test") or {}
    return GROSS if t.get("on") and whisper_da(GROSS) else "large-v3-turbo"


def get_whisper(fw, name, say):
    if name not in WHISPER_MODELS:
        say("Lade Sprachmodell „%s“ … (beim ersten Mal einmalig %s Download)" % (name, {"small": "~480 MB", GROSS: "~3,1 GB"}.get(name, "~1,6 GB")), 20)
        try:
            WHISPER_MODELS[name] = fw.WhisperModel(whisper_ort(name) or name, device="cpu", compute_type="int8")
        except Exception as e:
            if name in ("small", GROSS):
                raise
            logline("Turbo-Modell nicht ladbar (%r) → nehme medium" % e)
            name = "medium"
            WHISPER_MODELS[name] = fw.WhisperModel(name, device="cpu", compute_type="int8")
    return WHISPER_MODELS[name]


def _norm_tokens(text):
    return [t for t in (re.sub(r"[^a-zäöüß0-9']", "", w.lower().replace("*", "")) for w in re.sub(r"/", " ", text).split()) if t]


def _edits(a, b):
    """Wort-Editierdistanz (so viele Wörter müsstest du ändern/löschen/ergänzen)."""
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        prev = cur
    return prev[-1]


def sep_windows(maxn=3, span=20.0):
    """Ausschnitte (≤ span s) aus deinen Songs, in denen ALLE Zeilen von dir korrigiert sind → [(sid, key, a, b, lines)]."""
    songs = {}
    for f in os.listdir(SONGS) if os.path.isdir(SONGS) else []:
        if f.endswith(".json") and not f.endswith(".beats.json"):
            sid = f[:-5]
            if os.path.isfile(os.path.join(SONGS, sid)):
                songs.setdefault(song_key(sid)[0], []).append(sid)
    out = []
    try:
        files = sorted((f for f in os.listdir(LYRICS_DIR) if f.endswith(".json")),
                       key=lambda f: -os.path.getmtime(os.path.join(LYRICS_DIR, f)))
    except OSError:
        files = []
    for f in files:
        key = f[:-5]
        if key not in songs:
            continue
        ls = sorted(load_json(os.path.join(LYRICS_DIR, f), {}).get("lines") or [], key=lambda l: l["s"])
        best = None
        for i in range(len(ls)):
            j, words = i, 0
            while j < len(ls) and ls[j]["e"] - ls[i]["s"] <= span and ls[j].get("u"):
                words += len(_norm_tokens(ls[j]["t"]))
                j += 1
            if j - i >= 4 and words >= 12 and (best is None or words > best[0]):
                best = (words, ls[i]["s"] - 0.4, ls[j - 1]["e"] + 0.4, ls[i:j])
        if best:
            out.append((sorted(songs[key])[-1], key, max(0.0, best[1]), best[2], best[3]))
        if len(out) >= maxn:
            break
    return out


class TuneStop(Exception):
    pass


ASR_LOCK = threading.Lock()       # v2.34: Erkennung im Hintergrund-Test und deine Erkennung nie gleichzeitig auf demselben Modell


def sep_windows_sig(wins):
    return "|".join("%s:%.1f-%.1f:%d" % (k, a, b, len(ls)) for _, k, a, b, ls in wins)


def asr_messen(model, win, use, kw, sh, r, was):
    """Einen Ausschnitt erkennen und gegen deine Zeilen zählen: falsche Wörter, Zeilenanfänge, Dauer → r."""
    import difflib
    sid, key, a, b, lines = win
    ref = [t for l in lines for t in _norm_tokens(l["t"])]
    t0 = time.time()
    audio = asr_audio(os.path.join(SONGS, sid), a, b, use, spur=False)      # ohne Gesangsspur: gemessen wird, was bei allen Songs gilt
    words, _ = asr_words(model, audio, "de", style_prompt(key), kw, b - a)
    words = drop_loops(words)[0]
    words = onset_fix(align_words(model, audio, words, b - a, "de"), voice_curve(audio)) if words else words
    if sh and words:
        words = shift_words(words, sh, b - a)
    r["t"] += time.time() - t0
    hyp = [t for w in words for t in _norm_tokens(w["w"])]
    err = _edits(ref, hyp)
    r["err"] += err
    r["ref"] += len(ref)
    hw = [(t, w["s"]) for w in words for t in _norm_tokens(w["w"])[:1]]     # Zeilenanfang: erstes Wort wiederfinden
    sm = difflib.SequenceMatcher(None, ref, [t for t, _ in hw], autojunk=False)
    mp = {blk.a + q: blk.b + q for blk in sm.get_matching_blocks() for q in range(blk.size)}
    pos = 0
    for l in lines:
        if pos in mp:
            r["dt"].append(abs(hw[mp[pos]][1] + a - l["s"]))
        pos += len(_norm_tokens(l["t"]))
    logline("ERKENNUNGS-TEST %s %s: %d/%d Wörter falsch, %.1f s" % (key, was, err, len(ref), time.time() - t0))


# v2.61: Der Selbst-Test darf jederzeit unterbrochen werden. Jede fertige Messung (Ausschnitt × Variante) liegt in tune_teil.json, beim nächsten Mal
# fehlt nur noch der Rest. Wortschatz und Timing-Korrektur bleiben für den ganzen Test gleich, sonst wäre der Vergleich nicht fair.
TUNE_TEIL = os.path.join(HOME, "tune_teil.json")


def tune_teil():
    """Angefangener Selbst-Test oder {} (zu alt oder aus einer anderen Version → von vorn)."""
    t = load_json(TUNE_TEIL, {})
    return t if t.get("r") and t.get("v") == VERSION and time.time() - t.get("t", 0) < 7 * 86400 else {}


def tune_key(win, was):
    """Ausschnitt + Variante; änderst du dort eine Zeile, wird nur dieser Ausschnitt neu gemessen."""
    _, key, a, b, lines = win
    return "%s:%.1f-%.1f:%08x|%s" % (key, a, b, zlib.crc32(json.dumps([(l["s"], l["t"]) for l in lines]).encode("utf-8")), was)


def tune_messen(teil, modell, win, use, r, was, stop):
    """Eine Messung zu r dazuzählen: gemerkt oder jetzt gemessen (modell() lädt erst, wenn wirklich gemessen wird)."""
    k = tune_key(win, was)
    e = teil["r"].get(k)
    if e is None:
        if stop():
            raise TuneStop()
        m = modell()
        if stop():                                       # das Laden kann dauern
            raise TuneStop()
        e = {"err": 0, "ref": 0, "t": 0.0, "dt": []}
        asr_messen(m, win, use, teil["kw"], teil["sh"], e, was)
        teil["r"][k] = e
        if teil.get("merken"):
            save_json(TUNE_TEIL, teil)
    for x in ("err", "ref", "t", "dt"):
        r[x] += e[x]


def modell_test(wins, teil, use, basis, say, stop):
    """v2.56: das große Modell (3,1 GB) gegen das jetzige, gleiche Ausschnitte, gleiche Regeln. Nicht besser → es wird wieder gelöscht und erst
    wieder probiert, wenn du viel Neues korrigiert hast. basis = {err, ref, t} des jetzigen."""
    c = load_json(CFG, {})
    alt = c.get("modell_test") or {}
    if alt and basis["ref"] < 1.6 * alt.get("words", 0) and (alt.get("on") is False or alt.get("sig") == sep_windows_sig(wins)):
        return alt
    da = whisper_da(GROSS)
    if not da and shutil.disk_usage(HOME).free < 12e9:
        logline("MODELL-TEST: zu wenig freier Speicher")
        return alt
    import faster_whisper as fw
    say("Einmalig: lade das große Sprachmodell zum Vergleichen (3,1 GB) …" if not da else "Teste das große Sprachmodell …", 92)
    if not da:                                           # merken, dass WIR es geladen haben – nur dann wird es auch wieder gelöscht
        c["modell_geladen"] = GROSS
        save_json(CFG, c)
    vorher = GROSS in WHISPER_MODELS
    r = {"err": 0, "ref": 0, "t": 0.0, "dt": []}
    try:
        for w_ in wins:
            tune_messen(teil, lambda: get_whisper(fw, GROSS, lambda *a: None), w_, use, r, GROSS + (" mit Trennung" if use else ""), stop)
    finally:
        if not vorher:
            WHISPER_MODELS.pop(GROSS, None)              # gibt den Arbeitsspeicher frei
    on = r["err"] < basis["err"] and (r["err"] <= basis["err"] * 0.9 or basis["err"] - r["err"] >= 3)
    out = {"on": bool(on), "words": r["ref"], "err_on": r["err"], "err_off": basis["err"], "wer_on": round(r["err"] / float(max(1, r["ref"])), 3),
           "wer_off": round(basis["err"] / float(max(1, basis["ref"])), 3), "t_on": round(r["t"] / len(wins), 1), "sig": sep_windows_sig(wins),
           "date": time.strftime("%Y-%m-%d %H:%M")}
    c = load_json(CFG, {})
    c["modell_test"] = out
    save_json(CFG, c)
    logline("MODELL-TEST ERGEBNIS: %s" % json.dumps(out, ensure_ascii=False))
    if not on and c.get("modell_geladen") == GROSS:
        modell_loeschen(GROSS)
    return out


def modell_loeschen(name):
    """Das nur zum Vergleichen geladene Modell wieder weg (Zwischenspeicher von Hugging Face, genau dieser eine Ordner)."""
    try:
        from faster_whisper.utils import download_model
        p = os.path.realpath(download_model(name, local_files_only=True))
        while os.path.basename(p) and not os.path.basename(p).startswith("models--"):
            p = os.path.dirname(p)
        if os.path.basename(p).endswith("whisper-" + name):
            n = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(p) for f in fs if not os.path.islink(os.path.join(d, f)))
            shutil.rmtree(p, ignore_errors=True)
            logline("MODELL-TEST: %s wieder gelöscht (%.1f GB)" % (name, n / 1e9))
    except Exception as e:  # noqa
        logline("Modell löschen: %r" % e)


def asr_tune(say=lambda m, *a: None, stop=lambda: False, weiter=False):
    """Misst an deinen korrigierten Zeilen (= Musterlösung): wie viele Wörter wären falsch, wie weit liegen Zeilenanfänge daneben,
    wie lange dauert es – einmal ohne, einmal mit Stimm-Trennung. Nur was messbar besser ist (≥ 10 % oder ≥ 3 Wörter weniger falsch),
    wird übernommen. stop() → Pause (du machst selbst etwas); weiter=True setzt einen angefangenen Test fort und merkt sich jede Messung."""
    wins = sep_windows()
    if not wins:
        raise UserError("Noch zu wenig korrigierter Text: Ich brauche Ausschnitte mit mindestens 4 Zeilen, die du bearbeitet hast.")
    fw = lazy_import("faster_whisper", ["faster-whisper"], None, None)
    teil = tune_teil() if weiter else {}
    if not teil:
        import inspect
        lex = lyric_lexicon()
        kann = "hotwords" in inspect.signature(fw.WhisperModel.transcribe).parameters
        teil = {"v": VERSION, "t": time.time(), "r": {}, "kw": {"hotwords": " ".join(lex)} if lex and kann else {}, "sh": timing_shift(),
                "merken": weiter}
    elif weiter:
        logline("SELBST-TEST macht weiter (%d Messungen schon fertig)" % len(teil["r"]))
    leer = lambda: {"err": 0, "ref": 0, "t": 0.0, "dt": []}
    res = {False: leer(), True: leer()}

    def modell(use):
        if use:
            sep_model(say)                               # vorher laden, damit das nicht in die Zeit zählt
        return get_whisper(fw, "large-v3-turbo", say)
    for k, w_ in enumerate(wins):
        for use in (False, True):
            say("Test %d/%d (%s): %s …" % (k + 1, len(wins), w_[1][:30], "mit Trennung" if use else "ohne Trennung"),
                10 + 80 * (2 * k + use) / (2 * len(wins)))
            tune_messen(teil, lambda: modell(use), w_, use, res[use], "mit Trennung" if use else "ohne Trennung", stop)
    off, on = res[False], res[True]
    w_off, w_on = off["err"] / float(max(1, off["ref"])), on["err"] / float(max(1, on["ref"]))
    dt = lambda r: sum(r["dt"]) / len(r["dt"]) if r["dt"] else None
    better = on["err"] < off["err"] and (on["err"] <= off["err"] * 0.9 or off["err"] - on["err"] >= 3)   # gleich gut = aus (nur langsamer)
    out = {"on": bool(better), "n": len(wins), "words": off["ref"], "err_off": off["err"], "err_on": on["err"],
           "wer_off": round(w_off, 3), "wer_on": round(w_on, 3), "t_off": round(off["t"] / len(wins), 1),
           "t_on": round(on["t"] / len(wins), 1), "dt_off": dt(off) and round(dt(off), 2), "dt_on": dt(on) and round(dt(on), 2),
           "date": time.strftime("%Y-%m-%d %H:%M"), "sig": sep_windows_sig(wins)}
    c = load_json(CFG, {})
    c["sep_test"] = out
    save_json(CFG, c)
    logline("STIMM-TEST ERGEBNIS: %s" % json.dumps(out, ensure_ascii=False))
    say("Ohne Trennung: %d von %d Wörtern falsch (%.0f %%), %.0f s · Mit Trennung: %d falsch (%.0f %%), %.0f s"
        % (off["err"], off["ref"], 100 * w_off, out["t_off"], on["err"], 100 * w_on, out["t_on"]), 91)
    try:
        g = modell_test(wins, teil, bool(better), res[bool(better)], say, stop)
        if g.get("words"):
            say("Großes Modell: %d statt %d falsch → %s" % (g["err_on"], g["err_off"], "wird jetzt benutzt" if g["on"] else "bleibt aus"), 100)
    except TuneStop:
        raise
    except Exception as e:  # noqa
        logline("MODELL-TEST ging nicht: %s" % str(e)[-300:])
    c = load_json(CFG, {})
    c["modell_versucht"] = time.strftime("%Y-%m-%d %H:%M")     # auch ohne Ergebnis (kein Platz, kein Netz): erst mit neuen Korrekturen wieder
    save_json(CFG, c)
    try:
        os.remove(TUNE_TEIL)                             # fertig: der nächste Test fängt mit neuen Korrekturen frisch an
    except OSError:
        pass
    return out


def sep_test(job):
    job.result = asr_tune(job.say)


# v2.34 – „Punkt vier soweit es Sinn macht – bisher hat das Lernen nicht viel gebracht“: Der Test läuft jetzt von selbst im Hintergrund,
# sobald es neue korrigierte Stellen gibt, seit v2.61 nur in Pausen: nichts läuft und du hast TUNE_RUHE Sekunden nichts angefasst (tune_frei). Er übernimmt nur, was
# gemessen besser ist, und die Oberfläche zeigt die Zahl („bei deinen Songs 22 % → 16 % Wörter falsch“). REELGEN_NO_TUNE=1 schaltet ab.
TUNE = {"state": "", "msg": ""}
TUNE_RUHE = 120


def tune_frei():
    return not any(j.state == "running" for j in list(JOBS.values())) and time.time() - BEDIENT["t"] > TUNE_RUHE


def tune_due():
    if os.environ.get("REELGEN_NO_TUNE") or (load_json(CFG, {}).get("sep") or "auto") != "auto":
        return None
    c = load_json(CFG, {})
    t = c.get("sep_test") or {}
    fail = c.get("tune_fail") or {}
    if fail.get("until", 0) > time.time():
        return None
    wins = sep_windows()
    if len(wins) < 2:
        return None
    if tune_teil():                                      # v2.61: angefangen → in der nächsten Pause weiter, ohne 6 h Sperre
        return wins
    if t.get("sig") == sep_windows_sig(wins) and c.get("modell_versucht"):      # v2.56: das große Modell einmal auch ohne neue Korrekturen
        return None                                      # nichts Neues korrigiert seit dem letzten Test
    try:
        last = time.mktime(time.strptime(t.get("date", ""), "%Y-%m-%d %H:%M"))
    except (ValueError, OverflowError):
        last = 0
    return wins if time.time() - last > 6 * 3600 else None


def tune_loop():
    time.sleep(600)                                      # nicht direkt beim Start (da lädt eh schon viel)
    while True:
        warte = 30
        try:
            if tune_frei():
                warte = 300
            if tune_frei() and tune_due():
                TUNE.update(state="running", msg="Teste die Erkennung an deinen korrigierten Zeilen …")
                logline("=== ERKENNUNG SELBST-TEST (Hintergrund) ===")
                out = asr_tune(lambda m, *a: TUNE.update(msg=m), lambda: not tune_frei(), weiter=True)
                TUNE.update(state="done", msg="")
                logline("SELBST-TEST: Stimm-Trennung %s (%d → %d Wörter falsch von %d)" % ("AN" if out["on"] else "aus", out["err_off"],
                                                                                    out["err_on"], out["words"]))
        except TuneStop:
            warte = 30
            TUNE.update(state="", msg="")
            logline("SELBST-TEST macht Pause, weil du etwas machst (%d Messungen fertig) – geht später dort weiter" % len(tune_teil().get("r") or {}))
        except Exception as e:
            TUNE.update(state="", msg="")
            logline("SELBST-TEST geht nicht: %s" % str(e)[-200:])
            c = load_json(CFG, {})
            c["tune_fail"] = {"until": time.time() + 7 * 86400, "why": str(e)[-200:]}
            save_json(CFG, c)
        time.sleep(warte)


def run_sep_test(job):
    try:
        sep_test(job)
        job.state, job.progress = "done", 100
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Test fehlgeschlagen: %s" % e


def asr_audio(path, start, end, sep=False, say=lambda m, *a: None, spur=True):
    """Ausschnitt (mit 0,3 s Vorlauf) als 16-kHz-Mono-Zahlen. sep: vorher die Stimme vom Beat trennen (Demucs), sonst nur filtern
    (Mitte L+R, Bass und Zischen raus). Audio selbst einlesen – so braucht faster-whisper kein PyAV
    (manche PyAV-Versionen passen nicht → „unexpected keyword argument 'metadata_errors'“)."""
    import wave
    np = lazy_import("numpy", ["numpy"])
    wav = os.path.join(TMP, "asr_%s.wav" % uuid.uuid4().hex[:8])
    a0, dur = max(0.0, start - 0.3), end - start + 0.6
    done = False
    st = stimme_info(os.path.basename(path)) if spur else None
    if st:                                               # v2.56: deine Gesangsspur – kein Beat, keine Trennung nötig
        a0 = max(0.0, start - 0.3 - st["off"])
        run_ff(["-ss", "%.3f" % a0, "-t", "%.3f" % max(0.1, dur - max(0.0, st["off"] - start + 0.3)), "-i", stimme_pfad(os.path.basename(path)),
                "-af", "highpass=f=90,lowpass=f=7800,dynaudnorm=g=15:m=8", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav])
        a0, done = a0 + st["off"], True
    if sep and not done:
        try:
            t0 = time.time()
            separate_vocals(path, a0, dur, wav, say)
            say("Stimme vom Beat getrennt (%.0f s)" % (time.time() - t0), 40)
            done = True
        except JobCancel:                                # nur verdrängt/abgebrochen – kein Fehler
            raise
        except Exception as e:
            logline("STIMM-TRENNUNG FEHLER: %s" % str(e)[-300:])
            say("Stimm-Trennung ging nicht – erkenne ohne")
    if not done:
        run_ff(["-ss", "%.3f" % a0, "-t", "%.3f" % dur, "-i", path,
                "-af", "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=140,lowpass=f=7500,dynaudnorm", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav])
    try:
        with wave.open(wav, "rb") as wf:
            x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        # v2.34: Ausschnitt ab 0:00 hatte KEINEN Vorlauf, asr_words/vocal_regions ziehen aber immer 0,3 s ab → alle Wörter 0,3 s zu früh.
        # Fehlenden Vorlauf mit Stille auffüllen, damit es immer genau 0,3 s sind.
        miss = int(round((0.3 - (start - a0)) * 16000))
        if miss > 0:
            x = np.concatenate([np.zeros(miss, np.float32), x])
        need = int((end - start + 0.6) * 16000)          # Gesangsspur hört früher auf als der Song
        return np.concatenate([x, np.zeros(need - len(x), np.float32)]) if st and len(x) < need else x
    finally:
        try:
            os.remove(wav)
        except OSError:
            pass


def junk_word(t):
    """v2.34 – Bruchstücke, die Whisper bei Ton ohne (klare) Stimme erfindet: „-0“, „-128“, „-c“, „-hung“ (Log 14.12. 18:53:
    „T -Rex -en -hung M | -128 -0 -1 -0 -0 | -0 -0 -n -c -c“). Echte Zahlen wie „300“ oder „100k“ bleiben."""
    t = t.strip()
    core = re.sub(r"[^\w]", "", t)
    if not core:
        return True
    if t.startswith("-") and (len(core) <= 4 or core.isdigit()):
        return True
    return False


def drop_junk(words):
    """Bruchstücke raus, dazu Wiederholungs-Schleifen (dasselbe Einzelzeichen ≥ 3× hintereinander) und Abschnitte, die zu mehr als
    40 % aus Bruchstücken bestehen (dann ist der ganze Abschnitt erfunden)."""
    out, run = [], 0
    for i, w in enumerate(words):
        if junk_word(w["w"]):
            continue
        same = out and norm_word(out[-1]["w"]) == norm_word(w["w"]) and w["s"] - out[-1]["e"] < 0.3
        run = run + 1 if same else 0
        if run >= 2 and len(norm_word(w["w"])) <= 1:     # „c c c“ – aber „ja ja ja ja“ ist echter Rap und bleibt
            continue
        out.append(w)
    return out


def asr_words(model, audio, lang, prompt, kw, length):
    """Whisper laufen lassen → Wörter mit Zeiten relativ zum Ausschnitt (ohne den 0,3-s-Vorlauf), Halluzinationen raus."""
    with ASR_LOCK:
        return _asr_words(model, audio, lang, prompt, kw, length)


def _asr_words(model, audio, lang, prompt, kw, length):
    kw = dict({"vad_filter": False}, **kw)
    segs, info = model.transcribe(audio, language=lang, word_timestamps=True, beam_size=5,
                                  condition_on_previous_text=False, initial_prompt=prompt or None, **kw)
    words = []
    for sg in segs:
        if HALLU.search(sg.text or "") or HALLU_GANZ.match(sg.text or "") or (getattr(sg, "no_speech_prob", 0) > 0.75 and sg.avg_logprob < -0.9):
            continue
        sw = [w for w in (sg.words or []) if (w.word or "").strip()]
        if sw and sum(junk_word(w.word) for w in sw) > 0.4 * len(sw):
            logline("ERKENNUNG: Abschnitt verworfen (Bruchstücke): %s" % (sg.text or "")[:120])
            continue
        for w in sg.words or []:
            t = (w.word or "").strip()
            if not t:
                continue
            s, e = w.start - 0.3, w.end - 0.3           # wieder auf den Ausschnitt beziehen
            if e <= 0 or s >= length:
                continue
            words.append({"w": t, "s": round(max(0.0, s), 3), "e": round(min(length, e), 3),
                          "p": round(getattr(w, "probability", 1.0), 2)})
    return drop_junk(words), info


# v2.25 – „wenn die 10–20 Sekunden dazu führen, dass ich deutlich weniger korrigieren muss, dann natürlich – sonst hinfällig.
# Das müsste man herausfinden können.“ Stimm-Trennung mit Demucs (htdemucs, Meta, MIT-Lizenz, 84 MB) vor der Erkennung. Läuft
# ohne torchaudio (nur torch, das mit der Takt-KI kommt). Ob es bei DIR hilft, misst sep_test() an deinen korrigierten Zeilen.
DEMUCS_URL = "https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/955717e8-8726e21a.th"
_SEP = []


def sep_wanted():
    """Einstellung „Stimme trennen“: an / aus / auto (= Testergebnis; ohne Test aus – erst messen, dann warten lassen)."""
    c = load_json(CFG, {})
    mode = c.get("sep") or "auto"
    if mode in ("an", "aus"):
        return mode == "an"
    return bool((c.get("sep_test") or {}).get("on"))


def sep_model(say=lambda m, *a: None):
    if _SEP:
        return _SEP[0]
    import importlib
    if sys.platform == "darwin" and platform.machine() != "arm64":
        raise UserError("Die Stimm-Trennung braucht einen Mac mit Apple-Chip")
    try:
        importlib.import_module("torch")
    except ImportError:
        say("Einmalig: installiere PyTorch (ca. 140 MB) …")
        if not pip_install(["torch", "numpy", "einops"]):
            raise UserError("PyTorch ließ sich nicht installieren")
        _user_site_refresh()
    import torch
    try:
        importlib.import_module("torchaudio")
    except Exception:                                    # openunmix (von Demucs genutzt) importiert torchaudio – Ersatz reicht
        ta = _torchaudio_shim(torch)
        sys.modules.setdefault("torchaudio", ta)
        sys.modules.setdefault("torchaudio.transforms", ta.transforms)
    try:
        importlib.import_module("demucs.apply")
    except ImportError:
        say("Einmalig: installiere die Stimm-Trennung (Demucs) …")
        pip_install(["einops", "tqdm", "pyyaml"])
        if not pip_install(["demucs", "openunmix", "julius"], opts=["--no-deps"]):   # ohne torchaudio (gibt es für 3.14 nicht)
            raise UserError("Demucs ließ sich nicht installieren")
        _user_site_refresh()
    from demucs.states import load_model
    os.makedirs(MODELS, exist_ok=True)
    ck = os.path.join(MODELS, "htdemucs-955717e8.th")
    if not os.path.isfile(ck) or os.path.getsize(ck) < 1000000:
        say("Einmalig: lade das Modell zur Stimm-Trennung (ca. 84 MB) …")
        download(DEMUCS_URL, ck)
    m = load_model(ck)
    m.eval()
    _SEP.append(m)
    return m


def separate_vocals(path, a0, dur, out_wav, say=lambda m, *a: None):
    """Nur die Stimme aus dem Ausschnitt → 16-kHz-Mono-WAV (Hochpass + dynaudnorm wie sonst)."""
    with SEP_LOCK:
        return _separate_vocals(path, a0, dur, out_wav, say)


SEP_LOCK = threading.Lock()


def _separate_vocals(path, a0, dur, out_wav, say=lambda m, *a: None):
    np = lazy_import("numpy", ["numpy"])
    import torch
    m = sep_model(say)
    sr = m.samplerate
    r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.3f" % a0, "-t", "%.3f" % dur, "-i", path, "-f", "f32le", "-ac", "2",
                        "-ar", str(sr), "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    x = torch.from_numpy(np.frombuffer(r.stdout, dtype=np.float32).copy()).view(-1, 2).T
    if x.shape[1] < sr:
        raise RuntimeError("Ausschnitt zu kurz")
    ref = x.mean(0)
    mu, sd = ref.mean(), ref.std() + 1e-8
    from demucs.apply import apply_model
    torch.set_num_threads(max(1, (os.cpu_count() or 4) - 1))
    with torch.no_grad():
        out = apply_model(m, ((x - mu) / sd)[None], shifts=0, split=True, overlap=0.1, progress=False)[0]
    v = (out[m.sources.index("vocals")] * sd + mu).mean(0).clamp(-1, 1).numpy().astype(np.float32)
    p = subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                        "-af", "highpass=f=100,lowpass=f=8000,dynaudnorm", "-ar", "16000", "-c:a", "pcm_s16le", out_wav],
                       input=v.tobytes(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "ignore")[-300:])


def align_words(model, audio, words, length, lang=None):
    """v2.49 – „ich muss beim Text noch sehr viel einstellen“: den FERTIGEN Text (deine Schreibweise, dein Slang) auf den Ton legen. Whisper
    sucht dafür nicht mehr nach Wörtern, sondern nur noch, wann jedes gesagt wird – so bekommt auch ein Wort, das er nie verstanden hätte,
    seine echte Zeit. words = [{w, s, e}] mit ungefähren Zeiten; zurück kommen dieselben Wörter mit neuen Zeiten."""
    from faster_whisper.tokenizer import Tokenizer
    from faster_whisper.audio import pad_or_trim
    out, i, sr = [dict(w) for w in words], 0, 16000
    clean = [re.sub(r"[^\w']+", "", w["w"]) or "a" for w in out]
    while i < len(out):                                   # Whisper hört höchstens 30 s am Stück → an der größten Pause teilen
        j = i + 1
        while j < len(out) and out[j]["e"] - out[i]["s"] < 25:
            j += 1
        if j < len(out):
            lo = i + max(1, (j - i) * 2 // 3)
            j = max(range(lo, j + 1), key=lambda k: words[k]["s"] - words[k - 1]["e"]) if lo < j else j
        a = 0.0 if i == 0 else max(0.0, words[i]["s"] - 0.25)
        b = length + 0.6 if j >= len(out) else min(length + 0.6, words[j]["s"] + 0.35)
        b = min(b, a + 29.5)
        x = audio[int(a * sr):int(b * sr)]
        with ASR_LOCK:
            f = model.feature_extractor(x)
            enc = model.encode(pad_or_trim(f, 3000))
            lg = lang
            if not lg:
                lg = re.sub(r"[<|>]", "", model.model.detect_language(enc)[0][0][0]) if model.model.is_multilingual else "en"
            tk = Tokenizer(model.hf_tokenizer, model.model.is_multilingual, task="transcribe", language=lg)
            toks = [t for w in clean[i:j] for t in tk.encode(" " + w)]
            got = model.find_alignment(tk, [toks], enc, min(f.shape[-1] - 1, 3000), 7)[0]
        # Whisper-Wortgrenzen können anders liegen (R*uch, G's) → über die Buchstaben zuordnen
        q, need = i, len(clean[i])
        first = None
        for g in got:
            t = g["word"].strip()
            if not t or q >= j:
                continue
            first = float(g["start"]) if first is None else first
            need -= len(t)
            if need <= 0:
                out[q]["s"], out[q]["e"] = round(first + a - 0.3, 3), round(float(g["end"]) + a - 0.3, 3)
                out[q]["p"], first = round(float(g["probability"]), 2), None
                q += 1
                need = len(clean[q]) if q < j else 0
        i = j
    t = 0.0
    for w in out:                                         # Reihenfolge sichern, Ränder kappen
        w["s"] = round(max(t, min(max(0.0, w["s"]), length - 0.05)), 3)
        w["e"] = round(min(length, max(w["e"], w["s"] + 0.06)), 3)
        t = w["s"]
    return out


ASR_BIAS = 0.09                                          # Whisper legt jeden Wortanfang etwa so viel zu früh


def onset_fix(words, voice_at=None):
    """v2.52 – „obwohl ich versucht habe, das richtig schön da drauf zu setzen, wo ich rede“: Die Ausrichtung trifft Wort-ENDEN gut (Ø 0,06 s),
    klebt aber jede Pause vorne an das nächste Wort (Ø 0,76 s zu früh nach Pausen; tidy_words kürzte dann auch noch das richtige Ende).
    Deshalb: ist ein Wort viel länger, als du es in diesem Song sonst sprichst, zählt sein Ende zurück. Gezogene Wörter bleiben lang –
    voice_at(a, b) = Stimm-Wahrscheinlichkeit dazwischen. v2.53: Bericht 25.12. – bei „du bist ein“ hielt er 0,7 s Musik für ein gezogenes „du“; an
    den 11 Anfängen, die du selbst gesetzt hast, Ø 0,17 → 0,1 s. Gemessen an 11 Stücken mit bekannten Zeiten: Ø 0,20 → 0,06 s, nach Pausen 0,76 → 0,12 s."""
    ln = [max(1, len(norm_word(w["w"]))) + 2.0 for w in words]
    q = sorted((w["e"] - w["s"]) / n for w, n in zip(words, ln) if w["e"] - w["s"] > 0.07)
    if not q:
        return words
    tempo = max(0.03, min(0.12, q[len(q) // 2]))
    out = []
    for w, n in zip(words, ln):
        u, s = tempo * n, w["s"] + ASR_BIAS
        if w["e"] - w["s"] > 1.4 * u:
            back = w["e"] - 0.85 * u
            p = voice_at(w["s"] + 0.06, back) if voice_at else None
            if p is not None and len(p) >= 3:
                still = [i for i, v in enumerate(p) if v < 0.35]
                if getattr(voice_at, "voll", False):     # v2.53: Musik zählt überall als Stimme → sagt nichts aus
                    back = (s + back) / 2 if w["e"] - w["s"] < 2 * u else back
                elif sum(v > 0.5 for v in p) > 0.7 * len(p):
                    back = (s + back) / 2                # gezogenes Wort oder Pause mit Musik/Ad-lib – die Mitte liegt nie weit daneben
                elif still and still[-1] + 1 < len(p):   # Stimme setzt schon früher wieder ein
                    back = max(s, min(back, w["s"] + 0.06 + (still[-1] + 1) * 0.032))
            s = max(s, back)
        out.append(dict(w, s=round(max(w["s"], min(s, w["e"] - 0.05)), 3), e=round(w["e"] + 0.05, 3)))
    return out


def voice_curve(audio, lead=0.3):
    """Stimm-Wahrscheinlichkeit (Silero, 32-ms-Schritte) als Funktion von–bis in Ausschnitt-Zeit; None, wenn die Musik alles überdeckt."""
    try:
        from faster_whisper.vad import get_vad_model
        import numpy as np
        p = np.asarray(get_vad_model()(np.pad(audio, (0, -len(audio) % 512)))).reshape(-1)
        voll = float((p > 0.5).mean())
        if not 0.04 < voll < 0.93:
            return None

        def kurve(a, b):
            return [float(v) for v in p[max(0, int((a + lead) / 0.032)):max(0, int((b + lead) / 0.032))]]
        kurve.voll = voll > 0.8
        return kurve
    except Exception as e:  # noqa
        logline("Stimm-Kurve: %r" % e)
        return None


def drop_loops(words):
    """v2.52 – Wiederholungs-Schleifen: Whisper schrieb „wie you rapped us all the time“ viermal, zwei davon in 0,2–0,7 s gequetscht
    (Bericht 24.12.). Eine Wiederholung fliegt raus, wenn mindestens die Hälfte ihrer Wörter praktisch gleichzeitig beginnt – das kann
    niemand rappen. Echte Hooks haben echte Zeiten und bleiben. Rückgabe: (Wörter, Bereich der Schleife oder None)."""
    out, i, reg = [], 0, None
    nw = [norm_word(w["w"]) for w in words]
    while i < len(words):
        hit = 0
        for n in range(9, 2, -1):
            if len(out) < n or i + n > len(words):
                continue
            a, b = [norm_word(w["w"]) for w in out[-n:]], nw[i:i + n]
            if a[0] != b[0] or a[-1] != b[-1] or sum(x == y for x, y in zip(a, b)) < (n if n < 5 else n - 1):
                continue
            ge = sum(words[k + 1]["s"] - words[k]["s"] < 0.035 for k in range(i, min(i + n, len(words) - 1)))
            if ge >= 0.5 * n:
                hit = n
                break
        if hit:
            a_, b_ = out[-hit]["s"], words[i + hit - 1]["e"]
            reg = (min(reg[0], a_), max(reg[1], b_)) if reg else (a_, b_)
            i += hit
            continue
        out.append(words[i])
        i += 1
    return out, reg


def align_lines(sid, start, end, lines, lang=None, only_loaded=False):
    """Zeilen aus dem Editor [{t, s, e, w?}] → {lines: je Zeile die Wörter mit neuen Zeiten [[{w, s, e, p}], …], genau: v2.97, vom Timing-Modell}. only_loaded: nur, wenn das Sprachmodell
    schon auf dem Mac liegt (kein Download von selbst). m = Anfang und Ende stehen fest, nur die Wörter darin suchen ihren Platz."""
    path = os.path.join(SONGS, os.path.basename(str(sid or "")))
    if not os.path.isfile(path):
        raise UserError("Song nicht gefunden.")
    name = "large-v3-turbo" if "large-v3-turbo" in WHISPER_MODELS or not WHISPER_MODELS and whisper_wahl() != GROSS else next(iter(WHISPER_MODELS), GROSS)
    if only_loaded and not whisper_da(name) and not wann_da():
        return {"lines": None}
    t0 = time.time()
    length, words, cnt = end - start, [], []
    for l in lines:
        ws = [w for w in str(l.get("t") or "").replace("/", " ").split() if w]
        a, b = float(l.get("s") or 0), float(l.get("e") or 0)
        step = max(0.05, (b - a) / max(1, len(ws)))
        words += [{"w": w, "s": a + k * step, "e": a + (k + 1) * step} for k, w in enumerate(ws)]
        cnt.append(len(ws))
    if not words:
        return {"lines": []}
    audio = asr_audio(path, start, end)
    k = 0
    for l, n in zip(lines, cnt):                          # selbst gesetzte Zeile: ihre Wörter dürfen nur darin liegen
        if l.get("m"):
            for w in words[k:k + n]:
                w["von"], w["bis"] = float(l.get("s") or 0) - 0.1, float(l.get("e") or 0)
        k += n
    genau = wann_woerter(audio, words, length)
    if genau:
        out, k = [], 0
        sh = timing_shift(neu=True)
        fest = [i for i, l in enumerate(lines) for _ in range(cnt[i]) if l.get("m")]
        frei = shift_words(genau, sh, length) if sh else genau
        for i, n in enumerate(cnt):
            g = genau[k:k + n] if lines[i].get("m") else frei[k:k + n]
            if lines[i].get("m") and g and sum(w["p"] for w in g) < 0.2 * n:   # steht nicht auf der Stimme → gleichmäßig nach Wortlänge
                g = zeile_gleich(g, float(lines[i]["s"]), float(lines[i]["e"]))
            out.append([{"w": w["w"], "s": round(w["s"], 3), "e": round(w["e"], 3), "p": w.get("p", 0)} for w in g])
            k += n
        logline("TIMING NEU (genau%s): %d Zeilen, %d Wörter in %.1f s%s – %s" % (", von selbst" if only_loaded else "", len(lines), len(words), time.time() - t0,
                ", %d selbst gesetzt" % len(set(fest)) if fest else "", " ".join("%s@%.2f" % (w["w"], w["s"]) for g in out for w in g)[:900]))
        return {"lines": out, "genau": True}
    if only_loaded and not whisper_da(name):
        return {"lines": None}
    for w in words:
        w.pop("von", None), w.pop("bis", None)
    model = get_whisper(lazy_import("faster_whisper", ["faster-whisper"]), name, lambda *a: None)
    words = onset_fix(align_words(model, audio, words, length, lang), voice_curve(audio))
    sh = timing_shift()
    if sh:
        words = shift_words(words, sh, length)
    k = 0
    for n in cnt:                                         # unsicheres Wort am Zeilenrand, weit weg vom Rest der Zeile → zurück an die Zeile
        g = words[k:k + n]
        for a_, b_ in ((1, 0), (n - 2, n - 1)) if n > 1 else ():
            if words[k + b_].get("p", 1) < 0.2 and abs(g[a_]["s"] - g[b_]["s"]) > 1.2:
                d_ = min(0.35, g[b_]["e"] - g[b_]["s"])
                g[b_]["s"] = g[a_]["s"] - d_ if b_ == 0 else g[a_]["e"]
                g[b_]["e"] = g[b_]["s"] + d_
        k += n
    out, k = [], 0
    for n in cnt:
        out.append([{"w": w["w"], "s": round(w["s"], 3), "e": round(w["e"], 3), "p": w.get("p", 0)} for w in words[k:k + n]])
        k += n
    # v2.53: selbst gesetzte Zeile, aber der Ton legt die Wörter woanders hin → nur innerhalb der Zeile suchen
    nah = [i for i, (l, g) in enumerate(zip(lines, out)) if l.get("m") and g
           and (g[0]["s"] < float(l.get("s") or 0) - 0.3 or g[-1]["s"] > float(l.get("e") or 0) - 0.02
                or sum(w.get("p", 0) for w in g) < 0.15 * len(g) or g[-1]["s"] - g[0]["s"] < 0.05 * (len(g) - 1))]
    if nah:
        got = align_inside(model, audio, [(out[i], float(lines[i]["s"]), float(lines[i]["e"])) for i in nah], lang)
        for i, g in zip(nah, got):
            out[i] = g
    logline("TIMING NEU%s: %d Zeilen, %d Wörter in %.1f s – %s" % (" (von selbst%s)" % (", %d Zeilen in sich" % len(nah) if nah else "") if only_loaded else "", len(lines), len(words), time.time() - t0,
            " ".join("%s@%.2f" % (w["w"], w["s"]) for g in out for w in g)[:900]))
    return {"lines": out}


def whisper_ort(name):
    """Ordner des Sprachmodells, wenn es schon auf dem Mac liegt. Direkt von dort laden – sonst fragt es jedes Mal erst im Netz nach."""
    try:
        from faster_whisper.utils import download_model
        p = download_model(name, local_files_only=True)
        return p if os.path.isfile(os.path.join(p, "model.bin")) else None
    except Exception:
        return None


def whisper_da(name):
    return name in WHISPER_MODELS or bool(whisper_ort(name))


def zeile_gleich(words, s, e):
    """Wörter gleichmäßig nach ihrer Länge über die Zeile verteilt."""
    ln = [len(w["w"]) + 2.0 for w in words]
    t, k, out = s, (e - s) / max(1.0, sum(ln)), []
    for w, n in zip(words, ln):
        out.append({"w": w["w"], "s": round(t, 3), "e": round(t + n * k, 3), "p": max(0.2, w.get("p", 0))})
        t += n * k
    return out


def align_inside(model, audio, items, lang=None):
    """Wörter nur innerhalb ihrer Zeile suchen (Zeilen, die du selbst gesetzt hast): items = [(Wörter, von, bis)]. Die Stücke werden mit Pausen
    dazwischen hintereinander gelegt → ein einziger Durchgang statt einer je Zeile. Unsicher → gleichmäßig nach Wortlänge verteilt."""
    import numpy as np
    sr, gap, x, res, todo = 16000, 0.5, 0.0, [], []
    for words, s, e in items:
        ln = [len(w["w"]) + 2.0 for w in words]
        t, k, even = s, (e - s) / sum(ln), []
        for w, n in zip(words, ln):
            even.append({"w": w["w"], "s": round(t, 3), "e": round(t + n * k, 3), "p": w.get("p", 0)})
            t += n * k
        a, b = max(-0.3, s - 0.1), e + 0.1                # audio beginnt 0,3 s vor dem Ausschnitt
        todo.append((even, s, e, x - a, audio[int((a + 0.3) * sr):int((b + 0.3) * sr)]))
        x += b - a + gap
        res.append(even)
    try:
        lead, pause = np.zeros(int(0.3 * sr), dtype=np.float32), np.zeros(int(gap * sr), dtype=np.float32)
        sub = np.concatenate([lead] + [y for q in todo for y in (q[4].astype(np.float32), pause)])
        words = [dict(w, s=w["s"] + d, e=w["e"] + d) for even, s, e, d, _ in todo for w in even]
        got, k = onset_fix(align_words(model, sub, words, x, lang)), 0
        for i, (even, s, e, d, _) in enumerate(todo):
            g = [dict(w, s=w["s"] - d, e=w["e"] - d) for w in got[k:k + len(even)]]
            k += len(even)
            st = [w["s"] for w in g]
            if sum(w.get("p", 0) for w in g) / len(g) < 0.15 or any(not s - 0.2 <= y <= e - 0.03 for y in st) \
                    or len(st) > 1 and st[-1] - st[0] < 0.06 * (len(st) - 1):
                continue
            res[i] = [{"w": w["w"], "s": round(max(s, w["s"]), 3), "e": round(min(e, w["e"]), 3), "p": w.get("p", 0)} for w in g]
    except Exception as q:  # noqa
        logline("Zeilen in sich legen: %r" % q)
    return [[dict(w, p=max(0.2, w.get("p", 0))) for w in g] for g in res]


def transcribe(job):
    o = job.opts
    song = o.get("song") or {}
    path = os.path.join(SONGS, os.path.basename(str(song.get("id") or "")))
    if not os.path.isfile(path):
        raise UserError("Erst einen Song laden und den Ausschnitt wählen.")
    start, end = float(song.get("start") or 0), float(song.get("end") or 0)
    if end - start < 1:
        raise UserError("Der Ausschnitt ist zu kurz.")
    fw = lazy_import("faster_whisper", ["faster-whisper"], job,
                     "Einmalig: installiere die Spracherkennung (faster-whisper) … das dauert 1–3 Minuten.")
    quality = o.get("quality") or "best"
    name = whisper_wahl() if quality == "best" else "small"
    if o.get("frueh") and not whisper_da(name):          # v2.56: von selbst nie etwas herunterladen
        raise UserError("kein Modell")
    job.say("Schneide den Ausschnitt für die Erkennung …", 10)
    spur = stimme_info(os.path.basename(path))
    use_sep = sep_wanted() and not spur
    if spur:
        job.say("Höre nur auf deine Gesangsspur", 12)
    audio = asr_audio(path, start, end, use_sep, job.say)
    model = get_whisper(fw, name, job.say)
    job.say("Höre zu und schreibe mit …", 45)
    lyrics = (o.get("lyrics") or "").strip()
    lang = o.get("lang") or None
    prompt = lyrics[-600:]
    if not lyrics:
        # Song-Gedächtnis: deine Zeilen rund um den Ausschnitt als Schreibweise-Vorlage (Namen, Slang, Englisch)
        key, mem = lyrics_load(song.get("id"))
        near = [l["t"].replace("/", " ") for l in sorted(mem["lines"], key=lambda l: l["s"])
                if l["e"] > start - 40 and l["s"] < end + 40]
        prompt = " ".join(near)[-600:]
        if near:
            job.say("Nehme %d bekannte Zeilen aus dem Song-Gedächtnis als Vorlage" % len(near), 46)
        else:                                            # v2.24: neuer Song → deine Schreibweise aus anderen Songs
            prompt = style_prompt(key)
    kw = {}
    try:
        lex = lyric_lexicon()
        import inspect
        if lex and "hotwords" in inspect.signature(model.transcribe).parameters:
            kw["hotwords"] = " ".join(lex)
            job.say("Dein Wortschatz als Hilfe: %d Wörter (z. B. %s)" % (len(lex), ", ".join(lex[:5])), 47)
    except Exception as e:
        logline("Wortschatz: %r" % e)
    ruhe = {"vad_filter": True, "vad_parameters": {"min_silence_duration_ms": 400, "speech_pad_ms": 200}} if spur else {}
    kw.update(ruhe)                                      # reine Stimme: Stille überspringen, sonst erfindet er dort minutenlang Text
    words, info = asr_words(model, audio, lang, prompt, kw, end - start)
    voice = vocal_regions(audio)
    # v2.49: die Hilfen (Wortschatz, Vorlage) können Whisper ganz verstummen lassen (gemessen: 0 statt 41 Wörter) → dann ohne nochmal
    sung = sum(v[1] - v[0] for v in voice) if voice else (end - start) * 0.5
    if (len(kw) > len(ruhe) or prompt) and len(words) < 0.7 * sung:
        job.say("Kaum etwas verstanden – versuche es ohne Vorlage nochmal …", 60)
        w2, i2 = asr_words(model, audio, lang, lyrics[:600] if lyrics else None, ruhe, end - start)
        if len(w2) <= len(words) and lyrics:
            w2, i2 = asr_words(model, audio, lang, None, ruhe, end - start)
        if len(w2) > len(words):
            words, info = w2, i2
    n0 = len(words)
    words, loop = drop_loops(words)
    if loop:                                             # v2.52: Whisper hat sich verhakt → die Stelle ohne Vorlage nochmal hören
        logline("ERKENNUNG: Schleife %.1f–%.1f s, %d erfundene Wörter raus" % (loop[0], loop[1], n0 - len(words)))
        try:
            import inspect
            kw2 = dict(ruhe, **({"no_repeat_ngram_size": 4} if "no_repeat_ngram_size" in inspect.signature(model.transcribe).parameters else {}))
            w2, l2 = drop_loops(asr_words(model, audio, lang, None, kw2, end - start)[0])
            in_ = lambda w: loop[0] - 0.05 <= (w["s"] + w["e"]) / 2 <= loop[1] + 0.05
            neu, alt = [w for w in w2 if in_(w)], [w for w in words if in_(w)]
            mp = lambda ws: sum(w.get("p", 0) for w in ws) / max(1, len(ws))
            if l2 is None and len(neu) >= 3 and mp(neu) > mp(alt):
                words = sorted([w for w in words if not in_(w)] + neu, key=lambda w: w["s"])
                job.say("Eine verhakte Stelle nochmal gehört", 80)
        except Exception as e:  # noqa
            logline("Zweiter Versuch ging nicht: %r" % e)
    if voice:
        job.say("Stimme erkannt in %d Abschnitten – Text steht nur, solange gesungen wird" % len(voice))
    if lyrics:
        n0 = len(words)
        words = align_lyrics(tidy_words(gate_words(words, voice) if voice else words), lyrics)
        job.say("Mit deinem Songtext abgeglichen (%d → %d Wörter)" % (n0, len(words)))
    genau = None
    try:                                                  # v2.49/v2.52: echte Zeit je Wort, Pausen gehören nicht zum nächsten Wort
        if words:
            p_ = [w.get("p") for w in words]
            genau = wann_woerter(audio, words, end - start)
            words = genau or onset_fix(align_words(model, audio, words, end - start, getattr(info, "language", None)), voice_curve(audio))
            for w, p in zip(words, p_):
                if p is not None:
                    w["p"] = p
    except Exception as e:  # noqa
        logline("Ausrichten ging nicht: %r" % e)
        words = tidy_words(gate_words(words, voice) if voice else words)
    sh = timing_shift(learn_now=True, neu=bool(genau))
    if sh and words:                                     # v2.22: aus deinen Zeitleisten-Korrekturen gelernt
        words = shift_words(words, sh, end - start)
        job.say("Timing nach deinen Korrekturen: Zeilen %+.2f s%s" % (sh["start"], (", Zeilenende +%.2f s" % sh["tail"]) if sh["tail"] > 0.04 else ""))
    t_ = load_json(CFG, {}).get("sep_test") or {}
    if t_.get("words") and not spur:                                  # v2.34: die gemessene Zahl zeigen statt „lernt“ zu behaupten
        mt_ = load_json(CFG, {}).get("modell_test") or {}
        w_ = mt_["wer_on"] if name == GROSS and mt_.get("wer_on") is not None else t_["wer_on"] if use_sep else t_["wer_off"]
        job.say("Gemessen an deinen Korrekturen: ca. %d %% der Wörter musst du noch ändern%s"
                % (round(100 * w_), " (mit Stimm-Trennung, ohne wären es %d %%)" % round(100 * t_["wer_off"]) if use_sep else ""))
    job.say("%d Wörter erkannt (Sprache: %s)" % (len(words), getattr(info, "language", "?")), 100)
    logline("TEXT ERKANNT: " + " ".join("%s@%.2f-%.2f" % (w["w"], w["s"], w["e"]) for w in words)[:1500])
    job.result = {"words": words, "lang": getattr(info, "language", ""), "voice": voice or [], "genau": bool(genau)}


# v2.22 – Bericht 10.12. 21:58: „die Texterkennung trifft nicht richtig, wann ich das sage“. Im Log: fast jede von Hand
# verschobene Zeile kam 0,5–0,9 s ZU FRÜH (Whisper legt Wortanfänge bei Gesang über Musik gern vor), Zeilenenden zu kurz.
# Lernen aus deinen Korrekturen: je Zeile (Sitzung + Text) erster → letzter Stand, Median über alle; ab 6 Zeilen angewendet.
_TL_RE = re.compile(r"^(.*?)\s+(-?[\d.]+)–(-?[\d.]+) → (-?[\d.]+)–(-?[\d.]+)\s*$")


def timing_shift(learn_now=False, neu=False):
    """Was du nach der Erkennung noch verschiebst → Vorlauf für die nächste. v2.52: neu ab dem Stand, seit dem die Anfänge selbst stimmen
    (ASR_BIAS); vorher wurden alte Korrekturen aus der Zeit der zu frühen Wörter immer wieder mitgezählt, und die gemeinsame Grenze zweier
    Zeilen („Zeitleiste Grenze“ – so schiebst du fast immer) gar nicht. Jede neue Erkennung (learn_now) nimmt die halbe übrige Abweichung dazu.
    neu (v2.97): Zeiten aus dem Timing-Modell – die haben ihren eigenen, zuerst leeren Vorlauf."""
    fach = "tshift3" if neu else "tshift2"
    c = load_json(CFG, {})
    t = c.get(fach)
    now = time.strftime("%Y-%m-%d %H:%M:%S")          # gleiches Format wie die Zeit im Lern-Log → als Text vergleichbar
    if not t and neu:
        t = {"start": 0.0, "tail": (c.get("tshift2") or {}).get("tail", 0), "ab": now, "n": 0}
        c[fach] = t
        save_json(CFG, c)
    elif not t:
        old = timing_shift_alt() or {"start": 0, "tail": 0}
        t = {"start": round(max(0.0, old["start"] - ASR_BIAS), 3), "tail": old["tail"], "ab": now, "n": 0}
        c[fach] = t
        save_json(CFG, c)
    elif learn_now:
        first, last = {}, {}
        for e in read_events(20000):
            el = str(e.get("el") or "")
            if e.get("type") != "ui" or e.get("k") != "set" or not el.startswith("Zeitleiste") or str(e.get("t") or "") <= t["ab"]:
                continue
            m = _TL_RE.match(str(e.get("v") or ""))
            if not m or el.endswith("Ende"):
                continue
            g = 1 if el.endswith("Grenze") else 0       # Grenze = Anfang der nächsten Zeile
            key = (e.get("sid"), m.group(1).strip(), g)
            first.setdefault(key, float(m.group(2 + g)))
            last[key] = float(m.group(4 + g))
        d = sorted(last[k] - first[k] for k in first if abs(last[k] - first[k]) < 1.0)
        if len(d) >= 6:
            t = dict(t, start=round(max(-0.2, min(0.3, t["start"] + 0.5 * d[len(d) // 2])), 3), ab=now, n=t.get("n", 0) + len(d))
            c[fach] = t
            save_json(CFG, c)
            logline("TIMING GELERNT: %d Korrekturen, Mitte %+.2f s → Vorlauf %+.2f s" % (len(d), d[len(d) // 2], t["start"]))
    return None if abs(t["start"]) < 0.02 and t["tail"] < 0.05 else {"start": t["start"], "tail": t["tail"], "n": t.get("n", 0)}


def timing_shift_alt(min_lines=6):
    first, last = {}, {}
    for e in read_events(80000):
        el = str(e.get("el") or "")
        if e.get("type") != "ui" or e.get("k") != "set" or not el.startswith("Zeitleiste"):
            continue
        m = _TL_RE.match(str(e.get("v") or ""))
        if not m:
            continue
        key = (e.get("sid"), m.group(1).strip())
        a, b, c, d = (float(m.group(i)) for i in range(2, 6))
        first.setdefault(key, (a, b))
        last[key] = (c, d)
    ds, de = [], []
    for k, (a, b) in first.items():
        c, d = last[k]
        if 0.03 < abs(c - a) < 2.0:
            ds.append(c - a)
        if 0.03 < abs(d - b) < 2.5:
            de.append(d - b)
    if len(ds) < min_lines:
        return None
    med = lambda v: sorted(v)[len(v) // 2]
    st = max(-0.3, min(0.8, med(ds)))
    tail = max(0.0, min(0.6, (med(de) if len(de) >= min_lines else st) - st))
    if abs(st) < 0.05 and tail < 0.05:
        return None
    return {"start": round(st, 2), "tail": round(tail, 2), "n": len(ds)}


def shift_words(words, sh, dur):
    """Alle Wörter um sh.start verschieben; das letzte Wort jeder Phrase (danach ≥ 0,3 s Pause) um sh.tail länger."""
    out = [dict(w, s=round(max(0.0, w["s"] + sh["start"]), 3), e=round(max(0.05, w["e"] + sh["start"]), 3)) for w in words]
    for i, w in enumerate(out):
        nxt = out[i + 1]["s"] if i + 1 < len(out) else dur
        if nxt - w["e"] >= 0.3:
            w["e"] = round(min(nxt - 0.05, w["e"] + sh["tail"]), 3)
        w["e"] = round(min(w["e"], dur), 3)
        if w["e"] <= w["s"]:
            w["e"] = round(w["s"] + 0.08, 3)
    return out


def vocal_regions(audio, sr=16000, offset=0.3):
    """Wo wird wirklich gesungen/gerappt? Silero-VAD (kommt mit faster-whisper) auf der vorgefilterten Stimme.
    Rückgabe: [[start, ende], …] in Sekunden relativ zum Ausschnitt – oder None, wenn das Ergebnis unbrauchbar ist
    (fast alles oder fast nichts „Stimme“ → bei lauter Musik passiert das, dann lieber nichts beschneiden)."""
    try:
        from faster_whisper.vad import get_speech_timestamps, VadOptions
        ts = get_speech_timestamps(audio, VadOptions(threshold=0.5, min_speech_duration_ms=120,
                                                     min_silence_duration_ms=200, speech_pad_ms=60), sampling_rate=sr)
    except Exception as e:
        logline("Stimm-Erkennung (VAD) nicht verfügbar: %r" % e)
        return None
    total = len(audio) / float(sr)
    reg = [[round(t["start"] / float(sr) - offset, 3), round(t["end"] / float(sr) - offset, 3)] for t in ts]
    reg = [[max(0.0, a), b] for a, b in reg if b > 0]
    cover = sum(b - a for a, b in reg) / max(0.1, total)
    if not reg or cover > 0.93 or cover < 0.04:
        return None
    return reg


def gate_words(words, reg):
    """Wörter auf die Stimm-Bereiche begrenzen: Text steht nur, solange wirklich gesungen wird.
    Ein Wort, das in eine Pause hineinragt, wird gekürzt; eins knapp daneben in den nächsten Bereich geschoben."""
    if not reg:
        return words
    out = []
    for w in words:
        s, e = w["s"], w["e"]
        hit = [r for r in reg if r[0] < e and r[1] > s]
        if hit:
            s2, e2 = max(s, hit[0][0] - 0.04), min(e, hit[-1][1] + 0.08)
        else:
            r = min(reg, key=lambda r: min(abs(r[0] - e), abs(r[1] - s)))
            gap = r[0] - e if r[0] >= e else s - r[1]
            if gap > 0.5:
                out.append(w)
                continue
            ln = min(e - s, r[1] - r[0])
            s2 = r[0] if r[0] >= e else max(r[0], r[1] - ln)
            e2 = s2 + ln
        if e2 - s2 < 0.12:
            e2 = s2 + 0.12
        out.append(dict(w, s=round(s2, 3), e=round(e2, 3)))
    return out


def run_transcribe(job):
    try:
        transcribe(job)
        if job.cancel:
            raise JobCancel()
        job.state = "done"
        job.progress = 100
    except JobCancel:
        job.state = "cancelled"
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Spracherkennung fehlgeschlagen: %s" % e
    logline("ERKENNUNG: " + (job.error or "ok"))
