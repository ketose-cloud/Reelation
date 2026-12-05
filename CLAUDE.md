# CLAUDE.md – Projektgedächtnis für Claude Code

> Diese Datei liest Claude Code bei jedem Start automatisch. Halte sie aktuell –
> sie ist das „Langzeitgedächtnis“ des Projekts.

## Projekt
- **Name:** Reelation (Programm heißt in der Oberfläche „Reel-Generator“)
- **Zweck:** Lokale Mac-App, die zu Suchbegriffen freie Stock-Clips (Pixabay, Pexels,
  Internet Archive, Wikimedia) sucht, sie im Takt eines eigenen Songs schneidet, einen
  Look drüberlegt (VHS, Traum, Film, Nacht, Dusk …), optional den Songtext per
  Spracherkennung als animierte Untertitel einbrennt und ein fertiges MP4 für Reels/Shorts ausgibt.
- **Herkunft:** In einem normalen Claude-Chat gebaut (v1.0 → v1.5), am 2026-12-05 nach
  Claude Code migriert. Git-Historie: v1.41 (`chore: import from chat`) → v1.5.
  Details: `docs/UEBERGABE.md`.

## Tech-Stack
- **Sprache:** Python 3 (getestet mit 3.13; läuft mit der System-/python.org-Python auf macOS)
- **Architektur:** Eine einzige Datei `src/reelgen.py` (~2800 Zeilen):
  HTTP-Server aus der Standardbibliothek (`ThreadingHTTPServer`) + eingebettete
  Web-Oberfläche (HTML/CSS/JS im String `PAGE`) + Render-Pipeline über `ffmpeg`-Subprozesse.
- **Externe Programme:** `ffmpeg` (aus PATH, sonst automatisch über `imageio-ffmpeg`),
  macOS-Bordmittel `sips`, `iconutil`, `open` (nur für App-Installation/Finder).
- **Python-Pakete** (werden zur Laufzeit automatisch per `pip install --user` nachinstalliert,
  keine festen Versionen im Code – siehe `requirements.txt`):
  `certifi`, `imageio-ffmpeg` (nur ohne System-ffmpeg), `pillow` (Untertitel),
  `numpy` + `faster-whisper` (Spracherkennung).
- **Externe Dienste:** Pixabay-API (Schlüssel nötig), Pexels-API (optional, Schlüssel),
  archive.org (ohne Schlüssel), commons.wikimedia.org (ohne Schlüssel),
  api.datamuse.com (Begriffs-Ideen), Google-Fonts-Repo auf GitHub (Schriften-Download),
  Hugging Face (Whisper-Modelle, ~1,6 GB beim ersten Mal).
- **Zielplattform:** macOS (primär, inkl. selbst gebauter .app). Linux läuft für Suche/Render
  (getestet), Mac-spezifische Teile (App, iCloud-Export, Schrift-Fallbacks) nicht.

## Befehle
```bash
# Abhängigkeiten installieren (optional – das Programm installiert fehlende Pakete selbst)
python3 -m pip install --user -r requirements.txt
brew install ffmpeg            # optional, sonst wird imageio-ffmpeg genutzt

# Starten (öffnet http://localhost:8765 im Browser, Beenden mit Ctrl+C)
python3 src/reelgen.py

# Als Mac-App installieren (/Applications/Reel-Generator.app)
python3 src/reelgen.py --install

# Schnellcheck ohne Browser, in einem Test-HOME (Daten landen in $HOME/ReelGenerator)
HOME=/tmp/rg-test BROWSER=true python3 src/reelgen.py
curl -s localhost:8765/api/ping
```
Es gibt keinen Build-Schritt und (noch) keine Tests. Syntax-Check: `python3 -m py_compile src/reelgen.py`.

## Struktur
```
src/reelgen.py        Das komplette Programm (Server, UI, Pipeline, App-Installer)
docs/UEBERGABE.md     Übergabe Chat → Claude Code, was übernommen wurde und was nicht
docs/ROADMAP.md       Bugs, offene Punkte, nächste Schritte
docs/RECHERCHE.md     Vergleichbare Projekte / Bibliotheken zum Übernehmen (folgt)
config.example.json   Vorlage für ~/ReelGenerator/config.json (ohne Schlüssel)
scripts/              Hilfsskripte (Repo-Setup)
```

### Aufbau von `src/reelgen.py` (Abschnitte in Dateireihenfolge)
| Abschnitt | Inhalt |
|---|---|
| Setup | Pfade, `VERSION`, `CHANGELOG`, `FORMATS`, `ensure_deps()` |
| Lernen | `learn()`, `rank()`, `record_event()` – Vorlieben in `prefs.json` / `events.jsonl` |
| Quellen | `search_pixabay/pexels/archive/wikimedia`, `http_json()` mit 24-h-Cache, `download()` |
| Schnitt | `plan_rhythm()`, `look_chain()` (ffmpeg-Filter pro Look), `seg_filter()`, `measure_activity()`, `detect_crop()` |
| Jobs | `Job`, `build()`, `plan_picks()`, `plan_phrase()`, `plan_transitions()`, `render_variant()`, `relook()`, `look_previews()` |
| Text | `transcribe()` (faster-whisper), `tidy_words()`, `align_lyrics()`, `caption_png()` (Pillow), `burn_captions()`, `lofi_pass()`, `finish_video()` |
| Web-Oberfläche | `PAGE` (HTML/JS), Handler `H` mit allen `/api/*`-Routen |
| Mac-App | `install_app()`, `self_update()`, `idle_watch()`, `main()` |

### Laufzeitdaten (NICHT im Repo) – alles unter `~/ReelGenerator/`
`config.json` (API-Schlüssel + letzte Einstellungen), `prefs.json`, `events.jsonl`, `used.json`,
`log.txt`, `app.log`, `search_cache.json`, `clips/`, `videos/`, `songs/`, `tmp/` (Rezepte,
Basis-Videos, Look-Vorschauen), `fonts/`, `app/reelgen.py` (Kopie, die die Mac-App startet).

## Arbeitsregeln für Claude
1. **Erst lesen, dann ändern.** Vor größeren Änderungen kurz den Plan nennen.
2. **Kleine, nachvollziehbare Commits** im Format *Conventional Commits*:
   `feat:`, `fix:`, `refactor:`, `docs:`, `chore:`, `test:`.
3. **Nie direkt auf `main` experimentieren** – Features auf Branches
   (`feat/<kurzname>`), dann Pull Request.
4. **Keine Secrets committen** (`.env`, `config.json`, Keys). Vorlagen gehören in `config.example.json` / `.env.example`.
5. Nach jeder Änderung: mindestens `py_compile` + Server-Schnellcheck (siehe Befehle), bevor committet wird.
6. Bekannte offene Punkte stehen in `docs/ROADMAP.md` – dort abhaken und ergänzen.
7. Antworte auf Deutsch. UI-Texte und Log-Meldungen im Programm sind ebenfalls Deutsch (Du-Form, einfach).
8. **Bei jeder Version:** `VERSION` und `CHANGELOG` oben in `src/reelgen.py` hochzählen –
   die Mac-App und das Self-Update vergleichen genau diese Zeile (`^VERSION = "x.y"`).
9. Der Dateiname muss mit `reelgen` beginnen und auf `.py` enden (Self-Update sucht danach).

## Design-Entscheidungen & Workarounds (aus dem Chat übernommen)
**Architektur / Verteilung**
- *Eine Datei, nur Standardbibliothek für den Server:* Der Nutzer bekommt Updates als einzelne
  `reelgen-x.y.py` in „Downloads“; keine Installation von Frameworks nötig.
- *Abhängigkeiten werden zur Laufzeit nachinstalliert* (`pip install --user`, Fallback
  `--break-system-packages`, notfalls `ensurepip`), danach Neustart über `os.execv`
  (Schutz vor Endlosschleife: Umgebungsvariable `REELGEN_REEXEC`). Schwere Pakete
  (faster-whisper, numpy, pillow) erst beim ersten Gebrauch (`lazy_import`).
- *`certifi` für SSL:* python.org-Python auf macOS hat oft keine CA-Zertifikate.
- *Selbst gebaute Mac-App:* `install_app()` schreibt ein `.app`-Bundle mit Shell-Launcher,
  `Info.plist` (`LSUIElement` = kein Dock-Icon) und Icon (Base64-PNG → `sips`/`iconutil`).
  Programmcode liegt in `~/ReelGenerator/app/reelgen.py`.
- *Self-Update:* Beim App-Start wird die höchste `VERSION` aus `~/Downloads/reelgen*.py` und
  `~/ReelGenerator/pys/` übernommen. Startet man eine neuere Version im Terminal, wird die App mitaktualisiert.
- *Auto-Beenden:* Als App beendet sich der Server nach 15 min ohne `/api/ping` vom Browser.
- *Nur ein Job gleichzeitig* (Generieren, Neu-Rendern, Erkennen), Port fest 8765, nur 127.0.0.1.

**Quellen & Lizenzen**
- *Suchergebnisse 24 h cachen* (Pixabay-Bedingung); der API-Schlüssel wird aus dem Cache-Key entfernt.
- *Pixabay sucht auf Englisch und Deutsch*, nur `video_type=film`, `safesearch=true`.
- *Nur gemeinfreies Material* aus Internet Archive (Prelinger oder Public-Domain-Lizenz,
  jeweils kleinste MP4 < 400 MB) und Wikimedia (nur PD/CC0, Dubletten per Titel-Stamm gefiltert).
- *Quellenliste* `<video>_quellen.txt` wird neben jedes Video geschrieben (Attribution).
- *Variante wählen:* kleinste Auflösung, die das Zielformat (≤5 % Hochskalieren) abdeckt, max. 2560 px.

**Schnitt & Look**
- *Schnitte im Takt:* Längen in Takten (BPM, Standard 120), optionaler „Drop“ (Sekunde oder ~35 %).
  Ohne feste Länge: „organische“ Länge 15–40 s, eingerastet auf volle 8-Takt-Abschnitte.
- *Bewegungsanalyse* (`measure_activity`): Graustufen 48×27 bei 4 fps; Startpunkte mit wenig
  Bewegung/Detail werden gemieden, das schwächste Viertel zählt stark.
- *Balken-Erkennung* (`detect_crop`): nur symmetrische Balken ≥ 4 %, an 3 Stellen gemessen –
  damit dunkle Szenen (Nacht, Weltall) nicht angeschnitten werden.
- *Bumerang statt Zeitlupe*, wenn ein Einzelclip kürzer als der Song-Ausschnitt ist.
- *Langsamer Ken-Burns-Effekt* (Zoom 1,06–1,18 + Schwenk) auf jedem Schnitt.
- *Kein Ausblenden am Ende*, damit das Video sauber loopt.
- *Looks sind reine ffmpeg-Filterketten* (`look_chain`); „Chaos“-Effekte zufällig pro Schnitt.
- *Gleicher Stil = gleiche Schnitte* bei Varianten, damit man Looks fair vergleichen kann.
- *Rezept + Basis-Video:* Jedes Video speichert `tmp/recipe_*.json` (Schnitte) und
  `tmp/base_*.mp4` (ohne Text/Lo-Fi). So gehen „neuer Look“, „neuer Schnitt“, Text und Lo-Fi
  in Sekunden, ohne neu zu suchen/laden.
- *Lo-Fi* = klein rechnen, grob als MPEG-4 komprimieren, wieder hochskalieren + nachschärfen.

**Text / Untertitel**
- *faster-whisper auf CPU, int8,* Modell `large-v3-turbo` (Fallback `medium`), „schnell“ = `small`.
- *Audio wird selbst dekodiert* (ffmpeg → WAV → `wave` + numpy) statt über PyAV –
  Workaround für den Fehler „unexpected keyword argument 'metadata_errors'“ (PyAV-Versionskonflikt).
- *Stimme vorfiltern:* Mitte (L+R), Hochpass 140 Hz, Tiefpass 7,5 kHz, `dynaudnorm`.
- *Halluzinationsfilter* (Regex „Untertitel … ZDF“, „thanks for watching“ …) + `no_speech_prob`.
- *`tidy_words`:* Whisper zieht Wörter in Pausen hinein → überlange Wörter auf realistische
  Sprechdauer kürzen (v1.5: „Text nur, während wirklich gesungen wird“).
- *`align_lyrics`:* Eingefügter Songtext wird per `difflib` auf erkannte Wörter gelegt –
  Schreibweise vom Nutzer, Timing von der Erkennung. Songtext dient auch als `initial_prompt`.
- *Untertitel als PNG (Pillow) + `overlay`* statt ffmpeg `drawtext`: erlaubt VHS-Verschmieren,
  Farbgeister, gestreckte Schriften, Farbwechsel mitten in der Zeile, Jitter.
- *Schriften* Anton / Bebas Neue / Archivo Black (OFL) werden aus dem Google-Fonts-Repo geladen;
  Fallback Impact/Arial Black/DejaVu.

**Workflow**
- *Export* verschiebt das Video in den iCloud-Ordner „clip transfer“ (auf dem Mac gelöscht),
  Quellenliste bleibt in `~/ReelGenerator/videos`.
- *„Stauchen“* (`/api/squash`): Video auf z. B. 1920×408 zusammendrücken (Ultra-Wide-Look).
- *Lernen aus Verhalten:* Gezeigt/gewählt/weggeklickt pro Quelle, Länge, Format und Clip-ID;
  Ranking mit Glättung + Zufall (0,6–1,4); Clips, die 3× ungewählt blieben, fliegen raus;
  die letzten 3000 benutzten Clip-IDs werden nach hinten sortiert.
