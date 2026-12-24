# ---------------------------------------------------------------- Statistik aus Screenshots (v2.11)
# „Pro Video so ein Token speichern, damit man nachher die Daten zuweisen kann und du noch weißt, wie es geschnitten wurde“:
# Beim Senden bekommt jedes Video einen Fingerabdruck (winzige Graustufen-Bilder alle 0,5 s, exakte Länge, Textzeilen,
# Schnitte). Im Video selbst ist nichts – Instagram/TikTok werfen Metadaten eh weg. Screenshots aus Insights/Dashboard
# werden per Texterkennung (Apple Vision, lokal) gelesen; Vorschaubild, Länge, Datum und Text im Bild sagen, welches
# Video gemeint ist. Die Zuschauer-Kurve wird aus dem Bild ausgelesen und über die Schnitte gelegt.
STATDIR = os.path.join(HOME, "statistik")
FP_W = 27                       # Fingerabdruck: 27 px breit, erste 2 s 8 Bilder/s, danach 4/s (lange Videos weniger)
SHOT_IMG = (".png", ".jpg", ".jpeg", ".heic", ".webp")
_SHOT_LOCK = threading.Lock()
SHOT_PLATS = {"instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube"}


def inbox_dir():
    """iCloud-Ordner „clip transfer/Zahlen“: Screenshots vom iPhone dort ablegen (Teilen → In Dateien sichern)."""
    d = export_dir()
    if d == OUT:
        return None
    d = os.path.join(d, "Zahlen")
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except OSError:
        return None


def inbox_dir_name():
    d = inbox_dir()
    return ("%s/Zahlen" % os.path.basename(os.path.dirname(d))) if d else ""


def inbox_scan():
    """Neue Screenshots aus dem iCloud-Ordner einlesen; danach liegen sie in „Zahlen/eingelesen“."""
    d = inbox_dir()
    if not d:
        raise UserError("iCloud-Ordner „clip transfer“ nicht erreichbar.")
    done = os.path.join(d, "eingelesen")
    os.makedirs(done, exist_ok=True)
    ids = []
    for f in sorted(os.listdir(d)):
        src = os.path.join(d, f)
        if not os.path.isfile(src) or not f.lower().endswith(SHOT_IMG) or f.startswith("."):
            continue
        res = shot_ingest(src, os.path.getmtime(src), f)
        ids.append(res["id"])
        try:
            shutil.move(src, os.path.join(done, f))
        except OSError:
            pass
    return ids


def stat_dir(sub):
    d = os.path.join(STATDIR, sub)
    os.makedirs(d, exist_ok=True)
    return d


def fp_path(name):
    return os.path.join(stat_dir("fp"), os.path.basename(name)[:-4] + ".json")


def media_dur(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.?\d*)", r.stderr.decode("utf-8", "ignore"))
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def find_video_file(name):
    """Das Video liegt im Videos-Ordner oder (gesendet) im iCloud-Ordner. iCloud-Platzhalter (.icloud) zählen nicht."""
    for d in (OUT, export_dir()):
        p = os.path.join(d, name)
        if os.path.isfile(p) and os.path.getsize(p) > 10000:
            return p
    return None


def fp_make(name, path=None, force=False):
    """Fingerabdruck eines Videos – ein paar KB, reicht, um es auf einem Screenshot wiederzuerkennen."""
    f = fp_path(name)
    if os.path.isfile(f) and not force:
        old = load_json(f, None)
        if old and old.get("v") == 5:
            return old
    path = path or find_video_file(name)
    if not path:
        return None
    dur = media_dur(path)
    W, H = video_size(path)
    fw, fh = FP_W, max(8, int(round(FP_W * H / float(W))))
    fps = 4 if dur <= 45 else 2 if dur <= 120 else 1     # „Hart“ hat Einstellungen unter 0,5 s
    n = fw * fh * 3
    raw, ft = b"", []
    # Vorschaubilder sind fast immer aus der ersten Sekunde → dort dicht (8/s), danach 2/s
    for ss, tt, f_ in ((0.0, min(2.0, dur), 8), (2.0, max(0.0, dur - 2.0), fps)):
        if tt <= 0.05:
            continue
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % ss, "-i", path, "-t", "%.2f" % tt, "-vf",
                            "fps=%d,scale=%d:%d:flags=area,format=rgb24" % (f_, fw, fh), "-an", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
        c = len(r.stdout) // n
        raw += r.stdout[:c * n]
        ft += [round(ss + i / float(f_), 3) for i in range(c)]
    k = len(raw) // n
    if k < 1:
        return None
    g, rgb = bytearray(), []
    for i in range(k):
        fr = raw[i * n:(i + 1) * n]
        R, G, B = fr[0::3], fr[1::3], fr[2::3]
        g += bytes((299 * a + 587 * b + 114 * c) // 1000 for a, b, c in zip(R, G, B))
        rgb.append([round(sum(R) / len(R)), round(sum(G) / len(G)), round(sum(B) / len(B))])
    try:
        run_ff(["-ss", "0.4", "-i", path, "-frames:v", "1", "-vf", "scale=240:-2", "-q:v", "4",
                os.path.join(stat_dir("thumbs"), os.path.basename(name)[:-4] + ".jpg")])
    except Exception:
        pass
    rec = load_json(recipe_path(rec_name(name)), {}) or {}
    picks = rec.get("picks") or []
    cuts, t = [], 0.0
    for p in picks[:-1]:
        t += float(p.get("L") or 0)
        cuts.append(round(t, 3))
    h = next((i for i, p in enumerate(picks) if p.get("hookat")), None)
    if h is not None and picks[h].get("intro") == "build":    # „Ohne Hook, direkt im Takt“
        h = None
    meta = load_json(base_paths(os.path.join(OUT, rec_name(name)))[1], {})
    caps = [{"t": t_, "s": round(s_, 2), "e": round(e_, 2)} for t_, s_, e_ in clean_caps(meta.get("captions"))]
    fp = {"v": 5, "dur": round(dur, 3), "W": W, "H": H, "fw": fw, "fh": fh, "fps": fps, "n": k, "ft": ft,
          "g": base64.b64encode(bytes(g)).decode(), "rgb": rgb, "cuts": cuts, "caps": caps,
          "hook": [round(sum(float(q.get("L") or 0) for q in picks[:h]), 3), round(sum(float(q.get("L") or 0) for q in picks[:h + 1]), 3)] if h is not None else None,
          "intro": picks[h].get("intro") if h is not None else None, "look": rec.get("look"), "cut": rec.get("cut"),
          "made": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        save_json(f, fp)
    except Exception as e:
        logline("Fingerabdruck nicht gespeichert: %r" % e)
    return fp


def fp_backfill():
    """Gesendete Videos ohne Fingerabdruck (vor v2.11) nachholen, solange die Datei noch im iCloud-Ordner liegt."""
    n = 0
    for name in list(stats_load()["videos"].keys()):
        if not name.endswith(".mp4"):
            continue
        old = load_json(fp_path(name), None)
        redo = bool(old) and not old.get("cuts") and os.path.isfile(recipe_path(rec_name(name)))   # v2.12: gestaucht
        if not old or redo:
            try:
                if fp_make(name, force=redo):
                    n += 1
            except Exception as e:
                logline("Fingerabdruck %s: %r" % (name, e))
    if n:
        logline("STATISTIK: %d Fingerabdrücke nachgeholt" % n)


def fp_frames(fp):
    """Graustufen-Bilder des Fingerabdrucks als PIL-Bilder."""
    Image = lazy_import("PIL.Image", ["pillow"])
    raw, fw, fh = base64.b64decode(fp["g"]), fp["fw"], fp["fh"]
    return [Image.frombytes("L", (fw, fh), raw[i * fw * fh:(i + 1) * fw * fh]) for i in range(len(raw) // (fw * fh))]


# ---- Texterkennung
def _ocr_vision(path):
    objc = lazy_import("objc", ["pyobjc-core"])
    Vision = lazy_import("Vision", ["pyobjc-framework-Vision"])
    Quartz = lazy_import("Quartz", ["pyobjc-framework-Quartz"])
    NSURL = lazy_import("Foundation", ["pyobjc-framework-Cocoa"]).NSURL
    out = []
    with objc.autorelease_pool():
        src = Quartz.CGImageSourceCreateWithURL(NSURL.fileURLWithPath_(path), None)
        img = Quartz.CGImageSourceCreateImageAtIndex(src, 0, None) if src else None
        if img is None:
            raise RuntimeError("Bild nicht lesbar")
        req = Vision.VNRecognizeTextRequest.alloc().init()
        req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
        try:
            req.setRecognitionLanguages_(["de-DE", "en-US"])
        except Exception:
            pass
        req.setUsesLanguageCorrection_(False)            # Zahlen nicht „korrigieren“
        handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(img, None)
        ok = handler.performRequests_error_([req], None)
        if isinstance(ok, tuple):
            ok = ok[0]
        if not ok:
            raise RuntimeError("Vision hat nichts geliefert")
        for obs in req.results() or []:
            c = obs.topCandidates_(1)
            if not c:
                continue
            bb = obs.boundingBox()
            out.append({"t": str(c[0].string()), "x": float(bb.origin.x), "y": float(1 - bb.origin.y - bb.size.height),
                        "w": float(bb.size.width), "h": float(bb.size.height), "c": float(c[0].confidence())})
    return out


def _ocr_tesseract(path):
    """Ersatz ohne Mac (Linux/Tests). Dunkle Screenshots werden vorher invertiert – Tesseract mag dunkle Schrift."""
    Image = lazy_import("PIL.Image", ["pillow"])
    ImageOps = lazy_import("PIL.ImageOps", ["pillow"])
    im = Image.open(path).convert("L")
    W, H = im.size
    if sum(im.resize((32, 64)).getdata()) / 2048.0 < 110:
        im = ImageOps.invert(im)
    k = 2 if W < 1000 else 1
    if k > 1:
        im = im.resize((W * k, H * k))
    tmp = os.path.join(stat_dir("tmp"), "ocr_%d.png" % threading.get_ident())
    im.save(tmp)
    r = subprocess.run(["tesseract", tmp, "-", "-l", "deu+eng", "--psm", "11", "tsv"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    words = []
    for ln in r.stdout.decode("utf-8", "ignore").splitlines()[1:]:
        p = ln.split("\t")
        if len(p) < 12 or not p[11].strip() or float(p[10]) < 20:
            continue
        x, y, w, h = (int(v) / float(k) for v in p[6:10])
        words.append({"t": p[11].strip(), "x": x / W, "y": y / H, "w": w / W, "h": h / H, "c": float(p[10]) / 100})
    words.sort(key=lambda d: (round((d["y"] + d["h"] / 2) * 200), d["x"]))
    out = []
    for d in words:                                       # Wörter auf einer Zeile mit kleiner Lücke → eine Phrase
        o = out[-1] if out else None
        if o and abs((o["y"] + o["h"] / 2) - (d["y"] + d["h"] / 2)) < 0.5 * max(o["h"], d["h"]) and \
                0 <= d["x"] - (o["x"] + o["w"]) < 1.6 * max(o["h"], d["h"]) * H / W:
            x2, y2 = max(o["x"] + o["w"], d["x"] + d["w"]), max(o["y"] + o["h"], d["y"] + d["h"])
            o["t"] += " " + d["t"]
            o["y"] = min(o["y"], d["y"])
            o["w"], o["h"] = x2 - o["x"], y2 - o["y"]
            o["c"] = min(o["c"], d["c"])
        else:
            out.append(dict(d))
    return out


def ocr_image(path):
    if sys.platform == "darwin" and not os.environ.get("REELGEN_OCR_TESS"):
        try:
            return _ocr_vision(path)
        except UserError:
            raise
        except Exception as e:
            logline("OCR (Apple Vision) ging nicht: %r" % e)
    if shutil.which("tesseract"):
        return _ocr_tesseract(path)
    raise UserError("Texterkennung geht hier nicht (Apple Vision fehlt).")


# ---- Zahlen und Bildschirme lesen
def ntext(s):
    s = str(s or "").lower().replace("\u00a0", " ")
    s = re.sub(r"[„“”\"'‚‘’«»…]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_val(s, kind):
    """„86,0%“ → 86.0 · „1.9 Sek.“ → 1.9 · „0 Std.:22 Min.:05 Sek.“ → 1325 · „1.234“ → 1234 · „12,3k“ → 12300."""
    t = ntext(s).replace(" ", "")
    if kind == "pct":
        m = re.search(r"(\d+(?:[.,]\d+)?)%", t)
        return float(m.group(1).replace(",", ".")) if m else None
    if kind == "sec":
        hms = re.findall(r"(\d+(?:[.,]\d+)?)(std|h|min|m|sek|s)", t)
        if not hms:
            m = re.match(r"^(\d+(?:[.,]\d+)?)$", t)
            return float(m.group(1).replace(",", ".")) if m else None
        mul = {"std": 3600, "h": 3600, "min": 60, "m": 60, "sek": 1, "s": 1}
        return sum(float(v.replace(",", ".")) * mul[u] for v, u in hms)
    t = re.sub(r"^[^\d]+", "", t)                         # Symbol davor (♡, Q …) weg
    m = re.match(r"^(\d+(?:[.,]\d+)*(?:k|tsd\.?|t|m|mio\.?)?)", t)
    return parse_count(m.group(1)) if m else None


def is_num(tok, kind):
    t = ntext(tok["t"])
    if kind == "pct":
        return bool(re.fullmatch(r"\d+(?:[.,]\d+)?\s?%", t))
    if kind == "sec":
        return bool(re.fullmatch(r"[\d.,:\s]*(std\.?|min\.?|sek\.?|s)[\d.,:\s\w]*", t)) and bool(re.search(r"\d", t))
    return bool(re.fullmatch(r"[^\w\s]?\s?\d+(?:[.,]\d+)*\s?(k|tsd\.?|mio\.?)?", t))


# (Plattform, Schlüssel, Beschriftungen, Art, wo der Wert steht)  – „below“: Kachel (Wert darunter), „right“: Zeile/Balken
SHOT_LABELS = [
    ("instagram", "views", ["aufrufe"], "count", "below"),
    ("instagram", "reach", ["betrachter", "erreichte konten"], "count", "below"),
    ("tiktok", "views", ["videoaufrufe"], "count", "below"),
    ("tiktok", "total_watch", ["gesamtabspielzeit"], "sec", "below"),
    (None, "avg_watch", ["durchschnittliche wiedergabezeit", "durchschnittliche wi"], "sec", "below"),
    ("tiktok", "completion", ["ganzes video angesc"], "pct", "below"),
    (None, "follows", ["neue follower"], "count", "below"),
    ("instagram", "skip_rate", ["übersprungen-rate", "ubersprungen-rate", "übersprungen"], "pct", "right"),
    ("instagram", "share_rate", ["geteilt-rate"], "pct", "right"),
    ("instagram", "like_rate", ["gefällt mir-rate", "gefallt mir-rate"], "pct", "right"),
    ("instagram", "save_rate", ["gespeichert-rate"], "pct", "right"),
    ("instagram", "repost_rate", ["repost-rate"], "pct", "right"),
    ("instagram", "comment_rate", ["kommentarrate", "kommentar-rate"], "pct", "right"),
    ("instagram", "src_reels", ["reels-tab"], "pct", "right"),
    ("instagram", "src_explore", ["explore", "entdecken"], "pct", "right"),
    ("instagram", "src_profile", ["profil"], "pct", "right"),
    ("instagram", "src_feed", ["feed"], "pct", "right"),
    ("instagram", "src_stories", ["stories"], "pct", "right"),
    ("tiktok", "src_fyp", ["für dich", "fur dich"], "pct", "right"),
    ("tiktok", "src_other", ["andere"], "pct", "right"),
    ("tiktok", "src_profile", ["persönliches profil", "personliches profil"], "pct", "right"),
    ("tiktok", "src_search", ["suchen"], "pct", "right"),
    ("tiktok", "src_follow", ["gefolgt"], "pct", "right"),
    ("tiktok", "src_dm", ["direktnachrichten"], "pct", "right"),
    ("tiktok", "src_sound", ["sound"], "pct", "right"),
]
STAT_NAMES = {"views": "Aufrufe", "reach": "Betrachter", "likes": "Likes", "comments": "Kommentare", "shares": "Geteilt",
              "saves": "Gespeichert", "reposts": "Reposts", "follows": "Neue Follower", "avg_watch": "Ø Wiedergabe (s)",
              "total_watch": "Abspielzeit gesamt (s)", "completion": "Ganz angesehen %", "avg_pct": "Ø angesehen %",
              "skip_rate": "Übersprungen %", "share_rate": "Geteilt %", "like_rate": "Gefällt mir %", "save_rate": "Gespeichert %",
              "repost_rate": "Repost %", "comment_rate": "Kommentare %", "views7d": "Aufrufe (7 Tage)", "drop_at": "Meiste weg bei (s)",
              "src_reels": "Quelle Reels-Tab %", "src_explore": "Quelle Explore %", "src_profile": "Quelle Profil %", "src_feed": "Quelle Feed %",
              "src_stories": "Quelle Stories %", "src_fyp": "Quelle Für dich %", "src_other": "Quelle Andere %", "src_search": "Quelle Suche %",
              "src_follow": "Quelle Gefolgt %", "src_dm": "Quelle Nachrichten %", "src_sound": "Quelle Sound %"}
MONATE = {"jan": 1, "feb": 2, "mär": 3, "mar": 3, "märz": 3, "apr": 4, "mai": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "okt": 10,
          "oct": 10, "nov": 11, "dez": 12, "dec": 12}


def yc(t):
    return t["y"] + t["h"] / 2


def text_lines(toks):
    """Textstücke einer Bildschirmzeile zusammenfassen (Tesseract zerlegt Überschriften in Wörter, Vision nicht)."""
    out = []
    for t in sorted(toks, key=lambda t: (yc(t), t["x"])):
        o = next((o for o in out if abs(yc(o) - yc(t)) < 0.5 * max(o["h"], t["h"]) and t["x"] - (o["x"] + o["w"]) < 0.08), None)
        if o:
            x2, y2 = max(o["x"] + o["w"], t["x"] + t["w"]), max(o["y"] + o["h"], t["y"] + t["h"])
            o["parts"].append(t)
            o["parts"].sort(key=lambda q: q["x"])
            o["t"] = " ".join(q["t"] for q in o["parts"])
            o["x"], o["y"] = min(o["x"], t["x"]), min(o["y"], t["y"])
            o["w"], o["h"] = x2 - o["x"], y2 - o["y"]
        else:
            out.append(dict(t, parts=[t]))
    return out


def shot_kind(toks):
    txt = " | ".join(ntext(t["t"]) for t in toks)
    ig = any(k in txt for k in ("übersprungen", "betrachter", "dein dashboard", "reels-tab", "so lange haben personen", "insights"))
    tt = any(k in txt for k in ("videoanalysen", "tiktok studio", "schlüsselmetriken", "beibehaltungsrate", "für dich", "ansichten in den letzten"))
    plat = "tiktok" if tt and not ig else "instagram" if ig else ("tiktok" if "zuschauer*innen" in txt else None)
    if plat == "instagram" and "dein dashboard" in txt or (plat == "instagram" and sum(1 for t in toks if ntext(t["t"]) == "aufrufe") >= 3):
        kind = "list"
    elif plat == "tiktok" and "ansichten in den letzten" in txt:
        kind = "list"
    else:
        kind = "detail"
    return plat, kind


def _label_hit(t, labels):
    s = ntext(t["t"])
    for lab in labels:
        if s == lab or (s.startswith(lab) and len(s) <= len(lab) + 14):
            return True
    return False


def read_labels(toks, plat, ar):
    """Beschriftung finden, Wert daneben (gleiche Zeile/Balken) oder darunter (Kachel) holen."""
    m, used = {}, set()
    for p_, key, labels, kind, where in SHOT_LABELS:
        if p_ not in (None, plat) or key in m:
            continue
        for lt in toks:
            if not _label_hit(lt, labels) or id(lt) in used:
                continue
            if where == "right":                          # Wert steht mit im selben Textstück („Für dich 99.4%“)
                mm = re.search(r"(\d+(?:[.,]\d+)?\s?%)$", ntext(lt["t"]))
                if mm and kind == "pct":
                    m[key] = parse_val(mm.group(1), "pct")
                    used.add(id(lt))
                    break
            best, bd = None, 9.0
            for vt in toks:
                if vt is lt or id(vt) in used or not is_num(vt, kind):
                    continue
                dy = yc(vt) - yc(lt)
                hh = max(lt["h"], 0.008)
                if where == "right":
                    if vt["x"] > lt["x"] + lt["w"] * 0.8 and -0.8 * hh <= dy <= 3.2 * hh and vt["x"] > 0.45:
                        d = abs(dy) + 0.02
                    else:
                        continue
                else:
                    ox = min(lt["x"] + lt["w"], vt["x"] + vt["w"]) - max(lt["x"], vt["x"])
                    if 0 < dy <= 4.5 * hh and (ox > 0 or abs(vt["x"] - lt["x"]) < 0.06):
                        d = dy
                    else:
                        continue
                if d < bd:
                    best, bd = vt, d
            if best is not None:
                v = parse_val(best["t"], kind)
                if v is not None:
                    m[key] = v
                    used.add(id(best))
                    used.add(id(lt))
                    break
    return m


def parse_when(toks, shot_t):
    """Veröffentlichungszeit: „Veröffentlicht am 5. Dez. 2026, 21:19“ oder Alter wie „2 Std.“, „1 Tag(e)“, „vor 6 Tagen“."""
    for t in toks:
        s = ntext(t["t"])
        mm = re.search(r"(\d{1,2})\.\s*([a-zä]{3,5})\.?\s*(\d{4})?,?\s*(\d{1,2}):(\d{2})", s)
        if mm and mm.group(2)[:3] in MONATE or (mm and mm.group(2) in MONATE):
            mon = MONATE.get(mm.group(2), MONATE.get(mm.group(2)[:3]))
            yr = int(mm.group(3) or time.strftime("%Y", time.localtime(shot_t)))
            try:
                return time.mktime((yr, mon, int(mm.group(1)), int(mm.group(4)), int(mm.group(5)), 0, 0, 0, -1)), 60
            except (OverflowError, ValueError):
                pass
    return None, None


def age_of(s):
    """„2 Std.“ → (7200, 3600) – Alter in Sekunden + Unschärfe."""
    s = ntext(s)
    m = re.search(r"(\d+)\s*(min|std|h|tag|tage|woche|wochen|w)\b", s.replace("(e)", "").replace("(n)", ""))
    if not m:
        return None
    n, u = int(m.group(1)), m.group(2)
    sec = {"min": 60, "std": 3600, "h": 3600, "tag": 86400, "tage": 86400, "woche": 604800, "wochen": 604800, "w": 604800}[u]
    return n * sec, sec


def status_time(toks, mtime):
    """Uhrzeit oben in der Statusleiste („22:31“) + Datum der Datei = wann der Screenshot gemacht wurde."""
    for t in toks:
        if t["y"] < 0.045 and t["x"] < 0.3:
            m = re.fullmatch(r"(\d{1,2})[:.](\d{2})", ntext(t["t"]).replace(" ", ""))
            if m:
                lt = list(time.localtime(mtime))
                cand = time.mktime((lt[0], lt[1], lt[2], int(m.group(1)), int(m.group(2)), 0, 0, 0, -1))
                return cand - 86400 if cand > mtime + 600 else cand
    return mtime


def img_bg(arr):
    np = lazy_import("numpy", ["numpy"])
    edge = np.concatenate([arr[:, :max(2, arr.shape[1] // 40)].reshape(-1, 3), arr[:, -max(2, arr.shape[1] // 40):].reshape(-1, 3)])
    return np.median(edge, axis=0)


def blob_box(arr, x0, y0, x1, y1, thr=18):
    """Größter zusammenhängender Bildbereich (Vorschaubild) zwischen y0 und y1 – Ränder per Abweichung vom Hintergrund."""
    np = lazy_import("numpy", ["numpy"])
    H, W = arr.shape[:2]
    X0, X1, Y0, Y1 = int(x0 * W), int(x1 * W), int(y0 * H), int(y1 * H)
    if X1 - X0 < 10 or Y1 - Y0 < 10:
        return None
    sub = arr[Y0:Y1, X0:X1].astype(np.int16)
    bg = np.median(np.concatenate([sub[:, :4].reshape(-1, 3), sub[:, -4:].reshape(-1, 3)]), axis=0)
    mask = np.abs(sub - bg).max(axis=2) > thr
    cs = np.where(mask.mean(axis=0) > 0.25)[0]
    if len(cs) < 8:
        return None
    # längste zusammenhängende Strecke nehmen (Text daneben fällt raus)
    def run(ix):
        best, cur = (ix[0], ix[0]), [ix[0], ix[0]]
        for i in ix[1:]:
            if i <= cur[1] + 3:
                cur[1] = i
            else:
                cur = [i, i]
            if cur[1] - cur[0] > best[1] - best[0]:
                best = tuple(cur)
        return best
    cx0, cx1 = run(cs)
    rs = np.where(mask[:, cx0:cx1 + 1].mean(axis=1) > 0.15)[0]     # Zeilen nur innerhalb der gefundenen Spalten zählen
    if len(rs) < 8:
        return None
    ry0, ry1 = run(rs)
    return ((X0 + cx0) / float(W), (Y0 + ry0) / float(H), (cx1 - cx0 + 1) / float(W), (ry1 - ry0 + 1) / float(H))


def read_curve(arr, toks, plat):
    """Zuschauer-Kurve („So lange haben Personen …“ / „Beibehaltungsrate“) Pixel für Pixel auslesen → [(Anteil der Länge, %)]."""
    np = lazy_import("numpy", ["numpy"])
    H, W = arr.shape[:2]
    lab = lambda pat: [t for t in toks if re.fullmatch(pat, ntext(t["t"]).replace(" ", ""))]
    l100, l50 = lab(r"100%"), lab(r"50%")
    if not l100 or not l50:
        return None, None
    a, b = l100[0], min(l50, key=lambda t: abs(t["x"] - l100[0]["x"]))
    y100, y50 = yc(a) * H, yc(b) * H
    if y50 <= y100:
        return None, None
    y0 = y100 + 2 * (y50 - y100)
    R, G, B = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
    if plat == "instagram":
        mask = (R > 160) & (B > 130) & (G < 120) & (R - G > 80)
    else:
        mask = (B > 180) & (R < 90) & (G > 70) & (G < 175) & (B - R > 120)
    top, bot = int(max(0, y100 - 0.012 * H)), int(min(H, y0 + 0.012 * H))
    band = mask[top:bot]
    cnt = band.sum(axis=0)
    xs = np.where(cnt > 0)[0]
    if len(xs) < W * 0.2:
        return None, None
    med = np.median(cnt[xs])
    pts = []
    for x in range(xs[0], xs[-1] + 1):
        if cnt[x] == 0 or cnt[x] > 3.5 * med + 2:          # Lücke oder senkrechte Linie (Abspielmarke)
            continue
        ys = np.where(band[:, x])[0]
        yy = top + ys.min() + (min(ys.max() - ys.min(), med) / 2.0)
        pts.append((x, max(0.0, min(100.0, (y0 - yy) / (y0 - y100) * 100))))
    if len(pts) < 10:
        return None, None
    x_a, x_b = pts[0][0], pts[-1][0]
    out, j = [], 0
    for i in range(51):                                   # gleichmäßig 51 Punkte
        xq = x_a + (x_b - x_a) * i / 50.0
        while j + 1 < len(pts) and pts[j + 1][0] <= xq:
            j += 1
        out.append([round(i / 50.0, 3), round(pts[j][1], 1)])
    # Endzeit von der Achse („0:16“, „00:17“)
    ends = [t for t in toks if re.fullmatch(r"0?\d:\d{2}", ntext(t["t"])) and yc(t) * H > y0 - 0.01 * H and yc(t) * H < y0 + 0.08 * H]
    end = max(ends, key=lambda t: t["x"]) if ends else None
    endsec = None
    if end and end["x"] > 0.5:
        mm, ss = ntext(end["t"]).split(":")
        endsec = int(mm) * 60 + int(ss)
    return out, endsec


def parse_shot(path, mtime=None):
    """Ein Screenshot → Plattform, Art, Zahlen, Kurve, Vorschaubilder (mit Text darin) – noch ohne Zuordnung."""
    Image = lazy_import("PIL.Image", ["pillow"])
    np = lazy_import("numpy", ["numpy"])
    toks = ocr_image(path)
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im)
    Wp, Hp = im.size
    ar = Hp / float(Wp)
    mtime = mtime or os.path.getmtime(path)
    t_shot = status_time(toks, mtime)
    plat, kind = shot_kind(toks)
    res = {"plat": plat, "kind": kind, "t": t_shot, "items": [], "ntok": len(toks)}
    if not plat:
        res["error"] = "Nicht erkannt – ist das ein Insights-/Analyse-Screenshot von Instagram oder TikTok?"
        return res, toks

    def thumb_of(box):
        if not box or box[2] < 0.04 or box[3] < 0.04:
            return None
        x, y, w, h = box
        crop = im.crop((int(x * Wp), int(y * Hp), int((x + w) * Wp), int((y + h) * Hp)))
        inner = [t for t in toks if x <= t["x"] + t["w"] / 2 <= x + w and y <= yc(t) <= y + h]
        keep = 1.0
        for t in inner:                                   # Plattform-Einblendung (Länge, Aufrufe) unten im Bild → abschneiden
            if re.fullmatch(r"[\d.,]+\s*(sek\.?|k|tsd\.?)?|▷?\s*[\d.,]+", ntext(t["t"])) and (t["y"] - y) / h > 0.6:
                keep = min(keep, max(0.5, (t["y"] - y) / h - 0.02))
        return {"box": [round(v, 4) for v in box], "img": crop, "text": [t["t"] for t in inner], "keep": round(keep, 3)}

    if kind == "detail":
        m = read_labels(toks, plat, ar)
        it = {"m": m, "thumbs": [], "dur": None, "dur_exact": False, "posted": None, "post_tol": None, "title": ""}
        posted, tol = parse_when(toks, t_shot)
        it["posted"], it["post_tol"] = posted, tol
        secs = [(t, float(mm.group(1).replace(",", "."))) for t in toks
                for mm in [re.fullmatch(r"(\d+[.,]\d+)\s*sek\.?", ntext(t["t"]))] if mm]
        full = " ".join(ntext(t["t"]) for t in sorted(toks, key=lambda t: (round(yc(t), 2), t["x"])))
        mm = re.search(r"durchschnitt\s+(\d+(?:[.,]\d+)?)\s*%", full)
        if mm:
            m["avg_pct"] = float(mm.group(1).replace(",", "."))
        mm = re.search(r"bei (\d+):(\d{2}) aufgeh", full)
        if mm:
            m["drop_at"] = int(mm.group(1)) * 60 + int(mm.group(2))
        if plat == "tiktok":                              # Zahlenreihe unter „Veröffentlicht am“: ▶ ♡ 💬 ↗ 🔖
            pub = [t for t in text_lines(toks) if re.match(r"ver(ö|o)ffentlicht", ntext(t["t"]))]
            if pub:
                row = sorted([t for t in toks if is_num(t, "count") and 0 < yc(t) - yc(pub[0]) < 0.08], key=lambda t: t["x"])
                if len(row) >= 4:
                    r0 = [t for t in row if abs(yc(t) - yc(row[0])) < 0.012]
                    for k_, t in zip(("views", "likes", "comments", "shares", "saves"), r0):
                        v = parse_val(t["t"], "count")
                        if v is not None:
                            m.setdefault(k_, v)
        ret, endsec = read_curve(arr, toks, plat)
        if ret:
            it["ret"] = ret
            if endsec and not it["dur"]:
                it["dur"] = endsec
        # Vorschaubilder: zwischen Überschrift und Kurve bzw. oben im Kopf
        lines = text_lines(toks)
        heads = [t for t in lines if re.search(r"(so lange haben|beibehaltungsrate|deinem video an|interesse verloren|zuschauer\*innen das)", ntext(t["t"]))]
        l100 = [t for t in toks if ntext(t["t"]).replace(" ", "") == "100%"]
        if heads and l100:
            hb = max((t for t in heads if yc(t) < yc(l100[0])), key=lambda t: t["y"] + t["h"], default=None)
            if hb:
                th = thumb_of(blob_box(arr, 0.12, hb["y"] + hb["h"] + 0.004, 0.88, l100[0]["y"] - 0.006))
                if th:
                    it["thumbs"].append(th)
        if plat == "tiktok":
            ttl = [t for t in lines if ntext(t["t"]) == "videoanalysen"]
            pub = [t for t in lines if re.match(r"ver(ö|o)ffentlicht", ntext(t["t"]))]
            if ttl and pub and pub[0]["y"] > ttl[0]["y"]:
                th = thumb_of(blob_box(arr, 0.2, ttl[0]["y"] + ttl[0]["h"] + 0.01, 0.8, pub[0]["y"] - 0.004))
                if th:
                    it["thumbs"].append(th)
        if plat == "tiktok" and secs:                     # Länge steht auf dem Vorschaubild („16.94 Sek.“), nicht Ø-Wiedergabe
            inb = [v for t, v in secs for th in it["thumbs"] if th["box"][0] <= t["x"] + t["w"] / 2 <= th["box"][0] + th["box"][2]
                   and th["box"][1] <= yc(t) <= th["box"][1] + th["box"][3] + 0.01]
            cand = inb or [v for t, v in secs if v != m.get("avg_watch")]
            if cand:
                it["dur"], it["dur_exact"] = max(cand), True
        for th in it["thumbs"]:
            th["text"] = [x for x in th["text"] if not re.fullmatch(r"\d+[.,]\d+\s*sek\.?", ntext(x))]
        if m or it.get("ret") or it["thumbs"]:
            res["items"].append(it)
        return res, toks

    # Listen: eine Zeile pro Video
    if plat == "instagram":
        anchors = [t for t in toks if ntext(t["t"]) in ("aufrufe", "aufruf") and t["x"] > 0.6]
    else:
        anchors = [t for t in toks if "ansichten in den letzten" in ntext(t["t"])]
    anchors.sort(key=yc)
    for i, a in enumerate(anchors):
        it = {"m": {}, "thumbs": [], "dur": None, "dur_exact": False, "posted": None, "post_tol": None, "title": ""}
        if plat == "instagram":
            num = [t for t in toks if is_num(t, "count") and t["x"] > 0.6 and 0 < yc(a) - yc(t) < 0.05]
            if not num:
                continue
            nv = max(num, key=yc)
            v = parse_val(nv["t"], "count")
            if v is not None:
                it["m"]["views"] = v
            lo = (yc(anchors[i - 1]) + 0.01) if i else nv["y"] - 0.06
            ttl = [t for t in toks if 0.12 < t["x"] < 0.6 and lo < yc(t) < yc(nv) + 0.012 and not is_num(t, "count")]
            if ttl:
                tl = min(ttl, key=lambda t: abs(yc(t) - yc(nv)))
                title = re.sub(r"\s*\d+\s*(std|min|tag|woche)\S*\.?$", "", tl["t"], flags=re.I).strip()
                it["title"] = title.rstrip(".… ")
                ag = age_of(tl["t"]) or age_of(" ".join(t["t"] for t in toks if abs(yc(t) - yc(tl)) < 0.01 and t["x"] > tl["x"]))
                if ag:
                    it["posted"], it["post_tol"] = res["t"] - ag[0], ag[1]
                cnt = sorted([t for t in toks if 0.12 < t["x"] < 0.6 and 0.005 < yc(t) - yc(tl) < 0.045], key=lambda t: t["x"])
                nums = []
                for t in cnt:
                    nums += [int(x) for x in re.findall(r"\d+", ntext(t["t"]).replace(".", ""))]
                if len(nums) == 4:
                    it["m"].update(likes=nums[0], comments=nums[1], reposts=nums[2], shares=nums[3])
                y_top, y_bot = tl["y"] - 0.035, yc(a) + 0.035
                th = thumb_of(blob_box(arr, 0.02, max(0, y_top), max(0.1, tl["x"] - 0.01), min(1, y_bot), thr=14))
                if th:
                    it["thumbs"].append(th)
        else:
            v = parse_val(ntext(a["t"]).split(" ")[0], "count")
            if v is not None:
                it["m"]["views7d"] = v
            ttl = [t for t in toks if 0.25 < t["x"] < 0.9 and -0.07 < yc(a) - yc(t) < 0.075 and t is not a]
            above = sorted([t for t in ttl if yc(t) < yc(a)], key=yc)
            it["title"] = " ".join(t["t"] for t in above)[:120]
            below = [t for t in ttl if yc(t) > yc(a)]
            for t in below:
                ag = age_of(t["t"])
                if ag:
                    it["posted"], it["post_tol"] = res["t"] - ag[0], ag[1]
            y_top = (above[0]["y"] if above else a["y"]) - 0.01
            y_bot = max([yc(t) for t in below] + [yc(a)]) + 0.02
            th = thumb_of(blob_box(arr, 0.06, y_top, 0.3, y_bot, thr=14))
            if th:
                it["thumbs"].append(th)
        if it["m"]:
            res["items"].append(it)
    return res, toks
