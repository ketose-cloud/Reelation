# ---------------------------------------------------------------- Fertiges Video, nicht schneiden (v3.0)
# Für Aufnahmen, die schon fertig sind (Bildschirmaufnahme mit Webcam zum Beispiel): Bild, Ton und Länge bleiben, dazu kommen nur Text, Effekte und
# Look. Das Rezept hat eine einzige Einstellung über das ganze Video, deshalb laufen Look, Effekte, Text und Verlauf wie bei jedem anderen Video.
FERTIG_MAX = 600.0
FERTIG_LANG = 1920


def fertig_mass(w, h):
    """Größe des Ergebnisses: wie das Original, höchstens 1920 auf der langen Seite, gerade Zahlen."""
    k = min(1.0, FERTIG_LANG / float(max(w, h)))
    return even(w * k), even(h * k)


def build_fertig(job):
    o = job.opts
    sid = os.path.basename(str((o.get("fertig") or {}).get("id") or ""))
    path = os.path.join(SONGS, sid)
    if not sid or not os.path.isfile(path):
        raise UserError("Dein Video ist nicht mehr da. Bitte nochmal reinziehen.")
    m = media_probe(path)
    if not m:
        raise UserError("Das Video lässt sich nicht lesen.")
    w, h, dur, _, rot = m
    if rot in (90, 270):
        w, h = h, w
    crop, said = fix_chain(path, None)                   # verzerrte Pixel und Zeilensprung trotzdem richtigstellen
    x = re.search(r"scale=trunc\(iw\*([\d.]+)", crop or "")
    W, H = fertig_mass(w * float(x.group(1)) if x else w, h)
    if dur > FERTIG_MAX:
        raise UserError("Das Video ist länger als 10 Minuten.")
    L = max(1, int(dur * 30 + 1e-3)) / 30.0
    name = os.path.splitext(str((o.get("fertig") or {}).get("name") or load_json(path + ".json", {}).get("name") or "video"))[0]
    job.say("Dein Video bleibt, wie es ist: %d × %d, %.1f s%s" % (W, H, L, " (%s)" % ", ".join(said) if said else ""), 20)
    src = {"path": path, "dur": dur, "crop": crop, "act": None, "cuts": [], "zooms": [], "term": name, "src": "Eigenes Video", "page": "Datei: " + name,
           "id": "fertig_" + re.sub(r"[^\w-]", "_", sid)[:60], "mixlook": "orig"}
    o.update(mode="eins", match=False, trans="off", drop=0, cut="normal", song={"id": sid, "path": path, "start": 0.0, "end": L, "name": name} if hat_ton(path) else None)
    pick = {"c": src, "path": path, "start": 0.0, "L": L, "need": round(L, 3), "speed": 1.0, "ganz": 1}
    job.rec_sources, job.rec_sources_idx = [src], {id(src): 0}
    job.rec_ctx = {"total": L, "bpm": 0, "drop": 0, "slowmo": False}
    look = o.get("look") if o.get("look") in LOOK_NAMES else "orig"
    o["lofi"] = o.get("lofi") if o.get("lofi") in LOFI else "aus"
    render_variant(job, [pick], W, H, o, [name], 0, time.strftime("%Y%m%d-%H%M%S"), 0, 1, look, "calm")


def hat_ton(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    return b"Audio:" in r.stderr
