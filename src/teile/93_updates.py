def self_update():
    """Neueste Version gewinnt: eine reelgen*.py in „Downloads“ oder ~/ReelGenerator/pys,
    oder die in der App eingebaute (nach dem Ersetzen der App). Die eigene Kopie wird mitgezogen."""
    me, dst = os.path.abspath(__file__), os.path.join(APP_DIR, "reelgen.py")
    best, bestv = None, VERSION
    dirs = [os.path.expanduser("~/Downloads"), os.path.join(HOME, "pys")] + ([bundle_arg()] if bundle_arg() else [])
    for d in dirs:
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if n.startswith("reelgen") and n.endswith(".py"):
                v = file_version(os.path.join(d, n))
                if v and vtuple(v) > vtuple(bestv):
                    best, bestv = os.path.join(d, n), v
    os.makedirs(APP_DIR, exist_ok=True)
    if best:
        shutil.copyfile(best, dst)
        logline("UPDATE: v%s → v%s (%s)" % (VERSION, bestv, best))
        neu_exec([dst] + sys.argv[1:])
    if me != dst and vtuple(VERSION) > vtuple(file_version(dst) or "0"):
        shutil.copyfile(me, dst)                     # Start aus der App heraus: Arbeitskopie aktuell halten
    app = installed_app()
    if app and os.path.basename(app) != APP_NAME:   # v2.22: „Reel-Generator.app“ → „Reelation.app“ (umbenennen, nicht neu
        new = os.path.join(os.path.dirname(app), APP_NAME)   # anlegen: so bleibt ein Dock-Eintrag gültig)
        if not os.path.exists(new):
            try:
                os.rename(app, new)
                logline("App umbenannt: %s → %s" % (os.path.basename(app), APP_NAME))
                app = new
                write_app_bundle(app, sys.executable)
                subprocess.run(["touch", app], capture_output=True)
            except OSError as e:
                logline("App nicht umbenennbar: %r" % e)
    huelle_rueckfall()
    fehlt = sys.platform == "darwin" and app and os.environ.get("REELATION_HUELLE") == "fehlt" and not huelle_passt(app) \
        and not os.path.exists(os.path.join(HOME, ".huelle_aus"))
    if app and (vtuple(VERSION) > vtuple(bundle_version(app) or "0") or fehlt):
        try:                                         # alte App-Hülle (z. B. v1.5) auf den neuen Starter bringen
            write_app_bundle(app, sys.executable)
            logline("App-Hülle auf v%s aktualisiert" % VERSION)
        except OSError as e:
            logline("App-Hülle nicht aktualisierbar: %r" % e)
    if sys.platform == "darwin" and app and os.environ.get("REELATION_HUELLE", "fehlt") == "fehlt" and huelle_passt(app) \
            and not os.path.exists(os.path.join(HOME, ".huelle_aus")):
        neu_ueber_app(app)


# v2.5: Updates kommen von selbst – die App schaut auf GitHub (Branch main) nach einer neueren VERSION, lädt sie nach
# ~/ReelGenerator/pys/ und self_update() nimmt sie beim nächsten Start. „Jetzt neu starten“ geht auch sofort.
UPDATE_URL = os.environ.get("REELGEN_UPDATE_URL") or "https://raw.githubusercontent.com/ketose-cloud/Reelation/main/src/reelgen.py"
UPDATE = {"state": "idle", "version": "", "news": [], "checked": 0, "error": ""}
UPDATE_LOCK = threading.Lock()


def changelog_of(src, ver):
    """Die Neuerungen einer Version aus ihrem eigenen CHANGELOG lesen – nur als Daten (ast.literal_eval), nichts ausführen."""
    try:
        for node in ast.parse(src).body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "CHANGELOG" for t in node.targets):
                for v, items in ast.literal_eval(node.value):
                    if v == ver:
                        return [str(x) for x in items][:8]
    except Exception:
        pass
    return []


def fetch_update():
    """Neue Version von GitHub holen und prüfen (Versionszeile, vollständig, kompiliert). Startet nichts selbst."""
    if os.environ.get("REELGEN_NO_UPDATE") == "1" or not UPDATE_LOCK.acquire(blocking=False):
        return dict(UPDATE)
    try:
        UPDATE.update(state="checking", error="")
        hdr = {"User-Agent": user_agent(), "Cache-Control": "no-cache"}
        req = urllib.request.Request(UPDATE_URL, headers=dict(hdr, Range="bytes=0-8191"))
        with urllib.request.urlopen(req, timeout=15, context=SSLCTX) as r:
            head = r.read(8192).decode("utf-8", "replace")
        m = re.search(r'^VERSION = "([\d.]+)"', head, re.M)
        if not m:
            raise ValueError("auf GitHub keine Versionszeile gefunden")
        v = m.group(1)
        UPDATE.update(checked=time.time(), remote=v)
        if vtuple(v) <= vtuple(VERSION):
            UPDATE.update(state="current", version="", news=[])
            return dict(UPDATE)
        dst = os.path.join(HOME, "pys", "reelgen-%s.py" % v)
        if os.path.isfile(dst) and file_version(dst) == v:
            with open(dst, encoding="utf-8") as f:
                src = f.read()
        else:
            with urllib.request.urlopen(urllib.request.Request(UPDATE_URL, headers=hdr), timeout=90, context=SSLCTX) as r:
                src = r.read(30 << 20).decode("utf-8")
            m2 = re.search(r'^VERSION = "([\d.]+)"', src[:8192], re.M)
            if not m2 or m2.group(1) != v or "\ndef main():" not in src or 'if __name__ == "__main__":' not in src:
                raise ValueError("Download unvollständig – probier ich später nochmal")
            compile(src, "reelgen-%s.py" % v, "exec")     # kaputte Datei nie übernehmen
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst + ".part", "w", encoding="utf-8") as f:
                f.write(src)
            os.replace(dst + ".part", dst)
            logline("UPDATE geladen: v%s → v%s (GitHub) – aktiv nach dem Neustart" % (VERSION, v))
        UPDATE.update(state="ready", version=v, news=changelog_of(src, v))
    except Exception as e:
        UPDATE.update(state="error", error=str(e)[:200], checked=time.time())
        logline("Update-Prüfung (GitHub): %s" % str(e)[:200])
    finally:
        UPDATE_LOCK.release()
    return dict(UPDATE)


def update_loop():
    time.sleep(5)
    while True:
        fetch_update()
        time.sleep(6 * 3600)


def restart_now():
    """Neue Version sofort starten: gleicher Weg wie beim App-Start (self_update kopiert + startet neu)."""
    logline("NEUSTART für das Update auf v%s" % UPDATE.get("version"))
    os.environ.pop("REELGEN_REEXEC", None)              # die neue Version darf fehlende Pakete nachinstallieren
    sys.stdout.flush()
    if RUN_AS_APP:
        self_update()                                    # findet pys/reelgen-x.y.py und ersetzt diesen Prozess
    f = os.path.join(HOME, "pys", "reelgen-%s.py" % UPDATE.get("version"))
    if os.path.isfile(f):
        neu_exec([f] + sys.argv[1:])
