# v2.38 – „generell ein Auflösungsding, wie bei CharlieScreen, die gängigen coolen Größen“: Video + Text in jeder dieser Größen
FORMATS = {
    "squash":    (1920, 1080, "Squash (16:9 bauen, danach selbst stauchen)"),
    "p45":       (1080, 1350, "Feed 4:5"),
    "l54":       (1350, 1080, "Quer 5:4"),
    "l43":       (1440, 1080, "Quer 4:3"),
    "w219":      (2560, 1080, "Kino 21:9"),
    "wide":      (1920, 408,  "Ultra-Wide-Streifen"),
    "cinema":    (1920, 816,  "Kino 2.35:1"),
    "reel":      (1080, 1920, "Reel 9:16 (Vollbild)"),
    "square":    (1080, 1080, "Quadrat 1:1"),
    "landscape": (1920, 1080, "Quer 16:9"),
}
LOOKS = ["vhs", "organic", "dream", "film", "night", "clean"]
FILM_LUTS = ("kino", "portrait", "kunstlicht", "bleich")
MIX_LOOKS = ["vhs", "dusk", "neonnoir", "sw", "organic"]


# ---------------------------------------------------------------- Setup
def pip_install(pkgs, opts=()):
    base = [sys.executable, "-m", "pip", "install", "--user", "--quiet", "--disable-pip-version-check"] + list(opts)
    for extra in ([], ["--break-system-packages"]):
        if subprocess.run(base + extra + pkgs).returncode == 0:
            return True
    subprocess.run([sys.executable, "-m", "ensurepip", "--user"])
    return subprocess.run(base + pkgs).returncode == 0


def user_agent():
    ua = UA_BASE % (VERSION, sys.version_info[0], sys.version_info[1])
    contact = str(load_json(CFG, {}).get("contact") or "").strip()[:120] if os.path.exists(CFG) else ""
    return ua.replace(";", "; " + contact + ";", 1) if contact else ua


def ensure_deps():
    global FFMPEG, SSLCTX
    missing = []
    import importlib.util
    if importlib.util.find_spec("certifi") is None:
        missing.append("certifi")
    ff = shutil.which("ffmpeg")
    if not ff:
        if importlib.util.find_spec("imageio_ffmpeg") is None:
            missing.append("imageio-ffmpeg")
    if missing and not os.environ.get("REELGEN_REEXEC"):
        print("Einmalige Einrichtung: installiere " + ", ".join(missing) + " … (dauert kurz)")
        if not pip_install(missing):
            print("\nInstallation hat nicht geklappt. Schick mir die Meldung oben, dann helfe ich weiter.")
            sys.exit(1)
        os.environ["REELGEN_REEXEC"] = "1"
        os.execv(sys.executable, [sys.executable] + sys.argv)
    if not ff:
        try:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            print("ffmpeg konnte nicht eingerichtet werden.")
            sys.exit(1)
    FFMPEG = ff
    try:
        import certifi
        SSLCTX = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        SSLCTX = ssl.create_default_context()


def load_json(p, d):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return d


def save_json(p, v):
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)


class UserError(Exception):
    pass
