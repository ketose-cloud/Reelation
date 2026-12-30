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

## v2.38 – erledigt (2026-12-17): Vollschreiben, Formate, Mini-Schnitt, Ton aus Video
- [x] Vollschreiben (Seite füllt sich Wort für Wort, Blocksatz, wechselnde Größe)
- [x] Formate 9:16/4:5/1:1/5:4/16:9/4:3/21:9 für Video + Text
- [x] Mini: Ton aus dem Video, ✂ Schnitt (Ripple), kein Autostart
- [x] Zeitleiste: gemeinsamer Griff, Auswahl hat Vorrang; ▶ ab Zeile, Tippen hält an
- [x] Kopierer kocht, Gotik schwebt, Sticker raus, „Anpassen“ eingeklappt
- [ ] „Hänger“ im Text-Modus – im Log nicht sichtbar; beobachten (Vorschau-Anfragen beim Abspielen?)
- [ ] Kinetischer Text mit Masken (Text hinter Person, Apple Vision Personen-Segmentierung) – nur auf dem Mac testbar
- [ ] Vollschreiben: Seiten über den ganzen Song in der Vorschau zeigen (Vorschau zeigt nur die aktuelle Zeile als Seite)

## v2.37 – erledigt (2026-12-15): Text-Editor + Mix
- [x] Autokorrektur/Rechtschreibung aus, Shift+Enter teilt, Mitlaufen stoppt beim Eingreifen
- [x] Mix: 4 Farben + Wechsel, Abstand nach Tinte, bündig + mittig; Kopierer optisch mittig
- [ ] Mini „Selbst schneiden“: Stelle in der Song-Spur teilen, Stück aus anderer Stelle/anderem Take einsetzen (Take-Wechsel mit Lippensync per audio_sync)
- [ ] Kinetischer Text („Plakat“-Szene: Wörter füllen das Bild in verschiedenen Größen) + Text hinter dem Motiv (Apple Vision Personen-/Vordergrund-Maske)
- [ ] Kopierer „viel geiler“, Gotik/Sticker mit Animation, Digital/Röhre kaum genutzt – überarbeiten oder ausblenden

## v2.36 – erledigt (2026-12-15): Effekte variieren, Zooms mittig, Bildfehler
- [x] Handschrift je Video statt immer Zoom-Punch/Blitz, mit Gedächtnis
- [x] Hook-Push-in, Zoom-Übergang, Fokus, Punch zoomten aus der Ecke → `zoom_mid`
- [x] Balken grau/einseitig/rundherum (`bar_scan`), SAR-Ausgleich, Zeilensprung
- [ ] Filmscans mit sichtbaren (hellen) Perforationslöchern und Nachbarbildern am Rand – `bar_scan` erkennt nur dunkle Ränder
- [ ] Balken nur in einem Teil des Clips (z. B. 4:3-Intro, dann 16:9) – `bar_scan` verlangt „immer Balken“; je Einstellung prüfen wäre der nächste Schritt
- [ ] VHS-Kopfumschalt-Störstreifen unten (hell, unruhig) – nicht erkannt
- [ ] Bewertung der Handschriften aus echten Zahlen (`perf_factor` wie bei Anfängen), sobald genug Videos mit `_fx` gesendet sind

## v2.35 – erledigt (2026-12-15): Rückgängig, Scrollen, Zoom sichtbar
- [x] Zeilen-Liste im Text-Schritt scrollte nicht (CSS-Spezifität aus v2.33) – Test jetzt mit 30 Zeilen
- [x] ⌘Z / ⇧⌘Z + ↶ ↷ für Text, Zeitleiste, Song-Ausschnitt, Clip-Auswahl, Bild-Schritt
- [x] Mini-Zoom mittig (lief aus der Ecke), sichtbar (6–10 %), perspective statt scale+crop
- [ ] Rückgängig im Ergebnis-Schritt (Look/Schnitt/Text) – dort gibt es den Verlauf „Fassungen“, ⌘Z greift da noch nicht
- [ ] Zoom-Stärke selbst wählbar, falls 8 % zu viel/zu wenig ist

## v2.34 – erledigt (2026-12-15): Text wie von Hand – erst gemessen, dann gebaut
- [x] Messgrundlage: 18 Erkennungen mit deiner fertigen Fassung aus den Berichten (1030 Wörter): 22 % Wörter falsch, Zeilen-Aufteilung
      trifft 63 % deiner Umbrüche, Zeitleisten-Korrekturen: Anfänge ±0,4 s ohne Richtung, Enden +0,43 s (38 von 43 länger)
- [x] Vorlauf-Fehler: Ausschnitt ab 0:00 → alle Wörter 0,3 s zu früh (`asr_audio` füllt jetzt mit Stille auf)
- [x] Zeilenende +0,45 s (bis 0,03 s vor der nächsten Zeile) – Aufblitzen zwischen Zeilen 27 → 11 von 236
- [x] Bruchstücke raus (`junk_word`/`drop_junk`, Abschnitte mit > 40 % Bruchstücken verworfen); „ja ja ja ja“ bleibt
- [x] Selbst-Test im Hintergrund (`tune_loop` → `asr_tune`), nur bei neuen korrigierten Stellen, bricht ab, sobald du etwas startest
- [x] Live einsprechen entfernt
- [ ] NICHT eingebaut, weil gemessen ohne Nutzen: Umbrüche feiner abgestimmt (Gegenprobe 67 → 70 % bzw. 58 → 57 %), Umbrüche auf den Takt
      (Zeilenanfänge 31 % nah am Achtel, andere Wörter 26 %, Zufall 30 %), Reime als Signal (24 % gegen 21 %), Einrasten der Wortanfänge auf
      Stimm-Einsätze (Test mit Sprachausgabe: Ø 0,126 → 0,129 s; mit Stimm-Trennung Median 0,098 → 0,065 s, Ø gleich) – erst wieder anfassen,
      wenn die Wortzeiten genauer werden (z. B. erzwungene Ausrichtung mit wav2vec2)
- [ ] Großes Modell (large-v3, ~3 GB, 4–6× langsamer) als weiterer Kandidat im Selbst-Test

## v2.33 – erledigt (2026-12-15): Untertitel-Höhe + App-Gerüst
- [x] `style.yoff` (−35 … +15 % der Bildhöhe) in `cap_image` (relativ zur Position, Untertitel bleiben im Bild); Regler `.capYr` in Text-Inspector,
      Bild-Schritt (`recCapY`, zeigt die erste Zeile im Rahmen) und Ergebnis (`resCapY` → `/api/refinish`)
- [x] App-Gerüst ab 981×600: `body` ohne Scrollen, `.wrap` = Spalte mit fester Höhe, Panes füllen, Karten scrollen in sich; gemessen alle 7
      Ansichten bei 1280×760 und 1440×900 ohne Seiten-Scrollen (vorher Text +345 px, Ergebnis +70 px)
- [x] Ein Hauptknopf je Schritt (Clips: `navBuild()` spiegelt `#build`), `txGo` nur gelb ohne Zeilen
- [ ] Clip-Seite: viel Leerfläche bei nur einer Suchreihe – Reihen größer/mehr pro Reihe, wenn Platz ist
- [ ] Ergebnis-Inspector neu ordnen (Text, Look, Schnitt, Finish, Senden) – Senden als fester Knopf unten rechts?
- [ ] Unter 981 px Breite: gestapeltes Layout scrollt (wie Handy) – bewusst so

## v2.32 – erledigt (2026-12-15): Bericht 01:48 – Flackern, Timing je Modus, Zeitleiste, Zoom, Bereich kürzen
- [x] Flackern: ffconcat-Bildfolge ohne feste Bildrate → beim Wechsel aufs letzte Bild 1 Frame ohne Text (gemessen: Tippen, Wort, Paar) → `fps=30`
- [x] Vorschau: Stufen-Bilder vorab dekodiert (`capPre`/`capStep`), Wechsel erst, wenn fertig
- [x] Wortzeiten bleiben beim Ziehen (`tlWords`), Tippen nach Wortzeiten
- [x] `tlHit`: Block unter dem Finger zuerst (Ränder = innere 25 %, ≤ 8 px), sonst nächste Kante
- [x] Mini „Bewegung“ aus/rein/raus (`MINI_MOVES`, `mini_move()`), Probe skaliert das Video (CSS) mit
- [x] Mini: Fenster-Ränder ziehen (`recTrim`) – Video + Song gemeinsam, Zeilen rücken mit
- [ ] Zoom-Stärke wählbar machen, falls 3,5 % zu wenig/zu viel sind
- [ ] Prüfen: Timing zwischen Text-Schritt, Probe und Video auf dem Mac (Bluetooth-Verzögerung) – Nutzer meinte „jeder Modus hat sein Zeitding“

## v2.31 – erledigt (2026-12-14): Bericht 21:01 „Text springt“, Drittel-Raster, Probe-Start, Design
- [x] Feste Schriftgröße je Stil (Satzgröße aus `CAP_REF`), Umbruch nach Pixelbreite + Ausgleich (`cap_wrap`), nur in Notfällen kleiner
- [x] Grundlinien-Raster aus der Schrift (`_cap_vref`), Anker = Mitte der Versalhöhe der ersten Zeile; gemessen: erste Grundlinie
      ±0–5 px über 8 Texte (vorher bis 270 px bei Sticker/Röhre/Gotik)
- [x] Untertitel: erste Zeile fest im Zwei-Zeilen-Platz, `filmclean` feste linke Kante, Kasten je Zeile gleich hoch
- [x] Bild-Schritt: Drittel-Raster, Song-Leiste (Welle, Textzeilen, Drop) zum Setzen des Probe-Starts, rastet auf Takt
- [x] Startseite: 3 gleiche Kacheln, Umriss-Icons; Knopfreihen eine Höhe
- [ ] Plakat/Mix ändern die Größe je Zeile mit Absicht – Nutzer fragen, ob auch dort eine feste Größe besser wäre
- [ ] Sehr lange Einblendungen (≥ 4 Zeilen) werden von `safe_y` hochgeschoben – evtl. lieber kleiner setzen
- [ ] Design-Feinschliff für Text-, Clips- und Ergebnis-Seite (heute nur Start + Bild-Schritt)

## v2.30 – erledigt (2026-12-14): Bericht 20:10 + Nachricht „Zuschneiden, One-Taker bauen“
- [x] Mini: Song → Text → Bild; Stelle im Video selbst wählen (Filmstreifen, Fenster = Länge der Song-Stelle), Lippensync als Vorschlag
- [x] Zuschnitt-Rahmen im ganzen Bild: 5:4, 16:9, 2,39:1, 4:5, 1:1, 9:16, frei; Probe mit Song + Text im Rahmen; Song-Zeile sichtbar
- [x] Zeilen-Liste läuft beim Abspielen mit (eigene Scroll-Fläche, Seite springt nicht), `focus({preventScroll})`
- [x] Erste Textzeile als fester Anker (Reel-Stile), Untertitel unten verankert
- [x] Wort für Wort: Wörter < 0,2 s zusammen, jede Stufe 2 Bilder halb → ganz
- [x] „Zwei Zeilen zusammen“ (Clean standardmäßig an), zweite Zeile kommt zu ihrer Zeit dazu
- [x] Rust-Recherche → RECHERCHE.md (jetzt nicht)
- [ ] Mini: mehrere Stellen hintereinander (eigene Schnitte) für echte One-Taker/Musikvideos mit mehreren Einstellungen
- [ ] Zuschnitt-Rahmen über die Zeit bewegen (Schwenk) – heute fest

## v2.29 – erledigt (2026-12-14): Mini-Video richtig verstanden + Layout + mittig
- [x] Mini: Video stumm, Song + Stelle + Text wie im Reel, Song wird drunter gelegt
- [x] Lippensync, wenn der Song beim Dreh mitläuft; je Take ein Video
- [x] Startseite 2×2, Aufnahme-Seite neu, Stepper passt auf MacBook-Breite
- [x] Text optisch mittig (Blocksatz-Ausgangszeile, Mix nach Hauptzeile)
- [ ] Mit echter Aufnahme prüfen: Sync bei lautem Umgebungston, Takes ohne Bildschnitt (ein langer Take mit mehreren Song-Durchläufen geht über die Läufe)
- [ ] Ein langer Take ohne Sync → heute nur EIN Fenster; evtl. mehrere Fenster aus einem Take anbieten

## v2.28 – erledigt (2026-12-14): Bericht 18:29 – ProRes ging nicht rein, Löschen, Stile durcheinander
- [x] ProRes/HDR/4K: Upload-Grenze 300 MB (still, ohne Log) → 40 GB für Aufnahmen; `rec_prepare()` macht eine Arbeitskopie (H.264, SDR, 1440 px)
- [x] Eigene Clips: gleiche Umwandlung inkl. HDR → SDR; „🗑 Alle entfernen“; 2× 🗑 = Doppelklick öffnete groß → gestoppt
- [x] Stil-Kacheln je Modus (v2.27: `hidden` wurde von `display:flex` überstimmt), Untertitel +Kasten +Schreibmaschine, Kacheln lesbar
- [x] Vorschau im Mini-Modus 5:4/4:5 statt 9:16
- [x] Untertitel-Regeln (Netflix): max. 2 Zeilen, 5/6 s Mindestdauer, 2 Bilder Abstand – NUR Untertitel, Reel-Stile unverändert
- [ ] Am echten ProRes-Material prüfen: Farben nach HLG → SDR (evtl. eigene LUT), Dauer der Umwandlung auf dem Mac (videotoolbox?)
- [ ] Apple Log (nicht als HDR getaggt) erkennen und mit LUT nach Rec.709 bringen
- [ ] Nutzer: „schauen, ob es besser oder schlechter ist – ggf. wieder rausnehmen“ → nach dem nächsten Bericht bewerten

## v2.27 – erledigt (2026-12-12): Mini-Musikvideo aus eigener Aufnahme
- [x] Dritte Karte „Mini-Musikvideo 5:4“: Format → Aufnahme → Text → Video; Aufnahme läuft durch denselben Text-Weg wie Songs
- [x] `mini_plan()`: Schnitt nur zwischen Zeilen (Pausen, harte Bildschnitte = neuer Take), Ziel-Länge wechselt (15/18/21/24 s), „nur den besten“
- [x] `mini_crop()`: fester Ausschnitt nach dem Motiv (Hochkant → 5:4), Profil „Untertitel“ (Inter, Kante + Schatten, 92 % Höhe)
- [x] Optional Kino-Farben (Film-LUT „kino“ zu 70 % + Vignette)
- [ ] Mit echten Aufnahmen vom Nutzer prüfen: Länge der Clips, Ausschnitt bei Gesicht nah, Untertitel-Größe auf dem Handy
- [x] Untertitel nach 3 Beispielbildern: Klassisch (Netflix-artig), Kursiv gelb, Clean linksbündig
- [ ] Text nachträglich für alle Clips einer Aufnahme ändern (heute: Text-Schritt ändern → „Clips machen“ neu)

## v2.26 – erledigt (2026-12-11): „solche Textanzeigefehler darf es nicht geben“ + Beispielbilder für Schriften
- [x] Blocksatz-Fehler („doch du bist / ein profi“ bei Größe 60 %): Lücken bis 1,2 × Schriftgröße, letzte Zeile am Kastenrand.
      Jetzt: jede Zeile eigene Maske, Block = längste Zeile, Blocksatz nur bei kleinen Lücken, letzte Zeile bündig am Block
- [x] Blocksatz auf hellem Bild grau/blass: bekam nie einen Schatten (boost wurde ignoriert) → Schatten nach Lesbarkeit
- [x] 6 neue Profile (`CAP_PROF`): Röhre, Plakat, Sticker, Gotik, Mix, Digital – Schriften OFL aus dem Google-Fonts-Repo
- [x] Anzeige-Muster: Wort für Wort (echte Wortzeiten, sonst nach Wortlänge), Tippen, Pop, Flackern (ffconcat je Zeile)
- [x] Vorschau = Server-Bild aus `cap_image()` (`/api/capprev`), Stil-Kacheln ebenso – keine CSS-Nachbildung mehr
- [ ] Auf dem Mac prüfen: Schriften-Download der 6 neuen Schriften, Tempo der Vorschau beim Abspielen
- [ ] Ideen aus den Beispielbildern, noch offen: Text als Ausstanzung („COOL GIRL“), gedrehte Zeilen („HUMAN NEEDS HUMAN“), Treppe („i was created to“)

## v2.25 – erledigt (2026-12-11): Stimm-Trennung + Messung, ob sie hilft
- [x] Demucs htdemucs (84 MB) vor Whisper, ohne torchaudio (`demucs`/`openunmix`/`julius` mit `--no-deps`, Ersatz-Modul)
- [x] „🧪 Testen“ (Einstellungen): bis 3 Ausschnitte nur aus korrigierten Zeilen, mit/ohne Trennung, Wortfehler + Zeilenanfang + Zeit;
      Automatik schaltet nur an, wenn ≥ 10 % (oder ≥ 3 Wörter) weniger falsch. Ohne Test: aus.
- [ ] Auf dem Mac prüfen: Installation von Demucs mit Python 3.14, Laufzeit (hier 8–10 s für 17 s auf 4 CPU-Kernen), ggf. `mps`
- [ ] Ergebnis des Nutzer-Tests abwarten (im Bericht: „STIMM-TEST ERGEBNIS“)

## v2.24 – erledigt (2026-12-11): „bei den Lyrics muss ich immer noch viel Hand anlegen – Slang, Verständlichkeit“
- [x] 102 Korrekturen ausgewertet: fast jede einmalig → keine Ersetzungsliste, sondern Wortschatz (`lyric_lexicon`) als Whisper-`hotwords`
      + Schreibweise-Vorlage aus anderen Songs (`style_prompt`) für Songs ohne Gedächtnis
- [x] Stimme vom Beat trennen → v2.25
- [ ] Optional: „genau“-Modus mit large-v3 (statt turbo) – langsamer, bei Deutsch etwas besser

## v2.23 – erledigt (2026-12-10): „Reihenfolge und Sinnhaftigkeit – so würde ein Mensch nie entscheiden“
- [x] Szenen statt Einzelschnitt-Würfeln (`scene_blocks` → `scene_split`): gemessen (3 Clips, 3 Songs, 12 Läufe) Szenenwechsel
      Normal 9,9–11,2 → 4,7–5,2, schnelle Rückkehr (A-x-A mit x < 2 s) 3,9–4,7 → 0–0,1, kürzester Erstauftritt Ø 0,8–1,55 → 1,8–2,7 s
- [x] Clip 1 macht immer den Anfang (auch gegen Textzeilen-Wunsch), Hook darf dafür über einen Schnitt im Material
- [ ] Inhalt erkennen: Kamerafahrt/Bewegung (globale Bewegung: Zoom = Fahrt nach innen) → längere Szenen, nicht mitten in der Fahrt schneiden
- [ ] „cold“-Anfang (2–4 schnelle Teaser-Bilder) bei 3+ Clips seltener? Nutzer beobachten

## v2.22 – erledigt (2026-12-10), Bericht 21:58
- [x] Squash + Hochkant-Clip: in die Breite ziehen ((16/9 ÷ Seitenverhältnis)^0,8, 9:16 → ×2,5) statt 32-%-Streifen
- [x] ⏮ „ab Anfang“ je Clip (Einstellung beginnt bei 0 s, Rest des Clips dahinter)
- [x] Zeitleiste: Nachbarn werden kleiner, dann weggeschoben (zurückziehen stellt sie wieder her)
- [x] Text-Timing: Median deiner Korrekturen (aus 62 Korrekturen in den Berichten: +0,51 s) auf neue Erkennungen; Vorschau zieht
      `outputLatency` ab
- [x] Name „Reelation“ (Oberfläche, Fenster, App – alte App wird beim Update umbenannt)
- [ ] Unklar: „Clip, der dann schwarz-weiß wurde, 9:16 – nochmal neu mischen müssen“ (medival-knight 21:40) – Nutzer fragen, was nicht passte
- [ ] Auf dem Mac prüfen: Umbenennen der App + Dock-Eintrag, `outputLatency` in WKWebView

## v2.21 – erledigt (2026-12-10): „von Pexels direkt in den Ordner speichern, und er zeigt es an“
- [x] Ordner `~/Downloads/Reel-Clips` = Sammlung (alle 3 s abgeglichen), Reingezogenes landet dort, im Finder gelöscht = weg,
      neu Dazugekommenes wird ausgewählt; „Ordner öffnen“
- [ ] Auf dem Mac prüfen: Safari/Chrome-Download direkt in den Ordner (Safari legt erst `.download`-Pakete an – werden ignoriert)

## v2.20 – erledigt (2026-12-10), Nachricht vom 10.12.: „bei Pexels 10.000 Bentleys, aber API gesperrt“
- [x] pexels.com gibt keine neuen API-Schlüssel mehr aus („New API key issuance is currently paused“) – Pexels-Suche bleibt eingebaut
      für alle, die noch einen Schlüssel haben
- [x] Eigene Clips: hochladen/reinziehen, gespeichert in `eigene/`, Reihe „📁 Eigene Clips“, Begriff aus Dateiname oder Bild-KI, ✎/🗑
- [ ] Auf dem Mac prüfen: Ziehen aus dem Finder ins pywebview-Fenster (WKWebView) – sonst bleibt der Knopf
- [x] Ordner beobachten → v2.21

## v2.19 – erledigt (2026-12-09), aus dem Bericht vom 10.12. 00:26
- [x] Gestaucht gewählt, Look gewechselt → ungestaucht gesendet (Longboard): Stauch-Wahl bleibt beim Neu-Rendern, neue Videos
      starten mit der zuletzt gesendeten, Senden-Knopf nennt die Höhe
- [x] Verlauf zeigt gesendete Videos (iCloud) – abspielen, neu rendern, nochmal senden (→ `…_v2.mp4`, das alte bleibt)
- [x] Erster Schnitt = erster Clip der Auswahl (vorher bei „Normal“ mit kurzen Clips nur 7 %)
- [x] Text ↔ Bild: Wörter (übersetzt, `LYRIC_EN`) gegen Suchbegriff + Bilder je Clip (CLIP), Treffer 89–100 % statt 31–87 %
- [ ] Mit echtem Pixabay-Material prüfen, ob „Text ↔ Bild“ zu oft/zu selten greift (Log-Zeile „Text ↔ Bild: …“)
- [ ] `LYRIC_EN` aus den eigenen Songtexten erweitern (Slang, Marken)
- [ ] Bei kurzem Material kostet das Zuordnen etwas Schnitt-Qualität (plan_score „Hart“ 1,1 → 0,6 bei 8 s + 15 s)

## v2.18 – erledigt (2026-12-08), aus dem Bericht vom 08.12. 21:31
- [x] Nach dem Senden neu gerendert → wieder sendbar; „nochmal senden“ mit Bestätigung
- [x] Aufräumen: alte nicht gesendete Videos → Papierkorb, unbenutzte Clips/Zwischendateien weg, Speicher-Anzeige
- [x] Text kleiner, nach echter Schrift mittig, Kopierer lesbarer
- [ ] `to_trash()` auf dem Mac prüfen (NSFileManager braucht PyObjC – kommt mit pywebview; sonst ~/.Trash, sonst löschen)

## v2.17 – erledigt (2026-12-08), aus dem Bericht vom 08.12. 20:38
- [x] Look automatisch nach Material (Licht, Farbe, Haut, Ausfressen/Absaufen, CLIP-Inhalt, Ästhetik, Vorliebe, Abwechslung)
- [x] S/W-Look hatte Lila-Stich
- [x] Clip-Vorschauen schwarz (zu viele Video-Decoder) · Suche abbrechen · „Neues Video“ · Format oben sichtbar · Senden-Rückmeldung
- [x] Text in der TikTok/Reels-Sicherheitszone, etwas kleiner · „3you“ raus · Hinweistexte gekürzt
- [ ] Auto-Look auf echtem Pixabay-Material prüfen (im Container nur Internet-Archive-Clips) – Log-Zeile „Auto-Look:“ zeigt die Punkte
- [ ] Kino-Print hat durch `halation()` ohne rgb einen leichten Lila-Stich in den Schatten – Absicht? Nutzer fragen, bevor es geändert wird
- [ ] Look-Leiste: anzeigen, welcher Look automatisch gewählt wurde und warum

## v2.15 – erledigt (2026-12-08), aus dem Bericht vom 08.12. 19:15
- [x] Kamera folgt dem Motiv (`subject_track`) statt Zufallsstelle/Zufallsschwenk
- [x] Ranschnitte gegen A-B-A-B (`punch_split`)
- [x] 3 Text-Stile nach den Beispielbildern + Farbe „Auto“ (Weiß/Schwarz je Zeile)
- [x] 4 Looks (Digicam 2003, Kino-Print, Dusk, Schwarzweiß hart)
- [x] Auswahl ziehen, Suche bleibt, Welle zeigt Text, Ausschnitt ab 0:00
- [ ] Oberfläche insgesamt entschlacken („überladen, unintuitiv“) – braucht deine Vorgaben als Designer: was muss auf den ersten Blick da sein?
- [ ] Schnitt auf Aktion: Schnitt dahin legen, wo im Bild etwas passiert (Bewegungsspitzen), nicht nur auf den Schlag
- [ ] Motiv-Erkennung ist eine Heuristik (kein KI-Detektor) – bei Gruppen/Totalen auf dem Mac prüfen, sonst Personen-Detektor (z. B. YOLO) nachrüsten
- [ ] Kopierer-Stil: Schlieren evtl. kräftiger/gröber? Marker-Schrift auf echten Videos prüfen

## v2.14 – erledigt (2026-12-07), aus dem Bericht vom 08.12. 00:22
- [x] „Schrift nicht VHS“: kräftige Farbränder, Schlieren, Zeilen; Auto-Kontrast bei VHS dezenter; Vorschau gleich
- [x] Neuer Text-Stil „Raster“ (Pixel/LED-Wand) – Nutzerwunsch „aufgerastert“
- [x] Hook 7,7 s nach „Nachbar läuft länger“ → Hook max. 5 s, Einstellungen max. 5,5 s
- [ ] Beobachten: Raster mit Anton/Bebas noch lesbar? Sonst Schrift beim Raster automatisch breiter wählen

## v2.13 – erledigt (2026-12-07), aus dem Bericht vom 07.12. 01:43
- [x] „Ein Video nach dem anderen ein paar Sekunden – nicht mal cutten“: Rhythmus in Pulsen/Phrasen statt Takten (Normal ≈ 1,7 s)
- [x] Hart mit 2–3 Clips sauber (vorher viele Mini-Fenster, schlechte Bewertung), Hook max. 4,8 s
- [ ] Nächster Schritt: Song-Energie je Phrase messen (lauter/dichter → mehr Schnitte, ruhige Stellen → halten)
- [ ] Beobachten: wirkt Normal jetzt zu hektisch? → `ASL_TARGET`/`PHRASES` anpassen

## v2.12 – erledigt (2026-12-06), aus dem Bericht vom 06.12. 23:51
- [x] „Erste Runde brutal nice“: erste Fassung alter Videos (vor v2.10) aus log.txt bildgleich nachbauen („↶ Frühere Fassungen“ → „Erste“)
- [x] Gestauchte Videos (`_squash408`) bekamen im Fingerabdruck keine Schnitte/Hook/Look → `rec_name()`
- [x] Log: Look-Vorschau-Kacheln (▶/⏸ lp_*) nicht mehr protokollieren; TAKT ERKANNT zeigt Raster-BPM statt Rohwert
- [ ] Beobachten: „Himmel wieder zu Rot“ – Roh 230,8 BPM, Raster 62,5, Browser 125 → evtl. halbes Tempo (Schnitte trotzdem auf Schlägen)

## v2.11 – erledigt (2026-12-06): Statistik aus Screenshots
- [x] Fingerabdruck je gesendetem Video (`statistik/fp/`), auch nachträglich für Videos, die noch in iCloud „clip transfer“ liegen
- [x] Screenshots (Instagram Insights + Dashboard-Liste, TikTok Analyse) reinziehen / ⌘V / iCloud „clip transfer/Zahlen“
- [x] Zahlen, Übersprungen-Rate, Quellen, Zuschauer-Kurve auslesen; Zuordnung per Vorschaubild + Länge + Text + Datum, Prüfansicht
- [x] Statistik-Seite: Karten je Video mit Kurve über Hook/Schnitten/Text, größter Absprung, Tabellen „was die ersten 3 s hält“
- [x] Lernen pro Plattform gegen eigenes Mittel (fließt wie bisher über `perf_factor` in Anfang/Hook-Kamera/Look)
- [ ] Auf dem Mac prüfen: Apple-Vision-OCR (pyobjc-Installation), echte Screenshots (Dunkelmodus, andere iPhone-Größen,
      englische Oberfläche) – nach dem ersten Import Bericht schicken, `shots_md()` zeigt die gelesenen Rohdaten
- [ ] Parser an echten Screenshots nachschärfen (Beschriftungen, Kurvenfarbe, Listen-Layout TikTok)
- [ ] Vielleicht: YouTube Shorts, CSV-Export von Meta Business Suite / TikTok-Daten-Download als zweiter Weg

## v2.10 – erledigt (2026-12-06): Frühere Fassungen
- [x] „Erste Runde brutal nice, Modus gewechselt, zurück – Cutting und Effekte ganz anders“ → jede Fassung (Rezept: Schnitte,
      Seed, Look) kommt vor dem Neu-Rendern in `tmp/hist_<video>.json` (max. 8). „↶ Frühere Fassungen“ holt sie 1:1 zurück;
      Schnitt-Stil wechseln und zurück = gemerkte Schnitte (neu würfeln nur mit 🎲 Neu mischen)
- [x] Bug: erster Look-Wechsel änderte Übergänge/Akzente, obwohl der Seed gleich blieb (`match_order` verbrauchte `rnd` nur beim
      ersten Rendern, `avoid` nur beim ersten Rendern) → eigener Zufall fürs Tauschen, `avoid` im Rezept (`o._avoid`)
- [x] Text-Seed `hash(stamp)` war pro Programmstart anders → `zlib.crc32`
- [x] Bericht für Claude: 1500 statt 400 Log-Zeilen
- Hinweis: Videos von vor v2.10 haben beim ersten Look-Wechsel noch die alte Abweichung (Rezept kennt `_avoid` nicht)

## v2.9 – erledigt (2026-12-06): Look-Bereich zum Ausprobieren
- [x] „Organisch – ich check nicht, was da anders ist, zu unbearbeitet, wenigstens Vignette“ → neu als **Super 8** (warm, angehobenes
      Schwarz, Korn 22, Vignette PI/3,4, Helligkeits-Pumpen, warmer Lichthof). Schlüssel bleibt `organic` (alte Rezepte)
- [x] Bug gefunden: `halation()` mit Färbung mischt RGB-Schein in YUV-Ebenen (→ Magenta). Neon Noir/Infrarot/Kunstlicht sind so
      abgestimmt und bleiben; neue Looks nehmen `rgb=True`
- [x] „Look-Bereich bissl viel – rumprobieren, was zur Footy passt; vorher Text weiß/flackern festlegen“ → Seitenleiste: 1 · Text
      (Schnell-Stile, nur Stil, `/api/refinish`), 2 · Look als bewegte Vorschau (2,5 s, Viertel-Auflösung, < 4 s für alle 8),
      antippen = große Vorschau, nochmal/„Nehmen“ = neu rendern
- [ ] Vorschau mit Text drauf (jetzt ohne Text)?

## v2.8 – erledigt (2026-12-06), aus dem Bericht vom 06.12. 20:16
- [x] „Erster Versuch dümmer geschnitten als vorher, zweiter deutlich besser – Glücksspiel“ → `plan_best()`: 6 Schnittpläne,
      schnell durchgerechnet, bewertet (`plan_score`), der beste geht weiter. Auch bei „Neu mischen“
- [x] Schein-Schnitte (Clip läuft nahtlos weiter, nur Kamera ruckt) → werden zu einer Einstellung zusammengelegt, auch nach dem Hook
- [x] Wenig Material (10 s + 16 s für 20,6 s): ein Tempo für alle (×0,8) statt einzelne Einstellungen bis ×0,55
      → Test dein Fall: Schein-Schnitte 138 → 0, Videos mit ungleichem Tempo 102 → 0 (von 120)
- [x] „Organischen Look mach ich immer weg“ → zuletzt gewählter/gesendeter Look ist beim nächsten Video eingestellt (`remember_look`)
- [x] Leertaste: spielt, was im Schritt zu sehen ist (Song-Ausschnitt / Text-Vorschau / Video), in „Clips“ nichts
- [ ] Weiter: „wie der wählt was wann wie kommt“ – Bewertung ist noch eine Faustregel. Nächster Schritt: aus deinen 👍/👎/Gesendet
      lernen, welche Pläne gut ankommen (Schnittlängen, Anfang, Übergänge), und `plan_score` danach gewichten
- [x] Organisch-Look überarbeitet → v2.9 „Super 8“

## v2.7 – erledigt (2026-12-06), aus dem Bericht vom 06.12. 18:13
- [x] „Zeigt beim ersten Schnitt das gleiche Video ein paar Sekunden später – macht keinen Sinn, wirkt KI“ + „Neu mischen hat's
      noch mehr verkackt“ → Schlussschritt `keep_sequence()` am Ende von `unique_windows()`: nie derselbe Clip direkt
      hintereinander (außer nahtlos weiterlaufend oder mit hartem Schnitt im Material dazwischen), Clips vorwärts durch die Zeit
- [x] Planer: absichtliche „Sprünge“/Stotterer im selben Clip nur noch bei genau einem Clip
- [x] `match_order()` (läuft bei „Neu mischen“) tauscht nicht mehr innerhalb eines Clips und macht keine Rücksprünge
- [x] Test (300 Läufe, ganze Kette inkl. Hook/Feinschliff/Match-Cuts): 2 Clips 10–16 s → 113 → ~6 Videos mit Clip doppelt;
      2 Clips 15–30 s und 3 Clips 12–40 s → 0. Rücksprünge in der Zeit nur noch um den Hook herum (er ist die beste Stelle)
- [x] `relook` stürzte bei unbekanntem Schnitt-Namen im Rezept ab → fällt auf „Normal“ zurück
- [ ] Auf dem Mac prüfen: fühlt sich das Abwechseln jetzt „von Hand geschnitten“ an? Nahtloses Weiterlaufen bei knappem Material ok?

## v2.6 – erledigt (2026-12-06), aus dem Bericht vom 06.12. 17:53
- [x] Neu rendern nach dem Senden ohne Text → Export behält die Text-/Stil-Datei (`keep_meta`)
- [x] „Am Ende wiederholt sich bisschen“ (2 Clips 16 s + 10 s für 20,6 s: „1 ließ sich nicht trennen“) → `pack_all()`
- [x] Repo ist öffentlich, `raw.githubusercontent.com/…/main/src/reelgen.py` liefert 200 (2.5 kam noch per App-Install)
- [ ] Auf dem Mac: 2.6 ist das erste Update, das die App selbst von GitHub holt – kommt der „⬆ Update“-Knopf?
- [ ] Weiter beobachten: Wiederholung über mehrere Videos hinweg (gleiche Clips in Folge-Videos)?

## v2.5 – erledigt (2026-12-06): Updates automatisch von GitHub
- [x] App lädt neue Versionen von `main` (geprüft: Version, vollständig, kompiliert), Knopf „⬆ Update“ + „Jetzt neu starten“,
      ⚙️ → Updates → „Jetzt nach Updates schauen“. Downloads-Ordner bleibt als Notweg
- [x] Repo auf „Public“ gestellt
- [ ] Auf dem Mac: 2.5 einmal von Hand installieren, danach die nächste Version über den Knopf holen

## v2.4 – erledigt (2026-12-06), aus dem Bericht vom 06.12. 16:21
- [x] **Bug seit v2.1:** Textzeilen in fester Farbe waren unsichtbar (nur Flash ging) – eine einzelne PNG-Eingabe
      mit `eof_action=pass` war nach dem ersten Bild zu Ende. Jetzt jede Zeile `-loop 1 -framerate 30 -t` + `setpts`
- [x] Lo-Fi lief über den Text (Schrift wurde matschig) → Lo-Fi jetzt vor dem Text
- [x] **Takt „250 BPM“** bei einem 130-BPM-Song: Beat This! lieferte Zwischenschläge. `steady_beats()` legt ein festes
      Raster (häufigster Schlagabstand, folgt Tempo-Schwankungen zu 70 %), Downbeats = jeder 4. mit bester Phase
- [x] **Gleiche Einstellung doppelt** im selben Video: `unique_windows()` verteilt die Stellen pro Quelle ohne Überschneidung
      (Platz-Suche mit Strafe für Zerstückeln, Umpacken, andere Quelle, etwas langsamer, zur Not mit Nachbar verschmelzen).
      Tests: 2 Clips eng → 2 % Rest-Überschneidung (vorher 24 %), normal 0
- [x] **Suchvorschläge** (Datamuse lieferte Wort-Salat): `IDEA_THEMES` (13 Themen, deutsch+englisch → kuratierte
      Bildbegriffe) + Tags der Treffer, mit CLIP nach Nähe sortiert (CSLS gegen „Hub“-Wörter, Vielfalt per MMR).
      0 Treffer (z. B. „Streetrace“) → ähnlicher Begriff wird automatisch gesucht
- [x] **Erste Clips zufällig:** Rang aus der Quelle (`rk`) zählt mit, CLIP sortiert die ersten 32 Treffer vor der Anzeige
      (synchron), stärkere Gewichte für Begriffsnähe, weniger Zufall (0,82–1,18)
- [x] **Neon-Röhre** (`CAP_LOOKS` „neon“): fast weißer Kern, farbiger Schein in 3 Radien; Neon-Palette richtig knallig.
      **Flackern** (`flicker_offs()`, `capAnim`): zündet mit kurzem Zucken (≤ 0,25 s, kurze Zeilen nur 2 Bilder),
      dann ab und zu Aussetzer; max. 3/s (WCAG 2.3.1)
- [x] **Looks** 12 → 8: Organisch, Dusk, Kino-Print, VHS + Neon Noir, Schwarzweiß hart, Infrarot, Digicam 2003.
      Alte Looks rendern weiter (alte Rezepte); Mix wählt aus `MIX_LOOKS`. Look-Kacheln gleich breit
- [ ] Auf dem Mac: Neon flackernd mit echtem Song – zu viel/zu wenig? Infrarot/Digicam auf Nacht-Material ansehen
- [ ] Auf dem Mac: Vorschläge für deine echten Begriffe (Streetrace, Kambodscha …) – passt die Auswahl?
- [ ] Pixabay-Rang konnte im Container nicht getestet werden (kein Schlüssel) – auf dem Mac prüfen, ob die ersten
      Clips jetzt passen

## v2.3 – erledigt (2026-12-06): „man kann den Text kaum lesen“ + Ideen 2–6, 8
- [x] Lesbarkeit: `CAP_BASE` 0,08 → 0,1, kurze Zeilen wachsen bis ~halbe Bildbreite (max. +30 %), Bebas ×1,1.
      Auto-Kontrast: `bg_frames()` liest das Video 54 px breit bei 3 fps, `legibility_boost()` misst pro Zeile das
      WCAG-Kontrastverhältnis Schrift ↔ Bild direkt unter/neben den Buchstaben + Unruhe → Halo (aufgedickt + weich)
      und ab 0,4 weiche Abdunklung. Flash-Grundfarbe heller (`#ff62b4`, die `hue`-Drehung hält die Helligkeit).
      UI „Lesbarkeit“: Auto / Immer / Aus
- [x] Film-LUTs (`film_lut()`, .cube 33³ selbst berechnet): Kino-Print, Portrait-Film, Kunstlicht 800, Bleichbad
      + Halation (`halation()`), in `PICK_LOOKS` und `EDGE_BY_LOOK`
- [x] Farbabgleich (`color_stats()`, `match_grades()`): gewichteter Median aller Einstellungen als Ziel, 60 % Annäherung,
      Kanal-Verstärkung ±10 %, eq Kontrast/Helligkeit; Schwarzweiß wird nicht eingefärbt. Schalter „Farben angleichen“
- [x] Tempo-Rampen (`plan_ramps()`, `ramp_filters()`): vor dem Drop beschleunigen (×2,6–3,6 auf 1–2 Schlägen),
      danach evtl. abbremsen; setpts mit umgekehrter quadratischer Kurve + `tmix` im schnellen Teil
- [x] Match-Cuts (`motion_profile()`, `match_order()`): Hauptbewegung am Anfang/Ende jeder Einstellung (Verschiebung
      mit Sub-Pixel, 0,3 s Abstand), gleich lange Einstellungen werden getauscht, ruhige Einstellungen bekommen die
      Kamerarichtung der vorigen, Reißschwenk folgt der Bewegung, Bewegungs-Clips nie rückwärts
- [x] Bild-KI CLIP ViT-B/32 in reinem PyTorch (`Clip`, `ClipTokenizer`) – gegen transformers geprüft: Abweichung 0,0,
      Tokenizer identisch. LAION-Ästhetik-Kopf. Ganzer Clip wird gescannt (`clip_scan()`), schlechte Stellen
      (Text/Abspann/Screenshot/Schwarz) zählen in `act` als tot; Hook-Wahl mit Ästhetik + Begriffsnähe; Vorschaubilder
      der Treffer werden vor dem Laden geprüft (außer Archiv: dort ist das Vorschaubild oft die Titelkarte) und für
      die Clip-Reihen vorsortiert (`clipscores.json`). Prompts an echtem Archiv-Material abgestimmt (Anime-Figuren ≠ Logo)
- [x] Lange Archivfilme: nur im gemessenen Teil (erste 300 s) schneiden – vorher landeten Einstellungen blind im Abspann
- [x] Clips, die fast nur aus Text/Abspann bestehen (`clean` < 0,35), werden gegen Reserve-Treffer getauscht (max. 3)
      oder weggelassen; reiner Abspann/Schwarzbild (≤ 0,15) fliegt auch raus, wenn nur ein guter Clip bleibt
- [x] Scan-Zeitachse korrigiert: `fps` + `-ss` lieferte Bilder eine halbe Lücke zu spät → Text wurde neben die echte
      Stelle gelegt (nachgemessen, jetzt ohne `-ss`)
- [x] Prompts an 54 von Hand beschrifteten Bildern abgestimmt (13 → 6 Fehler): Wochenschau/Lehrfilm/50er-Zeichentrick
      galten als „Bildschirmaufnahme“ → „historical photo“, „crowd of people“, „old educational film“
- [x] Verworfen: genau den 9:16-Ausschnitt prüfen (gekachelt, gestaucht, aufgefüllt) – viele Fehlalarme (Parade,
      Maskottchen); das quadratische Mittelstück ist bei ViT-B/32 am zuverlässigsten
- [x] 📊 Echte Zahlen (`stats.json`, `/api/stats`): Leistung = log2(Aufrufe/Median) + ½·log2(Interaktion/Median),
      Lernsignal ×1,2 (nur Differenz), Merkmals-Tabelle (`perf_table()`), wirkt auf Anfang/Hook-Kamera (`perf_factor`)
      und über `learn_video` auf Look/Schnitt
- [ ] Auf dem Mac: CLIP-Download (600 MB) + Tempo auf Apple Silicon; Zahlen von 3–5 Videos eintragen und 🧠 ansehen
- [ ] Mit echten Songs: Tempo-Rampe in den Drop – zu viel/zu wenig? Farbabgleich zu stark/schwach?
- [ ] Bekannte Grenze: kleine Schrift am Rand (Bauchbinden, Karaoke-Zeile „♪ La la la“, eingebrannter Timecode)
      erkennt CLIP auf 224 px nicht sicher. Nächster Schritt: Texterkennung mit Apple Vision (`VNRecognizeTextRequest`
      über PyObjC, ist auf dem Mac schon da) nur im sichtbaren 9:16-Streifen, ein paar Bilder pro Einstellung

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
- [x] Dock-Symbol/Name: zeigte „Python“ → v2.53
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

## v2.39 (2026-12-17)
- [x] Startseite: Formate als Bilder in echter Form, großes Icon zeigt beim Drüberfahren das Format
- [x] Squash-Icon ohne rätselhaften Balken
- [x] Erklärtexte überall gekürzt
- [x] Mini-Musikvideo mit allen Text-Stilen
- [ ] Auf dem Mac prüfen: Startseite in kleinem Fenster, Mini mit Vollschreiben/Plakat

## v2.40 (2026-12-17)
- [x] Vollschreiben mittig, riesige kurze Zeilen, stärkere Größen-Schwankung
- [x] Text-Vorschau beim Abspielen lädt vorab (hing)
- [ ] Auf dem Mac prüfen: Vorschau beim Abspielen in WebKit, Vollschreiben 9:16 mit riesigen Zeilen

## v2.41 (2026-12-18)
- [x] Mini: Schnittplatz mit Quelle + Timeline (picken, reinziehen, teilen, umordnen, trimmen, löschen), Klick = Spulen
- [x] Zuschnitt an allen Ecken und Kanten
- [x] Effekte mit Personen-Maske (5 Modi, ganz oder nur ein Stück, Standbild-Vorschau)
- [ ] Auf dem Mac prüfen: Tempo der Effekte (MPS), Personen-Erkennung bei Bildschirmaufnahme/Facecam, Ziehen in WebKit
- [ ] Effekte: Farbe wählbar, Vorschau als kurzes Video statt Standbild, Apple Vision als genauere Maske (Haare, Finger)
- [ ] „zwischen drin ein komischer Cut“ (bridge_20261218-183603) noch nicht angeschaut

## v2.42 (2026-12-18)
- [x] Effekte je Stück (mehrere Stellen), Farben, weicher/harter Übergang, Maske genauer
- [x] Rahmen neigen, Spielkopf greifen/Mausrad spult
- [x] Zurück während des Bauens bricht ab
- [x] Neigung: Rahmen automatisch so klein halten, dass keine schwarzen Ecken entstehen (v2.47)
- [ ] Maske noch feiner (Finger): Apple Vision `VNGeneratePersonSegmentationRequest` auf dem Mac ausprobieren

## v2.43 (2026-12-19)
- [x] Text: laufende Zeile in der Liste markiert + Liste läuft mit (war seit v2.40 kaputt)
- [x] Eigene Clips: „↻ Neu laden“
- [x] Auto-Look: S/W nur noch bei wirklich farblosem Material, knapp nie S/W, gleich ersetzte Looks seltener
- [x] Suche: wenig Treffer → automatisch allgemeiner (Modell → Marke → Kategorie)
- [ ] Weitere freie Quellen für Autos/Luxus prüfen (Mixkit, Coverr – nur mit offizieller API/Lizenz, kein Scrapen)
- [ ] Auf dem Mac prüfen: Mitlaufen in WKWebView (weiches Scrollen), Neu laden mit Safari-Downloads (.download-Bundle)

## v2.44 (2026-12-19)
- [x] Text-Stil Collage (verstreut, dunkelrot, weich, jedes 2.–3. Wort anders animiert)
- [ ] Collage: Rendern dauert länger als andere Stile (Vollbild je Animationsbild) – auf dem Mac messen
- [ ] Collage: Wörter nicht über Gesichter legen (Personen-Maske aus den Effekten nutzen)

## v2.45 (2026-12-20)
- [x] Text füllt Querformate (Blockbreite, Wörter je Zeile, Größe nach Seitenverhältnis)
- [x] Plakat: Umlaut-Punkte bei Versalien sichtbar
- [ ] Hochformat: Text-Größe je Stil nach deinen Einstellungen lernen (du stellst Blocksatz/Marker oft auf 60–75 %)

## v2.46 (2026-12-20)
- [x] Satzspiegel für alle Text-Stile: seitlich Abstand (App-Knöpfe), oben/unten knapp
- [ ] Auf dem Handy prüfen: rechte Knopfleiste bei Reels/TikTok gegen 10 % Rand

## v2.47 – erledigt (2026-12-22), aus dem Bericht vom 22.12. 19:22 („Cutting wie bei Premiere“)
- [x] Mini: ganzes Video auf V1, Löschen rückt nach und läuft weiter, kein graues Feld, fester Maßstab beim Ziehen
- [x] V2 über V1, Klinge/Auswahl, Q/W, ⌘X/C/V, ⌥-Kopie, Einrasten, Zoom + Balken, Ablage „Rausgeschnitten“, Effekte je Stück auf beiden Spuren
- [x] Probe ohne Ruckler am Schnitt (zwei Video-Ebenen), Ton startet mit dem Bild
- [x] Drehen wie Apple Fotos (Gradrad, Rahmen gerade, Video dreht sich mit, keine schwarzen Ecken)
- [ ] Auf dem Mac prüfen: Umschalten der zwei Video-Ebenen in WebKit, Zoom mit zwei Fingern, ⌘X/⌘C/⌘V im App-Fenster
- [ ] Mehrere Stücke auf einmal auswählen (⇧-Klick), Schnittkante zwischen zwei Stücken rollen
- [ ] Mehrere Aufnahmen auf einer Timeline (bisher genau ein Video)

## v2.48 – erledigt (2026-12-22), aus dem Bericht vom 22.12. 19:57 + Bildern aus deinem Clip
- [x] Personen-Erkennung neu (Robust Video Matting), Ersatzweg DeepLab
- [x] Glitzer als Galaxie, Nachzieher in den Farben der Szene, Strahlen; Schattenriss + Doppelbild raus
- [x] Oberfläche: Mitte nachgemessen, leere Kachel „Vollschreiben“, Fehler-Log ohne ResizeObserver
- [ ] Auf dem Mac prüfen: onnxruntime mit Python 3.14, Renderzeit der Effekte (Container ~0,6 s je Bild)
- [ ] Erkennung: helles Hemd vor heller Wand, mehrere Personen im Bild

## v2.49 – erledigt (2026-12-22), aus der Nachricht vom 22.12. („mehr Übergänge“, „Cuts springen“, „Text hängt“, „ein Wort zu früh oder zu spät“)
- [x] Übergänge Flackern, Scan, Glitch mit kurzer Vorschau
- [x] Mini-Schnitte bildgenau, Bildrate der Aufnahme bleibt; Farben + letztes Bild nach dem Effekt-Durchlauf richtig
- [x] Text-Hänger in der Vorschau (Wortzeiten relativ zur Zeile), Textbilder im Bild-Schritt vorab geladen
- [x] „Timing neu“ (Forced Alignment mit Whisper), Wortzeiten im Song-Gedächtnis, Wort in Nachbarzeile schieben, ⇧-Ziehen
- [x] „Wie ich schreibe“: Zeilenlänge + Flow-Raster
- [x] Durchgang durch alle Seiten: Icons, Abstände, falsch sichtbare Knöpfe
- [ ] Am echten Rap prüfen: trifft „Timing neu“ auch bei schnellen Stellen? (bisher nur mit künstlicher Stimme gemessen)
- [ ] Auf dem Mac: Dauer von „Timing neu“, Übergangs-Vorschau (animiertes WebP) im App-Fenster
- [ ] Video aus dem Verlauf öffnen: Schrittleiste zeigt noch den zuletzt benutzten Modus statt den des Videos

## v2.50 – Umbau (2026-12-24)
- [x] Code in Bereiche aufgeteilt (`src/teile`, `src/seite`), `scripts/bauen.py` setzt die Update-Datei zusammen
- [x] Kern des neuen Bildmotors + Test in den Einstellungen
- [x] Bericht vom Mac (24.12., M1 Max): 10× schneller als nötig, kein Bild ausgelassen, Export = Vorschau (0,6–0,7/255)
- [x] Schritt 3 (v2.51): Mini-Schnittplatz auf den neuen Motor (Vorschau = Export). Text als fertige Bilder vom Server, Personen-Maske einmal rechnen und als
      Maske mitgeben, Effekte einzeln als Shader; alter Weg bleibt, bis jeder Effekt mindestens so gut aussieht (Leuchten/Wärmebild nicht verändern)
- [ ] Schritt 4: Squash und Video + Text nachziehen (Looks, Übergänge)
- [ ] Schritt 5: volle Menüleiste, Installation ohne extra Python (Dock, Name, Symbol: v2.53)
- [x] Export des neuen Motors: Farbbereich „begrenzt“ (eigene YUV-Umrechnung, einmal je Rechner geprüft, sonst „voll“)
- [ ] **v2.51 auf dem Mac prüfen** (WebKit, hier nicht testbar): Bericht → „Neuer Bildmotor im Einsatz“ – Tempo, Rückfälle, `gemalt/weg/leer` beim Abspielen, `farben`
- [ ] Danach: alten Weg im Mini entfernen (zwei `<video>`, `/api/fxprev`), wenn er eine Weile nicht mehr gebraucht wurde

## v2.52 – erledigt (2026-12-24), aus dem Bericht vom 24.12. 03:17
- [x] Zeilen-Rand ziehen lässt die Wörter auf der Stimme; kein Bild ohne Text beim Zeilenwechsel; letztes Wort lang genug
- [x] Wörter nach Pausen nicht mehr zu früh, Wiederholungs-Schleifen raus, Dazulernen der Zeit neu, „Text ins Video“
- [ ] An echtem Rap messen (Song-Ausschnitt vom Nutzer) – Zeiten und ob ein größeres Erkennungs-Modell weniger Wörter falsch hat
- [x] `TON-VERSATZ` (Bericht 25.12.): 0,016 s + 0,003 s Puffer → unauffällig, daran liegt es nicht
- [ ] Mini auf dem neuen Bildmotor: Rückmeldung vom Mac steht noch aus; danach Squash und Video + Text umstellen

## v2.53 – erledigt (2026-12-25), aus dem Bericht vom 25.12. 00:39
- [x] Zeilen legen sich in allen Modi von selbst auf den Ton (Öffnen, Ziehen, Tippen, vor jedem Bauen); Striche nur, wo die Wörter wirklich kommen
- [x] Von Hand gesetzte Zeilen bleiben stehen, Wörter darin werden gesammelt in einem Durchgang gelegt
- [x] Pausen mit lauter Musik zählen nicht mehr als gezogenes Wort
- [x] App-Hülle: läuft als „Reelation“ statt „Python“, neues Symbol, deutsches Menü, Rückfall auf den alten Start
- [ ] **Auf dem Mac prüfen:** Bericht → „START v… (App als Reelation)“ oder „App-Hülle: …“; Dock, Rechte-Fragen (Downloads, iCloud), Einstellungen übernommen?
- [ ] Trefferquote des Timings an echtem Rap (bisher nur künstliche Stimme + 11 Anfänge aus dem Bericht)

## v2.54 – erledigt (2026-12-25)
- [x] Text-Vorschau = Video bei jedem Stil (ein Seitenplan für Vollschreiben/Collage, übrige Stile in Videogröße gerechnet)
- [x] Neuer Untertitel „Kassette“ (Magenta, Videoband)
- [ ] Farbe „Auto“: Vorschau kennt den Hintergrund nicht (löst sich, wenn „Video + Text“ auf dem neuen Bildmotor läuft)

## v2.55 – erledigt (2026-12-25): Mini-Schnittplatz mit mehreren Clips
- [x] Beliebig viele Videos, Leiste mit Nummern, je Clip eigener Zuschnitt/Neigung, ein Format für alle
- [x] Stellen raussuchen: Clip öffnen, drüberziehen, sammeln, daraus schneiden („Alle rein“ der Reihe nach)
- [x] Tasten 1–9 wechseln am Spielkopf, auch beim Abspielen
- [x] Passend legen nur, wenn der Song im Ton des Clips mitläuft – sonst bestimmst du
- [ ] Auf dem Mac prüfen: Tempo mit 3+ Clips in 4K, Wechsel beim Abspielen

## Plan ab 25.12.2026 (aus drei Recherchen, Begründung und Quellen in `docs/RECHERCHE.md`)
**1 – Sicherheitsnetz** – vom Nutzer gestrichen (25.12.2026). Nicht wieder vorschlagen.

**2 – Schneller zum fertigen Video (merkst du jeden Tag)**
- [x] Eine Einstellung austauschen: 3–4 gleich lange Vorschläge direkt an der Stelle, der Rest bleibt; Inhalt im Stück verschieben (Slip)
- [x] „Weitermachen“ auf der Startseite (Song, Stelle, Schritt); „Gleicher Song, nächste Stelle“
- [x] Eine Textzeile in Schleife und langsamer hören; Erkennung startet schon im Song-Schritt

**3 – Text genauer**
- [x] Eigene Gesangsspur (Acapella) dazulegen → Erkennung und Timing laufen darauf
- [x] Größeres Modell (large-v2, rund 3,1 GB) im Selbst-Test gegen das jetzige – nur übernehmen, wenn messbar besser
- [x] Unsichere Wörter markieren

**4 – „Video + Text“: Vorschau = Video auch dort**
- [x] Gemischte Lösung: ffmpeg baut das Bild wie bisher, der neue Motor zeigt den Text live darüber. Kein kompletter Umzug (hoher Aufwand, wenig Gewinn)
- [x] Motor härten: Bilder nach Zeitstempel sortieren, Decoder bei kleinen Sprüngen weiterbenutzen

**5 – Kleine Versuche**
- [x] Anzeige „Mitlesen“ (ganze Zeile blass, gesungene Wörter voll). Wortgröße nach Lautstärke weggelassen: Die Seiten hängen seit v2.54 bewusst nur am Text, sonst ändert jedes Verschieben die Anordnung
- [x] Szenenlänge nach Energie im Song

**Bewusst nicht:** Text automatisch von einer Sprach-KI „verbessern“ lassen, eigenes Modell trainieren, SAM2Matting (nicht frei nutzbar), Umzug auf Swift, Vecteezy/Storyblocks/Videvo/Mixkit.
**Vom Nutzer abgelehnt:** Coverr.
**Nach v2.56 auf dem Mac prüfen:** Text live über dem Bild beim Abspielen, Einstellung tauschen (Ton/Bild am Übergang), Erkennung vorab (merkt man den Lüfter?), „MODELL-TEST ERGEBNIS“ und „SONG-ENERGIE“ im Bericht, Gesangsspur mit echter Aufnahme.

## v2.57 – erledigt (2026-12-25), aus dem Bericht vom 25.12. 05:10
- [x] Tippen wie von Hand mit Vertippern, schneller bei schnellen Stellen; gleiche Vertipper in Vorschau und Video
- [x] iPhone-HDR (HLG/PQ) mit eigener Farbtabelle, alte eigene Clips rechnen sich einmal neu
- [x] „Quelle“-Link bei eigenen Clips weg; abgebrochene Stimm-Trennung steht nicht mehr als Fehler im Log
- [ ] Auf dem Mac prüfen: Farben an einer echten iPhone-Aufnahme (Dolby Vision 8.4), Dauer bei 4K
- [ ] Tippen auch in Vollschreiben?

## v2.58 – erledigt (2026-12-25), aus dem Bericht vom 25.12. 05:35
- [x] iPhone-HDR überbelichtet: Kurve an echten Clips neu bestimmt
- [x] Gefilmte Zooms erkennen und ganz zeigen
- [ ] Zoom auf den Drop oder einen starken Schlag legen
- [ ] Zoom auch im Mini-Musikvideo berücksichtigen (dort gilt er noch als Bildschnitt)

## v2.59 – erledigt (2026-12-25), aus dem Bericht vom 25.12. 06:48
- [x] Zoom auch bei „Neu mischen“ und neuem Schnitt, auch bei wenig Material
- [x] Laufende Erkennung übernehmen statt neu starten
- [x] Rendern wartet auf neu gerechnete iPhone-Clips
- [x] Auf dem Mac geprüft: „Kamera-Zoom erkannt“ im Bericht, Zoom ganz im Video

## v2.60 – erledigt (2026-12-25)
- [x] Knopf „Pexels ↗“ in der Clip-Suche: Suchbegriff im Standardbrowser bei Pexels öffnen (ab 15 s)
- [ ] Auf dem Mac prüfen: öffnet sich der Standardbrowser?

## v2.61 – erledigt (2026-12-25)
- [x] Selbst-Test nur in Pausen, macht nach Unterbrechung weiter
- [x] Zoom-Suche nur bei eigenen Clips
- [ ] Auf dem Mac prüfen: „SELBST-TEST macht weiter“ und „MODELL-TEST ERGEBNIS“ im Bericht

## v2.62 – erledigt (2026-12-25)
- [x] Logo lädt sich unregelmäßig auf, Licht zieht durch; sanfte Bewegung in der ganzen App, abschaltbar
- [x] Film-LUT: mehrere Schnitte schrieben beim allerersten Mal dieselbe Zwischendatei → Abbruch
- [ ] Auf dem Mac prüfen: Abstand und Stärke des Logos, läuft alles flüssig?

## v2.74 – Datamosh neu (2026-12-26)
- [x] Gleiche Technik wie supermosh (H.264), nur zwischen verschiedenen Clips, Ende auf einem Schnitt
- [ ] Auf dem Mac ansehen; Tempo im Mini prüfen
- [x] Von Nino Filiu noch einbauen: Brechung, Dreiton, MotionCam (v2.75)
- [ ] Brechung, Bewegung, Dreiton auf dem Mac ansehen

## v2.73 – Riss, Lichtpunkte, Zeichen, Gravur (2026-12-25)
- [x] Effekte in Video + Text, Squash und Mini, Untertitel „Kursiv fein“
- [ ] Auf dem Mac ansehen: Tempo, Stärke, welche der vier bleiben
- [ ] Riss: Sieht eine Wand oder ein Berg fast so aus wie der Himmel, franst die Grenze aus
- [ ] Lichtpunkte: Personen könnten stehen bleiben, während die Welt vorbeifliegt (braucht die Personen-Maske, rechnet länger)

## v2.71 – Datamosh (2026-12-25)
- [x] Video + Text, Squash (am fertigen Video) und Mini (je Stück)
- [ ] Auf dem Mac ansehen: Stärke, Rechenzeit, Wirkung bei eigenen Aufnahmen

## v2.78 – Export in 5:4 nicht mehr verzerrt (2026-12-26)
- [x] `VideoFrame` ohne Füllbytes (`mmDicht`), Farbprobe mit krummer Breite, keine Look-Vorschau für Tech-Videos
- [ ] Auf dem Mac: Tech-Video und Mini in 5:4 ansehen

## v2.84 – Tech-Video von Grund auf neu (2026-12-27)
- [x] Strom, Raum, Spur, Midi-Art (elf Formen), Regler je Stil, Würfeln, eigene Farbe, mehrere Clips; alte Stile entfernt
- [ ] Auf dem Mac: läuft die Vorschau flüssig, stimmt das Bild in WebKit
- [ ] Einzelne Tonspuren vom Mac lesen (Pfade stehen in der Projektdatei), damit Stimme, 808 und Hats getrennt reagieren

## v2.83 – Tech-Video: Figur zum Songtext (2026-12-26)
- [x] 45 Figuren, Wahl aus Ausschnitt, dann ganzem Song und Titel, sonst Kristall je Song; Auswahl, Aus, Low-Poly/ASCII
- [ ] An seinen echten Songtexten prüfen, ob die Wortwahl passt, fehlende Wörter in `ST_FIG` ergänzen

## v2.82 – Tech-Video: Motive bis an den Rand (2026-12-26)
- [x] Saiten, Wellen, Ringe, Wolken laufen durch oder weich aus
- [ ] Motiv aus dem Songtext

## v2.81 – Tech-Video: ruhige Bewegung (2026-12-26)
- [x] Saiten, Wellen, Schrift, Ringe, Wolken: kein Schwingen über etwa 3 Hz, Linien in „Wellen“ stehen fest
- [ ] Gabriel: neues Beispiel ansehen

## v2.80 – Tech-Video: Stil „Wolken“ (2026-12-26)
- [x] Farbwolken je Ton, Text an der Linie, Palette „Licht“, alle Formate
- [x] „Sand“ raus, Datei wird gegen die Vorschau geprüft
- [ ] Bestätigung vom Mac: Vorschau und Video sauber und im Takt?
- [ ] Idee: weitere Szenen aus Zeichen für „Code“ (sein Fund ascii-magic.com, laut Seite MIT)

## v2.79 – Tech-Video: jeder Stil mit eigener Komposition (2026-12-26)
- [x] Text im Motiv (Saiten, Wellen, Schrift, Ringe, Sand), Name oben, Serifen-Kursive als zweite Schrift
- [ ] Rückmeldung von Gabriel, Tempo von „Sand“ auf dem Mac (im Container rund 100 ms je Bild)

## v2.77 – Tech-Video: sichere Zone, goldener Schnitt (2026-12-26)
- [x] Alle Stile außer „Code“ im sicheren Bereich, ein Motiv je Stil, Beschriftungen weg
- [ ] Mit einem echten Post prüfen, ob Text und Name neben den Knöpfen frei stehen
- [ ] Gabriel fragen: Soll einer der sechs Stile raus?

## v2.76 – Tech-Video: Stil „Code“ (2026-12-26)
- [x] Szene aus Zeichen, laufender Code, Text als Eingabezeile, eigener Clip, alle Formate
- [ ] Auf dem Mac ansehen: läuft die Vorschau flüssig, ist der Code auf dem Handy groß genug?
- [ ] Der Nutzer entscheidet, ob einer der sechs Stile rausfliegt

## v2.72 – Tech-Video neu gestaltet (2026-12-25)
- [x] Fünf neue Stile (Messblatt, Wellen, Schrift, Rauch, Sand), neue Schriften, Paletten und Staub-Technik
- [x] Eigener Clip als Linienbild in „Wellen“
- [ ] Rückmeldung zu Wirkung und Tempo auf dem Mac

## v2.70 – Tech-Video: Stil „Raum“ (2026-12-25)
- [x] Punktraum mit eigenem Clip als Wand aus Blöcken (nur ein Clip, läuft in Schleife)
- [ ] Auf 4 bis 5 Stile kürzen, sobald der Nutzer gewählt hat
- [ ] Auf dem Mac: Tempo beim Abspielen (rund 25.000 Punkte je Bild)

## v2.69 – Tech-Video: fünf eigene Stile (2026-12-25)
- [x] Partitur, Module, Streifen, Schrift, Glas; alte 16 Ansichten entfernt; acht Paletten mit „Farben tauschen“; alle Stile auch ohne Projekt
- [ ] Auf dem Mac ansehen: Tempo beim Export (Glas rechnet am meisten), Wirkung der Bewegung, welche Stile bleiben

## v2.68 – Tech-Video (2026-12-25)
- [x] Ableton- und FL-Projekte lesen, von selbst auf den Song legen, Spuren einordnen
- [x] 16 Ansichten, Text an/aus, sechs Farbwelten, Export über den Bildmotor
- [ ] Auf dem Mac prüfen: Tempo der Vorschau, Dauer des Exports, Vibration
- [ ] Vielleicht: Tinte/Rauch, neblige 3D-Räume, eigene Fotos in den Feldern

- [x] Effekte nach Bild und Song setzen statt nur nach Takt (v2.91, „Passend“)
- [ ] „Passend“ an seinen Berichten nachstellen: Welche Vorschläge behält er, welche tippt er weg? (`PASSEND:` im Log)

## v2.94 – Mix und neuer Datamosh (2026-12-28)
- [x] „Mix“ setzt mehrere passende Effekte kurz hintereinander, einzelne Effekte eingeklappt
- [x] Datamosh: Motiv sofort in alten Farben, kurz, heilt Block für Block aus, Probe-Rechnung je Stelle
- [x] Punkte im fertigen Video selbst setzen, verschieben, löschen, ändern – mit kleiner Vorschau je Effekt (v2.95)
- [ ] Vorschau beim Setzen zeigt kein Lo-Fi und an frisch gesetzten Stellen noch den Kamera-Übergang, den das fertige Video dort weglässt
- [ ] An seinen Clips prüfen (`MIX` im Log), Rechenzeit der Proben auf dem Mac

## v2.92 – Akzente (2026-12-28)
- [x] Sieben kurze Akzente auf Schnitten, im Wechsel und passend zu Helligkeit, Kontrast und Farbe
- [ ] Auf dem Mac ansehen (Rechenzeit, dezent genug?)
- [x] „Passend“ kann sie vorschlagen

## v3.1 – neuer Ablauf (2026-12-29)
- [x] Startseite, vier Ebenen im Ergebnis, Clips behalten, Vorschläge statt Automatik, fertiges Video, Gestaucht = 16:9
- [ ] Auf dem Mac prüfen: Tempo der Effekt-Vorschauen, Bedienung in WebKit
- [ ] Fertiges Video: Bildrate des Originals behalten (heute immer 30 Bilder/s, stört bei 60er-Bildschirmaufnahmen)
- [ ] Behalten bei nur einem Clip oder sehr wenig Material: eine Stelle kann doppelt vorkommen

## v3.0 – Text-Timing (2026-12-29)
- [x] Wörter Laut für Laut auf die Stimme legen, für alle Stile, mit Rückfall auf den alten Weg
- [ ] Auf dem Mac: Download, Rechenzeit, Treffer an seinen eigenen Songs
- [ ] Falsch verstandene Slang-Wörter lernen (eigenes Thema)

## v3.5 – Text und App-Knöpfe (29.12.2026)
- [x] Hochformat: sichere Fläche nach Gabriels Schablonen, Sternchen dichter
- [ ] 4:5 und 1:1 haben weiter die knappen Ränder aus v2.46 (keine Schablone dafür)

## v3.4 – Rückmeldung zu v3.2 (29.12.2026)
- [x] Startseite: kaputtes Bild, Karten laufen in die Fußleiste
- [x] Klick spielt ab da, keine Schleife
- [x] Tauschen: keine Vorschläge bei wenig Material
- [ ] Größerer Umbau beim Tauschen nur nach einem Entwurf, den Gabriel gesehen hat

## v3.2 – Schnitt-Fehler aus dem Beispielvideo (29.12.2026), geprüft mit 18 Clips von Gabriel
- [x] Nah-Schnitt nur mit klarem Motiv, nicht bei Wackeln, zu kleiner Auflösung oder wenn die Person schon groß ist (`nah_ok()`)
- [x] Personen am Rand (`motiv()`, RVM), Kopf bleibt im Bild
- [x] Harte Schnitte im Clip: 27 von 27 gefunden, 1 schneller Schwenk zu viel
- [x] Wackeln zählt nicht mehr als Bewegung
- [x] „Digicam“ ohne weiße Flächen
- [ ] Zoom-Suche meldet auch Schwenks, Gegenlicht und vorbeiziehende Säulen als Zoom (5 von 18 Clips) und hält dafür eine Einstellung fest
- [x] Clips, die selbst schon geschnitten sind: Einstellung wird auf einem Schlag geteilt (`schnitt_frei()`), 1 von 600 Plänen hat noch einen fremden Schnitt

## v3.9 – Startseite als Wand (30.12.2026)
- [x] Formate als Bilder in echter Form und gleicher Größe, Angetipptes wächst, der Rest bleibt möglichst liegen
- [x] „Schnittstudio“ statt „Mini-Musikvideo“, größtes Feld; Merkhilfe zur Clip-Anzahl
- [ ] Auf dem Mac ansehen (hier nur in Chromium geprüft)

## v3.14 (Schnittstudio mit Effekten)
- [x] Übergänge, Szenen-Effekte und Look auf Videos aus dem Schnittstudio, zurück in den Schnitt
- [x] Arbeitskopie in vollem 4K, alte kleinere Kopien werden beim nochmaligen Reinziehen ersetzt
- [x] Zuschnitt je Szene (v3.15, „Direkt im Bild“)
- [ ] Auf dem Mac prüfen: Timeline mit 4K flüssig, Dauer der Vorbereitung, Speicher (grob 400 MB je Minute)
- [ ] Import-Kopien aufräumen, sobald das nächste Video anfängt (Gabriels Wahl abwarten)
- [ ] Zwei-Finger-Ziehen im Bild auf dem Mac prüfen (WebKit-Gesten)
