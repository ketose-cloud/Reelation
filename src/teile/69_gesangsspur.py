# ---------------------------------------------------------------- Gesangsspur (v2.56)
# Rap über Beat ist für jede Spracherkennung das Schwerste. Hast du die Spur nur mit deiner Stimme (aus dem Studio-Projekt), hören Erkennung und
# Timing nur noch darauf. Sie muss nicht gleich lang sein: der Versatz zum Song wird gemessen und Stück für Stück geprüft.


def stimme_pfad(sid):
    return os.path.join(SONGS, os.path.basename(str(sid)) + ".stimme.wav")


def stimme_info(sid):
    m = load_json(os.path.join(SONGS, os.path.basename(str(sid)) + ".json"), {})
    st = m.get("stimme")
    return st if st and os.path.isfile(stimme_pfad(sid)) else None


def stimme_versatz(ve, se):
    """Songzeit = Spurzeit + Versatz (s). ve/se = Einsatz-Kurven (100/s) von Spur und Song. Gibt (Versatz, Anteil der Stücke, die passen)."""
    np = lazy_import("numpy", ["numpy"])
    if len(ve) < 400 or len(se) < 400:
        return None, 0.0
    n = 1 << int(np.ceil(np.log2(len(se) + len(ve))))
    c = np.fft.irfft(np.fft.rfft(se, n) * np.conj(np.fft.rfft(ve, n)), n)
    lag = np.concatenate([c[-(len(ve) - 200):], c[:len(se) - 200]])            # beide Richtungen: Spur beginnt vor oder nach dem Song
    kand = []
    for _ in range(4):                                   # Refrains wiederholen sich → mehrere Stellen prüfen, die stückweise beste gewinnt
        i = int(np.argmax(lag))
        kand.append(i - (len(ve) - 200))
        lag[max(0, i - 50):i + 51] = -1e9
    best = (None, 0.0)
    for k in kand:
        ok = all_ = 0
        for a in range(0, len(ve) - 799, 400):
            v = ve[a:a + 800]
            if v.max() < 1.5:                            # keine Stimme
                continue
            if a + k - 30 < 0 or a + k + 830 > len(se):  # Stimme außerhalb des Songs: zählt als daneben, am Rand (halbes Stück) gar nicht
                all_ += a + k + 400 < 0 or a + k + 400 > len(se)
                continue
            r = [float(np.dot(v, se[a + k + d:a + k + d + 800])) for d in range(-30, 31)]
            all_ += 1
            ok += abs(int(np.argmax(r)) - 30) <= 4
        q = ok / all_ if all_ else 0.0
        if q > best[1]:
            best = (k / 100.0, q)
    return best


def stimme_setzen(sid, src, name):
    sp = os.path.join(SONGS, os.path.basename(sid))
    if not os.path.isfile(sp):
        raise UserError("Erst den Song laden.")
    off, q = stimme_versatz(audio_env(src), audio_env(sp))
    logline("GESANGSSPUR %s → %s: Versatz %s s, %d %% der Stücke passen" % (name, sid, off, round(100 * q)))
    if off is None or q < 0.6:
        raise UserError("Die Spur passt nicht zum Song – anderes Tempo oder andere Version?")
    ziel = stimme_pfad(sid)
    run_ff(["-i", src, "-vn", "-ac", "1", "-ar", "16000", "-c:a", "pcm_s16le", ziel + ".neu.wav"])
    os.replace(ziel + ".neu.wav", ziel)
    mp = os.path.join(SONGS, os.path.basename(sid) + ".json")
    m = load_json(mp, {})
    m["stimme"] = {"off": round(off, 3), "name": name, "passt": round(q, 2)}
    save_json(mp, m)
    return m["stimme"]


def stimme_weg(sid):
    mp = os.path.join(SONGS, os.path.basename(str(sid)) + ".json")
    m = load_json(mp, {})
    if m.pop("stimme", None):
        save_json(mp, m)
    if os.path.isfile(stimme_pfad(sid)):
        os.remove(stimme_pfad(sid))
