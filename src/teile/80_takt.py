# ---------------------------------------------------------------- Takt: KI-Beaterkennung (Beat This!)
# Beat This! (CPJKU, ISMIR 2024, MIT-Lizenz) findet Schläge und Taktanfänge direkt im Song.
# Es braucht PyTorch (nur Mac mit Apple-Chip, macOS 14+). torchaudio gibt es für Python 3.14 auf dem
# Mac nicht – Beat This! braucht davon nur das Mel-Spektrogramm, das hier 1:1 nachgebaut ist
# (gegen das Original geprüft: identische Werte).
MODELS = os.path.join(HOME, "models")
BEAT_CKPT = "final0"
BEATS = {}                 # Song-ID → {"state": running|done|error|unavailable, "msg": …}
_BEAT_LOCK = threading.Lock()
_BEAT_MODEL = []


def _torchaudio_shim(torch):
    """Ersatz für das einzige Stück torchaudio, das Beat This! braucht (MelSpectrogram)."""
    def hz2mel(f):
        f_sp, min_log_hz = 200.0 / 3, 1000.0
        m = f / f_sp
        if f >= min_log_hz:
            m = min_log_hz / f_sp + math.log(f / min_log_hz) / (math.log(6.4) / 27.0)
        return m

    def mel2hz(m):
        f_sp, min_log_hz = 200.0 / 3, 1000.0
        min_log_mel, logstep = min_log_hz / f_sp, math.log(6.4) / 27.0
        f = f_sp * m
        log_t = m >= min_log_mel
        f[log_t] = min_log_hz * torch.exp(logstep * (m[log_t] - min_log_mel))
        return f

    class MelSpectrogram(torch.nn.Module):
        def __init__(self, sample_rate=16000, n_fft=400, hop_length=None, f_min=0.0, f_max=None, n_mels=128,
                     mel_scale="htk", normalized=False, power=2.0, **_):
            super().__init__()
            if mel_scale != "slaney":
                raise ValueError("Ersatz kann nur mel_scale='slaney'")
            self.n_fft, self.hop, self.power, self.norm = n_fft, hop_length or n_fft // 2, power, normalized
            self.register_buffer("window", torch.hann_window(n_fft))
            all_f = torch.linspace(0, sample_rate // 2, n_fft // 2 + 1)
            f_pts = mel2hz(torch.linspace(hz2mel(f_min), hz2mel(f_max or sample_rate / 2.0), n_mels + 2))
            f_diff = f_pts[1:] - f_pts[:-1]
            slopes = f_pts.unsqueeze(0) - all_f.unsqueeze(1)
            fb = torch.clamp(torch.min(-slopes[:, :-2] / f_diff[:-1], slopes[:, 2:] / f_diff[1:]), min=0.0)
            self.register_buffer("fb", fb)

        def forward(self, x):
            spec = torch.stft(x, self.n_fft, self.hop, self.n_fft, self.window, center=True, pad_mode="reflect",
                              normalized=self.norm == "frame_length", onesided=True, return_complex=True)
            if self.norm is True or self.norm == "window":
                spec = spec / self.window.pow(2.0).sum().sqrt()
            spec = spec.abs().pow(self.power)
            return torch.matmul(spec.transpose(-1, -2), self.fb).transpose(-1, -2)

    ta = types.ModuleType("torchaudio")
    ta.transforms = types.ModuleType("torchaudio.transforms")
    ta.transforms.MelSpectrogram = MelSpectrogram

    def _no_load(*a, **k):
        raise RuntimeError("torchaudio.load ist im Ersatz nicht verfügbar")
    ta.load = _no_load
    return ta


def _user_site_refresh():
    import importlib
    import site
    try:
        site.addsitedir(site.getusersitepackages())
    except Exception:
        pass
    importlib.invalidate_caches()


def beat_model(say=lambda m: None):
    if _BEAT_MODEL:
        return _BEAT_MODEL[0]
    import importlib
    import platform
    if sys.platform == "darwin" and platform.machine() != "arm64":
        raise UserError("Die Takt-KI braucht einen Mac mit Apple-Chip (M1 oder neuer)")
    try:
        importlib.import_module("torch")
    except ImportError:
        say("Einmalig: installiere die Takt-KI (PyTorch, ca. 140 MB) …")
        if not pip_install(["torch", "numpy", "soxr", "einops", "rotary-embedding-torch"]):
            raise UserError("PyTorch ließ sich nicht installieren (braucht macOS 14 oder neuer)")
        _user_site_refresh()
    try:
        importlib.import_module("beat_this")
    except ImportError:
        say("Einmalig: installiere Beat This! …")
        if not pip_install(["beat-this"], opts=["--no-deps"]):   # ohne torchaudio, siehe oben
            raise UserError("Beat This! ließ sich nicht installieren")
        _user_site_refresh()
    import torch
    try:
        importlib.import_module("torchaudio")
    except Exception:
        ta = _torchaudio_shim(torch)
        sys.modules["torchaudio"], sys.modules["torchaudio.transforms"] = ta, ta.transforms
    from beat_this.inference import Audio2Beats, CHECKPOINT_URL
    os.makedirs(MODELS, exist_ok=True)
    ck = os.path.join(MODELS, "beat_this-%s.ckpt" % BEAT_CKPT)
    if not os.path.isfile(ck):
        say("Einmalig: lade das Takt-Modell (ca. 80 MB) …")
        download("%s/%s.ckpt" % (CHECKPOINT_URL, BEAT_CKPT), ck)   # eigener Download → certifi-SSL
    _BEAT_MODEL.append(Audio2Beats(checkpoint_path=ck, device="cpu", dbn=False))
    return _BEAT_MODEL[0]


def beats_path(sid):
    return os.path.join(SONGS, os.path.basename(str(sid)) + ".beats.json")


def steady_beats(d):
    """Beat This! zählt bei Trap-Hi-Hats/Triolen manchmal Zwischenschläge mit (Bericht 06.12.: 130-BPM-Song → im
    Ausschnitt „250 BPM“, Schnitte auf Off-Beats). Produzierte Songs haben ein festes Tempo: Grundschlag = häufigster
    Abstand, Phase = wo die meisten Schläge liegen, dann Schlag für Schlag weiter (folgt kleinen Schwankungen, Extra-
    Schläge fallen raus, Lücken werden gefüllt). Passt das Raster zu weniger als der Hälfte: Original lassen."""
    b = sorted(float(x) for x in d.get("beats") or [])
    if len(b) < 8:
        return d
    cand = [y - x for x, y in zip(b, b[1:]) if 0.25 <= y - x <= 1.5]
    if len(cand) < 6:
        return d
    best = max(sorted(set(round(x, 3) for x in cand)), key=lambda c: sum(1 for x in cand if abs(x - c) <= 0.04 * c))
    near = sorted(x for x in cand if abs(x - best) <= 0.06 * best)
    P = near[len(near) // 2]
    ph = [(x % P) / P for x in b]                       # Phase: Mittelwert auf dem Kreis über die Schläge im Raster
    phase = max(ph, key=lambda q: sum(1 for r in ph if min(abs(r - q), 1 - abs(r - q)) <= 0.1))
    first = next(x for x, r in zip(b, ph) if min(abs(r - phase), 1 - abs(r - phase)) <= 0.1)
    out, t, hit, i = [first], first, 1, 0
    while t + 0.5 * P <= b[-1]:
        exp = t + P
        while i < len(b) and b[i] < exp - 0.2 * P:
            i += 1
        j = min((k for k in range(i, min(len(b), i + 4)) if abs(b[k] - exp) <= 0.2 * P), key=lambda k: abs(b[k] - exp), default=None)
        if j is not None:
            t, hit = exp + 0.7 * (b[j] - exp), hit + 1  # dem Song folgen, aber nicht jedem Wackler
        else:
            t = exp
        out.append(t)
    while out[0] - P >= -0.02:                          # auch vor dem ersten erkannten Schlag
        out.insert(0, out[0] - P)
    if hit < 0.5 * len(out):
        return d
    dn = sorted(float(x) for x in d.get("downbeats") or [])
    k = max(range(4), key=lambda k_: sum(1 for x in out[k_::4] if dn and min(abs(x - y) for y in dn) <= 0.12 * P)) if dn else 0
    out = [round(max(0.0, x), 3) for x in out]
    return dict(d, beats=out, downbeats=out[k::4], bpm=round(60.0 / P, 2), raw_bpm=d.get("bpm"), steady=round(hit / float(len(out)), 2))


def song_beats(sid):
    d = load_json(beats_path(sid), None) if sid else None
    return steady_beats(d) if d and len(d.get("beats") or []) >= 4 else None


def analyze_beats(sid):
    """Läuft im Hintergrund, sobald ein Song geladen ist. Ergebnis landet neben dem Song (…beats.json)."""
    import wave
    with _BEAT_LOCK:
        if song_beats(sid):
            BEATS[sid] = {"state": "done", "msg": ""}
            return
        st = BEATS[sid] = {"state": "running", "msg": "Takt-KI startet …"}

        def say(m):
            st["msg"] = m
            logline("TAKT: " + m)
        try:
            model = beat_model(say)
            np = lazy_import("numpy", ["numpy"])
            with wave.open(os.path.join(SONGS, sid + ".preview.wav"), "rb") as wf:
                sr, ch = wf.getframerate(), wf.getnchannels()
                a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            if ch > 1:
                a = a.reshape(-1, ch).mean(axis=1)
            st["msg"] = "KI hört den Takt …"
            t0 = time.time()
            b, d = model(a, sr)
            b, d = [round(float(x), 3) for x in b], [round(float(x), 3) for x in d]
            if len(b) < 4:
                raise UserError("Kein klarer Takt gefunden")
            ibi = sorted(b[i + 1] - b[i] for i in range(len(b) - 1))
            bpm = 60.0 / ibi[len(ibi) // 2]
            save_json(beats_path(sid), {"bpm": round(bpm, 2), "beats": b, "downbeats": d, "model": "beat_this-" + BEAT_CKPT})
            st.update(state="done", msg="")
            sd = song_beats(sid) or {}                  # v2.12: geloggt wurde nur der Rohwert (z. B. „230 BPM“ bei 62,5)
            logline("TAKT ERKANNT: %s → %.1f BPM (roh %.1f, Raster trifft %s), %d Schläge, %d Takte (%.1f s)"
                    % (sid, float(sd.get("bpm") or bpm), bpm, "%d %%" % (100 * sd["steady"]) if sd.get("steady") else "–",
                       len(b), len(d), time.time() - t0))
        except UserError as e:
            st.update(state="unavailable", msg=str(e))
            logline("TAKT-KI NICHT VERFÜGBAR: %s" % e)
        except Exception as e:
            import traceback
            logline(traceback.format_exc())
            st.update(state="error", msg="Takt-KI hat nicht geklappt (%s)" % str(e)[:120])


def beat_status(sid, retry=False):
    sid = os.path.basename(str(sid or ""))
    if not sid or not os.path.isfile(os.path.join(SONGS, sid + ".preview.wav")):
        return {"state": "error", "msg": "Song nicht gefunden"}
    d = song_beats(sid)
    if d:
        B, D = grid_to_zero(d["beats"], d["downbeats"])
        return {"state": "done", "bpm": d["bpm"], "beats": B, "downbeats": D}
    st = BEATS.get(sid)
    if not st or (retry and st["state"] in ("error", "unavailable")):
        BEATS[sid] = {"state": "running", "msg": "Takt-KI startet …"}
        threading.Thread(target=analyze_beats, args=(sid,), daemon=True).start()
        st = BEATS[sid]
    return dict(st)


def grid_to_zero(beats, downs):
    """v2.15 – Bericht 08.12. 19:15: „kann den Track nicht von vorne laufen lassen“. Die Takt-KI findet in leisen Intros
    oft erst nach ein paar Sekunden den ersten Schlag. Das Raster wird mit dem üblichen Abstand bis zum Songanfang
    nach vorne verlängert, damit Ausschnitt und Schnitte auch dort auf dem Takt liegen."""
    B, D = sorted(float(x) for x in beats or []), sorted(float(x) for x in downs or [])
    if len(B) < 4:
        return B, D
    ibi = sorted(B[i + 1] - B[i] for i in range(min(len(B) - 1, 32)))
    P = ibi[len(ibi) // 2]
    pre = []
    t = B[0] - P
    while t > -0.03:
        pre.insert(0, round(max(0.0, t), 4))
        t -= P
    preD = []
    if D:
        t = D[0] - 4 * P
        while t > -0.03:
            preD.insert(0, round(max(0.0, t), 4))
            t -= 4 * P
    return pre + B, preD + D


def beat_grid(song, total):
    """Schläge/Taktanfänge des Songs relativ zum gewählten Ausschnitt (oder None ohne KI-Takt)."""
    d = song_beats(os.path.basename(str((song or {}).get("id") or "")))
    if not d:
        return None
    st = float(song.get("start") or 0)
    B, D = grid_to_zero(d["beats"], d["downbeats"])
    b = [x - st for x in B if -0.05 <= x - st <= total + 0.05]
    dn = [x - st for x in D if -0.05 <= x - st <= total + 0.05]
    if len(b) < 4:
        return None
    ibi = sorted(b[i + 1] - b[i] for i in range(len(b) - 1))
    return {"beats": b, "downs": dn, "bpm": float(d.get("bpm") or 0) or 60.0 / ibi[len(ibi) // 2]}


def snap_drop(drop, grid):
    if not grid or not drop or not grid["downs"]:
        return drop
    return max(0.0, min(grid["downs"], key=lambda x: abs(x - drop)))


def cap_starts(o):
    out = []
    for c in o.get("captions") or []:
        try:
            out.append(float(c.get("s")))
        except (TypeError, ValueError, AttributeError):
            pass
    return out


CUT_LEAD = 1 / 30.0      # Schnitt ein Bild VOR dem Schlag – so machen es Cutter, wirkt „auf den Punkt“ statt verspätet


def snap_to_beats(picks, grid, total, anchors=None, drop=0):
    """Jeden Schnitt auf den nächsten echten Schlag schieben (gleicht Tempo-Schwankungen aus).
    Gibt es Text, ziehen Zeilenanfänge Schnitte an (Schnitt, wenn eine neue Zeile einsetzt – wirkt geplant).
    Die Gesamtlänge bleibt gleich, die Clip-Startpunkte bleiben, nur die Längen ändern sich minimal."""
    if not grid or len(picks) < 2:
        return picks
    period = 60.0 / grid["bpm"]
    bs = grid["beats"]
    pts = sorted(bs + [(a + b) / 2.0 for a, b in zip(bs, bs[1:])])      # Schläge + Achtel dazwischen (Salven)
    anc = sorted(min(pts, key=lambda b: abs(b - a)) for a in (anchors or []) if 0.3 < a < total - 0.3)
    t, ends, used = 0.0, [], set()
    for p in picks[:-1]:
        t += p["L"]
        near = min(pts, key=lambda b: abs(b - t))
        snapped = abs(near - t) <= 0.3 * period
        x = near if snapped else t
        if p["L"] >= 0.6 and anc:                     # nicht in Salven
            a = min(anc, key=lambda b: abs(b - t))
            if abs(a - t) <= 0.55 * period and a not in used and (not ends or a - ends[-1] > 0.5):
                x, snapped = a, True
                used.add(a)
        ends.append(round((x - (CUT_LEAD if snapped else 0)) * 30) / 30.0)
    ends.append(round(total * 30) / 30.0)
    if drop and 0.5 < drop < total - 0.5 and len(ends) > 1:
        # Auf dem Drop MUSS ein Schnitt sein: nächsten Schnitt dorthin ziehen, wenn's nicht zu weit ist
        i = min(range(len(ends) - 1), key=lambda k: abs(ends[k] - drop))
        x = round((drop - CUT_LEAD) * 30) / 30.0
        lo, hi = (ends[i - 1] if i else 0.0), ends[i + 1]
        if abs(ends[i] - drop) > 0.1 and abs(ends[i] - drop) <= 1.5 and x - lo >= 0.45 and hi - x >= 0.45:
            ends[i] = x
    out, a = [], 0.0
    for p, e in zip(picks, ends):
        L = round(e - a, 4)
        if L < 0.15:
            return picks                      # zu eng → lieber ungeschoben lassen
        q = dict(p)
        q["need"] = p["need"] + (L - p["L"]) * p["speed"]
        dur = float(q["c"].get("dur") or 0)
        if dur and q["start"] + q["need"] > dur - 0.05:
            q["start"] = max(0.0, dur - q["need"] - 0.05)
        q["L"] = L
        out.append(q)
        a = e
    return out
