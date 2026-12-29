# v2.97 – „was ich sage, muss erlernt werden, aber das Timing, wann ich welche Wörter sage – das muss doch machbar sein“: Whisper weiß, WAS gesagt
# wird, legt die Wörter aber nur grob auf den Ton (nachgemessen an drei Songs: jedes achte Wort > 0,1 s daneben, einzelne über 2 s). Deshalb sucht ein
# zweites Modell nur noch das WANN: wav2vec2 hört alle 20 ms, welcher Buchstabe gerade klingt, und der Text wird Buchstabe für Buchstabe darauf gelegt
# (CTC-Ausrichtung). Läuft über onnxruntime (kommt mit faster-whisper), braucht kein PyTorch. Fehlt es, bleibt alles beim Weg über Whisper.
WANN_URL = "https://huggingface.co/XDcobra/wav2vec2-large-xlsr-53-german-ONNX/resolve/1de8b499976baa5439b5c106cbd163d649dbe3fa/onnx/model_int8.onnx"
WANN_SHA = "a74afc1e10c281c2a9689c6202bf2929edffba9ebb98b45b36be98202c4e0605"
WANN_GROSS = 355013126                                   # Bytes; Apache-2.0
WANN_ABC = dict({c: i + 7 for i, c in enumerate("abcdefghijklmnopqrstuvwxyz")}, **{"'": 5, "ä": 33, "ö": 36, "ü": 37, "í": 34, "ó": 35})
WANN = {"state": "", "pct": 0}
WANN_SICHER = 0.38                                       # darunter passt der Text nicht zu dem, was zu hören ist
_WANN_SES, _WANN_LOCK, _WANN_LAD = [], threading.Lock(), threading.Lock()


def wann_pfad():
    return os.path.join(MODELS, "wann-de-int8.onnx")


def wann_an():
    """Darf das genaue Timing benutzt werden? (Einstellungen → „Text-Timing“)"""
    return load_json(CFG, {}).get("timing") != "alt"


def wann_da():
    try:
        return wann_an() and os.path.getsize(wann_pfad()) == WANN_GROSS
    except OSError:
        return False


def wann_laden():
    """Modell einmalig holen (355 MB). Geht es schief, bleibt der alte Weg, der nächste Start versucht es wieder."""
    if not _WANN_LAD.acquire(blocking=False):
        return
    ziel = wann_pfad() + ".part"
    try:
        if not wann_an() or wann_da():
            return
        import hashlib
        WANN.update(state="laedt", pct=0)
        os.makedirs(MODELS, exist_ok=True)
        h, n = hashlib.sha256(), 0
        req = urllib.request.Request(WANN_URL, headers={"User-Agent": user_agent()})
        with urllib.request.urlopen(req, timeout=60, context=SSLCTX) as r, open(ziel, "wb") as f:
            while True:
                b = r.read(1 << 20)
                if not b:
                    break
                f.write(b)
                h.update(b)
                n += len(b)
                WANN["pct"] = min(99, int(100 * n / WANN_GROSS))
                if not wann_an():                        # inzwischen abgeschaltet
                    raise UserError("abgeschaltet")
        if h.hexdigest() != WANN_SHA:
            raise UserError("Datei unvollständig (%d MB)" % (n >> 20))
        os.replace(ziel, wann_pfad())
        WANN.update(state="da", pct=100)
        logline("TIMING-MODELL geladen")
    except Exception as e:  # noqa
        WANN.update(state="fehler", pct=0)
        logline("TIMING-MODELL nicht geladen (%s) – Timing läuft wie bisher" % str(e)[:200])
        try:
            os.remove(ziel)
        except OSError:
            pass
    finally:
        _WANN_LAD.release()


def wann_start():
    """Im Hintergrund holen – nur bei dem, der die Spracherkennung schon benutzt (Whisper liegt auf dem Mac)."""
    if wann_an() and not wann_da() and any(whisper_da(n) for n in ("large-v3-turbo", GROSS, "medium", "small")):
        threading.Thread(target=wann_laden, daemon=True).start()


def zahl_wort(n):
    """Zahlen so, wie man sie sagt: 300 → dreihundert (für die Buchstaben-Suche)."""
    ein = "null ein zwei drei vier fünf sechs sieben acht neun zehn elf zwölf dreizehn vierzehn fünfzehn sechzehn siebzehn achtzehn neunzehn".split()
    if n < 20:
        return "eins" if n == 1 else ein[n]
    if n < 100:
        z = "zwanzig dreißig vierzig fünfzig sechzig siebzig achtzig neunzig".split()[n // 10 - 2]
        return (ein[n % 10] + "und" if n % 10 else "") + z
    if n < 1000:
        return ein[n // 100] + "hundert" + (zahl_wort(n % 100) if n % 100 else "")
    if n < 1000000:
        t = n // 1000
        return ("ein" if t == 1 else zahl_wort(t)) + "tausend" + (zahl_wort(n % 1000) if n % 1000 else "")
    return ""


def wann_buchstaben(w):
    """Buchstaben eines Worts, wie das Modell sie kennt. Leer = kein Laut (reine Zeichen)."""
    w = re.sub(r"\d{1,6}", lambda m: zahl_wort(int(m.group())), w.lower().replace("’", "'"))
    w = w.replace("ß", "ss").replace("&", "und")
    out = []
    for c in w:
        if c not in WANN_ABC:                            # é → e, ñ → n …
            import unicodedata
            c = unicodedata.normalize("NFD", c)[0]
        if c in WANN_ABC:
            out.append(WANN_ABC[c])
    return out if any(i != 5 for i in out) else []


def wann_hoeren(audio):
    """Ton (16 kHz) → je 20 ms die Log-Wahrscheinlichkeit jedes Buchstabens. Lange Stellen in Stücken mit Überlappung."""
    import numpy as np
    with _WANN_LOCK:
        if not _WANN_SES:
            ort = lazy_import("onnxruntime", ["onnxruntime"])
            _WANN_SES.append(ort.InferenceSession(wann_pfad(), providers=["CPUExecutionProvider"]))
        ses, teile, n, rand, i = _WANN_SES[0], [], 25 * 50, 50, 0
        soll = max(1, len(audio) // 320)
        while i < soll:                                  # Zählung in 20-ms-Schritten (320 Werte)
            j = min(soll, i + n)
            if soll - j < 100:
                j = soll
            a, b = max(0, i - rand), min(soll, j + rand)
            x = np.asarray(audio[a * 320:b * 320 + 80], np.float32)
            x = np.pad(x, (0, max(0, 800 - len(x))))
            e = ses.run(None, {ses.get_inputs()[0].name: ((x - x.mean()) / (x.std() + 1e-7))[None]})[0][0]
            e = e - e.max(1, keepdims=True)
            e = e - np.log(np.exp(e).sum(1, keepdims=True))
            if len(e) < b - a:                           # das Modell lässt am Ende ein Bild weg
                e = np.concatenate([e, np.repeat(e[-1:], b - a - len(e), 0)])
            teile.append(e[i - a:j - a])
            i = j
    return np.concatenate(teile)


def wann_legen(e, words, lead=0.3):
    """Wörter [{w, s, e, von?, bis?}] der Reihe nach auf die Buchstaben-Kurve e legen (Viterbi). Zwischen zwei Wörtern darf Beliebiges klingen
    (Ad-libs, was nicht im Text steht). s/e = ungefähre Lage: zieht nur leicht, damit bei einer Hook die richtige Wiederholung gewinnt.
    von/bis = Wort muss dort liegen (selbst gesetzte Zeile). Zurück: dieselben Wörter mit s, e, p – oder None, wenn der Platz nicht reicht."""
    import numpy as np
    T, tok, own = len(e), [], []
    for i, w in enumerate(words):
        for c in wann_buchstaben(w["w"]) or [-1]:        # -1 = irgendein Laut
            tok.append(c)
            own.append(i)
    if not tok or T < len(tok) + 2:
        return None
    ee = np.concatenate([e, np.maximum(e[:, 5:].max(1), -9)[:, None] - 0.7], 1)
    S = 2 * len(tok) + 1
    st = np.zeros(S, int)
    st[1::2] = tok
    em, frei = ee[:, st], e[:, 1:].max(1) - 1.0
    for k in range(0, S, 2):
        if k == 0 or k == S - 1 or own[k // 2] != own[k // 2 - 1]:
            em[:, k] = np.maximum(em[:, k], frei)
    t = np.arange(T) * 0.02 - lead
    own_ = np.array(own)
    for i, w in enumerate(words):
        a, b = w["s"] - 1.0, w["e"] + 1.0
        m = np.minimum(2.0, 0.4 * np.maximum(0, np.maximum(a - t, t - b)))
        if w.get("von") is not None:
            m = m + 60.0 * ((t < w["von"]) | (t > w["bis"]))
        em[:, 2 * np.where(own_ == i)[0] + 1] -= m[:, None]
    D = np.full(S, -1e9)
    D[0], D[1] = em[0, 0], em[0, 1]
    B = np.zeros((T, S), np.int8)
    skip = np.zeros(S, bool)
    skip[3::2] = st[3::2] != st[1:-2:2]
    for q in range(1, T):
        b_ = np.concatenate([[-1e9], D[:-1]])
        c_ = np.where(skip, np.concatenate([[-1e9, -1e9], D[:-2]]), -1e9)
        j = np.where(b_ > D, 1, 0)
        D = np.maximum(D, b_)
        j = np.where(c_ > D, 2, j)
        D = np.maximum(D, c_) + em[q]
        B[q] = j
    k, pfad = (S - 1 if D[S - 1] > D[S - 2] else S - 2), np.zeros(T, int)
    for q in range(T - 1, -1, -1):
        pfad[q] = k
        k -= int(B[q, k])
    out = []
    for i, w in enumerate(words):
        f = np.where((pfad % 2 == 1) & (own_[np.minimum(pfad // 2, len(own) - 1)] == i))[0]
        if not len(f):
            return None
        o = {k_: v for k_, v in w.items() if k_ not in ("von", "bis")}
        p = float(np.exp(ee[f, st[pfad[f]]]).mean())
        out.append(dict(o, s=float(f[0] * 0.02 - lead), e=float((f[-1] + 1) * 0.02 - lead), p=round(p, 2)))
    return out


def wann_woerter(audio, words, length):
    """Die genauen Zeiten: Wörter mit ungefähren Zeiten → mit echten. None = Modell fehlt oder Text passt nicht → Aufrufer nimmt den alten Weg."""
    if not words or not wann_da():
        return None
    try:
        alt = [w["e"] for w in words]
        got = wann_legen(wann_hoeren(audio), words)
    except Exception as e:  # noqa
        logline("TIMING-MODELL ging nicht: %r" % e)
        return None
    if not got or sum(w["p"] for w in got) / len(got) < WANN_SICHER:
        logline("TIMING-MODELL: Text und Ton passen nicht zusammen – alter Weg")
        return None
    for i, w in enumerate(got):
        nx = got[i + 1]["s"] if i + 1 < len(got) else length
        # Buchstaben klingen nach (gezogenes Wort): Whisper kennt das Ende besser, aber nie bis ins nächste Wort
        w["e"] = min(max(w["e"] + 0.06, min(alt[i], w["e"] + 0.5)), nx)
        w["s"] = round(max(0.0, min(w["s"], length - 0.06)), 3)
        w["e"] = round(max(w["s"] + 0.05, min(w["e"], length)), 3)
    return got
