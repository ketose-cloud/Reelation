# Stand 31.12.2026 – v3.18

Kurzfassung für einen Neustart (neue Sitzung, Projekt). Die Regeln und die ganze Geschichte stehen in `CLAUDE.md`, Offenes in `docs/ROADMAP.md`.

## Wo alles liegt
- `main` = v3.18 und zugleich der Update-Kanal: Jede installierte App holt sich von dort die neue Version. Nur fertige, getestete Versionen dorthin.
- Geändert wird in `src/teile/` und `src/seite/`, danach `python3 scripts/bauen.py`. `src/reelgen.py` nie von Hand ändern.
- Deine Songs, Texte, Clips und Schlüssel liegen nur auf dem Mac unter `~/ReelGenerator`, nicht im Repo.

## Was läuft
- Startseite „Wand“: acht Formate (Clips zusammenschneiden, mit oder ohne Text), fertiges Video, Schnittstudio (= Mini-Musikvideo; mehrere Clips, Timeline, Personen-Effekte), Tech-Video (Ableton/FL-Projekt als Animation).
- Vorschau = Video bei allen Text-Stilen, Timing legt sich von selbst auf die Stimme, einzelne Einstellungen tauschen, Text live über dem Bild.
- Vom Mac bestätigt (Bericht 25.12. 05:10, v2.56): läuft als eigene App im Dock, „soweit funktioniert alles“.

## Neu in v3.18
- Datamosh-Übergang rein, ohne Blende (`mosh_fluss()`, `mosh_sog()`), umschaltbar „Aus der Mitte“ / „Aus der Ecke“. Vorschau und Video teilen sich denselben Strom (`mosh_merk()`).
- Linse, Negativ und Bildschirm laufen selbst über den Schnitt, statt ihn mit Wischen und Licht zu verdecken.
- Von Gabriel erfahren: Ist das Datamosh jetzt so rein, wie er es meint? Als Nächstes: Proben für abgespacedere Effekte.

## Neu in v3.17
- Text lässt sich auch nach dem Senden wechseln, Schnitte und Effekte bleiben (`finNeu()`, `text_merken()`). Das Bild ohne Text bleibt dafür 3 Tage liegen.
- Offen aus demselben Bericht: „zoom in oder out als Einstellung beim Zoom wäre gut“ (30.12. 23:43).

## Neu in v3.16
- Schnittstudio: Mit dem ersten neuen Clip im nächsten Projekt gehen die Import-Kopien der alten in den Papierkorb (`aufnahmen_weg()`, `recPutzen()`). „Neues Video“ leert auch das Schnittstudio.
- Papierkorb leeren muss Gabriel selbst, erst dann ist der Platz frei.

## Neu in v3.15
- Schnittstudio: einzelne Szenen näher ranholen, direkt im Bild (`36_naeher.js`, Stück.n = {z, x, y}).
- Von Gabriel erfahren: Geht das Ziehen mit zwei Fingern auf seinem Trackpad, und reichen 3-fach?

## Neu in v3.14
- Schnittstudio-Videos bekommen ein Rezept (`74_schnittebenen.py`): jedes Stück der Timeline ist eine Einstellung. Danach gehen Übergänge, Szenen-Effekte, Look und Text wie überall.
- „Schnitt“ führt zurück in die Timeline, Effekte wandern beim Neubauen mit. Aufnahmen bleiben in vollem 4K (vorher 1440 px).
- Von Gabriel erfahren: Läuft die Timeline mit 4K flüssig, und wie warm wird der Mac?

## Neu in v3.13
- Datamosh wischt nur noch in eine Richtung, auch über den Schnitt; „Zoom“ fährt durch statt zurück. Offen: Datamosh am Ende (Schleife) dreht an der Naht um.
- Von Gabriel erfahren: Fühlt sich das Zerfließen in seinem Schnittstudio-Video jetzt richtig an?

## Neu in v3.12
- Szene: neue Effekte „Zeit“ und „Chrom“ (`55_szene.py`), auch im Schnittstudio. Fünf schwächere liegen hinter „Mehr“.
- Von Gabriel erfahren: Wie wirken die beiden auf seinen Clips, und welche alten fliegen ganz raus?

## Neu in v3.11
- Effekt-Kacheln sind feste Beispielbilder (`beispiele/`, `scripts/effekt_beispiele.py`, `BEISPIEL_VER`), nur der angetippte Effekt rechnet auf dem Clip.
- Von ihm erfahren: Bleibt der Mac beim Effekte-Setzen jetzt kühler, und erkennt er die Effekte an den Beispielen?

## Neu in v3.10
- Effekte im Ergebnis: Ein Effekt auf einem Clip kann nur auf einem Teil laufen (Hälften oder Ränder ziehen, Feld `t` am Punkt), mehrere Effekte nacheinander in einem Clip.
- Offen: Gabriel will die Effekte aussortieren und die übrigen besser machen („Effekt-Library mit krassen, einzigartigen Effekten füllen, aber auch aussortieren“). Nichts entfernen, bevor er gewählt hat.

## Neu in v3.9
- Startseite „Wand“ (von Gabriel aus drei Entwürfen gewählt): Formate gleich groß, Angetipptes wächst. Zweite Wahl war die Ziehharmonika, der Satz fiel durch.
- „Mini-Musikvideo“ heißt in der Oberfläche „Schnittstudio“. Umgebaut ist der Schnittplatz selbst nicht.
- Von Gabriel erfahren: Gefällt die Wand mit seinen eigenen Clips, und ist das Wachsen beim Antippen angenehm?

## Neu in v3.8
- Datamosh im Ergebnis ist ein Übergang (`mosh_fluss()` in `54_mosh.py`, Arten `fluss` und `ecke`): 6 Bilder vor dem Schnitt bis 17, 26 oder 36 danach („Kurz“, „Mittel“, „Lang“), auf dem Takt oder einem Schnitt.
- Effekte in zwei Gruppen (`PK_SCHNITT`, `PK_CLIP` in `23_punkte.js`), in der Szene auch die Personen-Effekte aus dem Mini.
- Von Gabriel erfahren: Verbinden sich seine Clips so gut wie beim Turm, und wie lange rechnen die Personen-Kacheln auf dem Mac?

## Neu in v3.7
- Mini: Datamosh-Arten „Um dich herum“ und „In dir“ (`MoshMaske` in `54_mosh.py`), von Gabriel aus drei Proben gewählt.
- Von Gabriel erfahren: Sitzt die Maske an seinen Aufnahmen, und wie lange rechnet sein Mac daran?

## Neu in v3.6
- Datamosh endet auf einem Schnitt und ohne Überblendung. Effekt-Kacheln und Vorschau rechnen groß genug und sehen deshalb aus wie das fertige Video.
- Von Gabriel erfahren: Passt das Ende vom Datamosh jetzt, und kommen die Vorschauen auf dem Mac schnell genug?

## Neu in v3.5
- Text im Hochformat: Abstand zu den Knöpfen der Apps (Schablonen von Gabriel), bleibt mittig. „Sternchen“ dichter.
- Von Gabriel erfahren: Passt es in TikTok und Instagram wirklich, und ist „Vollschreiben“ noch groß genug?

## Neu in v3.4
- Startseite repariert (Fragezeichen-Bild, lief in die Fußleiste, blasse Überschrift, leere Kästen).
- Klick in die Leiste spielt ab genau da, nichts läuft mehr im Kreis.
- Clip tauschen: immer Vorschläge, dazu eigene Clips, die nicht im Video sind; ‹ › blättert, „Übernehmen“ lässt den Clip offen.
- Offen: auf dem Mac ansehen. Gabriel findet das Tauschen und die Navigation dort noch mühselig.

## Neu in v3.3
- Song-Auswahl: ein Eintrag je Song (`77_gleich.py`). Clips und andere Dateien werden am Ton erkannt, V2/Remix auch am Namen, es gilt die zuletzt geladene Datei. Textstellen zählen zusammen, Text wandert mit.
- Von Gabriel erfahren: Stimmen die Gruppen bei seinen Songs? Im Log steht je Treffer „GLEICHER SONG: …“ mit Punkten. Gezählt werden Textstellen, nicht Videos.

## Neu in v3.2
- Schnitt: findet Personen, fremde Schnitte im Clip und Wackeln, schneidet nur noch mit klarem Motiv nah ran, „Digicam“ ohne weiße Flächen.
- Von Gabriel erfahren: Gefällt der Schnitt mit seinen Clips? Ist er ihm ohne die vielen Ranschnitte zu ruhig?

## Neu in v3.1
- Neuer Ablauf (Thread „Ablauf vom Clip zum Video umbauen“): Startseite, Ergebnis mit den Reitern Schnitt, Effekte, Text, Look, Clips behalten, Rest neu mischen, höchstens drei Vorschläge.
- Im Container durchgespielt: 1, 3 und 6 Clips, gestaucht, ohne Text, fertiges Video, Mini, kleine Fenster, alte Videos. Auf dem Mac noch nicht gesehen.
- Von Gabriel erfahren: Passt die Bedienung im Alltag, treffen die Vorschläge, sind die drei Tempos richtig?

## Neu in v3.0
- Text-Timing hört Laut für Laut (`61_buchstaben.py`, 355 MB, lädt im Hintergrund), „Timing neu“ wirkt, alter Weg bleibt als Rückfall und Schalter.
- Von ihm erfahren: Sitzen die Wörter in seinen Songs? Kommt der Text lieber einen Hauch früher (lernt ab 6 Korrekturen)?

## Neu in v2.99
- Kasten in der Welle: Antippen verschiebt ihn, nur die Griffe ändern die Länge (`moveRegion()`, `34_effekte.js`), Zurück ab dem ersten Klick.
- Drop-Strich, `findDrop()` und das Feld `drop` sind raus. Neue Videos haben keinen Drop, alte Rezepte behalten ihren.

## Neu in v2.98
- Datamosh endet ohne Klötzchen, Effekt-Bilder beim Setzen viel schneller, Neu mischen fängt ohne alte Effekte an, Akzent „Schmal“ raus.
- Neue Bedienung zum Effekte-Setzen: Prototyp fertig, wartet auf Gabriels Wahl unter den Entwürfen (Thread „Ablauf vom Clip zum Video umbauen“).

## Neu in v2.97
- Schnitt mit 5 und mehr Clips: Szenen-Planung wie bei 2 bis 4 Clips, kein Clip kommt zu früh wieder (`zu_frueh()`, `scene_faktor()`).
- Von ihm erfahren: Gefällt der Basis-Schnitt ohne Effekte, sind die Szenen lang oder kurz genug?

## Neu in v2.96
- Song-Auswahl als Liste: zuletzt benutzt oben, je Song die Zahl der Textstellen und ein Balken, wo sie liegen (`songs_liste()`, `songListe()`).
- Auf dem Mac noch nicht gesehen: stimmen die Zahlen für seine alten Songs (kommen aus dem Log)?

## Neu in v2.95
- Effekt-Punkte selbst setzen (`58_punkte.py`, `23_punkte.js`): 14 bewegte Vorschauen an der gewählten Stelle, in der Leiste ziehen, Farbe, löschen, ⌘Z. In voller Größe gerechnet wird erst bei „Übernehmen“ (oder beim Senden).
- Auf dem Mac noch nicht gesehen: Tempo der Vorschauen und ob die kleinen Videos in Safari/WebKit sauber mitlaufen.

## Neu in v2.94
- Knopf „Mix“ (`57_mix.py`): je 9 s höchstens ein großer Effekt (jeder nur einmal), dazwischen Akzente, dazwischen sauberes Bild. Nochmal tippen = andere Idee. Ersetzt „Passend“; alte Videos damit bleiben, wie sie sind. Einzelne Effekte sind eingeklappt.
- Datamosh neu (`mosh_strom(malen=True)`) und je Stelle vorher klein zur Probe gerechnet (`mosh_probe()`).
- Von ihm erfahren: passt die Auswahl an seinen Clips? Im Log steht „MIX n: …“ mit den Punktzahlen.

## Neu in v2.93
- „Sternchen“ gotisch, mit acht Symbolen, die leicht flackern (nur die Symbole). Auf dem Mac noch nicht gesehen.

## Neu in v2.92
- Bild-Effekt „Akzente“ aus Gabriels Aufnahme vom 27.12. (`56_akzente.py`): kurz auf dem Schnitt, sieben Arten im Wechsel. Knopf „Effekt“ neben dem Video, im Mini je Stück; „Passend“ kann sie vorschlagen.
- Von ihm erfahren: welche Arten bleiben, ob „Öfter“ dezent genug ist.

## Neu in v2.91
- Effekt „Passend“: sucht Effekt und Stellen nach Bild und Song aus, nochmal tippen = nächste Idee. Stellen stehen mit Grund darunter und sind anklickbar.
- Offen: Urteil von ihm an echten Clips; die Schwellen in `passt_bild()` sind nur an Testclips abgestimmt (im Log steht „PASSEND: …“ mit allen Punkten).

## Neu in v2.90
- Text-Stil „Sternchen“ nach Gabriels Bild, mit eigener Schrift (`schriften/`, gebaut mit `scripts/schrift_sternchen.py`). Auf dem Mac noch nicht gesehen.

## Neu in v2.89
- Mehrere Clips auf einmal reinziehen: alle sofort verschoben, je eine Kachel „in Arbeit“, zwei gleichzeitig vorbereitet (`own_ziehen()`, `_zieh_lauf()`).
- Verschieben (v2.65) vom Mac bestätigt (Bericht 27.12. 22:39). Ob das Fenster nur eine Datei bekam, steht ab jetzt im Log: „REINGEZOGEN: … im Fenster, … vom Finder“.

## Neu in v2.88
- Gabriel zur gelben Schrift („Untereinander“): „cool, aber die Aufteilung war völlig joppe“. Zeilen werden jetzt nach Sinn zusammengelegt (`satzGruppen()`), Plakat/Mix/Vollschreiben brechen nach Sinn um.
- Im nächsten Bericht nachsehen, ob er „Untereinander“ jetzt behält (Text-Stil danach nicht mehr gewechselt) und ob er „Zeilen zusammen“ bei anderen Schriften anschaltet.

## Neu in v2.87
- Anzeige „Tippen“ gleichmäßiger, Vertipper auch in schnellen Zeilen (`tipp_plan()`, `tipp_fehler()`). Gabriel fand es vorher „bissl hackelig, aber schon sehr nah dran“: nur noch fein nachstellen.
- v2.86 lief auf seinem Mac ohne Hänger und ohne fehlenden Text (Bericht 27.12. 21:42).

## Neu in v2.86
- Gabriels Bau hing mit v2.85 37 Minuten beim Text (zweiter Versuch der neuen Kontrolle). Text wird jetzt selbst aufgelegt (`text_malen()`), mit Wächter und Ersatzweg.
- Ursache auf dem Mac nie nachgestellt. Im nächsten Bericht nach „ffmpeg:“, „TEXT FEHLT vielleicht“, „Text auflegen ging nicht“ und „HÄNGT seit“ suchen.

## Neu in v2.85
- Text fehlte in fertigen Videos (Kopierer + Tippen/Wort, seit v2.64). Behoben, die App prüft jetzt jedes Video selbst, und `scripts/pruefe_text.py` läuft vor jedem Ausliefern.
- Tech-Videos ruhen auf Gabriels Wunsch (27.12.): Ergebnis noch zu schlecht. Nicht von selbst weiterbauen.

## Neu in v2.73
- Vier Bild-Effekte aus seinen Beispielen (`55_wirkung.py`): Riss, Lichtpunkte, Zeichen, Gravur (Gravur nur im Mini). Auswahl „Effekt“ neben dem fertigen Video, im Mini je Stück.
- Untertitel „Kursiv fein“ (`filmfein`).
- Auf dem Mac ansehen: Rechenzeit, Riss an seinen eigenen Himmeln, Gravur mit ihm nah vor der Kamera (im Test waren nur kleine Personen).

## Neu in v2.84
- Tech-Video von Grund auf neu, alle sechs alten Stile sind raus: Strom, Raum, Spur (Gabriel hat die Proben am 27.12. freigegeben) und Midi-Art mit elf Formen. Jeder Stil hat eigene Regler, dazu „Würfeln“ und eigene Farbe.
- Dateien: `83_tech_gl.js` (gemeinsame WebGL2-Bühne), `83_tech_strom.js`, `83_tech_raum.js`, `83_tech_spur.js`, `83_tech_midi.js`.
- Auf dem Mac noch nicht gesehen: Tempo der Vorschau, Safari/WebKit überhaupt (braucht `EXT_color_buffer_float`).
- Nächster Schritt: die einzelnen Tonspuren vom Mac lesen (Pfade stehen in der Projektdatei), damit Stimme, 808 und Hats getrennt reagieren.

## Neu in v2.83
- Tech-Video: Figur zum Songtext in allen sechs Stilen (`83_studio_figuren.js`, `83_studio_motiv.js`), 45 Figuren, Low-Poly oder ASCII. Mit eigenem Clip in „Wellen“/„Code“ gibt es keine Figur.
- Auf dem Mac noch nicht gesehen: Tempo der Vorschau, Wortwahl an seinen echten Texten.

## Neu in v2.82
- Tech-Video: „abgehackt“ meinte den Bildaufbau (seine zwei Bilder: Saiten und Ringe endeten an der unsichtbaren Kante der sicheren Zone). Motive laufen jetzt durchs ganze Bild, `m.Z` gilt nur noch
  für Name, Text und Tonlagen.
- In Arbeit: Motiv aus dem Songtext (Gabriels Idee vom 26.12.: je Video eine Figur aus Zeichen oder Low-Poly, passend zu einem Wort).

## Neu in v2.81
- Tech-Video: Gabriel meinte mit „hakt“ das Beispielvideo selbst, nicht den Mac. Ursache war die Bewegung im Stil (zu schnelles Schwingen, wandernde Linien), nicht die Lage zum Song
  (an vier Songs nachgemessen: höchstens 0,01 s, bei allen Spuren mit klarem Anschlag). Dazu lag das Verzeichnis im zusammengesetzten Beispiel am Dateiende.

## Neu in v2.80
- Tech-Video, Stil „Wolken“ (`83_studio_wolken.js`) nach seinem Bild mit den Farbwolken, Palette „Licht“. „Sand“ ist raus (Gabriel: „bis auf das mit diesem Labyrinth gefallen die mir jetzt alle“),
  bleibt in der Git-Geschichte bei v2.79. Sechs Stile.
- Offen: Gabriel meldete, dass Vorschau und Video auf dem Mac „komisch aussehen, auch vom MIDI“. Sein letzter Bericht war v2.77 mit 5:4 (in v2.78 behoben). In WebKitGTK läuft alles im Takt.
  Im nächsten Bericht nachsehen: „TECH-VIDEO: Datei gegen Vorschau“ und `tech_vorschau` (Bilder je Sekunde, Ton gegen Uhr).

## Neu in v2.79
- Tech-Video: Gabriel fand v2.77 „lieblos“, den Namen „viel zu weit drunten“ und den Text „immer an der gleichen Stelle“. Jetzt hat jeder Stil seinen eigenen Satz,
  der Text gehört zum Motiv, Name und Titel stehen oben. Auf dem Mac ansehen.

## Neu in v2.78
- Export in 5:4 (1350 px) war auf dem Mac schräg verzerrt: Safari überliest `layout` beim `VideoFrame`. `mmDicht()` übergibt das Bild ohne Füllbytes, die Farbprobe prüft jetzt mit krummer Breite.
- Der nächste Bericht sollte „MOTOR: Farb-Weg begrenzt“ und ein gerades 5:4-Video zeigen.

## Neu in v2.77
- Tech-Video in die sichere Zone geholt und stark reduziert (Gabriel: „weniger ist mehr … goldener Schnitt … unter einer Sekunde“). Feld `m.Z`: hochkant 810 × 1310 von 1080 × 1920, oben 230, unten 380 frei.
- „Saiten“ (vorher Messblatt) und „Ringe“ (vorher Rauch) sind neu, die Schlüssel heißen weiter `blatt` und `koerper`. „Code“ darf das Bild füllen.
- Auf dem Mac ansehen.

## Neu in v2.76
- Tech-Video, sechster Stil „Code“ (`83_studio_code.js`): Leuchtturm-Szene aus Zeichen, Songtext als Eingabezeile, darunter der passende Code. Clip geht auch hier.
  Sechs Stile sind einer mehr, als der Nutzer wollte (4 bis 5). Ob einer rausfliegt, entscheidet er.

## Neu in v2.72
- Tech-Video von Grund auf neu („noch ziemlich trashig … super KI-generiert“): Messblatt, Wellen, Schrift, Rauch, Sand ersetzen alle sechs Stile aus v2.69/2.70.
  Wellen und Schrift waren die Ideen, die ihm gefielen („die Umsetzung war noch sehr trashig“). Regeln dafür in `CLAUDE.md` unter v2.72.
- Auf dem Mac ansehen: Wirkung, Tempo (Wellen, Rauch und Sand rechnen Zehntausende Punkte je Bild), eigener Clip in „Wellen“.

## Neu in v2.75
- Drei Bild-Effekte mehr (`55_wirkung.py`): Brechung, Bewegung, Dreiton, in Video + Text, Squash und Mini. Auf dem Mac noch nicht gesehen.

## Neu in v2.74
- Datamosh neu gerechnet (H.264 statt MPEG-4): Der neue Clip malt sich aus dem alten, nur an Schnitten zwischen verschiedenen Clips, bis zum nächsten Schnitt.

## Neu in v2.71
- Datamosh (`54_mosh.py`): in Video + Text und Squash neben dem fertigen Video (Aus/Drop/Öfter/Immer), im Mini als Effekt je Stück (Beides/Schmelzen/Ziehen).
- Auf dem Mac ansehen: Stärke, Rechenzeit, Wirkung bei seinen eigenen Aufnahmen.

## Neu in v2.70
- (seit v2.72 ersetzt) Tech-Video, sechster Stil „Raum“ (`83_studio_raum.js`): Punktraum, Boden aus Sechzehntel-Kämmen, Staubkörper oder eigener Clip als Block-Wand. Der Nutzer wollte
  4 bis 5 Stile: Er soll sagen, welcher rausfliegt.

## Neu in v2.69
- Tech-Video hat jetzt fünf eigene Stile (Partitur, Module, Streifen, Schrift, Glas) statt der 16 Ansichten. Acht Paletten × „Farben tauschen“, je Stil gemerkt.
- Ohne Projekt hört `stHoeren()` Schläge und Töne aus dem Song. Auf dem Mac noch nicht gesehen: Tempo und Wirkung.

## Neu in v2.68
- Vierter Modus „Tech-Video“: Projektdatei (`.als`/`.flp`) + fertiger Song → 16 animierte Ansichten, Text an/aus, sechs Farbwelten, 1080p mit 60 Bildern.
- Auf dem Mac ansehen: Läuft die Vorschau flüssig, wie lange dauert ein Video, gefällt die Stärke der Vibration? Im Container war kein Grafikchip.
- Bewusst nicht dabei (aus seinen Vorbildern): Tinte/Rauch, neblige 3D-Räume, eingebettete Fotos.

## Neu in v2.67
- Text-Stil „Untereinander“ (`turm`): ein Wort je Zeile, TikTok Sans, blassgelb, flach. Standard: Wort für Wort, zwei Zeilen je Säule.

## Neu in v2.66
- Text setzen ist deutlich schneller (gleiche Bilder), zeigt Prozent im Bild, und ein neuer Klick löst den alten ab. Vorher 22 s ohne sichtbare Rückmeldung (Kopierer + Tippen).
- Auf dem Mac ansehen: Was steht im Log bei „MOTOR Text: … Bilder in … s“? Vorher 22,0 s für 174 Bilder.

## Neu in v2.65
- In „Clips“ reingezogene Videos werden nach Reel-Clips verschoben statt kopiert (`own_ziehen()`); die Reihe wird nach jeder Datei neu gezeichnet.
- Auf dem Mac ansehen: Steht im Log „EIGENER CLIP verschoben“? Wenn nicht, kennt pywebview den Pfad nicht und es wurde kopiert.

## Neu in v2.64
- Text steht als ganzer Block genau in der Mitte (vorher nur die erste Zeile). Umbruch spart Zeilen (`CAP_LUFT`), Oberfläche bis 1840 px breit, Auswahlfelder so hoch wie Knöpfe.

## Neu in v2.63
- Fenster öffnet immer bildschirmfüllend (zwischen Menüleiste und Dock). Vom Mac bestätigt (Log: 1512×949).

## Neu in v2.62
- Logo lädt sich in zufälligem Abstand (14–90 s) auf, Licht zieht durch; beim Bauen = Fortschritt, bei „fertig“ und „gesendet“ entlädt es sich.
- Sanfte Bewegung bei Schritten, Knöpfen, Startseite, Fenstern (`70_leben.css`, `90_leben.js`), Schalter „Animationen“ in den Einstellungen.
- Auf dem Mac ansehen: Gefällt der Abstand? Stellschraube `lgPause()`.

## Neu in v2.61
- Selbst-Test der Texterkennung läuft nur, wenn er zwei Minuten nichts macht, und setzt nach Pausen fort (`tune_teil.json`).
- Zoom-Suche nur noch bei eigenen Clips, nicht bei Stock-Clips.
- Vom Mac bestätigt (v2.59): gefilmter Zoom kommt ganz ins Video, Schnitte liegen auf dem Takt.

## Neu in v2.60
- Knopf „Pexels ↗“ neben „Suchen“: öffnet den Suchbegriff bei Pexels im Standardbrowser (`min_duration=15`), je Begriff ein Tab.

## Neu in v2.59
- Gefilmter Zoom kommt auch beim Neu mischen/neuen Schnitt ins Video, auch bei Videos von vor v2.58 und bei wenig Material.
- „Text erkennen“ übernimmt eine schon laufende Erkennung; Rendern wartet, solange iPhone-Clips neue Farben bekommen.
- Vom Mac bestätigt (v2.58): iPhone-Farben passen.

## Als Nächstes auf dem Mac ansehen
1. Selbst-Test: steht im Log „SELBST-TEST macht Pause“ und später „macht weiter“, und kommt irgendwann „MODELL-TEST ERGEBNIS“?
2. Zoom: kommt er an einer guten Stelle, oder soll er auf den Drop?
3. Tippen aus v2.57: zu viele oder zu wenige Vertipper? Stellschraube in `tipp_plan()` (`0.6` = Wahrscheinlichkeit je Wort).
4. iPhone-Aufnahmen im Mini-Musikvideo, die vor v2.58 geladen wurden, neu laden (das Original wird dort nicht aufgehoben).
5. Noch ohne Rückmeldung aus v2.56: Gesangsspur, Test des großen Sprachmodells („MODELL-TEST ERGEBNIS“ im Bericht).

## Entschieden – nicht wieder vorschlagen
Kein Sicherheitsnetz, kein Coverr, keine Clips mit Namensnennung (YouTube, Wikimedia CC-BY), kein Pexels-Sammeln, kein Scraping, kein Umzug auf Swift,
kein AirDrop-Knopf (Videos zieht er selbst nach Reel-Clips). Beispielbilder sind Anregung, nie Vorlage: Die 16 Ansichten aus v2.68 waren „1:1 nachgebaut“ und zu viele.
„Leuchten“ und „Wärmebild“ sind abgenommen und bleiben, wie sie sind.

## Arbeitsweise
Er schickt nach dem Ausprobieren den Bericht aus der App („Bericht für Claude“) – den zuerst lesen. Antworten auf Deutsch, kurz. Oberfläche: wenig Text, form follows function.
Die Testskripte lagen nur im Arbeitsordner der alten Sitzung und sind nicht im Repo (sie enthalten private Texte).
