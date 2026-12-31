# v2.18 – Bericht 21:31: „ich weiß gar nicht, wo der die Videos speichert, die nicht benutzt wurden … nach jeder Session
# die etwas älteren wegmachen“. Beim Start (und per Knopf in den Einstellungen): nicht gesendete Videos, die älter als
# KEEP_DAYS sind, gehen in den Papierkorb (wiederherstellbar). Heruntergeladene Clips, die KEIN noch vorhandenes Video
# braucht und die CLIP_KEEP_DAYS nicht benutzt wurden, und alte Vorschau-/Zwischendateien werden gelöscht (lädt bei Bedarf neu).
# Rezepte, Text/Stil-Dateien, Song-Gedächtnis, Statistik und Quellenlisten bleiben (klein, für Lernen/Statistik).
KEEP_DAYS = 3
CLIP_KEEP_DAYS = 14


def to_trash(path):
    """In den Papierkorb (Mac, mit „Zurücklegen“), sonst löschen. Gibt die frei gewordenen Bytes zurück."""
    try:
        n = os.path.getsize(path)
    except OSError:
        return 0
    if sys.platform == "darwin":
        try:
            from Foundation import NSFileManager, NSURL
            ok = NSFileManager.defaultManager().trashItemAtURL_resultingItemURL_error_(NSURL.fileURLWithPath_(path), None, None)
            if (ok[0] if isinstance(ok, tuple) else ok) and not os.path.exists(path):
                return n
        except Exception:
            pass
        try:
            trash = os.path.expanduser("~/.Trash")
            dst = os.path.join(trash, os.path.basename(path))
            if os.path.exists(dst):
                dst = "%s %s%s" % (dst[:-4], time.strftime("%H-%M-%S"), dst[-4:])
            shutil.move(path, dst)
            return n
        except Exception:
            pass
    try:
        os.remove(path)
        return n
    except OSError:
        return 0


def _old(p, days, now):
    try:
        st = os.stat(p)
        return now - max(st.st_mtime, st.st_atime if days > 5 else 0) > days * 86400
    except OSError:
        return False


def cleanup_files(say=None):
    """Räumt auf (siehe KEEP_DAYS). Gibt {videos, clips, tmp, freed} zurück."""
    now, res = time.time(), {"videos": 0, "clips": 0, "tmp": 0, "freed": 0}
    if any(j.state == "running" for j in JOBS.values()):
        return res
    vids = [f for f in (os.listdir(OUT) if os.path.isdir(OUT) else []) if f.endswith(".mp4")]
    for f in vids:
        p = os.path.join(OUT, f)
        if _old(p, KEEP_DAYS, now):
            b = to_trash(p)
            if b:
                res["videos"] += 1
                res["freed"] += b
                drop_base(p, keep_meta=True)
    alive = {f for f in (os.listdir(OUT) if os.path.isdir(OUT) else []) if f.endswith(".mp4")}
    need = set()
    # v2.19: gesendete Videos der letzten Tage bleiben im Verlauf und lassen sich neu rendern → ihre Clips bleiben auch (v3.17: und ihr Bild ohne Text)
    alive |= {g for t, n in sent_videos() if now - t < KEEP_DAYS * 86400 for g in (n, rec_name(n))}
    for f in alive:
        rec = load_json(recipe_path(rec_name(f)), None) or {}
        for s_ in rec.get("sources") or []:
            if s_.get("path"):
                need.add(os.path.abspath(s_["path"]))
    for f in (os.listdir(TMP) if os.path.isdir(TMP) else []):
        p = os.path.join(TMP, f)
        if not f.endswith((".mp4", ".jpg", ".png", ".wav")) or os.path.abspath(p) in need:
            continue
        if (f.startswith(("base_", "ohne_")) and f[5:] in alive) or not _old(p, 1, now):
            continue
        try:
            b = os.path.getsize(p)
            os.remove(p)
            res["tmp"] += 1
            res["freed"] += b
        except OSError:
            pass
    res["freed"] += stuecke_putzen()
    for f in os.listdir(motor_dir()):                   # v2.51: Masken und Text-Bilder des Motors (werden bei Bedarf neu gerechnet)
        p = os.path.join(motor_dir(), f)
        if f.startswith(("m_", "t_", "roh_", "mosh_")) and _old(p, KEEP_DAYS, now):
            shutil.rmtree(p, ignore_errors=True) if os.path.isdir(p) else os.remove(p)
    for f in (os.listdir(CLIPS) if os.path.isdir(CLIPS) else []):
        p = os.path.join(CLIPS, f)
        if os.path.abspath(p) in need or not os.path.isfile(p) or not _old(p, CLIP_KEEP_DAYS, now):
            continue
        try:
            b = os.path.getsize(p)
            os.remove(p)
            res["clips"] += 1
            res["freed"] += b
        except OSError:
            pass
    if res["videos"] or res["clips"] or res["tmp"]:
        logline("AUFGERÄUMT: %d alte Videos in den Papierkorb, %d Clips, %d Zwischendateien – %.1f GB frei"
                % (res["videos"], res["clips"], res["tmp"], res["freed"] / 1e9))
    return res


def noch_gebraucht():
    """Dateien, auf die Rezepte lebender Videos zeigen (auch gesendete der letzten Tage): Clips und Song."""
    need, vids = set(), {f for f in (os.listdir(OUT) if os.path.isdir(OUT) else []) if f.endswith(".mp4")}
    for f in vids | {n for t, n in sent_videos() if time.time() - t < KEEP_DAYS * 86400}:
        rec = load_json(recipe_path(rec_name(f)), None) or {}
        song = (rec.get("o") or {}).get("song") or {}
        for p in [s_.get("path") for s_ in rec.get("sources") or []] + [song.get("path")]:
            if p:
                need.add(os.path.abspath(p))
        if song.get("id"):
            need.add(os.path.abspath(os.path.join(SONGS, os.path.basename(str(song["id"])))))
    return need


def aufnahmen_weg(behalten):
    """v3.16 („sobald man das nächste Video anfängt, dann irgendwie wieder löscht“): Arbeitskopien früherer Schnittstudio-Projekte in den Papierkorb.
    Nur was wirklich im Schnittstudio lag (dort entsteht der Filmstreifen), nie das aktuelle Projekt und nichts, was ein vorhandenes Video noch braucht.
    Originale kennt diese Funktion gar nicht. Der Songtext bleibt: Er hängt am Dateinamen und ist beim nächsten Laden wieder da."""
    bleibt = {os.path.basename(str(x)) for x in behalten or [] if x}
    if not any(os.path.isfile(os.path.join(SONGS, x)) for x in bleibt):
        return {"weg": [], "frei": 0}                    # ohne aktuelles Projekt nie aufräumen
    if any(j.state == "running" for j in JOBS.values()):
        return {"weg": [], "frei": 0, "warten": 1}
    need, weg, frei = noch_gebraucht(), [], 0
    for f in sorted(os.listdir(SONGS)):
        sid = f[:-5]
        rec = os.path.join(SONGS, sid)
        if not f.endswith(".json") or f.endswith((".beats.json", ".ton.json")) or sid in bleibt or not os.path.isfile(rec) \
                or os.path.abspath(rec) in need or not load_json(rec + ".json", {}).get("mini") \
                or not (os.path.isfile(rec + ".strip2.jpg") or os.path.isfile(rec + ".strip.jpg")):
            continue
        b = to_trash(rec)
        if not b:
            continue
        weg.append(sid)
        frei += b
        if os.path.isfile(rec + ".stimme.wav"):          # von dir geladene Gesangsspur: auch nur in den Papierkorb
            frei += to_trash(rec + ".stimme.wav")
        for e in (".json", ".thumb.jpg", ".strip.jpg", ".strip2.jpg", ".preview.wav", ".ton.json", ".beats.json"):
            try:
                frei += os.path.getsize(rec + e)
                os.remove(rec + e)
            except OSError:
                pass
    if weg:
        logline("AUFGERÄUMT: %d alte Import-Kopien vom Schnittstudio in den Papierkorb, %.2f GB: %s" % (len(weg), frei / 1e9, ", ".join(weg)))
    return {"weg": weg, "frei": frei}


def sent_videos(limit=40):
    """v2.19: Gesendete Videos (im iCloud-Ordner), die hier gebaut wurden (es gibt ein Rezept) – neueste zuerst.
    Bericht 10.12.: „da sind die letzten Videos nicht drin“ – gesendete lagen nicht mehr in videos/ und fehlten im Verlauf."""
    d = export_dir()
    if d == OUT or not os.path.isdir(d):
        return []
    out = []
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if f.endswith(".mp4") and os.path.isfile(p) and os.path.isfile(recipe_path(rec_name(f))):
            try:
                out.append((os.path.getmtime(p), f))
            except OSError:
                pass
    return sorted(out, reverse=True)[:limit]


def video_path(name):
    """Wo liegt das Video? Erst videos/, dann der iCloud-Ordner (gesendet). None, wenn nirgends."""
    name = os.path.basename(name or "")
    for d in (OUT, export_dir()):
        p = os.path.join(d, name)
        if name.endswith(".mp4") and os.path.isfile(p):
            return p
    return None


def storage_info():
    def size(d, ext=None):
        n = c = 0
        for f in (os.listdir(d) if os.path.isdir(d) else []):
            p = os.path.join(d, f)
            if os.path.isfile(p) and (not ext or f.endswith(ext)):
                n += os.path.getsize(p)
                c += 1
        return n, c
    v, vc = size(OUT, ".mp4")
    cl, cc = size(CLIPS)
    t = size(TMP)[0] + size(STUECKE)[0]
    ow = sum(os.path.getsize(os.path.join(OWN, e["file"])) for e in own_list() if os.path.isfile(os.path.join(OWN, e["file"])))
    return {"videos": v, "videos_n": vc, "clips": cl, "clips_n": cc, "tmp": t, "own": ow, "own_n": len(own_list()), "keep_days": KEEP_DAYS,
            "clip_days": CLIP_KEEP_DAYS, "folder": HOME}


def drop_base(video, keep_meta=False):
    """Basis-Video (+ Text/Stil-Datei) löschen. keep_meta: die kleine Datei mit Text, Stil und Lo-Fi bleibt –
    v2.6: nach dem Senden kam beim Neu-Rendern sonst kein Text mehr (die Datei war mit weg)."""
    base, meta = base_paths(video)
    for f in [base, ohne_path(video)] + ([] if keep_meta else [meta]):
        try:
            os.remove(f)
        except OSError:
            pass
