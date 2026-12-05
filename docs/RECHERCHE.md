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
