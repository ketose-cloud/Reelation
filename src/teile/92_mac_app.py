APP_DIR = os.path.join(HOME, "app")
APP_NAME = "Reelation.app"
OLD_APP_NAMES = ("Reel-Generator.app",)        # v2.22: umbenannt – die alte App wird beim Update umbenannt (Dock-Eintrag bleibt)
RUN_AS_APP = "--app" in sys.argv
TOKEN = ""
LAST_PING = time.time()
APP_ID = "de.macbookmike.reelgenerator"


def vtuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except ValueError:
        return (0,)


def file_version(path):
    try:
        with open(path, encoding="utf-8") as f:
            head = f.read(6000)
        m = re.search(r'^VERSION = "([\d.]+)"', head, re.M)
        return m.group(1) if m else ""
    except OSError:
        return ""


def installed_app():
    for name in (APP_NAME,) + OLD_APP_NAMES:
        for base in ("/Applications", os.path.expanduser("~/Applications")):
            p = os.path.join(base, name)
            if os.path.isdir(p):
                return p
    return None


APP_LAUNCHER = r"""#!/bin/bash
# Reelation: startet ohne Terminal. Sucht ein Python ab 3.10, nimmt die neueste Programmversion
# (~/ReelGenerator/app/reelgen.py oder die in der App eingebaute) und öffnet die Oberfläche im Browser.
RES="$(cd "$(dirname "$0")/../Resources" && pwd)"
RG="$HOME/ReelGenerator"
mkdir -p "$RG"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH:/usr/bin:/bin"
export LANG="de_DE.UTF-8"
SCRIPT="$RG/app/reelgen.py"
[ -f "$SCRIPT" ] || SCRIPT="$RES/reelgen.py"
PY=""
for c in __PREFERRED__ /Library/Frameworks/Python.framework/Versions/3.15/bin/python3 /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 \
         /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 \
         /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 /Library/Frameworks/Python.framework/Versions/3.10/bin/python3 \
         /opt/homebrew/bin/python3 /usr/local/bin/python3; do
  if [ -x "$c" ] && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  osascript -e 'display dialog "Für Reelation brauchst du Python 3 (ab Version 3.10). Ich öffne die Download-Seite – nach der Installation die App einfach nochmal starten." buttons {"OK"} default button 1 with title "Reelation"' >/dev/null 2>&1
  open "https://www.python.org/downloads/macos/"
  exit 1
fi
cd "$RG"
# v2.53: Python läuft als „Reelation“ (eigenes Programm im App-Paket), nicht mehr als „Python“. Geht das nicht, startet er wie früher.
BIN="$(cd "$(dirname "$0")" && pwd)/Reelation"
export REELATION_HUELLE=aus
if [ ! -x "$BIN" ] || [ "$PY" != "$(cat "$RES/python.txt" 2>/dev/null)" ]; then
  export REELATION_HUELLE=fehlt
elif [ ! -e "$RG/.huelle_aus" ] && [ ! -e "$RG/.huelle_start" ] && [ "$(__PYVENV_LAUNCHER__="$PY" "$BIN" -c 'import sys, ssl; print(sys.executable)' 2>>"$RG/app.log")" = "$PY" ]; then
  date > "$RG/.huelle_start"
  export REELATION_HUELLE="$BIN"
  export __PYVENV_LAUNCHER__="$PY"
  exec "$BIN" "$SCRIPT" --app --bundle "$RES" >> "$RG/app.log" 2>&1
fi
exec "$PY" "$SCRIPT" --app --bundle "$RES" >> "$RG/app.log" 2>&1
"""


# v2.53 – „das soll als gescheite App angezeigt werden“ (im Dock stand „Python“): macOS nimmt Namen und Symbol aus dem App-Paket, in dem das laufende
# Programm liegt – und das war Python.app. Das Startprogramm von Python ist nur ~100 KB und lädt sein Framework über einen festen Pfad; eine Kopie davon in
# Reelation.app/Contents/MacOS/Reelation verhält sich gleich (gleicher Umweg wie python3 → Python.app: __PYVENV_LAUNCHER__), gehört für macOS aber zu Reelation.
def huelle_bin(app):
    return os.path.join(app, "Contents", "MacOS", "Reelation")


def huelle_an():
    """Läuft dieses Programm gerade als Reelation (nicht als Python)?"""
    return os.path.isabs(os.environ.get("REELATION_HUELLE", ""))


def huelle_test(prog):
    try:
        r = subprocess.run([prog, "-c", "import sys, ssl; print(sys.executable)"], capture_output=True, text=True, timeout=30,
                           env=dict(os.environ, __PYVENV_LAUNCHER__=sys.executable))
        return r.returncode == 0 and r.stdout.strip() == sys.executable
    except (OSError, subprocess.SubprocessError):
        return False


def huelle_passt(app):
    try:
        with open(os.path.join(app, "Contents", "Resources", "python.txt"), encoding="utf-8") as f:
            return f.read().strip() == sys.executable and os.access(huelle_bin(app), os.X_OK)
    except OSError:
        return False


def huelle_bauen(app):
    """Startprogramm von Python als „Reelation“ ins App-Paket legen. False = geht hier nicht, dann startet die App wie früher."""
    import sysconfig
    if sys.platform != "darwin":
        return False
    src = os.path.join(sys.base_prefix, "Resources", "Python.app", "Contents", "MacOS", sysconfig.get_config_var("PYTHONFRAMEWORK") or "Python")
    if not os.path.isfile(src):
        logline("App-Hülle: kein Framework-Python (%s) – im Dock steht weiter Python" % sys.base_prefix)
        return False
    if huelle_passt(app) and huelle_test(huelle_bin(app)):
        return True
    tmp = os.path.join(APP_DIR, "Reelation.neu")            # außerhalb des Pakets signieren → Signatur hängt nicht an der Versionsnummer,
    os.makedirs(APP_DIR, exist_ok=True)                    # macOS fragt also nicht nach jedem Update neu nach Ordner-Rechten
    shutil.copyfile(src, tmp)
    os.chmod(tmp, 0o755)
    r = subprocess.run(["/usr/bin/codesign", "--force", "--sign", "-", "--identifier", APP_ID, tmp], capture_output=True, text=True)
    if r.returncode or not huelle_test(tmp):
        logline("App-Hülle: eigenes Programm läuft nicht (%s) – im Dock steht weiter Python" % (r.stderr.strip()[-200:] or "Test"))
        os.remove(tmp)
        return False
    shutil.move(tmp, huelle_bin(app) + ".neu")
    os.replace(huelle_bin(app) + ".neu", huelle_bin(app))
    with open(os.path.join(app, "Contents", "Resources", "python.txt"), "w", encoding="utf-8") as f:
        f.write(sys.executable)
    return True


def huelle_ok():
    """Die Oberfläche ist da → der Start als Reelation hat geklappt."""
    global HUELLE_OK
    if HUELLE_OK or not huelle_an():
        return
    HUELLE_OK = True
    for n in (".huelle_start", ".huelle_zahl"):
        try:
            os.remove(os.path.join(HOME, n))
        except OSError:
            pass


HUELLE_OK = False


def huelle_rueckfall():
    """Vom Starter auf den alten Weg geschickt: einmal kann Zufall sein (gleich wieder beendet), beim zweiten Mal bleibt es bis zur nächsten Version so."""
    z, st = os.path.join(HOME, ".huelle_zahl"), os.path.join(HOME, ".huelle_start")
    if os.environ.get("REELATION_HUELLE") != "aus" or not os.path.exists(st):
        return
    try:
        n = int(open(z).read() or 0) + 1 if os.path.exists(z) else 1
        with open(z, "w") as f:
            f.write(str(n))
        os.replace(st, os.path.join(HOME, ".huelle_aus")) if n >= 2 else os.remove(st)
        logline("App-Hülle: letzter Start als Reelation kam nicht bis zum Fenster (%d×) – diesmal normaler Start" % n)
    except (OSError, ValueError) as e:
        logline("App-Hülle: %r" % e)


def neu_exec(args):
    """Dieses Programm durch einen neuen Python-Start ersetzen – als Reelation, wenn es gerade als Reelation läuft."""
    if huelle_an() and os.access(os.environ["REELATION_HUELLE"], os.X_OK):
        b = os.environ["REELATION_HUELLE"]
        os.environ["__PYVENV_LAUNCHER__"] = sys.executable
        os.execv(b, [b] + args)
    os.execv(sys.executable, [sys.executable] + args)


def neu_ueber_app(app):
    """Einmalig nach dem Umbau: beenden und die App ganz normal öffnen lassen, damit macOS sie von Anfang an als Reelation führt."""
    mark = os.path.join(HOME, ".huelle_neu")
    try:
        if time.time() - os.path.getmtime(mark) < 120:       # nie im Kreis
            return
    except OSError:
        pass
    with open(mark, "w") as f:
        f.write(VERSION)
    env = {k: v for k, v in os.environ.items() if not k.startswith("REELATION_") and k not in ("__PYVENV_LAUNCHER__", "REELGEN_REEXEC")}
    logline("App-Hülle fertig – öffne Reelation neu")
    subprocess.Popen(["/bin/sh", "-c", 'while kill -0 "$1" 2>/dev/null; do sleep 0.1; done; sleep 0.6; open -n "$2" || '
                      'REELATION_HUELLE=aus exec "$3" "$4" --app --bundle "$2/Contents/Resources"', "sh", str(os.getpid()), app, sys.executable,
                      os.path.join(APP_DIR, "reelgen.py")], env=env, start_new_session=True, cwd=HOME,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    os._exit(0)


def fenster_daten():
    """WebKit merkt sich Einstellungen der Oberfläche je Programm: beim ersten Start als Reelation die von „Python“ mitnehmen."""
    lib = os.path.expanduser("~/Library/WebKit")
    src, dst = os.path.join(lib, "org.python.python", "WebsiteData"), os.path.join(lib, APP_ID, "WebsiteData")
    if os.path.isdir(src) and not os.path.exists(dst):
        try:
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copytree(src, dst + ".neu", dirs_exist_ok=True)
            os.replace(dst + ".neu", dst)
            logline("Einstellungen der Oberfläche übernommen")
        except (OSError, shutil.Error) as e:
            logline("Einstellungen der Oberfläche nicht übernommen: %r" % e)


def write_app_bundle(app, preferred_python=""):
    """Schreibt das komplette .app-Paket. Läuft überall (auch zum Vorab-Bauen auf Linux)."""
    import base64
    mac, res = os.path.join(app, "Contents", "MacOS"), os.path.join(app, "Contents", "Resources")
    os.makedirs(mac, exist_ok=True)
    os.makedirs(res, exist_ok=True)
    pref = ('"%s"' % preferred_python) if preferred_python and '"' not in preferred_python else ""
    launcher = os.path.join(mac, "reelgen")
    with open(launcher, "w", encoding="utf-8", newline="\n") as f:
        f.write(APP_LAUNCHER.replace("__PREFERRED__", pref))
    os.chmod(launcher, 0o755)
    shutil.copyfile(os.path.abspath(__file__), os.path.join(res, "reelgen.py"))
    for old in ("icon.icns",):                            # neuer Dateiname, sonst zeigt der Dock das alte Symbol aus dem Zwischenspeicher
        if os.path.exists(os.path.join(res, old)):
            os.remove(os.path.join(res, old))
    with open(os.path.join(res, "Reelation.icns"), "wb") as f:
        f.write(base64.b64decode(ICON_ICNS))
    # Mit eigenem Fenster ein normales Programm im Dock; ohne (Browser) hüpft es sonst endlos, weil es sich nie beim Dock meldet
    agent = "" if sys.platform == "darwin" and want_window() and webview_ready() else "<key>LSUIElement</key><true/>"
    plist = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
             '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict>'
             '<key>CFBundleName</key><string>Reelation</string>'
             '<key>CFBundleDisplayName</key><string>Reelation</string>'
             '<key>CFBundleIdentifier</key><string>' + APP_ID + '</string>'
             '<key>CFBundleExecutable</key><string>reelgen</string>'
             '<key>CFBundleIconFile</key><string>Reelation</string>'
             '<key>CFBundlePackageType</key><string>APPL</string>'
             '<key>CFBundleShortVersionString</key><string>%s</string>'
             '<key>CFBundleVersion</key><string>%s</string>'
             '<key>LSMinimumSystemVersion</key><string>11.0</string>'
             '<key>LSApplicationCategoryType</key><string>public.app-category.video</string>'
             '<key>LSArchitecturePriority</key><array><string>arm64</string><string>x86_64</string></array>'
             '<key>CFBundleInfoDictionaryVersion</key><string>6.0</string>'
             '<key>CFBundleDevelopmentRegion</key><string>de</string>'
             '<key>CFBundleAllowMixedLocalizations</key><true/>'
             '<key>NSAppTransportSecurity</key><dict><key>NSAllowsArbitraryLoads</key><true/><key>NSAllowsLocalNetworking</key><true/></dict>'
             '<key>NSDownloadsFolderUsageDescription</key><string>Für deine eigenen Clips im Ordner Reel-Clips und für Updates.</string>'
             '<key>NSAppleEventsUsageDescription</key><string>Zum Anzeigen von Dateien im Finder und für Hinweise.</string>'
             '%s<key>NSHighResolutionCapable</key><true/></dict></plist>\n' % (VERSION, VERSION, agent))
    with open(os.path.join(app, "Contents", "Info.plist"), "w", encoding="utf-8") as f:
        f.write(plist)
    if sys.platform == "darwin":
        try:
            os.remove(os.path.join(HOME, ".huelle_aus"))     # neue Version → neuer Versuch
        except OSError:
            pass
        try:
            ok = huelle_bauen(app)
        except Exception as e:  # noqa
            logline("App-Hülle: %r" % e)
            ok = False
        if not ok:                                           # geht hier nicht → bis zur nächsten Version nicht bei jedem Start neu probieren
            open(os.path.join(HOME, ".huelle_aus"), "w").close()
        subprocess.run(["touch", app], capture_output=True)  # macOS die neuen Angaben (Name, Symbol, Dock) sofort lesen lassen
        subprocess.run(["/System/Library/Frameworks/CoreServices.framework/Frameworks/LaunchServices.framework/Support/lsregister", "-f", app],
                       capture_output=True) if os.path.isdir("/System/Library") else None
    return app


def bundle_version(app):
    try:
        with open(os.path.join(app, "Contents", "Info.plist"), encoding="utf-8") as f:
            m = re.search(r"CFBundleShortVersionString</key><string>([\d.]+)<", f.read())
        return m.group(1) if m else ""
    except OSError:
        return ""


def install_app():
    """Baut eine echte Mac-App (Programme → Reelation). Sie startet den Generator ohne Terminal
    und öffnet ihn im Browser. Das Programm selbst liegt in ~/ReelGenerator/app/reelgen.py."""
    if sys.platform != "darwin":
        raise UserError("Die App-Installation geht nur auf dem Mac.")
    os.makedirs(APP_DIR, exist_ok=True)
    me, dst = os.path.abspath(__file__), os.path.join(APP_DIR, "reelgen.py")
    if me != dst:
        shutil.copyfile(me, dst)
    app = installed_app()
    if not app:
        for base in ("/Applications", os.path.expanduser("~/Applications")):
            try:
                os.makedirs(base, exist_ok=True)
                t = os.path.join(base, ".rg_test")
                open(t, "w").close()
                os.remove(t)
                app = os.path.join(base, APP_NAME)
                break
            except OSError:
                continue
    if not app:
        raise UserError("Kein Ordner „Programme“ beschreibbar.")
    write_app_bundle(app, sys.executable)
    subprocess.run(["touch", app], capture_output=True)
    return app


def bundle_arg():
    if "--bundle" in sys.argv:
        i = sys.argv.index("--bundle")
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return ""
