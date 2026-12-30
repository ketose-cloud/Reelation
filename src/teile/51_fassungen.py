def rec_name(name):
    """Gestauchte Fassung (…_squash408.mp4) hat dieselben Schnitte wie das Original → dessen Rezept/Text."""
    # v2.19: auch …_squash1600x408 und nochmal Gesendetes (…_v2.mp4)
    return re.sub(r"(_squash[\dx]+)?(_v\d+)?\.mp4$", ".mp4", os.path.basename(str(name)))


def recipe_path(name):
    return os.path.join(TMP, "recipe_" + os.path.basename(name)[:-4] + ".json")


def save_recipe(name, rec):
    try:
        json.dump(rec, open(recipe_path(name), "w", encoding="utf-8"), ensure_ascii=False)
    except Exception as e:
        logline("Rezept nicht gespeichert: %r" % e)


# v2.10: „erste Runde brutal nice, Modus gewechselt, zurück – und Schnitt + Effekte waren ganz anders“. Jede Fassung
# eines Videos (Rezept = Schnitte + Seed + Look) kommt vor dem Neu-Rendern in einen Verlauf. Zurück auf einen Schnitt-Stil,
# den das Video schon hatte → genau diese Schnitte wieder; „Frühere Fassungen“ holt jede alte Fassung 1:1 zurück.
HIST_MAX = 8


def hist_path(name):
    return os.path.join(TMP, "hist_" + os.path.basename(name)[:-4] + ".json")


def wirk_titel(o, davor=""):
    """„Datamosh am Drop“, „Mix“ oder nichts – für Verlauf und Meldungen."""
    m = o.get("mosh")
    if m not in MOSH_STUFEN:
        return ""
    return davor + (("Effekte" if (o.get("wirk") or {}).get("hand") else "Mix") if m == "mix" else WIRK_NAMEN[(wirk_wahl(o.get("wirk")) or ("mosh",))[0]] + " " + MOSH_STUFEN[m])


def hist_sig(rec):
    t = (rec.get("o") or {}).get("_tausch")              # v2.56: getauschte Einstellungen sind eine eigene Fassung
    m = (rec.get("o") or {}).get("mosh")                 # v2.71: Datamosh auch
    w = wirk_wahl((rec.get("o") or {}).get("wirk"))
    return [rec.get("seed"), rec.get("look"), rec.get("cut") or "normal"] + ([t] if t else []) + (["mosh " + m + (" %s/%s" % w if w else " %s" % zlib.crc32(json.dumps(((rec.get("o") or {}).get("wirk") or {}).get("p") or []).encode()) if m == "mix" else "")] if m else [])


def hist_id(rec):
    return "%08x" % zlib.crc32(json.dumps(hist_sig(rec)).encode())


# v2.12: Videos von vor v2.10 – beim ersten Rendern lief der Zufall anders als bei jedem „neuen Look“ danach (match_order
# mischte mit demselben rnd, „avoid“ kam aus intros.json). Die erste Fassung lässt sich trotzdem genau nachbauen: log.txt
# sagt, welche Übergänge/Akzente/Tempo-Rampen sie hatte → die paar möglichen Zufalls-Zustände durchprobieren (nur planen,
# nicht rendern), bis dasselbe herauskommt. Gefunden → steht im Rezept (`_pre`, `_avoid`), jeder Look-Wechsel passt dazu.
_LEGACY = {}


def first_render_log(name):
    """Was beim allerersten Rendern von `name` im Protokoll steht: Look + Übergänge/Akzente/Tempo-Rampe."""
    try:
        with open(LOGFILE, encoding="utf-8", errors="replace") as f:
            lines = [ln.rstrip("\n")[20:] for ln in f]
    except OSError:
        return None
    end = next((i for i, ln in enumerate(lines) if ln == "Fertig: " + name), None)
    if end is None:
        return None
    beg = next((i for i in range(end, -1, -1) if lines[i].startswith("=== NEUES VIDEO ===")), None)
    if beg is None or any(ln.startswith("Fertig: ") for ln in lines[beg:end]):
        return None                                      # mehrere Varianten in einem Durchgang → nicht eindeutig
    blk = lines[beg:end]
    look = None
    for ln in blk:
        m = re.search(r"Schnitt: .* · Look: (.+)$", ln)
        if m:
            look = next((k for k, v in LOOK_NAMES.items() if v == m.group(1).strip()), None)
    keep = [ln for ln in blk if re.match(r"  (\d+ Übergänge|Akzente auf dem Beat|Tempo-Rampe): ", ln)]
    return {"look": look, "lines": keep}


def legacy_fix(name, rec):
    """Zufalls-Zustand der ersten Fassung eines alten Videos finden → {pre, avoid, look} oder None."""
    o = rec.get("o") or {}
    if "_avoid" in o or rec.get("vi") or o.get("mode") == "eins":
        return None
    key = (name, rec.get("seed"), json.dumps(rec.get("picks"), sort_keys=True)[:4000])
    if key in _LEGACY:
        return _LEGACY[key]
    res = None
    try:
        fr = first_render_log(name)
        if fr and all(os.path.isfile(s_["path"]) for s_ in rec["sources"]):
            look = fr["look"] or rec["look"]
            got = []

            class _Dry:
                id = "dry"

                def say(self, msg, *a):
                    got.append(msg)
            n = len(rec["picks"])
            pres = [1, 2, 3] if o.get("match", True) and n > 2 else [0]
            for pre in pres:
                for av in [None] + list(EDGE_KINDS):
                    srcs = json.loads(json.dumps(rec["sources"]))
                    picks = [dict(p, c=srcs[p["c"]]) for p in json.loads(json.dumps(rec["picks"]))]
                    del got[:]
                    render_variant(_Dry(), picks, rec["W"], rec["H"], dict(o, _avoid=av, _pre=pre), rec["terms"], rec["chaos"],
                                   rec["stamp"], 0, 1, look, rec["style"], "", seed=rec.get("seed"), dry=True)
                    if [g for g in got if re.match(r"  (\d+ Übergänge|Akzente auf dem Beat|Tempo-Rampe): ", g)] == fr["lines"]:
                        res = {"pre": pre, "avoid": av, "look": look}
                        break
                if res:
                    break
    except Exception as e:
        logline("Erste Fassung nicht nachbaubar (%s): %r" % (name, e))
        res = None
    _LEGACY[key] = res
    return res


def hist_list(name):
    """Frühere Fassungen fürs Menü (neueste zuerst), ohne die, die gerade zu sehen ist."""
    cur = load_json(recipe_path(name), None)
    out = []
    fx = legacy_fix(name, cur) if cur else None
    if fx:
        out.append({"id": "first", "look": LOOK_NAMES.get(fx["look"], fx["look"]), "cut": CUT_NAMES.get(cur.get("cut") or "normal"),
                    "t": "Erste", "n": len(cur.get("picks") or [])})
    for e in reversed(load_json(hist_path(name), [])):
        r = e.get("rec") or {}
        if cur and hist_sig(r) == hist_sig(cur):
            continue
        out.append({"id": e.get("id"), "look": LOOK_NAMES.get(r.get("look"), r.get("look")) + wirk_titel(r.get("o") or {}, " · "),
                    "cut": CUT_NAMES.get(r.get("cut") or "normal", r.get("cut")), "t": time.strftime("%H:%M", time.localtime(e.get("t") or 0)),
                    "n": len(r.get("picks") or [])})
    return out


def hist_push(name, rec, drop_id=None):
    h = [e for e in load_json(hist_path(name), []) if e.get("sig") != hist_sig(rec) and e.get("id") != drop_id]
    h.append({"id": hist_id(rec), "t": time.time(), "sig": hist_sig(rec), "rec": rec})
    try:
        save_json(hist_path(name), h[-HIST_MAX:])
    except Exception as e:
        logline("Verlauf nicht gespeichert: %r" % e)


def relook(job):
    """Gleiche Clips, gleicher Song – nur neuer Look (gleiche Schnitte) oder neuer Schnitt."""
    name = os.path.basename(job.opts["_relook"])
    rec = load_json(recipe_path(name), None)
    if not rec:
        raise UserError("Zu diesem Video fehlen die Bau-Infos – bitte einmal neu bauen.")
    old = json.loads(json.dumps(rec))
    hist = load_json(hist_path(name), [])
    want, ent = job.opts.get("restore"), None
    first = want == "first"
    if first:
        want = None
        if not legacy_fix(name, rec):
            raise UserError("Die erste Fassung lässt sich nicht mehr nachbauen.")
    if want:
        ent = next((e for e in hist if e.get("id") == want), None)
        if not ent:
            raise UserError("Diese Fassung ist nicht mehr gespeichert.")
    elif (job.opts.get("cut") in CUTS and job.opts.get("cut") != (rec.get("cut") or "normal") and not job.opts.get("remix") and not job.opts.get("keep")
          and rec["o"].get("mode") != "eins"):
        ent = next((e for e in reversed(hist) if ((e.get("rec") or {}).get("cut") or "normal") == job.opts["cut"]), None)
    if ent:                                              # alte Fassung: ihre Schnitte, ihr Seed (= ihre Übergänge/Kamera)
        er = ent["rec"]
        if not all(os.path.isfile(s_["path"]) for s_ in er["sources"]):
            raise UserError("Die Clips dieser Fassung sind nicht mehr da.")
        o_keep = rec["o"]
        rec = dict(er, o=dict(o_keep, cut=er.get("cut") or "normal",
                              **{k: (er.get("o") or {}).get(k) for k in ("_avoid", "_pre", "_fx", "_fxr", "_tausch", "trans")}))
        if want:
            for k in ("mosh", "wirk", "_passt"):
                rec["o"][k] = (er.get("o") or {}).get(k)
        else:
            mix_frei(rec["o"])
            rec["look"] = old["look"]                    # nur der Schnitt kommt zurück, dein aktueller Look bleibt
    if job.opts.get("fxaus") is not None:                # „Keine Effekte“: der nächste neue Schnitt kommt ohne Vorschläge
        rec["o"]["fxaus"] = 1 if job.opts["fxaus"] else 0
    mosh = job.opts.get("mosh")                          # v2.71: None = bleibt, wie es ist
    if mosh is not None:
        vorher = rec["o"].get("wirk") if rec["o"].get("mosh") in ("passt", "mix") and rec["o"].get("mosh") == mosh else None
        rec["o"]["mosh"] = mosh if mosh in MOSH_STUFEN else None
        w = wirk_wahl(job.opts.get("wirk"))              # v2.73: welcher Effekt; nichts = Datamosh
        rec["o"]["wirk"] = {"a": w[0], "c": w[1]} if w and rec["o"]["mosh"] else None
        rec["o"]["_passt"] = 2                           # v2.91: ab hier zählen Bild und Song
        if rec["o"]["mosh"] == "mix":                    # v2.94: „alt“ = was die Vorschläge davor hatten
            x = job.opts.get("wirk") if isinstance(job.opts.get("wirk"), dict) else {}
            rec["o"]["wirk"] = dict({k: v for k, v in (vorher or {}).items() if k in ("sig", "alt")}, auto=max(0, int(x.get("auto") or 0)))
            if x.get("p"):                               # v2.95: selbst gesetzte Punkte
                rec["o"]["wirk"].update(hand=1, sig=None, p=punkt_rezept(x["p"], sum(int(round(p["L"] * 30)) for p in rec["picks"])))
        if rec["o"]["mosh"] == "passt":
            x = job.opts.get("wirk") if isinstance(job.opts.get("wirk"), dict) else {}
            n = max(0, int(x.get("auto") or 0))
            rec["o"]["wirk"] = dict({k: v for k, v in (vorher or {}).items() if k in ("sig", "reihe")} if n else {}, auto=n)
    tausch = job.opts.get("tausch") or []
    if tausch:
        if not _tausch_rez(name):
            raise UserError("Bei diesem Video geht das nicht – einmal „Neu mischen“, dann schon.")
        tausch_anwenden(rec, tausch)
        rec["o"]["_tausch"] = zlib.crc32(json.dumps([[p["c"], p["start"]] for p in rec["picks"]]).encode())
    sources = rec["sources"]
    if not all(os.path.isfile(s_["path"]) for s_ in sources):
        raise UserError("Die Clips dazu sind nicht mehr da – bitte neu bauen.")
    o = rec["o"]
    m = load_json(base_paths(os.path.join(OUT, name))[1], {})
    o["captions"], o["capstyle"], o["lofi"] = m.get("captions") or [], m.get("capstyle") or {}, m.get("lofi") or o.get("lofi") or "leicht"
    if o.get("song") and not os.path.isfile(o["song"].get("path") or ""):
        raise UserError("Der Song dazu ist nicht mehr da.")
    farben_warten(job, [s_["path"] for s_ in sources])
    look = job.opts.get("look") if job.opts.get("look") in LOOK_NAMES else rec["look"]
    if not ent and "_avoid" not in o:                    # altes Video (vor v2.10): Zufall wie beim ersten Rendern
        fx = legacy_fix(name, rec)
        o["_avoid"], o["_pre"] = (fx["avoid"], fx["pre"]) if fx else (None, 0)
        if first:
            look = fx["look"]
    style, chaos, cut = rec["style"], rec["chaos"], rec.get("cut") or "normal"
    picks = [dict(p, c=sources[p["c"]]) for p in rec["picks"]]
    newcut = None if ent else job.opts.get("cut")
    remix = bool(job.opts.get("remix")) and not ent
    if remix and newcut not in CUTS:
        newcut = cut if cut in CUTS else "normal"
    fresh = remix or (newcut in CUTS and newcut != cut)     # neuer Schnitt → neue Clips, neue Übergänge, neue Kamera
    fest = []
    if fresh and not o.get("fertig"):
        einer = o.get("mode") == "eins"                  # v3.1: ein Clip = andere Stelle daraus
        if einer:
            fx = "off"
        else:
            style, fx = CUTS[newcut]
        chaos = {"on": "on", "light": "light"}.get(fx, 0)
        fest = [] if einer else mix_behalten(rec, job.opts.get("keep") or [])
        for q in rec["picks"]:
            q.pop("keep", None)
        for _, _, ps in fest:                            # mix_frei() liest hier, auf welchen Clips Effekte stehen bleiben
            for q in ps:
                rec["picks"][q["rzi"]]["keep"] = 1
        cut = o["cut"] = newcut
        o.pop("_tausch", None)
        mix_frei(o, [dict(p, path=sources[p["c"]]["path"]) for p in rec["picks"]])
        total = sum(p["L"] for p in picks)
        for s_ in sources:
            neu_ = "wack" not in s_
            if neu_ and os.path.isfile(s_["path"]):   # v3.2: Video von vorher – Schnitte im Clip und Bewegung neu messen
                cu, wa = [], []
                act = measure_activity(s_["path"], s_.get("crop"), cuts_out=cu, wackel_out=wa)
                if act:
                    s_.update(act=act, cuts=ohne_zoom(cu, s_.get("zooms")), wack=wa)
            # v2.59: Video von vor v2.58 – der Zoom wurde nie gesucht; v2.61: gemerkte „Zooms“ in Stock-Clips fallen weg
            if "zooms" not in s_ or (s_["zooms"] and not str(s_.get("id") or "").startswith("own_")):
                zoom_messen(s_, job)
            if neu_:
                ende_ab(s_, job)
            s_["last"], s_["usedw"] = None, []
        rnd = random.Random()
        grid = beat_grid(o.get("song"), total)
        bpm = grid["bpm"] if grid else (float(o.get("bpm") or 0) or 120)
        drop = float(o.get("drop") or 0) if str(o.get("drop") or "").replace(".", "", 1).isdigit() else 0
        intro = pick_intro(rnd, total, style, len(sources))
        vorher = mix_folge([dict(p, path=sources[p["c"]]["path"]) for p in rec["picks"]])
        say_wishes(job, sources, set_wishes(sources, clean_caps(m.get("captions"))), True)
        picks = plan_best(sources, total, style, bpm, bool(o.get("slowmo")), fx == "on", rnd, snap_drop(drop, grid), intro,
                          grid, cap_starts(o), job, kraft=song_kraft(os.path.join(SONGS, os.path.basename(str(o["song"]["id"]))),
                                                                     float(o["song"].get("start") or 0), total) if (o.get("song") or {}).get("id") else None, alt=vorher)
        if fest:
            picks = mix_einsetzen(picks, fest, sources, rnd)
            job.say("  %d %s stehen" % (len(fest), "Clip bleibt" if len(fest) == 1 else "Clips bleiben"))
        say_intro(job, picks)
        job.say("%s: %s · Look: %s" % ("Neu gemischt" if remix else "Neuer Schnitt", CUT_NAMES[cut], LOOK_NAMES.get(look, look)), 5)
    elif tausch:
        job.say("%d %s getauscht – der Rest bleibt" % (len(tausch), "Einstellung" if len(tausch) == 1 else "Einstellungen"), 5)
    elif mosh is not None and not want and not ent and not first and look == old["look"]:
        job.say("%s (gleiche Schnitte)" % (wirk_titel(rec["o"]) or "Effekt aus"), 5)
    elif first:
        job.say("Erste Fassung zurück (aus dem Protokoll nachgebaut): %s · %s" % (CUT_NAMES.get(cut, cut), LOOK_NAMES.get(look, look)), 5)
    elif want:
        job.say("Frühere Fassung zurück: %s · %s (gleiche Schnitte und Effekte wie damals)" % (CUT_NAMES.get(cut, cut), LOOK_NAMES.get(look, look)), 5)
    elif ent:
        job.say("Schnitt „%s“ wie vorhin (gemerkt) · Look: %s – für einen neuen Schnitt: 🎲 Neu mischen"
                % (CUT_NAMES.get(cut, cut), LOOK_NAMES.get(look, look)), 5)
    else:
        job.say("Neuer Look: %s (gleiche Schnitte)" % LOOK_NAMES.get(look, look), 5)
    job.rec_sources = sources
    job.rec_sources_idx = {id(s_): i for i, s_ in enumerate(sources)}
    final = os.path.join(OUT, name)
    o["cut"] = cut
    render_variant(job, picks, rec["W"], rec["H"], o, rec["terms"], chaos, rec["stamp"], rec["vi"], 1, look, style, "",
                   seed=None if fresh else rec.get("seed"), plan=None if fresh else rec.get("plan"))
    if job.file and job.file != name and os.path.isfile(hist_path(name)):
        os.replace(hist_path(name), hist_path(job.file))    # Name hat sich geändert → Verlauf zieht mit
    hist_push(job.file or name, old, drop_id=ent.get("id") if ent else None)
    if job.file != name and os.path.isfile(final):      # Name hat sich geändert (z. B. aus 3er-Variante) → altes weg
        drop_base(final)
        try:
            os.remove(final)
        except OSError:
            pass
    logline("NEU GERENDERT: %s → Look %s, Schnitt %s%s" % (name, look, cut, " (%d getauscht)" % len(tausch) if tausch else " (erste Fassung, nachgebaut)" if first else " (frühere Fassung)" if want else " (gemerkter Schnitt)" if ent else ""))


def look_previews(name, bilder=True):
    """Dein Material in jedem Look – zum Ausprobieren, bevor neu gerendert wird. v2.9: neben dem Standbild ein kurzer
    bewegter Ausschnitt (2,5 s, Viertel-Auflösung), weil man Korn, Flackern und Unschärfe nur in Bewegung beurteilen kann.
    v2.97: bilder=False = nur die Angaben zum Video, sofort. Gerechnet wird erst, wenn der Reiter „Look“ aufgeht."""
    rec = load_json(recipe_path(name), None)
    if not rec or "W" not in rec:                            # v2.78: Tech-Videos haben ein Rezept ohne Schnitte und Looks
        return None
    W, H = rec["W"], rec["H"]
    w, h = (W // 4) // 2 * 2, (H // 4) // 2 * 2
    p = max(rec["picks"], key=lambda q: q["L"])
    src = rec["sources"][p["c"]]
    if bilder and not os.path.isfile(src["path"]):
        return None
    t = p["start"] + min(p["L"] * p["speed"] * 0.4, 2.0)
    key = zlib.crc32((name + str(t)).encode()) % 10 ** 8
    out = {}

    vids = {}
    clip_len = max(1.2, min(2.5, p["L"] * p["speed"]))

    def one(lk):
        f = os.path.join(TMP, "lp_%d_%s.jpg" % (key, lk))
        if not os.path.isfile(f):
            vf = seg_filter(w, h, 1.0, 1.0, lk, 0, random.Random(7), False, src.get("crop"), subj={})
            try:
                run_ff(["-ss", "%.2f" % t, "-i", src["path"], "-vf", vf, "-frames:v", "1", "-q:v", "3", f])
            except Exception as e:
                logline("Look-Vorschau %s: %s" % (lk, str(e)[-200:]))
                return
        out[lk] = os.path.basename(f)
        v = os.path.join(TMP, "lp_%d_%s.mp4" % (key, lk))
        if not os.path.isfile(v):
            vf = seg_filter(w, h, clip_len, 1.0, lk, 0, random.Random(7), False, src.get("crop"), subj={})
            try:
                run_ff(["-ss", "%.2f" % p["start"], "-i", src["path"], "-t", "%.2f" % clip_len, "-vf", vf, "-an", "-r", "24",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", v])
            except Exception as e:
                logline("Look-Vorschau (bewegt) %s: %s" % (lk, str(e)[-200:]))
                return
        vids[lk] = os.path.basename(v)
    if bilder:
        with ThreadPoolExecutor(4) as ex:
            list(ex.map(one, ["orig"] + PICK_LOOKS))
    m = load_json(base_paths(os.path.join(OUT, name))[1], {})
    return {"look": rec["look"], "cut": rec.get("cut") or "normal", "mode": rec["o"].get("mode"), "fmt": rec["o"].get("format") or "", "ganz": bool(rec["o"].get("fertig")), "schnitt": bool((rec["o"].get("fertig") or {}).get("schnitt")),
            "clips": sorted({p["roh"][0] for p in rec.get("picks") or [] if p.get("roh")}), "mosh": rec["o"].get("mosh") or "aus", "wirk": rec["o"].get("wirk") or None, "wo": rec["o"].get("_wo") or [], "zeilen": [[round(c[1], 2), round(c[2], 2), c[0]] for c in clean_caps(m.get("captions"))],
            "lofi": m.get("lofi") or "aus", "ratio": "%d/%d" % (W, H),
            "zl": m.get("captions") or m.get("captions_aus") or [],
            "caps": bool(clean_caps(m.get("captions"))), "capstyle": m.get("capstyle") or {}, "hist": hist_list(name),
            "looks": [{"key": k, "name": LOOK_NAMES.get(k, k), "img": "/lp/" + out[k] if k in out else "",
                       "vid": ("/lp/" + vids[k]) if k in vids else ""} for k in ["orig"] + PICK_LOOKS if k in out or not bilder]}


def _finish_build(job, picks):
    used =list(load_json(USED, [])) + [p["c"]["id"] for p in picks]
    save_json(USED, used[-3000:])
