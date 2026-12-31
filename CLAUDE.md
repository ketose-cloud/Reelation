# CLAUDE.md – Projektgedächtnis für Claude Code

> Diese Datei liest Claude Code bei jedem Start automatisch. Halte sie aktuell –
> sie ist das „Langzeitgedächtnis“ des Projekts.

## Projekt
- **Name:** Reelation (seit v2.22 auch in der Oberfläche und als `Reelation.app`; vorher „Reel-Generator“ – Datenordner bleibt `~/ReelGenerator`, Dateiname `reelgen*.py`)
- **Zweck:** Lokale Mac-App, die zu Suchbegriffen freie Stock-Clips (Pixabay, Pexels,
  Internet Archive, Wikimedia) sucht, sie im Takt eines eigenen Songs schneidet, einen
  Look drüberlegt (VHS, Traum, Film, Nacht, Dusk …), optional den Songtext per
  Spracherkennung als animierte Untertitel einbrennt und ein fertiges MP4 für Reels/Shorts ausgibt.
- **Herkunft:** In einem normalen Claude-Chat gebaut (v1.0 → v1.5), am 2026-12-05 nach
  Claude Code migriert. Git-Historie: v1.41 (`chore: import from chat`) → v1.5 → v1.6 (KI-Takt, Lern-Log, Sicherheit, App-Bundle) → v1.7 (Song-Gedächtnis, Schnitt/Übergänge neu) → v1.8 (Clip-Browser, Text-Zeitleiste, Hook/Ästhetik, Layout) → v1.9 (eigenes App-Fenster) → v2.0 (Kamera-Übergänge, Neu mischen, Fenster-zu-Fix) → v2.1 (Text-Stile, Zeitleisten-Klick) → v2.2 (abwechselnde Anfänge) → v2.3 (Lesbarkeit, Film-LUTs, Farbabgleich, Tempo-Rampen, Match-Cuts, Bild-KI CLIP, echte Zahlen) → v2.4 (Neon + Flackern, 8 krasse Looks, Takt-Raster, keine Stelle doppelt, neue Suchvorschläge) → v2.5 (Updates automatisch von GitHub) → v2.6 (Text bleibt nach Senden, weniger Wiederholung) → v2.7 (Clips wechseln sich ab, vorwärts durch die Zeit) → v2.8 (bester von 6 Schnittplänen, keine Schein-Schnitte, Look merken, Leertaste) → v2.9 (Look-Bereich zum Ausprobieren, Super 8) → v2.10 (frühere Fassungen zurückholen) → v2.11 (Statistik aus Screenshots, Fingerabdruck je Video) → v2.12 (erste Fassung alter Videos aus dem Log nachbauen) → v2.13 (Schnitt-Rhythmus in Sekunden/Phrasen statt Takten) → v2.14 (VHS-Schrift echt, Raster-Schrift, Hook/Einstellung gedeckelt) → v2.15 (Kamera folgt Motiv, Ranschnitte, 3 Text-Stile, 4 Looks, Clips ziehen, Suche bleibt) → v2.16 (Absturz mit 1 Clip behoben) → v2.17 (Auto-Look, Suche abbrechen, Neues Video, Vorschauen, sichere Text-Zone) → v2.18 (Aufräumen, nochmal senden, Text kleiner/mittig) → v2.19 (Stauchen bleibt, Verlauf mit Gesendeten, Clip 1 zuerst, Text ↔ Bild) → v2.20 (eigene Clips) → v2.21 (Ordner Reel-Clips) → v2.22 (Name Reelation, Hochkant strecken, ab Anfang, Zeitleiste schiebt, Timing lernt) → v2.23 (Szenen statt Ping-Pong) → v2.24 (Texterkennung mit deinem Wortschatz) → v2.25 (Stimm-Trennung + Test) → v2.26 (Text-Profile + Anzeige-Muster, Blocksatz-Fix) → v2.27 (Mini-Musikvideo aus eigener Aufnahme) → v2.28 (ProRes/HDR-Import, Alle löschen, Stile je Modus) → v2.29 (Mini = Video stumm + Song + Text, Lippensync, Layout, Text mittig) → v2.30 (Mini: Stelle + Zuschnitt selbst, Zeilen laufen mit, kein Springen, 2 Zeilen zusammen) → v2.31 (Text auf festem Raster, Drittel-Raster, Probe ab Stelle, Startseite) → v2.32 (kein Flackern, Timing je Modus, Zeitleiste greift richtig, Kino-Zoom, Bereich kürzen) → v2.33 (Untertitel-Höhe, App-Gerüst ohne Seiten-Scrollen) → v2.34 (Text-Timing-Fehler 0:00, Zeilen klingen aus, Müll-Filter, Selbst-Test der Erkennung) → v2.35 (Rückgängig/Wiederholen, Zeilen-Liste scrollt, Mini-Zoom mittig + sichtbar) → v2.36 (Effekt-Handschrift je Video, Zooms aus der Mitte, Balken/Pixel/Zeilensprung) → v2.37 (Autokorrektur aus, Shift+Enter teilt, Mitlaufen stoppt beim Eingreifen, Mix-Farben + mittig) → v2.38 (Vollschreiben, Formate, Mini: Ton aus Video + Schnitt, Zeitleiste/Abspielen, Stile) → v2.39 (Startseite mit Format-Bildern, alle Stile im Mini, weniger Erklärtext) → v2.40 (Vollschreiben mittig + riesige Zeilen, Text-Vorschau lädt vorab) → v2.41 (Mini-Schnittplatz mit Timeline, Zuschnitt an allen Seiten, Effekte mit Personen-Maske) → v2.42 (Effekte je Stück + Farben + weich/hart, Rahmen neigen, Spielkopf spulen, Abbrechen wirkt) → v2.43 (Text läuft mit, Clips neu laden, weniger S/W, Suche allgemeiner) → v2.44 (Text-Stil Collage: verstreut, jedes 2.–3. Wort anders animiert) → v2.45 (Text füllt Querformate, Umlaut-Punkte bei Plakat) → v2.46 (Satzspiegel: seitlich Abstand, oben/unten knapp) → v2.47 (Schnittplatz als echte Timeline mit V1/V2, Klinge, Ablage; Drehen wie Apple Fotos) → v2.48 (neue Personen-Erkennung RVM, Glitzer-Galaxie, Nachzieher + Strahlen statt Schattenriss/Doppelbild, Oberfläche mittig) → v2.49 (Übergänge Flackern/Scan/Glitch, bildgenaue Schnitte, Text-Hänger weg, Timing neu, Wort verschieben, Icons) → v2.50 (Code in Bereiche aufgeteilt, Test für den neuen Bildmotor) → v2.51 (Mini-Schnittplatz auf dem neuen Bildmotor: Vorschau = fertiges Video) → v2.52 (Text sitzt, wie gesetzt: Wörter bleiben auf der Stimme, kein Blitzen, Pausen richtig, „Text ins Video“) → v2.53 (Timing von selbst in allen Modi, Reelation als eigene App im Dock) → v2.54 (Text-Vorschau = Video bei jedem Stil, Untertitel „Kassette“) → v2.55 (Mini mit mehreren Clips, Stellen raussuchen) → v2.56 (Einstellung tauschen, Text live über dem Bild, Weitermachen, Gesangsspur, großes Modell im Selbst-Test, Mitlesen) → v2.57 (Tippen wie von Hand, iPhone-HDR mit richtigen Farben) → v2.58 (iPhone-HDR nicht mehr überbelichtet, gefilmte Zooms kommen ins Video) → v2.59 (Zoom auch beim Neu mischen, laufende Erkennung wird übernommen) → v2.60 (Knopf „Pexels ↗“ in der Clip-Suche) → v2.61 (Selbst-Test nur in Pausen, Zoom-Suche nur bei eigenen Clips) → v2.62 (Logo lädt sich auf, sanfte Bewegung) → v2.63 (Fenster öffnet bildschirmfüllend) → v2.64 (Text genau mittig, Umbruch ohne Treppe, volle Breite, Auswahlfelder) → v2.65 (reingezogene Clips verschieben statt kopieren) → v2.66 (Text setzen schnell, mit Stand im Bild, nie gesperrt) → v2.67 (Text-Stil Untereinander) → v2.68 (Tech-Video: Ableton/FL-Projekt als Animation) → v2.69 (Tech-Video: fünf eigene Stile, Paletten zum Tauschen) → v2.70 (Tech-Video: Stil Raum, eigener Clip als Block-Wand) → v2.71 (Datamosh in allen drei Clip-Modi) → v2.72 (Tech-Video neu: Messblatt, Wellen, Schrift, Rauch, Sand) → v2.73 (Bild-Effekte Riss, Lichtpunkte, Zeichen, Gravur, Untertitel „Kursiv fein“) → v2.74 (Datamosh neu: H.264, ein Clip malt sich aus dem anderen) → v2.75 (Bild-Effekte Brechung, Bewegung, Dreiton) → v2.76 (Tech-Video: Stil Code) → v2.77 (Tech-Video: sichere Zone, goldener Schnitt, Saiten + Ringe) → v2.78 (Export in 5:4 nicht mehr verzerrt) → v2.79 (Tech-Video: Text gehört zum Motiv, Name oben) → v2.80 (Tech-Video: Stil Wolken) → v2.81 (Tech-Video: ruhige Bewegung) → v2.82 (Tech-Video: Motive bis an den Rand) → v2.83 (Tech-Video: Figur zum Songtext) → v2.84 (Tech-Video von Grund auf neu: Strom, Raum, Spur, Midi-Art) → v2.85 (Text fehlte im fertigen Video, Kontrolle nach jedem Setzen) → v2.86 (Bauen hing beim Text: Text wird selbst aufgelegt) → v2.87 (Tippen gleichmäßig, Verschreiben echter) → v2.88 (Text-Aufteilung nach Sinn, je Schrift) → v2.89 (mehrere Clips auf einmal reinziehen) → v2.90 (Text-Stil Sternchen) → v2.91 (Effekt „Passend“: Bild und Song entscheiden, was wohin passt) → v2.92 (Bild-Effekt Akzente) → v2.93 (Sternchen gotisch, mehr Symbole, Flackern) → v2.94 (Effekt „Mix“, Datamosh malt und heilt aus) → v2.95 (Effekt-Punkte selbst setzen, mit Vorschau) → v2.96 (Song-Auswahl als Liste, zuletzt benutzt oben, Zahl der Textstellen) → v2.97 (ab 5 Clips kommt keiner zu früh wieder) → v2.98 (Datamosh endet sauber, Effekt-Bilder schnell, Neu mischen ohne alte Effekte) → v2.99 (Song-Kasten verschiebt sich per Klick, Drop-Strich weg) → v3.0 (Text-Timing Laut für Laut, „Timing neu“ wirkt wirklich) → v3.1 (neuer Ablauf: Startseite, Schnitt/Effekte/Text/Look getrennt, Clips behalten, fertiges Video) → v3.2 (Schnitt sieht Personen, fremde Schnitte und Wackeln, Digicam ohne weiße Flächen) → v3.3 (Song-Auswahl: gleiche Songs und Fassungen als ein Eintrag) → v3.4 (Startseite, Klick spielt ab da, Tauschen mit eigenen Clips) → v3.5 (Text hält im Hochformat Abstand zu den App-Knöpfen, Sternchen dichter) → v3.6 (Datamosh ohne Fades, Effekt-Vorschau = Video) → v3.7 (Mini: Datamosh mit Personen-Maske) → v3.8 (Datamosh als Übergang von Clip zu Clip, Effekte getrennt in Übergang und Szene) → v3.9 (Startseite als Wand, Mini heißt Schnittstudio) → v3.10 (Effekt nur auf einem Teil des Clips) → v3.11 (Effekt-Vorschauen als feste Beispielbilder) → v3.12 (Szenen-Effekte Zeit und Chrom, schwache hinter „Mehr“) → v3.13 (Datamosh und Zoom bewegen sich nur in eine Richtung) → v3.14 (Übergänge und Effekte auf Schnittstudio-Videos, volles 4K) → v3.15 (Schnittstudio: einzelne Szenen näher ranholen) → v3.16 (Schnittstudio: alte Import-Kopien weg, sobald das nächste Video anfängt) → v3.17 (Text auch nach dem Senden wechseln) → v3.18 (Datamosh-Übergang rein, ohne Blende, aus der Mitte oder Ecke).
  **Aktueller Stand: `docs/STAND.md`** (zuerst lesen). Details: `docs/UEBERGABE.md`.

## Tech-Stack
- **Sprache:** Python 3.10+ (Nutzer-Mac: python.org **3.14**, Apple Silicon; getestet im Container mit 3.13)
- **Architektur:** Geändert wird in `src/teile/*.py` und `src/seite/` (HTML/CSS/JS); `scripts/bauen.py` setzt daraus die eine
  Update-Datei `src/reelgen.py` (~16.600 Zeilen) zusammen – **`src/reelgen.py` nie von Hand ändern**:
  HTTP-Server aus der Standardbibliothek (`ThreadingHTTPServer`) + eingebettete
  Web-Oberfläche (HTML/CSS/JS im String `PAGE`) + Render-Pipeline über `ffmpeg`-Subprozesse.
- **Externe Programme:** `ffmpeg` (aus PATH, sonst automatisch über `imageio-ffmpeg`),
  macOS `open`/`osascript` (Finder, Hinweisdialog). Das App-Icon (.icns) wird in reinem Python geschrieben.
- **Python-Pakete** (werden zur Laufzeit automatisch per `pip install --user` nachinstalliert,
  keine festen Versionen im Code – siehe `requirements.txt`):
  `certifi`, `imageio-ffmpeg` (nur ohne System-ffmpeg), `pillow` (Untertitel),
  `numpy` + `faster-whisper` (Spracherkennung), `pywebview` (eigenes Fenster, nur Mac, im Hintergrund nachinstalliert), **optional KI-Takt:** `torch` (2.15, ~140 MB, nur
  macOS 14+ auf Apple Silicon), `soxr`, `einops`, `rotary-embedding-torch`, `beat-this` 1.1.0 (`--no-deps`!).
- **Externe Dienste:** Pixabay-API (Schlüssel nötig), Pexels-API (optional, Schlüssel),
  archive.org (ohne Schlüssel), commons.wikimedia.org (ohne Schlüssel),
  api.datamuse.com (Begriffs-Ideen), Google-Fonts-Repo auf GitHub (Schriften-Download),
  Hugging Face (Whisper-Modelle, ~1,6 GB beim ersten Mal; CLIP ViT-B/32 `pytorch_model.bin`, 600 MB),
  Hugging Face `XDcobra/wav2vec2-large-xlsr-53-german-ONNX` (Text-Timing, 355 MB, Apache-2.0),
  raw.githubusercontent.com (LAION-Ästhetik-Kopf; Updates: `src/reelgen.py` auf `main` von `ketose-cloud/Reelation`), cloud.cp.jku.at (Beat-This!-Modell `final0`, 81 MB).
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

# Fertige Mac-App bauen (geht auch unter Linux), danach zippen – zip erhält das Ausführbar-Bit
python3 src/reelgen.py --build-app dist
(cd dist && zip -qry Reel-Generator-$(grep -m1 '^VERSION' ../src/reelgen.py | cut -d'"' -f2)-mac.zip Reel-Generator.app)

# Schnellcheck ohne Browser, in einem Test-HOME (Daten landen in $HOME/ReelGenerator)
HOME=/tmp/rg-test BROWSER=true python3 src/reelgen.py
curl -s localhost:8765/api/ping
# Alle POST-Routen und GET /api/config, /api/insights brauchen das Token:
curl -s -H "X-RG-Token: $(cat /tmp/rg-test/ReelGenerator/.token)" localhost:8765/api/insights
```
**Nach jeder Änderung:** `python3 scripts/bauen.py` (setzt zusammen, prüft pyflakes, doppelte Namen und jede Skriptdatei; bei Fehlern wird nichts
geschrieben). `python3 scripts/bauen.py --check` sagt nur, ob `src/reelgen.py` zu den Teilen passt.
**Vor jedem Ausliefern:** `python3 scripts/pruefe_text.py` (alle Text-Stile × Anzeigen × Formate, zählt die Schrift im fertigen Video; einige Minuten).
Auch dann, wenn die Änderung mit Text nichts zu tun hat. Meldet es Fehler, geht nichts nach `main`.
**Achtung beim Testen:** `pip install torch` ohne Index zieht unter Linux die CUDA-Variante (GBs) –
für Tests eine venv mit `--index-url https://download.pytorch.org/whl/cpu` nehmen.

## Struktur
```
src/teile/*.py        Python in Bereichen (Nummer = Reihenfolge, gemeinsamer Namensraum, keine Importe untereinander)
src/seite/            Oberfläche: index.html, stil/*.css, skript/*.js (Nummer = Reihenfolge)
src/reelgen.py        ERZEUGT aus den Teilen – diese Datei holt sich jede App von GitHub, deshalb mit einchecken
scripts/bauen.py      setzt src/reelgen.py zusammen und prüft
docs/UEBERGABE.md     Übergabe Chat → Claude Code, was übernommen wurde und was nicht
docs/STAND.md         Kurzer aktueller Stand für einen Neustart – bei jeder Version nachziehen
docs/ROADMAP.md       Bugs, offene Punkte, nächste Schritte
docs/RECHERCHE.md     Vergleichbare Projekte / Bibliotheken zum Übernehmen
config.example.json   Vorlage für ~/ReelGenerator/config.json (ohne Schlüssel)
schriften/            eigene Schriften (OFL), die App lädt sie von `main` nach
scripts/schrift_sternchen.py  baut die Schrift für den Stil „Sternchen“
beispiele/            kleine Bilder der Effekte (CC BY 4.0, siehe QUELLEN.txt), die App lädt sie von `main` nach
scripts/effekt_beispiele.py  baut diese Bilder mit dem Code der App
scripts/pruefe_text.py  prüft vor jedem Ausliefern, dass der Text wirklich im Video steht
scripts/              Hilfsskripte (Repo-Setup)
```

### Bereiche in `src/teile`
01–03 Kopf/Neuerungen/Setup · 10–14 Lernen, Zahlen, Statistik, Auswertung · 20–22 Quellen, Suche, eigene Clips · 30–35 Looks, Messen, Bildrand,
Kamera, Jobs, Motiv · 40–45 Rhythmus, Anfänge, Wünsche, Planen, Ordnen, Handschrift · 50–56 Bauen, Fassungen, Auto-Look, Tauschen, Datamosh, Wirkung, Passend, Akzente, Mix, Punkte · 60–67 Erkennung, Songtext,
Schriften, Satz, Textbild, Vollschreiben, Collage, Einbrennen · 70–74 Mini, Person, Effekte, neuer Bildmotor, Mini darauf · 75 Aufräumen · 76 Tech-Video · 77 Gleiche Songs · 80–81 Takt, Bild-KI ·
90–95 Seite, Server, Mac-App, Updates, Fenster, Start. `VERSION` steht in `01_kopf.py`, `CHANGELOG` in `02_neuerungen.py`.

### Bausteine nach Thema (Namen per Suche in `src/teile` finden)
| Abschnitt | Inhalt |
|---|---|
| Setup | Pfade, `VERSION`, `CHANGELOG`, `FORMATS`, `ensure_deps()` |
| Lernen | `learn()`, `rank()`, `learn_video()` (starke Signale), `record_event()` inkl. Bedienungs-Log (`type: ui`) |
| Statistik (v2.11) | `fp_make()`/`fp_backfill()` (Fingerabdruck), `ocr_image()` (Apple Vision, sonst tesseract), `text_lines()`, `shot_kind()`, `read_labels()` (`SHOT_LABELS`), `blob_box()`, `read_curve()`, `parse_shot()`, `vis_score()`/`text_score()`/`match_item()`, `group_details()`, `shot_review()`, `shot_ingest()`, `inbox_scan()`, `snap_save()`, `shots_md()`, `plat_latest()`, `ret_at()`, `hold3()`, `perf_rows()`, `ret_story()`, `stats_feats()`, `hold_table()` |
| Echte Zahlen | `stats_load()`, `perf_scores()` (pro Plattform), `video_features()`, `perf_table()`, `perf_factor()`, `stats_apply()`, `stats_view()`, `stats_md()`, `parse_count()` |
| Auswertung | `build_insights()` (Schlüsse → `insights.md`), `write_claude_report()` (→ `berichte/`) |
| Quellen | `IDEA_THEMES` + `related_terms()` (Suchvorschläge, mit CLIP sortiert), `search_pixabay/pexels/archive/wikimedia` (seitenweise → `(clips, mehr)`), `search_term()`, `slim_clips()`, `http_json()` mit 24-h-Cache, `download()`; Eigene Clips (v2.20): `OWN`/`own_list()`/`own_clip()`/`own_path()`, `name_term()`, `media_probe()`, `clip_guess()`, `own_import()`, `own_remove()`/`own_forget()`, `own_inbox()`/`own_scan()`/`own_watch()` (v2.21) |
| Schnitt | `film_lut()`/`_lut_apply()` (3D-LUTs), `halation()`, `auto_look()` + `AUTO_LOOK_PROMPTS`/`AUTO_AES_BIAS`, `_skin_mask()`/`_skin_ok()` (v2.17, steht bei `PICK_LOOKS`), `color_stats()`/`match_grades()` (Farbabgleich), `motion_profile()`/`match_order()` (Match-Cuts), `ramp_need()`/`ramp_filters()` (Tempo-Rampe), `plan_rhythm()`, `look_chain()` (ffmpeg-Filter pro Look), `seg_filter()` (organische Kamera, Hook-Push-in), `measure_activity()` + `find_shot_cuts()`, `detect_crop()`, `subject_track()` + `subj_expr()` (Kamera aufs Motiv, v2.15) |
| Jobs | `Job`, `build()`, `frame_aesthetics()`, `pick_intro()`/`shape_intro()`/`mark_intro()` (Anfänge), `choose_hook()`, `polish_picks()`, `unique_windows()` + `pack_all()` (keine Stelle doppelt), `plan_best()` + `plan_score()` (bester von 6 Plänen), `keep_sequence()`/`relabel()`/`relay_clip()`/`same_clip_jump()` (Abwechseln, vorwärts), `pulse_len()`/`phrase_lengths()` (`PHRASES`, `ASL_TARGET`), `LYRIC_EN` + `set_wishes()`/`wish_of()`/`wish_score()`/`mark_wished()` (v2.19: Clip 1 zuerst, Text ↔ Bild), `squash_stretch()` + `pin_start()` (v2.22), `SCENE_LEN`/`READ_MIN`/`SPLIT_P` + `scene_blocks()`/`scene_split()` (v2.23), `hook_lengths()`, `plan_picks()`, `plan_phrase()`, `edge_filters()` (Kamera-Übergänge), `plan_transitions()` (`EDGE_BY_LOOK`), `plan_ramps()`, `plan_accents()` + `accent_filters()`, `punch_split()` (Ranschnitte, `PUNCH_P`), `render_variant()`, `hist_push()`/`hist_list()` (Fassungen), `first_render_log()`/`legacy_fix()` (erste Fassung vor v2.10), `rec_name()` (gestaucht → Original-Rezept), `relook()`, `look_previews()` |
| Takt (KI) | `beat_model()` (Install + torchaudio-Ersatz), `analyze_beats()`, `steady_beats()` (festes Raster), `grid_to_zero()` (Raster bis 0:00), `beat_status()`, `beat_grid()`, `snap_to_beats()`, `snap_drop()` |
| Text-Timing (v3.0, `61_buchstaben.py`) | `wann_pfad()`/`wann_laden()`/`wann_start()` (Modell, 355 MB), `wann_an()` (`config.timing`), `wann_hoeren()` (Ton → Laute), `wann_legen()` (Wörter darauflegen), `wann_woerter()`; Rückfall `align_words()`; JS `retime()`, `rtText()`, `WGEN` |
| Song-Gedächtnis | `song_key()`, `lyrics_load/region/store()`, `songs_liste()`/`song_merken()`/`song_stellen()` (v2.96), `lyrics_bonds()` (gelernte Wortpaare), `split_two()` |
| Text | `caption_png(..., boost, reveal)`, `caption_png2()` → `cap_image()` = `cap_masks()` (Satz, `cap_lines()`, `_cap_line_mask()`) + `cap_fx()` (Effekt) nach `CAP_PROF` (v2.26), `cap_reveal_plan()` (Anzeige-Muster), `cap_preview()` (`/api/capprev`), `cap_seed()` (Zufall nur aus dem Text, v2.54), `plan_mass()`/`fill_plan()`/`streu_pages()`/`seiten_vorschau()` (ein Seitenplan für Vorschau und Video), `font_load()`/`fonts_prefetch()`, `safe_y()` (`SAFE_TOP`/`SAFE_BOTTOM`, v2.17), `bg_frames()` + `legibility_boost()` (Auto-Kontrast), `transcribe()` (faster-whisper), `vocal_regions()` + `gate_words()` (Silero-VAD), `tidy_words()`, `timing_shift()`/`shift_words()` (v2.22, lernt seit v2.52 in `config.tshift2`), `onset_fix()`/`voice_curve()`/`drop_loops()` (v2.52), `lyric_lexicon()`/`style_prompt()` (v2.24), `asr_audio()`/`asr_words()`/`get_whisper()`, `sep_wanted()`/`sep_model()`/`separate_vocals()` + `sep_windows()`/`sep_test()` (v2.25), `align_lyrics()`, `align_words()`/`align_lines()` (v2.49, `/api/align`), `align_inside()` (v2.53, von Hand gesetzte Zeilen), `caption_png()` (Pillow), `flicker_offs()` (Neon-Flackern), `burn_captions()`, `lofi_pass()`, `finish_video()` |
| Bild-KI | `Clip` (ViT-B/32 in reinem PyTorch), `ClipTokenizer`, `clip_start()`, `clip_scan()`/`apply_clip_scan()`, `clip_judge_at()`, `clip_score_thumbs()`, `clip_penalty()` |
| Web-Oberfläche | `PAGE` (HTML/JS; v2.15: `trayDrag()`, `drawRows()`, `songLyr()`, `prevShow3()`), Handler `H` mit allen `/api/*`-Routen |
| Profi-Material (v2.28, vor `clip_guess`) | `ff_has()` (Filter/Encoder vorhanden?), `media_color()` (Bit-Tiefe, HLG/PQ), `sdr_chain()` (HDR → SDR), `h264_args()`/`ff_h264()` (videotoolbox → x264), `rec_prepare()` (Arbeitskopie) |
| Effekte (v2.41, vor `fmt_t`) | `SEG_URL`/`seg_model()` (DeepLabV3-MobileNetV3 in reinem PyTorch, `_seg_build`), `seg_person()`, `_fx_box`/`_fx_blur`/`_fx_guided`/`_fx_turbo`, `fx_mask()` (alles DeepLab, seit v2.48 nur noch Ersatz); v2.48: `RVM_URL`/`rvm_model()` + `Matte` (Maske mit Gedächtnis), `_fx_relief()`, `_fx_field()`/`_fx_nebula()`/`_fx_stars()` (Glitzer), `fx_palette()` + `_fx_zoom()` (Nachzieher, Strahlen); `fx_frame()` (`FX_MODES`, `FX_COLS`), `fx_video()`, `fx_preview()` (`/api/fxprev`); v2.49: `FX_TRANS`/`fx_trans()`/`fx_plan()`/`fx_mix()` (Übergänge), `fx_trans_preview()` |
| Mini-Musikvideo (v2.27/v2.29, nach `finish_video`) | `MINI_FMT`, `audio_env()` (Einsatz-Kurve 100/s), `audio_sync()` (FFT-Kreuzkorrelation + z), `sync_runs()` (6-s-Stücke → Läufe mit Versatz), `mini_takes()` (Takes aus Bildschnitten), `mini_plan()` (Fenster je Take, sonst auffüllen/Bumerang), `mini_runs()` (Läufe an Bildschnitte gelegt, auch `/api/minisync`), `mini_crop()`, `media_fps()`/`mini_frames()`/`mini_cut_graph()` (v2.49, bildgenau), `build_mini()`/`run_mini()` (`/api/mini` mit `at`/`crop`/`fmt`), `fmt_t()`; `/api/recstrip` (Filmstreifen) |
| Mehrere Clips (v2.55, `30_aufnahme.js`, `32_timeline.js`, `35_stellen.js`) | `RECS` (alle Clips), `RECF` (der aktive), `RECALL` (für ⌘Z), `srcOf()`/`srcNum()`, `recKlips()` (Leiste), `recOeffne()`/`recZu()` (Clip auf/zu), `stZeichne()`/`stRunter()`/`stTaste()` (Stellen), `recRein()`/`recAlleRein()`, `recWechsel()` (Tasten 1–9), `recMerken()`/`recHol()`; Server: `mini_quellen()`, `rec_ton()` |
| Neuer Bildmotor (v2.50, `73_motor.py` + `skript/80_motor.js`) | Server: `mp4_index()` (Bilder-Verzeichnis einer MP4/MOV), `motor_material()`, `motor_mux()` (H.264 aus dem Fenster → MP4), `motor_merken()`/`motor_md()`; JS: `MotorQuelle` (WebCodecs, bildgenau), `MotorBuehne` (WebGL2: Bild + Effekt + Text), `motorExport()`, `motorTest()` |
| Mini auf dem Motor (v2.51, `74_motor_mini.py` + `skript/81_motor_effekte.js`, `82_motor_mini.js`) | Server: `motor_aufnahme()`, Masken-Werkstatt `maske_auftrag()`/`maske_lauf()`/`maske_stueck()`/`maske_paket()`, `motor_text()` (Bild-Ebenen aus `text_ebenen()`), `motor_lut()`, `motor_farbe()`, `motor_probe()`, `mini_motor()`; JS: `MiniBuehne` (Shader `MF`, `mfPlan()`), `MM`, `mmPlan()` (Bauplan je Bild), `mmZeig()`, `mmProbe()`, `mmFluss()`, `mmExport()`, `mmFehler()` (Rückfall) |
| Ergebnis-Spieler (v2.56, `53_tauschen.py` + `22_spieler.js`) | Server: `stueck_args()`/`stueck()` (Einstellung = eigene Datei in `tmp/stuecke/`, eigener Zufall je Einstellung), `plan_merken()`, `bild_ohne_text()`, `text_live`; Routen `/api/shots`, `/api/ideen`, `/api/stueck`, `/api/streifen`, `/api/textlive`; JS: `ER`, `erLive()`, `erText()`/`erBrennen()`, `tsAuf()`/`tsNimm()`/`tsNehmen()` |
| Weitermachen & Text genauer (v2.56, `69_gesangsspur.py`, `60_erkennung.py`, `71_weiter.js`) | `stand()`/`standHolen()`, `frLos()` (Erkennung vorab, `frueh`), `stimme_versatz()`/`stimme_setzen()`, `modell_test()`/`whisper_wahl()`, `song_kraft()` (Szenenlänge), `capVid()` (Video hinter dem Text), `dehnen()` (langsamer hören) |
| Effekt „Passend“ (v2.91, `56_passend.py`) | `bild_mass()` (Messwerte je Einstellung), `passt_bild()` (wie gut trägt sie einen Effekt + Grund), `song_schub()`, `passt_mass()` → `note(art, bild)`, `passt_plan()` (ein Effekt je Video, Reihenfolge der nächsten Ideen in `o.wirk.reihe`), `PASST_AB`; Rezept: `_passt`, `_wo`; JS `wirkWoUI()`, `wirkSpring()` |
| Effekt-Punkte (v2.95, `58_punkte.py` + `23_punkte.js`) | `punkte_info()` (`/api/punkte`), `punkt_klar()` (kleine Fassung ohne Effekte), `punkt_film()` (`/api/punkt`, ein Punkt als kurzes Video), `beispiel_bild()` (`/beispiel/<Effekt>.webp`, v3.11), `punkt_rezept()`/`punkt_fenster()` (Fenster ↔ Rezept), `mix_frei()`; JS `ER.pk`, `pkAuf()`, `pkBild()` (Punkt über dem Video), `pkRechne()`, `pkNehmen()`, `erSwap()` |
| Ablauf (v3.1) | JS: `41_start.js` (Startseite als Wand v3.9: `wT` Felder, `wand()`, `wSuch()`; `VFMT`, `mitText()`, `FXV`), `42_fertig.js` (`FV`, fertiges Video), `24_ebenen.js` (Reiter im Ergebnis, `ebAuf()`, `ebBau()`), `26_behalten.js` (`PIN`, `mixUI()`, `zlAuf()`, `txtAus()`), `75_ablauf.css`; Server: `vorschlaege()`/`mix_start()`/`mix_wieder()`, `mix_frei()` (`57_mix.py`), `film_streifen()`, Feld `keep` und `fxaus` in `/api/relook` |
| Mix (v2.94, `57_mix.py`) | `mix_plan()` (Punkte fürs Rezept: `o.wirk.p` = `{f, b, a, c}` in Bildern), `mix_stellen()` (Punkte → `mosh_video()`), `mix_note()` + `mosh_probe()`/`mosh_note()` (Datamosh klein vorgerechnet), `mix_bis()`, `mix_kurz()` (Drop/Öfter), `mix_wo()` (Liste); `wirk_titel()`; JS `wirkUI()`, `#mixBtns`, `#wirkMehr` |
| Bild-Effekte (v2.73, `55_wirkung.py`) | `Wirkung` (`vor()` der Reihe nach, `mal()` in Threads → `_riss`/`_punkte`/`_zeichen`/`_gravur`/`_brechung`/`_bewegung`/`_dreiton`, `schlag()` = Lage im Takt), `WirkFlaeche` (ruhigste Fläche), `WirkBilder` (wie ein Dekoder für `mosh_video()`/`mosh_datei()`), `WIRK_NAMEN`/`WIRK_FARBEN`, `wirk_wahl()`, `wirk_bild()` (Standbild); JS `FXS`, `wirkUI()`, `mmTakt()` |
| Szenen-Effekte (v3.12, `55_szene.py`) | `SZENE` = Art → (`…_vor`, `…_mal`), von `Wirkung` aufgerufen: `chrom_*` (`CHROM_TON`), `zeit_*` (`_fluss()` = optischer Fluss in numpy, `_holen()`); `_sz_da()` = ist jemand im Bild |
| Akzente (v2.92, `56_akzente.py`) | `AKZ_ARTEN`/`AKZ_LANG`/`AKZ_VOR`, `akz_stellen()` (Stellen im Video, Art je Schnitt), `akz_passt()` (Regeln nach `color_stats()`), `akz_treffer()` (Mini), Klasse `Akzente` (`mitte()`, `lage()`, `mal()` → `_zug`/`_linse`/`_stoss`/`_hoch`/`_negativ`/`_tafel`/`_roehre`), `_akz_netz()` (Verzerren über PIL MESH), `_akz_wisch()`, `_akz_licht()`; JS `fxArten()` |
| Datamosh (v2.71, `54_mosh.py`) | `mosh_strom()` (H.264 ohne Vollbilder), `_mosh_nummer()` (Bildnummern neu setzen), `mosh_dekoder()`, `mosh_video()` (ins fertige Video), `mosh_stellen()` (`MOSH_STUFEN`: drop/oft/voll), Mini: `mosh_mini()`/`mosh_stueck()` (`/api/motor/mosh`), JS `MO`, `mmMoshTeile()`, `mmMoshHol()` in `82_motor_mini.js` |
| Tech-Video (v2.68, neu gebaut v2.84, `76_studio.py` + `skript/83_studio_bild.js`, `83_studio_figuren.js`, `83_studio_motiv.js`, `83_tech_gl/strom/raum/spur/midi.js`, `84_studio.js`) | Server: `.als`/`.flp`/`.zip` lesen, Lage zum Song, Zustand in `~/ReelGenerator/studio`, `studio_punkte()` (verfolgte Bildpunkte je Clip), `studio_bauen()`/`run_studio()`, `studio_pruefen()`; Routen `/api/studio`, `/ton`, `/datei`, `/clip`, `/punkte`, `/pruefen`, `/bauen`; JS: `ST_ANS` (Stile, Standard-Farbe, Regler `rg`), `ST_FARBEN` ([Grund, Zwischenton, Tinte, Akzent]), `stPalette(k, dreh, eigen)`, `stDaten()`, `stHoeren()` (ohne Projekt), `StMal` (2D-Werkzeug, Feld `m.Z`), `StGl`/`stGl()` (WebGL2-Bühne), `stMale()`; `RA_FIG` (Figuren), `MI_FORM`/`MI_STRICH` (Midi-Formen und Strich); `TV` (Einstellungen, `je` = Farben, `rg` = Regler je Stil), `tvRegler()`, `tvWuerfel()`, `tvFilm()`/`tvSchnitt()` (mehrere Clips), `tvExport()` |
| Aufräumen (v2.18, vor `drop_base`) | `KEEP_DAYS`/`CLIP_KEEP_DAYS`, `to_trash()` (NSFileManager → ~/.Trash → löschen), `cleanup_files()` (beim Start nach 8 s + `/api/cleanup`), `storage_info()` (`/api/storage`), `sent_videos()`/`video_path()` (v2.19: Gesendete im Verlauf) |
| Mac-App | `fetch_update()`/`update_loop()`/`restart_now()` (Updates von GitHub), `changelog_of()`, `want_window()`, `show_ui()`/`run_window()` (pywebview), `open_browser_window()`, `stop_old_server()`, `crash_dialog()`, `APP_LAUNCHER`, `write_app_bundle()`, `huelle_bauen()`/`huelle_ok()`/`neu_exec()`/`neu_ueber_app()` (v2.53, eigenes Programm im App-Paket), `ICON_ICNS` (`92_app_symbol.py`), `install_app()`, `self_update()`, `load_token()`, `idle_watch()`, `main()` |

### Laufzeitdaten (NICHT im Repo) – alles unter `~/ReelGenerator/`
`config.json` (API-Schlüssel + letzte Einstellungen), `prefs.json`, `events.jsonl`, `used.json`,
`log.txt`, `app.log`, `search_cache.json`, `clips/`, `videos/`, `songs/`, `tmp/` (Rezepte,
Basis-Videos, Look-Vorschauen), `fonts/`, `app/reelgen.py` (Kopie, die die Mac-App startet),
`models/` (Beat-This!-Modell, `htdemucs-955717e8.th` Stimm-Trennung), `songs/*.beats.json` (KI-Takt je Song), `eigene/` (eigene Clips + `eigene.json`, v2.20 – wird nie aufgeräumt), `intros.json` (letzte Anfänge, gegen Wiederholung), `stats.json` (echte Zahlen + gelernte Gewichte),
`tmp/hist_*.json` (frühere Fassungen je Video), `statistik/` (`fp/<video>.json` Fingerabdruck, `thumbs/` Posterbilder, `shots/` eingelesene Screenshots + Auswertung), `clipscores.json` (CLIP-Urteile der Vorschaubilder), `config.last.autoLooks` (letzte Auto-Looks), `luts/` (berechnete .cube), `models/clip-vit-b32/`, `lyrics/<song>.json` (Song-Gedächtnis: Zeilen mit
Zeit im ganzen Song, `covered`-Bereiche, `u`=von dir bearbeitet), `.token` (API-Token, 0600),
`insights.md` (letzte Auswertung), `berichte/claude-bericht-*.md` (Bericht für Claude – **zum Verstehen
des Nutzers zuerst lesen**, wenn er einen schickt).

## Arbeitsregeln für Claude
1. **Erst lesen, dann ändern.** Vor größeren Änderungen kurz den Plan nennen.
2. **Kleine, nachvollziehbare Commits** im Format *Conventional Commits*:
   `feat:`, `fix:`, `refactor:`, `docs:`, `chore:`, `test:`.
3. **Nie direkt auf `main` experimentieren** – gearbeitet wird auf Branches. **Aber:** `main` ist der Update-Kanal
   der App (jede installierte App holt sich von dort die neueste Version). Der Nutzer hat erlaubt (06.12.2026), dass
   Claude **fertige, getestete Versionen** (VERSION hochgezählt, pyflakes/py_compile sauber, Server-Schnellcheck,
   Generier-Test) direkt nach `main` schiebt. Halbfertiges nie nach `main` – es landet sofort bei ihm.
4. **Keine Secrets committen** (`.env`, `config.json`, Keys). Vorlagen gehören in `config.example.json` / `.env.example`.
5. Nach jeder Änderung: mindestens `py_compile` + Server-Schnellcheck (siehe Befehle), bevor committet wird.
6. Bekannte offene Punkte stehen in `docs/ROADMAP.md` – dort abhaken und ergänzen.
7. Antworte auf Deutsch. UI-Texte und Log-Meldungen im Programm sind ebenfalls Deutsch (Du-Form, einfach).
8. **Bei jeder Version:** `VERSION` (`src/teile/01_kopf.py`) und `CHANGELOG` (`02_neuerungen.py`) hochzählen, dann `scripts/bauen.py` –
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
- *Organische Kamera* (v1.8, vorher starrer Ken-Burns): Zoom 1,07–1,13, weicher Schwenk ≤ ~3 % Bildbreite/s + leichtes Atmen; Hook-Einstellung mit Push-in.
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
- *Schriften* Anton / Bebas Neue / Archivo Black / Inter / Instrument Serif / Space Mono (OFL) werden aus dem Google-Fonts-Repo geladen
  (`FONTS`: Name, Pfad, Streckung, Gewicht für variable Schriften, Größenfaktor; Pfad wird URL-kodiert);
  Fallback Impact/Arial Black/DejaVu.

**Workflow**
- *Export* verschiebt das Video in den iCloud-Ordner „clip transfer“ (auf dem Mac gelöscht),
  Quellenliste bleibt in `~/ReelGenerator/videos`.
- *„Stauchen“* (`/api/squash`): Video auf z. B. 1920×408 zusammendrücken (Ultra-Wide-Look).
- *Lernen aus Verhalten:* Gezeigt/gewählt/weggeklickt pro Quelle, Länge, Format und Clip-ID;
  Ranking mit Glättung + Zufall (0,6–1,4); Clips, die 3× ungewählt blieben, rutschen weit nach hinten (seit v1.8 nicht mehr gelöscht);
  die letzten 3000 benutzten Clip-IDs werden nach hinten sortiert.

**v1.6 (2026-12-05)**
- *KI-Takt mit Beat This!* (CPJKU, ISMIR 2024) statt nur der Autokorrelation im Browser: Die alte
  JS-Erkennung hatte z. B. 113 BPM für einen 86-BPM-Song geliefert, Schnitte lagen daneben. Ablauf:
  Song laden → `/api/beats` startet `analyze_beats()` im Hintergrund → UI rastet Ausschnitt auf echte
  Downbeats → `build()`/`relook()` legen jeden Schnitt per `snap_to_beats()` auf Schlag oder Achtel
  (gleicht Tempo-Schwankungen aus). Geprüft: Schnitte ≤ 15 ms neben dem Beat. Ohne KI (Intel-Mac,
  macOS < 14, Fehler) fällt alles auf die alte Erkennung zurück.
- *torchaudio-Ersatz:* Für Python 3.14 auf dem Mac gibt es kein torchaudio-Wheel. Beat This! braucht
  nur `MelSpectrogram` → in `_torchaudio_shim()` nachgebaut (Slaney-Mel, `normalized="frame_length"`
  = `torch.stft(normalized=True)`), gegen das Original geprüft: Abweichung 0.0. Deshalb `beat-this`
  mit `--no-deps` installieren.
- *Modell selbst laden* (`download()` mit certifi) statt `torch.hub` – python.org-Python hat sonst SSL-Probleme.
- *Harte Schnitte im Quellmaterial* (`find_shot_cuts()`) aus den ohnehin gemessenen Bewegungsdaten,
  adaptiver Schwellwert. PySceneDetect 0.7.3 (`AdaptiveDetector`) fand in dunklem Archiv-Material
  0 von 8 visuell bestätigten Schnitten, die eigene Erkennung alle 8 → keine neue Abhängigkeit.
- *Sicherheit:* Host-Prüfung (gegen DNS-Rebinding) + Token `X-RG-Token` für alle POSTs und
  `/api/config`, `/api/insights`. Das Token steht im ausgelieferten HTML; `window.fetch` hängt es an.
  Medien-GETs (`/v/`, `/song/`, `/lp/`, `/font/`) bleiben ohne Token (werden von `<video>`/`<img>` geladen).
- *Lern-Log:* Browser schickt alle 8 s gesammelte Aktionen (`type: ui`: click/set/play/pause/seeked/
  ended/hide/show/jserr) → je eine Zeile in `events.jsonl` + eine Zusammenfassung „BEDIENUNG“ in `log.txt`.
  API-Schlüssel-Felder werden als `***` geloggt. `events.jsonl` rotiert ab 20 MB (wird umbenannt, nicht gelöscht).
- *Starke Lernsignale* über das Rezept des Videos (`learn_video`): gesendet +3, 👍 +2, 👎 −2,
  Look/Schnitt ersetzt −1 → `v_look`, `v_style`, `v_chaos`, `v_cut`, `v_format`, Clip-IDs, Quellen.
- *Mac-App:* Starter sucht selbst ein Python ≥ 3.10 (python.org 3.15…3.10, Homebrew), sonst Dialog +
  python.org. Die App enthält ihr Programm (`Resources/reelgen.py`); `self_update()` nimmt die neueste
  Version aus Downloads, `pys/` oder der App und bringt eine alte App-Hülle automatisch auf Stand.
  Ungesignierte App → beim ersten Öffnen „Trotzdem öffnen“ (Systemeinstellungen → Datenschutz & Sicherheit).
- *Wikimedia:* eigene Programm-Kennung statt Browser-UA (optional `"contact"` in config.json) +
  Wiederholung bei 429/503 mit `Retry-After`. Aus dem Cloud-Container weiter 429 (IP-Sperre) – auf dem Mac prüfen.

**v1.7 (2026-12-05)** – aus dem Nutzerbericht („Übergänge und Timing bissl KI like“, Texte pro Song merken)
- *Song-Gedächtnis:* Schlüssel = Dateiname ohne Endung (nicht die Upload-ID – derselbe Song bekam bei jedem Upload
  eine neue ID). Zeilen werden mit absoluter Song-Zeit gespeichert; ein Ausschnitt ersetzt nur Zeilen, die zu > 50 %
  darin liegen. `covered` merkt, welche Teile fertig sind → Erkennung ergänzt nur den Rest. Gleiche Datei → per SHA-1
  auf den alten Upload umgeleitet. Zeilen aus der Nähe dienen der Erkennung als `initial_prompt` (nicht als Alignment –
  `align_lyrics` würde bei Teil-Text Wörter an falsche Stellen legen).
- *Zeilen-Aufteilung* (`group()` im Browser): dynamische Programmierung pro Phrase; Kosten für Länge, Ende auf
  Funktionswort (`FUNC_WORDS`, wird ins HTML gespiegelt), Pausen/Satzzeichen als Bonus, gelernte Paare aus allen von dir
  bearbeiteten Zeilen (`lyrics_bonds()`). „Zweizeilig“: `caption_png` bricht ab 16 Zeichen per `split_two()` um; `/` = fester Umbruch.
- *Schnitt:* Überblendungen ersetzt (siehe `docs/SCHNITT-RECHERCHE.md`). Messwerte: `xfade` custom mit `a0()/b0()`
  ~2 s/Bild → verworfen; `tmix` mit `enable` → grüne Bilder in ffmpeg 6.1 → verworfen. Akzente laufen in einem
  Durchgang mit `scale/eq eval=frame`, Licht-Leck als 36×64-`geq` + `blend=screen` im Zeitfenster.
- *Timing:* Schnitte 1 Bild vor dem Schlag (`CUT_LEAD`), Drop-Schnitt erzwungen, Textzeilen-Anfänge als Anker.

**v1.8 (2026-12-05)** – aus dem Nutzerbericht („Clip-Auswahl mega kacke“, „Text passt nicht“, „immer noch KI-Look“, Layout)
- *Clip-Browser:* `rank()` löscht nie mehr (vorher: 3× gezeigt ohne Wahl → weg, Reihen liefen leer). Alle Quellen
  seitenweise, `/api/more` {term, page} lädt nach; JS `pools/more/pg/pos/allMode`, `showRow()`, `step()`, `loadMore()`;
  Lernsignale `shown`/`refresh` nur einmal pro Clip (`shownOnce`, `rejOnce`). Vorschau-Videos per IntersectionObserver.
- *Text:* Zeitleiste (`tlDraw`, Canvas, Blöcke ziehen/dehnen, Nachbarn begrenzen), Live-Einsprechen (`HOLD`, Space
  halten, `HOLD_LAT` = 60 ms Reaktionsausgleich, `playCaps(a,b,rate)` mit Tempo). Silero-VAD auf dem Stimm-Filter,
  bei < 4 % oder > 93 % „Stimme“ verworfen (Musik zu laut → lieber nichts kürzen).
- *Schnitt/Ästhetik:* siehe `docs/SCHNITT-RECHERCHE.md` Teil 2 (Studienlage + was umgesetzt ist). MoviePy geprüft und
  verworfen (langsamer, kein Mehrwert), OpenCV als optionaler nächster Schritt.
- *Layout:* `.lay` = Inhalt + Seitenleiste (368 px) rechts in Text/Clips/Video, Abstände 4er-Raster, Variablen in `:root`.

**v1.9 (2026-12-05)** – „App geht nicht mehr auf“ + „das Browser-Ding stört“
- *Eigenes Fenster:* pywebview (WebKit) im Haupt-Thread, Server im Hintergrund-Thread; `private_mode=False` +
  `storage_path=~/ReelGenerator/fenster`, sonst vergisst localStorage alles. Dock-Icon/Aktivierung per PyObjC
  (`AppHelper.callAfter`, nur im Haupt-Thread). Fehlt pywebview: Installation im Hintergrund (`--use-pep517`, weil
  `proxy_tools` nur als sdist existiert), bis dahin Chrome/Edge/Brave mit `--app=`. Fenster zu → `os._exit` (wartet auf laufenden Job).
- *Startprobleme:* Ein offener Browser-Tab pingt die alte Version am Leben → Port 8765 belegt → neue Version öffnete
  nur den alten Server. Jetzt: Version per `/api/ping` prüfen, ältere per `/api/quit` (Token aus `.token`) beenden.
  Startfehler in App-Modus → `osascript`-Dialog.

**v2.0 (2026-12-05)** – „Übergänge billig und immer gleich“ + „lässt sich nach Schließen nicht mehr starten“
- *Kein xfade mehr:* Übergänge sind Kamerabewegungen über einen harten Schnitt (`edge_filters()` am Ende/Anfang jeder
  Einstellung: Reißschwenk, Zoom-Durchflug, Unschärfe, Blitz, Glitch), danach concat. Details `docs/SCHNITT-RECHERCHE.md` Teil 3.
- *Seed im Rezept* (`seed`): neuer Look = gleiche Schnitte; neuer Schnitt / „🎲 Neu mischen“ (`/api/relook` `remix`) = neu gewürfelt.
- *Fenster zu:* `window.events.closed` → `os._exit(0)`; Cocoa beendet die App sonst nicht, der unsichtbare Prozess
  blockierte jeden Neustart (der Launcher `exec`t Python, macOS aktiviert dann nur den alten Prozess).
- *Versionsnummer 2.0* statt 1.10, weil `vtuple("1.41")` > `vtuple("1.10")` (alte Chat-Datei in Downloads).

**v2.1 (2026-12-06)** – Bericht 06.12.: doppelte Knöpfe, Welle nicht klickbar, mehr Text-Farben/Stile
- *Text-Stile:* `caption_png` kennt `CAP_LOOKS` vhs/clean/spaced (Laufweite, Zeichen einzeln gesetzt)/glow (zwei Unschärfe-
  Scheine, Kern aufgehellt)/outline (stroke minus Füllung); dunkle Schrift bekommt hellen Schatten. Farben `CAP_SOLID`,
  `CAP_PALETTES`, „flash“ = PNG in Rot + `hue=h='137.5*floor(t/0.34+k)'` auf `-loop 1`-Eingabe (eine Eingabe pro Zeile).
  JS spiegelt das in `capColor(i,t)`/`prevShow`; Schnell-Stile `PRESETS`, Stil in `localStorage.capstyle`.
- *Zeitleiste:* `tlHit(x,y)` – y < 60 px ist die Welle (nie ein Block); Block-Klick ohne Bewegung → `playCaps` ab Klickstelle.

**v2.2 (2026-12-06)** – „der Anfang ist geil, aber jedes Mal gleich – man merkt, dass es generiert ist“
- *Anfänge* (`INTROS`): hold_move (Hook + Kamera-Übergang), hold_cut (Hook + harter Schnitt), short, cold (2–4 Bilder auf
  den Schlägen, dann Hook), build (kein Hook). `shape_intro()` setzt nur das Präfix neu, spätere Schnitte bleiben.
  Hook-Index steht am Clip (`hookat`, `intro`, `hookcam`) → auch im Rezept, „neuer Look“ behält den Anfang.
- *Hook-Kamera* (`HOOK_CAMS`): push/pull/drift/still in `seg_filter`.
- *Gedächtnis* `intros.json`: `fresh_weight()` drückt, was zuletzt dran war; `plan_transitions(avoid=…)` nimmt für den
  Hook-Ausgang nicht dieselbe Übergangsart wie beim letzten Video.

**v2.3 (2026-12-06)** – „man kann den Text kaum lesen“ + Ideen aus dem Chat (ohne eigene Clips, ohne Song-Struktur)
- *Lesbarkeit:* größere Grundgröße, kurze Zeilen wachsen; Auto-Kontrast misst je Zeile WCAG-Kontrast + Unruhe auf dem
  Basis-Video (54 px breit) und legt nur dann Halo/Abdunklung drunter. Flash-Grundfarbe hell, weil `hue` die Helligkeit hält.
- *Film-LUTs* werden in Python berechnet (keine fremden .cube-Dateien, keine Lizenzfragen), `lut3d` mit `ff_quote()`-Pfad.
- *Farbabgleich* vor Übergang + Look in `seg_filter(grade=…)`; Messwerte (`cstat`) und Bewegung (`mot`) stehen im Rezept.
- *Tempo-Rampe* nur um den Drop (bei Hart/Chaos selten auch später); `ramp_need()` prüft, ob der Clip lang genug ist.
- *Match-Cuts* tauschen nur Einstellungen gleicher Länge (Beat-Raster bleibt), nie Hook/Anfang, nur bei neuem Seed.
- *CLIP* nur, wenn PyTorch da ist (Takt-KI); Modell selbst nachgebaut, gegen transformers 0,0 Abweichung.
  Scan über den ganzen Clip (ohne `-ss`, sonst verrutscht die Zeitachse); fast-nur-Text-Clips werden getauscht/weggelassen.
  Kleine Schrift am Rand (Bauchbinden, Timecode) erkennt es nicht sicher → OCR (Apple Vision) steht in der ROADMAP.
  `REELGEN_NO_CLIP=1` schaltet es ab. Prompts gegen echtes Archiv-Material abgestimmt (`CLIP_BAD`/`CLIP_GOOD`).
- *Lange Archivfilme:* `dur` wird auf den gemessenen Teil (300 s) gekürzt – vorher wurde blind im Abspann geschnitten.
- *Echte Zahlen:* nur relativ zum eigenen Median (log), Lernen nur als Differenz, damit Nachtragen nichts doppelt zählt.

**v2.4 (2026-12-06)** – Bericht 06.12. 16:21: „Vorschläge Totalschaden“, „erste Videos random“, „gleiche Einstellung doppelt“, „Neon + Flackern“, „Looks reduzieren, dafür krass verschieden“
- *Text war unsichtbar* (seit v2.1, nur Flash ging): jede PNG-Zeile braucht `-loop 1 -framerate 30 -t` + `setpts=PTS+a/TB`,
  sonst endet die Eingabe nach einem Bild. Lo-Fi läuft vor dem Text.
- *`steady_beats()`*: Beat This! kann Zwischenschläge liefern (Log zeigte „250 BPM“ bei 130). Raster aus dem häufigsten
  Abstand, Phase mit den meisten Nachbarn, Nachführen mit 0,7; unter 50 % Treffern bleiben die Originaldaten.
- *`unique_windows()`* nach `polish_picks` (in `build` und `relook`): Quell-Intervalle je Datei ohne Überschneidung.
  Tempo-Rampe wird verworfen, wenn sie in eine andere Einstellung desselben Clips reichen würde.
- *Suchvorschläge* ohne Datamuse: `IDEA_THEMES` (Trigger deutsch/englisch → Bildbegriffe); Trigger ab 4 Zeichen nur
  per Anfang/Ende („diamond“ ≠ „mond“). Mit CLIP: Text-Einbettung, CSLS (`2·sim − Mittel der 10 nächsten`) gegen
  Wörter, die zu allem passen (money, fire, wolf), +0,12 Themen-Bonus. Nackter Begriff einbetten, nicht „a photo of …“.
- *Ranking:* `rk` = Position in der Quelle, Faktor `(1+rk/20)^-0,5`; `/api/search` bewertet die ersten 32 je Begriff synchron.
- *Neon/Flackern:* Kern 78 % Richtung Weiß über `MinFilter`, Schein in Radien size/1,5, /4, /11; Flackern per
  `enable='…*not(between(t,…))'`, max. 3 Aussetzer pro Sekunde (Lichtempfindlichkeit).
- *Looks:* `PICK_LOOKS` = organic, dusk, kino, vhs, neonnoir, sw, infrarot, y2k. Infrarot = `colorchannelmixer`
  (Grün → Rot, Rot → Gelb, Blau bleibt). Alte Looks bleiben in `look_chain`, damit alte Rezepte rendern.

**v2.5 (2026-12-06)** – „muss ich die App immer updaten? Am liebsten zieht sie sich das Aktuellste von GitHub“
- *Update-Kanal = `main`:* `fetch_update()` liest per Range nur die ersten 8 KB (`VERSION`-Zeile), lädt bei neuerer Version die
  ganze Datei, prüft Versionszeile, `def main():`/`__main__` (vollständig) und `compile()`, legt sie atomar nach `pys/`.
  `self_update()` nimmt sie beim nächsten Start (bestehender Weg). „Jetzt neu starten“ (`/api/restart`) → `restart_now()`
  → `self_update()` → `os.execv` (gleiche PID, Fenster geht neu auf); nicht während ein Job läuft.
- Nur als App automatisch (`update_loop`: nach 5 s, dann alle 6 h); im Terminal nur mit `REELGEN_UPDATE_URL` (zum Testen
  mit lokalem Server). `REELGEN_NO_UPDATE=1` schaltet es ab. Neuerungen kommen per `ast.literal_eval` aus dem CHANGELOG
  der neuen Datei (nichts wird ausgeführt). Getestet: kaputte, abgeschnittene, gleiche Version, kein Netz → nichts übernommen.
- Voraussetzung: Repo öffentlich (raw.githubusercontent.com ohne Token). Historie vorher geprüft: keine Schlüssel drin.

**v2.6 (2026-12-06)** – Bericht 06.12. 17:53: „am Ende wiederholt sich bisschen“, „beim ersten Neu-Rendern war der Text weg“
- *Text nach Senden:* `/api/export` rief `drop_base()` → auch `base_*.json` (Text, Stil, Lo-Fi) weg; `relook()` liest den Text
  nur von dort (das Rezept speichert absichtlich keine `captions`). Jetzt `drop_base(src, keep_meta=True)` beim Export.
- *`pack_all()`:* Bleibt nach Platz-Suche/Umpacken/Bremsen eine Einstellung ohne freie Stelle, werden ALLE neu verteilt
  (größte zuerst, Abschnitte zwischen harten Schnitten aller Clips, eigener Clip bevorzugt), Tempo stufenweise ×1,0 … ×0,55.
  Erst danach Zusammenlegen mit dem Nachbarn. Test (2 Clips 10–16 s, 20,6 s, 130 BPM, 300 Läufe): 58 → 0 Videos mit
  doppelter Stelle, Tempo im Mittel ×0,98. Rest nur bei physikalisch zu wenig Material (z. B. 70 Mini-Schnitte auf 16 s).

**v2.7 (2026-12-06)** – Bericht 06.12. 18:13: „zeigt beim ersten Schnitt das gleiche Video einige Sekunden später“, „Neu mischen noch schlimmer“
- *Ursache:* `plan_phrase` wechselt sauber ab, aber `choose_hook`, `polish_picks`, `unique_windows`/`pack_all` (Umziehen in andere
  Clips) und `match_order` (nur bei neuem Seed = Neu mischen) machten das wieder kaputt. Dazu 30 % absichtliche „Sprünge“ im selben Clip.
- *`keep_sequence()`* am Ende von `unique_windows`: (1) `same_clip_jump(a, b)` = gleicher Clip, nicht nahtlos (−0,05…0,25 s) und kein
  harter Schnitt dazwischen. Reparatur: gleich lange Einstellungen tauschen (|ΔL| ≤ 0,035 s, Beat-Raster bleibt) → in einen Clip umziehen,
  der weder davor noch danach dran ist → `relabel()`. (2) Vorwärts: Fenster je Clip per `relay_clip()` in Video-Reihenfolge neu legen,
  nur wenn die Bewegung ≥ 85 % bleibt und kein nahtloser Anschluss reißt. Hook (`hook`/`hookat`) bleibt immer stehen.
- *`relabel()`:* Kandidaten-Verteilungen (abwechselnd, vorwärts UND rückwärts aufgebaut, weil der Hook mitten drin fest steht), sortiert nach
  (doppelt, Änderungen); der erste, der passt, gewinnt (max. 14 Versuche – lange Archivfilme). Passt nichts: nahtlos weiterlaufen lassen.
- *`relay_clip()`:* DP auf 0,1-s-Raster (Reihenfolge fest, Hook = Hindernis, nahtlose Ketten = ein Block, max. Bewegung, ±10 % Zufall für
  Neu mischen); knapp → Abstand 0,15 s statt 0,45 s, dann 0,02-s-Raster (nur Clips < 60 s). 2 × 300-s-Archivfilm mit 60 Schnitten: ≤ 1,6 s.
- Gemessen (`seq`-Test, 300 Läufe): 2 Clips 10–16 s/20,6 s 113 → 6–8 Videos mit Clip doppelt (Rest: fast ganzes Material gebraucht),
  2 Clips 15–30 s 157 → 0, 3 Clips 12–40 s 164 → 0; Rücksprünge 1944 → ~200, alle mit dem Hook. Überschneidungen weiter 0.

**v2.8 (2026-12-06)** – Bericht 06.12. 20:16: „erster Versuch dümmer, zweiter besser – Glücksspiel“, „Organisch mach ich immer weg“, Leertaste
- *`plan_best()`* ersetzt in `build`/`relook` die Kette plan_picks → snap → choose_hook → polish → unique: 6 Pläne (Zeitbudget 8 s) werden
  mit `plan_picks`+`snap_to_beats`+`unique_windows` (Kopie, ohne Hook-/Bild-Prüfung – die sind teuer) durchgerechnet und mit `plan_score`
  bewertet (Clip-Sprung −3, gebremste Einstellung −0,5 je 0,1 unter dem üblichen Tempo, Bewegung +2·Ø, Mini-Schnitte < 0,5 s und
  Standbilder > 6,5 s bei ruhigen Stilen, Rücksprung −0,3, doppelte Stelle −3). Nur der beste bekommt Hook-Suche/Feinschliff.
- *Schein-Schnitte:* `keep_sequence` legt nahtlos weiterlaufende Einstellungen desselben Clips (gleiches Tempo, kein harter Schnitt) am Ende
  zusammen – auch in den Hook hinein (Hook wird länger). Übrig gebliebene Sprünge: vorige Einstellung schluckt die nächste, wenn Platz ist.
- *Ein Tempo bei wenig Material* (`plan_phrase`, nur mit Zeitlupe an): Material/Länge > 0,55 → alle Einstellungen
  `round(0,65·Material/Länge)` (0,75…1,0). Vorher zufällig einzelne ×0,8 und `pack_all` bis ×0,55.
- *`remember_look()`:* `/api/relook` mit Look und `/api/export` schreiben den Look nach `config.json` → `last.lookMulti`/`lookEins`.
- *Leertaste* (`spaceKey()`): Modal → Clip-Video, Text → `capPlay`, Video → `<video>` im `stage`, Clips → nichts, sonst `playSong()`.

**v2.9 (2026-12-06)** – „Organisch zu unbearbeitet“, „Look-Bereich zu viel – rumprobieren, vorher Text festlegen“
- *Super 8* (Schlüssel `organic`, Name „Super 8“): `lowres(2.2)`, weiche Kurve mit angehobenem Schwarz, warm, `eq` mit
  `brightness='…sin(…)':eval=frame` (Pumpen), `halation(…, rgb=True)`, Korn 22, Vignette PI/3,4.
- *`halation(rgb=True)`*: Ohne `rgb` landet ein gefärbter Schein in YUV-Ebenen (Magenta-Stich) – Neon Noir/Infrarot/Kunstlicht sind
  so abgestimmt und dürfen NICHT umgestellt werden.
- *Look-Seitenleiste:* `#txtBox` (1 · Text, `TXT_CHIPS` aus `PRESETS`, `txtApply()` → `/api/refinish` nur mit `capstyle`, der Text kommt
  aus `base_*.json`) über `#lookBox` (2 · Look). `look_previews()` liefert zusätzlich `vid` (2,5-s-MP4, `/lp/lp_*.mp4` über `serve_file`
  mit Range – WebKit braucht das), `caps`, `capstyle`. Kachel antippen → `lookPrev()` legt `#lkPrev` über die Bühne; gleiche Kachel
  nochmal oder „Nehmen“ → `relook`. Leertaste steuert die Vorschau, wenn sie offen ist.

**v2.10 (2026-12-06)** – „erste Runde brutal nice, Modus gewechselt, zurück – Cutting und Effekte ganz anders“
- *Verlauf:* `relook()` legt das alte Rezept nach erfolgreichem Rendern per `hist_push()` in `tmp/hist_<video>.json` (max. `HIST_MAX` = 8,
  gleiche Signatur Seed/Look/Schnitt wird ersetzt, zieht bei Umbenennung mit). `/api/relook {restore: id}` rendert eine Fassung 1:1;
  Schnitt-Stil-Wechsel sucht zuerst eine gemerkte Fassung mit diesem Stil (Look bleibt der aktuelle). `/api/lookprev` liefert `hist`.
- *Gleicher Seed = gleiches Video:* `match_order` bekommt eigenen Zufall (`seed ^ 0x5EED`), `avoid` der Übergänge steht im Rezept
  (`o._avoid`) – vorher wich der erste Look-Wechsel ab. Text-Seed per `zlib.crc32` statt `hash()` (pro Prozess zufällig).

**v2.11 (2026-12-06)** – „pro Video so ein Token speichern, damit man die Insights-Screenshots zuordnen kann“
- *Kein sichtbares Token:* Plattformen geben keine Datei-IDs zurück, Screenshots zeigen nur Vorschaubild, Zahlen, Datum,
  (TikTok) Länge. Deshalb Fingerabdruck beim Senden (`fp_make`, `statistik/fp/<stem>.json`): Graustufen 27 px breit
  (8 fps in den ersten 2 s, dann 4/2/1 fps), Ø-Farbe je Bild, Dauer, Schnitte, Textzeilen, Hook, Anfang, Look, Schnitt-Stil.
  Ältere Videos: `fp_backfill()` beim ersten Öffnen der Statistik, wenn die Datei noch in videos/ oder „clip transfer“ liegt.
- *Screenshots lesen:* OCR Apple Vision (pyobjc, lazy) → tesseract (`REELGEN_OCR_TESS=1` erzwingt). `shot_kind()` erkennt
  Instagram/TikTok × Detail/Liste; Werte über Beschriftungen (`SHOT_LABELS`: darunter = Karte, rechts = Zeile). Kurve per
  Farbmaske (Instagram Magenta, TikTok Blau), Skala aus den 100/50-%-Beschriftungen, Abspielkopf-Linie wird übersprungen.
- *Zuordnen:* ZNCC des Vorschaubilds (BOX-skaliert, Mitte/oben/unten-Ausschnitt) gegen alle Fingerabdruck-Bilder, dazu
  TikTok-Länge, Text-Überlappung, Postdatum vs. Sendedatum. „Sicher“ = Punkte ≥ 2,2 und Abstand ≥ 0,9 (oder Bild z ≥ 0,94
  mit z-Abstand ≥ 0,08); sonst zeigt die Prüfansicht Kandidaten. Detail-Screenshots einer Plattform innerhalb 240 s = ein Beitrag.
- *Speichern:* `stats.json videos[name].snaps` (Plattform, Zeit, Zahlen, Kurve); gleicher Stand ±15 min wird zusammengelegt.
  `perf_scores` pro Plattform gegen den eigenen Median, Halten = 1 − Übersprungen-Rate oder Kurve bei 3 s (logit).
- *Getestet* nur unter Linux mit tesseract und nachgebauten Screenshots (alle Zuordnungen richtig) – Apple Vision und echte
  Screenshots stehen in der ROADMAP. `shots_md()` hängt die gelesenen Zahlen + Text an den Bericht für Claude.

**v2.12 (2026-12-06)** – Bericht 23:51: das „brutal nice“-Video (race_20261206-215220, Super 8 → Kino → Super 8)
- *Ursache bestätigt:* erste Fassung hatte „1 Übergänge: Blitz-Schnitt @7.4s“, beide Neu-Renderings keinen (v2.9: `match_order`
  verbrauchte `rnd` nur beim ersten Rendern, `avoid` nur beim ersten Rendern). Schnitte selbst waren gleich.
- *Nachbauen:* `first_render_log()` liest aus log.txt den Block „=== NEUES VIDEO ===“ … „Fertig: <name>“ (Look + Zeilen Übergänge/
  Akzente/Tempo-Rampe). `legacy_fix()` probiert `_pre` (1–3 × `rnd.shuffle` einer Liste der Länge n−Hook−1 = was match_order
  verbraucht hat) × `_avoid` (None + `EDGE_KINDS`) mit `render_variant(..., dry=True)` (plant nur, rendert nicht) und nimmt den
  ersten, der dieselben Zeilen sagt. Steht danach im Rezept → jeder Look-Wechsel ist konsistent zur ersten Fassung.
  `hist_list()` zeigt dafür „Erste“ (`restore: "first"`). Geprüft gegen echte v2.9: 4 Videos, Look hin/zurück verändert →
  „Erste“ ist bildgleich (MD5) zum allerersten Rendern, auch nach weiterem Look-Wechsel.
- *Gestaucht:* `rec_name()` mappt `…_squash408.mp4` auf das Original-Rezept (nur beim Lesen: Lernen, Statistik, Fingerabdruck);
  `fp_backfill()` macht Fingerabdrücke ohne Schnitte neu, sobald es ein Rezept gibt.

**v2.13 (2026-12-07)** – Bericht 01:43: „lässt eiskalt ein Video nach dem anderen ein paar Sekunden laufen – nicht mal cutten“
- *Gemessen* (`rhy.py`, plan_best, 25 Läufe je Fall): Normal ASL 3–5 s (62 BPM: 5 s, 2 Clips → A/B/A/B), Weich 4–9 s, Hart 0,5–0,8 s
  mit schlechter Bewertung (zu viele Mini-Fenster für 2 Clips). Ursache: `plan_phrase` rechnete in Takten (meist 2 Takte).
- *Neu:* `pulse_len()` = Schlag × 2ⁿ, so dass 0,55–1,15 s. `phrase_lengths()` füllt Phrasen à 8 Pulsen mit gewichteten Mustern
  (`PHRASES` je Stil), nie dasselbe Muster zweimal hintereinander; mit Drop: Abschnitt davor endet mit Beschleunigung
  (`PHRASE_ACCEL`), danach erst halten (`PHRASE_HOLD`); Drop liegt exakt auf einem Schnitt. Gilt für mid/flow/burst, mit 2–4 Clips
  über `plan_phrase` (Clips laufen weiter), sonst über `plan_picks`. `calm` (Ein-Clip-Modus) und `hook` bleiben bei `plan_rhythm`.
- Ergebnis: Weich ≈ 2,6–3,1 s, Normal ≈ 1,55–1,8 s, Hart ≈ 1,0–1,1 s bei 62–150 BPM; Hart-Bewertung von −1,4…−5,3 auf +0,3…0,9.
- `plan_score` bewertet jetzt auch das Schnitt-Tempo gegen `ASL_TARGET` (Umpacken kann Einstellungen zusammenlegen).
- Hook max. 4,8 s (`shape_intro`); ab 3 Clips Reihenfolge zufällig ohne direkte Wiederholung, gewichtet nach Restmaterial.

**v2.14 (2026-12-07)** – Bericht 08.12. 00:22: 👎 „Schrift nicht VHS“ (weiß, Sonnenuntergang, 22/27 Zeilen mit Auto-Kontrast), „Hook 7.7 s“
- *VHS-Schrift:* Farbränder waren `max(2, cw//260)` ≈ 3 px und gingen unter dem großen schwarzen Halo unter. Jetzt Versatz
  `W·0,0065` (≈ 7 px bei 1080), Rot/Blau mit 75 %, drei Luma-Schlieren nach rechts, jede dritte Zeile dunkler. Auto-Kontrast bei
  VHS: enger Halo (×0,6) und Abdunklung ×0,3 statt ×0,6. JS-Vorschau: gleiche Ränder/Schlieren als `text-shadow` (`color-mix`).
- *Raster* (`CAP_LOOKS` + „raster“): Maske auf Blöcke `size/19` (BOX, Schwelle 150, sonst laufen Anton-Punzen zu), Zelle mit
  dunkler Fuge, leichter Schein + Schatten. Schnell-Stil „Raster“ mit Archivo (Anton ist für Pixel zu schmal). Vorschau per SVG-Filter
  `#rgPix` (feFlood/feTile/feMorphology, Blockgröße wird in `prevShow` gesetzt).
- *Hook-Deckel:* `HOOK_MAX` = 5,0 s auch nach Zusammenlegen (`keep_sequence` Schein-Schnitt in den Hook, `unique_windows`
  „Nachbar läuft länger“ → dann der andere Nachbar). `SHOT_MAX` = 5,5 s in `phrase_lengths` (Weich-Muster [8] = bis 9 s am Stück
  wurde bei „ohne Hook“ zur ersten Einstellung). Gemessen (`rhyhook.py`, 20 Läufe × 15 Fälle): Hook max. 7,4 → 4,6 s.

**v2.15 (2026-12-08)** – Bericht 08.12. 19:15 (+ 6 Beispielbilder): „zoomt auf 'ne Stelle, wo nichts ist“, „sieht jedes Mal gleich aus“,
„3 Text-Stile, die richtig gut sind“, „3–4 Looks“, Clips ziehen, Suche bleibt, Welle zeigt Text, Song ab 0:00
- *Kamera aufs Motiv:* `subject_track()` 96×54 @ 4 fps: Spectral-Residual-Saliency (Hou & Zhang 2007) auf Luma + R−G + Y−B,
  Bewegung (Differenz minus 1,5×Median), Hautton (YCbCr, nur wenn 0,3–45 % des Bilds – sonst Wüste/Holz), Mitte-Bias; Schwerpunkt
  der obersten 8 %, Median + EMA vor/zurück. `subj_expr()` macht daraus einen ffmpeg-Ausdruck (≤ 12 Stützstellen, x 0,18–0,82,
  y halbe Stärke). Unsicher (conf < 0,1) → Mitte. Ergebnis steht im Rezept (`subj` mit `at`), gemessen nur bei geänderter Stelle.
  Erst nur Saliency → griff Einblendungs-Text statt der Person, deshalb der Hautton-Teil (visuell geprüft auf DOD/Indian/H-1455).
- *Ranschnitte* (`punch_split()` in `render_variant`, nur beim ersten Rendern bzw. neuem Seed, eigener Zufall aus `stamp`): lange
  Einstellungen (≥ 1,15 s, nie Hook/Anfang, nie zwei hintereinander) werden auf einem Schlag geteilt, Zeit läuft nahtlos weiter,
  ein Teil `tight` (×`PUNCH_ZOOM` 1,32, Kamera ruhig). Wahrscheinlichkeit `PUNCH_P` je Stil, ×1,3 bei 2 Clips. Kein Übergang, kein
  Rückwärts, `match_order` sperrt die Paare. Bewusst NACH `keep_sequence` – dessen Schritt (3) würde sie sonst wieder zusammenlegen.
- *Text:* `caption_png2()` mit Arimo (Blocksatz, klein, Blocksatz erst ab 3 Wörtern), Covered By Your Grace (Marker, „i“ klein),
  Anton (Kopierer: waagrechtes Verschmieren, Scan-Schlieren, Tonerkorn). Farbe „auto“ (`CAP_AUTO`): `burn_captions` rendert Weiß
  und Schwarz, nimmt den kleineren `legibility_boost`, wechselt nur bei ≥ 0,15 Unterschied. Alte Stile rendern weiter (alte Rezepte),
  die Oberfläche zeigt nur noch die 3 (`PRESETS3`, `NEW3`, `capApply` ignoriert alte Looks).
- *Looks:* `PICK_LOOKS` = y2k, kino, dusk, sw (Wahl-Quote 50–70 %, Super 8 13× ersetzt). Neues Video ohne gültigen Look → y2k.
- *Oberfläche:* Auswahl per Pointer-Events ziehen (`trayDrag`, kein HTML5-DnD – WKWebView), Suche ergänzt die Reihen (`drawRows`,
  ✕ je Reihe), Welle zeigt grüne Balken für Text aus dem Song-Gedächtnis (`songLyr`), Ausschnitt ab 0 (`downsAll`, Shift = frei),
  Takt-Raster per `grid_to_zero()` bis zum Songanfang verlängert. Bugfix: `txtApply` hatte das Wieder-Freigeben der Knöpfe im Kommentar.

**v2.16 (2026-12-08)** – Bericht 19:52: „Hat nicht geklappt“ mit 1 Clip. `keep_sequence` gab im Sonderfall „nur ein Clip“ seit v2.8
zwei statt drei Werte zurück → `unique_windows` stürzte ab (auch `plan_score` schluckte es als −50). Test mit 1 Clip gehört ab jetzt
zum Generier-Test vor jedem Ausliefern.

**v2.17 (2026-12-08)** – Bericht 20:38: schwarze Vorschauen, falsches Format gerendert, „Neu anfangen“-Knopf, Suche nicht abbrechbar,
Text zu nah am Rand, Senden „nicht beim ersten Mal“, „immer Digicam“ → Look nach Material wählen
- *Auto-Look* (`auto_look()` in `build` NACH `plan_best`): neue Videos haben Look `"auto"` (nur `o.lookFix` erzwingt einen). Bewertet die Mitte
  der 6 längsten Einstellungen des Plans (erst wurde irgendwo im 300-s-Archivfilm gemessen: „dunkel“, geschnitten war Tageslicht), jeder der 4 Looks per `seg_filter` gerendert (224², CLIP_VF). Punkte: (1) Licht/Farbe – Chroma < 14 → S/W +1,2; Luma < 70 →
  Digicam −0,8. (2) „sieht noch normal aus“ (Nutzer-Idee) – Hautpixel (YCbCr, 2–45 % des Bilds) müssen R ≥ G ≥ B bleiben (S/W ausgenommen),
  ausgefressene Lichter > 4 % und abgesoffene Schatten > 15 % mehr als im Original kosten. (3) CLIP-Inhalt gegen `AUTO_LOOK_PROMPTS`
  (Softmax über 20 Sätze). Generische Sätze („cinematic film still“, „old archival footage“, „snapshot from a digital camera“) gewannen
  IMMER → raus. (4) LAION-Ästhetik der gerenderten Fassung minus `AUTO_AES_BIAS` (Kino +0,48 bekommt LAION immer). (5) `v_look`-Vorliebe
  ±, Abzug 0,25/0,12/0,06 für die letzten drei Auto-Looks (`config.last.autoLooks`), < 0,15 Abstand → gewürfelt. Geprüft an 12 Clips mit
  Kontaktbogen: Meer/Tiefsee → Dusk, Sport/Party → Digicam, dunkler Film/alte Farbe → Kino, S/W-Archiv → S/W.
- *S/W war lila:* `halation()` ohne `rgb=True` blendet auch die Farbebenen (G lag 17 unter R/B). S/W nimmt jetzt `rgb=True`. Kino-Print hat
  denselben Effekt (B > R), ist aber der Lieblingslook → bewusst NICHT geändert.
- *Senden:* Log zeigte, dass der erste Klick gesendet HAT; der Knopf sprang nach 3,5 s zurück → zweiter Klick schickte eine Kopie.
  Jetzt gesperrt während es läuft, „✓ Gesendet“ bleibt (`sentF`, `exportUI()`), „＋ Neues Video“ (`resetAll()`) wird Hauptknopf.
- *Vorschauen:* WebKit hat begrenzt Video-Decoder. `PREV_MAX` = 8 gleichzeitig (`liveV`, `vLoad`/`vFree`/`freeIn`), unsichtbar → `src` weg +
  `load()`, vor jedem `innerHTML=''` freigeben, Ablage nur neu bauen, wenn sich die Auswahl ändert (`traySig`), Hover lädt vorrangig.
- *Suche:* `findSeq` – Knopf wird „✕ Abbrechen“, alte Antwort wird ignoriert; Enter im Suchfeld startet sofort neu (`findNow`).
- *Format:* Stepper zeigt statt „Format“ den aktuellen Tab (`fmtName()`), der Bauen-Knopf auch.
- *Text:* `caption_png2` schmaler, `safe_y()` hält oben 11 %/unten 22 % frei. (Die Verschiebung nach links zur Mitte der sicheren Zone wurde in v2.18 zurückgenommen – sah versetzt aus.)
- „3you“ aus den Texten raus (Nutzer: Name soll nicht drinstehen), Hinweistexte gekürzt.

**v2.18 (2026-12-08)** – Bericht 21:31: „wo speichert der die nicht benutzten Videos – nach jeder Session die älteren wegmachen“,
Text „nicht ganz in der Mitte“, Kopierer „nicht so geil leserlich“, alles „einen Ticken zu groß“, „gesendet, dann andere Fassung geiler – kann nicht mehr senden“
- *Senden:* v2.17 sperrte per `sentF` den Dateinamen; Neu-Rendern behält den Namen → gesperrt. Jetzt löscht `api()` den Eintrag bei
  jedem erfolgreichen `/api/relook`/`/api/refinish`, Stauch-Regler ebenso; „✓ Gesendet · nochmal senden?“ geht mit zweitem Tipp (4 s).
  Achtung: gestauchte Videos schickt Senden als Kopie (`_squash408`), das Original bleibt → Neu-Rendern danach ist normal.
- *Aufräumen* (`cleanup_files`): Videos in `videos/` älter als 3 Tage → Papierkorb (gesendete sind ohnehin weg), `base_*` dazu weg.
  `tmp/` Medien älter als 1 Tag, außer `base_` lebender Videos und Pfaden, die ein Rezept eines lebenden Videos braucht (`boom_*`!).
  `clips/` 14 Tage unbenutzt (`download()` setzt `utime` bei Wiederverwendung) und von keinem lebenden Rezept gebraucht. Rezepte,
  `hist_*`, Song-Gedächtnis, Statistik, Quellenlisten bleiben. Einstellungen → Speicher zeigt Größen + „Jetzt aufräumen“.
- *Text:* maxw 0,66/0,66/0,68, Deckel 0,13/0,15/0,16 W, Kopierer 3 Wörter/13 Zeichen je Zeile (vorher 2/10 → 4 riesige Zeilen),
  weniger Verschmieren (k 0,1·size, 0,55) + weicher Schatten. Waagrecht nach der echten Tinte (`mask.getbbox()`) auf die Bildmitte zentriert.


**v2.19 (2026-12-09)** – Bericht 10.12. 00:26: „Videos nicht im Verlauf“, „schon wieder ungestaucht gesendet“, „mit Clip 1 anfangen“,
„am liebsten erkennt er, was im Bild ist, und passt es an den Text an“
- *Stauchen:* `sqSetup()` setzte bei JEDEM `show()` (auch nach Neu-Rendern) auf ungestaucht → Look wechseln = Stauchen weg. Jetzt:
  gleiche Datei (`sqFile`) behält die Wahl, neue Videos nehmen `localStorage.sqPref` (wird beim Senden gespeichert, anfangs 408).
  `sqBox` wird bei `show()` sofort versteckt, bis die Maße da sind (sonst hätte schnelles Senden ein Hochformat gestaucht).
  Senden-Knopf: „Gestaucht senden · 408 px“ / „Ungestaucht senden“.
- *Verlauf:* `/api/videos` liefert `{f, sent}`; gesendete aus `export_dir()` mit Rezept, je Video (`rec_name`) nur das neueste.
  `/v/` sucht über `video_path()` auch im iCloud-Ordner; Relook/Look-Vorschau einer gesendeten gestauchten Datei nehmen das Rezept des
  Originals. Nochmal gesendet → `…_v2.mp4` (`rec_name` kennt `_v\d+` und `_squashWxH`). Clips gesendeter Videos (< 3 Tage) bleiben beim Aufräumen.
- *Wünsche:* `set_wishes()` hängt an jeden Clip `wish` = [(von, bis, stärke)]: (0, 0,01) für den ersten gewählten Clip, dazu Textzeilen.
  `plan_phrase`/`plan_picks` gewichten ×(1 + 30·Wunsch), `choose_hook` sucht den Hook nur im gewünschten Clip, `plan_score` +1,2 je
  Treffer/−1,2 je Fehlgriff, `match_order` tauscht `wished` nicht weg. Gemessen (15 Läufe): Clip 1 vorne 7–80 % → 100 %.
- *Text ↔ Bild:* CLIP kann kein Deutsch („Handy“ landete beim Auto) → `LYRIC_EN` übersetzt Wörter; je Anfrage z-Wert gegen Suchbegriff
  (Text-Text) + 0,6 × Bild (Mittel aus 4 Bildern), beides je Clip gegen `IDEA_VOCAB` normiert (roh gewann immer derselbe Clip). Wunsch nur
  bei z ≥ 2,4 und Abstand ≥ 0,9; Wort steckt wörtlich im Suchbegriff → immer. Ohne Bild-KI: Übersetzung ⊂ Suchbegriff.

**v2.20 (2026-12-10)** – „Bentley gibt's bei uns nicht, bei Pexels 10.000 – aber die API ist gesperrt“
- *Pexels:* pexels.com/api sagt „New API key issuance is currently paused and cannot be requested“. `search_pexels` bleibt (Schlüssel aus
  früher funktionieren). Kein Scrapen der Webseite (Nutzungsbedingungen) – stattdessen eigene Clips (Laden von Hand ist erlaubt).
- *Import* (`POST /api/own`, roher Body wie `/api/song`, `X-Filename`): SHA-1 gegen Dubletten, `media_probe()` liest Maße/Codec/Drehung aus
  `ffmpeg -i` (kein ffprobe mit imageio-ffmpeg; „displaymatrix: rotation of -90“). H.264 ≤ 2560 px ohne Drehung → nur umverpacken, sonst
  neu kodieren (autorotate, ≤ 2560 px, crf 17, ohne Ton). Vorschau 6 s (360/202 px) + Standbild. Liegt in `eigene/` – `cleanup_files` fasst
  das nie an; 🗑 schiebt in den Papierkorb (alte Rezepte könnten ihn brauchen).
- *Begriff:* `name_term()` aus dem Dateinamen ohne Zahlen/Füllwörter und ohne den Fotografen nach „pexels-“; leer → `clip_guess()`
  (bestes `IDEA_VOCAB`-Wort per CLIP, wartet bis 30 s, wenn die Bild-KI noch lädt), `guess` → „?“ in der Kachel. ✎ ändert (`/api/own_term`).
- *Oberfläche:* Reihe `OWN_T` steht immer zuerst in `pools` (ohne ✕, bleibt bei Neues Video), Knopf + Ziehen ins Fenster (`body.dropping`,
  Statistik-Blatt hat Vorrang), neu Hinzugefügte sind gleich ausgewählt. `build()`→`dl()` nimmt bei `own_…` direkt die Datei.

**v2.21 (2026-12-10)** – „am einfachsten: von Pexels direkt in den Ordner speichern, und er zeigt es mir bei meinen eigenen Clips“
- *Ordner = Sammlung:* `own_inbox()` = `config.own_dir` oder `~/Downloads/Reel-Clips` (im Speichern-Dialog mit einem Klick erreichbar).
  `own_watch()` (Thread, alle 3 s) → `own_scan()`: Videos (`VID_EXT`, ≥ 50 KB, seit 3 s unverändert – `.crdownload`/`.download`/`.part`
  fallen über die Endung raus) werden per `own_import(..., src_file=…)` vorbereitet; Eintrag ohne Datei im Ordner → `own_forget()`
  (vorbereitete Fassung weg). Gleicher Inhalt zweimal im Ordner → `OWN_SKIP`. `OWN_BUSY` verhindert Doppel-Import (Upload/Scan).
- *Upload* schreibt erst `.upload_*` (versteckt) in den Ordner, prüft SHA-1, benennt dann um (`own_unique`, „Name 2.mp4“). 🗑 schiebt das
  Original in den Papierkorb. Einträge aus v2.20 ohne Original bekommen beim ersten Scan eine Kopie in den Ordner.
- *JS:* `ownLoad(quiet)` alle 4 s, solange die Clips offen sind; Signatur `ownSig`, neu seit dem Öffnen (`ownSeen`) → ausgewählt +
  „✓ Neu aus dem Ordner …“, verschwundene fliegen aus der Auswahl. `/api/own` liefert `{clips, busy, folder}`, `/api/reveal {own:1}`.
- *`name_term()`:* nach „pexels“ nur EIN Wort (Fotograf) überspringen; Pexels-Downloads heißen meist nur `1234567-uhd_…` → Bild-KI rät,
  besser beim Speichern selbst benennen („bentley schwarz.mp4“).

**v2.22 (2026-12-10)** – Bericht 21:58 + Nachricht: Hochkant im Squash, „Clip von Anfang an laufen lassen“, Text-Timing, Zeitleiste, Name
- *Name:* Oberfläche/Fenster/Dialoge/Bericht „Reelation“ (Logo `.brand .logo`, Verlauf Weiß → Gelb → Pink). `APP_NAME = "Reelation.app"`,
  `installed_app()` findet auch `OLD_APP_NAMES`; `self_update()` benennt die alte App per `os.rename` um (Dock-Lesezeichen bleibt gültig)
  und schreibt die Hülle neu. Datenordner `~/ReelGenerator` und `reelgen*.py` bleiben (Self-Update, Pfade).
- *Squash + Hochkant:* `squash_stretch()` (nur Format „squash“, Seitenverhältnis < 0,9) hängt `scale=iw*k:ih` an den `crop` des Clips →
  alle Messungen (Bewegung, Motiv, CLIP) und Neu-Rendern sehen dasselbe gestreckte Bild. `SQUASH_STRETCH` = 0,8 per Vergleichsbogen.
- *⏮ ab Anfang:* `from0` am Clip (Tray-Knopf `.f0`, steht im Rezept). `pin_start()` am Ende von `plan_best`: erste Einstellung des Clips
  → Start 0 (auch als Hook), übrige per `relay_clip` dahinter (direkt folgende nahtlos `glue`), `pin0` sperrt `match_order`.
- *Zeitleiste:* `tlPush(d, dt, D)` rechnet vom Stand beim Anfassen (`d.snap`): Nachbarn erst bis `TL_MIN` 0,25 s kleiner, dann geschoben.
- *Timing:* `timing_shift()` liest `events.jsonl` (ui/set „Zeitleiste …“), je Zeile erster → letzter Stand, Median ab 6 Zeilen,
  Start −0,3…+0,8 s, Phrasenende-Zugabe ≤ 0,6 s; `shift_words()` nach `align_lyrics`. `playCaps` zieht `outputLatency + baseLatency` ab.

**v2.23 (2026-12-10)** – „Tunnel ganz kurz, dann Medieval so kurz, dass man nichts checkt, dann wieder Tunnel – so würde ein Mensch nie
entscheiden“. Log: 3 Clips, 15 Einstellungen in 19 s, fast jede ein Clipwechsel (Mönch → Ritter → Basketball → Mönch …).
- *Zwei Ebenen:* `plan_phrase` würfelt nicht mehr je Takt-Schnitt einen Clip. `scene_blocks()` bündelt das Takt-Raster (`phrase_lengths`)
  zu Szenen (`SCENE_LEN` mid 2,0–3,8 / flow 3,0–5,2 / burst 1,3–2,6 s, mindestens `READ_MIN` 1,5 s; cold-Bilder und Hook einzeln, „build“
  bündelt ab 0; am Drop neue Szene, 2,6 s davor ×0,6). Die inneren Takt-Offsets stehen als `grid` an der Szene.
- *Clipwahl je Szene:* erst in deiner Reihenfolge einführen (nur in Szenen ≥ READ_MIN), danach Gewicht (Alter in Szenen)² × Restmaterial ×
  Zufall × Wunsch; nie derselbe zweimal; kurze Szenen nur mit schon Bekanntem. Clip mit `first` macht immer die erste Szene, `choose_hook`
  nimmt dann nur ihn (notfalls über einen harten Schnitt im Material, ×0,5).
- *`scene_split()`* in `render_variant` (vor `punch_split`, nur erstes Rendern/neuer Seed): teilt Szenen an ihren `grid`-Offsets mit
  `SPLIT_P` (mid 0,55, flow 0,3, burst 0,8), Stücke ≥ 0,55 s, gleiche Zeit im Clip, abwechselnd weit/nah (`tight`), Folgestücke `punch`
  (match_order lässt sie zusammen). `plan_score` misst die Szenenlänge gegen die Mitte von `SCENE_LEN` statt gegen `ASL_TARGET`.

**v2.24 (2026-12-11)** – „bei den Lyrics muss ich immer noch viel Hand anlegen“
- *Ausgewertet:* 102 Zeilen-Korrekturen aus den Berichten, Wort-Diff → fast jede Ersetzung kam nur EINMAL vor („Takoya → Tag Heuer“,
  „schau dich → shawty“) → eine gelernte Ersetzungsliste würde kaum greifen.
- *`lyric_lexicon()`:* Wörter aus allen bearbeiteten Zeilen (`u`) im Song-Gedächtnis ×1 + in Korrekturen neu geschriebene Wörter
  (`events.jsonl`, „Textzeile …“ alt → neu) ×3, ohne `LEX_SKIP`/`FUNC_WORDS`, ab Zählwert 2, max. 36, Schreibweise wie am häufigsten.
  Geht als `hotwords` an faster-whisper (nur wenn die Version es kann – `inspect`); kurz halten, weil Hotwords + Prompt sich die
  223-Token-Hälfte des Kontexts teilen.
- *`style_prompt()`:* Song ohne Zeilen im Gedächtnis → deine bearbeiteten Zeilen aus anderen Songs (≤ 320 Zeichen) als `initial_prompt`.
  Song-Prompt auf 600 Zeichen gekürzt (vorher 700).

**v2.25 (2026-12-11)** – „wenn die 10–20 s dazu führen, dass ich deutlich weniger korrigieren muss – sonst hinfällig. Müsste man herausfinden.“
- *Stimm-Trennung:* `separate_vocals()` mit Demucs `htdemucs` (Meta, MIT, `DEMUCS_URL`, 84 MB nach `models/`), `apply_model(shifts=0,
  split=True, overlap=0.1)`, Vocals → 16-kHz-Mono mit Hochpass/dynaudnorm. Installation `demucs openunmix julius --no-deps` (torchaudio gibt
  es für 3.14 nicht; openunmix importiert es → `_torchaudio_shim` in `sys.modules`). Fehler → ohne Trennung weiter.
- *`transcribe` zerlegt:* `asr_audio()` (Ausschnitt + optional Trennung) und `asr_words()` (Whisper → Wörter), `get_whisper()`.
- *Messen statt raten:* `sep_test()` (`/api/septest`, Einstellungen „🧪 Testen“): `sep_windows()` sucht bis 3 Ausschnitte ≤ 20 s, in denen
  ALLE Zeilen `u` (von dir korrigiert) sind; erkennt jeden ohne/mit Trennung mit `style_prompt` OHNE das Song-Gedächtnis dieses Songs
  (sonst stünde die Lösung im Prompt), gleicher Wortschatz, gleiches Timing. Zählt Wort-Editierdistanz (`_edits`), Zeilenanfang-Abweichung
  (difflib) und Zeit. `config.sep_test.on` = ≥ 10 % oder ≥ 3 Wörter weniger falsch. `sep_wanted()`: an/aus/auto (auto ohne Test = aus).
- *Im Container gemessen* (1 Ausschnitt, 31 Wörter): ohne 9 falsch / 10 s, mit 9 falsch / 16 s → aus. Einzelne Stellen wurden mit
  Trennung schlechter („Häng mich schau“ → „hängt mit Scholli“) – deshalb die Messung pro Nutzer.

**v2.26 (2026-12-11)** – Bericht 22:29: Blocksatz-Fehler („solche Textanzeigefehler darf es nicht geben“) + Beispielbilder („kombiniere Types,
forme Schrift-Profile und Anzeige-Muster, überarbeite die bestehenden“)
- *Ursache:* `caption_png2` deckelte die Schrift bei Größe < 100 %, zog die Blocksatz-Zeile aber auf die volle Kastenbreite (Lücken bis
  1,2 × Größe) und setzte die letzte Zeile an den Kastenrand. Dazu bekam Blocksatz nie Schatten → auf hellem Bild grau.
- *Neu gebaut:* `cap_masks()` setzt jede Zeile als eigene Maske (eng beschnitten), Block = längste Zeile, Blocksatz nur bis 0,9 × Größe
  Zusatz je Lücke; `align` center/justify/stack (jede Zeile füllt die Breite)/mix (Versalien + Schreibschrift 7° schräg, greift ins untere
  Drittel); `tilt` (Sticker), `arch` (Gotik-Bogen), `sy` (Röhre gestreckt). Höhe ≤ 40 % des Bilds. `cap_fx()` macht daraus RGBA.
- *Profile* (`CAP_PROF`, Schriften in `FONTS`, Achsen als dict für variable Schriften): soft/marker/copy (überarbeitet), crt = Big Shoulders
  + Zeilenraster + Schein + Nachzieher (Auto = cyan, `CAP_AUTO_LOOK`), plakat = Archivo wdth 62/wght 900 gestapelt, sticker = Bagel Fat One
  + Kontur + Stanzrand (Auto = immer weiß/schwarz), gotik = Grenze Gotisch + Abnutzung, mix = Archivo + Mr Dafoe in `CAP_ACCENT`,
  digital = Doto (Punktmatrix) + LED-Schein.
- *PNG nur noch als Kasten* (`caption_png2` gibt Box zurück, `burn_captions` legt ihn an x/y; `legibility_boost` setzt ihn ins Vollbild).
- *Anzeige-Muster* (`anim`: aus/wort/tippen/pop/flacker): `cap_reveal_plan()` → Stufen; je Zeile EINE Eingabe als ffconcat-Liste mit
  Dauer je Stufe (letzte Datei doppelt). Wortzeiten kommen als `w` (Anfänge) aus `capsClean()` → `clean_caps(words=True)`.
  Stufen nutzen denselben Rahmen (Layout aus der vollen Zeile, Zähler über alle Zeilen).
- *Vorschau:* `/api/capprev` rendert mit `cap_image()` (0,1–0,2 s, Cache), die Oberfläche zeigt das Bild (`prevShow3`, `capPrevPaint`
  wählt beim Abspielen die Stufe), Stil-Kacheln ebenso. Die CSS-Nachbildung (`lines3`) ist weg.

**v2.27 (2026-12-12)** – Nachricht: „dritte Möglichkeit: ich nehme 30–40 s von mir auf, er macht aus der Footage ein 5:4-Video (quer,
‚cinematic mäßig‘), unten läuft der Text wie ein Film-Untertitel, schlicht; Clips unterschiedlich lang oder gleich mehrere“
- *Aufnahme = Song:* `/api/song` mit `X-Mini: 1` (Meta `mini`), `/api/songs?mini=1` listet nur Aufnahmen, ohne nur Songs. Die Text-Erkennung
  liest den Ton direkt aus dem Video (ffmpeg), Zeilen-Editor, Song-Gedächtnis (Schlüssel = Dateiname), Wortschatz – alles wie gehabt.
  JS: `song.rec`, `loadRec()`/`useRec()` (Ausschnitt = ganze Aufnahme), `miniAutoText()` startet die Erkennung, wenn noch kein Text da ist.
- *Schritte:* `STEPS` hat `rec`; `steps()` je Modus. Stil getrennt gespeichert (`capKey()` → `capstyle_mini`, `capLoad()`), Profile nach
  den Beispielbildern: `film` (Arimo 500, Netflix-artig, Standard), `filmgelb` (EB Garamond Italic, gelb, eine Zeile), `filmclean` (Manrope,
  linksbündig, `align: left`) – alle `pos: "untertitel"` (Unterkante 89 %, ohne `safe_y`), Größe 4–4,7 % der kurzen Bildseite (`minref`),
  Effekt `sub` = weicher Schatten + Hauch Kante. Im Reel-Modus ausgeblendet.
- *Schnitt:* `mini_plan()` – Lücken zwischen Zeilen als Schnittstellen (Stärke = Pausenlänge, +1,2 bei hartem Bildschnitt), Ziel-Länge je
  Clip zufällig aus `MINI_LEN` ohne Wiederholung, nach > 4 s Stille neuer Take; zu kurzer Rest wird angehängt. „Nur den besten“: Start an
  einer Zeile, Ende an einer Pause, Punkte für Pause, Länge, Sprechanteil. Ohne Text: nach Bildschnitten.
- *Bild:* `mini_crop()` fester Ausschnitt (kein Schwenk – schlicht), Motiv per `subject_track` (Median), Hochkant → oben/unten weg mit Motiv
  bei 42 %. 1350×1080 (5:4) bzw. 1080×1350 (4:5), 30 fps, Ton mit kurzem Ein-/Ausblenden. Optional `grade: kino`.
- *Ergebnis:* `finish_video()` je Clip (Text änderbar per Stil-Chips, `/api/lookprev` liefert für Mini `caps` ohne Looks), `variantBar` mit
  eigenem Hinweis. Kein Rezept → kein Look-/Schnitt-Wechsel.

**v2.28 (2026-12-14)** – Bericht 18:29: „ProRes-Video ließ sich nicht reinladen“, „alle eigenen Clips auf einmal löschen“, „beim Löschen kommt das
Video groß“, „Untertitel sind bei den anderen und alle sehen gleich aus“, „Cleanness-Standard“ – Nachtrag: „wie es war, gar nicht schlecht,
hoffentlich zerhaut das nichts – notfalls wieder rausnehmen“
- *ProRes:* `/api/song` lehnte > 300 MB stumm ab (Log zeigte nur `fRec=…mov`). Aufnahmen (`X-Mini`) jetzt bis 40 GB, Ablehnung wird geloggt.
  `rec_prepare()`: nur wenn nötig (nicht H.264 / > 8 Bit / HDR / BT.2020 / kurze Seite > 2160) → H.264 1440 px, `sdr_chain()` (zscale+tonemap
  mobius für HLG, hable für PQ; ohne zscale `colorspace`), `ff_h264()` (videotoolbox, Fehler → x264), Ton AAC 256k. Die Song-ID bekommt `.mp4`,
  das hochgeladene Original wird gelöscht (Meta `sha1` vom Original → gleiche Datei erkennt er wieder), Meta `prep` = Beschreibung.
  JS `upXhr()` zeigt Upload-Prozent, danach „Bereite vor …“. Eigene Clips (`own_import`) nutzen `media_color`/`sdr_chain`/`ff_h264` ebenso.
- *Löschen:* `ondblclick` der Kachel öffnete das Modal, weil zwei Tipps auf 🗑 („Weg?“ → löschen) ein Doppelklick sind → `ed/del.ondblclick`
  stoppt. `#ownAll` (ab 2 Clips) → `/api/own_del_all`, zweimal tippen.
- *Stile je Modus:* `.styles3 button{display:flex}` überstimmte `hidden` → `[hidden]{display:none!important}`. Reel zeigt nur Reel-Profile,
  Mini nur `film*`; Ergebnis-Chips ebenso (`r.mini`). Neu `filmbox` (Kasten je Zeile über `_ink_bands()`, `pad` 1,05) und `filmmono`
  (Courier Prime Bold). Kachel-Demos für Untertitel ×2,3 groß, kurze Texte. Vorschau `ar` (5:4/4:5) in `cap_preview`/`prevBox()`.
- *Untertitel-Regeln* (Netflix TTSG, siehe `docs/RECHERCHE.md`): `maxl` (nur Untertitel 2 Zeilen), `caps_norm()` (5/6 s, 2 Bilder Abstand) nur
  bei `look` `film*` – Reel-Text rendert exakt wie v2.27.

**v2.29 (2026-12-14)** – Bericht 19:06: „Totalschaden/Missverständnis – ich konnte gar keinen Song auswählen. Die Videos sollen ohne Ton ablaufen,
wie beim anderen Modul wird der Song an der Stelle draufgelegt und dann der Text dazu“, „Layout auf dem MacBook total Schaden“, Startseite „als ob
da 9 hinkommen“; Nachricht: „alles hat so einen leichten Linkstouch – muss in der Mitte sein“
- *Mini-Ablauf neu:* Format → Aufnahme (`rec`) → Song → Text → Video. Die Aufnahme ist NUR Bild (`RECF` im JS, nicht mehr `song`); Song, Stelle und
  Text laufen wie im Reel (Song-Gedächtnis des Songs). `/api/mini {rec, song{id,start,end}, captions, capstyle, fmt, n, grade}`. Länge = Song-Stelle.
  `/api/song` mit `X-Mini` braucht keinen Ton mehr (Standbild `<sid>.thumb.jpg` statt Welle, auch nachträglich über `/song/…thumb.jpg`),
  `/api/songs?mini=1` listet Aufnahmen über ihre Meta. Dedupe nur innerhalb derselben Art (Song/Aufnahme).
- *Lippensync:* `audio_env()` = spektraler Fluss (8 kHz, 100 Werte/s, ohne langsame Lautstärke), `sync_runs()` sucht 6-s-Stücke (Schritt 2 s) per
  `audio_sync()` im ganzen Song (z ≥ 6,5), gleicher Versatz ±0,12 s = ein Lauf (mind. 2 Stücke); Grenzen an Bildschnitte in der Nähe gelegt
  (Anfang: nächster, Ende: frühester). Test: Song leise mit Hall + Rauschen im Video → beide Takes exakt (5,0 s / 21,04 s), fremder Ton z ≈ 4.
  `mini_plan()`: je Lauf, der die Song-Stelle abdeckt, ein synchrones Video; sonst je Take ≥ L ein Fenster (nicht ganz vom Anfang); sonst Takes
  aneinander + Bumerang. Ton = Song-Stelle (wie `build`), Bild per `trim`+`concat`, `mini_crop` zieht das Motiv um 25 % Richtung Mitte.
- *Layout:* `.tabs.big` 2×2 und so hoch, dass es den Bildschirm füllt; `#p-rec` = `.lay` (Drop-Fläche/Video links, Format/Farben/Wie viele rechts);
  Stepper unter 1180 px ohne Umbruch (kleiner). Text-Vorschau im Mini-Modus zeigt das Standbild der Aufnahme und gleich eine Zeile.
- *Mittig:* gemessen über alle Profile (Tinte ±2 px), aber optisch nach links: Blocksatz (kurze letzte Zeile linksbündig, Schwerpunkt bis −48 px)
  → letzte Zeile unter dem Block gemittelt; Mix (Schreibschrift ragt rechts raus, ganzer Block gemittelt → Hauptzeile links) → nach der Hauptzeile
  mitteln, Schreibschrift nur 3 % statt 6 % nach rechts. Script `v228/center.py` misst Kasten- und Schwerpunkt-Abweichung je Profil.

**v2.30 (2026-12-14)** – Bericht 20:10: „Stelle von mir selbst ist sonst Zufall – ich will sie wählen wie beim Song (Slider)“, „unten die Zeilen
sollen beim Abspielen mitgehen“, „Zeilen gehen hoch – das darf nicht springen“, „Wort für Wort kommt bei schnellem Rap nicht hinterher“,
„im Zweizeiligen muss er 1, 2 Zeilen zusammenfügen“, Rust-Recherche; Nachricht: „Song + Video sichtbar, zuschneiden in 16:9, 5:4, frei – One-Taker bauen“
- *Mini-Schritte:* `MINI_STEPS` = Format → Song → Text → Bild (`rec`) → Video. Bild-Schritt: `#recBox` (ganzes Video, `object-fit:fill`, Größe per
  `recLayout()`), Zuschnitt `#recCrop` (Anteile `RECC`, `FMT_AR`, Ecke `#recHdl` = Größe, „Frei“ ohne festes Verhältnis, `cropFit()` beim
  Formatwechsel), Filmstreifen `#recStrip` (`/api/recstrip` → `<sid>.strip.jpg`, ffmpeg `fps+tile`) mit Fenster `#recWin` (Länge = Song-Stelle,
  `recSet()`), `recFindSync()` (`/api/minisync` → `mini_runs()`), Probe `#recPlay` (Video stumm + `song.buf` per WebAudio + Text über
  `recCapPaint()` im Rahmen, Song-Fortschritt `#recSongBar`). `/api/mini` bekommt `at`, `sync`, `crop`, `fmt` (54/45/169/239/11/916/frei).
  `build_mini`: mit `at` genau ein Video, `crop` statt `mini_crop`; frei → kurze Seite 1080, lange ≤ 1920.
- *Mitlaufen:* `.caps` eigene Scroll-Fläche (44 vh, `position:relative`), `capFollow(i)` rollt nur die Liste; `focusRow` mit `preventScroll`.
- *Nicht springen:* `cap_masks()` gibt `meta` (`main`, `l0` = Mitte der ersten Zeile, `lines`) zurück; `cap_image()` verankert die ERSTE Zeile auf
  der Positions-Höhe (außer `arch`/`tilt`/`untertitel`). Gemessen: erste Zeile ±4 px bei 1/2/3 Zeilen (Plakat ändert Größen je Zeile – Stil).
- *Wort für Wort:* `cap_reveal_plan()` fasst Wörter < 0,2 s Abstand zu einer Stufe, jede Stufe zuerst 2 Bilder halb (`("w", k, kp)`, Füllung 110).
- *Zwei Zeilen zusammen* (`capstyle.pair`, Checkbox `#capPair`, Preset Clean = an): `pairGroups()`/`capsOut()` im JS paaren Nachbarn (≤ 0,8 s
  Lücke, ≤ 8 s zusammen, ohne „/“) zu „a / b“ mit `r2` = Start der zweiten. NUR fürs Rendern/Vorschau – gespeichert wird ungepaart (`capsClean`).
  Server: `clean_caps(words=True)` liefert `(t, s, e, ws, r2)`, `cap_reveal_plan(…, r2)` → `("l", 1)` dann alles; `cap_masks` kennt `("l", k)`.
  Achtung: in `burn_captions` heißt die Variable `row2` – `r2` ist dort schon der Zufallsgenerator (war ein Absturz im Test).

**v2.31 (2026-12-14)** – Bericht 21:01: „Text springt … muss immer an der gleichen Stelle sein, nicht unterschiedlich hoch“, „Dreierteilung
im Videoauswahltool“, „im Slider die Stelle aussuchen, wo ich starten will – wann es droppt“, „tight wie von 'nem Graphic Designer“
- *Ursachen gemessen* (`v231/jump.py`, erste Grundlinie über 8 Texte): Größe je Einblendung (längste Zeile füllt die Breite), Zeilenabstand
  aus der Tinte (Unter-/Oberlängen), Anker = Mitte der Tinte, Untertitel an der Tinten-Unterkante → bis 270 px Sprung.
- *`cap_masks` neu* (nicht für `stack`/`mix` – die füllen absichtlich je Zeile): Satzgröße = `min(cap, Breite, für die ein per[1]-Zeichen-Stück
  aus `CAP_REF` die Breite füllt)`; `cap_lines(..., fit=(Schrift, ws, T))` → `cap_wrap()` (gierig = Zeilenzahl, dann DP auf gleiche Breite,
  Funktionswort-Ende/Einzelwort teurer); `/`-Stücke ohne Wortgrenze. Nur wenn ein Wort zu breit ist oder > `maxl` (sonst 4) Zeilen → kleiner (≥ 72 %).
- *Raster:* `_cap_line_mask` gibt den vollen Schriftrahmen + Grundlinie zurück (senkrecht nicht mehr nach Tinte beschnitten); `_cap_vref()` =
  Versalhöhe („H“) bzw. Oberlänge/Unterlänge bei gemischter Schreibung. Grundlinie n+1 = n + Unterlänge + gap·Größe + Versalhöhe.
  meta: `l0` (Mitte der Versalhöhe Zeile 1), `rows` (Kasten je Zeile, `cap_fx(..., rows)`), `lh` (Zeilenabstand), `tref` (Satzbreite).
- *Untertitel:* erste Zeile fest, Platz für 2 Zeilen, deren Unterkante bei 89 % (Netflix setzt unten fest – hier bewusst andersrum, weil der
  Nutzer „nicht springen“ will und „2 Zeilen zusammen“ die zweite Zeile nachschiebt). `align: left` → linke Kante bei `W/2 − tref/2`.
- Blocksatz-Lücken max. 0,4 × Größe (vorher 0,9).
- *Bild-Schritt:* Drittel-Raster als `::before/::after` von `#recCrop` (beim Ziehen `.drag` deutlicher, `▦` → `.nogrid`, `localStorage.recGrid`).
  Song-Leiste `#recSong` = Canvas `#recWave` (Spitzen der Song-Stelle, Textzeilen grün, Drop pink aus `#drop`), Antippen/Ziehen → `recPsSet()`
  (rastet ±0,25 s auf `song.an.downs`), `recPs` = Probe-Start in der Song-Stelle; Probe spielt Song ab `start+recPs`, Video ab `recAt+recPs`.
  `⏮ Anfang`, `⏭ Drop` (1 Takt davor). Neue Song-Stelle → `recPs` = 0.
- *Startseite:* drei Spalten, Kachel füllt den Bildschirm, Umriss-Icons im Format-Seitenverhältnis (`em.fr i`, `--w/--h`), Spezifikationszeile.
  Gestaltungsregeln im CSS-Block „v2.31 Feinschliff“ (4er-Raster, eine Knopfhöhe je Reihe `--h-btn`, Schriftskala).

**v2.32 (2026-12-15)** – Bericht 01:48: „Text hat die ganze Zeit voll geflackert“, „jeder Modus hat sein anderes Zeitding → versetzt“, „beim
Verziehen nehme ich aus Versehen immer das Falsche, die dahinter“, „minimaler Zoom rein oder raus, cinematisch ganz leicht“, „Bereich kürzen und verschieben“
- *Flackern gemessen* (`v231/flick.py`, Text-Pixel je Bild): bei jeder Zeile mit Stufen (ffconcat) EIN Bild ohne Text genau beim Wechsel auf das
  letzte Bild – nur mit echtem MP4 als Hauptvideo, nicht mit lavfi. `fps=30` hinter `format=yuva420p` (nur für Bildfolgen, `stepped`) behebt es.
- *Vorschau:* `capPre(x, cb)` dekodiert alle Stufen-Bilder vorab (`Image.decode`), `capStep()` zeigt die letzte fertige Stufe ≤ Zeit, sonst bleibt das alte Bild.
- *Timing:* `tlPush` löschte `c.w` bei jeder Änderung → Wort/Tippen fielen auf Schätzung zurück. `tlWords(d, j)` rechnet die Wortzeiten vom Stand beim
  Anfassen (`d.sw`) linear auf den neuen Block um. `cap_reveal_plan` „tippen“ mit `ws`: jedes Wort ab seiner Zeit, ≤ 0,05 s je Buchstabe, Stufen ≥ 1 Bild.
- *`tlHit`:* zuerst der Block, in dem x liegt (Ränder = innere 25 %, 3–8 px), sonst die nächste Kante ≤ 8 px. Vorher gewann an einer gemeinsamen Grenze
  immer die linke Kante des nächsten Blocks.
- *Kino-Zoom:* `MINI_MOVES` (aus/rein/raus = 0/±3,5 %), `mini_move(OW, OH, L, move)`: in doppelter Größe skalieren, `scale eval=frame` mit
  Kosinus-Verlauf, mittig beschneiden, verkleinern (Unruhe 0,04 statt 0,06 px je Bild, `v231/zoomq.py`). Standard „rein“ (`REC.move`), steht in der Meta.
  Probe: `transform: scale()` aufs `<video>` mit Ursprung = Mitte des Rahmens (Text bleibt fest).
- *Bereich kürzen:* `recTrim(m, x)` – Ränder des Fensters (12 px) ziehen; links verschiebt Video- und Song-Anfang gleich (Sync bleibt), rechts das Ende;
  `CAPS` (+ Wortzeiten, Drop) rücken um die Verschiebung, Zeilen außerhalb fallen raus, `capsFor = regKey()` (kein Neuladen aus dem Gedächtnis).

**v2.33 (2026-12-15)** – Nachricht: „Untertitel in der Höhe verschieben, weil er in einem blöden Bereich gelandet ist“, „Knöpfe fehl am Platz,
Layout so komisch, dass man dämlich scrollen muss, null responsive – 2027, das geht eleganter, auf App-Standard“
- *Höhe:* `style.yoff` (Anteil der Bildhöhe, − = höher) – `cap_image` addiert es auf `cyp` bzw. die 89-%-Unterkante der Untertitel (dann nie aus dem
  Bild, Hochformat bleibt in `safe_y`). `cap_preview` reicht es durch. Drei Regler mit Klasse `.capYr` (−15 … +15 %, Doppelklick = 0): `#capY`
  (Text-Inspector, Quelle für `capStyle()`), `#recCapY` (Bild-Schritt → `recCapStill()` zeigt die erste Zeile im Rahmen), `#resCapY` (Ergebnis →
  `resCapY()` = `/api/refinish` mit `capstyle`). `capYUI()` hält alle drei + Beschriftungen `.capYV` gleich; `txtUI()` übernimmt den Wert des Videos.
- *App-Gerüst* (CSS-Block „v2.33 App-Gerüst“, nur ab 981 × 600 px): `html,body` ohne Scrollen, `.wrap` = Spalte mit 100vh, `.top` und `.navrow` fest,
  sichtbare `.pane` füllt (`flex:1;min-height:0`), `.lay>.card` scrollt in sich. Text: `.card.main` = Spalte, `.caps` nimmt den Rest; Clips: `#pickBody`
  scrollt; Ergebnis: `.stage` füllt; Startseite: Kacheln = volle Höhe; ≤ 820 px Höhe kompakter. Darunter bleibt das alte gestapelte Layout (scrollt).
- *Bild-Schritt:* `recAvail()` rechnet die Videohöhe aus dem freien Platz der Karte (`ResizeObserver`), Aufnahme-Auswahl (`.recBar`) in der Kopfzeile,
  Knopfreihe ohne Umbruch (kurze Namen, Titel als Tooltip).
- *Ein Hauptknopf:* In „Clips“ ist `#build` ausgeblendet, `navNext` spiegelt ihn per `MutationObserver` (`navBuild()`) und baut. `txGo` ist nur `pri`, solange
  `#caps` leer ist, sonst `pri2` (umrandet). „Text pro Einblendung“ (`#wpc`) steht in der Werkzeugleiste (`.btns.tbar`).

**v2.34 (2026-12-15)** – Nachricht: „Live einsprechen nie genutzt“, „Texterkennung Timing und Text lässt zu wünschen übrig – ich muss 50 % überarbeiten“,
„Automatisierung, die handmade aussieht“; „Punkt vier soweit es Sinn macht – das Lernen hat bisher nicht viel gebracht“
- *Erst messen:* `v234/pairs.py` holt aus allen Berichten Paare „TEXT ERKANNT“ (Wörter mit Zeiten) → nächstes „TEXT GESPEICHERT … von dir bearbeitet“ (18 Paare,
  1030 Wörter). `prep.py` = WER (22 %) + deine Umbrüche auf die erkannten Wörter abgebildet; `search.js` stimmt `group()` mit Gegenprobe (Hälften der Songs)
  ab → kein Gewinn. Takt-Phase (BPM aus `beats_ai`-Ereignissen, Ausschnitt rastet auf Downbeat) und Reime: kein Signal. Zeitleisten-Korrekturen aus
  „BEDIENUNG … Zeitleiste …“: Anfänge symmetrisch ±0,4 s, Enden +0,43 s. Test-Audio mit ffmpeg-`flite` (Wörter an bekannten Zeiten über Beat, `mksyn.py`).
- *Vorlauf:* `asr_audio` schnitt ab `max(0, start − 0,3)` – bei start < 0,3 fehlte der Vorlauf, `asr_words`/`vocal_regions` zogen trotzdem 0,3 s ab. Jetzt wird
  vorne mit Stille aufgefüllt (gemessen: Ø-Fehler Wortanfang 0,42 → 0,13 s im Test).
- *`group()`:* Zeilenende = min(nächste Zeile − 0,03, letztes Wort + 0,45) (vorher + 0,1).
- *`junk_word()`/`drop_junk()`* in `asr_words`: Tokens ohne Buchstaben/Ziffern, „-“-Bruchstücke ≤ 4 Zeichen oder nur Ziffern, Einzelzeichen-Schleifen;
  Abschnitte mit > 40 % Bruchstücken fliegen ganz raus.
- *Selbst-Test:* `asr_tune(say, stop)` (vorher `sep_test`) ohne/mit Stimm-Trennung auf `sep_windows()`; übernimmt nur bei echtem Gewinn (weniger Fehler UND
  ≥ 10 % oder ≥ 3 Wörter). `tune_loop()` (Thread, ab 10 min nach Start, alle 15 min): nur im Modus „auto“, ≥ 2 Fenster, neue Signatur (`sep_windows_sig`),
  ≥ 6 h seit dem letzten Test, kein Job läuft; `stop` = ein Job läuft → `TuneStop`. Fehler (z. B. kein Apple-Chip) → `config.tune_fail` 7 Tage Ruhe.
  `ASR_LOCK`/`SEP_LOCK`: Whisper und Demucs nie gleichzeitig. `/api/sep` liefert `tune`/`fail`; `transcribe` meldet die gemessene Quote. `REELGEN_NO_TUNE=1` aus.
- *Live einsprechen* (HOLD, `#capTap`, `#hold`) entfernt; `HOLD` bleibt als `null` (wird in `playCaps`/Zeitleiste noch abgefragt).

**v2.35 (2026-12-15)** – Bericht 18:54: „jetzt kann ich nicht mehr runterscrollen bei den Zeilen“, „es gibt keine Schritt-zurück-Taste, ⌘Z macht nichts –
welche App hat kein Zurück?“; Nachricht: „man sieht einfach nicht, dass das reinzoomt“
- *Scrollen:* `#p-text .card.main>*{flex:none}` (v2.33) war spezifischer als `#p-text .caps{flex:1…}` → Liste so hoch wie ihr Inhalt, Karte `overflow:hidden`
  schnitt ab. Jetzt `#p-text .card.main>.caps` (gleiches Gewicht). Der v2.33-Test hatte zu wenige Zeilen → `v235/un.js` prüft mit 30 Zeilen bei 1000/1280/1440.
- *Rückgängig* (Block vor `capsUI`): `UDOM` je Bereich (`text`, `song`, `clips`, `rec`) mit `key()` (anderer Song/Ausschnitt = neuer Verlauf), `snap()`
  (JSON-Stand), `load()`, beim Bild `extra()` (Zeilen – nur zurückgelegt, wenn sich der Bereich ändert, sonst gingen Text-Korrekturen verloren).
  `uSync(d, lab)` nach jeder Änderung (alter Stand → Stapel), `uBase()` = Grundstand ohne Eintrag (nach `memLoad`, KI-Takt, Kürzen), `uEnter()` bei jedem
  Schritt-Wechsel (`renderStepper`). Getippt, aber noch nicht bestätigt → ⌘Z holt den Stand vor dem Tippen; Tipp-Pause ≥ 1,2 s = eigener Schritt.
  Beschriftung kommt aus `uPush` (`el` von „Text erkennen“/„Bild“). ⌘Z/⇧⌘Z/Strg+Y im Capture-Listener, nur wenn der Fokus in `#caps` oder in keinem
  Textfeld ist (Suchfeld, Songtext behalten ihr eigenes Rückgängig). pywebview: WKWebView gibt ⌘-Tasten zuerst an die Seite (performKeyEquivalent) –
  sein eigener `keyDown_` ruft nur `undoManager().undo()` der WebView auf, das kennt unsere neu gebauten Felder nicht. Knöpfe ↶ ↷ in `.tools` (`mousedown`
  verhindert → Fokus bleibt im Feld), `#uToast` zeigt, was zurückgenommen wurde.
- *`recTrim`* setzt jetzt `recKey` neu – vorher lief beim Zurückkehren in den Bild-Schritt `recFindSync` erneut und warf Stelle + Probe-Start zurück.
- *Mini-Zoom:* gemessen an der Kante eines Farbbalkens: alte Kette `scale(eval=frame)`+`crop x=(iw-ow)/2` – crop kennt nur die Größe vom Start → Zoom aus der
  Ecke oben links (linke Kante wanderte nach innen). Und 3,5 % über 19 s = unsichtbar. Jetzt `mini_zoom(L)` = 0,42 %/s, 6–10 % (19 s → 8 %), Verlauf
  60 % linear + 40 % Kosinus, `perspective` (sense=source, eval=frame, kubisch): mittig, Unruhe Ø 0,13 px/Bild, ~2× schneller; ohne perspective
  `zoompan` in 1,5-facher Größe (Ø 0,21 px). JS-Probe rechnet dieselbe Kurve. `MINI_MOVES` ist jetzt nur noch die Richtung (±1).

**v2.36 (2026-12-15)** – Bericht 21:03 („ist das so gewollt, dass es angeschnitten ist?“ – Pixabay 232 „Rocket“ im Squash, links ein dunkler Balken),
Nachrichten: „die Cuts sind nice, aber die Effekte zieht er immer wieder so rein – generated shit, Variation ist das Zauberwort“ und „schau dir weitere
Bildfehler an, die dazu führen, dass es nicht gescheit framed“
- *Balken:* `bar_scan()` vor `detect_crop` (alt = `detect_crop_old`, Rückfall): 18 Bilder (6 Stellen × 3) 192×108 grau; Spalte/Zeile = Balken, wenn das
  98. Perzentil ≤ Boden + 14 UND der Mittelwert über die Zeit ≤ 8 schwankt UND danach eine Kante kommt (≥ Boden + 28 in den nächsten 3 %); 2,5–30 % je Seite,
  jede Seite einzeln (einseitig, Windowbox), +0,6 % Rand, gerade Anfänge. cropdetect (limit 16) übersah graue/verrauschte Balken, und die alte Regel
  verlangte „beide Seiten gleich, oben/unten nichts“. Test `v235/bars.py`: grau/schwarz/einseitig/rundherum erkannt, Weltall/Nacht/ohne → nichts;
  61 echte Clips: 5 neue Zuschnitte, per Kontaktbogen geprüft (16:9 in 4:3, 1903er Film-Ränder richtig; Filmscan mit hellen Perforationslöchern nur halb).
- *`frame_fix()`/`fix_chain()`:* SAR ≠ 1 (DV/MPEG-2) → `scale=trunc(iw*k/2)*2:ih,setsar=1` (vorher verzerrt, weil die Kette setsar=1 setzt), Zeilensprung
  („top/bottom first“) → `bwdif`/`yadif` deint=interlaced. Kette beginnt immer mit `crop=` (Messungen prüfen `startswith("crop=")`). `squash_stretch` rechnet den
  Pixel-Faktor mit. In 61 echten Clips: 0 Fälle (IA liefert meist quadratische MP4s) – Absicherung.
- *Zooms aus der Mitte:* `zoom_mid(W, H, z, dx, dy)` – crop rechnet die Größe pro Bild aus demselben Ausdruck wie scale. Vorher crop mit `iw` hinter
  `scale(eval=frame)`: iw bleibt die Größe vom Start → Hook-Push-in, Zoom-Durchflug, Fokus und Zoom-Punch zoomten aus der Ecke oben links (Bild rutschte nach
  rechts unten, Vergleichsbild `v235/zoomcmp.png`). Push-in mit Motiv jetzt NACH dem Ausschnitt (um dessen Mitte = Motiv).
- *Handschrift* (`FX_HANDS`, `pick_hand()`, `hand_accents()`): gezählt über 104 Videos (`v235/fx.py`): Blitz + Zoom-Durchflug = 2/3 der Übergänge, Zoom-Punch
  73/105 Akzente. Je neues Video (nicht bei gegebenem Seed) eine Handschrift mit `fresh_weight` über `intros.json` (`fx`, `kinds`), Arten der letzten zwei
  Videos ×0,35/×0,5, eigener Zufall `seed ^ 0xF0F0` (rnd bleibt), im Rezept `_fx`/`_fxr`. pur = keine Übergänge (außer Hook-Swoosh), Drop evtl. kleiner Punch;
  druck = Punches auf Drop/Phrasen/erster Salve; fluss = whip/focus/zoom an Phrasen, keine Akzente; licht = Blitz/Lichtleck; mix = alt, sparsamer.
  Rezepte ohne `_fx` (alle bis v2.35) laufen durch den alten Code → bildgleich. Simulation (`v235/hand.py`, 40 Videos): 1× gleiche Handschrift hintereinander,
  11/40 ganz ohne Effekte.

**v2.37 (2026-12-15)** – Bericht 21:52: „Autocorrection muss off sein, der ändert mir Slang-Wörter“, „Shift-Enter muss genauso wie Enter funktionieren“,
„wenn ich während des Laufens eingreife, muss dieses Runterlaufen stoppen, erst beim Neustart wieder“, Text-Stile-Feedback (Mix: „immer die gleiche Farbe –
4 Farben wählen“, „Abstände zu groß“); Nachricht: „hat alles wieder so einen Rechtsdrall – miteinander bündig, insgesamt mittig auf dem ganzen Bild“
- *`noFix(el)`:* `autocorrect/autocapitalize/autocomplete=off`, `spellcheck=false` für Zeilen-Felder (in `capsUI`), `#lyrics`, `#terms`.
- *Shift+Enter* = Enter (Zeile teilen); der alte „ / “-Umbruch per Shift+Enter ist raus, „/“ tippen geht weiter. Hinweis `#tapHint` angepasst.
- *`capFollowOff`:* wheel/pointerdown/keydown/touchstart in `#caps` während `capSrc` läuft → `capFollow(i)` rollt nicht mehr; `capFollow(i, 1)` (Fokus beim
  Teilen/Verbinden) darf immer; `playCaps` setzt zurück.
- *Mix:* `style.acc` (rot/pink/gelb/cyan/wechsel = je Text per crc32) → `CAP_ACCENTS`, `cap_fx(..., accent)`, `cap_preview` reicht `acc` durch; Auswahl `#capAccSeg`
  (nur bei Look mix, `presetUI`). Schreibschrift senkrecht nach der GEDREHTEN Tinte gesetzt (8 % Überlappung statt Oberlänge der Schrift – Mr Dafoe hat riesige
  Oberlängen, „cry“ hing weit unten), Größe ≤ 0,97 × Breite der Hauptzeile inkl. 7°-Drehung, waagrecht mittig (vorher +3 %), v2.29-„nach Hauptzeile mitteln“ entfernt
  → ganzer Block mittig. Kopierer: Mitte = halb Tinte, halb Alpha des fertigen Bilds (Schmiere läuft nach rechts). `v228/center.py`: Mix Kasten ±0 px (vorher +22).

**v2.38 (2026-12-17)** – Nachrichten 17.12. + 2 Beispielbilder (TikTok „xoxo404 – schülerVZ“): Text-Modus „schreibt die Seite voll, pam pam pam, Abstände
verschieben sich“, Formate wie CharlieScreen, Stile (Sticker raus, Digital bleibt, Kopierer geiler, „Sticky“/Gotik animiert, Panel überfordert), Mini:
„Bildschirmaufnahme mit Facecam, Ton ist dabei – nur Text drauf“, „letztes Video läuft direkt, erschreckt mich“, „Cut setzen, Cut, rauslöschen, rückt nach –
kein Editing-Tool“; Zeitleiste „falschen angeklickt – aneinander = beide schieben, außer vorher ausgewählt; Strich in der Mitte breiter“; Abspielen „beim
Schreiben stehen bleiben, ab Zeile weiterspielen“
- *Vollschreiben* (`look: fill`, eigener Weg `burn_fill()`, Abzweig am Anfang von `burn_captions`): `fill_pages()` bündelt Zeilen zu Seiten (neue Seite bei
  ≥ `FILL_GAP` 2,5 s Pause oder wenn voll), Größe je Seite aus `FILL_SIZES` (Anteil von `min(W, 0,75·H)`), Punkte: Füllgrad ~85 %, 2–3 Wörter je Zeile, Zufall,
  nie dieselbe Größe wie davor; zu lange Zeile → bei kleinster Größe geteilt. `fill_image()` setzt jede Stufe NEU (fertige Zeilen Blocksatz über die volle
  Breite, wachsende Zeile linksbündig → springt in den Blocksatz = „Abstände verschieben sich“), Arimo 500 (`FILL_FONT`), Effekt `soft` über `cap_fx`, Ränder
  3,5 %, oben `SAFE_TOP`-ähnlich 11 % (quer 7 %). Stufen = Wortzeiten (`fill_steps`, gleichzeitige Wörter zusammen) als ffconcat-Vollbild-PNGs mit `fps=30`.
  Auto-Farbe je Seite per `legibility_boost`. Vorschau `fill_preview()` (eine Zeile als Seite, ≤ 400 px breit). CAP_PROF-Eintrag `fill` nur als Platzhalter.
  Getestet `v235/fill.py` (Kontaktbogen + Einbrennen, ~23 s für 18 s).
- *Formate:* `FORMATS` + p45 (1080×1350), l54 (1350×1080), l43 (1440×1080), w219 (2560×1080); Chips `VFMTS` in der Kachel „Video + Text“ (`vfUI`, `VFMT`,
  `localStorage.vfmt`), `o.format=VFMT`, `prevAr()`/`prevBox()` folgen. `cap_masks`: im Querformat Satzbreite/Größe nach der kurzen Seite (`BW_`), Mix-Schreibschrift ebenso.
- *Stile:* Reihenfolge Vollschreiben, Blocksatz, Plakat, Mix, Digital, Kopierer, Gotik, Marker, Röhre; Sticker raus (rendert weiter). Panel: Anzeige/Farbe/Größe/
  Position/Höhe/Lesbarkeit/Verschieben in `details#capMore` („Anpassen“, Zustand in `localStorage.capMore`). `CAP_BOIL` {copy: 3 Varianten/0,125 s, gotik: 3/0,2 s}:
  `cap_fx(..., boil)` ändert nur das Rauschen (Schlieren bleiben), in `burn_captions` als ffconcat-Wechsel, in `cap_preview` als Stufen. Kopierer: Schwelle mit
  niederfrequentem Rauschen (körnige Kanten), Tonerspritzer im Ring (0,8 %), Geisterabdruck (×0,28, versetzt). Gotik: `overlay y` + 0,45 % H · sin(2π·0,45 t).
- *Zeitleiste:* `tlHit` – gemeinsame Grenze (Lücke ≤ `TL_JOIN` 0,08 s) ±10 px = `m:'b'` → `tlJoin()` (einer länger, der andere kürzer, Wortzeiten mit `tlWords`),
  breiter weißer Griff in `tlDraw`; ist ein Block ausgewählt (`tlSel`, Antippen), haben SEINE Kanten ±10 px Vorrang. Ränder innen 6–14 px.
- *Abspielen:* ▶ je Zeile = `playCaps(c.s)` bis zum Ende; keydown/pointerdown auf ein Zeilen-Feld während `capSrc` → `capSrc.stop()`.
- *Mini:* kein Autostart mehr (`recLastUI()`: Knopf „↺ Letztes Video“). „🎥 Ton aus deinem Video“ (`#ownSnd`, nur im Mini-Tab): `/api/recaudio {id}` legt
  `<id>.preview.wav` an → `useSong()` mit der Aufnahme als Song; `ownSound()` = song.id == RECF.id → `recSet` erzwingt `recAt = song.start`, `recSyncAt` = sync.
  *✂ Schnitt* (`#recCutB`): erster Druck = Anfang an der Abspielstelle (roter Strich), zweiter = Ende → `RECX` (zusammengelegt), rot schraffiert im Filmstreifen,
  `recKeep()`/`recVmap()` (wie `mini_keep()` im Server), Fenster zeigt den ganzen genutzten Bereich, Probe springt über Schnitte (eigener Ton: Audio startet neu),
  Undo über den rec-Stand (`x`). `/api/mini` `cut`; `build_mini`: `mini_keep(at, L, cuts, dur, own)` – mit Song läuft das Video weiter bis L voll, mit eigenem
  Ton fehlen Bild UND Ton (`atrim`+`concat`, Fade im Filtergraph), L wird kürzer; JS `capsCut()` verschiebt den Text entsprechend. Getestet `v235/own.py`:
  eigener Ton 8 s − 1,5 s = 6,5 s (Bild = Ton), Song + 2 Schnitte = 8 s.

**v2.39 (2026-12-17)** – Screenshot Startseite: „wie sieht das aus?“ (Format-Chips riesig, 21:9 in zweiter Reihe), „wieso ist bei Squash so ein Balken
drunter?“, „ich muss sehen, wie das Format ist – die ganzen Zahlen“; „ich brauche diese Erklärtexte nicht – kurz, knackig, kompakt“; „die ganzen Text-Modi
auch im Musikvideo, sonst kann ich die geilen Texte nie nutzen“
- *Chips riesig:* `.tabs.big span{min-height:4.35em;max-width:34ch}` griff auch auf die Chip-`span`s. Jetzt `.tabs.big .vfmts` als Raster (7 Spalten, unter
  1180 px ohne Namen), jede Kachel = Rahmen im echten Seitenverhältnis + Name (`VFMTS[i][3]`: Reel/Feed/Quadrat/Quer/Breit/Retro/Kino) + Verhältnis.
  Drüberfahren → `vfIcon(k)` verwandelt das große Icon (mit Übergang) + Beschriftung `#vfCap`; Klick über `closest('.vf')`.
- *Kachel-Layout:* `em.fr` steht nicht mehr absolut (lag bei kleinen Fenstern über dem Titel), sondern `flex:1` im Fluss; ≤ 820 px Höhe Icon ×0,72.
- *Squash:* ein flacher Streifen statt 16:9 + Balken (sollte „vorher → nachher“ heißen, war unverständlich). Spezifikationszeilen (`small`) raus.
- *Erklärtexte:* Kachel-Texte auf einen Halbsatz, Hilfe-Zeilen in Bild-/Song-/Text-Schritt (`tlhint`, `tapHint`, Song-Ziehen, Look-Antippen) entfernt,
  Unterzeilen in den Mini-Knöpfen (Zuschnitt/Bewegung/Farben) weg, Meldungen gekürzt (`navHint` nur noch leer), Einstellungen knapper. Tooltips bleiben.
- *Mini-Stile:* `#presets` zeigt im Mini alle Stile (Untertitel zuerst, Trenner `.psep` „Text-Stile“), `capLoad` verwirft Reel-Stile im Mini nicht mehr,
  Ergebnis-Chips ebenso. `capApply`: Reel-Stil ohne eigene `pos` springt vom Platz `untertitel` auf `mitte`. Server war schon allgemein
  (`burn_captions`/`burn_fill`); getestet fill 5:4, Blocksatz 16:9, Mix 4:5, Plakat 5:4 (`v235/ministyle.log`). Reel zeigt weiter keine Untertitel-Stile.
- *Vollschreiben-Kachel:* zeigt die letzte Stufe (ganze Seite) statt des ersten Worts, Größe ×1,2, `object-fit:cover` oben links.

**v2.40 (2026-12-17)** – Bericht 23:07: „Vollschreiben leicht nach oben versetzt – musste ich korrigieren“ (Log: `yoff` +3,5 → +6 %, `size` 0,6 aus
einem anderen Stil übernommen), „Größe variiert nicht krass genug – ein paar Phrasen ganz groß, 3, 4 Wörter bedecken den Bildschirm“, „Text hängt beim
Abspielen, läuft nur hin und wieder mit“
- *Mittig:* `fill_top(p, g, width)` setzt die FERTIGE Seite senkrecht mittig in die Fläche (vorher klebte sie an `top`); aus der fertigen Seite gerechnet,
  damit beim Wachsen nichts springt. `p["y"]` → `fill_image(..., top=)`.
- *Riesig:* `fill_big()` – mit `FILL_BIG_P` 0,4 (nie zweimal hintereinander) wird eine kurze Zeile (≤ 5 Wörter, ≥ 0,6 s) allein als Seite gesetzt, in der
  größten Größe aus `FILL_BIG` (0,62 … 0,31 × ref), bei der jedes Wort passt und ≤ 4 Zeilen ins Bild gehen. `FILL_SIZES` breiter (0,28 … 0,15).
  Test `v235/fill2.py` (16 echte Zeilen, 1:1 und 9:16, Kontaktbögen `fillt/pages_*.png`).
- *Größe:* Stil-Kachel antippen setzt `size` auf 1 (die 60 % stammten aus einem anderen Stil).
- *Hängen:* jede Zeile holte ihr Vorschaubild erst, wenn sie dran war (0,2–1 s Rechnen + bis 2 MB Bilder dekodieren) → kam zu spät. `capPrefetch(i)` holt
  ab der aktuellen Zeile alle Bilder vorab (2 parallel, eigene Generation `cpqGen`), beim Abspielen sofort, sonst 0,5 s nach dem Antippen einer Zeile;
  `capBody()` baut denselben Schlüssel wie `prevShow3`; `CPV` wirft nur noch die ältesten Einträge raus (≤ 400). Ist das Bild der aktuellen Zeile noch
  nicht da, wird das alte ausgeblendet (`im.dataset.key`) statt falschen Text stehen zu lassen. Gemessen (`v235/sync.js`, 16 Zeilen à 1,15 s, im Container):
  richtige Zeile sichtbar alt 82–94 % → neu 100 %.

**v2.41 (2026-12-18)** – Bericht 21:54 + Screenshot Bild-Schritt + 11 Beispielbilder: „Cutting-Bereich total Schaden – ich will selbst Bereiche aus dem
Video picken und damit füllen, eine kleine Timeline wie Premiere“, „Zuschnitt nur von einer Seite“, „Drop/Anfang check ich nicht, Drop setzt du falsch,
Lippensync nie benutzt“, „wo soll ich schneiden? ich kann nicht in den Balken klicken und dort hingehen“, „nicht alles über Knöpfe – reindrücken und dort
cutten“; „Effekt-Modi: die Person ausschneiden/maskieren und so aussehen lassen wie in den Beispielen, ganz oder nur ein Stück“
- *Schnittplatz* (Block „v2.41 – Schnittplatz“ im JS): `RECE` = Stücke `{a, b}` in Video-Zeit. QUELLE `#recSrc` (Filmstreifen): Klick = Vorschau springt
  (`recShowSrc`), Ziehen = Stelle markieren (`recSrcSel`, Ränder anfassbar), Markierung in die Timeline ziehen (Geist `#recGhost`, Einfüge-Strich `#recIns`,
  rastet auf Stückgrenzen) oder ＋/Enter → `recInsert(a, b, t)` = am Spielkopf einfügen, ein Stück dort wird geteilt (Insert-Edit wie Premiere).
  Grün unten = schon benutzt. TIMELINE `#recTl`: Welle (Song-Stelle bzw. Ton der Stücke) + Textbalken, Blöcke mit Bildern aus dem Filmstreifen
  (`background-size = d/vis`, `position = a/(d−vis)`), Klick = Spielkopf + Bild (`recShowTl`, `recMap(t)`), Doppelklick = `recSplit` (selbst erkannt –
  `recTlDraw` baut die Blöcke beim ersten Klick neu, ein echtes dblclick kam nicht an), Block ziehen = umordnen, Ränder = Ein-/Ausstieg (ripple), ⌫ = löschen
  (letztes bleibt), S = teilen, ←/→ = 1 Bild (⇧ 1 s), Esc. Gelber Griff `#recEnd` = Video kürzer/länger (`recTrimEnd`, ändert die Song-Stelle).
  Mit Song ist die Timeline genau L lang: zu viel wird abgeschnitten, zu wenig läuft das letzte Stück weiter (`.ext` schraffiert, Server `mini_fill`).
  Mit Ton aus dem Video ist sie so lang wie die Stücke, die Probe spielt den Ton je Stück genau geplant (`AudioBufferSourceNode.start(when, off, dur)`),
  der Text wandert mit (`capsEdl`: Zeile zur ersten Stelle, wo ihre Video-Zeit liegt). Lippensync sucht still (`recFindSync`), solange nichts bearbeitet ist
  (`recEdited`) wird das erste Stück dorthin gelegt; Stücke im Takt des Songs zeigen 🎯. Drop/Anfang/Lippensync/✂-Knopf, `RECX`, `recPs`, Song-Leiste weg.
- *Server:* `/api/mini` `edl` → `mini_edl()` + `mini_fill(edl, L, dur, own)` → `segs`; eigener Ton nimmt jetzt immer den Concat-Weg, sobald das erste Stück
  nicht bei `song.start` beginnt (vorher `-ss s0` = falscher Ton).
- *Zuschnitt:* 8 Griffe (`.h` mit `data-h` nw/n/ne/e/se/s/sw/w); festes Format: Ecke = Größe mit festgehaltener Gegenecke, Kante = Größe um die Mitte der
  anderen Achse, an den Bildrand gekappt; Frei: jede Seite einzeln.
- *Effekte:* `seg_model()` baut DeepLabV3-MobileNetV3-Large in reinem PyTorch (`_seg_build`, gleiche Schlüssel wie torchvision) und lädt die torchvision-Gewichte
  (`SEG_URL`, 42 MB, BSD-3) – torchvision selbst passt nicht zu jeder torch-Version (Mac/3.14). Gegen torchvision 0.29 geprüft: Abweichung 0,0 (`v241/segcheck.py`).
  MPS, wenn da. `fx_mask()`: Person (Klasse 15) bei kurzer Seite 384 → Guided Filter (He 2010) auf ~360 px an die Bildkanten → weiche Schwelle → 35 % vom
  Bild davor (gegen Flackern), im Video nur jedes 2. Bild neu. `fx_frame()` Modi nach den Beispielen: leuchten (weißer Kern, blauer Schein in 3 Radien,
  Umgebung dunkel/blau), partikel (Lichtpunkte 16 % + Schein, Umgebung grau), waerme (Turbo-Farbskala, Kopf kühler, unten heißer, Raum blau), schatten
  (schwarzer Riss, roter Rand, Rest stark weich + Farbe + Korn), fenster (in der Person läuft das Video eine halbe Länge weiter, heller Rand).
  `fx_video()` liest/schreibt Rohbilder über ffmpeg-Pipes, 0,25 s weich rein/raus bei „nur dieses Stück“, läuft in `build_mini` VOR dem Text.
  Gemessen im Container (CPU): 0,14 s/Bild bei 1350×1080. Vorschau `/api/fxprev` (Bild an der Stelle mit Zuschnitt, ≤ 720 px) → `#recFxImg` im Rahmen,
  frischt sich 0,45 s nach Klick/Zuschnitt auf. UI rechts „Effekt“ (`#recFxSeg`, `#recFxWo`), `RECFX = {mode, a, b}` (Timeline-Zeit), im Undo-Stand,
  Balken `.fxbar` in der Timeline. Personen-Erkennung erkennt auf Material ohne Menschen manchmal Flecken – auf eigenen Aufnahmen gedacht.

**v2.42 (2026-12-18)** – Berichte 23:03/23:09: „in der Timeline nicht scrollen, wenn ich das Teil halte“, „rechts/links am Fenster ziehen und den Winkel
einstellen“, „mehrere Stellen mit Effekt bepacken ging nicht“, „weicher oder harter Übergang“, „Hände nicht clean genug“, „Farben je Modus“; „Video mittendrin
abgebrochen, was geändert, neu gerendert – trotzdem kam das alte“ (Log: Zurück während des Bauens, der Job lief weiter und zeigte sein Ergebnis)
- *Effekte je Stück:* `RECE[i].fx = {m, c, h}` statt `RECFX` (das bleibt nur als leere Variable). Stück angetippt → Effekt/Farbe/Übergang gilt für dieses
  Stück, nichts angetippt → für alle (`fxTargets`, Kopf „· Stück 2“ / „· alle Stücke“, „Auf alle Stücke“). Teilen/Einfügen behalten den Effekt
  (`recPart`), Badge `.fxb` je Block (rot = hart). `/api/mini edl` = `[a, b, fx]`; `mini_edl` liest fx, `mini_fill` gibt `segfx` mit, `build_mini` macht daraus
  Stellen im fertigen Video (`fxr`) → `fx_video(src, dst, ranges)` mit `pick(t)` (weich: `FX_SOFT` 0,35 s rein/raus, hart: genau an der Kante). Alte `o.fx`-Form
  geht weiter. Fortschritt nur noch alle 10 % (Log war voll).
- *Farben:* `FX_COLS`/`fx_col()` (Server) und `FXC` (JS-Punkte) – Leuchten 5, Lichtpunkte 4, Wärmebild Regenbogen/Glut (`_fx_glut`)/Nachtsicht, Schattenriss-Rand 4,
  Doppelbelichtung-Rand 3 + ohne. `fx_frame(..., col)`, `/api/fxprev col`.
- *Maske genauer:* `FX_SEG_SHORT` 512 (vorher 384), Guided Filter je Farbkanal auf ~640 px (`FX_GUIDE_PX`), r = w/110, eps 1e-3, Schwelle `FX_TH` (0,42 + 0,22),
  25 % vom Bild davor, Maske jedes Bild neu (Mac schaffte 34 ms/Bild). Grenze: DeepLab rechnet mit Schrittweite 16 – einzelne Finger bleiben weich.
- *Neigen:* `RECC.r` (Grad, im Uhrzeigersinn), runde Griffe `.rot` links/rechts am Rahmen, Winkel = atan2 vom Mittelpunkt (±45°, < 1,5° rastet auf 0),
  Doppelklick = gerade, `cropDraw` dreht per CSS. Server `crop_chain(cw, ch, cx, cy, rot)`: pad → Quadrat um die Rahmenmitte → `rotate=−rot` → Zuschnitt;
  außerhalb des Videos schwarz. Richtung mit Streifenbild geprüft (`v241/rot_out.png`). Gilt auch für `/api/fxprev`.
- *Spulen:* Spielkopf ±8 px greift vor allem anderen (`hit(p, noPh)`), Quelle ebenso (`m:'scrub'`), Mausrad/Trackpad auf Quelle/Timeline spult (⇧ gröber).
  Doppelklick-Erkennung nur, wenn beide Klicks auf einem Stück lagen.
- *Abbrechen:* `JobCancel` + `Job.cancel` – `say()` wirft, `run_job`/`run_mini` → `state: cancelled`. `/api/cancel {id}`; `/api/generate|relook|mini` warten per
  `job_wait()` bis zu 20 s, bis ein abgebrochener Job aufgeräumt hat. JS: `jobRun`/`jobFrom`, `goStep` aus „result“ während es baut → `jobCancel()`,
  ✕-Knopf im Bauen-Bild, `jobGo(id)` bricht ab, wenn schon vor der Antwort abgebrochen wurde, `poll` ignoriert alte IDs. Gemessen: Abbruch nach ~6 s
  (laufendes ffmpeg-Stück), direkt danach neu bauen geht.

**v2.43 (2026-12-19)** – Bericht 14:42: „dieses Mitlaufen beim Text funktioniert einfach nicht – der Brick wird angezeigt, aber unten der Rahmen dazu nicht,
schon 3-mal besprochen“, „Knopf, um die Clips aus Pexels selber zu reloaden“, „wählt super oft Schwarz-Weiß“, „Rolls-Royce Cullinan – kaum was“
- *Mitlaufen:* `prevShow3` kehrte bei geladenem Vorschaubild (seit dem Vorladen in v2.40 fast immer) VOR dem Setzen von `.cap.now` zurück → die Liste
  markierte nie die laufende Zeile. Jetzt `capMark(i)` ganz am Anfang von `prevShow`/`prevShow3`. `capFollow` rollt nur beim Zeilenwechsel (`capFolI`),
  vorher startete das weiche Scrollen in jedem Bild neu. Laufende Zeile zusätzlich farbig hinterlegt. Test `v243/follow.js` (30 Zeilen, 3 Stile): richtige Zeile
  markiert UND sichtbar 150/150; Mausrad während des Laufens → Mitlaufen aus.
- *Neu laden:* `#ownRe` → `/api/own_rescan`: `OWN_SKIP` leeren (Fehlgeschlagene nochmal), `OWN_WAKE` weckt `own_watch` sofort (sonst `wait(3)`), Datei muss dann
  nur 1 s statt 3 s ruhig sein; meldet `.crdownload/.download/.part` als „Lädt noch“. JS sieht danach 20 s lang jede Sekunde nach; `goStep('clips')` lädt sofort.
- *Weniger S/W* (`auto_look`): „Material ohne Farbe“ = Anteil farbiger Pixel unter den hellen (`ch > 14` und `> 0,18·max`) < 3 % (+1,2) bzw. < 8 % (+0,3).
  Vorher mittlere Farbigkeit < 14 – dunkles Material (schwarzer Maybach) hat die automatisch. 61 Clips: S/W-Filme 0,0 %, die falsch erkannten Farb-Clips 13–83 %.
  Der eigentliche Vorteil: Beim Haut-Test („sieht es noch normal aus“) war S/W ausgenommen – alle 6 S/W-Wahlen im Bericht hatten „Haut im Bild“. Jetzt
  kostet S/W bei Haut `0,7·(Haut-ok − 0,1)` (echtes S/W-Material hat keine Haut-Pixel, die Maske braucht Cr ≥ 135). Knapp (< 0,15) → S/W fällt aus dem Würfeln. Gleich ersetzte Auto-Looks: `o._autolook` im Rezept, `auto_fix_note()` beim Relook → `config.autoFix` {Video: [auto, neu]},
  Abzug `min(0,9; 1,2·ersetzt/(gewählt+2))` mit `config.autoHist` (letzte 30 Auto-Wahlen).
- *Suche allgemeiner:* `BROADER` (Modell → Marke → Kategorie: cullinan → rolls royce → luxury car, maybach → mercedes, urus → lamborghini, rolex → luxury watch …),
  `broader_term()` (kennt auch Stücke im Begriff: „schwarzer urus nachts“ → urus). `search_all`: 0 Treffer → erst allgemeiner, dann `related_terms`
  (vorher „cullinan“ → „cash counting“); < `SEARCH_FEW` 8 → bis 2 Stufen allgemeiner als eigene Reihe dazu („wenig zu … – allgemeiner“).

**v2.44 (2026-12-19)** – Nachricht + 6 TikTok-Bilder („souly archive“): „bitte diesen Schriftstil einbauen – jedes Wort irgendwie anders animiert,
jedes zweite bis dritte, mal von der Seite, mal einzelne Buchstaben“
- *Collage* (`look: streu`, eigener Weg `burn_streu()` wie Vollschreiben, Abzweig am Anfang von `burn_captions`; `CAP_PROF["streu"]` nur Platzhalter für
  Vorschau/Schriften). Schriften `archivon` (Archivo wdth 62/wght 560) und `archivow` (wdth 125/wght 800) aus derselben Datei wie `archivoc`.
- *Seiten* (`streu_pages`): Zeilen bis `STREU_GAP` 1,6 s Pause, höchstens 2 Zeilen und `STREU_WORDS` 6 (hoch) / 5 (quer) Wörter. `streu_layout`: Zeile →
  Stücke aus 1–3 Wörtern (25 % die ganze kurze Zeile); gedehnte Wörter (`_streu_long`, 3 gleiche Buchstaben) und Silben-Wiederholung (`_streu_chant`:
  jaja/yaya) stehen allein. Arten: norm (Höhe ×1,6–2,5, 12–21 % von `ref`), big (Versalien ×2,3–3,0, 45–60 %, höchstens eins je Seite – Chant zuerst),
  wide (breite Schrift, gedrückt), vert (90° gedreht). `ref` = `min(W, 1,3·H)` (quer größer, wie im 16:9-Beispiel).
- *Platz:* 160 Zufallsstellen je Stück, gerechnet mit der echten Tinte (`c["ink"]` aus `getbbox`, nicht dem Schriftkasten mit Polster – der war doppelt so
  groß und alles „überlappte“), Überlappung als Anteil am kleineren Stück ×30, Lesereihenfolge (nicht über / nicht links neben das vorige Stück) −1,5,
  grob von oben nach unten im Zickzack; passt nichts ohne Überlappen → Stück ×0,8 und nochmal.
- *Animation* (`STREU_ANIMS`): jedes 2.–3. Wort (Abstand 1–2 Wörter), nie dieselbe zweimal hintereinander: slide (von der Seite), drop (von oben/unten),
  letters (Buchstabe für Buchstabe), pop, stretch (hochziehen ab Grundlinie), focus (unscharf → scharf), smear (breit verwischt → normal), 0,22–0,32 s,
  Ease-out kubisch. `streu_steps` = jedes Wort + jedes Bild (30 fps) einer laufenden Animation → ffconcat-Vollbild-PNGs je Seite.
- *Aussehen* (`streu_frame`): Maske je Wort (`streu_piece`, Cache), weich (Gauß 0,45 % der kurzen Seite), Deckkraft 0,8, dunkler Schein (14 %),
  Farbe `STREU_RED` #7e0a10 bei „Auto“, sonst Weiß/Schwarz/eigene. Vorschau `streu_preview` über `/api/capprev` (wie fill), Kachel zeigt die volle Seite.
  Dunkles Bild (`streu_bg_lum` über `bg_frames`, linear < 0,14 unter den Wörtern) → Rot Richtung #e82a30, Schein heller (`hk`); nur bei Farbe Auto.
  Kontaktbögen `v244/sheet_*.png` (9:16, 16:9, 4:5) und Animationsstreifen `v244/anim_*.png`.
  Einbrennen 15 s / 84 Bilder ≈ 47 s im Container.

**v2.45 (2026-12-20)** – Bericht 14:19: „bei allen Texten ist die Ausfüllung des Bildschirms in den verschiedenen Formaten nicht immer optimal“
- *Gemessen* (`v245/fillm.py`: 11 Stile × 8 Formate × 4 Texte, Tinte des fertigen Bilds, Kontaktbögen `v245/sheet_<stil>.png`): Satzbreite `T` und
  Größe hingen an der kurzen Seite (`BW_ = min(W, 1,15·H)`) und der Umbruch an `per` des Profils → im Querformat ein schmaler hoher Stapel wie im
  Hochformat (Blocksatz 16:9: 22 % der Breite, 21:9: 16 %, Plakat/Mix 24–32 %). Hochformat/Quadrat waren in sich stimmig (dort hast du die Größe
  oft auf 60–85 % gestellt → bewusst unverändert).
- *`cap_wide(P, W, H)`* = `min(1,4; W/H − 1)` (0 bei Hoch/Quadrat und Untertiteln mit `minref`), `cap_per()` = Wörter `+round(2,4·k)`, Zeichen ×(1 + 0,35·k)
  → `cap_lines(..., per=)` (auch Plakat/Mix-Stapel), `BW_ = min(W, H·(1,15 + 1,2·k))`, `T ≤ 0,94·W`, `cap`/`cap2` ×(1 + 0,3·k), Referenzzeile aus doppeltem
  `CAP_REF` (lange Zeilen). 16:9: Blocksatz 22 → 27–32 %, Plakat 32 → 51 %, Mix 32 → 49 %, „ich komm in den club“ in einer Zeile ab 21:9.
- *Umlaut-Punkte:* `_cap_vref(f, upper, text)` – Versal-Zeilen (ab der 2.) mit ÄÖÜ bekommen die Höhe von „Ü“ als Oberkante; Plakat stapelt mit gap 0,06,
  die Punkte lagen in der Zeile darüber („FLUSSIG“ + Punkt zwischen „SAGT.MACH“). Erste Zeile unverändert (Anker, kein Springen).
- Geprüft: Hochformat/Quadrat bis auf die Umlaut-Zeilen identisch (`v245/before.txt`/`after.txt`), `v228/center.py` und `v231/jump.py` unverändert.

**v2.46 (2026-12-20)** – Nachricht: „das ist falsch – auf Instagram und TikTok darf man nicht zu krass in die Breite gehen, da sind diese Optionen, man muss
links und rechts Abstand lassen. Oben und unten darf man deutlich näher dran, natürlich nicht auf Anschlag, so wie wenn es ein Mensch im Programm gesetzt
hätte – im Hoch- und im Querformat“
- *Satzspiegel* `TEXT_FRAME` / `text_frame(W, H)` (Rand links/rechts, oben, unten): hoch (< 0,7) 10 %/7,5 %/9 %, fast (4:5, 1:1) 8 %/6,5 %/7,5 %,
  quer (> 1,05) 8,5 %/6,5 %/6,5 %. Vorher genau andersrum: Vollschreiben/Collage (`fill_geo`) seitlich 3,5 %, oben 11 % / unten 21 %.
- Benutzt von `fill_geo` (→ Vollschreiben, Collage), `safe_y` (jetzt in jedem Format, oben/unten knapp; `SAFE_TOP`/`SAFE_BOTTOM` nur noch Altlast)
  und `cap_masks` (Satzbreite `T ≤ x1 − x0` statt 0,94·W – auch Untertitel, die bei langen Zeilen etwas kleiner werden).
- *Vollschreiben:* `ref` ×Spaltenbreite/(0,93·W) (gleich viele Wörter je Zeile wie vorher), `FILL_SIZES` + 0,125, Seitenwahl mit Blocksatz-Lücken-Abzug
  (`gpen`: Lücke > 1,1·S und einzelne Wörter in Zeilen außer der letzten) und Füll-Ziel 0,92 (Gewicht 2,5) → eine volle Seite reicht fast bis an den Satzspiegel.
  `fill_big` nimmt keine Riesen-Größe mehr, bei der eine Blocksatz-Lücke > 1,3·S würde („girl,      I“).
- Gemessen (`v246/frame.py`, Kontaktbögen `v246/sheet_*.png` mit eingezeichnetem Satzspiegel): Vollschreiben 9:16 seitlich 10 %, oben 11 %, unten 12 %;
  `v228/center.py` ±1 px, `v231/jump.py` Plakat/Mix erste Zeile ruhiger (Δ 104 → 47 px).

**v2.47 (2026-12-22)** – Bericht 19:22: „muss funktionieren wie bei Premiere … warum ist da so ein ausgegrauter Bereich? … ich habe irgendwo dran gezogen
und auf einmal …“; Nachricht: „Drehen wie bei Apple, Gradzahl klicken – und das Video soll sich mitdrehen, dass man wieder gerade sieht“
- *Was im Log passierte:* 2× geschnitten, 3,2–16,6 s gelöscht → Rest rückte nach, dahinter das graue `.ext`-Feld („letztes Stück läuft weiter“). Dann
  der gelbe Griff am Ende: `recTrimEnd` änderte die Song-Stelle, und weil die Timeline immer auf volle Breite skalierte, lief der Griff davon → 2,0 s;
  `↺` holte die Länge nicht zurück. Quelle-Streifen, `.ext`, `recTrimEnd`, `recSelB`, `recView` sind weg.
- *Modell:* `RECE` = V1 `{a,b,fx}` – startet mit dem GANZEN Video und ist immer lückenlos (Löschen/Kürzen → Rest rückt nach). `RECV` = V2 `{t,a,b,fx}`,
  frei platziert, liegt über V1 und bleibt an seiner Zeit; Ablegen überschreibt, was dort lag (`recPutV2`). `RECX` = Ablage „Rausgeschnitten“ (reinziehen
  oder antippen = am Spielkopf). `recSel = {ln, i}`. `recOutL` = selbst gekürzte Länge (Griff am Ton-Ende), die Song-Stelle bleibt unberührt.
  `recFlat()` macht daraus die sichtbare Folge `{t0,t1,a,ln,i}` bis zur ersten Lücke bzw. zum Song-Ende – Vorschau, Probe und `/api/mini edl` nehmen genau diese.
- *Kein Auffüllen mehr:* `miniGo` schickt `song.end = start + recTotal()`, der Server muss nichts verlängern/wiederholen. Kürzeres Video = kürzeres Ergebnis,
  steht so in der Timeline. Mit eigenem Ton zusätzlich `aud` = V1-Stücke: V2 legt nur Bild drüber, der Ton läuft weiter.
- *Zeichnen:* alles auf EINEM Canvas (`recTlDraw`, Zeilen in `RY`), fester Maßstab `recPps` + `recX0`; `recViewFix` rührt den Maßstab beim Rand-Ziehen nicht an.
  Zoom: + − 0, Balken `#recSb` (Enden ziehen), ⌘/⌥+Rad, zwei Finger. Rad ohne Taste spult weiter (v2.42). Filmstreifen jetzt `.strip2.jpg` als Kachelbogen
  (12 Spalten, bis 2 Bilder/s, max. 240) → Vorschaubilder im richtigen Seitenverhältnis bei jedem Zoom.
- *Bedienung wie Premiere:* V/C (Auswahl/Klinge), S/⌘K, ⌫, Q/W, ⌘X/C/V, ⌥-Ziehen = Kopie, ↑/↓ = Schnitte, Liste unter ⌨. Spielkopf: Lineal; auf einem Stück
  gewinnt das Stück, wenn der Spielkopf nur durch Antippen dort steht (`recPhClick`). Linken Rand ziehen: die Kante folgt der Maus (`recOff`), die Lücke
  schließt sich beim Loslassen. Einrasten (7 px): Spielkopf, Schnitte, Takt, Textanfänge; ⌘ = frei.
- *Andere Song-Stelle* wirft den Schnitt nicht mehr weg (`recSetup`, nur bei Ton aus dem Video neu).
- *Probe:* zwei `<video>` (`recVid`/`recVid2`) – die nächste Stelle wird vorgeladen und am Schnitt umgeschaltet; nahtlose Schnitte springen gar nicht. Der Ton
  startet erst, wenn das Bild läuft. Gemessen: Abweichung ≤ 0,05 s (am Start vorher bis 0,46 s).
- *Drehen:* `RECC.r` bedeutet dasselbe wie in v2.42 (Server unverändert), aber die Vorschau dreht das Video (`recVidTf`), der Rahmen bleibt gerade.
  `cropKeep()` verkleinert/verschiebt den Rahmen nur so weit, dass alle Ecken im Video liegen; `bw/bh` = Größe ohne Drehung (0° = wie vorher). Gradrad
  `#recDial`: ziehen rastet auf 0,5° (⇧ 0,1°), Strich antippen, − ＋, Zahl antippen = 0°. Griffe `.rot` am Rahmen sind weg. Größe ändern verlor vorher die Neigung.
- *Geprüft:* `v247/ed.js` (22 Prüfungen, 1440×900 und 1180×720), `v247/own.js`, `v247/ren.py` (Bildfolge r = 1,000 je Stück, Ton 0 ms Versatz). Die alten
  `v241/ed.js`/`v242.js` prüfen den entfernten Quelle-Streifen und gelten nicht mehr.

**v2.48 (2026-12-22)** – Bericht 19:57 + 3 Bilder aus dem eigenen Clip: „er erkennt mich immer noch nicht gut genug“, „was nimmst du da für Beispielbilder?“,
„man sieht mich da noch durch“; Leuchten „ziemlich nice“, Wärmebild „perfekt“ → **beide nicht mehr anfassen**; Schattenriss + Doppelbild „trash“
- *Lehre:* Bis v2.47 nur an fremdem Archiv-Material geprüft. Personen-Effekte ab jetzt an den Bildern des Nutzers prüfen (liegen nur im Scratchpad,
  nie ins Repo; `v248/chk2.py`, `all5.py`, `vid.py` mit einem Bewegungsclip daraus).
- *`Matte`:* Robust Video Matting (MobileNetV3, ONNX 15 MB, **GPL-3.0** – wird zur Laufzeit geladen, liegt nicht im Repo) über `onnxruntime` (kommt mit
  faster-whisper), kein PyTorch. Echte Deckkraft je Pixel, Gedächtnis über die Bilder. Zwei Durchgänge (`RVM_LONG` 338 px normal, 506 px aufgehellt – sonst
  verschwand die dunkle Hose vor heller Wand), Maximum, Kurve `(m−0,06)/0,86`. Harter Schnitt (Vorschaubild-Differenz > 0,1) → `reset`, `matte.cut`; erstes Bild 3×.
  Gegen BiRefNet: Standbild IoU 0,937/0,942/0,979 → 0,984/0,981/0,990, in Bewegung 0,942/0,940/0,978 → 0,981/0,974/0,989, Flackern etwa halb.
  Modell nicht ladbar → DeepLab wie vorher (geprüft). Schwach bleibt: helles Hemd zwischen Arm und Körper vor heller Wand.
- *`fx_video`:* Masken der Reihe nach, Malen in Threads, Schreiben in Reihenfolge; ~0,6 s je Bild im Container (4 Kerne).
- *Glitzer* (Schlüssel bleibt `partikel`): Galaxie – zwei wandernde Nebelfelder, Sterne in drei Tiefen (schweben, funkeln ruhig), Sternkreuze, Kante + sanfter Schein.
  Erste Fassungen waren zu deckend (Rauschen) bzw. ohne Leuchten.
- *Nachzieher* (`echo`): sechs Masken im Abstand `FX_EGAP` = 4 Bilder hinter der normalen Person, wachsen etwas (auch im Stehen sichtbar), halbe Auflösung.
  Farbe „szene“ (Standard) = `fx_palette()`: stärkster Farbton der Person → stärkster anderer im Bild, Sättigung 0,3–0,8, läuft weich mit, am Schnitt neu
  („Farben zu off, soll zur Szene passen“). Am Schnitt wird der Verlauf geleert.
- *Strahlen:* Lichtpunkte der Gestalt per wiederholtem Zoom-Weichzeichnen nach außen gezogen, Gestalt fast weiß.
- *Oberfläche:* mit `v248/ctr.js` + `ctr.py` gemessen (Tinte im Knopf gegen Knopf-Mitte): Schrittleiste als Grid genau in der Fenstermitte, `.seg` als Pillen mit
  gleich breiten Feldern, ▶/Raster als SVG, Startseite: Titel auf einer Linie. Kachel „Vollschreiben“ war seit v2.40 leer (Ausschnitt oben, Seite sitzt mittig).
  „ResizeObserver loop …“ ist harmlos und kommt nicht mehr ins Fehler-Log.

**v2.49 (2026-12-22)** – „2 bis 3 Übergänge mehr in die Effekte“, „die Cuts springen“, „Text bleibt hängen und kommt nicht mehr hinterher“, „ich muss
beim Text noch sehr viel einstellen“, „meistens ein Wort zu früh oder zu spät“, App mit frischem Blick durchgehen
- *Schnitte:* Effekt- und Bildwechsel lagen bis 1,9 Bilder auseinander (Schnitt in Sekunden, `fps=30` danach). `mini_frames()` gibt jedem Stück feste
  Bildnummern, nahtlose Stücke liegen auf einem durchgehenden Raster; Ausgabe in der Bildrate der Aufnahme (24/25/29,97/30, 50/60 halbiert). Gemessen ≤ 0,5 Bilder.
- *Übergänge* (`fx.u`: weich/hart/flackern/scan/glitch, altes `h` geht weiter): `fx_plan()` – echter Schnitt → Übergang bleibt im Effekt-Stück; nahtlos geteilt →
  er liegt im normalen Nachbarn, am Schnitt ist der Effekt voll da; gleicher Effekt auf beiden Seiten → keiner. Vorschau: `/api/fxprev` `tr` → WebP.
- *`fx_video`:* `-shortest` verlor das letzte Bild; als Rec. 709 markierte Videos kamen mit verschobenen Farben zurück (Rückweg war 601) – beides behoben.
- *Text-Hänger:* Die Vorschau schickte Wortzeiten ab Ausschnitt-Anfang, der Server rechnet ab Zeilenanfang → ab Zeile 2 kam nur das erste Wort, der Rest am
  Zeilenende. `capWsRel()`. Dazu: Probe lädt Textbilder vorab (`recCapPrefetch`), altes Bild wird ausgeblendet, bei Überlappung gilt die neuere Zeile
  (`capAtT`), `clean_caps` kürzt überlappende Zeilen.
- *Timing neu* (`⏱`, `align_words()`): fertiger Text → `WhisperModel.find_alignment` (Forced Alignment, kein neues Modell), Stücke ≤ 25 s, danach
  `gate_words`/`tidy_words`/`timing_shift`. Von selbst 2,5 s nach dem Tippen, nur geänderte Zeilen, nur wenn das Modell schon geladen ist (`quiet`). `c.m` = von Hand
  geschoben → Anfang/Ende bleiben; `c.k` = bearbeitet aus dem Gedächtnis → bleibt beim automatischen Lauf. Unsicher (p < 0,15, Haufen, > 1,2 s weg) → nichts ändern.
  Test mit künstlicher Stimme: Zeilenanfang Ø 0,33 → 0,13 s. Am echten Rap ungeprüft.
- *Wortzeiten bleiben:* `capReW()` (LCS) beim Umschreiben, Song-Gedächtnis speichert `w`/`m`, „Pro Einblendung“ nimmt den korrigierten Text statt der Erkennung.
- *Wort verschieben:* `capWordMove()` (⌥↑/⌥↓, Pfeile in der Zeile), ⇧-Ziehen in der Zeitleiste = alles ab hier (`d.all`).
- *„Wie ich schreibe“* (`wpc=ich`, Standard, einmalige Umstellung `wpc49`): Ziel = `LEARN.avg`, 24 Zeichen, Flow-Raster (`flowPos()`: Zeilenanfänge liegen je
  Abschnitt an derselben Stelle IM Schlag). Gegen 23 korrigierte Abschnitte: 223 statt 179 von 332 Umbrüchen richtig (F1 51,5 → 57,8), aber auch 216 statt 184 zu viel.
- *Oberfläche:* `[hidden]{display:none!important}` global („Ton aus dem Video“ stand im Reel-Modus), Linien-Icons (`.ic`) statt Emojis in Kopfzeile und Knöpfen,
  Startseite ohne leere Fußzeile, Bild-Einstellungen kompakter, Collage-Kachel im Querformat.
- *Erkennung verstummt:* Wortschatz-Hotwords + Vorlage konnten Whisper 0 Wörter liefern lassen (auch in v2.48; ohne Hilfen 41/41). `transcribe` wiederholt
  jetzt ohne sie, wenn weniger als 0,7 Wörter je Sekunde Stimme herauskommen, und nimmt den Lauf mit mehr Wörtern.

**v2.50 (2026-12-24)** – „würdest du es anders aufbauen … in Bereiche aufteilen … mach einfach, was du denkst, hoher Standard“
- *Aufgeteilt:* 15.519 Zeilen → 45 Python-Bereiche + 26 Dateien für die Oberfläche. Bewusst EIN Namensraum (zusammengesetzt statt importiert): der
  Update-Weg lädt weiter genau eine Datei, und die Aufteilung ist beweisbar verlustfrei (AST: 622 von 622 Bausteinen gleich, `PAGE` zeichengleich).
- *Entscheidung Swift vs. Web:* Web-Technik bleibt. Hier im Container testbar, die Oberfläche bleibt; 1080p mit 1–2 Spuren braucht kein AVFoundation. Swift
  ist Plan B nur für den Bildmotor, falls der Test auf dem Mac ruckelt.
- *Neuer Bildmotor (Kern):* Vorschau und Export sollen aus derselben Rechnung kommen. `mp4_index()` liest das Bilder-Verzeichnis selbst (45 Videos gegen
  ffmpeg: gleich, inkl. B-Bilder, HEVC, Schnittliste), die Seite holt die Bytes per Range und dekodiert mit WebCodecs, WebGL2 rechnet, `VideoEncoder`
  liefert H.264, ffmpeg packt nur noch ein. Braucht kein WebGPU, keinen `AudioEncoder` und keine Bibliothek – sollte ab Safari 16.4 gehen.
- *Test* (Einstellungen → Neuer Bildmotor): Lesen, Rechnen, Abspielen, Springen, Export, Farbprobe; Ergebnis in `config.motor_test`, Log und Bericht.
  Im Container (ohne Grafikchip) alles richtig, Tempo dort nicht aussagekräftig. Farben ±3/255. **Nächster Schritt hängt am Bericht vom Mac.**
- *Falle:* Rohdaten-Wege im Server müssen VOR `b = self.body()` in `do_POST` stehen, sonst wartet er ewig.

**v2.51 (2026-12-24)** – Test vom Mac bestanden („habs gemacht“: M1 Max, 10× schneller als nötig) → Mini-Schnittplatz umgestellt
- *Eine Rechnung für Vorschau, Abspielen und Export:* `mmPlan()` legt für jedes fertige Bild fest, welches Bild der Aufnahme es zeigt (wie `mini_frames`),
  `MiniBuehne.male()` rechnet Rahmen/Neigung/Zoom → Kino → Effekt → Übergang, `texte()` legt den Text drüber. **Effekt-Formeln stehen doppelt** (72_effekte.py und
  81_motor_effekte.js): ein Aussehen immer an beiden Stellen ändern. Nebel (`_fx_wolken`) und Farbtabelle holt sich das Fenster vom Server.
- *Masken* einmal je Aufnahme/Zuschnitt/Format, ohne Zoom (den rechnet der Shader), unter `tmp/motor/m_<key>/<Bildnr>.z`; das Stück am Spielkopf zuerst. Bis sie da sind,
  kommt das Standbild vom Server (`fxPrev`). Text: `t_<key>/` mit denselben PNG-Ebenen wie beim Einbrennen (`text_ebenen()`, `burn_captions` legt sie nur noch auf).
- *Export:* H.264 zweimal in einem Durchgang (ohne/mit Text – so bleibt der Text danach änderbar), eigene Umrechnung nach YUV Rec. 709 begrenzt (`mmFarbWeg()` prüft
  sie einmal je Browser, sonst Canvas/„voll“). `motor_probe()` vergleicht drei Bilder der Datei mit der Vorschau; > 10/255 oder falsche Länge → `build_mini`.
  Jeder Fehler im Fenster → `mmFehler()`, alter Weg. Schalter in den Einstellungen (`localStorage.motorAus`).
- *Abspielen:* Ton gibt die Zeit vor; Bild älter als ¼ s wird nicht mehr gerechnet, damit der Nachschub aufholt.
- *Gemessen alt gegen neu:* 137/137, 90/90 und 111/111 Bilder am selben Zeitpunkt, Ø 1,3–1,6/255, Ton 0 ms (Song und eigener Ton, V2, Neigung, 29,97 fps gedreht).
  Wortwechsel sitzen jetzt aufs Bild (alt ±1). Hier ohne Grafikchip 1–2 s je Effektbild – Tempo nur auf dem Mac beurteilen. Skripte `v251/` im Scratchpad.
- *Fallen:* ffmpeg `vignette` rechnet auf Y samt Schwarz-Sockel; YUV-Ebenen dürfen sich in `VideoFrame` nicht überlappen; die Lippensync-Suche darf den Schnitt nicht
  neu anlegen, während gebaut wird.

**v2.52 (2026-12-24)** – Bericht 24.12. 03:17 („Video + Text“): „die Texte kommen nicht so, wie man sie einstellt … irgendwie so abgehackt alles …
eigentlich sollte das auch besser erkennen“
- *Nachgespielt* (`v252/ablauf.js` + `bilder.py`: seine 17 Zeilen, seine Zeitleisten-Züge): (1) Kante ziehen dehnte alle Wortzeiten der Zeile mit
  (bis +0,24 s neben der Stimme), (2) 12 Bilder ganz ohne Text in 20 s, (3) letztes Wort oft nur 2–5 Bilder zu sehen.
- *`tlWords`:* nur die GEMEINSAME Bewegung beider Kanten schiebt die Wörter, sonst bleiben sie stehen und werden in die Zeile begrenzt.
- *Blitzer:* zwei Ursachen. Lücken ≤ `CAP_SEAM` 0,12 s gehören zur Zeile davor (`clean_caps`, `capEnde`/`capAtT` im Fenster, `CAP_GAP` = 0). Und ffmpeg wertet
  `enable` bei overlay schon fürs NÄCHSTE Bild aus → Sichtbarkeit steckt jetzt im x-Ausdruck (`if(gte(t,a)*lt(t,b),x,-20000)`), nie wieder über `enable`.
  `tpad` hält das letzte Bild; `eof_action=repeat` geht NICHT (verlängert das Video bei Vollschreiben/Collage). Gemessen bei 25/29,97/30/60 fps: 0.
- *Letzte Stufe* steht mindestens 0,2 s (`LAST_MIN` in `cap_reveal_plan`).
- *Pausen:* Forced Alignment trifft Wort-Enden gut (Ø 0,06 s), klebt aber jede Pause vorne ans nächste Wort; `tidy_words` kürzte dann das richtige Ende.
  `onset_fix()` rechnet bei zu langen Wörtern vom Ende zurück (Sprechtempo des Songs, Stimm-Kurve gegen gezogene Wörter), +`ASR_BIAS` 0,09 s. Läuft jetzt nach
  JEDER Erkennung und bei „Timing neu“. Ganze Erkennung an 4 künstlichen Stücken: Ø 0,17–0,31 → 0,04–0,13 s, nach Pausen 0,65–1,28 → 0,07–0,25 s. Echter Rap ungeprüft.
- *`drop_loops()`:* wiederholte Phrase, deren Wörter praktisch gleichzeitig beginnen → raus, Stelle nochmal ohne Vorlage gehört (nur bei höherer Sicherheit übernommen).
- *`timing_shift()`* neu: Wert in `config.tshift2`, zählt auch „Grenze“, lernt nur bei neuer Erkennung aus Korrekturen seit dem letzten Mal (vorher vergaß es sich selbst).
- *„Text ins Video“* (`#navTxt`, `vidFor`): gibt es zur Song-Stelle schon ein Video, setzt der Text-Schritt nur den Text neu (`/api/refinish`) statt alles neu zu bauen.
- `TON-VERSATZ` im Log: was WebKit als Ausgabe-Verzögerung meldet (Verdacht: zu hoch → Vorschau zu früh). Im nächsten Bericht nachsehen.

**v2.53 (2026-12-25)** – Bericht 25.12. 00:39 + 2 Bilder: „selbst wenn ich selber verschiebe … diese Striche machen auch alle keinen Sinn, weil die Wörter da nicht
droppen … hat nach dem Drücken (Timing neu) deutlich besser geklappt, das muss bei allen Modi so gut funktionieren“, „soll als gescheite App angezeigt werden“
- *Ursache:* Zeilen aus dem Song-Gedächtnis hatten alte Wortzeiten, die niemand nachrechnete. Jede Zeile trägt jetzt `a` (1 = Wörter liegen auf der Stimme, 2 = ging nicht
  oder bewusst zurückgenommen, fehlt = offen) und wird gespeichert. `rtOffen()` → `retimeSoon()` rechnet offene Zeilen von selbst (Öffnen, Ziehen, Tippen, Teilen);
  `timingReady()` wartet vor jedem Bauen (Video + Text, Squash, Mini, „Text ins Video“) höchstens 25 s. Ohne Modell auf dem Mac nie ein ungefragter Download (`whisper_da()`).
- *Striche* in der Zeitleiste nur bei `a === 1`. Von Hand gesetzte Zeilen (`m`) behalten Anfang/Ende; passen die Wörter nicht hinein, legt `align_inside()` alle solchen
  Zeilen gesammelt in EINEM Durchgang neu (Whisper rechnet immer volle 30 s – einer je Zeile dauerte über eine Minute), sonst gleichmäßig nach Wortlänge.
- *`onset_fix()`:* „durchgehend Stimme“ heißt nicht mehr „gezogenes Wort“, sondern die Mitte; zählt Musik fast überall als Stimme (> 80 %), sagt die Kurve nichts. An
  11 selbst gesetzten Anfängen aus dem Bericht nachgerechnet: Ø 0,17 → rund 0,1 s. Künstliche Stimme im Fenster: 0,175 → 0,055 s bzw. 0,155 → 0,071 s.
- *`u` je Zeile:* das automatische Speichern darf „von dir bearbeitet“ nicht löschen.
- *App:* macOS nimmt Name und Symbol aus dem Paket, in dem das laufende Programm liegt – das war Python.app. `huelle_bauen()` kopiert das kleine Startprogramm von
  Python nach `Contents/MacOS/Reelation`, signiert es ad hoc (immer gleich → keine neuen Rechte-Fragen je Version) und testet es. Der Starter startet es mit
  `__PYVENV_LAUNCHER__`; Neustarts laufen über `neu_exec()`. Nach dem ersten Update öffnet sich die App einmal neu (`neu_ueber_app()`).
- *Rückfall:* `.huelle_start` wird bei der ersten Anfrage der Oberfläche gelöscht. Kommt sie zweimal nicht, startet die App bis zur nächsten Version wie früher
  (`.huelle_aus`). `REELATION_HUELLE` = Pfad/`aus`/`fehlt`; im Log steht „START v… (App als Reelation)“. **Auf einem echten Mac noch nicht geprüft** – nur mit
  nachgebauten Mac-Teilen (Update, Start, Folge-Update, Absturz, kein Signieren, kein Öffnen).
- *Einstellungen der Oberfläche* liegen bei WebKit je Programm → `fenster_daten()` kopiert sie einmal von „Python“ herüber. Symbol auf Apples Raster (824 von 1024).

**v2.54 (2026-12-25)** – Bericht 25.12. 01:24: „in der Vorschau riesiger Text, das sah richtig cool aus – und jetzt schreibt er einfach den ganzen Bildschirm
voll“, „das sollte bei jeder Schriftart passen, ich verlass mich auf die Vorschau“ + Beispielbild (Magenta-Untertitel)
- *Ursache:* Die Vorschau setzte jede Zeile allein als Seite (riesig), das Video packte bis zu 45 Wörter klein auf eine. Collage hatte denselben Fehler.
- *EIN Seitenplan:* `fill_plan()`/`streu_pages()` rechnen in einer festen Bezugsgröße (`plan_mass`, 1000 breit), Vorschau und Video vergrößern nur. Kein Zufall aus dem
  Video-Seed mehr: gleicher Text = gleiche Seiten. Vollschreiben: eine Zeile je Seite, kurze/schnelle zusammen (≤ `FILL_WORDS` 7), breiteste Zeile füllt den Satzspiegel
  (`fill_satz`). `FILL_SIZES`, `FILL_BIG`, `fill_big`, `fill_top`, `fill_preview`, `streu_preview` sind weg.
- *Vorschau für Seiten-Stile:* das Fenster schickt den ganzen Text (`seiten`) + Zeilenanfang (`at`), `/api/capprev` gibt die echten Stufen + `bis` (so lange steht die Seite).
- *Alle anderen Stile:* Vorschau rechnet in Videogröße (kurze Seite 1080) und verkleinert erst dann – kleiner gerechnet bricht mancher Text anders um (2/3 probiert:
  Digital und Blocksatz wichen ab). Flackern (`offs`), Schweben (`sway`) und Kochen (`loop`) kommen vom Server. `cap_fx` legt Ebenen je Kanal übereinander: doppelt so schnell.
- *Geprüft:* im echten Fenster abgespielt und mit einem MP4 desselben Texts verglichen (`v254/fenster.js` + `gegen.py`, 11 Stile, 5 Formate).
- *Bleibender Unterschied:* Farbe „Auto“ wählt Weiß/Schwarz und den Schatten erst am fertigen Bild; die Vorschau im Text-Schritt kennt das Bild nicht und zeigt Weiß.
- *Kassette* (`filmvhs`, Effekt `tape`): Arimo 660, Magenta #bb20a0, waagrecht ausgelaufene Farbe, dunkler Hof, grünlicher Rand links, wechselnde Unschärfe/Doppelbilder
  entlang der Zeile, Aussetzer-Striche darüber; 6 Bilder à 0,1 s (`CAP_BOIL`). Einziger Untertitel, den auch „Video + Text“ zeigt (`nurMini()`).

**v2.55 (2026-12-25)** – „mehrere Clips reinladen und hin- und herschneiden … das Video aufmachen, sich Stellen raussuchen und dann mit den Stellen arbeiten“
- *Kein zweites Fenster wie in Premiere:* Der geöffnete Clip liegt da, wo sonst die Timeline ist (`recOffen`). Drüberziehen = Stelle (`RECX` mit `p:1`), sie bleibt in der
  Ablage liegen und bekommt ✓, sobald sie im Schnitt ist. Drüberfahren zeigt das Bild, I/O setzt Anfang/Ende, ↵ legt sie in den Schnitt.
- *Matchen nur über den Ton* (Wunsch: „sonst nicht vorschreiben“): `S.runs` = wo der Song im Clip mitläuft. Dann legt `recRein()` die Stelle passend auf V2 (🎯), sonst kommt sie
  dahin, wo du sie hinlegst.
- *Modell:* Stücke und Stellen tragen `q` = Clip-ID (fehlt = erster Clip). Erster Clip gibt Bildrate und Dateinamen. Zuschnitt je Clip, Format gilt für alle (`cropAlle()`). Bei mehreren
  Clips zeigt die Vorschau nur das fertige Bild, den Rahmen gibt es im geöffneten Clip. `/api/mini` `clips:[{id,crop}]`, `edl` vierter Wert = Nummer des Clips.
- *Bild-Nummern im Motor:* `S.nr*1e6 + Bild` (`MG`, `mmNr()`). Mit „Ton aus dem Video“ liegen andere Clips immer auf V2, V1 trägt den Ton.
- *Runden:* Python `round(62,5)` = 62, `Math.round` = 63 → ein Bild daneben zwischen Vorschau und altem Weg; `mini_frames()` rundet jetzt wie das Fenster.
- *Geprüft:* neuer und alter Weg bildgleich (150/150, Ton 0 ms), auch mit eigenem Ton; hoch/quer/gedreht, 24/25/30 fps gemischt.

**v2.56 (2026-12-25)** – „setz mal alles um, auch mit dem Download … Coverr kannst du rauslassen … Sicherheitsnetz brauchen wir auch nicht … die ganze App nochmal anschauen“
- *Einstellung tauschen:* Jede Einstellung ist jetzt eine eigene Datei mit eigenem Zufall (`eigen`), der Effektplan steht als `plan` im Rezept → nur das getauschte Stück wird neu
  gerechnet, der Rest ist bildgleich. Alte Rezepte (ohne `plan`) laufen weiter durch den alten Weg mit gemeinsamem Zufall.
- *Text live:* Zu jedem Video liegt eine Fassung ohne Text (`ohne_…`). Stil/Höhe ändern → Bild ohne Text + dieselben Text-Ebenen wie beim Einbrennen, eingebrannt wird 1,2 s später im
  Hintergrund. Senden wartet darauf (`erFertig`). Im Text-Schritt läuft dieselbe Fassung hinter der Vorschau, kleine Abweichungen gleicht das Abspieltempo aus (kein Springen).
- *Erkennung vorab:* startet 4 s nachdem die Stelle steht, nur wenn das Modell schon da ist; trägt `frueh` und wird von jedem anderen Auftrag sofort verdrängt (`job_wait`).
- *Gesangsspur:* Versatz per Kreuzkorrelation, Stücke außerhalb des Songs zählen als Fehlgriff (sonst gewinnt eine andere Hook), mindestens 60 % müssen passen. Mit VAD-Filter – in langer
  Stille erfindet Whisper sonst minutenlang Text. Künstlicher Test: 8 → 5 von 48 Wörtern falsch.
- *Großes Modell* (`large-v2`): lädt einmal nach, misst an den korrigierten Zeilen, bleibt nur bei ≥ 10 % oder ≥ 3 Wörtern weniger falsch. Wird nur gelöscht, wenn die App es selbst geladen
  hat (`modell_geladen`). Läuft auch ohne neue Korrekturen genau einmal (`modell_versucht`). Der echte Vergleich passiert auf dem Mac.
- *„Normal“ ohne Chaos:* `look_chain` streute auch dort auf 45 % der Einstellungen ≤ 2 s Schwarzweiß, Spiegeln, Negativ, Farbdurchlauf. Neue Videos nur noch bei „Hart“ (`wild` in `stueck_args`).
- *Schwarzweiß:* Korn nur noch in der Helligkeit (war farbig). *Senden/Neues Video* sitzen in der Fußleiste (`navRes()`).
- *Motor:* Bilder werden nach Zeitstempel sortiert; `einzel(i)` lässt den Dekoder beim Spulen 4 s offen.
- *Test-Falle:* Skripte, die `miniGo()` aufrufen, vorher `MM.an=false` setzen – sonst rechnet das Fenster im Container minutenlang den Export.

**v2.57 (2026-12-25)** – Bericht 25.12. 05:10: „Tippen mehr wie selbst getippt, ein bisschen vor und zurück, auch mal verschreiben … bei schnellen Passagen zu
langsam“, „kommt auf meine iPhone-Aufnahme nicht klar“
- *Tippen* (`tipp_plan()`): Stufe `("t", richtige Zeichen, falsche, Strich)`. Die Hand läuft bis 0,15 s vor der Stimme, jedes Wort ist nach höchstens 45 % seiner Dauer fertig;
  schnell gerappt kommen mehrere Buchstaben je Bild. Vertipper (Nachbartaste auf deutscher Tastatur oder Dreher) nur, wenn Luft ist, höchstens einer je Zeile (ab 2,6 s zwei), wird immer
  verbessert. Zufall nur aus dem Text → Vorschau und Video vertippen sich an derselben Stelle (120 Fälle, 0 Abweichungen). Satz bleibt stehen, weil die volle Zeile das Layout bestimmt.
  Gemessen an zwei seiner Songs, schnelle Wörter (< 0,3 s): fertig nach 0,10 → 0,06 s. Vollschreiben/Collage haben eigene Stufen und kennen kein Tippen.
- *iPhone-HDR* (`hdr_lut()`): HLG/PQ → Rec.709 als selbst gerechnete Farbtabelle, auf jedem ffmpeg gleich. Vorher zscale + tonemap mit npl=100 → doppelt zu hell, Farben einzeln
  gestaucht (Fassaden platt, Laub neon). Testfelder: Ø Abweichung 20 → 3 von 255. Erst verkleinern, dann Farben. `HDR_VER` hochzählen = eigene HDR-Clips rechnen sich einmal neu
  (`own_farben()`, Original in Reel-Clips). Mini-Aufnahmen nicht: dort wird das Original nach dem Vorbereiten gelöscht → neu laden. Mit einer echten iPhone-Datei ungeprüft (Dolby Vision).
- *AirDrop:* Er zieht die Videos selbst nach Reel-Clips – ein Knopf dafür war gebaut und ist auf seinen Wunsch wieder raus.

**v2.58 (2026-12-25)** – Nachricht + Bericht 25.12. 05:35: „immer noch so komisch überbelichtet … liegt an der Farbraumumrechnung“, „da habe ich so
rausgezoomt, das hat er gar nicht erkannt und auch nicht reingeschnitten“. Geprüft an seinen drei echten iPhone-Dateien (HEVC 10 Bit, HLG, Dolby Vision 8.4).
- *HDR (`HDR_VER` 3):* v2.57 legte 203 Nits (HLG-Signal 0,75) fast auf Weiß. Das iPhone belichtet Himmel, Wasser und Wände bei 0,8–0,95 → alles ausgebrannt.
  Jetzt bleibt die Helligkeit fast beim HLG-Signal (`HDR_KURVE`), Farben = Mittel aus farbtreu (Himmel allein: lila) und je Kanal (Sonnenlicht allein: grau).
  PQ läuft über dasselbe Signal. Lehre: nachgebaute Testfelder haben das nicht gezeigt, nur echte Clips. Gegen Apples eigene Umrechnung nicht verglichen.
- *Zoom (`zoom_moves()`, `31_messen.py`):* Ein schneller Handy-Zoom sah für `find_shot_cuts()` wie ein harter Schnitt aus, die Stelle wurde gemieden. Jetzt je Bildpaar
  31 Größen per Kreuzkorrelation, ab ×1,57 insgesamt und ≤ 5 s = Zoom; falsche Schnitte dort fallen weg (`ohne_zoom`). Nur Clips ≤ 60 s.
- *`pin_zoom()`* am Ende von `plan_best`: Einstellungen des Clips so legen, dass der Zoom ganz läuft (`zoom`, `pin0`; kein Ranschnitt, keine Rampe, nie rückwärts, Hook-Kamera
  „still“). Je 80 Pläne mit 2 oder 3 seiner Clips: immer mindestens ein ganzer Zoom, keine doppelte Stelle. Mit nur einem kurzen Clip klappt es nicht immer.

**v2.59 (2026-12-25)** – Bericht 25.12. 06:48 (v2.58 lief, Farben bestätigt, aber der gefilmte Zoom fehlte im neu gemischten Video)
- *Neu mischen / neuer Schnitt:* `relook()` nahm die Messwerte aus dem Rezept, Zooms suchte nur `build()`. Fehlt `zooms` an einem Clip, misst `zoom_messen()` nach (streicht auch die
  falschen harten Schnitte) und schreibt es ins Rezept. Neuer Look rechnet weiter bildgleich, sucht also nichts.
- *`_zoom_einzeln()`:* `_zoom_legen` legt die Einstellungen eines Clips immer vorwärts durch die Zeit; bei knappem Material ging das oft nicht. Jetzt wird dann nur EINE verschoben
  (keine doppelte Stelle, kein Sprung). Nachgebauter Fall (9-s-Clip, rund 5000 Pläne je Lauf): Zoom ganz im Video 76 → 99 %.
- *Erkennung:* „Text erkennen“ verwarf die von selbst gestartete (`frueh`) kurz vor Schluss (11 s doppelt). `/api/transcribe` übernimmt sie, wenn Stelle, Sprache, Qualität und Songtext gleich sind.
- *`farben_warten()`:* Bauen und Neu-Rendern warten, bis die eigenen HDR-Clips dieses Videos neu gerechnet sind (höchstens 4 min).

**v2.60 (2026-12-25)** – „ein Knopf, der mich auf diesen Link schickt und nur das Keyword austauscht … der Weg, den ich jedes Mal gehe“
- *„Pexels ↗“* neben „Suchen“ (`#pexGo` → `/api/pexels_web`): `pexels_urls()` baut `pexels.com/search/videos/<Begriff>/?min_duration=15`, je Begriff (Komma) ein Tab, höchstens 8.
  Der Server öffnet per `open_in_browser()` (macOS `open`), nicht das Fenster; er nimmt nur Begriffe an, nie eine fertige Adresse.

**v2.61 (2026-12-25)** – Bericht 25.12. 19:48 (aus v2.59): Selbst-Test lief mitten in der Textarbeit und bremste „Timing neu“; „Zooms“ in Hai-Clips von Pixabay
- *Selbst-Test nur in Pausen:* `tune_frei()` = kein Job läuft und seit `TUNE_RUHE` 120 s keine Bedienung (`BEDIENT`, gesetzt in `record_event`; das Fenster meldet Tippen, Ziehen
  und Scrollen als `akt` mit). Jede fertige Messung liegt in `~/ReelGenerator/tune_teil.json` (`tune_messen()`), nach einer Pause fehlt nur der Rest, ohne 6-h-Sperre. Geänderte
  Zeilen → nur dieser Ausschnitt neu; neue Version oder älter als 7 Tage → von vorn. Eine schon laufende Einzelmessung wird noch zu Ende gerechnet.
- *Zoom-Suche* nur bei `own_…`-Clips (`zoom_messen()`); beim Neu mischen fallen gemerkte „Zooms“ in Stock-Clips weg.
- *Vom Mac bestätigt:* sein gefilmter Zoom kam ganz ins Video (👍), Schnitte liegen auf dem Takt, auch wenn das Raster im Log nur 54 % Treffer meldet („Keine Farben“, 115 BPM) →
  an der Takt-Erkennung deswegen nichts ändern.

**v2.62 (2026-12-25)** – „ein bisschen Leben in der App … das Logo soll sich immer wieder aufladen und so durchziehen, in einem Rhythmus, den du gar nicht checkst … schön sanft“
- *Logo* (`90_leben.js`, `70_leben.css`): Verlauf `.lgT` steht fest, darüber drei Kopien (`lgS` Schein, `lgH` Hof, `lgG` Glanz) als GESCHWISTER – in einem Element mit
  `background-clip:text` darf sich keine Deckkraft bewegen (WebKit-Bug 279245). `logoLos('voll'|'atem'|'fertig')`; Abstand `lgPause()` 14–90 s, exponentiell gewürfelt (Mitte ~29 s),
  jedes fünfte Mal nur ein Aufglimmen. Dazwischen läuft nichts. Wartet beim Tippen, Ziehen, Anhören, Bauen (`lgStoert()`).
- *Beim Bauen* folgt der Schein dem Balken (`logoStand()`, MutationObserver auf `#barI`), fertig/gesendet → `logoFertig()`. Jeder Weg aus einem Job ruft `lbJobEnde()`.
- *Rest:* alles hängt an `html.lb` (fehlt bei Schalter „Animationen“ aus und macOS „Bewegung reduzieren“). Bild- und Text-Schritt blenden nur ein (kein `transform`), weil dort beim
  Öffnen gemessen wird. Knöpfe nutzen `scale`, nicht `transform`.
- *Geprüft* in WebKitGTK (Offscreen-Fenster mit angehaltenen Animationen) und Chromium, echter Bau mit zwei Clips. Auf dem Mac noch nicht gesehen.
- *Film-LUT:* beim allerersten Rendern schrieben mehrere Schnitte dieselbe `.part`-Datei → „No such file“; jetzt je Schnitt eine eigene.

**v2.63 (2026-12-25)** – „voll oft ist die App nicht Vollbild … ich muss immer doppelklicken“
- *`fenster_voll()`:* Das Fenster geht gleich in der Größe `NSScreen.visibleFrame` auf (zwischen Menüleiste und Dock, wie der Doppelklick auf die Titelleiste), kein eigener
  Space. Bewusst nicht `maximized=True`: pywebview nimmt den ganzen Bildschirm und schiebt das Fenster unter das Dock. Maße stehen als „Fenster: …“ im Log.

**v2.64 (2026-12-25)** – Screenshot aus dem Text-Schritt (Kopierer, 5:4, „KANNST / GAR NICHT / GLAUBEN ABER“): „das sieht nicht so gut aus, das passiert sicher auch bei anderen sachen“
- *Mitte* („der Text ist nicht in der Mitte, der ist voll unten“ – sein Hauptpunkt): v2.30/31 verankerte die ERSTE Zeile bei 47 %, weitere Zeilen wuchsen nach unten. Jetzt steht die
  Mitte des ganzen Blocks auf 50 % (`meta["mid"]`; Gotik, Sticker, Mix nach der Tinte). Innerhalb einer Einblendung springt nichts, weil alle Stufen den vollen Satz als Rahmen haben;
  zwischen ein- und zweizeiligen Texten wandert die erste Zeile um eine halbe Zeile. Untertitel stehen weiter unten fest. Galt in Vorschau und Video.
- *Screenshot* war von Hand ausgeschnitten (Inhalt beginnt bei 64 px, Fußleiste sitzt exakt) – das Fenster selbst war richtig.
- *Umbruch:* `CAP_LUFT` 1,25 – eine Zeile darf bis zu so viel breiter werden als die Satzbreite (nie über den Satzspiegel), wenn das eine ganze Zeile spart. Schriftgröße
  bleibt. Gilt nicht für Untertitel, Plakat, Mix, Vollschreiben, Collage. Hochformat-Kopierer bleibt oft dreizeilig (passt nicht in den Satzspiegel).
- *Oberfläche:* `.wrap` bis 1840 px (vorher 1440). `select` ohne eigenes WebKit-Aussehen, weil es dort die Höhe ignoriert (22 statt 42 px); in Chromium sah man das nie.

**v2.65 (2026-12-25)** – „nicht kopiert, sondern reingezogen … durch AirDrop in Downloads“, „3 da drin, aber er zeigt nur 2 an“
- *Verschieben:* Die Seite kennt keine Pfade. pywebview merkt sie sich beim Loslassen (`_dnd_state`, nur wenn `num_listeners` > 0 → `gezogen_an()`); das Fenster schickt Name + Größe an
  `/api/own_ziehen`, `own_ziehen()` nimmt nur Dateien, die wirklich gezogen wurden. Kein Pfad, anderes Laufwerk, kein Zugriff → Upload wie früher (Kopie). Nicht lesbar → zurück an
  den alten Ort. Schon in der Sammlung → das zweite Exemplar bleibt liegen. Knopf „+ Eigene Videos“ und das Mini kopieren weiter.
- *2 statt 3:* `ownAdd()` zeichnete erst nach der letzten Datei, setzte `ownSig` aber sofort → solange die nächste Datei hing, sah auch „Neu laden“ keinen Unterschied. Jetzt nach
  jeder Datei, und `ownLoad()` vergleicht auch die gezeichnete Reihe. Abgelehnte Dateien stehen am Ende in der Meldung (vorher überschrieben) und im Log.
- *Geprüft* mit nachgebautem pywebview-Speicher und Chromium; auf dem Mac noch nicht.

**v2.66 (2026-12-25)** – Bericht 25.12. 22:05 (lief mit v2.64): „als ich den Text geändert habe und auf Kopierer und so, dann ging irgendwie gar nichts mehr“
- *Im Log:* Kopierer + Tippen = 174 Bilder, 22 s je Lauf (Bauen, „Text ins Video“ und Einbrennen rechneten alles jeweils neu). Solange lief das alte Video weiter, unten stand
  nur klein „Setzt den Text …“, der Knopf war gesperrt. Er baute nach wenigen Sekunden neu, beides lief gleichzeitig. Einen Absturz zeigt der Bericht nicht.
- *Schneller, bildgleich:* `_cap_bild()` merkt sich fertige Zeilen-Bilder (`_CAPBILD`, 160 MB, ohne Platz im Video – Höhe verschieben rechnet nichts neu), `nebenher()` rechnet
  nebeneinander, `_korn()` das Kopierer-Rauschen nur einmal je Zeile. `text_ebenen()` in drei Runden: messen, Farbe wählen (der Reihe nach!), rechnen. Im Container 13,9 → 6,0 s,
  eine geänderte Zeile 1,9 s. `cap_image()` gibt jetzt PNG-Bytes + Kasten zurück.
- *Stand und Ablösen:* `TEXT_STAND` + `/api/textstand` → Prozent im Bild (`erWart()`). Neuer Text oder neues Video zählt `nr` hoch, der alte Lauf hört mit `TextAbbruch` auf.
- *Senden* während des Setzens schickte das alte Video: `me.schmutz` steht jetzt vor dem Rechnen. `jobNein()` für abgelehnte Aufträge, `goStep('result')` zeigt nach einem Abbruch
  das letzte Video (vorher blieb „Wird gebaut …“ stehen und „Text ins Video“ tat nichts).

**v2.67 (2026-12-25)** – Beispielbild („the time will pass no matter how you spend it“, Hellgelb über Paris): „ich habe nochmal einen Textstil“
- *Untereinander* (`look: turm`, Profil mit `solo`): `solo_lines()` setzt jedes Wort in eine eigene Zeile, `solo_satz()` hält die Schriftgröße fest. Erst wenn die Säule nicht ins
  Bild passt, wird sie kleiner (bis 72 %), danach rücken die kürzesten Nachbarn zusammen (Querformat ab etwa 13 Wörtern). Die 40-%-Höhengrenze der anderen Stile gilt nicht.
- Schrift ist TikTok Sans (OFL, Google Fonts), dieselbe wie im Beispiel; Größe, Zeilenabstand und Farbe (#fdf7b8) am Bild abgemessen. Effekt `flach`: Schatten nur aus dem Auto-Kontrast.
- `pair` ist an, damit eine Säule ein ganzer Satz wird; ohne „Wort“ kommt bei `r2` die zweite Zeile als Wortgruppe (`("w", n)` statt `("l", 1)`).

**v2.68 (2026-12-25)** – „4. Kapitel … Ableton und FL Studio … 4, 5 coole Ansichten … Text an- und ausschaltbar … die einzelnen Töne, alles hat so schön vibriert“
- *Quelle ist das Projekt, nicht der Ton:* `.als` = gzip-XML, `.flp` = eigener Leser. Noten, Schlagzeug, Spuren und Anordnung kommen exakt aus der Datei. Die Lage zum fertigen Song wird aus
  dem Ton gerechnet (seine vier Songs: alle richtig, ≤ 4 ms); ein falsches Projekt meldet „nicht sicher“. Verschieben von Hand geht um Takt, Schlag, 10 ms.
- *Eine Funktion malt alles:* `stMale(c, W, H, t, D, O)` hängt nur an der Zeit `t` → Vorschau, Kachelbilder und Export sind dasselbe Bild. Nichts darf sich Zustand von Bild zu Bild merken.
- *Neue Ansicht:* überholt, siehe v2.69.
- *Text ist Teil des Bilds* (nicht nachträglich änderbar): Beim Ergebnis sind Text-Stile und Finish deshalb ausgeblendet (`#post.tech`), geändert wird im Schritt „Stil“.
- *Export:* 60 Bilder/s über den Bildmotor, Ton aus der Song-Stelle (gemessen 0 ms Versatz). Ohne Projekt siehe v2.69.
- *Vorbilder* des Nutzers sind fremde Arbeiten: nur Anregung, keine fremden Namen, Logos oder Bilder übernehmen. Seine Projekte und Songs nie ins Repo.

**v2.69 (2026-12-25)** – „du hast die Stile jetzt 1:1 nachgebaut … das waren Inspirationen … forme daraus ein paar Stile … 4, 5 Stück … sinnvoll farblich umstellen“
- *Regel statt Motiv:* Jeder Stil in `ST_STIL` legt fest, was ein Ton, ein Schlag und ein Wort im Bild TUN. Partitur (Umrisse füllen sich am Strich), Module (Kachel dreht sich je
  Anschlag um 90°, alle vier Takte neu gelegt), Streifen (Reihe = Tonhöhe, schwillt an, Text öffnet einen Spalt), Schrift (Buchstabe = Tonhöhe, wird breit und fett), Glas
  (Licht hinter Rillen, kommende Wörter stehen hinter dem Glas). Quellen: `docs/RECHERCHE.md`. Die 16 alten Ansichten sind weg und sollen nicht zurückkommen.
- *Farben:* fünf Farben je Palette in fester Rolle (Grund, Schlagzeug, Bass, Akkorde, Melodie); `dreh` rückt alle weiter. Schriftfarbe rechnet `stSchriftF()` aus dem Kontrast. Neue Palette:
  alle fünf müssen paarweise nebeneinander gehen, auch jede als Grund. Je Stil gemerkt (`TV.je`), nicht global.
- *Ohne Projekt:* `stHoeren()` holt Schläge (Anstieg je Tonbereich) und die stärksten Tonhöhen aus dem Ton, dann laufen dieselben fünf Stile.
- *Safari:* `ctx.filter` gibt es dort nicht → das Licht im Glas sind Verläufe auf einer kleinen Leinwand. Schriftbreite über `ctx.font` (`extra-condensed` … `expanded`), Rest per `scale`;
  kennt der Browser die Breiten nicht, stimmt die Aufteilung trotzdem, weil gemessen wird.

**v2.70 (2026-12-25)** – zwei weitere Beispiele „für die midi section“ (Punktwolke mit Linien-Boden, Auto zerfällt in Blöcke)
- *Raum* (`83_studio_raum.js`): Boden = ein Punktkamm je Sechzehntel, rollt vom Horizont heran (`n0 − k` = feste Nummer des Kamms, sonst flimmern die Punkte). Mitte = Staubkugel, jeder Ton
  hat seine Stelle darauf. Alles 2D-Leinwand, Punkte nach Farbe gebündelt (`pkt`/`leer`), Farben auf Zehntel gerundet, damit es wenige Farbwechsel sind.
- *Clip:* `/api/studio/clip` liefert Adresse + Bilder-Verzeichnis eines eigenen Clips, `tvClipBild(t)` stellt das Bild hin (`tvClipB`, dazu 48×32 Farben), `wand()` malt es als Blöcke. Vorschau:
  immer nur eine Anfrage, danach das neueste Bild (`tvClipNach`). Export: jedes Bild wird abgewartet. Der Clip läuft in Schleife ab Ausschnitt-Anfang.

**v2.71 (2026-12-25)** – „check das GitHub ab (supermosh) … ich will das unbedingt, wo auch immer wir das einbauen können“
- *Lizenz:* supermosh ist GPL-3.0 → kein Code übernommen, nur die Idee. Eigener Weg über ffmpeg, kein nachgemachter Filter.
- *Technik:* Szene als MPEG-4 ohne B-Bilder kodieren, Strom an den Bild-Anfängen (`00 00 01 B6`) zerlegen. Vollbild weglassen = „schmelzen“ (die neue Bewegung schiebt das alte
  Bild), Bewegungsbilder wiederholen = „ziehen“. Bildzahl bleibt exakt, der Song verschiebt sich nie. Gerechnet mit 544 px kurzer Seite, damit die Blöcke groß genug sind.
  Ruhige Szenen bekommen vorher eine kleine Fahrt, sonst passiert nichts. Lange Ketten enden als Farbbrei → „immer“ setzt nach einigen Szenen neu an.
- *Video + Text, Squash:* Wahl im Ergebnis (`o.mosh` im Rezept), rechnet in `render_variant()` nach den Schnitten, vor Song und Text. Text bleibt scharf und danach änderbar.
  An Datamosh-Stellen fallen die Kamera-Übergänge weg, `trans` bleibt im Rezept → „Aus“ ist wieder bildgleich zu vorher.
- *Mini:* Effekt `mosh` je Stück, `c` = beides/schmelzen/ziehen. Der Server rechnet das Stück als kleine MP4, das Fenster liest sie wie einen eigenen Clip (Nummer ab 1000), deshalb
  gleiche Bilder in Vorschau und Export. Nahtlos geteiltes Stück → immer „ziehen“. Voreinstellung „beides“, weil Schmelzen bei einer Aufnahme am Stück kaum auffällt.
- *Geprüft* im Container: 1 und 3 Clips, 4:5, Squash, Mini mit Song und mit eigenem Ton (25 fps), Tauschen, Neu mischen, Look- und Textwechsel. Auf dem Mac noch nicht gesehen.

**v2.72 (2026-12-25)** – „noch ziemlich trashig … super KI-generiert … hat nix mit renommiertem Design zu tun“, „das mit den Wellen und das mit dem Text fand ich von der Idee gut“
- *Was die Vorbilder besser machen:* echte Messwerte in feinen Linien, Papier oder Dunkel statt bunter Flächen, EINE Akzentfarbe nur für das, was klingt, kleine Schrift neben viel
  Leere, Körnung, Tiefe durch Licht. Große bunte Formen, fette Schrift über allem und mehrere kräftige Farben zugleich wirken „generiert“ und kommen nicht zurück.
- *Messblatt:* jede Tonhöhe ist eine Saite, die über die ganze Breite schwingt. Tonnetz: waagrecht Quinten, Reihe darunter +4/−3, Grundton in der Mitte (`stGrundton`).
- *Wellen:* `stWelle(D, z)` = Höhen einer Zeile, gemerkt; gemalt von vorn nach hinten mit „höchster Punkt je Spalte“, was dahinter liegt, fällt weg. Seitenlicht aus der Steigung.
  Mit Clip geben die Bildzeilen Farbe und Höhe (`bild.zp`).
- *Schrift:* Reihen klappen per Feder auf, Töne ziehen Buchstaben breit; ohne Text laufen Name und Titel im Takt. *Rauch:* Zeiger im Intervall-Verhältnis (`ST_IV`), 60 Scheiben je Sekunde.
  *Sand:* Chladni-Figuren, Körner laufen je Bild neu in sieben Schritten zur Knotenlinie, deshalb kein Gedächtnis nötig.
- *`StStaub`:* Punkte werden als Dichte gesammelt und erst am Ende gefärbt. Gewichte immer × `u²` (Linien × `u`), sonst ist die kleine Vorschau dichter als das Video.
- *Zeit je Bild* im Container (1080×1920, ohne Grafikchip): 3 bis 60 ms, ein Video von 10 s in 20 bis 60 s. Der Nutzer hat erlaubt, Material und Code aus seinen Beispielen zu nutzen;
  hier ist nichts davon übernommen.

**v2.73 (2026-12-25)** – neun Bilder + Aufnahme: „als Ideen nehmen, um es weiter zu spinnen“, danach ein roter Raum aus Zeichen; über das Tech-Video: „trashig … super KI generiert“
- *Vier Effekte, jeder hört auf den Clip:* Riss (nur die ruhigste große Fläche bricht auf, springt auf jeden halben Schlag um), Lichtpunkte (Licht und Kanten ziehen Punkte an),
  Zeichen (Strichrichtung = Form im Bild, höchstens ein Fünftel aus den Songwörtern, Lichtring je Takt), Gravur (Person, nur Mini).
- *Nur EINE Rechnung* (Python), anders als bei den Personen-Effekten: Der Mini-Schnittplatz bekommt jedes Stück wie Datamosh als kleine MP4 (`FXS`). Bis sie da ist, zeigt er ein
  Standbild vom Server. Übergänge (weich/flackern …) gibt es für diese Effekte nicht, sie sitzen hart auf dem Schnitt.
- *Rezept:* `o.mosh` = wann (drop/oft/voll), `o.wirk` = {a: Effekt, c: Farbe}; fehlt `wirk`, gilt Datamosh. Kamera-Übergänge bleiben bei den neuen Effekten.
- *Gemessen* im Container (4 Kerne, 1080×1350, je Bild): Zeichen 0,08 s, Riss 0,15 s, Lichtpunkte 0,23 s, Gravur 0,45 s. Bild neben Bild geprüft: Anfang und Ende sitzen aufs Bild.
- *Lehre:* Regenbogenfarben und Schachbrett-Störung sahen sofort billig aus. Zwei Farbrampen und Rauschen in Vorhang-Form trugen.

**v2.74 (2026-12-26)** – „das gleiche Video in sich selbst, das ist dämlich … sah bei weitem nicht so cool aus wie das, was er selber gemacht hatte“
- *Regel vom Nutzer:* Was er als Vorlage schickt (hier Nino Filiu/supermosh), hat er selbst geprüft und darf 1:1 benutzt werden, auch der Code. Keine Lizenz-Diskussion mehr mit ihm.
- *H.264 statt MPEG-4* (wie supermosh): Blöcke bis 4×4, weiche Kanten, neue Flächen als eigene Blöcke → das neue Motiv wird aus dem alten Bild gemalt statt in 16er-Klötzen zu
  zerbröseln. x264 mit `ref=1`, ohne B-Bilder und `weightp=0`, damit jedes Bild nur auf dem davor aufbaut. `_mosh_nummer()` schreibt `frame_num` in jedem Paket fortlaufend neu, sonst
  meint der Dekoder, Bilder fehlten. Vor jeder Szene steht ihre PPS (Grundqualität kann abweichen), die SPS nur einmal.
- *Wo:* nur Schnitte zu einem ANDEREN Clip (`path`), nicht aus fast schwarzen Bildern, Ende auf einem Schnitt (vorher mitten in der Einstellung). Ein Clip allein: weiter nur „ziehen“.
- *Ruhige Szenen* (Regung < `MOSH_STILL`): Kamera schwankt hin und her und wird leicht weichgezeichnet. Ohne Schwanken passiert nichts, ohne Weichzeichnen sammelt sich Körnung im alten Bild.
- *Lehre:* Beispiele immer mit verschiedenen, bewegten Clips (Menschen!) prüfen und neben das Vorbild legen. Die ruhigen Landschaften in v2.71 zeigten nicht, wie grob es war.

**v2.75 (2026-12-26)** – drei weitere Ideen von Nino Filiu (Brechung, MotionCam, Dreiton) als Bild-Effekte
- *Brechung:* der Clip davor (`glas`, 3 s, klein) verschiebt jeden Bildpunkt fünfmal hintereinander, in 14 Stufen gerundet = Splitter. Vom Glas zählen nur die Formen, die Grundhelligkeit wird
  abgezogen. Ohne zweiten Clip nimmt sie eine entfernte Stelle desselben Videos. Im Mini ist das Glas der erste andere Clip (`t.glas` in `mmMoshTeile`). Eine glatte Fassung sah aus wie ein Fehler → raus.
- *Bewegung:* Unterschied zum Bild davor, Spur klingt ab (×0,86). Schwelle = 3,2 × Median der Unterschiede, sonst funkelt das Korn von „Digicam“ als Bewegung. Ganz ruhige Clips werden fast schwarz.
- *Dreiton:* Helligkeit je Szene auf Schwarz/Farbe/Weiß verteilt. Zeit je Bild (1080×1350, Container): 0,23 / 0,1 / 0,03 s. Auf dem Mac noch nicht gesehen.

**v2.76 (2026-12-26)** – vier Bilder von Zeichen-Videos mit Code darunter: „nochmal was fürn coding stil“
- *Eigene Szene statt Nachbau:* Leuchtturm am Meer (`stLeuchtturm()`), in Metern gerechnet (Kamera 4,4 m, Turm bei z = 14). Tiefer als 4 m wird die See ein Durcheinander, von oben liest man
  Ringe und Insel. Lichtkegel = Abstand Sehstrahl zu Strahl in 3D, trifft auf jeder zweiten Eins die Kamera.
- *`StZellen`:* je Zelle (8 × 14 px) Helligkeit, Farbe, Zeichen; gemalt aus vorgerenderten Zeichen direkt in Pixel, immer in 1080er-Größe und dann verkleinert → Vorschau = Video.
  Das weiche Licht dahinter ist dasselbe Raster, groß gezogen.
- *Der Code stimmt:* `ST_CODE`/`ST_CODE_C` beschreiben, was wirklich gerechnet wird, mit denselben Zahlen. Wer Wellen, Ringe oder Schwellen ändert, ändert die Zeile mit. Der Buchstabe vorn
  (k, s, h, b, n) sagt, welcher Auslöser sie aufleuchten lässt.
- *Zeit je Bild* im Container 18 bis 35 ms. Clip-Auswahl gilt für Wellen und Code (`tvClipFuer()`).
- *Schriftnamen:* Tech-Video lädt seine Schriften als `rgt-…`. Der Vorsatz `rg-` gehört `55_einstellungen.js` (alle `FONTS`); gleiche Namen haben sich bis v2.75 gegenseitig ersetzt.

**v2.77 (2026-12-26)** – „darf nicht aus dieser Instagram- und TikTok-Begrenzung … außer bei diesem Coding … goldener Schnitt. Weniger ist mehr. Wirklich clean … unter einer Sekunde“
- *Feld `m.Z`:* gilt für das ganze Motiv, nicht nur für Text. Hochkant ein goldenes Rechteck (75 % breit, oben 12 %, unten 20 % frei). Offizielle Maße gibt es nur für Anzeigen; die Werte liegen
  über den üblichen Angaben für normale Beiträge (TikTok 130/320/140 px, Reels 108/320/120 px). „Code“ füllt das Bild, sein Kopf beginnt bei `m.Z.y`.
- *`teile()`:* Motiv großer, Songtext kleiner Teil; hochkant ist das Motiv dadurch ein Quadrat. `schild()` = Songtext + Name und Titel klein unten. Keine Messwerte, Tonnamen, Raster oder Rahmen.
- *Prüffrage je Stil:* Versteht man das Bild in einer Sekunde? Deshalb sind Messblatt (vier Diagramme) und Rauch (Knäuel) weg.
- *Schrift:* Reihe k hat die Höhe H·0,382·0,618^k, zusammen genau H; die neueste steht immer auf derselben Grundlinie. *Sand:* nur gerade Schwingungszahlen → jede Mischung bleibt gespiegelt.
  *Ringe:* Radius = Alter, Bögen je Intervall aus `ST_IV`.

**v2.78 (2026-12-26)** – Bericht 26.12. 05:07: „eig auch cooler Effekt, aber natürlich defekt“ (Tech-Video, Stil Schrift, 5:4)
- *Ursache an seiner Datei bewiesen:* `readPixels` liefert Zeilen mit Füllbytes (1352 statt 1350), Safari überliest `layout` beim `VideoFrame` → jede Zeile 2 px versetzt, Farbebenen verrutscht.
  Trifft jede Breite, die nicht durch 8 geht (5:4, freies Mini-Format). Chromium beachtet `layout`, deshalb fiel es im Container nie auf. `mmDicht()` packt jetzt dicht, nie wieder `layout` benutzen.
- *Farbprobe* (`mmFarbWeg`/`motor_farbe`) lief mit 320 px und konnte es nicht sehen; jetzt 326 px mit Füllbytes. Schlägt sie fehl, geht der Export über die Leinwand.
- Mini hatte denselben Fehler, `motor_probe()` fängt so etwas ab (alter, langsamer Weg; im Bericht kein Mini-Lauf zu sehen). Das Tech-Video hat keine solche Prüfung.
- Neue Exporte immer auch in 5:4 testen, mit einem `VideoFrame`, der `layout` wegwirft.

**v2.79 (2026-12-26)** – „der Name steht viel zu weit drunten … alles noch sehr, sehr lieblos … der Text ist auch immer an der gleichen Stelle“
- *Regel:* Kein gemeinsames Textfeld mehr (`teile()`/`schild()` sind weg). Jeder Stil setzt den Songtext selbst, und er muss mit dem Motiv etwas tun. Name und Titel stehen oben (`marke()`), nie unten.
- *Saiten:* eine Saite je Halbton; `ruhe(Y, X)` biegt sie um die Zeile herum. Faktor ≤ 0,47 des Abstands zum Rand, sonst überholen sich die Saiten. *Wellen:* erst Sonne und Wörter, dann die Fläche unter
  der höchsten Kammlinie (`ho`) mit dem Grund füllen, dann die Linien. *Schrift:* `z.i % 3` wählt den Satz. *Ringe:* Strichdicke nach Lichtrichtung, Loch in der Mitte öffnet sich mit `offen()`.
  *Sand:* 40 % der Körner haben ein Ziel in den Buchstaben (`stSB`, je Zeile einmal gerechnet); Muster läuft gespiegelt über das ganze Feld.
- *`zeile()`* endet spätestens, wenn die nächste beginnt, sonst wird das Ausblenden abgeschnitten und das Bild springt. `satz()` gleicht die Zeilenlängen aus. `gruppe()` = kurze schnelle Wörter zusammen.
- Zwei Schriften: Geist/Archivo gerade, Instrument Serif kursiv (`rgt-serif`, nur ein Schnitt).

**v2.80 (2026-12-26)** – sein Bild mit leuchtenden Farbwolken, feinen Kreisen und einer Linie auf Weiß („einen Blick wert“)
- *Wolken* (`83_studio_wolken.js`): Farben mischen sich mit `multiply` (hell) bzw. `screen` (dunkel). Radius ist auf den Abstand zum Feldrand begrenzt, sonst entstehen harte Kanten; nie mit `clip` lösen.
  `voll` macht die Wolken blasser, wenn viele zugleich stehen, sonst wird alles schwarz. `stTonF()` dreht den Farbton je Ton. `saum()` = dieselbe Form dreimal versetzt, wie der Farbsaum einer Linse.
- *Prüfung:* `studio_pruefen()` vergleicht drei Bilder und die Länge der Datei mit der Leinwand (`tvKlein`), Grenze 14/255 (üblich 2–3). Darüber rechnet der Export einmal über die Leinwand (`voll`) neu,
  danach Fehlermeldung statt kaputtem Video. `tech_vorschau` schreibt Bilder je Sekunde und Ton gegen Uhr ins Log.
- *In WebKit testen:* `apt install gir1.2-webkit2-4.1 xvfb`, dann mit `/usr/bin/python3.12` und `Gtk.OffscreenWindow` die App laden (kein H.264-Export dort, Vorschau geht).
- „Sand“ entfernt (sein Wort: „Labyrinth“).

**v2.81 (2026-12-26)** – „in deinem Beispielvideo sieht's kaputt aus … da hakt es so ab … gar nicht alles auf der Stelle, wo es sein soll“
- *Ursache:* Saiten schwangen mit 9 Hz (ein Sprung über den ganzen Ausschlag in 3 Bildern), die Linien in „Wellen“ wanderten 0,7 Linienabstände je Bild (Wagenrad-Effekt). Auf Standbildern sah
  man davon nichts. Der Ton-Balken lag gerade, während seine Saite daneben schwang.
- *Regel:* Nichts schwingt schneller als rund 3 Hz, wiederkehrende Linien wandern höchstens ein Drittel ihres Abstands je Bild bei 30 Bildern/s. Schwingungen beginnen bei null (sin, nicht cos).
- *Prüfen in Bewegung:* Unterschied zum übernächsten Bild geteilt durch den zum nächsten: nahe 2 = ruhig, nahe 1 = Flimmern (Saiten 1,24 → 1,63, Wellen 1,15 → 1,5). Dazu eine Bildspalte über die Zeit
  ansehen. Beispielvideos immer mit `+faststart` und mäßiger Datenrate verschicken.

**v2.82 (2026-12-26)** – zwei Bilder (Saiten, Ringe): „so abgehackt hört alles mittendrinne auf“
- *Regel, ersetzt die aus v2.77:* Das sichere Feld `m.Z` gilt für alles, was man lesen muss (Name, Text, Anschlag der Töne). Das Motiv selbst endet nie an dieser unsichtbaren Kante: Es läuft bis über
  den Bildrand oder wird weich blasser. Ein Rechteck mitten im leeren Bild sieht abgeschnitten aus.
- *Saiten:* gerechnet über die ganze Breite, leere Saiten darüber und darunter; Töne als Tropfen (vorn dick, hinten null). *Wellen:* Feld von Rand zu Rand und unten hinaus. *Ringe:* laufen bis 2,15 Radien weiter
  und verblassen, für den Namen bleibt ein Stück Ring frei.

**v2.83 (2026-12-26)** – „irgendein Emoji oder so, der auch mit irgendeinem Wort in dem Text assoziierbar ist … ASCII … Low-Quality, Poly-Sachen“
- *Figuren* (`83_studio_figuren.js`): `ST_FIG` = Name, Wörter (deutsch + englisch, die handfesten zuerst), Flächen. Alles selbst gerechnet, keine fremden Modelle. Neues Wort = in `w` eintragen.
- *Wahl* (`tvAuto()`): erst der Ausschnitt, dann ganzer Song + Titel (zählt dreifach), sonst `stKristall(seed)` aus dem Songnamen. Von Hand gemerkt je Song (`TV.mo`), Aus gilt für alle (`TV.moAus`).
- *Malen* (`83_studio_motiv.js`): eigener Tiefenpuffer (`stTiefe`), weil Sortieren nach Entfernung kleine Teile verschluckte. `motiv(x, y, r)` malt dieselben Flächen glatt oder als Zeichen („Code“ immer).
- *Platz je Stil:* Saiten links gegenüber der Zeile (wechselt durch Schrumpfen/Wachsen, nie durch den Text hindurch), Wellen statt der Sonne, Ringe in der Mitte über dem Wort, Schrift als eigener Block im
  Satz, Wolken unten links, Code über dem Wasser. Nur EINE Figur je Video.

**v2.84 (2026-12-27)** – „immernoch kake … kein leben drin … KI generierter unfall … fang nochmal von scratch an“, danach zu drei Proben: „gut bau die aus und so dass man immer was customisen kann“
- *Alle Stile bis v2.83 sind weg* (Saiten, Wellen, Schrift, Ringe, Wolken, Code) und kommen nicht zurück. Was in den Abschnitten v2.69 bis v2.83 über einzelne Stile steht, ist Geschichte; die Regeln
  dort (sichere Zone, ruhige Bewegung, Motiv bis an den Rand, Füllbytes) gelten weiter.
- *Eine Lichtbühne* (`StGl`): Halbfließkomma-Puffer, weiches Licht in ¼ und 1/16, am Ende Farben und Korn; das Ergebnis geht per `drawImage` in die 2D-Leinwand von `stMale` → Vorschau, Kachel und Export
  bleiben ein Weg. Ohne `EXT_color_buffer_float` steht eine Meldung da statt eines leeren Bilds.
- *Strom* ist der einzige Stil mit Gedächtnis: feste Schritte von 1/60 s, nach einem Sprung 54 Schritte Vorlauf. Der Export (`O.fest`) rechnet jeden Schritt, die Vorschau lässt welche aus, wenn sie nicht nachkommt.
- *Spur* braucht eigene Clips; ohne Clip ist das Bild das Spektrogramm des Songs. Fenster hängen an echten Bildpunkten (`studio_punkte()`).
- *Midi-Art:* Form (Lage der Noten) und Strich (Aussehen) sind getrennt, jede Form geht mit jedem Strich. „Wechsel“ blendet im Takt von Form zu Form.
- *Regler* stehen als Daten in `ST_ANS[..].rg`; ein neuer Regler dort reicht, Oberfläche, Würfeln, Rückgängig und Rezept nehmen ihn mit.
- *Zeit* im Container ohne Grafikchip, 60 Bilder/s: Midi 2 s in 14 s, Raum 4 s in 70 s, Strom 1 s in 23 s. Auf dem Mac nicht gemessen.

**v2.85 (2026-12-27)** – Bericht 27.12. 19:17: „der Text ist plötzlich nicht mehr auf dem Video … darf natürlich nicht passieren, dass was anderes kaputt geht, was schon gut funktioniert“
- *Ursache:* Der Kopierer rechnete seine Mitte aus den Buchstaben der jeweiligen Tipp-Stufe. Beim Tippen wanderte sie, breite Zeilen wurden je Stufe anders am Bildrand beschnitten, und
  ffmpeg baut bei einem Größenwechsel mitten in der Bildfolge alles neu auf und zeigt danach keinen Text mehr, ohne Fehler. Angelegt seit v2.57, richtig getroffen seit v2.64 (breitere Zeilen).
  Seine 16 Zeilen in 5:4: v2.63 zeigt 14, v2.64 bis v2.84 nur 1. Die Vorschau malt die Ebenen selbst und war nie betroffen, das Log meldete trotzdem „16 Textzeilen eingeblendet“.
- *Behoben:* Alle Stufen nehmen die Mitte der vollen Zeile, `gleich_gross()` erzwingt eine Größe je Bildfolge.
- *Kontrolle:* `text_fehlt()` vergleicht nach jedem Einbrennen bis zu 6 Zeilen mit dem Bild ohne Text. Fehlt etwas: nochmal mit stehenden Bildern, sonst klare Meldung; „TEXT FEHLT“ steht im Log.
- *Lehre:* Bilder einer ffconcat-Folge müssen immer gleich groß sein. „Eingeblendet“ im Log ist kein Beweis, nur die Bilder der fertigen Datei sind einer (`scripts/pruefe_text.py`).

**v2.86 (2026-12-27)** – Bericht 27.12. 20:31 (lief mit v2.85): „Jetzt will er das Video nicht erstellen“
- *Im Log:* Die neue Kontrolle meldete „TEXT FEHLT“ (3 von 6 Zeilen), der zweite Versuch mit stehenden Bildern kam 37 Minuten lang nicht zurück, bis er abbrach. ffmpeg hatte dort keine Höchstzeit.
  Im Container nicht nachstellbar (ffmpeg 4.2, 6.1, 7.0, 9.0, seine Zeilen und Wortzeiten). Ob wirklich Text fehlte und warum es hing, ist deshalb offen; am wahrscheinlichsten ffmpeg mit 16 Bildfolgen auf einmal.
- *`text_malen()`:* legt die Ebenen Bild für Bild selbst auf (Y/U/V, das Bild drumherum bleibt unberührt), ffmpeg liest und schreibt nur noch. Wächter: 60 s Stillstand → beide Prozesse weg.
  Klappt es nicht, kommt der alte Weg (`text_ffmpeg()`, höchstens 4 min). Gegen den alten Weg gemessen (11 Stile, 3 Formate, 25/29,97/30): gleiche Bildzahl, Ø Abweichung meist unter 1 von 255.
- *Kontrolle* meldet nur noch: `info["fehlt"]`, im Log „TEXT FEHLT vielleicht“ mit Zeit/erwartet/gemessen je Zeile. Sie rechnet nichts neu und wirft keinen Fehler.
- *`job_wache()`:* 150 s ohne Fortschritt → „HÄNGT seit …“ mit der Stelle im Programm im Log. Beim Start steht jetzt auch, welches ffmpeg läuft.
- *Lehre:* Ein Sicherheitsnetz darf nie selbst das Video verhindern. Was es auslöst, braucht eine Höchstzeit und einen Test, in dem es wirklich hängt.

**v2.87 (2026-12-27)** – Bericht 27.12. 21:42 (v2.86 lief sauber, Text in 7 s): „bissl hackelig das verschreiben könnt geiler sein aber schon sehr nah dran“
- *Gemessen* an seinen 16 Zeilen: Jedes Wort kam als Stoß (bis 6 Zeichen in einem Bild), danach stand die Hand bis zu 9 Bilder still. Vertipper: 0 von 16 Zeilen, sein Tempo ließ nie Platz.
- *`tipp_plan()`:* jeder Anschlag hat ein Zeitfenster um die Stimme (ab 0,25 s vorher, fertig wie bisher), dann „Gummiband“: jede Taste rückt in die Mitte zwischen ihre Nachbarn.
  Jetzt höchstens 2 Zeichen je Bild, Wörter im Schnitt nicht später als vorher (0,06 statt 0,11 s nach dem Einsatz).
- *`tipp_fehler()`:* Taste daneben, Dreher, verschluckt, doppelt. Bis zwei Buchstaben weiter, rund 0,15 s stutzen, Taste für Taste zurück. Platz ist alles bis zum nächsten Wort; 5 von 16 Zeilen.
- *Zeiten auf 0,01 s gerundet,* bevor gewürfelt wird, sonst kann ein Vertipper in Vorschau und Video verschieden ausfallen (4000 Fälle: 0 Abweichungen).
- *Kopierer:* `cap_fx(ganz=…)` legt die Schlieren auf die fertige Zeile, vorher sprangen sie beim Zeilenwechsel mitten im Tippen.

**v2.88 (2026-12-28)** – „diese gelbe Schrift … ist cool, aber die Aufteilung war völlig joppe … dass die Aufteilung pro unterschiedlicher Schrift Einfluss nimmt“
- *Gemeint war „Untereinander“* (Bericht 27.12. 22:39: um 22:13 gewählt, nach zwei Minuten verworfen). `pairGroups()` legte stur Zeile 1+2, 3+4 … zusammen. „Neumann Mic“ steht bei ihm
  allein, danach war jeder Satz in der Mitte zerschnitten („nicht immer leicht / doch ich bleib“).
- *`satzGruppen()`* (`60_zeilen.js`): alle Möglichkeiten durchgerechnet. Kosten je Grenze aus `trennung()` (Ende auf Funktionswort oder `SATZ_OFFEN`, Anfang aus `SATZ_AN`/`SATZ_WEITER`,
  Pause), Reim am Zeilenende (`reim()`, letzter Vokal) und Lage im halben Takt (`flowPos()`). Beim Zusammenlegen trägt der Reim, beim Trennen in Zeilen (v2.34) tat er das nicht.
- *Je Schrift* `TEILUNG` = [gute Wortzahl, höchste, höchstens so viele Zeilen]; ohne Eintrag gilt `TEIL_PAAR` (2 Zeilen). Gespeicherte Zeilen bleiben, wie er sie geschnitten hat.
- *Plakat/Mix:* `stapel_lines()` (höchstens 3 Reihen, nach Sinn), `mix_ende()` (was in Schreibschrift steht). *Vollschreiben:* `fill_plan()` legt Zeilen nur zusammen, wenn sie zusammengehören,
  `fill_satz()` meidet Reihen auf „die/auf/mein“ (`ENG_WORDS`) und einzelne kurze Wörter. Dasselbe in `cap_wrap()`.
- Abgestimmt und geprüft an denselben vier Songs aus seinem Bericht; an neuen Songs noch nicht gesehen.

**v2.89 (2026-12-27)** – Bericht 27.12. 22:39: „kann man irgendwie nur 1 auf einmal reinziehen … das sollten schon alle auf einmal gehen“
- *Im Log:* vier Clips in 24 s, jeder erst verschoben, wenn der vorige (4K-HDR, 4–13 s Rechnen) fertig war. Ob er sie einzeln zog oder zusammen, sagt das Log nicht. Bis dahin sah man
  nur den ersten verschwinden. Verschieben selbst (v2.65) klappt auf dem Mac.
- *Jetzt:* `ownAdd()` schickt alle Dateien in einer Anfrage, `own_ziehen()` verschiebt sofort alle, `_zieh_lauf()` bereitet im Hintergrund vor (`_ZIEH_SEM` = 2). Das Fenster zeigt
  je Datei eine Kachel (`ownWart` = `busy` aus `/api/own`), fertige kommen über `ownLoad()`, Fehler über `fehler` (`OWN_FEHLER`), Abschluss-Meldung `ownFertig()`.
- *`Gezogen`* ersetzt die Pfad-Liste von pywebview und merkt sich, was zusammen losgelassen wurde: Nennt das Fenster nur eine Datei, kommen die anderen derselben Ladung trotzdem mit.
- *Andere Laufwerke:* mit bekanntem Pfad kopiert der Server selbst, Hochladen nur noch ohne Pfad. `/api/own` liest erst `busy`, dann die Liste.

**v2.90 (2026-12-28)** – Beispielbild („normalize glazing / real / fucking talent“, Pixel-Serifen mit Sternchen): „so eine Schriftart finde ich auch noch mega nice“
- *Sternchen* (`look: stern`): Die Schrift vom Bild war nicht zu finden, deshalb eine eigene: `scripts/schrift_sternchen.py` setzt EB Garamond schmal auf ein 45er-Raster und stanzt je Buchstabe feste Sterne
  mit offener Mitte (`ORTE`, am Bild abgemessen). Ergebnis `schriften/ReelationSternchen.ttf`; `font_path()` lädt alles unter `schriften/` aus diesem Repo.
- Beim „n“ muss der Stern über dem Buchstaben schweben, sonst liest man ein „h“. ä/ö/ü haben Sternchen statt Punkten und sonst keine.
- `hoch` im Profil = Höhe einer Zeile für die 40-%-Grenze (kleine Buchstaben sind hier niedrig), sonst schrumpfen zweizeilige Texte im Querformat.

**v2.91 (2026-12-27)** – „schon cool … man hat noch das Gefühl, dass der einfach irgendwas macht … ich will nicht direkt selber die Übergänge setzen“, „das Wasser auf noch was war geil“
- *Vorher* zählte nur der Takt: Drop, sonst der Schnitt nahe der Mitte. Was im Bild ist, war egal, ein Effekt konnte auf einem Clip landen, der ihn nicht trägt.
- *Je Effekt eine Bedingung* (`passt_bild`): Datamosh = großflächige Bewegung im neuen Clip und Struktur/andere Farben davor, Riss = große ruhige Fläche mit etwas davor, Bewegung = etwas
  regt sich vor ruhigem Bild, Brechung = Haut (aber nicht warme Hauswände: viel Struktur zieht ab), Dreiton = klare Umrisse, Zeichen = viele Details, Lichtpunkte = Licht vor Dunkel.
- *Regeln:* EIN Effekt je Video, höchstens alle 7 s einer, unter `PASST_AB` bleibt es sauber; er hört an dem Schnitt auf, hinter dem das Bild ihn nicht mehr trägt (außer Datamosh).
  Nochmal tippen geht durch die besten vier, ein neuer Look behält Effekt und Stellen (`sig` über die Schnitte), Neu mischen sucht neu. „Öfter“ setzt mindestens zwei bzw. alle 7 s einen.
- Rezepte ohne `_passt` rendern wie bisher. Geprüft mit 1, 3, 4 und 5 bewegten Clips im Container; an seinen eigenen Clips und auf dem Mac nicht.

**v2.92 (2026-12-28)** – Bildschirmaufnahme als Vorbild: „ich will zwar nicht das ganze Video nachher so, sondern halt so subtle … auch von der Unterschiedlichkeit“
- *Was das Vorbild macht:* Das Bild läuft fast immer sauber. Nur auf einem Schnitt passiert 0,2 bis 0,9 s etwas, jedes Mal etwas anderes; schon 2 bis 4 Bilder vorher holt es aus, danach federt es zurück.
- *EINE Effekt-Art `akzente`*, die Sorte steht als „Farbe“ (`mix`, `zug`, …), damit die Knopfreihe nicht wächst. Jeder Treffer ist eine eigene kurze Stelle in `mosh_video()` mit fester Art, dazwischen wird
  nichts gerechnet. Drop = einer, Öfter (Standard) = mindestens 4 s Abstand, Immer = 1,3 s.
- *Art je Schnitt* hängt nur an Schnitt und `cstat` im Rezept, nie an `subj` (das fehlt beim ersten Rendern) → neuer Look behält dieselben Akzente. Kamera-Übergänge am selben Schnitt fallen weg.
- *Überstrahlen* ist an die Bildhelligkeit gekoppelt, sonst wird ein helles Bild mehrere Bilder lang weiß. Negativ höchstens 6 Bilder.
- *Mini:* Stück beginnt ohne Ausholen (das Stück davor gehört jemand anderem), lange Stücke bekommen alle 2,5 s einen weiteren auf dem Schlag. Der alte Weg würfelt „Im Wechsel“ anders als das Fenster.
- *Zeit je Bild* im Container 0,02 bis 0,34 s, nur während des Akzents. Von der Aufnahme wurden nur Standbilder ausgewertet, der Ton nicht. Auf dem Mac noch nicht gesehen.

**v2.93 (2026-12-28)** – „Die darf nicht 1:1 so aussehen … gotischen Style … nicht nur Sternchen, sondern noch andere Symbole … leicht flackernd, also nicht die Schrift, sondern die Symbolchen“
- *Schrift* (`schriften/ReelationGotisch.ttf`, gleiches Skript): New Rocker (OFL) schmaler auf ein 42er-Raster gesetzt. Neuer Dateiname, weil `font_path()` geladene Dateien behält; die alte Datei
  bleibt für Apps mit v2.90 liegen. Symbole sind eigene Zeichen ab U+E000 (gerade = Symbol, ungerade = Hof), Reihenfolge `SYMBOLE` im Skript = `ZIER` in `62_schriften.py`.
- *Platz:* `zier_orte()` sucht je Zeile Stellen an den Spitzen der Buchstaben, höchstens gut die Hälfte der Buchstaben, Zufall nur aus dem Text. Verboten: kleine Symbole auf der Grundlinie
  (liest man als Punkt) und über a/o/u (liest man als ä/ö/å), angeschnittene i- und Umlaut-Punkte.
- *Flackern:* `flimmer_plan()` legt die Bildnummer über jede Einblendungs-Stufe (`("z", Bild, Stufe)`), dadurch läuft es auch bei „Wort“ und „Tippen“ und in Vorschau und Video gleich.
  `flimmer_hell()` = Helligkeit je Symbol-Gruppe. Buchstaben kommen aus `masks[0]`, Symbole aus `masks["zier"]`.
- Bewusst kein Tatzenkreuz und kein Totenkopf: zusammen mit gotischer Schrift auf Deutsch falsch zu verstehen. Neue Symbole danach aussuchen.

**v2.94 (2026-12-28)** – Bericht 28.12. 01:51: „Datamosh funktioniert noch nicht so 100%ig oder wird an Stellen eingesetzt, wo es dämlich ist … so eine Mix-Funktion wäre geil, jetzt ist es voll overwhelming“
- *Im Log:* Datamosh lief 9,5 von 22 s, bis 3,5 s am Stück, über den nächsten Schnitt hinweg. 72 Clip-Paare gerechnet: Bei vielen stand das alte Bild erst über eine Sekunde nur da.
- *`malen`:* Der neue Clip beginnt weichgezeichnet und wird über 12 Bilder scharf → seine Umrisse stecken im Strom und malen sich sofort in die alten Farben. Nach höchstens rund 1,5 s setzt sich das saubere
  Bild Block für Block durch (`MoshHeilen`) statt umzuspringen. Ruhige Szenen bekommen einen Zoom, der genau auf dem sauberen Bild endet.
- *Probe statt Vermutung:* `mosh_probe()` rechnet jede Stelle in 288 px vor: neues Motiv zu erkennen, Farben noch alt, genug Kontrast, passiert gleich etwas? Steht als `probe` im Rezept.
- *Mix-Regeln:* ein großer Effekt je rund 9 s, jeder höchstens einmal, 4 s Abstand, unter `MIX_AB` keiner; der Rest sind Akzente. Neuer Look behält den Mix (`sig`), Neu mischen sucht neu, `alt` hält Wiederholungen fern.
  „Bewegung“ nur, wo sich gleich am Anfang etwas regt (`frueh` in `bild_mass()`), sonst ist das Bild eine Sekunde schwarz.
- *Alles Neue hängt an `o._passt >= 2`*, ältere Rezepte rendern bildgleich (drei geprüft). `passt` gibt es nur noch für sie.
- Geprüft im Container mit 1, 3, 4 und 5 Clips, Squash, quer und Mini; an seinen Clips und auf dem Mac nicht.

**v2.95 (2026-12-28)** – „du machst das Video fertig und ich setze danach Punkte, wo ich welchen Effekt gerne hätte … in so einem Mini-Vorschau-Fenster, damit ich wenigstens weiß, wie das aussieht“
- *Beim Setzen* läuft eine kleine Fassung ohne Effekte (540 px, mit Song, Text live darüber), jeder Punkt liegt als eigenes kurzes Video genau über seinen Bildern. Dieselbe `mosh_video()`-Rechnung wie im
  fertigen Video (`nur=(von, bis)`), gemessen Ø 3/255 Unterschied am selben Bild. Voll gerechnet wird erst bei „Übernehmen“, Senden wartet darauf (`erFertig()`).
- *Kacheln sind WebP,* keine 14 Videos: WebKit schafft nur wenige Dekoder gleichzeitig. Gerechnet wird der gewählte Punkt zuerst, dann die übrigen Punkte, dann die Kacheln, immer zwei nebeneinander.
- *Punkte im Rezept bleiben,* solange `wirk.p` da ist; nur Neu mischen, anderer Schnitt und „Mix ↻“ leeren sie (`mix_frei()`). Selbst gesetzte (`hand`) bleiben auch dann und rücken an den nächsten Schnitt (≤ 0,5 s).
  In v2.94 hätte das Tauschen einer Einstellung den ganzen Mix neu gewürfelt.
- *Bekannte Abweichung:* Die Vorschau zeigt kein Lo-Fi und an frisch gesetzten Stellen noch den Kamera-Übergang des Schnitts, den das fertige Video dort weglässt.

**v2.96 (2026-12-28)** – „die Song-Auswahl nervt mich schon lange … immer den letzten benutzten Song in der Liste und jeweils, wie viele Textstellen darin schon gesetzt sind“
- *Liste statt Auswahlfeld* (`songListe()`, `25_song.js`): vorher nach Hochlade-Datum sortiert. Jetzt zählt, wann der Song zuletzt geöffnet (`song_benutzt.json`, beim ersten Mal aus `events.jsonl`)
  oder sein Text gespeichert wurde. Ist ein Song gewählt, klappt die Liste zu.
- *Textstelle* = Song-Ausschnitt mit gespeichertem Text (`stellen` im Song-Gedächtnis). `covered` geht dafür nicht, weil es Stellen verschmilzt, die aneinander liegen. Mehr als die Hälfte gemeinsam
  (vom längeren gerechnet) = dieselbe Stelle, nur nachgezogen. Ältere Stellen kommen aus den Log-Zeilen „TEXT GESPEICHERT“ – deren Form deshalb nicht ändern.
- *Zahl der Videos* steht bewusst nicht da: viele sind Tests (sein eigener Einwand).

**v2.97 (2026-12-28)** – Bericht 28.12. 20:54: „6 Videos reingezogen und er bringt dieses eine in den ersten 5, 6, 7 Sekunden 4-mal … das war schon besser“
- *Ursache:* Die Szenen-Planung (v2.23, `plan_phrase`) galt nur für 2 bis 4 Clips. Ab 5 lief noch die alte: je Takt-Schnitt ein Clip gewürfelt, nur nicht zweimal direkt
  hintereinander. Im Bericht erkennbar: bei 3 und 4 Clips steht „Szenen: …“ im Log, bei 6 nicht. Mit seinen Clip-Längen nachgestellt; allein diese Grenze zu ändern senkt
  A-B-A von 2,3 auf 0,3 je Video. Jetzt gilt sie ab 2 Clips.
- *`zu_frueh()`:* Auch die Reparaturen danach (Stelle belegt → irgendein anderer Clip) brachten Clips zu früh wieder. Plan-Bewertung, Hook-Suche, Ersatz-Clips, `relabel()`, `pack_all()` und
  `match_order()` zählen jetzt alle dasselbe. Rückkehr, bevor alle dran waren: 4,1 → rund 0 je Video (6 Clips), A-B-A bei 3 Clips 1,7 → 0,6. Bei 2 Clips bleibt A-B-A-B.
- *`scene_faktor()`:* ab 5 Clips kürzere Szenen, damit möglichst alle drankommen (9 Clips in 22 s: 8,4 davon). Nach einem langen Anfangsbild sind die nächsten zwei Szenen kurz.
- Gemessen an 300 Plänen je Fall (1 bis 14 Clips, normal/weich/hart) und an echten Läufen mit Testbildern. Mit seinen eigenen Clips noch nicht gesehen.

**v2.98 (2026-12-28)** – Bericht 28.12. 20:54: „der Datamosh funktioniert richtig geil und dann kommt so ein ganz hässlicher, pixeliger Übergangseffekt“, „die Performance ist richtig kacke“,
„auf Neu mischen drücken, dann sind die wieder kommen“
- *Pixel-Übergang* = das alte `MoshHeilen` (Block für Block), lief sogar direkt vor einem Schnitt. Jetzt: Ende auf einem Schnitt → gar nichts, sonst weicher Übergang (`MOSH_VER` 4). Alte
  Videos mit Datamosh sehen am Ende des Effekts deshalb nach dem nächsten Look-Wechsel anders aus (gewollt).
- *Kacheln:* Jede war ein ganzes Vorschau-Video (0,6–5,8 s Rechnen, zusammen 28 s). `punkt_kacheln()` rechnet mit 216 px direkt im Speicher, die Bilder der Stelle werden einmal gelesen
  (`kachel_bilder()`). Im Container nach 8 s: 13 von 13 statt 1 von 14.
- *Neu mischen / anderer Schnitt:* `mix_frei()` schaltet Mix und eigene Punkte aus. Neuer Look und Tauschen behalten sie.
- *„Schmal“ (`tafel`)* rendert nur noch in alten Videos (`AKZ_WAHL`).
- *Neue Bedienung zum Effekte-Setzen* (Ziel antippen, Stärke, ganzer Clip) wartet auf Gabriels Wahl unter den Entwürfen. Prototyp als Patch: `/mnt/project-files/v297/effekte-setzen-prototyp.patch`.

**v2.99 (2026-12-28)** – „wenn ich irgendwo hinklicke, sollte der nicht das Video kürzen und dass ich dann nicht mehr zurück kann … Drop-Erkennung … erkennt nie, wo der Drop richtig ist“
- *Kasten nachgestellt:* Ein Klick neben den Kasten tat nichts, außer die Hand wackelte 1–2 px: Dann galt er als neu aufgezogener Ausschnitt, aus 20 s wurde ein Takt (2 s). Jetzt `moveRegion()`: Länge bleibt
  exakt, Anfang rastet auf den Takt, am Songende bleibt der Kasten ganz im Song. Unter 4 px Bewegung ist es ein Klick; ein Klick auf den Griff ändert nichts.
- *Kein Zurück:* Der erste Stand für ⌘Z kam erst mit der Takt-KI. `useSong()` setzt ihn jetzt sofort (`uBase('song')`).
- *Drop nachgestellt:* `findDrop()` verglich nur die Lautstärke zweier Takte. Fand es nichts, blieb der alte Wert stehen, auch beim nächsten Song, und ging so in Schnitt und Effekte. Ob die Suche selbst an
  seinen Songs je stimmte, ist ohne die Songs nicht prüfbar (er sagt: nie) → ganz raus. Server und alte Rezepte können `drop` weiter.

**v3.0 (2026-12-29)** – „vor allem die Timing-Erkennung, die nervt mich noch ziemlich krass … muss für alle Stile funktionieren“, „Neusetzen macht nichts“
- *Ursache:* Whisper kennt Wort-Zeiten nur nebenbei, nach Pausen lag es bis 2,4 s daneben. „Timing neu“ rechnete dasselbe nochmal aus und sagte „Passt schon“.
- *Neu:* ein Modell, das nur Laute hört (wav2vec2 deutsch, über `onnxruntime`), alle 0,02 s; `wann_legen()` legt den fertigen Text darauf (Viterbi, zwischen den Wörtern darf anderes liegen).
  Gegen ein zweites Modell Ø 0,01 s, der alte Weg Ø 0,08 s. Gemessen an drei seiner Songs aus den Beispielvideos, nicht an der Wahrheit von Hand.
- *Zustand `a` je Zeile:* 1 = alter Weg, 2 = ging nicht/bewusst gelassen, 3 = genau. Zeilen mit 1 rechnen sich neu, sobald das Modell da ist. Unter `WANN_SICHER` (Text passt nicht zum Ton) bleibt der alte Weg.
- *Rückfall:* kein Modell, Download kaputt, Schalter „Wie früher“ → alles wie v2.99. Der gelernte Vorlauf hat für das neue Timing ein eigenes Fach (`config.tshift3`), der alte Wert passt nicht dazu.
- *Falsch verstandene Wörter* bleiben falsch (bei 25 % falschen Wörtern verschieben sich 1–6 % der richtigen um mehr als 0,1 s). Slang lernen ist ein eigenes Thema.
- Andere Zeilen-Trennung (Reim, Satz, halber Takt) brachte in der Gegenprobe nichts → nicht eingebaut.

**v3.1 (2026-12-29)** – „Workflow streamlined … Ebenen … nach dem Effekte-Setzen neu mischen macht keinen Sinn“, Entwurf mit Gabriel abgestimmt
- *Kernidee:* Song und eigenes Material rein, in Minuten ein fertiges Video, dem man die KI nicht ansieht. Sauberer Grundschnitt, Text und Effekte getrennt darüber, auch ohne Text.
- *Vier Ebenen im Ergebnis* (`EB`: schnitt/effekte/text/look). Jede Änderung rechnet an Ort und Stelle (`ebBau()`), das Video und die Stelle bleiben stehen. `relook` gibt offene Effekte mit (`pkDazu()`).
- *Behalten* (`PIN` → `keep`): „Rest neu mischen“ lässt diese Clips an ihrer Stelle, Effekte bleiben nur auf ihnen. Bei einem Clip oder sehr wenig Material kann dabei eine Stelle doppelt vorkommen.
- *Nichts von selbst:* automatische Übergänge, Akzente, „Hart“-Chaos und die Knöpfe Mix/Drop/Öfter/Immer gibt es für neue Videos nicht mehr, nur höchstens drei Vorschläge (`v: 1`: Zoom-Punch,
  Blitz, Licht-Leck) oder keine (`fxaus`). Schwenk/Zoom/Unschärfe nie vorschlagen, das findet Gabriel „wack“. Datamosh nur als Hinweis. Alte Rezepte: drei Fälle gegen den alten Code verglichen, zwei bildgleich;
  mit Mix-Effekten Ø 1,2/255 Unterschied, nur weil saubere Einstellungen nicht mehr ein zweites Mal komprimiert werden (`mosh_teile()`, über den alten Weg bildgleich).
- *Ohne Takt-Raster* zählt jeder Clipwechsel als möglicher Ort für einen Vorschlag, sonst kämen auf Macs ohne Takt-KI nie welche.
- *Effekte öffnen:* das fertige Video bleibt stehen, bis die Einzel-Effekte gerechnet sind (`pkKlar()`), sonst wäre der Effekt nach dem Einbauen erst mal weg.
- *Fertiges Video* kommt immer mit 30 Bildern/s heraus (25 oder 60 werden umgerechnet).

**v3.2 (2026-12-29)** – „Totalschaden … schneidest zum Teil so einen Quark zusammen“, danach 18 eigene Clips von Gabriel zum Testen
- *Motiv* (`35_motiv.py`): `motiv()` sucht je Szene erst mit RVM eine Person (findet auch Tiere und einzelne Dinge vorn), sonst wie bisher `subject_track()`. Flecken, die am Bildrand
  kleben (Hand, Säule, Vorhang), Krümel und Köpfe unten zählen nicht. `o`/`u` = Kopf und Fuß, danach setzt `seg_filter()` die Höhe. Beide Hälften eines Ranschnitts teilen sich eine Messung (`motiv_teil()`).
- *Nah ran* nur über `nah_ok()`. Mit einer Auffälligkeit unter `NAH_CONF` ist auch die nur geraten.
- *Schnitte im Clip* (`find_shot_cuts()`): von Bild zu Bild statt 4 je Sekunde, und das Bild danach darf auch verschoben nicht mehr passen (sonst Schwenk oder Blitz). `crosses_cut()` ist jetzt aufs Bild
  streng, auch die Zoom-Festlegung hält sich daran. Ist der Clip selbst schon geschnitten und kein Stück lang genug, teilt `schnitt_frei()`
  die Einstellung auf einem Schlag. 600 Pläne mit seinen Clips: fremder Schnitt in 274 → 1.
- *Bewegung* (`measure_activity()`): Kamera wird herausgerechnet, `wack` = Wackeln je ¼ s, zieht bis 75 % ab. Sein Verreißen am Ende einer Aufnahme war vorher die „beste“ Stelle; `ende_ab()` lässt es
  jetzt ganz draußen.
- Alte Videos bleiben bei „neuer Look“ gleich (Motiv steht im Rezept), nur „Digicam“ sieht dort anders aus (gewollt). „Neu mischen“ misst die Clips einmal neu.
- *Testen:* nie wieder mit fremden Wackel-Clips. Gabriels Clips liegen nur im Scratchpad, nicht im Repo und nicht in den Projektdateien.

**v3.3 (2026-12-29)** – „eine Erkennung, dass wir die Songs … irgendwie zusammentut und erkennt, was gleich ist, damit er bei der Songauswahl alles zusammenzählt“,
zu V2/Remix: „immer zusammennehmen, bzw. die aktuellere Datei, wenn ich einen Song neu hinzufüge“
- *Klangbild statt Einsatz-Kurve* (`gleich_bild()`): 32 Bänder, 50 Zeilen je Sekunde, ohne Lautstärke und Klangfärbung. `sync_runs()` (Lippensync) fand auf wiederkehrenden Beats selbst
  digitale Kopien nicht und meldete fremde Songs. 8-s-Stücke: gleiche Musik 0,45–1,0 (auch mit Hall, Rauschen, neuem Beat unter gleicher Stimme), fremde ≤ 0,32, nur ähnliche Drums ≤ 0,45.
- *Song gegen Song:* mindestens die Hälfte mit EINEM Versatz, sonst gelten zwei Texte auf demselben Beat als ein Song. Dazu der Name ohne Fassung (`gleich_name()`), weil ein Remix in anderem
  Tempo am Ton nicht zu erkennen ist; dessen Text zählt dann mit (`mehr`), wandert aber nicht in die neue Datei.
- *Nur beim Lesen* (`gleich_dazu()` in `lyrics_region()`): Das Song-Gedächtnis bleibt je Datei, eigener Text gewinnt immer. Treffer in `songs_gleich.json`, Klangbilder in `gleich/`.
- Geprüft mit künstlichen Songs und nachgebauten Handy-Aufnahmen, nicht mit seinen Songs.

**v3.4 (2026-12-29)** – „startscreen verbuggt“, „irgendwas loopen ist unrealistisch … da, wo ich hinklicke, immer das Video abläuft von dort“, „Clips tauschen hat mir keiner mehr vorgeschlagen“
- *Startseite:* Ein Bild, das nicht lud, wurde beim nächsten Zeichnen wieder eingeblendet (Fragezeichen). `#stPrev` hielt mit seiner festen Höhe die Karte offen, sie konnte nicht mehr schrumpfen und lief in
  die Fußleiste → jetzt `position:absolute`. `h3` hat global Deckkraft unter 1.
- *Nichts läuft im Kreis:* `erAb(t)` ist der einzige Weg, nach einem Klick abzuspielen (Leiste, Effekt, Tausch), auch wenn vorher Pause war. Ziehen in der Leiste spult nur.
- *Vorschläge:* Bei 4 Clips in 21 s war alles Material verbraucht, 5 von 6 Stellen bekamen nichts. Jetzt der Reihe nach: freie Stellen, eigene Clips von außerhalb (`c` = `own_…`, `gast_messen()`, `gast_dazu()`
  hängt sie erst beim Übernehmen ins Rezept), Stellen, die schon vorkommen (`dop`). Etwas zu kurze Clips laufen langsamer (`tausch_tempo()`, ab 70 %, `sp0` = eigenes Tempo).
- Vermessen dauert je Clip einige Sekunden, deshalb einzeln nachgeladen (`mehr` = 1, 2 …) und in `tmp/gast_*.json` gemerkt.

**v3.5 (2026-12-29)** – „zu viel Zeilenabstand bei der Starschrift, dazu gehen die Texte jetzt alle wieder zu weit runter und an die Seite, wo bei Insta und Co die Bedienelemente
sind“ + zwei Schablonen, danach: „alles muss nachher immer noch mittig ausgerichtet sein“
- *Ursache:* v2.46 ließ auf seinen Wunsch oben/unten nur noch 7,5/9 % frei, seit v2.54 füllen einzelne riesige Zeilen (Vollschreiben) das ganz aus; Untertitel standen fest bei 89 %.
- *Hochformat* (`TEXT_FRAME["hoch"]`): das Strengere aus beiden Schablonen, oben 11 %, unten 16 %, je Seite 15 %. Reicht ein Block bis neben die Knöpfe (`KNOPF`, unter 60 % der Höhe), wird er
  schmaler gesetzt (`_eng`), immer auf BEIDEN Seiten: nie nach links schieben. 4:5, 1:1 und quer sind unverändert (684 Fälle gleich).
- *Vorschau gegen Video* verglichen: gleiche Lage bei allen 20 Stilen (≤ 0,4 % im Hochformat); nur die zufälligen Schlieren vom Kopierer weichen ab und dürfen über den Rand hinaus.
- *Mix:* Die Schwünge der Schreibschrift ragten über die gemessene Breite bis 4 % an den Bildrand, jetzt zählt die gedrehte Tinte. *Sternchen:* `gap` 0,42 → 0,12.

**v3.6 (2026-12-30)** – Bericht 30.12. 01:49: „das Datamosh hatte wieder so komische Fades mit drin, und die Effekte hat der so flackern und sowas angezeigt, das war im Video dann aber nicht drin“
- *Fades:* das weiche Ende aus v2.98 (`MoshHeilen`), wenn Datamosh nicht auf einem Schnitt aufhörte. Klötze (v2.94) und Überblendung (v2.98) sind beide durchgefallen, deshalb ganz raus: Es springt hart ins
  saubere Bild. `pkLang()` lässt Datamosh bis zu einem Schnitt laufen (auch Ranschnitt im selben Clip, höchstens 5,5 s).
- *Vorschau ≠ Video:* Kacheln (216 px) und Vorschau (540 px) rechneten den Effekt in ihrer eigenen Größe. Lichtpunkte hatten dort einen Bruchteil der Punkte und flackerten, Riss nahm andere Flächen, Zeichen und Blöcke
  waren gröber. Jetzt rechnet beides mindestens mit 540 px, Datamosh und `WIRK_ECHT` in der Größe des fertigen Videos (`mosh_video(echt=…)`, `punkt_kacheln()`), und verkleinert erst am Schluss. Alle 18 Effekte gemessen: vorher bis 38, jetzt höchstens 4 von 255 Unterschied.
- *Regel:* Neue Effekte immer in 540 und 1080 vergleichen; weichen sie ab, gehören sie in `WIRK_ECHT`.
- `mitte()` mittelt das Bild, statt jeden 4. Bildpunkt zu nehmen: Zug, Säulen und Linse greifen dadurch in Vorschau und Video an derselben Stelle an.

**v3.7 (2026-12-30)** – „gäbe es die Möglichkeit, dieses Data-Moshing auch irgendwie als Maske … wo mich dann erkennt oder die Person im Video?“
- *Zwei Arten im Mini* (`MOSH_MASKE`: `umher`, `innen`), aus drei Proben gewählt. Die dritte (nur die Person zerfließt in sich selbst) wollte er nicht: Man erkennt sie nach einer Viertelsekunde nicht mehr.
- *`MoshMaske`* läuft in `WirkBilder`: das ganze Bild wird gemosht, dann mit `Matte` zusammengesetzt. Deshalb bleibt die Umgebung bzw. die Person bis zur Kante sauber.
- *Woraus gemalt wird:* `mmAndere()` im Fenster und `masken` in `70_mini.py` folgen derselben Regel (Clip davor, anderer Clip, weit entfernte Stelle). Wer eine ändert, ändert beide.
- *Lange Stücke:* nach gut drei Sekunden kommt auf einem Schlag ein frisches Bild (`mosh_abschnitte()`), sonst wird alles Brei.
- Geprüft mit fremden Testclips, neuer und alter Weg, ein und zwei Clips. Im Container rund 0,37 s je Bild, fast alles davon die Personen-Erkennung. Auf dem Mac nicht gesehen.

**v3.8 (2026-12-30)** – Bericht 30.12. 03:11: „ich würde gerne, dass das als Übergangseffekt gilt … dass Datamosh beginnt und in den nächsten Clip reinmoscht … bei den letzten
zwei richtig trash, weil das mit sich selbst gemascht ist … entweder ein nicer Übergang oder ein cooler Effekt in der Szene … ein Swoosh ist nicht cool für mittendrin“
- *Im Log:* Beide schlechten Videos bestanden aus drei Clips der Suche „koala“. Technisch waren es verschiedene Clips, sie sahen sich nur zu ähnlich.
- *`MoshFluss`* (seit v3.18 `mosh_fluss()`, siehe dort; Punkt `c: "fluss"`, `k` = Schnitt; aus drei Proben gewählt): Der alte Clip zieht schon 15 Bilder vorher Schlieren, der neue malt sich in seine Farben, danach wird das Bild Stelle für Stelle
  sauber, zuerst da, wo sich im neuen Clip etwas regt (`reihenfolge()`). Kein Überblenden und keine Klötze, beides ist durchgefallen. „Kurz“ = Stärke `sanft`.
- *Regel für Effekte:* Auf einem Schnitt nur `PK_SCHNITT`, in der Szene nur `PK_CLIP` (Person maskiert oder ganzes Bild verwandelt). Neue Effekte immer genau einer Gruppe zuordnen.
- *Datamosh nie in sich selbst:* angeboten nur an Schnitten zu einem anderen Clip; ist nach dem Tauschen keiner mehr da, fällt der Punkt weg. `probe.gleich` = Clips zu ähnlich → Hinweis.
- *Personen-Effekte* (`WIRK_PERSON`) laufen im Ergebnis über `Wirkung` mit derselben `fx_frame()` wie im Mini. Alle Kacheln teilen sich eine Masken-Rechnung (`KachelMasken`).
- Alte Punkte ohne `fluss` rechnen bildgleich wie vorher. Geprüft mit Testclips im Container, dort 43 s für alle 14 Kacheln einer Szene; auf dem Mac und mit seinen Clips nicht.

**v3.9 (2026-12-30)** – „Flächen total viel Platz irgendwo freizulassen … null Form follows Function“, danach aus drei Entwürfen: „die Wand schon am coolsten … als ob man so 4:5 so das Main-Ding wäre“
- *Wand:* `wand()` sucht einen Baum aus „nebeneinander/übereinander“, bei dem jedes Format seine echte Form behält, alle dieselbe Fläche bekommen und nichts frei bleibt (`wSuch()`, fester Zufall, je
  Fenstergröße gemerkt). Nur Schnittstudio, Tech, Fertiges Video, Weitermachen und Merkhilfe dürfen ihre Form ändern (`ar` als Bereich).
- *Beim Start ist nichts gewählt* (`wSel` leer), sonst sieht das zuletzt benutzte Format wie das wichtigste aus. Gewähltes wächst nur mäßig; `wOrt` hält die anderen Felder an ihrem Platz.
- *Neues Feld:* Knopf in `index.html` + Eintrag in `wT`, die Aufteilung rechnet sich selbst. Fußleiste ist auf der Startseite aus, „Weiter“ sitzt im gewählten Feld.
- *„Schnittstudio“* ist nur der neue Name vom Mini (intern weiter `mini`).

**v3.10 (2026-12-30)** – „wäre es geil, wenn man diese Effekte, die man auf den ganzen Clip legen kann, noch teilen kann, dass man die erst ab der Hälfte abspielen lässt“
- *Punkt mit `t` = [von, bis]* (Bilder im Video, null = bis zum Rand des Clips). `g` ist dann der Anfang des Teils, sonst der Anfang des Clips; so bleiben mehrere Effekte in einem Clip unterscheidbar.
  `pkHier()` = was liegt an der angetippten Stelle (Effekt, freies Stück, ganzer Clip), `pkTeil()` setzt den Teil und macht den Nachbarn Platz, `pkFrei()` = Clip ohne seine Übergänge.
- *Hälfte* rastet auf den nächsten Schlag (`pkHalb()`). „Rest neu mischen“ nimmt den Teil mit dem Clip mit (`mix_wieder()`).
- *Kacheln* hängen weiter am Clip, nicht am Teil, sonst würde jedes Ziehen alle neu rechnen.
- *Aus dem Bericht:* Er nimmt vor allem Datamosh (11 Klicks), in der Szene bisher nur Nachzieher und Lichtpunkte. Gewünscht: weniger, dafür stärkere Effekte.

**v3.11 (2026-12-30)** – „mittlerweile läuft dann der Mac auch recht warm und die Lüftung geht gut“, „die kann man doch einmal rechnen und dann loopen“
- *Ursache gemessen* (Container, CPU-Sekunden): eine Szene antippen 89, einen Übergang 10, nach jedem „Einbauen“ alles nochmal. Die Kacheln rechneten jeden Effekt auf seinem Clip, die
  Personen-Erkennung lief dafür ganz auf dem Prozessor. Aus drei Vorschlägen hat er „Feste Beispielbilder“ gewählt.
- *Jetzt:* `beispiele/<Effekt>.webp`, einmal gebaut mit `scripts/effekt_beispiele.py`, die Kachel ist nur noch ein Bild. Gerechnet wird erst der angetippte Effekt (`/api/punkt`).
  `punkt_kacheln()`, `KachelMasken` und `/api/kacheln` sind weg.
- *Neuer oder geänderter Effekt:* Skript mit `--nur <name>` laufen lassen, `BEISPIEL_VER` hochzählen, Bilder mit einchecken. Fehlt ein Bild, steht nur der Name in der Kachel.
- *„Keine Person im Clip“* weiß die App erst, wenn ein Personen-Effekt angetippt wurde (`info["person"]` aus `mosh_video()`).
- Was weiter viel rechnet: Bauen, Einbauen und die große Vorschau der Personen-Effekte. Auf dem Mac nicht nachgemessen.

**v3.12 (2026-12-30)** – Karte „Aussortieren, dann Szene stärker“ (nach „es sind zu viele Effekte … die müssen wir alle noch perfektionieren“)
- *Aussortiert, nicht gelöscht:* Lichtpunkte, Bewegung, Brechung, Negativ, Bildschirm stehen in der Szene hinter „Mehr“ (`PK_VORN` = so viele Einträge von `PK_CLIP` sind vorn).
- *Zeit:* jede Stelle zeigt einen Moment bis 0,8 s früher. Bei 30 Bildern/s gibt das Zacken an schnellen Kanten; Überblenden half nicht, erst der Fluss von Bild zu Bild (beide Nachbarbilder
  entlang der Bewegung schieben). Ohne Bewegung im Clip sieht man nichts.
- *Chrom:* Wölbung aus Umriss + Falten, gespiegelt wird ein gerechnetes Studio. `_fx_blur()` taugt dafür nicht (sichtbare Stufen), deshalb `_sz_glatt()`. Falten über vier Bilder gemittelt.
- *Klone* (auf jedem Schlag bleibt ein Ausschnitt der Person stehen) war als dritter gebaut, er hat ihn nicht gewählt. Nicht wieder vorschlagen.
- Ohne Person im Bild bleibt die Umgebung bei Chrom, wie sie ist. Vorschau gegen Video: höchstens 1,4 von 255.
- Zeit je Bild im Container (1080×1350): Zeit 0,9 s, Chrom 1,1 s Rechenarbeit, davon ein Teil parallel. Auf dem Mac und mit seinen Clips nicht gesehen.

**v3.13 (2026-12-30)** – Bericht 30.12. 17:42: „der swiped es halt so … erst in eine Richtung geht und dann kurz nochmal in eine andere … ist total wichtig, dass das irgendwie alles Sinn ergibt“
- *Im Log:* Schnittstudio, ein Clip, Stück 5 nahtlos hinter Stück 4 → „Zerfließen“ rechnet dort „ziehen“. Über ruhigen Bildern schwankte dafür eine Kamera als Sinus (1,5 s je Runde).
  Nachgestellt und gemessen (mittlere Bewegung je Bild): +2 % der Breite, nach gut 1,5 s −3 %, dann wieder +.
- *Jetzt:* `_mosh_fahrt()` fährt alle 2,2 s einen Ruck in dieselbe Richtung und läuft aus. Richtung: Bewegung im Bild, sonst die vor dem Schnitt (`davor`), sonst so, dass das Motiv durchs Bild wischt (`_mosh_seite()`).
  `mosh_folge()` hält ein Bild fest, das dahin zieht, wo es danach weitergeht; geht das nicht, nur kurz. `MoshFluss` sucht seine Schlieren nach der Richtung des neuen Clips aus.
- *Andere Übergänge:* Reißschwenk war richtig. „Zoom“ fuhr hinein und im neuen Clip wieder zurück → fährt jetzt durch. Bewegt sich der Clip selbst hin und her, bleibt das natürlich drin.
- *Nicht geändert:* Datamosh am Ende (Schleife) läuft weiter rückwärts auf das erste Bild zu und dreht dort um. Ein stehendes erstes Bild hätte die Richtung gerettet, ließ aber Reste stehen: sichtbarer Sprung an der Naht.
- *Regel:* Jeder Effekt, der selbst schiebt oder zoomt, tut es über den Schnitt in EINE Richtung. Messen mit `_mosh_wind()`.

**v3.14 (2026-12-30)** – „beim Schneiden von meinen eigenen Videos … da kann man dann nachher diese Übergangseffekte alle nicht mehr benutzen“, „wenn volles 4K möglich ist, dann wäre das schon gut“
- *Ursache:* Schnittstudio-Videos hatten kein Rezept. `ebenen_merken()` (`74_schnittebenen.py`) schreibt nach dem Bauen eins: Material ist das fertige Bild ohne Text (`tmp/schnitt_<name>`), jedes Stück
  der Timeline eine Einstellung mit `ganz`, `ab` (Bild auf dem 30er-Raster), `wer` (jedes Stück zählt als eigener Clip) und `roh` (Clip und Zeit). Bis man etwas ändert, bleibt das Video genau, wie es war.
- *`naht`* = nur geteilt, dasselbe Bild läuft mit demselben Effekt weiter. Dort gibt es Übergänge, aber kein Datamosh (`mix_mosh_da()`, im Fenster `P.mosh`).
- *Ton und Bildrate:* `_ton` übernimmt den fertigen Ton unverändert. Effekte rechnen mit 30 Bildern/s, danach geht es zurück auf die eigene Rate (`_fps`). 24, 25 und 30 geprüft: jedes Bild an seiner Stelle.
- *Zurück in den Schnitt:* `miniGo()` schickt `von` und nicht eingebaute Effekte mit. `ebenen_mitnehmen()`: Übergang bleibt, wenn an einem Schnitt dieselben zwei Stellen aufeinandertreffen, ein Effekt in der Szene
  bleibt an seiner Stelle im Clip, der Rest fällt weg.
- *Volles 4K:* `rec_prepare()` geht bis 2160 px (55 Mbit/s auf dem Mac). Ohne Ranholen fast gleich, ab 1,3-fach messbar schärfer (SSIM 0,919 → 0,941). Dieselbe Datei nochmal geladen ersetzt eine alte kleinere Kopie.
- Alte Rezepte rechnen bildgleich (normal, fertiges Video, Mix). Auf dem Mac und mit seinen Clips nicht gesehen.

**v3.15 (2026-12-30)** – „darin nochmal dann praktisch einzelne Szenen vielleicht näher ranholen“, aus drei Entwürfen gewählt: „Direkt im Bild“
- *Stück.n = {z, x, y}* (`36_naeher.js`): Vergrößerung bis 3 und Mitte im großen Rahmen (Anteile). Teilen, Kopieren, Ablage und ⌘Z nehmen es mit (`recPart`). Bedient wird das angetippte Stück,
  wenn es im Bild steht (`nahDa()`); Ziehen im Bild schiebt es erst ab 1,03-fach, sonst wie bisher den großen Rahmen.
- *Im Fenster* liegt es auf dem Kamera-Zoom (`mitte` in `MiniBuehne.male()`), die Masken bleiben die des ganzen Rahmens, also sofort da. *Beim Server* ist es derselbe Clip nochmal mit eigenem
  Rahmen (`crop.n` → `mini_rahmen()`, `nahClips()`): Alter Weg, Datamosh und Effekte brauchten deshalb keine eigene Rechnung. Jede Datei wird trotzdem nur einmal gelesen (`ein`).
- *Nur näher ran, sonst läuft dieselbe Szene weiter* (`selbst` in der Einstellung): Übergänge ja, Datamosh nein, das malte sich nur aus sich selbst.
- Neuer und alter Weg Bild für Bild verglichen (Person, Wärmebild, um 8° gedreht, zwei Clips). Zwei-Finger-Ziehen in WebKit (`gesturechange`) ist nur auf dem Mac prüfbar.

**v3.16 (2026-12-30)** – „dass er die [importierten Videos] sobald man das nächste Video anfängt, dann irgendwie wieder löscht“, auf der Karte gewählt: „Sobald das nächste Video anfängt“
- *`aufnahmen_weg()`* (`75_aufraeumen.py`, `/api/aufnahmen_weg`): nur Kopien in `songs/`, die im Schnittstudio lagen (dort entsteht `.strip2.jpg`), in den Papierkorb. Nie das aktuelle Projekt,
  nie etwas, worauf das Rezept eines vorhandenen Videos zeigt (`noch_gebraucht()`), nie während ein Auftrag läuft. Fertige Schnittstudio-Videos brauchen die Kopie seit v3.14 nicht mehr.
- *Auslöser* ist nur ein frisch geladener Clip in ein leeres Schnittstudio (`recPutzen()`), nicht „Frühere …“ oder „Letztes Video“, sonst verlöre ein wiedergeholtes Projekt seine übrigen Clips.
- *„Neues Video“* leert deshalb auch das Schnittstudio (vorher blieben die alten Clips drin und neue kamen dazu). Der Reiter „Schnitt“ am fertigen Video steht nur da, wenn seine Clips noch offen sind.

**v3.17 (2026-12-31)** – Bericht 31.12. 01:00: „nicht möglich, im Nachhinein, nachdem ich das Video fertig schon bearbeitet hatte, einfach den Text nochmal zu wechseln“
- *Im Log:* Effekte eingebaut, 00:54:06 gesendet, Sekunden später eine andere Schrift angetippt. Der Export warf das Bild ohne Text weg (`drop_base`), `/api/refinish` lehnte danach ab
  („Schon gesendet – wähl erst einen Look …“). Er hat das ganze Video neu gebaut. Vor dem Senden ging der Text immer, er liegt seit jeher als letzte Ebene über den Effekten.
- *Jetzt* bleibt das Bild ohne Text nach dem Senden `KEEP_DAYS` liegen. Ein neuer Text legt unter dem alten Namen eine neue Fassung in `videos/`, nochmal gesendet heißt sie `…_v2.mp4`.
- *Bild schon weggeräumt* (oder vor v3.17 gesendet): `/api/refinish` merkt sich den Text (`text_merken()`) und antwortet `bauen`, das Fenster rechnet per `/api/relook` ohne Änderung neu (`finNeu()`).
  Im Test Bild für Bild gleich zum ersten Rendern. Fehlen Clips oder Song, kommt eine klare Meldung.
- *Senden* wartet jetzt, bis ein neu gezeigtes Video eingestellt ist (`sqDa`), sonst könnte „Gestaucht“ dabei verloren gehen.

**v3.18 (2026-12-31)** – „einen reinen Data-Mosh-Übergang … dass das Datamosh selber ist ja der Übergang, da braucht man dann nicht nochmal ein Blenden … nicht irgendwie hingecheatet“
- *Was die „Zwischenblende“ war:* `MoshFluss` (v3.8) begann den neuen Clip unscharf und ließ danach rund eine Sekunde lang das saubere Bild Stelle für Stelle weich durch. Beides ist raus und kommt nicht zurück.
- *`mosh_fluss()`:* letztes Bild vom alten Clip, dann nur noch Bewegungsbilder vom neuen. Damit in ruhigen Clips etwas passiert, beginnt eine Kamera nah am neuen Clip und fährt heraus (`mosh_sog()`): Was neu ins
  Bild kommt, muss der Encoder ganz schreiben, das sind echte Pixel vom neuen Clip, der Rest ist das mitgeschobene alte Bild. Am Ende steht sie genau im sauberen Bild → harter Sprung.
  Aus drei Proben gewählt: Sog aus der Mitte (`fluss`) und aus der Ecke (`ecke`), umschaltbar (`#pkSog`). Nur reine Bewegung ohne Sog fiel durch, bei ruhigen Clips sieht man nichts.
- *Farben:* Wohin die alten Farben im neuen Clip laufen, ist nicht vorherzusehen, manchmal ins Schwarze. Deshalb werden vier Fassungen gerechnet und die genommen, die am Ende am nächsten am sauberen Bild ist,
  sonst die mit genauen Farben (`constrained-intra`).
- *Vorschau = Video:* Schon winzige Unterschiede im Ausgangsbild ändern das ganze Muster. `mosh_merk()` legt den fertigen Strom unter den Namen der Einstellungen ab, beide nehmen denselben (gemessen höchstens 1,3 von 255).
- *Im Schnittstudio und am Ende (Schleife)* ist die Unschärfe am Anfang auch raus, derselbe Sog.
- *Andere Übergänge Bild für Bild angesehen:* Linse, Negativ und Bildschirm hatten Zoom-Wischen und Überstrahlen über dem Schnitt, nur um ihn zu verdecken → raus, der Effekt beginnt jetzt schon im alten Clip.
  Regel: Ein Effekt darf den Schnitt nie mit etwas verdecken, das nicht zu ihm gehört. Alte Videos mit diesen Effekten sehen nach dem nächsten Neu-Rendern so aus (gewollt).
- Geprüft mit Testclips im Container, nicht mit seinen Clips und nicht auf dem Mac.
