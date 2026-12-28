# Recherche: Was gibt es schon, was können wir übernehmen? (Stand 2026-12-05)

## Kurzfazit
Es gibt **kein fertiges Projekt, das Reelation als Ganzes ersetzt**: Die bekannten Generatoren
machen entweder *Stock-Clips + KI-Sprecher* (MoneyPrinterTurbo) oder *eigene Clips im Takt
schneiden* (mugen, synctest), aber keiner kombiniert freie Stock-Quellen, Song-Takt, Looks und
Songtext-Untertitel. Der sinnvolle Weg ist deshalb: **eigene Pipeline behalten und einzelne
Bausteine durch die besten aktuellen Open-Source-Komponenten ersetzen.**

Abwägung bei allem: Reelation ist bewusst eine Datei mit automatischer Paketinstallation.
Bibliotheken mit PyTorch (Hunderte MB) passen dazu nur als *optionales* Zusatzmodul,
genau wie heute schon faster-whisper.

## Empfehlungen nach Nutzen / Aufwand

| # | Baustein heute | Ersetzen/ergänzen durch | Nutzen | Aufwand | Lizenz |
|---|---|---|---|---|---|
| 1 | Browser-User-Agent bei Wikimedia → HTTP 429 | UA nach Wikimedia-Richtlinie (`Reelation/1.5 (Kontakt-URL)`), `Retry-After` beachten | Wikimedia-Quelle funktioniert wieder | sehr klein | – |
| 2 | BPM und Drop von Hand eintippen | **Beat This!** (CPJKU, ISMIR 2024): Beats + Downbeats aus dem Song; ONNX-Port ohne PyTorch vorhanden | Schnitte liegen auf den echten Taktanfängen, kein Tippen mehr | mittel | MIT |
| 3 | Eigener `difflib`-Abgleich Songtext ↔ Erkennung | **stable-ts** `model.align(audio, songtext)` (Forced Alignment auf bekannten Text); Alternative WhisperX | Wort-genaueres Timing → Karaoke-/Wort-für-Wort-Untertitel möglich | mittel | MIT |
| 4 | Nur Bewegungsmessung pro Clip | **PySceneDetect** `AdaptiveDetector` (v0.7, Mai 2026) | Schnitte laufen nicht mehr über harte Schnitte *im* Quellmaterial (v. a. Archive-Filme) | klein–mittel | BSD-3 |
| 5 | Drop = Sekunde oder 35 % | **all-in-one** (`allin1`): Intro/Strophe/Refrain/Bridge + Beats; Apple-Silicon-Fork `all-in-one-mps` | Schnittdichte automatisch nach Songteil (ruhig in Strophe, Salven im Refrain) | groß (PyTorch, madmom) | MIT |
| 6 | VHS-Look als ffmpeg-Filterkette | **ntsc-rs**: simuliert echtes Analogsignal | deutlich echterer VHS-Look | unklar: CLI nicht bestätigt, erst prüfen | MIT/GPL prüfen |
| 7 | Untertitel als Pillow-PNG | **pycaps**: CSS-gestylte, animierte Wort-für-Wort-Untertitel | Animationen (Wort hervorheben, Zoom) | eher Ideen übernehmen; Alpha, nicht auf PyPI | MIT |

### Bewusst NICHT empfohlen (oder nur als Test)
- **Demucs-Gesangstrennung vor Whisper:** Die Studienlage ist gemischt. Der Jam-ALT-Benchmark
  fand mit getrennten Vocals meist *schlechtere* Ergebnisse; neuere Arbeiten sehen Gewinne nur
  mit speziellen Segmentierungs-Tricks. → Höchstens als A/B-Schalter mit eigenen Songs testen.
- **Auf MoviePy umsteigen** (wie mugen/MoneyPrinterTurbo): Reelation nutzt ffmpeg-Filtergraphen
  direkt; das ist schneller und flexibler. Kein Gewinn.
- **MoneyPrinterTurbo übernehmen:** Anderes Ziel (Skript → KI-Sprecher → Stock-Clips).
  Taugt aber als **Vorbild für die Architektur**: FastAPI-Backend + Web-UI, Docker,
  `config.toml`, mehrere Stock-Quellen inkl. Coverr.

## Vergleichbare Projekte (zum Abschauen)
- **MoneyPrinterTurbo** (harry0703, MIT): Thema → Skript → TTS → Untertitel → Pexels/Pixabay/Coverr-Clips → MoviePy/FFmpeg.
- **mugen** (scherroman): Song + eigene Clips → zufällige Segmente auf Beats (librosa + moviepy). Ältere Idee, bei uns schon besser gelöst.
- **synctest** (leocodeio): librosa-Beats + PySceneDetect-Szenen + OpenCV-Bewegungs-Score, gewichtete Segmentauswahl. Ähnlichster Ansatz zu unserem `measure_activity` + Szenen.
- **montage-ai** (mfahsold): lokaler Beat-Sync-Editor mit OTIO/EDL-Export für Premiere/DaVinci. Idee: Reelation-Schnitte als EDL exportieren, um sie im Schnittprogramm nachzubearbeiten.
- **Forschung:** MVAA (2025, arXiv 2506.18881): Video an Musikrhythmus anpassen, ohne Inhalte zu zerstören. Code nicht bestätigt.

## Umgesetzt in v1.6
- Nr. 1 Wikimedia-User-Agent ✔ · Nr. 2 Beat This! ✔ (mit eigenem torchaudio-Ersatz für Python 3.14) ·
  Nr. 4 Szenenerkennung ✔ – aber **eigene** Erkennung: PySceneDetect 0.7.3 fand im Test 0 von 8 echten
  Schnitten in dunklem Archivmaterial, die eigene alle 8 · Sicherheits-Token ✔
- Offen: stable-ts (Nr. 3), all-in-one (Nr. 5), ntsc-rs (Nr. 6), animierte Wort-Untertitel (Nr. 7)

## Schnitt & Übergänge
Eigene Recherche dazu: [`SCHNITT-RECHERCHE.md`](SCHNITT-RECHERCHE.md) (v1.7).

## Text/Untertitel – wie andere es bauen (Recherche 14.12.2026, Bericht „Cleanness-Standard“)
- **pycaps** (Franco Zanardi, Python): Untertitel per CSS gestylt, „Templates“ = JSON + CSS bündeln Stil, Animationen und
  Pipeline-Einstellungen; Wörter/Zeilen bekommen Tags, an denen Stil und Animation hängen. Ein Modus rendert ohne Browser, kann dann
  aber nur einen Teil von CSS. → Bei uns entspricht das `CAP_PROF` (Profil = Schrift + Satz + Effekt) + `anim` (Anzeige-Muster).
  Unterschied: unser Renderer ist Pillow + numpy (kein Browser), deshalb sind Vorschau und Video garantiert gleich (`/api/capprev`).
- **Netflix Timed Text Style Guide** (allgemeine Regeln): höchstens 2 Zeilen, möglichst eine; bei lateinischer Schrift meist 42 Zeichen je
  Zeile; Mindestdauer 5/6 s je Einblendung; Lesegeschwindigkeit je Sprache (z. B. Portugiesisch 17 Zeichen/s für Erwachsene).
  → v2.28 nur für die Untertitel-Profile im Mini-Video übernommen (`maxl: 2`, `caps_norm()` mit 5/6 s + 2 Bilder Abstand).
  Die Reel-Stile bleiben bewusst wie sie sind (Nutzer: „wie es war, gar nicht schlecht“).
- **libass / ASS-Untertitel** (ffmpeg-Filter `subtitles`/`ass`): Industriestandard für gestylte Untertitel mit Karaoke-Tags (`\k`) und
  Überblendungen. Nicht übernommen: kein Verschmieren/Raster/Neon wie bei uns, und die Vorschau im Browser sähe anders aus.
- **Timing:** WhisperX (wav2vec2-Zwangsausrichtung) und stable-ts sind die bekannten Wege zu genaueren Wortzeiten – steht schon oben
  (stable-ts) und bleibt der nächste Kandidat, wenn das Text-Timing wieder Thema wird.

## Video-Verarbeitung Profi-Material (14.12.2026)
- Schnittprogramme arbeiten mit „optimierten Medien/Proxys“: einmal beim Import umwandeln, danach alles schnell. v2.28 macht das für
  ProRes/10 Bit/HDR/4K (`rec_prepare()`): H.264, SDR Rec.709, 1440 px kurze Seite, Ton AAC.
- HDR → SDR: üblicher Weg ist zscale → tonemap → zscale (linear, tonemap, BT.709). Für iPhone-HLG schreiben manche, dass eigene LUTs
  besser passen – deshalb **am echten Material prüfen**. Ohne zscale (manche ffmpeg-Builds) nur Farbraum-Umrechnung (HLG ist SDR-verträglich).
- Apple-Chip: `h264_videotoolbox` (schnell), sonst x264. Apple Log ist nicht getaggt wie HLG → würde flau aussehen (offen).

## Rust – hilft uns das? (Recherche 14.12.2026)
- **Wo die Zeit hingeht:** Rendern = ffmpeg (C, schon optimiert, auf dem Mac videotoolbox); Texterkennung = faster-whisper/CTranslate2 (C++);
  Takt/Bild-KI = PyTorch. Unser Python-Anteil (Schrift-PNGs mit Pillow/numpy, 0,05–0,3 s je Zeile) ist nicht der Engpass.
- **Kosten:** Rust heißt kompilierte Programme je Plattform (Apple Silicon/Intel). Das bricht das heutige Modell „eine Datei `reelgen.py`,
  Update von GitHub“ – jede Version bräuchte fertige Binärdateien und Signierung.
- **Was es gibt:** ffmpeg-next (Rust-Bindung an FFmpeg, versioniert nach FFmpeg), ez-ffmpeg (u. a. ASS/SRT einbrennen mit eigenem Renderer),
  video-rs, FilmCraft (Rust-Schnittprogramm mit Text-Engine). Kein fertiges Rust-Untertitel-Werkzeug, das mehr kann als unser Profil-System.
- **Einziger echter Kandidat:** ntsc-rs (Rust-Port von ntscQT) simuliert NTSC-/VHS-Signal echt statt Filter-Nachbau, multithreaded, als
  eigenständige App oder Plugin (After Effects/Premiere/OpenFX). Eine Kommandozeile/ffmpeg-Anbindung ist nicht belegt → nur, wenn VHS wieder
  Thema wird, und dann als optionales externes Werkzeug.
- **Fazit:** jetzt nicht – kein spürbarer Gewinn, aber Verteilung/Updates würden deutlich komplizierter.

## Vorgeschlagene Reihenfolge
1. `fix:` Wikimedia-User-Agent (5 Minuten, sofort spürbar)
2. `fix:` Sicherheits-Token für die lokale API (siehe ROADMAP)
3. `feat:` Auto-Beat mit Beat This! (ONNX, optional, Fallback = heutige BPM-Eingabe)
4. `feat:` Szenenerkennung mit PySceneDetect beim Laden der Clips
5. `feat:` stable-ts-Alignment als Alternative zu `align_lyrics`, mit eigenen Songs vergleichen
6. später: Songstruktur (allin1), ntsc-rs-Look, animierte Wort-Untertitel

## Quellen
- MoneyPrinterTurbo: https://github.com/harry0703/MoneyPrinterTurbo/blob/main/README-en.md
- Beat This!: https://github.com/CPJKU/beat_this · https://pypi.org/project/beat-this/ · Paper https://arxiv.org/html/2407.21658v1 · ONNX https://huggingface.co/musetric/beat-this-onnx
- all-in-one: https://github.com/mir-aidj/all-in-one · https://pypi.org/project/all-in-one-mps/
- stable-ts: https://pypi.org/project/stable-ts/ · WhisperX-Paper https://arxiv.org/html/2303.00747v2 · Vergleich Forced Alignment https://arxiv.org/pdf/2406.19363
- Demucs + Whisper: https://arxiv.org/html/2506.15514v1 · Jam-ALT https://arxiv.org/pdf/2408.06370
- PySceneDetect: https://www.scenedetect.com/changelog · https://pypi.org/p/scenedetect
- ntsc-rs: https://github.com/valadaptive/ntsc-rs · https://ntsc.rs/
- pycaps: https://dev.to/francozanardi/adding-animated-subtitles-to-videos-with-python-4hml
- mugen: https://github.com/scherroman/mugen · synctest: https://awesome.ecosyste.ms/projects/github.com%2Fleocodeio%2Fsynctest · montage-ai: https://mfahsold.github.io/montage-ai
- MVAA: https://arxiv.org/abs/2506.18881
- Wikimedia User-Agent/Rate-Limits: https://www.mediawiki.org/wiki/Wikimedia_APIs/Access_policy · https://meta.wikimedia.org/wiki/API_Policy_Update_2024
- pycaps (Mirror der README): https://gh.r-mj.com/yehigo/pycaps · Tutorial https://dev.to/francozanardi/how-to-create-content-aware-animated-subtitles-with-python-24dn
- Netflix Timed Text Style Guide – General Requirements: https://backlothelp.netflix.com/hc/en-us/articles/215758617 · Supplementals: https://backlothelp.netflix.com/hc/en-us/articles/115000239632-Timed-Text-Style-Guide-Supplementals-Marketing-Assets · Portugiesisch: https://backlothelp.netflix.com/hc/en-us/articles/216787938-Portuguese-Timed-Text-Style-Guide
- HDR → SDR mit ffmpeg: https://dev.to/masonwritescode/ffmpeg-hdr-to-sdr-tone-mapping-that-doesnt-look-washed-out-2026-24ie · iPhone-HLG/LUT: https://lists.cinelerra-gg.org/pipermail/cin/2025-April/009646.html
- ntsc-rs: https://github.com/ntsc-rs/ntsc-rs · https://ntsc.rs/ · ffmpeg-next: https://docs.rs/ffmpeg-next/7.0.1/ffmpeg_next/codec/subtitle/index.html · ez-ffmpeg: https://docs.rs/crate/ez-ffmpeg/0.18.1 · video-rs: https://github.com/diseptennea/video-rs · FilmCraft: https://github.com/storytold/filmcraft/wiki

## Drei Recherchen vom 25.12.2026: Technik, Bedienung, Musik/KI
Zusammengefasst aus drei Suchläufen. Angaben zum eigenen Code sind nachgeprüft, die Zahlen aus den Studien stammen aus den Suchläufen und sind nicht einzeln gegengelesen.

### Technik
- *Tests, die bleiben:* Geerbter Code macht KI-Arbeit schlechter, bestehende Tests gleichen das aus ([Peking](https://arxiv.org/abs/2610.14768)); Zuordnung „Code → Tests“ hilft mehr als „schreib erst Tests“ ([TDAD](https://arxiv.org/abs/2603.17973)). Mehr: [SMU](https://arxiv.org/abs/2602.07900), [Lund/CodeScene](https://arxiv.org/abs/2601.02200), [2610.21914](https://arxiv.org/abs/2610.21914), [CMU](https://arxiv.org/abs/2601.13597).
- *Kurze Anleitung:* Lange Anleitungsdateien helfen nicht ([ETH Zürich](https://arxiv.org/abs/2602.11988)), veraltete schaden ([2611.09802](https://arxiv.org/abs/2611.09802)). Unsere `CLAUDE.md` hat rund 17.000 Wörter und nannte Funktionen, die es nicht mehr gibt.
- *Bildvergleich in Tests:* Ebenen einzeln vergleichen ([2208.02335](https://arxiv.org/abs/2208.02335)). Schnittplan mit Motiv-Position und Bewegung gegen Lautstärke: [DIRECT](https://arxiv.org/abs/2604.04875).

### Bedienung
- *Alternativen direkt an der Stelle* schlagen das Neu-Generieren: [VideoDiff](https://arxiv.org/abs/2502.10190) (UT Austin/Adobe, CHI 2025), [Micro-Edits](https://arxiv.org/abs/2610.40653) (Cornell/Adobe, UIST 2026). Vorbilder: Final Cut „Auditions“, Resolve „Take Selector“. Nie über Handarbeit neu generieren.
- *Mitlesen:* ganze Zeile blass, aktuelles Wort voll ([2501.02233](https://arxiv.org/abs/2501.02233), [2308.14922](https://arxiv.org/abs/2308.14922)). Die ersten 5 Sekunden hängen stark mit der Ansehdauer zusammen ([CUHK/Snap](https://arxiv.org/abs/2410.00289)); ein Zusammenhang, kein Beweis.
- *KI-Oberflächen sehen gleich aus:* [2607.22928](https://arxiv.org/abs/2607.22928), [2610.11539](https://arxiv.org/abs/2610.11539).

### Musik und Texterkennung
- *Gesangsspur statt Mischung:* größter Hebel bei gesungenem Text, falsche Wörter 25,8 → 17,5 % ([2506.15514](https://arxiv.org/abs/2506.15514)). `audio_sync()` muss dafür die ganze Datei in beide Richtungen absuchen und das Ergebnis stückweise prüfen.
- *Wortzeiten über Buchstaben statt Wortteile:* 77–95 % statt 55–67 % innerhalb 0,1 s ([Edinburgh](https://arxiv.org/abs/2509.09987)); Lizenz des Codes noch ungeprüft.
- *Szenenlänge nach Song-Energie:* [2605.27067](https://arxiv.org/abs/2605.27067).
- *Nicht:* Textkorrektur durch Sprach-KI ([2610.30385](https://arxiv.org/abs/2610.30385), [2509.25048](https://arxiv.org/abs/2509.25048)), eigenes Nachtrainieren ([2606.21990](https://arxiv.org/abs/2606.21990), [2506.02339](https://arxiv.org/abs/2506.02339)).
- *Lernen aus deinen Zahlen:* Für einen mittleren Zusammenhang braucht es rund 85 Videos – bis dahin vorsichtig gewichten.

## Bewegung in der Oberfläche (v2.62, 2026-12-25)
Kuratiert aus zwei Recherchen; umgesetzt ist jeweils der letzte Satz.
1. **Emil Kowalski, Animation Standards** (github.com/emilkowalski/skills, `review-animations/STANDARDS.md`): Knopf 100–160 ms `scale(.97)`, Fenster 200–500 ms, nie `ease-in`,
   nie ab `scale(0)`, nichts bei Tastenkürzeln. → alle Dauern und Kurven.
2. **Rauno Freiberg, Novelty** (rauno.me/craft/novelty): 90 % vertraut, 10 % neu; Wiederholung nutzt ab. → nur das Logo ist auffällig.
3. **Family Values, Benji Taylor** (benji.org/family-values): Freude dorthin, wo es selten ist. → Video fertig, gesendet.
4. **Josh Comeau, Animated Sparkles** (joshwcomeau.com): jede Runde neu gewürfelter Abstand. → `lgPause()`.
5. **shadcn/ui Shimmer** (ui.shadcn.com/docs/utils/shimmer): Glanz im Text, 2 s, schräges Band. Dort Dauerschleife = wirkt wie „lädt“. → nur die Form übernommen.
6. **Apple HIG Motion**: kurz halten, bei häufigen Handgriffen weglassen, „Bewegung reduzieren“ beachten. → `.lb`, Schalter.
7. **Stripe, Connect front-end experience**: 800 ms `cubic-bezier(.2,1,.2,1)` für den einen großen Moment. → fertiges Video blendet auf.
8. **Linear, Liquid Glass**: Glanz als Licht, das über die Form wandert, nicht als weißer Strich. → farbiges, weiches Band mit Hof.
9. **WebKit**: Bug 279245 (Deckkraft-Animation in `background-clip:text` → Text verschwindet), Bug 196295 (`drop-shadow` animiert → Reste). → Kopien als Geschwister, fester Blur.
10. **WCAG 2.2.2 / 2.3.1**: von selbst startende Bewegung unter 5 s, höchstens 3 Blitze je Sekunde. → ein Durchlauf dauert 4–5,5 s, abschaltbar.

## Tech-Video: eigene Stile (v2.69, 25.12.2026)
Auftrag: aus den Beispielen und aus der Arbeit bekannter Gestalter eigene Stile formen, nichts nachbauen. Übernommen sind Arbeitsweisen, keine Motive.
- **Karl Gerstner, „Designing Programmes“:** Gestaltung als Regelwerk mit wenigen festen Größen und möglichst viel Spielraum
  (medium.com/@bryanarchy). → Jeder Stil ist eine Regel (was TUT ein Ton?), das Bild entsteht aus dem Song. „Farben tauschen“ ist dasselbe für Farbe.
- **Mitch Paone / DIA, „Time Is the Material“:** Verhalten gestalten statt Aussehen, Schrift als tragendes Element, kleinste bewegte Einheit ist der Buchstabe
  (mitchpaone.substack.com). → „Schrift“: jeder Buchstabe gehört zu Tonhöhen und verdrängt seine Nachbarn.
- **Bridget Riley:** feste Form, unruhige Farbe; wenige Farben, Nachbarschaft lässt sie flimmern (ideelart.com, theartstory.org). → „Streifen“.
- **Josef Müller-Brockmann:** Musik in Maßverhältnissen statt in Bildern von Musik; viel Fläche, ein Satzspiegel. → „Partitur“, Aufteilung aller Stile.
- **Norman McLaren:** ein Ton hat eine sichtbare Form, Lautstärke ist Dicke (bfi.org.uk). → Keile und Linsen in „Partitur“, Kacheln in „Module“.
- **Webdesign 2026 (Webflow):** ganze Farbsysteme statt einer Akzentfarbe, Text als Hauptdarsteller, eine unverwechselbare Bewegung. → Paletten, „Glas“.

## Bild-Effekte aus seinen Beispielen (v2.73, 25.12.2026)
- Vorbilder: gewebte Person auf der Straße, Nachthimmel als Bildstörung, Nachtpark aus Lichtpunkten, roter Raum aus Zeichen. Nur die Idee übernommen, kein Bild, kein Name.
- Linienlabyrinthe entstehen durch Rückkopplung (schärfen und begrenzen, wie eine Kamera, die ihren eigenen Bildschirm filmt). Je Bild neu gerechnet, damit Spulen geht.
- Zeichen: Strichrichtung aus dem Struktur-Tensor (Verlauf nah + weit), dadurch folgt jeder Strich der Form statt nur der Helligkeit wie bei gewöhnlichem ASCII.

## Datamosh (v2.71, 25.12.2026)
- **supermosh** (github.com/supermosh, GPL-3.0): Datamosh im Browser, von Nino Filiu. Seit v2.74 rechnet Reelation nach demselben Verfahren (x264 ohne B-Bilder, Vollbilder weg, Bewegungsbilder halten).
- Umsetzung: ffmpeg `libx264`, Vollbilder aus dem Strom nehmen oder Bewegungsbilder wiederholen (`54_mosh.py`).

## Akzente (v2.91, 28.12.2026)
- Vorbild: kurzer Clip-Zusammenschnitt aus Gabriels Aufnahme. Gesehen: Auto wird zur Stretchlimousine, Säulen schmieren nach oben, Wölbung, Zoom-Unschärfe, Negativ für wenige Bilder, schmales Bild mit grauen Seiten, abgefilmter Bildschirm.
- Übernommen ist das Prinzip (selten, kurz, jedes Mal anders, mit Ausholen und Zurückfedern), nicht das Material.
