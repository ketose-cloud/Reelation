# Roadmap & offene Punkte

## Stand bei Übernahme aus dem Chat (2026-12-05)
- [x] Alle Dateien aus dem Chat vollständig übernommen (`src/reelgen.py` v1.5, ungekürzt, kompiliert)
- [x] Projekt startet; Suche (Internet Archive), Video bauen, Look-Vorschau und Neu-Rendern
      in einem Linux-Container getestet
- [x] Platzhalter in CLAUDE.md und README.md ausgefüllt
- [ ] Auf dem Mac testen: App-Installation, Self-Update, iCloud-Export, Spracherkennung
      (wurde im Container nicht getestet – 1,6-GB-Modell)

## v1.6 – erledigt (2026-12-05)
- [x] KI-Takt (Beat This!) inkl. torchaudio-Ersatz, Ausschnitt rastet auf Downbeats, Schnitte auf Schlag/Achtel
- [x] Harte Schnitte im Quellmaterial erkennen und meiden
- [x] Lern-Log (Klicks, Einstellungen, Ansehen) + starke Lernsignale + 🧠-Auswertung + „Bericht für Claude“
- [x] Sicherheits-Token + Host-Prüfung für die lokale API
- [x] Mac-App als fertiges Paket (`--build-app`), findet Python selbst, Self-Update aktualisiert alte App-Hülle
- [x] pyflakes sauber, toter Code (`fd`, `ctx`, doppelte Imports) entfernt

## v1.7 – erledigt (2026-12-05), aus dem Bericht vom 05.12. 21:15
- [x] Song-Gedächtnis für Texte (`~/ReelGenerator/lyrics/<song>.json`): jeder Teil nur einmal, Schlüssel = Dateiname,
      gleiche Datei wird beim Hochladen per SHA-1 wiedererkannt (Takt-Analyse bleibt)
- [x] Zeilen-Aufteilung mit Kostenfunktion (Pausen, Satzzeichen, Funktionswörter, gelernte Wortpaare aus deinen
      Korrekturen), Standard „Zweizeilig“, `/` bzw. Shift+Enter = eigener Umbruch, Enter teilt an echten Wortzeiten
- [x] Schnitt: Überblendungen raus; Übergänge nur an 4-Takt-Phrasen (Whip-Pan, Lichtmaske, Zoom, Schwarzblitz),
      Akzente (Zoom-Punch, Licht-Leck, Wackler, Blitz), Schnitt 1 Bild vor dem Schlag, Drop-Schnitt erzwungen,
      Textzeilen ziehen Schnitte an → siehe `docs/SCHNITT-RECHERCHE.md`
- [x] Lern-Log: Klicks in der Textliste ergaben Datenmüll („caps: ▶×▶×…“), Textkorrekturen fehlten ganz,
      Videonamen mit `?t=…`, Endlos-Vorschauen erzeugten „gespult @0s“ → behoben; Insights zeigen Text-Korrekturen
- [x] **Sicherheit:** Ein Klick ins Schlüsselfeld hat den API-Schlüssel ins Lern-Log geschrieben (Label nahm `value`) → behoben
- [x] Log „5 Clips, Schnitt …“ zeigt die echte Anzahl

## v1.8 – erledigt (2026-12-05), aus dem Bericht vom 05.12. 21:51
- [x] Clip-Auswahl: Clips verschwanden nach 3× Überspringen für immer (`rank()`), Pixabay lieferte nur 1 Seite →
      Reihen liefen leer. Jetzt: nach hinten sortieren statt löschen, ◀ ▶ durch alle Treffer (mit Rundlauf),
      automatisches Nachladen der nächsten Seite (`/api/more`, alle 4 Quellen seitenweise), „▦ Alle“-Raster,
      Vorschauen laden erst bei Sichtbarkeit
- [x] Text-Timing: Zeitleiste mit ziehbaren Blöcken über der Wellenform, „🎙 Live einsprechen“ (Taste halten = Text an,
      loslassen = aus, Tempo 65–100 %, ← = Zeile zurück), Stimm-Erkennung (Silero-VAD) kürzt Text auf Gesangsstellen
- [x] Schnitt: Hook-Einstellung mit Ästhetik-Auswahl + Push-in, tote Bilder tauschen, weniger/keine fade-artigen
      Übergänge, organische Kamera, neuer Look „Organisch“ → `docs/SCHNITT-RECHERCHE.md` Teil 2 (Studien)
- [x] Layout: ein Raster (Inhalt + Seitenleiste rechts) für alle Schritte, Suchleiste oben, größere Clip-Karten

## v1.9 – erledigt (2026-12-05): „App geht nicht mehr auf“ + „Browser stört“
- [x] Eigenes Fenster per pywebview (WebKit), lazy im Hintergrund installiert; bis dahin Chromium-Browser im
      App-Modus (`--app=`), sonst Standardbrowser. Fenster zu = Programm aus. `config.json` `"window": "browser"` = alter Weg
- [x] Port belegt durch ältere Version (offener Tab hält sie per Ping am Leben) → alte Version wird per `/api/quit` beendet
- [x] Startfehler als App → Mac-Dialog + `STARTFEHLER` in log.txt (vorher: still nichts)

## v2.0 – erledigt (2026-12-05): „Übergänge billig und immer gleich“ + „lässt sich nach Schließen nicht mehr starten“
- [x] xfade-Übergänge (slide/circle/zoomin/fadeblack/pixelize) komplett raus → Kamera-Übergänge in den Einstellungen
      selbst (`edge_filters()`): Reißschwenk, Zoom-Durchflug, Unschärfe-Schnitt, Blitz-Schnitt, Glitch (nur Chaos);
      harter Schnitt in der Mitte, Zusammenfügen per concat. Kein Mehraufwand beim Rendern (gemessen: gleiche Zeit pro Einstellung)
- [x] `plan_transitions()` nach Kontext: Hook-Ausgang, Drop, Phrasen-Grenzen; ≥ 2,5 s Abstand, nie zweimal dieselbe Art,
      Dauer ±10–15 % gewürfelt, Gewichte je Look (`EDGE_BY_LOOK`)
- [x] Seed pro Render, im Rezept gespeichert: neuer Look = gleiche Schnitte, neuer Schnitt / 🎲 Neu mischen = alles neu
      (vorher: Seed aus dem Zeitstempel → jedes Neu-Rendern identisch)
- [x] Fenster zu → `os._exit` über `window.events.closed` (Cocoa beendet die App nicht mit dem letzten Fenster; der
      fensterlose Prozess hat jeden Neustart „geschluckt“). Rendert noch etwas → Rückfrage. `idle_watch` jetzt auch im Fenster-Modus
- [x] Version 2.0 statt 1.10: `reelgen-1.41.py` (Chat-Zeit) wäre für das Self-Update sonst „neuer“

## v2.1 – erledigt (2026-12-06), aus dem Bericht vom 06.12. 00:54
- [x] Doppelte Knöpfe: altes „🔀 Neu mischen“ (baute komplett neu) neben „🎲 Neu mischen“ (Schnitt) → altes raus
- [x] Zeitleiste: `tlHit()` prüfte nur x → Klick auf die Welle über einem Block griff den Block. Jetzt: obere Hälfte =
      Welle = abspielen; Klick auf Block ohne Ziehen = ab da abspielen
- [x] Text-Optionen: Farben flash/neon/pastell/creme/schwarz, Stile spaced/glow/outline, Schriften Inter (variabel,
      Gewicht 600), Instrument Serif Italic, Space Mono Bold; Schnell-Stile; Stil in localStorage gemerkt
- [x] Flash per `hue`-Drehung auf einer geloopten PNG-Eingabe pro Zeile (statt vieler PNGs), Wechsel alle 0,34 s
      (< 3/s wegen Lichtempfindlichkeit). Kostet ~4 s mehr bei 15 Zeilen in 1080×1920

## v2.2 – erledigt (2026-12-06): „jedes Video fängt gleich an“
- [x] Ursache: `plan_phrase` erzwang 2 Takte als erste Einstellung, Hook-Ausgang mit 90 % ein Übergang, Hook-Kamera
      immer Push-in → bei 73 BPM jedes Mal „6,6 s Hook + Swoosh“
- [x] `pick_intro()` (5 Anfänge × 4 Hook-Kameras), `shape_intro()` baut die ersten Längen um, Schnitte danach bleiben auf
      dem Takt; `intros.json` (letzte 20) – zuletzt benutzt ×0,12, in den letzten 3 ×0,5; erster Übergang ≠ letzter
- [ ] Auf dem Mac: 5–6 Videos hintereinander bauen – wirken die Anfänge verschieden genug? Welcher gefällt am meisten?

## v2.0 – auf dem Mac prüfen
- [ ] Fenster schließen → App direkt wieder öffnen geht; Schließen während des Renderns fragt nach
- [ ] Übergänge im echten Song: Reißschwenk-Richtung passt, Zoom-Durchflug auf dem Drop, nicht zu viele
- [ ] 🎲 Neu mischen liefert sichtbar andere Schnitte/Übergänge

## v1.9 – auf dem Mac prüfen
- [ ] Fenster-Modus: Song per Datei-Auswahl und per Drag & Drop laden, Audio abspielen, `confirm()`-Dialoge, Links nach außen
- [ ] Dock-Symbol/Name: zeigt es „Reel-Generator“ oder „Python“?
- [ ] Ursache „geht nicht auf“ bestätigen (app.log): alte Version lief noch? Gatekeeper nach neuem ZIP?

## v1.8 – auf dem Mac prüfen
- [ ] Stimm-Erkennung mit echten Songs: werden Pausen erkannt oder schaltet sie sich ab (zu viel „Stimme“ → bewusst aus)?
- [ ] Live einsprechen: passt die Reaktionszeit-Korrektur (60 ms)? Sonst `HOLD_LAT` anpassen
- [ ] Hook: ist das automatisch gewählte erste Bild wirklich das beste? (Log zeigt „Bild-Ästhetik“)
- [ ] Pixabay mit echtem Schlüssel: Nachladen über mehrere Seiten (Limit 100 Anfragen/Minute)

## v1.7 – auf dem Mac prüfen
- [ ] Neue Übergänge/Akzente mit eigenen Songs ansehen: zu viel/zu wenig? (Stärke über „Übergänge: dezent/viel“)
- [ ] Song-Gedächtnis: gleichen Song zweimal laden, anderen Teil erkennen → beide Teile da?
- [ ] Alte `events.jsonl` prüfen: falls dort ein Klick ins Schlüsselfeld steht, enthält die Zeile den Pixabay-Schlüssel
      (nur lokal, aber ggf. Zeile löschen / Schlüssel neu erzeugen)

## v1.6 – auf dem Mac prüfen
- [ ] Erster Start der KI-Takterkennung: Installation von PyTorch (~140 MB) + Modell (81 MB) mit Python 3.14
- [ ] Ungesignierte App: Öffnen über Systemeinstellungen → Datenschutz & Sicherheit → „Trotzdem öffnen“
- [ ] Wikimedia-Suche (im Container wegen IP-Sperre nicht prüfbar)

## Bekannte Bugs / Risiken
- [ ] **Wikimedia HTTP 429:** v1.6 sendet eine eigene Programm-Kennung (optional mit `"contact"` in
      config.json) und wiederholt mit `Retry-After`. Aus dem Container bleibt es 429 (Cloud-IP gesperrt) – auf dem Mac prüfen.
- [ ] **Self-Update führt jede `reelgen*.py` aus ~/Downloads aus**, die eine höhere VERSION hat –
      ungeprüfter Code wird gestartet. Besser: GitHub-Releases + Prüfsumme.
- [x] ~~Lokaler Server ohne Schutz vor fremden Webseiten~~ → v1.6: Token + Host-Prüfung.
- [ ] `JOBS` wird nie geleert (wächst pro Sitzung; harmlos bei kurzen Laufzeiten).
- [ ] `job.rec_ctx` wird gesetzt, aber nicht ins Rezept geschrieben (der tote Lesezugriff in `relook()` ist entfernt).
- [ ] Untertitel-Seed nutzt `hash(stamp)` – in Python pro Prozess zufällig, d. h. nach einem
      Neustart wäre der Seed nicht reproduzierbar (wird aber in der Meta-JSON gespeichert, daher nur kosmetisch).
- [x] ~~Kleinkram aus pyflakes~~ → v1.6 sauber.
- [x] ~~Log-Meldung „5 Clips, Schnitt: …“~~ (v1.7)
- [ ] ffmpeg 6.1: `tmix` mit `enable=` erzeugt grüne Bilder → nicht verwenden (Whip nutzt nur `gblur`).
- [ ] Mac-App ist nicht signiert/notarisiert (dafür bräuchte es einen Apple-Developer-Account, 99 $/Jahr).

## Technische Schulden
- [ ] `src/reelgen.py` aufteilen (Server / Quellen / Schnitt / Text / UI als eigene Dateien,
      UI als statische `index.html`), ohne die Ein-Datei-Verteilung zu verlieren (z. B. Build-Skript, das bündelt).
- [ ] Tests: zumindest `plan_rhythm`, `organic_length`, `tidy_words`, `align_lyrics`, `detect_crop`
      (reine Funktionen) + ein Smoke-Test des Servers.
- [ ] Abhängigkeiten pinnen (`requirements.txt` mit Versionen) statt Laufzeit-`pip install`.
- [ ] Hartkodierte Mac-Pfade (iCloud „clip transfer“, Schriften) über `config.json` steuerbar machen.

## Nächste Features (Ideen, siehe auch `docs/RECHERCHE.md`)
- [x] ~~Echte Beat-/Takt-Erkennung~~ (v1.6)
- [x] ~~Szenenwechsel in Quellclips erkennen~~ (v1.6)
- [ ] Drop/Refrain automatisch aus der Songstruktur (all-in-one) statt Energie-Schätzung im Browser
- [ ] **Qwen3-ASR + Qwen3-ForcedAligner** (für Gesang mit Musik gebaut) als zweite Erkennung, A/B gegen faster-whisper
      mit echten Songs; PyTorch ist durch den KI-Takt schon da (siehe SCHNITT-RECHERCHE, Spracherkennung)
- [ ] Genaueres Wort-Timing (stable-ts `align()` mit faster-whisper testen) für Wort-für-Wort-Untertitel
- [ ] Gesang vor der Erkennung trennen – nur als A/B-Test (Studien: oft schlechter, siehe RECHERCHE)
- [ ] Lern-Log nutzen, um Vorschläge aktiv zu steuern: z. B. Standard-Look = Gewinner-Look, Begriffe
      mit vielen „neue Clips“ automatisch um verwandte Begriffe erweitern
- [ ] Schnitt auf Bewegung / Match-Cuts nach Bewegungsrichtung, Speed-Ramp in den Drop (siehe SCHNITT-RECHERCHE)
- [ ] OpenCV (optional, lazy): Gesichter für den Hook bevorzugen, Smart Reframing für 9:16 (Ausschnitt folgt dem Motiv),
      Optical Flow für Match-Cuts (siehe SCHNITT-RECHERCHE Teil 2)
- [ ] Clip-Vorschläge nach Bild-Ästhetik vorsortieren (Thumbnails per `frame_aesthetics`-Logik bewerten)
- [ ] Stimm-Bereiche im Song-Gedächtnis speichern (heute nur nach frischer Erkennung sichtbar)
- [ ] Song-Gedächtnis: Zeitversatz erkennen, wenn eine neue Songversion anders beginnt (heute nur Warnung)
- [ ] Aus den echten Nutzerdaten (Stand 05.12.): nur 19 % der Videos werden gesendet, Kommentare
      „zu stock-footage-mäßig“ → mehr Look/Material-Varianz, kürzere Clips (< 8 s werden 5,6× lieber gewählt)
