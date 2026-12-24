APP_DIR = os.path.join(HOME, "app")
APP_NAME = "Reelation.app"
OLD_APP_NAMES = ("Reel-Generator.app",)        # v2.22: umbenannt – die alte App wird beim Update umbenannt (Dock-Eintrag bleibt)
RUN_AS_APP = "--app" in sys.argv
TOKEN = ""
LAST_PING = time.time()
ICON_PNG = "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"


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
exec "$PY" "$SCRIPT" --app --bundle "$RES" >> "$RG/app.log" 2>&1
"""


def icns_bytes(png):
    """Mac-Icon (.icns) ohne Zusatzprogramme: ein 512-px-PNG im Eintrag „ic09“."""
    entry = b"ic09" + struct.pack(">I", len(png) + 8) + png
    return b"icns" + struct.pack(">I", len(entry) + 8) + entry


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
    with open(os.path.join(res, "icon.icns"), "wb") as f:
        f.write(icns_bytes(base64.b64decode(ICON_PNG)))
    plist = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
             '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict>'
             '<key>CFBundleName</key><string>Reelation</string>'
             '<key>CFBundleDisplayName</key><string>Reelation</string>'
             '<key>CFBundleIdentifier</key><string>de.macbookmike.reelgenerator</string>'
             '<key>CFBundleExecutable</key><string>reelgen</string>'
             '<key>CFBundleIconFile</key><string>icon</string>'
             '<key>CFBundlePackageType</key><string>APPL</string>'
             '<key>CFBundleShortVersionString</key><string>%s</string>'
             '<key>CFBundleVersion</key><string>%s</string>'
             '<key>LSMinimumSystemVersion</key><string>11.0</string>'
             '<key>LSUIElement</key><true/>'
             '<key>NSHighResolutionCapable</key><true/></dict></plist>\n' % (VERSION, VERSION))
    with open(os.path.join(app, "Contents", "Info.plist"), "w", encoding="utf-8") as f:
        f.write(plist)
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
