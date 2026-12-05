# Roadmap & offene Punkte

## Stand bei Übernahme aus dem Chat (2026-12-05)
- [x] Alle Dateien aus dem Chat vollständig übernommen (`src/reelgen.py` v1.5, ungekürzt, kompiliert)
- [x] Projekt startet; Suche (Internet Archive), Video bauen, Look-Vorschau und Neu-Rendern
      in einem Linux-Container getestet
- [x] Platzhalter in CLAUDE.md und README.md ausgefüllt
- [ ] Auf dem Mac testen: App-Installation, Self-Update, iCloud-Export, Spracherkennung
      (wurde im Container nicht getestet – 1,6-GB-Modell)

## Bekannte Bugs / Risiken
- [ ] **Wikimedia antwortet mit HTTP 429** (Too Many Requests) – im Container reproduziert.
      Vermutlich User-Agent: Wikimedia verlangt einen eindeutigen UA mit Kontakt,
      der Code sendet einen Browser-UA (`UA` oben in der Datei). Auf dem Mac prüfen.
- [ ] **Self-Update führt jede `reelgen*.py` aus ~/Downloads aus**, die eine höhere VERSION hat –
      ungeprüfter Code wird gestartet. Besser: GitHub-Releases + Prüfsumme.
- [ ] **Lokaler Server ohne Schutz vor fremden Webseiten:** Jede geöffnete Webseite kann
      POST-Anfragen an `localhost:8765` schicken (`/api/quit`, `/api/export`, `/api/config`
      überschreibt Schlüssel). Abhilfe: Token im Seiten-HTML + `Origin`/`Host`-Prüfung.
- [ ] `JOBS` wird nie geleert (wächst pro Sitzung; harmlos bei kurzen Laufzeiten).
- [ ] `job.rec_ctx` wird gesetzt, aber nicht ins Rezept geschrieben; `relook()` liest `rec.get("ctx")`
      ohne es zu benutzen (toter Code).
- [ ] Untertitel-Seed nutzt `hash(stamp)` – in Python pro Prozess zufällig, d. h. nach einem
      Neustart wäre der Seed nicht reproduzierbar (wird aber in der Meta-JSON gespeichert, daher nur kosmetisch).
- [ ] Kleinkram aus pyflakes: doppelte Imports (`certifi`, `imageio_ffmpeg`), ungenutzte
      Variablen `fd`, `ctx`, `PIL`, Import `ImageChops`.

## Technische Schulden
- [ ] `src/reelgen.py` aufteilen (Server / Quellen / Schnitt / Text / UI als eigene Dateien,
      UI als statische `index.html`), ohne die Ein-Datei-Verteilung zu verlieren (z. B. Build-Skript, das bündelt).
- [ ] Tests: zumindest `plan_rhythm`, `organic_length`, `tidy_words`, `align_lyrics`, `detect_crop`
      (reine Funktionen) + ein Smoke-Test des Servers.
- [ ] Abhängigkeiten pinnen (`requirements.txt` mit Versionen) statt Laufzeit-`pip install`.
- [ ] Hartkodierte Mac-Pfade (iCloud „clip transfer“, Schriften) über `config.json` steuerbar machen.

## Nächste Features (Ideen, siehe auch `docs/RECHERCHE.md`)
- [ ] Echte Beat-/Takt-Erkennung aus dem Song statt manueller BPM/Drop-Eingabe
- [ ] Gesang vor der Erkennung vom Beat trennen (bessere Untertitel bei Rap über lauten Beats)
- [ ] Genaueres Wort-Timing (Forced Alignment) für Karaoke-/Wort-für-Wort-Untertitel
- [ ] Szenenwechsel in Quellclips erkennen, damit Schnitte nicht über harte Cuts im Material laufen
