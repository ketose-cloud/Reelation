def idle_watch():
    """Als App: beendet sich von selbst, wenn 15 Minuten kein Browserfenster mehr offen ist."""
    while True:
        time.sleep(60)
        if time.time() - LAST_PING > 900 and not any(j.state == "running" for j in JOBS.values()):
            logline("Beendet (kein Fenster mehr offen)")
            os._exit(0)


def load_token():
    """Geheimes Token für die Oberfläche (bleibt gleich, damit offene Tabs nach einem Neustart weiter gehen)."""
    global TOKEN
    p = os.path.join(HOME, ".token")
    try:
        TOKEN = open(p, encoding="utf-8").read().strip()
    except OSError:
        TOKEN = ""
    if len(TOKEN) < 24:
        TOKEN = uuid.uuid4().hex + uuid.uuid4().hex
        with open(p, "w", encoding="utf-8") as f:
            f.write(TOKEN)
        try:
            os.chmod(p, 0o600)
        except OSError:
            pass


# ---------------------------------------------------------------- Eigenes Fenster (v1.9)
# Statt eines Browser-Tabs: ein richtiges Mac-Fenster (pywebview = WebKit wie Safari, aber ohne Tabs/Adressleiste).
# Fehlt pywebview, wird es im Hintergrund nachinstalliert; bis dahin öffnet sich Chrome/Edge/Brave im App-Modus
# (auch ohne Tabs), notfalls der normale Browser. In config.json: "window": "browser" = immer Browser.
CHROMIUMS = ["Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium", "Vivaldi"]


def want_window():
    return sys.platform == "darwin" and load_json(CFG, {}).get("window", "app") != "browser" \
        and os.environ.get("REELGEN_BROWSER") != "1"


def webview_ready():
    try:
        __import__("webview")
        return True
    except Exception:
        return False


def install_webview_bg():
    def run():
        logline("Fenster-Modus: installiere pywebview im Hintergrund …")
        ok = pip_install(["pywebview"], ["--use-pep517"])
        logline("Fenster-Modus: pywebview %s – ab dem nächsten Start eigenes Fenster" % ("installiert" if ok else "NICHT installiert"))
    threading.Thread(target=run, daemon=True).start()


def open_in_browser(url):
    """Seite im Standardbrowser öffnen (v2.60). True, wenn es geklappt hat."""
    try:
        if sys.platform == "darwin":
            return subprocess.run(["open", url], timeout=15).returncode == 0
        return webbrowser.open(url)
    except (OSError, subprocess.SubprocessError, webbrowser.Error) as e:
        logline("BROWSER: %r" % e)
        return False


def open_browser_window(url):
    """Chromium-Browser im App-Modus (eigenes Fenster ohne Tabs), sonst normaler Browser."""
    if sys.platform == "darwin" and want_window():
        for name in CHROMIUMS:
            for base in ("/Applications", os.path.expanduser("~/Applications")):
                if os.path.isdir(os.path.join(base, name + ".app")):
                    try:
                        subprocess.Popen(["open", "-na", os.path.join(base, name + ".app"), "--args", "--app=" + url,
                                          "--window-size=1440,920"])
                        return
                    except OSError:
                        pass
    webbrowser.open(url)


def fenster_voll():
    """Fenstermaße für einen vollen Bildschirm (v2.63): alles zwischen Menüleiste und Dock, wie nach einem Doppelklick auf
    die Titelleiste. {} = unbekannt. Nicht maximized=True von pywebview: Das rechnet das Dock nicht mit."""
    try:
        from AppKit import NSScreen
        s = NSScreen.mainScreen()
        g, v = s.frame(), s.visibleFrame()               # Mac-Koordinaten: Nullpunkt unten links
        if v.size.width < 600 or v.size.height < 400:
            return {}
        return {"width": int(v.size.width), "height": int(v.size.height), "x": int(v.origin.x - g.origin.x),
                "y": int(g.origin.y + g.size.height - v.origin.y - v.size.height)}
    except Exception as e:  # noqa
        logline("Fenstergröße: %r" % e)
        return {}


def run_window(url, own_server):
    """Eigenes Fenster (läuft im Haupt-Thread). Fenster zu = Programm aus. False, wenn es nicht geht."""
    try:
        import webview
    except Exception:
        return False
    try:
        webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True
    except Exception:
        pass
    try:
        mass = fenster_voll()
        logline("Fenster: %s" % (mass or "Standardgröße"))
        win = webview.create_window("Reelation", url, min_size=(1000, 680), background_color="#0b0d14", text_select=True,
                                    **(mass or {"width": 1440, "height": 920}))
        if own_server:
            # v2.0: Fenster zu = Prozess sofort weg. Vorher lief Python fensterlos weiter (Cocoa beendet die App nicht
            # mit dem letzten Fenster) → macOS hat beim nächsten Öffnen nur den unsichtbaren Prozess aktiviert.
            def closing():
                if any(j.state == "running" for j in JOBS.values()) and not ask_quit():
                    return False                          # weiter rendern, Fenster bleibt offen
            def closed():
                logline("BEENDET (Fenster geschlossen)")
                os._exit(0)
            win.events.closing += closing
            win.events.closed += closed
        gezogen_an()
        store = os.path.join(HOME, "fenster")
        os.makedirs(store, exist_ok=True)
        def icon():
            try:                                          # Dock-Symbol: unser Icon statt der Python-Rakete
                from AppKit import NSApplication, NSImage
                ic = os.path.join(bundle_arg() or "", "Reelation.icns")
                from PyObjCTools import AppHelper
                if os.path.isfile(ic) and not huelle_an():   # als Reelation nimmt der Dock Name und Symbol selbst aus dem App-Paket
                    AppHelper.callAfter(lambda: NSApplication.sharedApplication().setApplicationIconImage_(
                        NSImage.alloc().initWithContentsOfFile_(ic)))
                def front():                              # normales Programm mit Dock + Menü, Fenster nach vorn
                    app = NSApplication.sharedApplication()
                    app.setActivationPolicy_(0)
                    app.activateIgnoringOtherApps_(True)
                    try:
                        m = app.mainMenu().itemAtIndex_(0).submenu()
                        for i in range(m.numberOfItems()):
                            it = m.itemAtIndex_(i)
                            a = it.action() or ""
                            neu = {"hide:": "Reelation ausblenden", "terminate:": "Reelation beenden",
                                   "orderFrontStandardAboutPanel:": "Über Reelation"}.get(a.decode() if isinstance(a, bytes) else str(a))
                            if neu:
                                it.setTitle_(neu)
                    except Exception as e:  # noqa
                        logline("Menü: %r" % e)
                AppHelper.callAfter(front)
            except Exception:
                pass
        if huelle_an():
            fenster_daten()
        webview.start(icon, private_mode=False, storage_path=store, localization={
            "cocoa.menu.about": "Über", "cocoa.menu.services": "Dienste", "cocoa.menu.view": "Darstellung", "cocoa.menu.edit": "Bearbeiten",
            "cocoa.menu.hide": "Ausblenden:", "cocoa.menu.hideOthers": "Andere ausblenden", "cocoa.menu.showAll": "Alle einblenden",
            "cocoa.menu.quit": "Beenden:", "cocoa.menu.fullscreen": "Vollbild", "cocoa.menu.cut": "Ausschneiden", "cocoa.menu.copy": "Kopieren",
            "cocoa.menu.paste": "Einsetzen", "cocoa.menu.selectAll": "Alles auswählen"})
    except Exception as e:
        logline("Eigenes Fenster ging nicht (%r) → Browser" % e)
        return False
    if own_server:
        if any(j.state == "running" for j in JOBS.values()):
            logline("Fenster zu – warte, bis der laufende Job fertig ist")
            while any(j.state == "running" for j in JOBS.values()):
                time.sleep(2)
        logline("BEENDET (Fenster geschlossen)")
        os._exit(0)
    return True


def ask_quit():
    """Mac-Dialog beim Schließen, wenn noch gerendert wird. True = trotzdem beenden."""
    try:
        r = subprocess.run(["osascript", "-e", 'display dialog "Es wird gerade noch gerendert. Wenn du jetzt schließt, '
                            'ist das Video weg." buttons {"Weiter rendern", "Beenden"} default button 1 '
                            'with title "Reelation"'], capture_output=True, text=True, timeout=300)
        return "Beenden" in r.stdout
    except Exception:
        return True


def show_ui(url, own_server=True):
    """Oberfläche öffnen: eigenes Fenster, sonst Browser. Blockiert im Fenster-Modus bis zum Schließen."""
    if want_window():
        if webview_ready():
            if run_window(url, own_server):
                return
        else:
            install_webview_bg()
    threading.Timer(0.8 if own_server else 0, lambda: open_browser_window(url)).start()


def stop_old_server():
    """Läuft noch eine ältere Version (z. B. offener Tab von gestern)? Dann sauber beenden, damit die neue starten kann.
    Gibt die Version des laufenden Servers zurück (oder "")."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/ping" % PORT, timeout=3) as r:
            v = json.loads(r.read().decode() or "{}").get("version", "")
    except Exception:
        return ""
    if v and vtuple(v) < vtuple(VERSION):
        try:
            tok = open(os.path.join(HOME, ".token"), encoding="utf-8").read().strip()
            req = urllib.request.Request("http://127.0.0.1:%d/api/quit" % PORT, data=b"{}", method="POST",
                                         headers={"X-RG-Token": tok, "Content-Type": "application/json", "Host": "localhost"})
            urllib.request.urlopen(req, timeout=3).read()
            logline("Alte Version v%s lief noch – beendet, starte v%s" % (v, VERSION))
        except Exception as e:
            logline("Alte Version v%s ließ sich nicht beenden: %r" % (v, e))
    return v
