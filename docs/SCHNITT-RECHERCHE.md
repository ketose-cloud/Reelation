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

---

# Teil 2 (v1.8): Hook, „weniger ist mehr“, Ästhetik – mit Studien (Stand 2026-12-05)

Anlass: Nutzer-Bericht vom 05.12. 21:51 – *„sieht immer noch so übel KI-generiert aus, die Übergänge sind die ganze
Zeit einfach nur so Fades … darf aber nicht zu stressig werden, weniger ist mehr … länger ein Bild stehen lassen,
das spannend ist, um einen zu hooken“* und *„Recherche, was Ästhetik ausmacht … organische Art, das geht viral“*.

## Was die Forschung sagt (und wie belastbar es ist)
| Befund | Quelle | Belastbarkeit | Was wir daraus machen |
|---|---|---|---|
| Schnelles Schneiden erhöht Erregung/Aufmerksamkeit – aber bei erregendem Inhalt oder Schnitten zu *unverbundenem* Inhalt kippt es in Überlastung, das Behalten sinkt | Lang et al., *Limited Capacity Model* (LC4MP), mehrere Experimente | Peer-Review, gut repliziert | Grundtempo ruhig, dichte Schnitte nur am Drop; „weniger ist mehr“ ist wissenschaftlich gedeckt |
| Optimum statt „je mehr, desto besser“: Engagement ist bei *mittlerer* Reizstärke am höchsten (umgekehrtes U) | Message-Sensation-Value-Modell für Kurzvideos (arXiv 2604.19995); Berlyne 1971; Nadal et al. 2010 (Meta-Analyse: Form hängt davon ab, *wie* Komplexität entsteht) | Preprint bzw. gemischte Evidenz | Akzente sparsam, keine Effekte an jedem Schnitt, Detaildichte im Bild: mittel bevorzugt |
| Einstellungslängen in Filmen folgen 1/f-Mustern (Wechsel aus langen und kurzen Phasen), Filme werden über Jahrzehnte „schneller“ | Cutting, DeLong & Nothelfer 2010 | Peer-Review | Längen variieren in Phrasen statt gleichmäßig; Aufbau zum Drop hin |
| Schnitte fallen weniger auf, wenn sie während Bewegung passieren (Edit Blindness), Match-on-Action wirkt flüssig | Smith & Henderson 2008; Smith & Martin-Portugues Santacreu 2017 | Peer-Review (Eye-Tracking) | Startpunkte mit Bewegung bevorzugen (schon in `measure_activity`), Match-Cuts als nächster Schritt |
| Schnitt auf Beat-Ebene in ~2/3 von 95+ Musikvideos, auf Takt-Ebene seltener; Schnitte oft leicht *vor* dem Beat | arXiv 2108.00970 | Preprint, gute Datenbasis | bleibt wie v1.7 (Schnitt 1 Bild vor dem Schlag) |
| Kein Zusammenhang Songtempo ↔ Schnittfrequenz, aber Trend zur Beschleunigung innerhalb des Videos | BA-Arbeit HAW Hamburg (Musikvideo-Analyse) | Abschlussarbeit, kleine Stichprobe | Hook lang, danach aufbauen |
| Erste Sekunden entscheiden; Person im Bild in den ersten 3 s → +10 % 10-Sekunden-Retention, später kaum Effekt; Ton wichtiger als Bild | Emplifi-Analyse von 10 110 Facebook-Reels | Hersteller-Daten, Methode nur grob offen | Hook bekommt das stärkste Bild; Gesichter-Erkennung als Idee (OpenCV) |
| Verarbeitungsflüssigkeit: was leicht zu verarbeiten ist (Figur-Grund-Kontrast, Symmetrie, Klarheit), gefällt | Reber, Schwarz & Winkielman 2004 | Peer-Review, sehr einflussreich | Ästhetik-Probe misst Kontrast; Hook = klares, kontrastreiches Bild |
| Mittlere fraktale Komplexität (D ≈ 1,3–1,5, wie in der Natur) wird bevorzugt | Spehar, Taylor u. a. (mehrere Studien) | Peer-Review | Detaildichte-Wert mit Optimum in der Mitte statt „mehr Detail = besser“ |
| Gefilterte Fotos: 21 % mehr Aufrufe, 45 % mehr Kommentare; am stärksten wirken Filter, die **Wärme, Belichtung und Kontrast** anheben. Aber: Natur- und Nachtbilder schneiden **ungefiltert** besser ab | Bakhshi et al. 2015 (7,6 Mio. Flickr-Fotos) und 2019 | Peer-Review (ICWSM) | Neuer Look „Organisch“: leicht warm/heller/kontrastreicher, aber dezent; kein Überzeichnen |
| Viral geht, was **starke Erregung** auslöst (Ehrfurcht/„awe“, aber auch Ärger) – nicht Traurigkeit/Ruhe allein | Berger & Milkman 2012 (7 000 NYT-Artikel + Experimente) | Peer-Review | Hook-Bilder mit Weite/Größe (Himmel, Stadt bei Nacht, Natur) – Suchbegriff-Ideen in diese Richtung |
| „Lo-Fi/roh schlägt poliert“ auf TikTok (+30 % Watch-Through) | Agentur- und Hersteller-Blogs | **schwach**, keine kontrollierte Studie gefunden | Lo-Fi-Finish bleibt Option, nicht Pflicht |
| Wackelkamera wirkt unmittelbar/dynamisch, zu viel macht schwindelig; Stabilisierung ändert das Präsenzgefühl kaum | Frontiers 2023 (Kamerabewegungen), RCT zu 360°-Video | Peer-Review, aber andere Settings | Nur ganz leichtes „Atmen“ (0,2 % Bildbreite), kein Gewackel |

**Fazit für die App:** Der „KI-Look“ entsteht weniger durch einzelne Effekte als durch *Gleichförmigkeit*:
jede Einstellung gleich lang, jede mit Überblendung, jede mit gleichmäßigem Ken-Burns. Menschlich wirkt:
ein starkes, ruhiges erstes Bild, danach Aufbau; fast nur harte Schnitte; Bewegung, die an- und ausläuft.

## Umgesetzt in v1.8
- **Hook:** erste Einstellung 1–2 Takte (ca. 2–4,5 s), Auswahl per Bild-Ästhetik (`choose_hook` + `frame_aesthetics`:
  Farbigkeit nach Hasler & Süsstrunk, Kontrast, mittlere Detaildichte, Belichtung) über mehrere Stellen jedes Clips,
  langsamer Push-in statt Schwenk, keine Effekte auf dem Hook.
- **Tote Bilder** (schwarz, Abspann, Testbild) werden per Stichprobe erkannt und gegen bessere Stellen getauscht (`polish_picks`).
- **Übergänge:** Lichtmaske und Licht-Lecks zwischendrin entfernt (sahen wie Fades aus); Übergangs-Chance an Phrasen
  0,55 → 0,3 – meist harter Schnitt; aus dem Hook heraus darf einmal eine Bewegung (Whip/Zoom) kommen.
- **Organische Kamera:** Schwenk mit Ease-in/out (Kosinus), höchstens ~3 % Bildbreite pro Sekunde, Zoom 1,07–1,13
  statt bis 1,18, dazu 0,2 % „Atmen“ aus zwei überlagerten Sinuswellen (wie aus der Hand gehalten).
- **Look „Organisch“:** +Wärme, +Belichtung, +Kontrast leicht (Bakhshi), feines Korn, Halation (Lichter leuchten weich),
  leichte Vignette.

## Bibliotheken aus dem Nutzer-Chat geprüft (MoviePy, OpenCV, Awesome-Python)
- **MoviePy 2.x:** bequem (Clips als Python-Objekte), rechnet Effekte aber Bild für Bild in numpy – für 1080×1920 mit
  Look-Filtern deutlich langsamer als unsere ffmpeg-Filterketten und eine Abhängigkeit mehr. Bringt keine Funktion, die
  ffmpeg nicht schon kann → **nicht umsteigen** (gleiche Einschätzung wie in RECHERCHE.md).
- **OpenCV (`opencv-python-headless`):** lohnt sich für zwei Dinge, die ffmpeg nicht kann:
  1. **Gesichter/Personen erkennen** (DNN-Gesichtsdetektor) → Hook bevorzugt Bilder mit Menschen (Retention-Daten oben),
  2. **Smart Reframing** für 9:16: Ausschnitt folgt dem Hauptmotiv (Saliency/Optical Flow) statt Zufallsschwenk,
  3. Bewegungsrichtung per Optical Flow → Match-Cuts.
  Kosten: ~35 MB Paket. → als optionaler nächster Schritt in der ROADMAP, wie KI-Takt lazy nachinstalliert.
- **Awesome-Python (Audio/Video):** PyAV, ffmpeg-python, scenedetect, librosa, pydub – entweder schon geprüft
  (PySceneDetect: schlechter als unsere Erkennung bei dunklem Archivmaterial) oder durch eigene Lösungen abgedeckt.

## Quellen (Teil 2)
- Lang (LC4MP) – Überblick: https://en.wikipedia.org/wiki/Limited_capacity_model_of_motivated_mediated_message_processing
- Cutting, DeLong & Nothelfer 2010, *Attention and the Evolution of Hollywood Film*: https://journals.sagepub.com/doi/10.1177/0956797610361679
- Smith & Henderson 2008, *Edit Blindness*: https://jov.arvojournals.org/article.aspx?articleid=2122396
- Musikvideo-Schnitt und Beat (arXiv): https://arxiv.org/pdf/2108.00970
- Message Sensation Value in Kurzvideos (arXiv): https://arxiv.org/pdf/2604.19995
- Low-Level-Videomerkmale und Engagement (MDPI): https://www.mdpi.com/2076-3417/13/4/2426
- Reber, Schwarz & Winkielman 2004, *Processing Fluency and Aesthetic Pleasure*: https://pages.ucsd.edu/~pwinkielman/reber-schwarz-winkielman-beauty-PSPR-2004.pdf
- Berlyne revisited / Komplexität und Gefallen (Marin et al. 2016): https://www.frontiersin.org/articles/10.3389/fnhum.2016.00536
- Fraktale und Ästhetik (Spehar et al.): https://pmc.ncbi.nlm.nih.gov/articles/PMC4585069 · https://pmc.ncbi.nlm.nih.gov/articles/PMC4937063
- Datta et al. 2006, *Studying Aesthetics in Photographic Images*: https://link.springer.com/content/pdf/10.1007/11744078_23.pdf
- Bakhshi et al. 2015, *Why We Filter Our Photos*: https://ojs.aaai.org/index.php/ICWSM/article/view/14622
- Bakhshi et al. 2019, *Filtered Food and Nofilter Landscapes*: https://ojs.aaai.org/index.php/ICWSM/article/view/3211
- Palmer & Schloss 2010, Ökologische Valenz-Theorie (Farbvorlieben): https://pmc.ncbi.nlm.nih.gov/articles/PMC2889342
- Berger & Milkman 2012, *What Makes Online Content Viral?*: https://faculty.wharton.upenn.edu/wp-content/uploads/2011/11/Virality.pdf
- Kamerabewegung und Emotion (Frontiers 2023): https://pmc.ncbi.nlm.nih.gov/articles/PMC10352452
- Emplifi, Reels-Daten (Hersteller): https://emplifi.io/resources/facebook-reels-data/
- Lo-Fi-Behauptungen (nur Hersteller, schwach): https://brandlens.io/blog/the-rise-of-lo-fi-video-content-what-agencies-need-to-know/
- MoviePy: https://github.com/zulko/moviepy · OpenCV: https://opencv.org/ · Awesome Python (Audio & Video): https://awesome-python.com/categories/audio-video-processing/

## Teil 3 (v2.0): Übergänge als Kamerabewegung statt Blende

Anlass: Nutzer 05.12. – *„die Übergänge sind so billig und immer gleich, auch wenn ich neu schneiden lasse … das ist
das Herzstück“*. Befund im Code: (1) die Übergänge waren ffmpeg-`xfade`-Vorlagen (slideleft, circleopen, zoomin,
fadeblack, pixelize) – zwei Bilder werden ineinander geschoben/geblendet, das ist genau der Präsentations-Look;
(2) der Zufall wurde aus dem Zeitstempel des Videos abgeleitet → „neuer Schnitt“ rechnete exakt dieselben Übergänge.

Wie Cutter in Musikvideos/Edits „unsichtbare“ Übergänge bauen: Die Bewegung trägt über einen **harten Schnitt**.
Die alte Einstellung beschleunigt weg (Reißschwenk, Zoom, Fokus weg, Überbelichtung), Schnitt, die neue landet in
derselben Bewegung und beruhigt sich. Das Auge folgt der Bewegung und sieht den Schnitt nicht (vgl. Match-Action/Edit
Blindness, Teil 2). Es werden nie zwei Bilder übereinander gezeigt.

Umsetzung (`edge_filters()`, läuft pro Einstellung in derselben Filterkette wie Kamera und Look):

| Art | raus (letzte ~0,2 s) | rein (erste ~0,2–0,3 s) | wann |
|---|---|---|---|
| Reißschwenk | Zoom bis 1,24 + Verschiebung 11 % mit ease-in, Bewegungsunschärfe in 4 Stufen bis σ 46 | aus derselben Richtung, ease-out | Phrasen, Hook-Ausgang |
| Zoom-Durchflug | Zoom bis 1,65 (quadratisch) + Unschärfe | startet bei 1,45 und setzt sich | Drop, Hook |
| Unschärfe-Schnitt | Fokus weg (σ 26), leicht heller | Fokus kommt zurück | ruhige Looks (Traum, Dusk, Organisch) |
| Blitz-Schnitt | Überbelichtung steigt | weiß, fällt schnell ab | Drop, Film/VHS |
| Glitch | RGB-Versatz + Zittern 3 Stufen | dito | nur mit Chaos |

Regeln: höchstens an Phrasen-Grenzen (4 Takte), aus dem Hook, auf dem Drop; ≥ 2,5 s Abstand; nie dieselbe Art
zweimal hintereinander; Dauer ±10–15 % gewürfelt. Gemessen: Renderzeit pro Einstellung unverändert (1080×1920,
60 Bilder ~5,3 s mit und ohne Übergang), Bildstreifen um den Schnitt geprüft.

## Teil 4 (v2.3): Farbe, Tempo, Bewegung, Bild-KI

| Technik | Warum | Umsetzung |
|---|---|---|
| Farbabgleich | Stockclips aus vielen Kameras wirken zusammengewürfelt; Coloristen gleichen erst an („balance“), dann kommt der Look („grade“) | Kanal-Mittel + Helligkeit/Kontrast je Einstellung, 60 % zum gewichteten Median |
| 3D-LUT | Eine LUT verbiegt Farbe abhängig von Farbton **und** Helligkeit (Schatten türkis, Haut warm, Lichter weich) – das kann eq/colorbalance nicht | selbst berechnete .cube (33³), `lut3d` tetraedrisch |
| Tempo-Rampe | Standard in Musikvideos/Edits: Energie wird vor dem Drop aufgebaut und entladen | Rampe über ganze Schläge, setpts quadratisch, Bewegungsunschärfe |
| Match-Cut / Bewegungs-Kontinuität | Läuft Bewegung über den Schnitt in dieselbe Richtung weiter, sieht das Auge den Schnitt kaum (Edit Blindness, Teil 2) | globale Verschiebung 64×36, Tausch gleich langer Einstellungen |
| CLIP | Texttafeln, Abspann, Screenshots sind für Bewegungs-/Helligkeitsmessung „gutes“ Bild | Zero-Shot gegen Text-Beschreibungen, gegen echtes Archiv-Material abgestimmt |

## Spracherkennung für Gesang – Kandidaten (Nutzer-Hinweis 05.12., geprüft)
| Modell | Gesang + Musik? | Wortzeiten | Lokal auf dem Mac | Einschätzung |
|---|---|---|---|---|
| faster-whisper large-v3-turbo (heute) | nicht dafür trainiert, Wortzeiten in Musik unzuverlässig | ja (ungenau) | ja, CPU int8 | bleibt Standard |
| **Qwen3-ASR 1.7B/0.6B** + **Qwen3-ForcedAligner-0.6B** | **ja – README nennt „Singing Voice, Songs with BGM“**, ganze Songs mit Musik ~14,6 % WER (Englisch, Herstellerangabe) | ja, eigener LLM-Aligner (Wort/Satz, bis 5 min, 11 Sprachen) | über `qwen-asr`/transformers + PyTorch (haben wir schon für den KI-Takt) | **bester Kandidat für v1.9** – Aligner auf Gesang aber nicht separat belegt → A/B-Test mit deinen Songs |
| NVIDIA Parakeet TDT 0.6B v3 (sherpa-onnx) | nur Sprache getestet | ja, Deutsch ~80–90 ms Abweichung bei Sprache (Drittprojekt) | ja, sehr schnell | Gesang unbekannt |
| Cloud (ElevenLabs Scribe, Deepgram, AssemblyAI) | teils gut | ja | nein – Song muss hochgeladen werden, Schlüssel + Kosten | nur als Option, nicht Standard |

Quellen: Qwen3-ASR README https://raw.githubusercontent.com/QwenLM/Qwen3-ASR/main/README.md · Technischer Bericht
https://arxiv.org/html/2601.21337 · Alibaba Cloud Blog https://www.alibabacloud.com/blog/602843 ·
Parakeet TDT v3 https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3 · Voz (Zeitmessung Deutsch) https://huggingface.co/desert-ant-labs/voz ·
ElevenLabs-Tutorial https://elevenlabs.io/de/blog/python-speech-recognition-tutorial
