class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_jpeg(self, b):
        self.send_response(200)
        self.send_header("Content-Type", "image/jpeg")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "max-age=3600")
        self.end_headers()
        self.wfile.write(b)

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def send_roh(self, b, art="application/octet-stream", merken=False):
        self.send_response(200)
        self.send_header("Content-Type", art)
        self.send_header("Content-Length", str(len(b)))
        if merken:
            self.send_header("Cache-Control", "max-age=86400")
        self.end_headers()
        self.wfile.write(b)

    def guard(self, token):
        """Nur Anfragen von dieser Seite selbst: Host muss localhost sein (gegen DNS-Rebinding),
        Befehle brauchen das geheime Token aus der Seite (gegen fremde Webseiten im selben Browser)."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        if host not in ("localhost", "127.0.0.1", "::1"):
            self.send_error(403)
            return False
        if token and self.headers.get("X-RG-Token") != TOKEN:
            self.send_json({"error": "Sicherheitsprüfung fehlgeschlagen – bitte die Seite neu laden (⌘R)."}, 403)
            return False
        return True

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            return json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except Exception:
            return {}

    def do_GET(self):
        if self.headers.get("X-RG-Token"):                  # die Oberfläche ist da (nicht nur die Versions-Abfrage beim Start)
            huelle_ok()
        u = urllib.parse.urlparse(self.path)
        if not self.guard(u.path in ("/api/config", "/api/insights", "/api/lyrics", "/api/stats")):
            return
        if u.path == "/":
            b = PAGE.replace("__TOKEN__", TOKEN).replace("__VERSION__", VERSION).replace("__FORMATS__", json.dumps(FORMATS, ensure_ascii=False)).replace(
                "__FONTS__", json.dumps({k: [v[0], "", v[2], v[3], v[4]] for k, v in FONTS.items()})).replace(
                "__FUNCWORDS__", json.dumps(sorted(FUNC_WORDS))).replace("__SATZAN__", json.dumps(sorted(SATZ_AN))).replace(
                "__SATZWEITER__", json.dumps(sorted(SATZ_WEITER))).replace("__SATZOFFEN__", json.dumps(sorted(SATZ_OFFEN))).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        elif u.path == "/api/config":
            self.send_json(load_json(CFG, {}))
        elif u.path == "/api/textstand":
            self.send_json(TEXT_STAND)
        elif u.path == "/api/status":
            j = JOBS.get(urllib.parse.parse_qs(u.query).get("id", [""])[0])
            if not j:
                return self.send_json({"state": "error", "error": "Unbekannter Auftrag", "log": [], "progress": 0})
            self.send_json({"state": j.state, "progress": round(j.progress, 1), "log": j.log[-40:],
                            "file": j.file, "files": j.files, "error": j.error, "result": j.result})
        elif u.path == "/api/beats":
            q = urllib.parse.parse_qs(u.query)
            self.send_json(beat_status((q.get("id") or [""])[0], bool(q.get("retry"))))
        elif u.path == "/api/stats":
            if not FP_BACKFILL["started"]:
                FP_BACKFILL["started"] = True
                threading.Thread(target=fp_backfill, daemon=True).start()
            self.send_json(stats_view())
        elif u.path.startswith("/stat/thumb/"):
            f = os.path.join(stat_dir("thumbs"), os.path.basename(urllib.parse.unquote(u.path[12:])))
            self.send_jpeg(open(f, "rb").read()) if f.endswith(".jpg") and os.path.isfile(f) else self.send_error(404)
        elif u.path.startswith("/shot/"):
            sid = re.sub(r"[^0-9a-f]", "", os.path.basename(u.path[6:]).split(".")[0])[:16]
            sh = load_json(os.path.join(stat_dir("shots"), sid + ".json"), None) if sid else None
            if not sh or not os.path.isfile(sh.get("path") or ""):
                return self.send_error(404)
            try:
                b = shot_crop(sh["path"], urllib.parse.parse_qs(u.query).get("b", [""])[0])
            except Exception:
                return self.send_error(404)
            self.send_jpeg(b)
        elif u.path == "/api/insights":
            try:
                self.send_json(build_insights())
            except Exception as e:
                logline("AUSWERTUNG FEHLER: %r" % e)
                self.send_json({"md": "Auswertung fehlgeschlagen: %s" % e, "conclusions": []})
        elif u.path == "/api/studio/ton":                 # v2.68: Song-Stelle in Stereo für Spektrum, Vektor und Pegel
            q = urllib.parse.parse_qs(u.query)
            try:
                self.send_roh(studio_ton((q.get("id") or [""])[0], float((q.get("a") or ["0"])[0]), float((q.get("b") or ["30"])[0])), "audio/wav")
            except Exception as e:
                logline("TECH Ton: %s" % str(e)[-300:])
                self.send_error(404)
        elif u.path == "/api/lyrics":
            q = urllib.parse.parse_qs(u.query)
            sid = os.path.basename((q.get("id") or [""])[0])
            try:
                a, e = float((q.get("start") or [0])[0]), float((q.get("end") or [0])[0])
            except ValueError:
                a, e = 0.0, 0.0
            r = lyrics_region(sid, a, e) if sid and e > a else {"lines": [], "covered": [], "frac": 0, "text": ""}
            r["learn"] = lyrics_bonds()
            r["wann"] = wann_da()
            self.send_json(r)
        elif u.path == "/api/related":
            q = (urllib.parse.parse_qs(u.query).get("q") or [""])[0].strip()[:60]
            self.send_json(related_terms(q, [], 6) if len(q) >= 3 else [])
        elif u.path == "/api/gleich":                    # v3.3: vergleicht er noch? (dann lädt das Fenster die Liste danach neu)
            self.send_json({"rechnet": GLEICH["rechnet"] or _GL_WACH.is_set(), "nr": GLEICH["nr"]})
        elif u.path == "/api/songs":
            if "1" not in urllib.parse.parse_qs(u.query).get("mini", []):
                return self.send_json(songs_liste())
            self.send_json(aufnahmen_liste())                # v2.27: Aufnahmen (Mini-Video) und Songs getrennt
        elif u.path == "/api/recstrip":                  # v2.30: Filmstreifen der Aufnahme (zum Stelle-Wählen)
            sid = os.path.basename(urllib.parse.parse_qs(u.query).get("id", [""])[0])
            rec = os.path.join(SONGS, sid)
            pr = media_probe(rec) if os.path.isfile(rec) else None
            if not pr:
                return self.send_json({"error": "Video nicht gefunden."})
            dur = pr[2]
            n, cols = int(max(12, min(240, round(dur * 2)))), 12   # v2.47: dichter (bis 2 Bilder/s), als Kachelbogen
            out = rec + ".strip2.jpg"
            if not os.path.isfile(out):
                try:
                    run_ff(["-i", rec, "-vf", "fps=%.5f,scale=-2:96,tile=%dx%d" % (n / max(0.5, dur), cols, -(-n // cols)), "-frames:v", "1", "-q:v", "5", out])
                except Exception as e:
                    logline("Filmstreifen: %s" % str(e)[-200:])
            self.send_json({"img": "/song/" + urllib.parse.quote(sid + ".strip2.jpg") if os.path.isfile(out) else "", "n": n, "cols": cols, "dur": dur, "ton": rec_ton(rec)})
        elif u.path == "/api/own":
            d, busy = own_inbox(), sorted(list(OWN_BUSY))    # erst busy lesen: was nicht mehr in Arbeit ist, steht sicher in der Liste
            fehler = [OWN_FEHLER.pop(0) for _ in range(len(OWN_FEHLER))]
            self.send_json({"clips": [own_clip(e) for e in own_list()], "busy": busy, "fehler": fehler,
                            "folder": d.replace(os.path.expanduser("~"), "~", 1)})
        elif u.path.startswith("/own/"):
            path = os.path.join(OWN, os.path.basename(urllib.parse.unquote(u.path[5:])))
            if not os.path.isfile(path):
                return self.send_error(404)
            self.serve_file(path)
        elif u.path == "/api/videos":
            # v2.19: auch gesendete (iCloud) – mit „sent“, neueste zuerst
            here = [(os.path.getmtime(os.path.join(OUT, f)), f, False) for f in os.listdir(OUT) if f.endswith(".mp4")]
            names, sent = {f for _, f, _ in here}, []
            for t, f in sent_videos():                   # gestaucht/nochmal gesendet: nur das neueste je Video
                if f not in names and rec_name(f) not in names:
                    names |= {f, rec_name(f)}
                    sent.append((t, f, True))
            self.send_json([{"f": f, "sent": s_} for _, f, s_ in sorted(here + sent, reverse=True)[:24]])
        elif u.path.startswith("/song/"):
            path = os.path.join(SONGS, os.path.basename(urllib.parse.unquote(u.path[6:])))
            if path.endswith(".thumb.jpg") and not os.path.isfile(path) and os.path.isfile(path[:-10]):
                try:                                     # Standbild für ältere Aufnahmen nachholen
                    pr_ = media_probe(path[:-10])
                    run_ff(["-ss", "%.2f" % ((pr_[2] if pr_ else 2) * 0.4), "-i", path[:-10], "-frames:v", "1", "-vf", "scale=720:-2",
                            "-q:v", "4", path])
                except Exception:
                    pass
            if not os.path.isfile(path):
                self.send_error(404)
                return
            self.serve_file(path)
        elif u.path.startswith("/motor/"):                 # v2.50: Testbild und Probe-Export des neuen Bildmotors
            t_ = re.fullmatch(r"/motor/(t_[0-9a-f]{14})/([\w.]+\.png)", u.path)
            if t_ and os.path.isfile(os.path.join(motor_dir(), t_.group(1), t_.group(2))):   # v2.51: Text-Ebenen, Masken, Film-Farben
                with open(os.path.join(motor_dir(), t_.group(1), t_.group(2)), "rb") as f_:
                    return self.send_roh(f_.read(), "image/png", True)
            if u.path == "/motor/maske":
                q_ = urllib.parse.parse_qs(u.query)
                p_ = maske_paket((q_.get("key") or [""])[0], [int(x) for x in (q_.get("i") or [""])[0].split(",") if x.isdigit()])
                return self.send_roh(p_) if p_ else self.send_error(404)
            if u.path == "/motor/kino.lut":
                return self.send_roh(motor_lut("kino"))
            if u.path == "/motor/wolken":
                np = lazy_import("numpy", ["numpy"])
                return self.send_roh(np.stack(_fx_wolken() + (np.ones((256, 256)),), -1).astype("<f4").tobytes())
            path = os.path.join(motor_dir(), os.path.basename(urllib.parse.unquote(u.path[7:])))
            self.serve_file(path) if path.endswith(".mp4") and os.path.isfile(path) else self.send_error(404)
        elif u.path == "/api/ping":
            global LAST_PING
            LAST_PING = time.time()
            self.send_json({"ok": True, "version": VERSION, "update": UPDATE["version"] if UPDATE["state"] == "ready" else ""})
        elif u.path == "/api/update":
            self.send_json(dict(UPDATE, current=VERSION, auto=RUN_AS_APP))
        elif u.path == "/api/storage":
            self.send_json(storage_info())
        elif u.path == "/api/appinfo":
            app = installed_app()
            self.send_json({"version": VERSION, "installed": bool(app), "path": app or "", "running_as_app": RUN_AS_APP,
                            "app_version": file_version(os.path.join(APP_DIR, "reelgen.py")) if app else "", "changelog": CHANGELOG})
        elif u.path == "/api/lookprev":
            f = os.path.basename(urllib.parse.parse_qs(u.query).get("file", [""])[0])
            try:
                r = look_previews(f if os.path.isfile(recipe_path(f)) else rec_name(f), bilder="nur=1" not in u.query)
            except Exception as e:
                logline("Look-Vorschau Fehler: %r" % e)
                r = None
            if not r:                                    # v2.27: Mini-Video – kein Rezept, aber Text-Stil lässt sich wechseln
                m = load_json(base_paths(f)[1], {})
                r = {"looks": [], "caps": bool(clean_caps(m.get("captions"))), "capstyle": m.get("capstyle") or {},
                     "mini": m.get("mini")}
            self.send_json(r)
        elif u.path == "/api/shots":                      # v2.56: Einstellungen des Videos (Leiste unter dem Bild)
            f = os.path.basename(urllib.parse.parse_qs(u.query).get("file", [""])[0])
            self.send_json(tausch_liste(f) if video_path(f) else {"shots": []})
        elif u.path.startswith("/stueck/"):
            f = os.path.join(STUECKE, os.path.basename(u.path))
            self.serve_file(f) if f.endswith(".mp4") and os.path.isfile(f) else self.send_error(404)
        elif u.path.startswith("/beispiel/"):             # v3.11: kleine Bilder der Effekte
            f = beispiel_bild(os.path.basename(u.path)[:-5])
            self.serve_file(f) if f else self.send_error(404)
        elif u.path.startswith("/lp/"):
            f = os.path.join(TMP, os.path.basename(u.path[4:]))
            if f.endswith(".mp4") and os.path.basename(f).startswith("lp_") and os.path.isfile(f):
                self.serve_file(f)
            elif f.endswith(".jpg") and os.path.isfile(f):
                b = open(f, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)
            else:
                self.send_error(404)
        elif u.path == "/api/finish_info":
            f = os.path.basename(urllib.parse.parse_qs(u.query).get("file", [""])[0])
            m = load_json(base_paths(os.path.join(OUT, f))[1], {})
            v = os.path.join(OUT, f)
            self.send_json({"lofi": m.get("lofi") or "aus", "lines": len(m.get("captions") or []), "stand": f + str(os.path.getmtime(v) if os.path.isfile(v) else 0),
                            "ohne": bool(bild_ohne_text(v))})
        elif u.path.startswith("/font/"):
            key = os.path.basename(u.path[6:])
            try:
                self.serve_file(font_path(key if key in FONTS else "anton"))
            except Exception:
                self.send_error(404)
        elif u.path.startswith("/v/"):
            path = urllib.parse.unquote(u.path[3:])      # v2.56: „ohne“ = ohne Text, den legt das Fenster live drüber
            path = bild_ohne_text(path) if "ohne=1" in u.query else video_path(path)
            if not path:
                self.send_error(404)
                return
            self.serve_file(path)
        else:
            self.send_error(404)

    def serve_file(self, path):
        size = os.path.getsize(path)
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        m = re.match(r"bytes=(\d*)-(\d*)", rng or "")
        if m:
            if m.group(1):
                start = int(m.group(1))
                if m.group(2):
                    end = min(int(m.group(2)), size - 1)
            elif m.group(2):
                start = max(0, size - int(m.group(2)))
            self.send_response(206)
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        else:
            self.send_response(200)
        self.send_header("Content-Type", "audio/wav" if path.endswith(".wav") else "image/webp" if path.endswith(".webp") else "font/ttf" if path.endswith((".ttf", ".otf")) else "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        try:
            with open(path, "rb") as f:
                f.seek(start)
                left = end - start + 1
                while left > 0:
                    chunk = f.read(min(1 << 16, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if not self.guard(True):
            return
        if u.path == "/api/shot":
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 40 * 1024 * 1024:
                return self.send_json({"error": "Bild zu groß oder leer."})
            raw = os.path.basename(urllib.parse.unquote(self.headers.get("X-Filename") or "screenshot.png"))
            ext = os.path.splitext(raw)[1].lower()
            if ext not in SHOT_IMG:
                return self.send_json({"error": "%s ist kein Bild (PNG/JPG/HEIC)." % raw})
            tmp = os.path.join(stat_dir("tmp"), "up_%s%s" % (uuid.uuid4().hex[:8], ext))
            with open(tmp, "wb") as f:
                left = n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            try:
                mt = float(self.headers.get("X-Mtime") or 0) / 1000.0 or None
                with _SHOT_LOCK:
                    res = shot_ingest(tmp, mt, raw)
            except UserError as e:
                return self.send_json({"error": str(e)})
            except Exception as e:
                logline("SCREENSHOT FEHLER %s: %r" % (raw, e))
                return self.send_json({"error": "Konnte %s nicht lesen: %s" % (raw, e)})
            finally:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            return self.send_json({"id": res["id"], "plat": res.get("plat"), "kind": res.get("kind"), "n": len(res.get("items") or []),
                                   "error": res.get("error")})
        if u.path == "/api/shots/inbox":
            try:
                with _SHOT_LOCK:
                    ids = inbox_scan()
            except UserError as e:
                return self.send_json({"error": str(e)})
            return self.send_json({"ids": ids})
        if u.path == "/api/shots/review":
            b = self.body()
            ids = [re.sub(r"[^0-9a-f]", "", str(x))[:16] for x in (b.get("ids") or [])][:200]
            try:
                return self.send_json({"items": shot_review(ids)})
            except Exception as e:
                logline("SCREENSHOT-ZUORDNUNG FEHLER: %r" % e)
                return self.send_json({"error": "Zuordnen ging nicht: %s" % e})
        if u.path == "/api/shots/save":
            b = self.body()
            n_ = 0
            for it in b.get("items") or []:
                name = os.path.basename(str(it.get("file") or ""))
                if not name.endswith(".mp4") or it.get("plat") not in SHOT_PLATS:
                    continue
                m = {}
                for k, v_ in (it.get("m") or {}).items():
                    if k in STAT_NAMES and isinstance(v_, (int, float)) and math.isfinite(v_):
                        m[k] = v_
                ret = it.get("ret") if isinstance(it.get("ret"), list) else None
                snap_save(name, {"plat": it["plat"], "t": float(it.get("t") or time.time()), "m": m, "ret": ret,
                                 "shots": [str(x)[:16] for x in it.get("shots") or []]})
                n_ += 1
            sc = stats_apply()
            logline("STATISTIK: %d Einträge aus Screenshots gespeichert%s" % (n_, (" · Leistung " + ", ".join("%s %+.1f" % kv for kv in sc.items())) if sc else ""))
            return self.send_json(dict(stats_view(), saved=n_))
        if u.path == "/api/own":                        # v2.20: eigenes Video hochladen
            n = int(self.headers.get("Content-Length") or 0)
            raw = os.path.basename(urllib.parse.unquote(self.headers.get("X-Filename") or "clip.mp4"))
            if n <= 0 or n > 6 * 1024 ** 3:
                logline("EIGENER CLIP abgelehnt: %s (%d Bytes)" % (raw, n))
                return self.send_json({"error": "„%s“ ist zu groß oder leer." % raw})
            d = own_inbox()                              # v2.21: Original landet im Ordner Reel-Clips (versteckt, bis fertig)
            tmp = os.path.join(d, ".upload_%s%s" % (uuid.uuid4().hex[:8], os.path.splitext(raw)[1].lower()[:6] or ".mp4"))
            with open(tmp, "wb") as f:
                left = n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            if os.path.getsize(tmp) < n:
                os.remove(tmp)
                return self.send_json({"error": "Upload abgebrochen – probier es nochmal."})
            digest = file_sha1(tmp)
            old = next((x for x in own_list() if x.get("sha1") == digest), None)
            if old:
                os.remove(tmp)
                return self.send_json({"clip": own_clip(old), "dup": True})
            nm = own_unique(d, raw)
            OWN_BUSY.add(nm)
            try:
                os.replace(tmp, os.path.join(d, nm))
                e, dup = own_import(os.path.join(d, nm), raw, src_file=nm)
            except UserError as e_:
                os.remove(os.path.join(d, nm))
                return self.send_json({"error": str(e_)})
            except Exception as e_:
                logline("EIGENER CLIP FEHLER %s: %s" % (raw, str(e_)[-300:]))
                try:
                    os.remove(os.path.join(d, nm))
                except OSError:
                    pass
                return self.send_json({"error": "„%s“ ließ sich nicht vorbereiten." % raw})
            finally:
                OWN_BUSY.discard(nm)
            record_event({"type": "own_add", "id": e["id"], "dur": e["dur"], "term": e["term"], "dup": dup})
            return self.send_json({"clip": own_clip(e), "dup": dup})
        if u.path == "/api/motor/mux":                    # v2.50: Bilder aus dem Fenster → MP4 (Rohdaten, kein JSON)
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 1 << 30:
                return self.send_json({"error": "Keine Bilder angekommen."})
            try:
                fps = max(1.0, min(120.0, float(self.headers.get("X-Fps") or 30)))
                return self.send_json(motor_mux(self.rfile.read(n), fps))
            except Exception as e:
                logline("MOTOR-EXPORT FEHLER: %s" % str(e)[-600:])
                return self.send_json({"error": "Konnte die Datei nicht schreiben."})
        if u.path == "/api/motor/roh":                    # v2.51: fertiges Bild aus dem Fenster, wartet auf /api/mini
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 4 << 30:
                return self.send_json({"error": "Keine Bilder angekommen."})
            motor_putzen("roh_", 4)
            name = "roh_%s.h264" % uuid.uuid4().hex[:10]
            with open(os.path.join(motor_dir(), name), "wb") as f_:
                while n > 0:
                    x_ = self.rfile.read(min(n, 1 << 20))
                    if not x_:
                        break
                    f_.write(x_)
                    n -= len(x_)
            return self.send_json({"error": "Unterwegs abgebrochen."} if n else {"id": name})
        if u.path == "/api/stimme":                      # v2.56: Gesangsspur zum Song (nur deine Stimme)
            n, sid = int(self.headers.get("Content-Length") or 0), urllib.parse.unquote(self.headers.get("X-Song") or "")
            raw = urllib.parse.unquote(self.headers.get("X-Filename") or "stimme.wav")
            if n <= 0 or n > 2 * 1024 ** 3:
                return self.send_json({"error": "Datei zu groß oder leer."})
            t_ = os.path.join(TMP, "stimme_%s%s" % (uuid.uuid4().hex[:8], os.path.splitext(raw)[1].lower()[:6]))
            try:
                with open(t_, "wb") as f:
                    left = n
                    while left > 0:
                        chunk = self.rfile.read(min(1 << 20, left))
                        if not chunk:
                            break
                        f.write(chunk)
                        left -= len(chunk)
                r = dict(stimme_setzen(sid, t_, raw))
            except UserError as e:
                r = {"error": str(e)}
            except Exception as e:
                logline("GESANGSSPUR FEHLER: %s" % str(e)[-300:])
                r = {"error": "Die Datei ließ sich nicht lesen."}
            finally:
                if os.path.isfile(t_):
                    os.remove(t_)
            return self.send_json(r)
        if u.path == "/api/studio/datei":                 # v2.68: Ableton- oder FL-Projekt zum Song
            n, sid = int(self.headers.get("Content-Length") or 0), urllib.parse.unquote(self.headers.get("X-Song") or "")
            raw = urllib.parse.unquote(self.headers.get("X-Filename") or "projekt.als")
            if n <= 0 or n > 1024 ** 3:
                return self.send_json({"error": "Datei zu groß oder leer."})
            t_ = os.path.join(TMP, "projekt_%s" % uuid.uuid4().hex[:8])
            try:
                with open(t_, "wb") as f:
                    left = n
                    while left > 0:
                        chunk = self.rfile.read(min(1 << 20, left))
                        if not chunk:
                            break
                        f.write(chunk)
                        left -= len(chunk)
                r = studio_setzen(sid, t_, raw, float(self.headers.get("X-Bpm") or 0))
            except UserError as e:
                r = {"error": str(e)}
            except Exception as e:
                import traceback
                logline("TECH FEHLER Projekt: " + traceback.format_exc()[-900:])
                r = {"error": "Das Projekt ließ sich nicht lesen: %s" % str(e)[:120]}
            finally:
                if os.path.isfile(t_):
                    os.remove(t_)
            return self.send_json(r)
        if u.path == "/api/song":
            n = int(self.headers.get("Content-Length") or 0)
            mini = self.headers.get("X-Mini") == "1"
            if n <= 0 or n > (40 * 1024 ** 3 if mini else 600 * 1024 ** 2):   # v2.28: Aufnahmen (ProRes 4K) bis 40 GB
                logline("UPLOAD abgelehnt: %s, %.0f MB" % (urllib.parse.unquote(self.headers.get("X-Filename") or "?"), n / 1e6))
                return self.send_json({"error": "Datei zu groß oder leer (%.1f GB)." % (n / 1e9)})
            raw = urllib.parse.unquote(self.headers.get("X-Filename") or "song.mp3")
            ext = os.path.splitext(raw)[1].lower()[:6] or ".mp3"
            sid = "%s_%s%s" % (time.strftime("%Y%m%d-%H%M%S"), slug(os.path.splitext(raw)[0]), ext)
            with open(os.path.join(SONGS, sid), "wb") as f:
                left = n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            src = os.path.join(SONGS, sid)
            if os.path.getsize(src) < n:
                logline("SONG FEHLER: Upload abgebrochen (%s)" % raw)
                return self.send_json({"error": "Upload abgebrochen – probier es nochmal."})
            # Gleiche Datei schon mal hochgeladen? Dann den alten Song nehmen (Takt, Text bleiben erhalten)
            digest = file_sha1(src)
            for m in sorted(os.listdir(SONGS), reverse=True):
                if not m.endswith(".json") or m.endswith(".beats.json"):
                    continue
                old_sid, meta = m[:-5], load_json(os.path.join(SONGS, m), {})
                op = os.path.join(SONGS, old_sid)
                if old_sid == sid or not os.path.isfile(op) or bool(meta.get("mini")) != mini \
                        or not (os.path.isfile(op + ".preview.wav") or meta.get("mini")):
                    continue
                if not meta.get("sha1") and os.path.getsize(op) == os.path.getsize(src):
                    meta["sha1"] = file_sha1(op)          # ältere Uploads ohne Prüfsumme nachtragen
                    save_json(os.path.join(SONGS, m), meta)
                if meta.get("sha1") == digest:
                    neu = 0
                    m_ = re.search(r" (\d+)×(\d+).*→ H\.264 (\d+)×(\d+)", meta.get("prep") or "") if mini else None
                    if m_ and min(int(m_.group(3)), int(m_.group(4))) < min(2160, int(m_.group(1)), int(m_.group(2))):      # v3.14: alte kleinere Arbeitskopie gegen volles 4K tauschen, dein Schnitt bleibt
                        try:
                            out, prep = rec_prepare(src, op + ".tmp.mp4")
                            if out != src:
                                os.replace(out, op)
                                save_json(os.path.join(SONGS, m), dict(meta, prep=prep))
                                neu = 1
                        except Exception as e:
                            logline("AUFNAHME 4K FEHLER %s: %s" % (raw, str(e)[-300:]))
                            if os.path.isfile(op + ".tmp.mp4"):
                                os.remove(op + ".tmp.mp4")
                    os.remove(src)
                    if not mini:                         # v3.3: nochmal geladen = wieder die aktuelle Fassung
                        os.utime(op + ".preview.wav")
                    logline("SONG geladen: %s (schon bekannt – nehme die gespeicherte Analyse)" % raw)
                    return self.send_json({"id": old_sid, "name": raw, "neu": neu, "preview": "/song/" + urllib.parse.quote(old_sid + ".preview.wav")})
            prep = ""
            if mini:                                     # v2.28: ProRes/HDR/4K → Arbeitskopie (H.264, SDR, kurze Seite bis 2160 px)
                nsid = os.path.splitext(sid)[0] + ".mp4"
                try:
                    out, prep = rec_prepare(src, os.path.join(SONGS, nsid + ".tmp.mp4"))
                    if out != src:
                        os.replace(out, os.path.join(SONGS, nsid))
                        if nsid != sid:
                            os.remove(src)
                        sid, src = nsid, os.path.join(SONGS, nsid)
                except Exception as e:
                    logline("AUFNAHME FEHLER %s: %s" % (raw, str(e)[-400:]))
                    for f_ in (src, os.path.join(SONGS, nsid + ".tmp.mp4")):
                        try:
                            os.remove(f_)
                        except OSError:
                            pass
                    return self.send_json({"error": str(e) if isinstance(e, UserError) else
                                           "„%s“ ließ sich nicht umwandeln. Schick mir den Bericht." % raw})
            # Vorschau-Kopie, die jeder Browser lesen kann (das Original bleibt für den Ton im Video)
            proxy = sid + ".preview.wav"
            if mini:                                     # v2.29: Aufnahme = nur Bild (Ton nur zum Synchronisieren) → Standbild statt Welle
                pr_ = media_probe(src)
                try:
                    run_ff(["-ss", "%.2f" % ((pr_[2] if pr_ else 2) * 0.4), "-i", src, "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "4",
                            os.path.join(SONGS, sid + ".thumb.jpg")])
                except Exception as e:
                    logline("AUFNAHME Standbild: %s" % str(e)[-200:])
                save_json(src + ".json", {"name": raw, "sha1": digest, "mini": True, "prep": prep})
                logline("AUFNAHME geladen: %s%s" % (raw, " · " + prep if prep else ""))
                _GL_WACH.set()
                return self.send_json({"id": sid, "name": raw, "prep": prep})
            try:
                run_ff(["-i", src, "-vn", "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le",
                        os.path.join(SONGS, proxy)])
            except Exception as e:
                logline("SONG FEHLER: ffmpeg kann %s nicht lesen: %s" % (raw, str(e)[-300:]))
                try:
                    os.remove(src)
                except OSError:
                    pass
                return self.send_json({"error": "In dem Video finde ich keinen Ton." if mini else
                                       "Diese Datei kann ich nicht als Audio lesen. Ist es wirklich eine Audiodatei?"})
            save_json(src + ".json", {"name": raw, "sha1": digest, "mini": mini, "prep": prep})
            logline("%s geladen: %s%s" % ("AUFNAHME" if mini else "SONG", raw, " · " + prep if prep else ""))
            _GL_WACH.set()                               # v3.3: gehört der neue Song zu einem, den es schon gibt?
            return self.send_json({"id": sid, "name": raw, "preview": "/song/" + urllib.parse.quote(proxy), "prep": prep})
        b = self.body()
        if u.path == "/api/fxprev":                       # v2.41: Effekt-Vorschau (ein Bild an der Stelle, mit deinem Zuschnitt)
            sid = os.path.basename(str(b.get("rec") or ""))
            rec = os.path.join(SONGS, sid)
            mode = b.get("mode")
            pr = media_probe(rec) if os.path.isfile(rec) else None
            if not pr or mode not in FX_MODES or mode == "mosh":
                return self.send_json({"error": "Video nicht gefunden."})
            sw, sh, dur, _, rot = pr
            if rot in (90, 270):
                sw, sh = sh, sw
            try:
                t = max(0.0, min(dur - 0.05, float(b.get("t") or 0)))
            except (TypeError, ValueError):
                return self.send_json({"error": "Falsche Angaben."})
            rah, rot_ = mini_rahmen(b.get("crop"), sw, sh)
            cw, ch, cx_, cy_ = rah or (sw // 2 * 2, sh // 2 * 2, 0, 0)
            k_ = min(1.0, 720.0 / max(cw, ch))
            ow, oh = max(16, int(cw * k_)) // 2 * 2, max(16, int(ch * k_)) // 2 * 2
            np_ = lazy_import("numpy", ["numpy"])

            tr = b.get("tr") if FX_TRANS.get(b.get("tr")) else None
            if tr and mode not in WIRK_FARBEN:                                        # v2.49: Übergang ansehen – knapp 1 s ab Anfang des Stücks, klein und mit 15 Bildern/s
                k_ = min(1.0, 480.0 / max(cw, ch))
                ow, oh = max(16, int(cw * k_)) // 2 * 2, max(16, int(ch * k_)) // 2 * 2
                nf = 3 + int(round(FX_TRANS[tr] * 15)) + 4
                r_ = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.3f" % max(0.0, min(t, dur - nf / 15.0)), "-i", rec, "-frames:v", str(nf), "-vf",
                                     "fps=15,%s,scale=%d:%d" % (crop_chain(cw, ch, cx_, cy_, rot_), ow, oh),
                                     "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, timeout=60)
                fsz_ = ow * oh * 3
                frs = [np_.frombuffer(r_.stdout[q:q + fsz_], np_.uint8).reshape(oh, ow, 3) for q in range(0, len(r_.stdout) - fsz_ + 1, fsz_)]
                try:
                    if len(frs) < 5:
                        raise UserError("Das Stück ist zu kurz für die Vorschau.")
                    wb = fx_trans_preview(frs, mode, b.get("col"), tr)
                except Exception as e:  # noqa
                    logline("Übergangs-Vorschau: %r" % e)
                    return self.send_json({"error": str(e) if isinstance(e, UserError) else "Vorschau ging nicht: %s" % e})
                return self.send_json({"img": "data:image/webp;base64," + base64.b64encode(wb).decode()})
            back = min(t, 6 * FX_EGAP / 30.0) if mode in ("echo", "bewegung") else 0.0      # Nachzieher braucht die Bilder davor
            r_ = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.3f" % (t - back), "-i", rec, "-frames:v", str(1 + int(back * 30 / FX_EGAP + 0.01)), "-vf",
                                 ("fps=%.4f," % (30.0 / FX_EGAP) if back else "") + "%s,scale=%d:%d" % (crop_chain(cw, ch, cx_, cy_, rot_), ow, oh),
                                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, timeout=60)
            fsz_ = ow * oh * 3
            frs = [np_.frombuffer(r_.stdout[q:q + fsz_], np_.uint8).reshape(oh, ow, 3) for q in range(0, len(r_.stdout) - fsz_ + 1, fsz_)]
            if not frs:
                return self.send_json({"error": "Kein Bild an der Stelle."})
            try:
                jpg = wirk_bild(frs, mode, b.get("col"), str(b.get("text") or "")[:1500]) if mode in WIRK_FARBEN else fx_preview(frs, mode, b.get("col"))
            except UserError as e:
                return self.send_json({"error": str(e)})
            except Exception as e:  # noqa
                logline("Effekt-Vorschau: %r" % e)
                return self.send_json({"error": "Effekt-Vorschau ging nicht: %s" % e})
            return self.send_json({"img": "data:image/jpeg;base64," + base64.b64encode(jpg).decode()})
        if u.path == "/api/recaudio":                   # v2.38: Ton der eigenen Aufnahme als Song (Bildschirmaufnahme + Facecam)
            sid = os.path.basename(str(b.get("id") or ""))
            src = os.path.join(SONGS, sid)
            if not sid or not os.path.isfile(src):
                return self.send_json({"error": "Video nicht gefunden."})
            prev = src + ".preview.wav"
            if not os.path.isfile(prev):
                try:
                    if b.get("still") and not hat_ton(src):  # v3.1: fertiges Video ohne Ton – der Text-Schritt braucht trotzdem eine Zeitleiste
                        run_ff(["-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono", "-t", "%.3f" % media_probe(src)[2], "-c:a", "pcm_s16le", prev])
                    else:
                        run_ff(["-i", src, "-vn", "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", prev])
                except Exception as e:
                    logline("TON AUS VIDEO fehlgeschlagen %s: %s" % (sid, str(e)[-200:]))
                    return self.send_json({"error": "In dem Video finde ich keinen Ton."})
            meta = load_json(src + ".json", {})
            logline("TON AUS VIDEO: %s" % (meta.get("name") or sid))
            return self.send_json({"id": sid, "name": meta.get("name") or sid, "preview": "/song/" + urllib.parse.quote(sid + ".preview.wav")})
        if u.path == "/api/squash":
            name = os.path.basename(str(b.get("file") or ""))
            src = video_path(name)          # v2.19: geht auch mit einem schon gesendeten Video
            if not src:
                return self.send_json({"error": "Video nicht gefunden."})
            h = max(120, min(1080, int(float(b.get("h") or 408)))) // 2 * 2
            w = max(240, min(1920, int(float(b.get("w") or 1920)))) // 2 * 2
            out = re.sub(r"(_squash[\dx]+)?\.mp4$", "", name) + ("_squash%d.mp4" % h if w == 1920 else "_squash%dx%d.mp4" % (w, h))
            dest = OUT
            try:
                run_ff(["-i", src, "-vf", "scale=%d:%d,setsar=1" % (w, h), "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                        os.path.join(dest, out)])
                copy_sources(src, out)
            except Exception as e:
                logline("SQUASH FEHLER: %s" % str(e)[-300:])
                return self.send_json({"error": "Stauchen hat nicht geklappt."})
            record_event({"type": "squash", "video": name, "h": h, "w": w})
            logline("SQUASH: %s → %d×%d" % (name, w, h))
            return self.send_json({"file": out})
        if u.path == "/api/export":
            name = os.path.basename(str(b.get("file") or ""))
            src = os.path.join(OUT, name)
            if not name.endswith(".mp4") or not os.path.isfile(src):
                if video_path(name):
                    return self.send_json({"error": "Liegt schon in deiner Cloud."})
                return self.send_json({"error": "Video nicht gefunden."})
            dest = export_dir()
            if dest == OUT:
                return self.send_json({"error": "Ordner „clip transfer“ nicht erreichbar."})
            sname, k = name, 2       # v2.19: nochmal gesendet → das alte in der Cloud bleibt, das neue heißt …_v2.mp4
            while os.path.exists(os.path.join(dest, sname)):
                sname, k = name[:-4] + "_v%d.mp4" % k, k + 1
            copy_sources(src, sname)
            shutil.move(src, os.path.join(dest, sname))
            name = sname

            def _fp(n=name, p_=os.path.join(dest, name)):   # v2.11: Fingerabdruck für die Statistik (im Hintergrund)
                try:
                    fp_make(n, p_, force=True)
                except Exception as e:
                    logline("Fingerabdruck %s: %r" % (n, e))
            threading.Thread(target=_fp, daemon=True).start()
            rec = load_json(recipe_path(rec_name(name)), {})
            # v3.17: die Fassung ohne Text bleibt noch KEEP_DAYS liegen – so lässt sich der Text auch nach dem Senden in Sekunden wechseln
            if not (rec.get("o") or {}).get("fertig"):
                remember_look(rec.get("look"), (rec.get("o") or {}).get("mode"))
            record_event({"type": "export", "video": name})
            logline("GESENDET: %s → %s (vom Mac entfernt)" % (name, dest))
            return self.send_json({"file": name, "dir": os.path.basename(dest)})
        if u.path == "/api/song_benutzt":                # v2.96: Song geöffnet → in der Liste nach oben
            return self.send_json({"ok": song_merken(b.get("id"))})
        if u.path == "/api/own_term":
            cid, t = str(b.get("id") or ""), re.sub(r"\s+", " ", str(b.get("term") or "")).strip()[:60]
            with OWN_LOCK:
                lst = own_list()
                for x in lst:
                    if x["id"] == cid and t:
                        x["term"], x["guess"] = t, False
                own_save(lst)
            e = next((x for x in lst if x["id"] == cid), None)
            return self.send_json({"clip": own_clip(e)} if e else {"error": "Clip nicht gefunden."})
        if u.path == "/api/own_ziehen":                  # v2.65: reingezogenes Original verschieben statt kopieren
            return self.send_json(own_ziehen([(str(x.get("name") or ""), int(x.get("size") or 0)) for x in (b.get("files") or [])[:500]]))
        if u.path == "/api/own_del":
            return self.send_json({"ok": own_remove(str(b.get("id") or ""))})
        if u.path == "/api/own_rescan":                  # v2.43: „Knopf, um die Clips selber zu reloaden“
            OWN_SKIP.clear()                             # fehlgeschlagene nochmal versuchen
            OWN_WAKE.set()
            d = own_inbox()
            try:
                waiting = sorted(f for f in os.listdir(d) if not f.startswith(".")
                                 and f.lower().endswith((".crdownload", ".download", ".part")))
            except OSError:
                waiting = []
            for _ in range(15):                          # kurz warten, bis der Abgleich die neuen Dateien gesehen hat
                time.sleep(0.1)
                if not OWN_WAKE.is_set():
                    break
            time.sleep(0.2)
            logline("EIGENE CLIPS: neu laden (%d bisher%s)" % (len(own_list()), ", lädt noch: %s" % ", ".join(waiting[:3]) if waiting else ""))
            return self.send_json({"clips": [own_clip(e) for e in own_list()], "busy": sorted(OWN_BUSY), "loading": waiting,
                                   "folder": d.replace(os.path.expanduser("~"), "~", 1)})
        if u.path == "/api/own_del_all":                 # v2.28: „alle auf einmal löschen“
            ids = [e["id"] for e in own_list()]
            n = sum(1 for i in ids if own_remove(i))
            logline("EIGENE CLIPS: alle %d in den Papierkorb" % n)
            return self.send_json({"ok": True, "n": n})
        if u.path == "/api/config":
            c = load_json(CFG, {})
            for k in ("pixabay", "pexels"):
                if k in b:
                    c[k] = str(b[k]).strip()
            save_json(CFG, c)
            self.send_json({"ok": True})
        elif u.path == "/api/cancel":                     # v2.42: Bauen abbrechen (Zurück während es läuft)
            j = JOBS.get(str(b.get("id") or ""))
            if j and j.state == "running":
                j.cancel = True
                logline("ABGEBROCHEN: Job %s" % j.id)
            self.send_json({"ok": True})
        elif u.path == "/api/generate":
            text_abbruch()                               # v2.66: das neue Video bringt den Text mit – nicht noch nebenher setzen
            job_wait()
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft schon ein Video. Kurz warten."})
            c = load_json(CFG, {})
            zuletzt = {k: v for k, v in b.items() if k not in ("captions", "selected", "lyrics")}
            if not b.get("fertig"):                      # v3.1: „nicht schneiden“ sagt nichts über Look und Schnitt des nächsten Videos
                c["last"] = zuletzt
                save_json(CFG, c)
            j = Job(b)
            JOBS[j.id] = j
            record_event({"type": "generate", "opts": zuletzt, "n_selected": len(b.get("selected") or []),
                          "selected": [{"id": x.get("id"), "src": src_key(x), "term": x.get("term"), "dur": x.get("dur")}
                                       for x in (b.get("selected") or []) if isinstance(x, dict)][:30],
                          "captions": len(b.get("captions") or [])})
            print("\nNeues Video: %s" % b.get("terms", "").replace("\n", " "))
            threading.Thread(target=run_job, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/search":
            j = Job(b)
            try:
                cfg = load_json(CFG, {})
                W, H = FORMATS.get(b.get("format"), FORMATS["wide"])[:2]
                terms = [t.strip() for t in re.split(r"[,\n;]+", b.get("terms", "")) if t.strip()][:12]
                if not terms:
                    raise UserError("Bitte mindestens einen Suchbegriff eingeben.")
                pools = search_all(j, terms, b, cfg, W, H)
                if clip_ready():                         # v2.4: die ersten Treffer VOR dem Anzeigen prüfen (~2–4 s)
                    try:
                        clip_score_thumbs([c for cs in pools.values() for c in sorted(cs, key=lambda x: x.get("rk", 99))[:32]], limit=32 * len(pools))
                    except Exception as e:
                        logline("CLIP Vorschau: %r" % e)
                out = {t: slim_clips(cs) for t, cs in pools.items()}
                ideas = {t: related_terms(t, cs) for t, cs in pools.items()}
                logline("SUCHE: %s → %s" % (", ".join(terms), ", ".join("%s: %d%s" % (t, len(v), "+" if j.more.get(t) else "")
                                                                       for t, v in out.items())))
                self.send_json({"pools": out, "more": j.more, "log": j.log, "ideas": ideas})
                if clip_ready():
                    threading.Thread(target=clip_score_thumbs, args=([c for cs in pools.values() for c in cs],), daemon=True).start()
            except UserError as e:
                self.send_json({"error": str(e)})
            except Exception as e:
                logline("Suche-Fehler: %r" % e)
                self.send_json({"error": "Fehler bei der Suche: %s" % e})
        elif u.path == "/api/more":
            # nächste Seite Treffer zu einem Begriff (Clip-Auswahl blättert über das Ende hinaus)
            j = Job(b)
            try:
                cfg = load_json(CFG, {})
                W, H = FORMATS.get(b.get("format"), FORMATS["wide"])[:2]
                t = str(b.get("term") or "").strip()[:100]
                page = max(2, min(20, int(b.get("page") or 2)))
                cs, more = search_term(j, t, b, cfg, W, H, page)
                if clip_ready():
                    try:
                        clip_score_thumbs(sorted(cs, key=lambda x: x.get("rk", 99))[:24], limit=24)
                    except Exception as e:
                        logline("CLIP Vorschau: %r" % e)
                out = slim_clips(cs)
                logline("SUCHE weiter: „%s“ Seite %d → %d Clips%s" % (t, page, len(out), " (es gibt noch mehr)" if more else ""))
                self.send_json({"clips": out, "more": more})
                if clip_ready():
                    threading.Thread(target=clip_score_thumbs, args=(cs,), daemon=True).start()
            except UserError as e:
                self.send_json({"error": str(e)})
            except Exception as e:
                logline("Suche-Fehler: %r" % e)
                self.send_json({"error": "Fehler bei der Suche: %s" % e})
        elif u.path == "/api/install":
            try:
                path = install_app()
                logline("APP INSTALLIERT: %s (v%s)" % (path, VERSION))
                self.send_json({"path": path})
            except Exception as e:
                logline("APP-INSTALLATION FEHLER: %r" % e)
                self.send_json({"error": "Installation hat nicht geklappt: %s" % e})
        elif u.path == "/api/update_check":
            self.send_json(dict(fetch_update(), current=VERSION, auto=RUN_AS_APP))
        elif u.path == "/api/restart":
            if UPDATE["state"] != "ready":
                return self.send_json({"error": "Es liegt kein Update bereit."})
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade noch etwas – danach neu starten."})
            self.send_json({"ok": True})
            threading.Timer(0.5, restart_now).start()
        elif u.path == "/api/cleanup":
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade etwas – danach nochmal."})
            r = cleanup_files()
            self.send_json(dict(r, **storage_info()))
        elif u.path == "/api/aufnahmen_weg":
            self.send_json(aufnahmen_weg(b.get("behalten")))
        elif u.path == "/api/quit":
            logline("BEENDET über den Knopf")
            self.send_json({"ok": True})
            threading.Timer(0.4, lambda: os._exit(0)).start()
        elif u.path == "/api/relook":
            job_wait()
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            name = os.path.basename(str(b.get("file") or ""))
            if not os.path.isfile(recipe_path(name)):    # v2.19: gesendete gestauchte Fassung → Rezept des Originals
                name = rec_name(name)
            tausch = [{"k": int(t["k"]), "c": tausch_c(t["c"]), "start": float(t["start"])} for t in (b.get("tausch") or [])[:40]]
            j = Job({"_relook": name, "tausch": tausch, "look": b.get("look"), "cut": b.get("cut"), "remix": bool(b.get("remix")), "fxaus": b.get("fxaus"), "mosh": b.get("mosh"), "wirk": b.get("wirk"),
                     "restore": str(b.get("restore") or "")[:16], "keep": [int(k) for k in (b.get("keep") or [])[:40]]})
            JOBS[j.id] = j
            old = load_json(recipe_path(name), {}) if name.endswith(".mp4") else {}
            if b.get("look") and not (old.get("o") or {}).get("fertig"):
                remember_look(b.get("look"), (old.get("o") or {}).get("mode"))
            record_event({"type": "relook", "video": name, "look": b.get("look"), "cut": b.get("cut"), "remix": bool(b.get("remix")),
                          "restore": b.get("restore") or None, "keep": b.get("keep") or None, "tausch": tausch or None, "mosh": b.get("mosh"), "wirk": b.get("wirk"),
                          "from_look": old.get("look"), "from_cut": old.get("cut")})
            threading.Thread(target=run_job, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path in ("/api/punkte", "/api/punkt", "/api/tipp"):    # v2.95: Effekt-Punkte selbst setzen
            f = os.path.basename(str(b.get("file") or ""))
            try:
                r = (punkte_info(f) if u.path == "/api/punkte" else punkt_film(f, b.get("schluessel"), b.get("p")) if u.path == "/api/punkt"
                     else punkt_tipp(f, b.get("schluessel")))
            except UserError as e:
                r = {"error": str(e)}
            except Exception as e:
                logline("PUNKTE FEHLER: %r" % e)
                r = {"error": "Die Vorschau hat nicht geklappt."}
            self.send_json(r)
        elif u.path in ("/api/ideen", "/api/stueck", "/api/streifen", "/api/standbild"):   # v2.56: eine Einstellung tauschen
            f = os.path.basename(str(b.get("file") or ""))
            try:
                if u.path == "/api/ideen":
                    r = tausch_ideen(f, int(b.get("k") or 0), max(1, min(8, int(b.get("n") or 4))), max(0, min(8, int(b.get("mehr") or 0))), (b.get("tausch") or [])[:40])
                elif u.path == "/api/stueck":
                    r = tausch_stueck(f, b.get("k") or 0, b.get("c") or 0, float(b.get("start") or 0))
                else:
                    n_ = None if u.path == "/api/standbild" else tausch_streifen(f, tausch_c(b.get("c") or 0))
                    r = tausch_bild(f, tausch_c(b.get("c") or 0), float(b.get("t") or 0)) if u.path == "/api/standbild" else \
                        {"img": "/lp/" + n_} if n_ else {"error": "Kein Filmstreifen."}
            except UserError as e:
                r = {"error": str(e)}
            except Exception as e:
                logline("TAUSCHEN FEHLER: %r" % e)
                r = {"error": "Das ging nicht."}
            self.send_json(r)
        elif u.path == "/api/lyrics":
            song = b.get("song") or {}
            sid = os.path.basename(str(song.get("id") or ""))
            if not os.path.isfile(os.path.join(SONGS, sid)):
                return self.send_json({"error": "Song nicht gefunden."})
            try:
                key, n, tot = lyrics_store(sid, song.get("start") or 0, song.get("end") or 0, b.get("lines") or [],
                                           b.get("pasted"), bool(b.get("edited")))
            except (TypeError, ValueError) as e:
                return self.send_json({"error": "Konnte Text nicht speichern: %s" % e})
            if b.get("log"):
                logline("TEXT GESPEICHERT (%s, %.1f–%.1f s, %d Zeilen, %s): %s" % (
                    key, float(song.get("start") or 0), float(song.get("end") or 0), n,
                    "von dir bearbeitet" if b.get("edited") else "unbearbeitet",
                    " | ".join(str(l.get("t")) for l in (b.get("lines") or []))[:900]))
            self.send_json({"ok": True, "key": key, "lines": n, "total": tot})
        elif u.path == "/api/align":                      # v2.49: Timing neu – dein Text auf den Ton gelegt
            sg = b.get("song") or {}
            try:
                r = align_lines(sg.get("id"), float(sg.get("start") or 0), float(sg.get("end") or 0), (b.get("lines") or [])[:200],
                                b.get("lang") or None, bool(b.get("quiet")))
                if not b.get("quiet") and not wann_da():
                    wann_start()
                self.send_json(dict(r, wann=wann_da(), laedt=WANN["pct"] if WANN["state"] == "laedt" else None))
            except UserError as e:
                self.send_json({"error": str(e)})
            except Exception as e:  # noqa
                logline("TIMING NEU ging nicht: %r" % e)
                self.send_json({"error": "Timing ging nicht: %s" % e})
        elif u.path == "/api/minisync":                  # v2.30: passt die Song-Stelle lippensynchron irgendwo ins Video?
            rec = os.path.join(SONGS, os.path.basename(str(b.get("rec") or "")))
            sg = b.get("song") or {}
            sp = os.path.join(SONGS, os.path.basename(str(sg.get("id") or "")))
            if not (os.path.isfile(rec) and os.path.isfile(sp)):
                return self.send_json({"error": "Video oder Song fehlt."})
            s0, s1 = float(sg.get("start") or 0), float(sg.get("end") or 0)
            runs = mini_runs(rec, sp)
            hit = next(((s0 - off) for a, b, off in runs if a - 0.1 <= s0 - off and s1 - off <= b + 0.1), None)
            self.send_json({"at": round(hit, 3) if hit is not None else None, "runs": runs})
        elif u.path == "/api/studio":                     # v2.68: Projekt zum Song holen oder von Hand ändern
            self.send_json((studio_aendern(b) if len(b) > 1 else studio_stand(b.get("song"))) or {})
        elif u.path == "/api/studio/clip":
            self.send_json(studio_clip(b.get("id")))
        elif u.path == "/api/studio/punkte":              # v2.84: verfolgte Stellen für „Spur“
            self.send_json(studio_punkte(b.get("id")))
        elif u.path == "/api/studio/pruefen":
            self.send_json(studio_pruefen(b))
        elif u.path == "/api/studio/bauen":
            job_wait()
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            j = Job(b)
            JOBS[j.id] = j
            threading.Thread(target=run_studio, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/mini":                      # v2.27: Mini-Musikvideo aus deiner Aufnahme
            job_wait()
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            j = Job(b)
            JOBS[j.id] = j
            threading.Thread(target=run_mini, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/capprev":                   # v2.26: Text-Vorschau aus demselben Code wie das Video
            try:
                ws = [float(x) for x in (b.get("ws") or [])][:40] or None
                self.send_json(cap_preview(str(b.get("t") or "")[:240], b.get("style") or {}, float(b.get("pw") or 352),
                                           max(0.1, min(30.0, float(b.get("dur") or 2.0))), ws, float(b.get("ar") or 0.5625),
                                           float(b["r2"]) if b.get("r2") is not None else None,
                                           (b.get("seiten") or [])[:200], float(b.get("at") or 0)))
            except Exception as e:
                logline("Text-Vorschau: %r" % e)
                self.send_json({"error": "Vorschau ging nicht: %s" % e})
        elif u.path == "/api/septest":                   # v2.25: bringt die Stimm-Trennung bei dir was?
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            j = Job({"_septest": True})
            JOBS[j.id] = j
            logline("=== STIMM-TEST ===")
            threading.Thread(target=run_sep_test, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/motor/material":
            try:
                self.send_json({"m": motor_material()})
            except Exception as e:
                logline("MOTOR-TEST FEHLER: %s" % str(e)[-600:])
                self.send_json({"error": "Kein Testvideo gefunden."})
        elif u.path in ("/api/motor/aufnahme", "/api/motor/maske", "/api/motor/text", "/api/motor/mosh"):   # v2.51: Mini auf dem neuen Motor
            try:
                if u.path.endswith("mosh"):
                    self.send_json(mosh_mini(b))
                elif u.path.endswith("maske"):
                    r_ = maske_auftrag(b)
                    if b.get("neu"):
                        motor_putzen("m_", max(6, 2 + len(b.get("teile") or [])))
                    self.send_json(r_)
                else:
                    self.send_json(motor_aufnahme(str(b.get("id") or "")) if u.path.endswith("aufnahme") else motor_text(b))
            except Exception as e:
                import traceback
                logline("MOTOR FEHLER %s: %s" % (u.path, traceback.format_exc()[-900:]))
                self.send_json({"error": "Neuer Bildweg: %s" % str(e)[:200]})
        elif u.path == "/api/motor/farbe":
            try:
                self.send_json(motor_farbe(str(b.get("id") or ""), b.get("soll") or []))
            except Exception as e:
                logline("MOTOR FEHLER Farbe: %s" % str(e)[-300:])
                self.send_json({"ok": False, "ab": -1})
        elif u.path == "/api/motor/log":
            logline("MOTOR: " + str(b.get("m") or "")[:1500])
            self.send_json({"ok": True})
        elif u.path == "/api/motor/ergebnis":
            motor_merken(b)
            self.send_json({"ok": True})
        elif u.path == "/api/sep":
            c = load_json(CFG, {})
            if b.get("mode") in ("auto", "an", "aus"):
                c["sep"] = b["mode"]
                save_json(CFG, c)
            if b.get("timing") in ("auto", "alt"):       # v2.97: genaues Timing an/aus
                c["timing"] = b["timing"]
                save_json(CFG, c)
                wann_start()
            self.send_json({"timing": c.get("timing") or "auto", "wann": dict(WANN, da=wann_da()), "mode": c.get("sep") or "auto", "test": c.get("sep_test"), "active": sep_wanted(), "tune": TUNE, "modell": c.get("modell_test"),
                            "fail": (c.get("tune_fail") or {}).get("why") if (c.get("tune_fail") or {}).get("until", 0) > time.time() else None})
        elif u.path == "/api/stimme_weg":
            stimme_weg(b.get("id") or "")
            self.send_json({"ok": True})
        elif u.path == "/api/transcribe":
            if not b.get("frueh"):                       # v2.59: hört er zu genau dieser Stelle schon zu, weiterlaufen lassen statt von vorn
                wie = lambda x: [x.get("song"), x.get("lang"), x.get("quality") or "best", (x.get("lyrics") or "").strip()]
                j = next((j for j in list(JOBS.values()) if j.opts.get("frueh") and j.state == "running" and not j.cancel
                          and wie(j.opts) == wie(b)), None)
                if j:
                    j.opts.pop("frueh", None)            # ab jetzt dein Auftrag: nichts verdrängt ihn mehr
                    logline("ERKENNUNG läuft schon – übernommen")
                    return self.send_json({"id": j.id})
            job_wait()
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            j = Job(b)
            JOBS[j.id] = j
            logline("=== TEXT ERKENNEN === %s" % json.dumps({k: b.get(k) for k in ("song", "lang", "quality")}, ensure_ascii=False)
                    + (" | mit Songtext (%d Zeichen)" % len(b.get("lyrics") or "") if b.get("lyrics") else ""))
            threading.Thread(target=run_transcribe, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/textlive":
            f = os.path.join(OUT, os.path.basename(str(b.get("file") or "")))
            try:
                r = text_live(f, b.get("captions"), b.get("capstyle"))
            except TextAbbruch:
                r = {"live": False, "abbruch": 1}
            except Exception as e:
                logline("TEXT LIVE FEHLER: %r" % e)
                r = {"live": False}
            self.send_json(r)
        elif u.path in ("/api/refinish", "/api/recaption"):
            name = os.path.basename(str(b.get("file") or ""))
            path = os.path.join(OUT, name)
            if not os.path.isfile(path) and not bild_ohne_text(path):    # v3.17: gesendet – unter dem Namen des Originals entsteht eine neue Fassung
                name = rec_name(name)
                path = os.path.join(OUT, name)
                if not os.path.isfile(path) and not bild_ohne_text(path):
                    if not name.endswith(".mp4") or not os.path.isfile(recipe_path(name)):
                        return self.send_json({"error": "Video nicht gefunden."})
                    text_merken(path, b.get("captions"), b.get("capstyle"), b.get("lofi"))
                    logline("TEXT NACH DEM SENDEN: %s wird mit denselben Schnitten und Effekten neu gerechnet" % name)
                    return self.send_json({"bauen": True, "file": name})
            try:
                r = finish_video(path, b.get("captions"), b.get("capstyle"), b.get("lofi"))
            except UserError as e:
                return self.send_json({"error": str(e)})
            except Exception as e:
                logline("SCHLIFF FEHLER: %s" % str(e)[-400:])
                return self.send_json({"error": "Konnte das nicht anwenden."})
            logline("NACHBEARBEITET: %s → %s" % (name, json.dumps({"text": r["lines"], "lofi": r["lofi"], "stil": b.get("capstyle")}, ensure_ascii=False)))
            return self.send_json({"file": name, "lines": r["lines"], "lofi": r["lofi"]})
        elif u.path == "/api/event":
            record_event(b)
            self.send_json({"ok": True})
        elif u.path == "/api/stats":
            name = os.path.basename(str(b.get("file") or ""))
            if not name.endswith(".mp4"):
                return self.send_json({"error": "Welches Video?"})
            with _SLOCK:
                st = stats_load()
                v = st["videos"].setdefault(name, {})
                for k in STAT_KEYS:
                    if k in b:
                        n_ = parse_count(b[k])
                        if n_ is not None:
                            v[k] = n_
                if b.get("platform") in ("instagram", "tiktok", "youtube"):
                    v["platform"] = b["platform"]
                v["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
                save_json(STATS, st)
            sc = stats_apply()
            logline("ZAHLEN: %s → %s (Leistung %+.1f)" % (name, json.dumps({k: v.get(k) for k in STAT_KEYS + ("platform",)}, ensure_ascii=False),
                                                          sc.get(name, 0.0)))
            self.send_json(stats_view())
        elif u.path == "/api/report":
            try:
                path = write_claude_report()
            except Exception as e:
                logline("BERICHT FEHLER: %r" % e)
                return self.send_json({"error": "Bericht ging nicht: %s" % e})
            if sys.platform == "darwin":
                subprocess.run(["open", "-R", path])
            self.send_json({"path": path})
        elif u.path == "/api/pexels_web":                             # v2.60: Suche bei Pexels im Standardbrowser
            urls = pexels_urls(b.get("terms", ""))
            logline("PEXELS IM BROWSER: %s" % " ".join(urls))
            self.send_json({"ok": bool(urls) and all([open_in_browser(x) for x in urls])})
        elif u.path == "/api/reveal":
            path = os.path.join(OUT, os.path.basename(b.get("file") or ""))
            if b.get("own") and sys.platform == "darwin":            # v2.21: Ordner Reel-Clips im Finder
                subprocess.run(["open", own_inbox()])
            elif not b.get("file") and sys.platform == "darwin":       # v2.18: „Ordner zeigen“ in den Einstellungen
                subprocess.run(["open", HOME])
            elif os.path.isfile(path) and sys.platform == "darwin":
                subprocess.run(["open", "-R", path])
            elif os.path.isfile(path):
                subprocess.run(["explorer", "/select,", path] if os.name == "nt" else ["xdg-open", OUT])
            self.send_json({"ok": True})
        else:
            self.send_error(404)
