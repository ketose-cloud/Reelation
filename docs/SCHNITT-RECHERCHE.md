# Recherche: Warum wirkt der Schnitt „KI-mäßig“ – und was machen Cutter anders? (Stand 2026-12-05)

Anlass: Nutzer-Kommentar zu `bridge_20261205-211123.mp4` (gesendet, 👍): *„nur übergänge und timing sind
immernoch bissl KI like“* – und im Gespräch: *„keine geilen Maskendinger, einfach nur so komische Fade-outs“*.

## Was der Log zeigte (v1.6)
- Übergänge kamen aus einer Zufallsliste: `fade`, `fadegrays`, `fadewhite`, `hblur`, `smoothleft/right`, `luma`,
  `zoomin` – an **beliebigen** Schnitten mit 35 % Chance. Das sind fast alles Überblendungen = typischer Slideshow-Look.
- Jeder Schnitt lag exakt auf dem Schlag (±15 ms) – technisch sauber, aber gleichmäßig und „pünktlich“ wirkt maschinell.
- Auf dem Drop lag nicht immer ein Schnitt (im Test hielt eine Einstellung 6,3–9,1 s über den Drop hinweg).

## Was Cutter anders machen (Quellen unten)
1. **Kurz VOR dem Schlag schneiden.** In der Analyse von Musikvideos (arXiv 2108.00970) liegen z. B. bei Adeles
   „Rolling in the Deep“ die Schnitte systematisch knapp vor dem Downbeat. Off-Beat-Schnitte werden gezielt für
   Überraschung eingesetzt. Forum-Konsens unter Cuttern: nicht stur auf den Beat schneiden, sondern so, dass die
   *Aktion im Bild* auf dem Beat landet.
2. **Nicht jeden Schlag schneiden.** Schnitt auf jedem Beat ist der klassische Anfängerfehler (mechanisch); Taktanfänge
   sind der sichere Standard, dichte Schnitte nur in Hochphasen (Drop). Einstellungslängen variieren.
3. **Fast immer harte Schnitte.** Übergänge sind selten und *motiviert*: an Phrasen-Grenzen, mit Bewegung
   (Whip-Pan, Zoom-Durchflug), mit Licht (Licht-Leck, Blitz) oder über eine Maske aus dem Bild selbst (Luma-Maske).
4. **Akzente statt Übergänge:** Zoom-Punch / Kamera-Wackler / Licht auf dem Schlag geben Energie, ohne die Bilder
   zu vermischen. Feste Regeln wie „Push-in auf dem Drop“ wirken gewollt statt zufällig.
5. **Text und Schnitt gehören zusammen:** Schnitt, wenn eine neue Gesangszeile einsetzt, wirkt geplant.

## Technik: was in ffmpeg (Ein-Datei-App, kein OpenGL) geht – gemessen im Container
| Ansatz | Ergebnis |
|---|---|
| `xfade` eingebaut (`slideleft`, `zoomin`, `circleopen`, `fadeblack`, `pixelize`) | schnell, frei kombinierbar |
| `xfade` custom mit Abtast-Funktionen `a0(x,y)/b0(x,y)` (z. B. Whip mit Easing, Ports aus *xfade-easing*) | funktioniert, aber **~2 s pro Bild** bei 1080×1920 → unbrauchbar |
| eigene Luma-Maske (`custom` ohne Abtast-Funktion) | ok (~0,5 s/Bild, nur während des Übergangs) |
| Whip-Pan = `slideleft` + horizontale `gblur` nur im Übergangsfenster | schnell, sieht aus wie ein Reißschwenk |
| `tmix` (Bewegungsunschärfe) mit `enable=` | **ffmpeg 6.1-Fehler: grüne Bilder** → nicht verwenden |
| Zoom-Punch: `scale=…:eval=frame` + `crop` mit Zeitausdruck | schnell (~+40 % Renderzeit für den Durchgang) |
| Licht-Leck: Lichtfleck per `geq` in 36×64 berechnen, hochskalieren, `blend=screen` nur im Zeitfenster | schnell, weich, Farbe pro Look |
| gl-transitions (125 GLSL-Übergänge, inkl. Masken) über `ffmpeg-gl-transition` | braucht selbst gebautes ffmpeg + OpenGL → passt nicht zur Ein-Datei-App |
| editly / ffmpeg-concat (Node) mit gl-transitions | anderes Ökosystem (Node + headless GL) – nur als Ideengeber |

## Umgesetzt in v1.7
- `plan_transitions()`: keine Überblendungen mehr. Übergänge nur an **4-Takt-Phrasen** (aus den KI-Downbeats),
  nie in Salven, nie auf dem Drop, höchstens alle 2 s; Auswahl passend zum Look (`TRANS_BY_LOOK`):
  Lichtmaske, Whip-Pan (links/rechts/hoch), Zoom-Durchflug, Kreisblende, Schwarzblitz, Glitch (nur Chaos).
- `plan_accents()` + `accent_filters()`: Zoom-Punch, Licht-Leck, Wackler, Blitz direkt auf harten Schnitten –
  stark auf dem Drop, deutlich an Phrasen-Anfängen, sonst nur ab und zu (nicht jeder Schnitt = weniger maschinell).
- `snap_to_beats()`: Schnitt **ein Bild vor dem Schlag** (`CUT_LEAD`), Textzeilen-Anfänge ziehen Schnitte an,
  auf dem Drop wird ein Schnitt erzwungen (nächster Schnitt wird hingezogen, wenn ≤ 1,5 s entfernt).
- Log nennt jetzt Übergänge mit Zeit (`Whip-Pan @6.3s`) und die Akzente.

## Nächste Ideen (nicht umgesetzt)
- **Schnitt auf Bewegung:** Einstiegspunkt so wählen, dass die Bewegung im Clip genau am Schnitt passiert
  (Daten aus `measure_activity` liegen vor); Bewegungs*richtung* per Phasenkorrelation auf den 48×27-Bildern
  → Match-Cuts (Schwenk links → Schwenk links).
- **Speed-Ramp in den Drop** (Clip beschleunigt die letzten 0,5 s vor dem Drop) per `setpts`-Ausdruck.
- **Songstruktur** (all-in-one, siehe RECHERCHE.md) statt nur Drop-Sekunde → Schnittdichte pro Songteil.
- **Textur-Masken** (Tinte, Papier, Film-Burn) als kleine, selbst erzeugte Masken-Videos statt Downloads.
- Längenverteilung echter Musikvideos (log-normal) statt fester Takt-Muster in `plan_rhythm`.

## Quellen
- Musikvideo-Schnitt knapp vor dem Downbeat / Off-Beat für Überraschung: https://arxiv.org/pdf/2108.00970
- Cutter-Forum „cut so the ACTION in the SHOT hits on the beat“: https://creativecow.net/forums/thread/music-videos-edit-to-the-beat-or-lyrics-2/
- Nicht auf jeden Beat schneiden, auf Bewegungsspitzen schneiden (Hersteller-Ratgeber): https://www.capcut.com/create/music-video-pacing-emotional-montage-rhythm
- Warum KI-Musikvideos „fake“ wirken (feste Regeln, Varianz): https://dev.to/q0ago/ai-music-video-editing-the-hybrid-workflow-that-looks-human-47l7
- Pacing-Fehler bei KI-Schnitt (Hersteller-Blog, Zahlen unbelegt): https://resource.digen.ai/fix-poor-pacing-ai-videos-2026/
- MVAA – Video an Musik anpassen (Forschung): https://arxiv.org/html/2506.18881v1
- ffmpeg `xfade` (custom-Ausdrücke): https://ayosec.github.io/ffmpeg-filters-docs/7.1/Filters/Video/xfade.html
- xfade-easing (Easing + GLSL-Ports als Ausdrücke): https://github.com/scriptituk/xfade-easing
- gl-transitions Katalog (125 Übergänge, Masken): https://unpkg.com/gl-transitions@1.76.1/skills/gl-transitions/references/catalog.md
- ffmpeg-gl-transition (braucht OpenGL-Build): https://awesome.ecosyste.ms/projects/github.com%2Ftransitive-bullshit%2Fffmpeg-gl-transition
- ffmpeg-concat (Node, gl-transitions): https://github.com/mifi/ffmpeg-concat
- Untertitel-Umbruch (nach Satzzeichen, vor Konjunktionen/Präpositionen): https://utk-timed-text-guide.readthedocs.io/en/latest/contents/1_timed_text_style_guide.html
- Subtitle Edit Umbruch-Regeln: https://gotranscript.com/public/mastering-subtitle-edit-efficient-line-breaking-and-splitting-techniques
