def main():
    if "--build-app" in sys.argv:
        i = sys.argv.index("--build-app")
        out = sys.argv[i + 1] if i + 1 < len(sys.argv) else "."
        print("App gebaut: %s" % write_app_bundle(os.path.join(out, APP_NAME)))
        return
    if "--install" in sys.argv:
        for d in (HOME, TMP):
            os.makedirs(d, exist_ok=True)
        print("Installiert: %s\nAb jetzt startest du Reelation aus „Programme“." % install_app())
        subprocess.run(["open", installed_app()])
        return
    os.environ.pop("__PYVENV_LAUNCHER__", None)
    if RUN_AS_APP:
        try:
            self_update()
        except Exception as e:
            logline("Update-Prüfung fehlgeschlagen: %r" % e)
    else:
        # Neuere Version aus dem Terminal gestartet → installierte App gleich mit aktualisieren
        try:
            appf = os.path.join(APP_DIR, "reelgen.py")
            if installed_app() and os.path.isfile(appf) and vtuple(VERSION) > vtuple(file_version(appf)):
                install_app()
                logline("App auf v%s aktualisiert" % VERSION)
        except Exception as e:
            logline("App-Aktualisierung fehlgeschlagen: %r" % e)
    ensure_deps()
    for d in (HOME, CLIPS, OUT, TMP, SONGS):
        os.makedirs(d, exist_ok=True)
    load_token()
    url = "http://localhost:%d" % PORT
    srv = None
    for attempt in range(6):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
            break
        except OSError:
            if attempt == 0:
                v = stop_old_server()
                if v and vtuple(v) >= vtuple(VERSION):
                    break                                  # gleiche/neuere Version läuft schon → nur Fenster öffnen
            time.sleep(0.7)
    if srv is None:
        print("Reelation läuft schon. Öffne %s" % url)
        logline("Läuft schon – öffne nur das Fenster")
        huelle_ok()
        show_ui(url, own_server=False)
        return
    logline("START v%s%s" % (VERSION, " (App%s)" % (" als Reelation" if huelle_an() else "") if RUN_AS_APP else ""))
    try:
        logline("ffmpeg: %s · %s" % (FFMPEG, subprocess.run([FFMPEG, "-version"], stdin=subprocess.DEVNULL, capture_output=True, timeout=20)
                                     .stdout.decode("utf-8", "ignore").split("\n")[0][:90]))
    except Exception as e:  # noqa
        logline("ffmpeg: %s · %r" % (FFMPEG, e))
    print("\n  Reelation v%s läuft: %s\n  Videos: %s\n  Beenden: Ctrl+C\n" % (VERSION, url, OUT))
    if RUN_AS_APP:      # Sicherheitsnetz: ohne offenes Fenster (kein /api/ping) nach 15 min von selbst beenden
        threading.Thread(target=idle_watch, daemon=True).start()
    if RUN_AS_APP or os.environ.get("REELGEN_UPDATE_URL"):
        threading.Thread(target=update_loop, daemon=True).start()   # Updates von GitHub (im Terminal nur zum Testen)
    if os.environ.get("REELGEN_NO_CLIP") != "1":
        clip_start(logline)                               # Bild-KI im Hintergrund (nur mit PyTorch)
    threading.Timer(8.0, lambda: cleanup_files()).start()   # v2.18: alte, nicht gesendete Videos + Zwischendateien weg
    threading.Timer(12.0, fonts_prefetch).start()        # v2.26: Schriften der Profile schon mal laden (sonst wartet die erste Vorschau)
    threading.Timer(20.0, wann_start).start()            # v2.97: Timing-Modell einmalig holen (355 MB)
    threading.Thread(target=own_watch, daemon=True).start()  # v2.21: Ordner Reel-Clips beobachten
    threading.Thread(target=tune_loop, daemon=True).start()  # v2.34: Erkennung testet sich selbst an deinen Korrekturen
    threading.Thread(target=gleich_loop, daemon=True).start()  # v3.3: gleiche Songs erkennen
    if want_window() and webview_ready():
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        show_ui(url)                                      # blockiert, bis das Fenster zu ist
        if not RUN_AS_APP:
            return
    else:
        show_ui(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")


def crash_dialog(e):
    """Als App gibt es kein Terminal: Fehler beim Start als Mac-Dialog zeigen statt still nichts zu tun."""
    msg = ("Reelation konnte nicht starten:\n%s\n\nDetails stehen in ~/ReelGenerator/app.log – "
           "schick die Datei gern an Claude." % str(e)[:300]).replace('"', "'").replace("\\", "/")
    try:
        subprocess.run(["osascript", "-e", 'display dialog "%s" buttons {"OK"} default button 1 with title "Reelation"' % msg],
                       timeout=120)
    except Exception:
        pass


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        try:
            logline("STARTFEHLER: %r" % e)
        except Exception:
            pass
        if RUN_AS_APP and sys.platform == "darwin":
            crash_dialog(e)
        raise
