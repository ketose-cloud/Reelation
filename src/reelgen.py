#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Reelation (früher „Reel-Generator“)
-----------------------------------
Holt zu deinen Suchbegriffen echte, freie Clips von Pixabay (und optional Pexels),
schneidet sie zusammen, legt einen Look drüber (VHS, Traum, Film, Nacht …)
und speichert ein fertiges MP4. Deinen Song legst du danach drunter.

Start (im Terminal):   python3 reelgen.py          (als Mac-App installieren: python3 reelgen.py --install)
Dann öffnet sich der Browser. Beenden: im Terminal Ctrl+C drücken.
Videos landen in:      ~/ReelGenerator/videos
"""
import math, os, sys, json, base64, random, shutil, subprocess, threading, time, ssl, re, uuid, webbrowser, zlib, types, struct, html, ast
import urllib.request, urllib.parse, urllib.error
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from concurrent.futures import ThreadPoolExecutor

PORT = 8765
HOME = os.path.join(os.path.expanduser("~"), "ReelGenerator")
CLIPS = os.path.join(HOME, "clips")
OUT = os.path.join(HOME, "videos")
EXPORT_DEFAULT = os.path.expanduser("~/Library/Mobile Documents/com~apple~CloudDocs/clip transfer")


def export_dir():
    d = (load_json(CFG, {}).get("export_dir") if os.path.exists(CFG) else "") or EXPORT_DEFAULT
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except OSError:
        return OUT


def copy_sources(src_video, dst_name):
    """Quellenliste bleibt im Arbeitsordner ~/ReelGenerator/videos, passend zum exportierten Video benannt."""
    q = src_video[:-4] + "_quellen.txt"
    dst = os.path.join(OUT, dst_name[:-4] + "_quellen.txt")
    if os.path.isfile(q) and os.path.abspath(q) != os.path.abspath(dst):
        shutil.copyfile(q, dst)
TMP = os.path.join(HOME, "tmp")
CFG = os.path.join(HOME, "config.json")
USED = os.path.join(HOME, "used.json")
SONGS = os.path.join(HOME, "songs")
# Eindeutiger Programm-Name statt Browser-Kennung (Wikimedia & Co. verlangen das, sonst HTTP 429/403).
# Wer mag, trägt in config.json unter "contact" eine Kontaktadresse ein – sie wird dann angehängt.
UA_BASE = "ReelGenerator/%s (lokales Video-Tool; Python-urllib/%d.%d)"
FFMPEG = None
SSLCTX = None

VERSION = "2.48"
CHANGELOG = [
    ("2.48", ["Effekte erkennen dich jetzt richtig: Finger, Haare, Brille, Kragen – auch bei dunkler Hose vor heller Wand",
              "Neu: Nachzieher (Echos hinter dir, in den Farben aus deinem Video) und Strahlen. Schattenriss und Doppelbild sind raus",
              "Aus Lichtpunkte wird Glitzer: eine Galaxie in dir, Sterne schweben und leuchten sanft. Leuchten ist voll deckend, Wärmebild glatter",
              "Kachel „Vollschreiben“ war leer – zeigt jetzt wieder den Stil",
              "Aufgeräumt: Schritte oben genau in der Mitte, gleich breite Felder, Startseite auf einer Linie"]),
    ("2.47", ["Mini-Musikvideo: Schneiden wie in Premiere – dein ganzes Video liegt auf der Timeline, Stelle raus und der Rest rückt nach und läuft weiter. "
              "Kein graues Feld mehr",
              "Zweite Spur (V2), Klinge, Ränder ziehen, Zoom, ⌘X/⌘C/⌘V, Q/W – alle Tasten unter ⌨",
              "Rausgeschnittenes ist nicht weg: liegt unter der Timeline und lässt sich überall wieder reinziehen",
              "Drehen wie in Apple Fotos: Gradrad, der Rahmen bleibt gerade und das Video dreht sich mit",
              "Abspielen ruckelt an den Schnitten nicht mehr"]),
    ("2.46", ["Text-Ränder wie von Hand gesetzt: links und rechts immer Abstand (für die Knöpfe von Instagram/TikTok), "
              "oben und unten dafür nur knapp – in jedem Format",
              "Vollschreiben und Collage gehen nicht mehr bis an den Seitenrand, eine volle Seite nutzt dafür fast die ganze Höhe",
              "Vollschreiben: weniger riesige Lücken im Blocksatz"]),
    ("2.45", ["Text füllt Querformate besser: breitere Zeilen, mehr Wörter pro Zeile und etwas größere Schrift in 5:4, 4:3, 16:9 und 21:9 – "
              "statt eines schmalen Stapels in der Mitte. Hochformat und Quadrat bleiben wie gehabt",
              "Plakat & Co.: Ü/Ä/Ö in Großbuchstaben haben wieder sichtbare Punkte (lagen vorher in der Zeile darüber)"]),
    ("2.44", ["Neuer Text-Stil „Collage“: dunkelrot und weich, die Wörter verstreut übers Bild – schmal und hoch gestreckt, "
              "einzelne riesig (jaja, yaya), gedehnte breit (waaaater) oder senkrecht",
              "Jedes 2.–3. Wort kommt animiert rein, jedes Mal anders: von der Seite, von oben, Buchstabe für Buchstabe, "
              "aufploppen, hochziehen, scharf werden, verwischt"]),
    ("2.43", ["Text: Beim Abspielen ist die laufende Zeile in der Liste markiert und die Liste läuft mit",
              "Eigene Clips: Knopf „↻ Neu laden“ liest den Ordner sofort ein",
              "Auto-Look nimmt seltener Schwarzweiß – dunkles Material zählt nicht mehr als „ohne Farbe“, knapp = nie S/W, "
              "und was du gleich wieder wegmachst, kommt seltener",
              "Suche: Wenig gefunden (z. B. „cullinan“) → sucht allgemeiner mit (Rolls-Royce → Luxusauto)"]),
    ("2.42", ["Effekte je Stück: Stück in der Timeline antippen und Effekt wählen – mehrere Stellen mit verschiedenen Effekten",
              "Jeder Effekt mit Farben zur Wahl und weichem oder hartem Übergang",
              "Personen-Maske genauer (Hände, Kanten)",
              "Rahmen neigen: runde Griffe links und rechts ziehen, Doppelklick = gerade",
              "Spielkopf greifen und ziehen = spulen, Mausrad/Trackpad spult auch",
              "Zurück oder ✕ während ein Video baut bricht es wirklich ab – kein altes Video mehr hinterher"]),
    ("2.41", ["Mini-Musikvideo: neuer Schnittplatz – oben das ganze Video (klicken = hinspringen, ziehen = Stelle markieren), darunter eine Timeline "
              "wie in Premiere: Stellen reinziehen, Doppelklick = teilen, Stück ziehen = umordnen, Ränder ziehen = kürzer, ⌫ = löschen",
              "Zuschnitt an allen vier Ecken und Kanten anfassen",
              "Neu: Effekte mit Personen-Erkennung – Leuchten, Lichtpunkte, Wärmebild, Schattenriss, Doppelbelichtung, fürs ganze Video oder nur ein Stück",
              "Drop-, Anfang- und Lippensync-Knöpfe sind weg – Lippensync passiert von selbst (🎯)"]),
    ("2.40", ["Vollschreiben: die Seite steht jetzt mittig statt oben angeklebt",
              "Vollschreiben: ab und zu kommt eine kurze Zeile riesig – 3, 4 Wörter füllen das Bild; die Größen schwanken stärker",
              "Stil antippen setzt die Größe auf 100 % zurück",
              "Text-Vorschau beim Abspielen hängt nicht mehr: die Bilder der nächsten Zeilen werden vorab geladen"]),
    ("2.39", ["Startseite: Formate als kleine Bilder in echter Form (Reel, Feed, Quadrat, Quer, Breit, Retro, Kino) – drüberfahren zeigt es groß",
              "Squash hat ein klares Icon statt des Balkens drunter",
              "Mini-Musikvideo kann jetzt alle Text-Stile, nicht nur Untertitel",
              "Viel weniger Erklärtexte – kurz und knapp"]),
    ("2.38", ["Neuer Text-Stil „Vollschreiben“: riesige Schrift, oben links beginnend, Wort für Wort schreibt sich die Seite voll – volle Zeilen "
              "springen in den Blocksatz, die Größe wechselt von Seite zu Seite",
              "Video + Text in jeder gängigen Größe: 9:16, 4:5, 1:1, 5:4, 16:9, 4:3, 21:9 (direkt in der Kachel wählen) – Squash bleibt",
              "Mini-Video: „Ton aus deinem Video“ – Bildschirmaufnahme mit Facecam reinladen, Ton bleibt dran, nur noch Text drauf",
              "Mini-Video: ✂ Schnitt – Anfang und Ende einer Stelle setzen, sie fliegt raus und der Rest rückt nach (⌘Z holt sie zurück)",
              "Mini-Video: die letzte Aufnahme startet nicht mehr von selbst – „Letztes Video“ oder ein anderes wählen",
              "Zeitleiste: liegen zwei Zeilen direkt aneinander, verschiebt der breite Griff in der Mitte beide (vorher erst einen antippen = nur der)",
              "Abspielen: ▶ an einer Zeile spielt ab dort bis zum Ende; Tippen oder Klicken in eine Zeile hält an",
              "Text-Stile: Kopierer lebendig (körnige Kanten, Toner, kocht), Gotik schwebt leicht, Sticker raus, Feineinstellungen unter „Anpassen“"]),
    ("2.37", ["Textzeilen: Autokorrektur, Großschreibung und Rechtschreibprüfung sind aus – Slang bleibt, wie du ihn schreibst",
              "Shift+Enter teilt die Zeile jetzt genauso wie Enter (Umbruch innerhalb einer Einblendung: einfach „/“ tippen)",
              "Beim Abspielen läuft die Zeilen-Liste nicht mehr mit, sobald du scrollst, klickst oder tippst – erst beim nächsten Start wieder",
              "Mix: Farbe der Schreibschrift wählbar (Rot, Pink, Gelb, Cyan oder je Zeile wechselnd), kein großer Abstand mehr zur Hauptzeile, "
              "bündig darunter statt nach rechts versetzt – der ganze Block steht mittig im Bild (Kopierer ebenso)"]),
    ("2.36", ["Effekte wie von Hand: Jedes Video bekommt eine eigene Handschrift (Pur, Druck, Fluss, Licht oder Gemischt) – "
              "nicht mehr überall Zoom-Punch und Blitz. Was in den letzten Videos dran war, kommt seltener; manche Videos sind bewusst nur harte Schnitte",
              "Zooms (Hook-Push-in, Zoom-Übergang, Punch) zoomten aus der Ecke oben links und das Bild rutschte schräg weg – jetzt aus der Mitte",
              "Balken im Material (z. B. alte 4:3-Archivfilme) werden jetzt auch erkannt, wenn sie grau, verrauscht, nur auf einer Seite "
              "oder rundherum sind – vorher schob die Kamerafahrt sie ins Bild",
              "Archiv-Material mit breiten Pixeln wird entzerrt, Zeilensprung (Kämme bei Bewegung) wird aufgelöst"]),
    ("2.35", ["Rückgängig + Wiederholen: ⌘Z / ⇧⌘Z (oder ↶ ↷ oben rechts) – für Textzeilen, Zeitleiste, Song-Ausschnitt, Clip-Auswahl "
              "und im Bild-Schritt (Stelle, Zuschnitt, Bereich kürzen, Format). Unten steht kurz, was zurückgenommen wurde",
              "Text-Schritt: Die Zeilen-Liste scrollt wieder (lange Texte waren unten abgeschnitten)",
              "Mini-Zoom war kaum zu sehen und lief aus der Ecke statt aus der Mitte – jetzt mittig und sichtbar (6–10 % je nach Länge), "
              "ruhiger und schneller gerechnet",
              "Gekürzter Bereich im Bild-Schritt bleibt, wenn du zwischen den Schritten wechselst",
              "Kopfzeile bleibt in kleinen Fenstern einzeilig, Erkennen-Knopf ragt nicht mehr raus"]),
    ("2.34", ["Text-Timing: Ausschnitte ab 0:00 lagen komplett 0,3 s zu früh – behoben",
              "Zeilen bleiben stehen, bis das letzte Wort ausgeklungen ist (+0,45 s, so wie du sie bisher von Hand verlängert hast); "
              "kurze Lücken zwischen Zeilen werden überbrückt, nichts blitzt mehr auf",
              "Erfundene Bruchstücke („-0 -c -hung“), wenn kaum Stimme zu hören ist, landen nicht mehr im Text",
              "Die Erkennung testet sich selbst im Hintergrund an deinen korrigierten Zeilen (mit/ohne Stimm-Trennung) und nimmt nur, "
              "was messbar besser ist – nie während du etwas renderst; nach der Erkennung steht, wie viel % du noch ändern musst",
              "„Live einsprechen“ entfernt (wurde nie genutzt)"]),
    ("2.33", ["Untertitel-Höhe: Regler „Höhe“ schiebt den Text höher oder tiefer – im Text-Schritt, im Bild-Schritt direkt am "
              "echten Bild und nachträglich beim fertigen Video",
              "Neues App-Gerüst: die Seite scrollt nicht mehr – oben die Leiste, in der Mitte die Arbeitsfläche, rechts die "
              "Einstellungen, unten EINE Aktionsleiste; nur Listen scrollen in sich",
              "Ein Hauptknopf je Schritt, immer unten rechts (Clips: „bauen“ statt zwei gelber Knöpfe), „Neu erkennen“ ist nur gelb, "
              "solange noch kein Text da ist",
              "Text-Schritt: Werkzeuge in einer Leiste, die Zeilen nehmen den ganzen Rest; Ergebnis: Video füllt die Fläche",
              "Bild-Schritt: Video so groß, wie Platz ist, Aufnahme-Wahl oben in der Kopfzeile"]),
    ("2.32", ["Kein Flackern mehr: beim Tippen, Wort für Wort und „2 Zeilen zusammen“ fehlte im Video für ein Bild der Text – behoben, "
              "die Vorschau wechselt die Bilder erst, wenn sie fertig sind",
              "Timing passt in jedem Anzeige-Muster: Wortzeiten wandern beim Ziehen in der Zeitleiste mit, „Tippen“ tippt jedes Wort, "
              "wenn du es sagst",
              "Zeitleiste: du greifst den Block, in den du tippst – nicht mehr aus Versehen den dahinter",
              "Mini: „Bewegung“ – ganz leichter Kino-Zoom rein oder raus (3,5 %, weich), auch in der Probe zu sehen",
              "Mini: gelbes Fenster an den Rändern ziehen = Bereich kürzen oder verlängern, Bild und Song bleiben zusammen"]),
    ("2.31", ["Text springt nicht mehr: eine feste Schriftgröße je Stil, Zeilen auf einem festen Raster – die erste Zeile steht "
              "bei jeder Einblendung exakt an derselben Stelle (auch bei 1 ↔ 2 Zeilen, „ja“ wie „Hoch“)",
              "Untertitel: Platz für zwei Zeilen, die erste steht fest, die zweite kommt darunter; „Clean“ mit fester linker Kante",
              "Umbruch wie vom Grafiker: so wenig Zeilen wie nötig, gleich breit, nie auf „der/und/mit“ enden; Blocksatz ohne Riesenlücken",
              "Bild-Schritt: Drittel-Raster im Zuschnitt (▦ an/aus)",
              "Song-Leiste mit Welle, Textzeilen und Drop – antippen, und die Probe startet genau da (⏮ Anfang, ⏭ kurz vor dem Drop)",
              "Startseite neu: drei gleiche Kacheln mit klaren Format-Symbolen, ruhigere Knopfreihen"]),
    ("2.30", ["Mini-Musikvideo: du wählst die Stelle im Video selbst (Filmstreifen + gelbes Fenster) und schneidest zu – 5:4, 16:9, "
              "2,39:1, 4:5, 1:1, 9:16 oder frei; Probe spielt Bild, Song und Text zusammen",
              "Text-Editor: beim Abspielen läuft die Zeile unten mit, ohne dass die Seite springt",
              "Textzeilen springen nicht mehr hoch – die erste Zeile steht immer an derselben Stelle",
              "Wort für Wort kommt bei schnellem Rap hinterher (schnelle Wörter zusammen, weich eingeblendet)",
              "„Zwei Zeilen zusammen“: je zwei deiner Zeilen als eine Einblendung, die zweite kommt dazu, wenn du sie rappst"]),
    ("2.29", ["Mini-Musikvideo richtig: dein Video ohne Ton + dein Song an der Stelle, die du wählst + Untertitel – wie bei den anderen",
              "Läuft der Song beim Dreh im Hintergrund, legt er das Bild automatisch lippensynchron an; mehrere Takes = mehrere Videos",
              "Neues Layout: Startseite 2×2, Aufnahme-Seite mit Video links und Einstellungen rechts, Schritte passen aufs MacBook",
              "Text sitzt jetzt wirklich mittig (Blocksatz und Mix hatten optisch einen Linksdrall)"]),
    ("2.28", ["ProRes, 10 Bit, HDR und 4K gehen jetzt rein (Mini-Musikvideo und eigene Clips) – er macht beim Laden eine schnelle "
              "Arbeitskopie, das fertige Video kommt ganz normal raus",
              "Eigene Clips: „🗑 Alle entfernen“ – und 2× auf 🗑 tippen öffnet nicht mehr das Video groß",
              "Untertitel-Stile nur noch im Mini-Musikvideo, die Reel-Stile nur im Reel – nicht mehr durcheinander",
              "Zwei neue Untertitel: Kasten und Schreibmaschine; Vorschau-Kacheln groß genug zum Erkennen"]),
    ("2.27", ["Neu: Mini-Musikvideo – dein eigenes Video reinziehen, er erkennt deinen Text und macht Clips in 5:4 quer (oder 4:5) "
              "mit Untertitel unten, schlicht wie im Film",
              "Schneidet an Pausen und neuen Takes, Clips bewusst unterschiedlich lang (Auto 15–24 s) – oder nur den besten",
              "Untertitel nach deinen Beispielen: Klassisch (wie Netflix), Kursiv gelb, Clean – klein und dezent",
              "Ausschnitt folgt dir im Bild, auf Wunsch Kino-Farben"]),
    ("2.26", ["Textfehler behoben: Blocksatz zog bei kleinerer Schrift die Wörter weit auseinander und die zweite Zeile klebte links",
              "6 neue Schrift-Profile nach deinen Beispielen: Röhre (VHS-Bildschirm), Plakat, Sticker, Gotik, Mix (fett + Schreibschrift), Digital",
              "Neu „Anzeige“: ganze Zeile, Wort für Wort, Tippen, Pop oder Flackern – jedes Profil bringt ein passendes mit",
              "Die Text-Vorschau kommt jetzt aus demselben Code wie das Video – was du siehst, wird auch so eingebrannt"]),
    ("2.25", ["Texterkennung trennt vorher die Stimme vom Beat (Demucs) – bei lauten Beats oft deutlich verständlicher",
              "Einstellungen → „🧪 Testen“: vergleicht an Stellen, die du schon korrigiert hast, mit und ohne Trennung "
              "(falsche Wörter, Timing, Wartezeit) und lässt es nur an, wenn es dir wirklich Arbeit spart"]),
    ("2.24", ["Texterkennung kennt deinen Wortschatz: Wörter, die du schon mal korrigiert hast (Slang, Marken, Namen), hört sie jetzt eher richtig",
              "Bei neuen Songs nimmt sie deine Schreibweise aus anderen Songs als Vorlage („meim“, „spieln“ …)"]),
    ("2.23", ["Schnitt mit Sinn: erst wird entschieden, welche Szene läuft (2–4 s), darin wird im Takt weiter-geschnitten (nah/weit) – "
              "kein wildes Hin und Her zwischen den Clips mehr",
              "Neue Clips kommen in deiner Reihenfolge und lang genug, dass man versteht, was zu sehen ist",
              "Zurück zu einem Clip erst, wenn er dran ist – und dann läuft er dort weiter, wo er aufgehört hat"]),
    ("2.22", ["Heißt jetzt Reelation",
              "Squash: Hochkant-Videos werden in die Breite gezogen statt nur ein Streifen ausgeschnitten",
              "⏮ in „Deine Auswahl“: Clip läuft ab seiner ersten Sekunde",
              "Text-Zeitleiste: Ziehen schiebt die Nachbarzeilen weg bzw. macht sie kleiner",
              "Text-Timing lernt aus deinen Korrekturen (bei dir: Zeilen ca. 0,5 s später), Vorschau gleicht Kopfhörer-Verzögerung aus"]),
    ("2.21", ["Ordner „Downloads › Reel-Clips“: von Pexels direkt dort speichern – der Clip taucht von selbst bei „📁 Eigene Clips“ auf "
              "(und ist gleich ausgewählt)",
              "Reingezogene Videos landen auch dort, im Finder gelöscht = in der App weg · „Ordner öffnen“ neben dem Knopf"]),
    ("2.20", ["Eigene Clips: Videos von deinem Mac reinziehen (oder „📁 Eigene Videos hinzufügen“) – z. B. von pexels.com geladen. "
              "Sie bleiben gespeichert und stehen oben als „📁 Eigene Clips“",
              "Was drauf ist, nimmt die App aus dem Dateinamen oder rät es mit der Bild-KI – ✎ zum Ändern (zählt für „Bild passt zum Text“)",
              "Hochkant gefilmte Handy-Videos werden richtig gedreht, 4K wird für schnelleres Rendern verkleinert"]),
    ("2.19", ["Stauchen bleibt: nach einem Look-Wechsel ist deine Stauch-Wahl noch da, neue Videos starten mit der zuletzt "
              "gesendeten – der Knopf sagt jetzt, was er schickt („Gestaucht senden · 408 px“)",
              "Verlauf zeigt auch gesendete Videos (☁️) – ansehen, neuen Look geben und nochmal senden",
              "Das Video fängt mit deinem ersten Clip an (Reihenfolge in „Deine Auswahl“, ziehen zum Ändern)",
              "Bild passt zum Text: singst du „Handy“, „Auto“ oder „Geld“, läuft dort der Clip, der danach aussieht "
              "(Suchbegriff + Bild-KI)"]),
    ("2.18", ["Nach dem Senden Look/Text geändert? Die neue Fassung lässt sich wieder senden – und „nochmal senden“ geht auch",
              "Aufräumen: nicht gesendete Videos kommen nach 3 Tagen in den Papierkorb, unbenutzte Clips nach 14 Tagen weg "
              "(Einstellungen → Speicher, dort auch „Jetzt aufräumen“)",
              "Text etwas kleiner und wieder genau in der Mitte",
              "Kopierer-Schrift besser lesbar (weniger verschmiert, leichter Schatten)"]),
    ("2.17", ["Look wählt sich selbst nach deinem Material: Licht, Farbe, Hauttöne, ob es noch natürlich aussieht, was im Bild ist – "
              "und wechselt ab statt immer Digicam",
              "Schwarzweiß ist jetzt wirklich schwarzweiß (hatte einen Lila-Stich)",
              "Text bleibt in der sicheren Zone von TikTok/Reels und ist etwas kleiner",
              "Suche lässt sich abbrechen (✕) – Enter sucht sofort neu",
              "Clip-Vorschauen werden nicht mehr schwarz, auch mit „Alle“",
              "„＋ Neues Video“: alles leeren und frisch anfangen (nichts wird gelöscht)",
              "Oben steht immer, ob du gerade Squash 16:9 oder Reel 9:16 baust",
              "Senden: bleibt auf „✓ Gesendet“ stehen – kein doppeltes Schicken mehr",
              "Weniger Erklärtext in der Oberfläche"]),
    ("2.16", ["Fehler behoben: Mit nur einem ausgewählten Clip brach das Bauen ab („not enough values to unpack“)"]),
    ("2.15", ["Kamera folgt jetzt dem Motiv (Person, Bewegung, Gesicht) statt irgendwo hinzuzoomen",
              "Ranschnitte: Die Einstellung läuft weiter und es wird enger aufs Motiv geschnitten – kein stures A-B-A-B mehr",
              "Nur noch 3 Text-Stile, nach deinen Vorlagen: Blocksatz (weich, klein geschrieben), Marker (Handschrift), Kopierer",
              "Text-Farbe „Auto“: pro Zeile Weiß oder Schwarz, je nachdem, was auf dem Bild besser lesbar ist",
              "Nur noch 4 Looks – die du am meisten nimmst: Digicam 2003, Kino-Print, Dusk, Schwarzweiß hart",
              "Ausgewählte Clips per Ziehen umsortieren (1 = kommt zuerst)",
              "Neue Suche löscht die alten Ergebnisse nicht mehr (✕ entfernt eine Reihe)",
              "Song-Welle zeigt grün, welche Teile schon Text haben",
              "Ausschnitt kann jetzt bei 0:00 anfangen (Shift = frei, ohne Einrasten)"]),
    ("2.14", ["VHS-Schrift sieht jetzt wirklich nach Band aus: kräftige Rot/Blau-Ränder, Schlieren nach rechts, feine Zeilen",
              "Bei VHS ist der Auto-Kontrast viel dezenter – vorher machte der dunkle Schatten daraus normale Untertitel",
              "Die Text-Vorschau im Programm zeigt den VHS-Stil genauso wie das fertige Video",
              "Neuer Text-Stil „Raster“: Schrift aus kleinen Pixeln wie eine LED-Wand (Schnell-Stil „Raster“ oder Stil → Raster)",
              "Hook bleibt kurz (höchstens ~5 s), auch wenn ein Schnitt weggelassen werden muss (vorher bis 7,7 s)",
              "Weich: keine Einstellung mehr länger als ~5,5 s (vorher bis zu 7–9 s am Stück)"]),
    ("2.13", ["Schnitt neu: Normal schneidet jetzt etwa alle 1,5–2 s statt alle 4–6 s – kein „ein Clip nach dem anderen“ mehr",
              "Der Rhythmus richtet sich nach Sekunden statt nach Takten: auch langsame Songs (60–80 BPM) werden lebendig geschnitten, "
              "die Schnitte bleiben trotzdem auf den Schlägen",
              "Schnitt-Muster wie von Hand: halten, aufbauen, schneller werden in den Drop, auf dem Drop stehen lassen – jedes Video anders",
              "Weich ≈ 3 s, Normal ≈ 1,7 s, Hart ≈ 1 s pro Einstellung; Hart klappt jetzt auch mit 2–3 Clips sauber",
              "Hook höchstens ~4,8 s (bei langsamen Songs waren es bis zu 6,3 s)", "Ab 3 Clips nicht mehr stur A-B-C-A-B-C"]),
    ("2.12", ["Erste Fassung zurück: Bei Videos von vor 2.10 baut das Programm die allererste Fassung aus dem Protokoll genau nach – "
              "unter „↶ Frühere Fassungen“ → „Erste“ (z. B. dein Race-Video in Super 8 mit dem Blitz-Schnitt)",
              "Look wechseln und zurück bringt bei diesen alten Videos jetzt auch die Effekte der ersten Fassung zurück",
              "Gestauchte Videos (Ultra-Wide) bekommen für die Statistik ihre Schnitte, Hook und Look mit",
              "Protokoll: Look-Vorschau-Kacheln füllen das Log nicht mehr; beim Takt steht das echte Tempo statt des Rohwerts"]),
    ("2.11", ["📊 Statistik: Screenshots von Instagram und TikTok einfach reinziehen (oder ⌘V) – Zahlen, Übersprungen-Rate und die "
              "Zuschauer-Kurve werden ausgelesen und dem richtigen Video zugeordnet",
              "Jedes gesendete Video bekommt einen kleinen Fingerabdruck (Bilder, Schnitte, Text) – so findet das Programm es auf "
              "den Screenshots wieder, auch Wochen später",
              "Zuschauer-Kurve über deinen Schnitten: du siehst, wo die Leute abspringen und was da gerade läuft (Hook, Schnitt, Text)",
              "Vom iPhone: Screenshots in iCloud Drive › clip transfer › Zahlen legen, dann „☁️ Aus iCloud holen“",
              "Lernt getrennt pro Plattform gegen dein eigenes Mittel, was die ersten 3 Sekunden hält"]),
    ("2.10", ["Frühere Fassungen: Jede Fassung eines Videos wird gemerkt – unter „↶ Frühere Fassungen“ holst du sie genau so zurück",
              "Schnitt-Stil gewechselt und wieder zurück? Dann kommen die gleichen Schnitte wie vorher (neu würfeln nur mit 🎲 Neu mischen)",
              "Look wechseln behält jetzt wirklich alle Effekte und Übergänge – vorher waren sie beim ersten Wechsel anders",
              "„Bericht für Claude“ nimmt mehr vom Protokoll mit (geht auch nach einem Neustart)"]),
    ("2.9", ["Look-Bereich zum Ausprobieren: oben zuerst der Text-Stil (Weiß, Neon flackernd, Flash …) – sitzt in ein paar Sekunden",
             "Darunter alle Looks als bewegte Vorschau deines Materials; antippen = groß im Player, nochmal tippen oder „Nehmen“ = rendern",
             "„Organisch“ heißt jetzt „Super 8“ und sieht auch so aus: warm, milchiges Schwarz, sichtbares Korn, kräftige Vignette, leichtes Flackern"]),
    ("2.8", ["Schnitt weniger Glücksspiel: Ich plane jetzt 6 Schnittfolgen, bewerte sie wie ein Cutter und nehme die beste – auch bei „Neu mischen“",
             "Keine Schein-Schnitte mehr (gleiches Bild läuft weiter, nur die Kamera ruckt) – dann wird es eine durchgehende Einstellung",
             "Wenig Material: alles gleichmäßig leicht in Zeitlupe statt einzelne Einstellungen zufällig stark gebremst",
             "Der Look, den du zuletzt gewählt oder gesendet hast, ist beim nächsten Video schon eingestellt (statt immer wieder „Organisch“)",
             "Leertaste spielt, was du gerade vor dir hast: Song-Ausschnitt, Text-Vorschau oder das fertige Video"]),
    ("2.7", ["Clips wechseln sich ab wie bei einem Cutter: nie mehr derselbe Clip direkt nochmal ein paar Sekunden später",
             "Innerhalb eines Clips geht es vorwärts durch die Zeit; reicht das Material nicht, läuft die Einstellung nahtlos weiter statt zu springen",
             "„Neu mischen“ hält sich jetzt an dieselben Regeln (vorher konnte es das Hin- und Herspringen schlimmer machen)",
             "Im Test mit 2 Clips (10–16 s) für 20 s Song: vorher in jedem 3. Video derselbe Clip doppelt hintereinander, jetzt in ca. 1 von 40 (nur wenn fast das ganze Material gebraucht wird)"]),
    ("2.6", ["Neu rendern nach dem Senden: der Text ist jetzt wieder drin (vorher musstest du ihn per Text-Knopf neu draufmachen)",
             "Weniger Wiederholung bei wenig Material: reicht der Platz Schritt für Schritt nicht, verteile ich alle Einstellungen neu – notfalls minimal langsamer statt dieselbe Stelle zweimal",
             "Im Test mit 2 Clips (10–16 s) für 20 s Song: vorher in jedem 5. Video eine doppelte Stelle, jetzt in keinem"]),
    ("2.5", ["Updates kommen jetzt von selbst: Die App schaut beim Start auf GitHub nach einer neuen Version und lädt sie im Hintergrund",
             "Ist ein Update da, steht oben „⬆ Update“ – ein Klick auf „Jetzt neu starten“, oder es ist beim nächsten Öffnen einfach aktiv",
             "Unter ⚙️ → Updates kannst du jederzeit selbst nachschauen lassen"]),
    ("2.4", ["Text in fester Farbe war seit 2.1 unsichtbar (nur Flash ging) – behoben; Lo-Fi läuft jetzt vor dem Text, damit er scharf und knallig bleibt",
             "Neon-Röhre: echte Leuchtschrift mit fast weißem Kern und farbigem Schein, knallige Neonfarben (Pink, Cyan, Giftgrün, Gelb, Rot, Lila, Orange)",
             "⚡ Flackern wie Neon: die Zeile zündet flackernd und setzt ab und zu kurz aus (höchstens 3× pro Sekunde – sicher für lichtempfindliche Leute)",
             "Takt: festes Raster gegen Zwischenschläge – vorher wurde z. B. „250 BPM“ erkannt und Schnitte lagen neben dem Schlag",
             "Keine Einstellung doppelt: jede Stelle eines Clips kommt im Video nur einmal vor, auch wenn derselbe Clip mehrmals geschnitten wird",
             "Suchvorschläge neu: passende Bildbegriffe statt Wort-Salat (z. B. race → race track, drag race, night race); findet ein Begriff nichts, nehme ich einen ähnlichen",
             "Erste Clips passender: die Bild-KI sortiert die ersten Treffer, bevor du sie siehst, und die Reihenfolge der Quelle zählt mit",
             "Looks: weniger, dafür klar verschieden – Organisch, Dusk, Kino-Print, VHS + neu Neon Noir, Schwarzweiß hart, Infrarot, Digicam 2003"]),
    ("2.3", ["Text gut lesbar: größer, kurze Zeilen füllen das Bild, und Auto-Kontrast misst den Hintergrund unter jeder Zeile – nur wo es hell oder unruhig ist, kommt ein weicher Schatten/Abdunklung drunter (Einstellung „Lesbarkeit“)",
             "Echte Film-Looks per 3D-LUT: Kino-Print, Portrait-Film, Kunstlicht 800, Bleichbad",
             "Farben angleichen: alle Clips wie aus einem Guss (Weißabgleich, Helligkeit, Kontrast) – abschaltbar in den Einstellungen",
             "Tempo-Rampe in den Drop: die Einstellung davor wird auf den letzten Schlägen schneller und zieht in den Drop, mit Bewegungsunschärfe",
             "Match-Cuts: läuft die Bewegung nach rechts, läuft sie nach dem Schnitt weiter nach rechts – Reißschwenks folgen der Bewegung",
             "Bild-KI (CLIP, lokal, mit der Takt-KI): erkennt Texttafeln, Abspann, Screenshots und Schwarzbild und meidet sie; der Hook passt besser zum Begriff; Suchtreffer werden vorsortiert",
             "📊 Echte Zahlen: trag Aufrufe/Likes deiner gesendeten Videos ein – ich lerne, was bei deinem Publikum zieht, und plane mehr davon ein"]),
    ("2.2", ["Jedes Video fängt anders an: langer Hook + Swoosh, langer Hook + harter Schnitt, kurzer Hook, Kaltstart (schnelle Schnitte, dann der Hook) oder direkt im Takt",
             "Hook-Kamera wechselt: fährt rein, zieht raus, gleitet seitlich oder steht ruhig – und die Hook-Länge variiert (1–3 Takte)",
             "Gedächtnis: Was in den letzten Videos dran war (Anfang, Kamera, erster Übergang), kommt erst mal seltener",
             "Im Protokoll steht, welcher Anfang gewählt wurde"]),
    ("2.1", ["Text: Schnell-Stile mit einem Klick – Clean Weiß, Clean gesperrt, ⚡ Flash, Neon, Editorial, VHS bunt, Schreibmaschine, Kontur",
             "Neue Farben: ⚡ Flash in allen Farben (wechselt ~3× pro Sekunde), Neon, Pastell, Creme, Schwarz",
             "Neue Stile: Clean gesperrt (weite Buchstaben), Neon-Glow, Kontur · neue Schriften: Inter (clean), Instrument Serif, Space Mono",
             "Dein Text-Stil wird gemerkt",
             "Zeitleiste: Klick auf die Welle – auch über einem Textblock – spielt ab da ab; Klick auf einen Block (ohne Ziehen) ebenso",
             "Doppelten „Neu mischen“-Knopf entfernt (bleibt beim Schnitt: 🎲 Neu mischen)"]),
    ("2.0", ["Übergänge komplett neu: keine Diashow-Blenden mehr (Schieben, Kreis, Schwarzblende), sondern echte Kamerabewegungen über den Schnitt – Reißschwenk mit Bewegungsunschärfe, Zoom-Durchflug, Unschärfe-Schnitt, Blitz-Schnitt, bei Chaos Glitch",
             "Übergänge nur da, wo sie hingehören: aus dem Hook raus, auf dem Drop, an Phrasen-Grenzen – sonst harter Schnitt im Takt. Nie zweimal dieselbe Art hintereinander",
             "Neuer Schnitt = wirklich neu: neue Clip-Stellen, neue Übergänge, neue Kamerafahrt (vorher kam jedes Mal dasselbe raus) · neuer Look behält die Schnitte zum fairen Vergleich",
             "🎲 Neu mischen: gleicher Schnitt-Stil, komplett neu gewürfelt",
             "Fenster zu = Programm wirklich aus – vorher lief es unsichtbar weiter und die App ließ sich nicht mehr öffnen. Rendert noch was, wirst du gefragt",
             "Weniger Zoom-Punches auf normalen Takten (wirkte unruhig)"]),
    ("1.9", ["Eigenes App-Fenster statt Browser-Tab (wird beim ersten Start einmal im Hintergrund eingerichtet, bis dahin ein Chrome/Edge-Fenster ohne Tabs)",
             "Fenster zu = Programm aus (ein laufendes Video wird vorher noch fertig gebaut)",
             "Startet die App nicht, weil noch eine alte Version läuft? Die alte wird jetzt automatisch beendet",
             "Startfehler erscheinen als Hinweisfenster statt still nichts zu tun"]),
    ("1.8", ["Clip-Auswahl neu: ◀ ▶ blättert durch ALLE Treffer, am Ende wird automatisch nachgeladen (Pixabay, Pexels, Archiv, Wikimedia seitenweise) – nichts verschwindet mehr",
             "▦ Alle: jeder Begriff auch als großes Raster · Vorschauen laden erst, wenn sie sichtbar sind",
             "Text: Zeitleiste mit Blöcken über der Wellenform – ziehen, Ränder ziehen, Doppelklick = anhören",
             "🎙 Live einsprechen: Leertaste HALTEN, solange gesungen wird – Text kommt und geht genau mit dir (auch langsamer abspielbar)",
             "Stimm-Erkennung: Text steht nur, solange wirklich gesungen wird (grüne Streifen in der Zeitleiste)",
             "Schnitt: Hook am Anfang – die erste Einstellung steht länger und nimmt automatisch das schönste Bild, mit langsamem Push-in",
             "Weniger ist mehr: keine Lichtmaske/Licht-Lecks mehr zwischendrin (wirkten wie Fades), meist harte Schnitte",
             "Organische Kamera: weiche, langsame Schwenks + leichtes Atmen wie aus der Hand statt starrem Ken-Burns",
             "Neuer Look „Organisch“: leicht warm, feines Korn, weiches Leuchten – nach Studien zu Bildästhetik",
             "Neues Layout: ein Raster für alle Schritte, Seitenleiste immer rechts, größere Clips und Vorschau"]),
    ("1.7", ["📚 Song-Gedächtnis: Text wird pro Song gemerkt – jeden Teil machst du nur einmal, mit der Zeit kennt er den ganzen Songtext",
             "Gleicher Song nochmal hochgeladen? Er erkennt ihn wieder (Takt + Text bleiben)",
             "Zeilen werden wie von Hand getrennt: an Pausen, nie nach „der/von/und“ – und so, wie DU sonst trennst",
             "Zweizeilige Einblendungen (neue Standard-Einstellung) · Shift+Enter = Umbruch an deiner Stelle",
             "Enter teilt eine Zeile genau am Wort (echte Wortzeiten statt geschätzt)",
             "Schnitt: keine weichen Überblendungen mehr – harte Schnitte auf dem Beat, ein Bild vor dem Schlag (wie Cutter es machen)",
             "Neue Übergänge an Phrasen-Grenzen: Whip-Pan, Lichtmaske, Zoom-Durchflug, Schwarzblitz",
             "Akzente auf dem Beat: Zoom-Punch, Licht-Leck, Wackler – stark auf dem Drop, sonst sparsam",
             "Auf dem Drop sitzt immer ein Schnitt · Textzeilen ziehen Schnitte an",
             "Lern-Log: Text-Korrekturen werden mitgeschrieben, kein Datenmüll mehr bei Klicks in der Textliste"]),
    ("1.6", ["KI-Takterkennung (Beat This!): echtes Tempo und echte Taktanfänge aus deinem Song – Schnitte sitzen genau auf dem Beat, auch wenn das Tempo schwankt",
             "Ausschnitt rastet auf echte Taktanfänge ein",
             "Harte Schnitte im Quellmaterial werden erkannt und nicht mehr mitten in eine Einstellung gelegt",
             "🧠 Lern-Log: jeder Klick, jede Einstellung, was du wie lange anschaust – Senden/👍/👎/Neu-Rendern fließen stark ins Lernen ein",
             "🧠-Knopf oben: „Was ich über dich gelernt habe“ mit Schlüssen + „Bericht für Claude“ als Datei",
             "Wikimedia: korrekte Programm-Kennung + Wiederholung bei „zu viele Anfragen“",
             "Sicherer: fremde Webseiten können dem Generator keine Befehle mehr schicken",
             "Mac-App startet ohne Terminal-Pfad und findet Python selbst"]),
    ("1.5", ["Läuft als Mac-App (Programme → Reel-Generator), aktualisiert sich selbst aus „Downloads“",
             "Versionsnummer oben neben dem Namen",
             "Text erscheint nur noch, während du wirklich singst/rappst – keine Zeilen mehr in Pausen",
             "Timing-Regler steht jetzt auf 0 (genau auf dem Wort)"]),
    ("1.4", ["Schritt-für-Schritt-Aufbau, Look & Schnitt am fertigen Video wählen",
             "Timing klopfen, Zeilen zusammenführen, kleinere Schrift, ruhigere Montage bei 2–4 Clips"]),
]
# v2.38 – „generell ein Auflösungsding, wie bei CharlieScreen, die gängigen coolen Größen“: Video + Text in jeder dieser Größen
FORMATS = {
    "squash":    (1920, 1080, "Squash (16:9 bauen, danach selbst stauchen)"),
    "p45":       (1080, 1350, "Feed 4:5"),
    "l54":       (1350, 1080, "Quer 5:4"),
    "l43":       (1440, 1080, "Quer 4:3"),
    "w219":      (2560, 1080, "Kino 21:9"),
    "wide":      (1920, 408,  "Ultra-Wide-Streifen"),
    "cinema":    (1920, 816,  "Kino 2.35:1"),
    "reel":      (1080, 1920, "Reel 9:16 (Vollbild)"),
    "square":    (1080, 1080, "Quadrat 1:1"),
    "landscape": (1920, 1080, "Quer 16:9"),
}
LOOKS = ["vhs", "organic", "dream", "film", "night", "clean"]
FILM_LUTS = ("kino", "portrait", "kunstlicht", "bleich")
MIX_LOOKS = ["vhs", "dusk", "neonnoir", "sw", "organic"]


# ---------------------------------------------------------------- Setup
def pip_install(pkgs, opts=()):
    base = [sys.executable, "-m", "pip", "install", "--user", "--quiet", "--disable-pip-version-check"] + list(opts)
    for extra in ([], ["--break-system-packages"]):
        if subprocess.run(base + extra + pkgs).returncode == 0:
            return True
    subprocess.run([sys.executable, "-m", "ensurepip", "--user"])
    return subprocess.run(base + pkgs).returncode == 0


def user_agent():
    ua = UA_BASE % (VERSION, sys.version_info[0], sys.version_info[1])
    contact = str(load_json(CFG, {}).get("contact") or "").strip()[:120] if os.path.exists(CFG) else ""
    return ua.replace(";", "; " + contact + ";", 1) if contact else ua


def ensure_deps():
    global FFMPEG, SSLCTX
    missing = []
    import importlib.util
    if importlib.util.find_spec("certifi") is None:
        missing.append("certifi")
    ff = shutil.which("ffmpeg")
    if not ff:
        if importlib.util.find_spec("imageio_ffmpeg") is None:
            missing.append("imageio-ffmpeg")
    if missing and not os.environ.get("REELGEN_REEXEC"):
        print("Einmalige Einrichtung: installiere " + ", ".join(missing) + " … (dauert kurz)")
        if not pip_install(missing):
            print("\nInstallation hat nicht geklappt. Schick mir die Meldung oben, dann helfe ich weiter.")
            sys.exit(1)
        os.environ["REELGEN_REEXEC"] = "1"
        os.execv(sys.executable, [sys.executable] + sys.argv)
    if not ff:
        try:
            import imageio_ffmpeg
            ff = imageio_ffmpeg.get_ffmpeg_exe()
        except Exception:
            print("ffmpeg konnte nicht eingerichtet werden.")
            sys.exit(1)
    FFMPEG = ff
    try:
        import certifi
        SSLCTX = ssl.create_default_context(cafile=certifi.where())
    except Exception:
        SSLCTX = ssl.create_default_context()


def load_json(p, d):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return d


def save_json(p, v):
    with open(p + ".tmp", "w", encoding="utf-8") as f:
        json.dump(v, f, ensure_ascii=False, indent=1)
    os.replace(p + ".tmp", p)


class UserError(Exception):
    pass


# ---------------------------------------------------------------- Lernen aus deinem Verhalten
PREFS = os.path.join(HOME, "prefs.json")
EVENTS = os.path.join(HOME, "events.jsonl")
_PLOCK = threading.Lock()


def src_key(c):
    return (c.get("src") or "?").split(" ")[0]


def dur_key(c):
    d = float(c.get("dur") or 0)
    return "<8s" if d < 8 else "8-20s" if d < 20 else "20-60s" if d < 60 else ">60s"


def aspect_key(c):
    try:
        w, h = max(c["var"], key=lambda v: v[0] * v[1])[:2]
        return "hoch" if h > w else "quer"
    except Exception:
        return "?"


def learn(ev, c=None):
    """Zählt pro Merkmal, wie oft etwas gezeigt und wie oft es gewählt wurde."""
    if not c:
        return
    with _PLOCK:
        P = load_json(PREFS, {})
        for dim, key in (("src", src_key(c)), ("dur", dur_key(c)), ("aspect", aspect_key(c)), ("id", c.get("id"))):
            d = P.setdefault(dim, {})
            sh, se = d.get(key, [0, 0])
            if ev == "shown":
                sh += 1
            elif ev == "select":
                se += 1
            elif ev == "deselect":
                se = max(0, se - 1)
            elif ev == "reject":
                sh += 1  # weggeklickt = zählt wie nochmal gezeigt ohne Wahl
            d[key] = [sh, se]
        save_json(PREFS, P)


def rank(cands):
    """Sortiert Vorschläge nach deinem bisherigen Geschmack. Oft übersprungene Clips rutschen nach hinten,
    fliegen aber nie raus – man kann immer durch alle Treffer blättern (v1.8)."""
    P = load_json(PREFS, {})

    def rate(dim, key):
        d = P.get(dim, {})
        tot_sh = sum(v[0] for v in d.values()) or 1
        tot_se = sum(v[1] for v in d.values())
        base = (tot_se + 1.0) / (tot_sh + 4.0)
        sh, se = d.get(key, [0, 0])
        return ((se + base * 4) / (sh + 4)) / base

    cs_ = load_json(CLIP_SCORES, {}) if os.path.isfile(CLIP_SCORES) else {}
    seen = [cs_[c["id"]] for c in cands if c.get("id") in cs_]
    m_rel = sum(x[0] for x in seen) / len(seen) if seen else 0.0
    m_aes = sum(x[1] for x in seen) / len(seen) if seen else 0.0
    out = []
    for c in cands:
        sh, se = P.get("id", {}).get(c["id"], [0, 0])
        sc = rate("src", src_key(c)) * rate("dur", dur_key(c)) * rate("aspect", aspect_key(c))
        if c.get("id") in cs_ and len(seen) >= 4:     # Bild-KI (v2.3): passt zum Begriff, schön, keine Texttafel
            rel, aes, bad = cs_[c["id"]][:3]
            sc *= max(0.45, min(1.8, 1 + 8 * (rel - m_rel))) * max(0.7, min(1.35, 1 + 0.18 * (aes - m_aes))) * (1 - 0.7 * clip_penalty(bad))
        if sh and not se:
            sc *= 0.5 if sh < 3 else 0.2
        if c.get("dur", 0) > 300:
            sc *= 0.6          # lange Archiv-Filme: oft Vorspann/Text, schwer zu beurteilen
        if "rk" in c:          # v2.4: die Quelle sortiert nach Relevanz/Beliebtheit – das ist Wissen, kein Zufall
            sc *= (1 + float(c["rk"]) / 20.0) ** -0.5
        sc *= random.uniform(0.82, 1.18)     # vorher 0,6–1,4: die ersten Clips wirkten zufällig
        out.append((sc, c))
    out.sort(key=lambda x: -x[0])
    return [c for _, c in out]


_ELOCK = threading.Lock()
UI_WORDS = {"click": "Klick", "set": "eingestellt", "play": "▶", "pause": "⏸", "ended": "⏹ zu Ende", "seeked": "⤳ gespult",
            "hide": "Fenster verlassen", "show": "Fenster zurück", "jserr": "JS-FEHLER", "dwell": "verweilt"}


def _clean(v, n=300):
    if isinstance(v, str):
        return v[:n]
    if isinstance(v, (int, float, bool)) or v is None:
        return v
    return str(v)[:n]


def _append_events(lines):
    with _ELOCK:
        try:
            if os.path.isfile(EVENTS) and os.path.getsize(EVENTS) > 20 * 1024 * 1024:   # alte Daten aufheben, nicht löschen
                os.replace(EVENTS, EVENTS[:-6] + "-" + time.strftime("%Y%m%d-%H%M%S") + ".jsonl")
            with open(EVENTS, "a", encoding="utf-8") as f:
                for e in lines:
                    f.write(json.dumps(e, ensure_ascii=False) + "\n")
        except Exception:
            pass


def ui_line(x):
    k = x.get("k")
    w = UI_WORDS.get(k, k)
    if k == "click":
        return "%s „%s“%s" % (w, x.get("el"), (" in %s" % x["where"]) if x.get("where") else "")
    if k == "set":
        return "%s=%s" % (x.get("el"), json.dumps(x.get("v"), ensure_ascii=False)[:60])
    if k in ("play", "pause", "seeked", "ended"):
        return "%s %s @%ss" % (w, x.get("v"), x.get("at"))
    if k == "dwell":
        return "%s %ss in „%s“" % (w, x.get("v"), x.get("el"))
    return "%s %s" % (w, x.get("msg") or "")


def learn_video(name, weight, why):
    """Starkes Signal für ein ganzes Video: gesendet (+3), 👍 (+2), 👎 (−2), Look ersetzt (−1).
    Wirkt auf Look/Schnitt/Effekte/Format (Varianten-Vorschläge) und auf die benutzten Clips/Quellen (Suche)."""
    rec = load_json(recipe_path(rec_name(os.path.basename(str(name)))), None) if str(name).endswith(".mp4") else None
    if not rec:
        return
    with _PLOCK:
        P = load_json(PREFS, {})

        def bump(dim, key, w):
            if key in (None, ""):
                return
            d = P.setdefault(dim, {}).setdefault(str(key), [0, 0])
            d[0] += abs(w)
            if w > 0:
                d[1] += w
        for dim, key in (("v_look", rec.get("look")), ("v_style", rec.get("style")), ("v_chaos", FX_KEY(rec.get("chaos"))),
                         ("v_cut", rec.get("cut")), ("v_format", "%sx%s" % (rec.get("W"), rec.get("H")))):
            bump(dim, key, weight)
        for src in rec.get("sources") or []:
            bump("id", src.get("id"), 1 if weight > 0 else -1)
            bump("src", src_key(src), 1 if weight > 0 else -1)
        save_json(PREFS, P)
    logline("GELERNT (%s, %+d): %s · Look %s · Schnitt %s · %d Clips" % (why, weight, name, rec.get("look"), rec.get("cut"),
                                                                      len(rec.get("sources") or [])))


# ---------------------------------------------------------------- Echte Zahlen (v2.3)
# Was wirklich zählt, ist nicht was dir gefällt, sondern was beim Publikum zieht. Für jedes gesendete Video
# kannst du Aufrufe, Likes, Kommentare, Geteilt und Gespeichert eintragen (auch später nachtragen). Jedes Video
# bekommt eine Leistung relativ zu DEINEM Mittel (log-Verhältnis – ein Ausreißer zählt nicht 100×), die als
# Lernsignal auf Look, Schnitt, Anfang, Kamera … wirkt. Ändern sich die Zahlen, wird nur die Differenz gelernt.
STATS = os.path.join(HOME, "stats.json")
STAT_KEYS = ("views", "likes", "comments", "shares", "saves")
_SLOCK = threading.Lock()


def stats_load():
    st = load_json(STATS, {})
    st.setdefault("videos", {})
    if not st.get("backfilled"):                 # gesendete Videos aus der Zeit vor v2.3 nachtragen
        for e in read_events():
            if e.get("type") == "export" and e.get("video"):
                st["videos"].setdefault(os.path.basename(str(e["video"])), {"sent": e.get("t")})
        st["backfilled"] = True
        save_json(STATS, st)
    return st


def stats_sent(name):
    with _SLOCK:
        st = stats_load()
        st["videos"].setdefault(name, {})["sent"] = time.strftime("%Y-%m-%d %H:%M:%S")
        save_json(STATS, st)


def video_features(rec):
    """Merkmale eines Videos aus seinem Rezept – daran wird gemessen, was bei deinem Publikum zieht."""
    o = rec.get("o") or {}
    picks = rec.get("picks") or []
    h = next((p for p in picks if p.get("hookat")), None)
    total = sum(float(p.get("L") or 0) for p in picks)
    cap = o.get("capstyle") or {}
    fx = rec.get("fx") or {}
    f = {"Look": LOOK_NAMES.get(rec.get("look"), rec.get("look")), "Schnitt": CUT_NAMES.get(rec.get("cut"), rec.get("cut")),
         "Tempo": STYLES.get(rec.get("style"), rec.get("style") or "").split(" (")[0],
         "Länge": "unter 15 s" if total < 15 else "15–25 s" if total < 25 else "25–40 s" if total < 40 else "über 40 s",
         "Schnitte": "%s pro Sekunde" % ("unter 0,5" if len(picks) / max(1.0, total) < 0.5 else "0,5–1" if len(picks) / max(1.0, total) < 1 else "über 1")}
    if h:
        f["Anfang"] = INTROS.get(h.get("intro"), (h.get("intro"),))[0]
        f["Hook-Kamera"] = HOOK_CAMS.get(h.get("hookcam"), (h.get("hookcam"),))[0]
    if cap:
        f["Schrift"] = FONTS.get(cap.get("font"), (cap.get("font"),))[0]
        f["Textfarbe"] = cap.get("color")
    if fx:
        f["Tempo-Rampe"] = "ja" if fx.get("ramps") else "nein"
        f["Übergänge"] = "keine" if not fx.get("trans") else "1–2" if fx["trans"] <= 2 else "3+"
    return {k: str(v) for k, v in f.items() if v not in (None, "")}


def perf_factor(feature, value, table=None):
    """Gewicht für die Planung: was bei deinem Publikum besser lief, kommt öfter (×0,7 … ×1,45)."""
    try:
        m, n = (table if table is not None else perf_table()).get(feature, {}).get(value, (0.0, 0))
    except Exception:
        return 1.0
    return max(0.7, min(1.45, math.exp(0.35 * m))) if n else 1.0


def stats_apply():
    """Lernsignal aus den Zahlen: Gewicht = Leistung × 1,2 (gerundet, also höchstens ±3 – so stark wie „gesendet“).
    Nur die Änderung wird gelernt."""
    with _SLOCK:
        st = stats_load()
        sc = perf_scores(st)
        for n, v in st["videos"].items():
            w = int(round(sc.get(n, 0.0) * 1.2))
            d = w - int(v.get("applied") or 0)
            if d:
                learn_video(n, d, "echte Zahlen")
                v["applied"] = w
        save_json(STATS, st)
    return sc


def parse_count(x):
    """„12.345“, „12,3k“, „1,2 Mio“, „4500“ → Zahl. Leer → 0, Unsinn → None."""
    t = str(x if x is not None else "").strip().lower().replace(" ", "").replace("\u00a0", "")
    if not t:
        return 0
    m = re.match(r"^(\d+(?:[.,]\d+)*)(k|tsd\.?|t|m|mio\.?)?$", t)
    if not m:
        return None
    num, suf = m.group(1), m.group(2) or ""
    if suf:
        num = num.replace(".", "").replace(",", ".") if num.count(",") == 1 else num.replace(",", "")
        try:
            return int(round(float(num) * (1000 if suf[0] in "kt" else 1000000)))
        except ValueError:
            return None
    return int(num.replace(".", "").replace(",", ""))


def stats_view():
    """Für die Statistik-Seite: Videos (neueste zuerst) mit Zahlen je Plattform, Kurve, Schnitten, Verlauf + Auswertung."""
    st = stats_load()
    sc = perf_scores(st)
    rows = []
    for n, v in st["videos"].items():
        rec = load_json(recipe_path(rec_name(n)), None) or {}
        fp = load_json(fp_path(n), None) or {}
        plats = {}
        for plat, p in plat_latest(v).items():
            plats[plat] = {"m": p["m"], "t": p.get("t"), "ret": p.get("ret"), "hold": hold3(p, fp.get("dur") or 0),
                           "story": ret_story(fp, p.get("ret")) if fp and p.get("ret") else None}
        stem = n[:-4]
        rows.append(dict({k: v.get(k) for k in STAT_KEYS + ("platform", "sent")}, file=n,
                         score=round(sc[n], 2) if n in sc else None, plats=plats,
                         hist=[{"t": s_["t"], "plat": s_["plat"], "views": s_["m"].get("views")} for s_ in v.get("snaps") or []
                               if s_["m"].get("views") is not None],
                         thumb=("/stat/thumb/%s.jpg" % urllib.parse.quote(stem)) if os.path.isfile(os.path.join(stat_dir("thumbs"), stem + ".jpg")) else "",
                         dur=fp.get("dur"), cuts=fp.get("cuts") or [], caps=fp.get("caps") or [], hook=fp.get("hook"), fp=bool(fp),
                         label="%s · %s" % (LOOK_NAMES.get(rec.get("look"), rec.get("look") or "?"), CUT_NAMES.get(rec.get("cut"), rec.get("cut") or "?"))))
    rows.sort(key=lambda r: str(r.get("sent") or ""), reverse=True)
    return {"videos": rows[:80], "md": "\n".join(stats_md()[1:]), "inbox": inbox_dir_name()}


def stats_md():
    """Abschnitt „Was bei deinem Publikum zieht“ für 🧠, die Statistik-Seite und den Bericht."""
    st = stats_load()
    sc = perf_scores(st)
    rows = perf_rows(st)
    have = sorted(set(r["file"] for r in rows))
    if not have:
        return []
    md = ["", "## Echte Zahlen (%d Videos, %s)" % (len(have), ", ".join("%s %d×" % (SHOT_PLATS.get(p, p), sum(1 for r in rows if r["plat"] == p))
                                                                    for p in sorted(set(r["plat"] for r in rows))))]
    holds = [r["hold"] for r in rows if r["hold"] is not None]
    if holds:
        md.append("- Erste 3 Sekunden: im Mittel bleiben **%.0f %%** dran (bestes Video %.0f %%, schwächstes %.0f %%)"
                  % (100 * sum(holds) / len(holds), 100 * max(holds), 100 * min(holds)))
    drops = []
    for n in have:
        fp = load_json(fp_path(n), None)
        for plat, p in plat_latest(st["videos"][n]).items():
            stry = ret_story(fp, p.get("ret")) if fp and p.get("ret") else None
            if stry:
                drops.append((stry["drop"]["at"], stry["drop"]["pct"], n, plat, stry["drop"]["what"]))
    if drops:
        early = sum(1 for d in drops if d[0] < 2.0)
        md.append("- Größter Absprung: bei %d von %d Kurven in den ersten 2 Sekunden – der Anfang entscheidet" % (early, len(drops))
                  if early * 2 >= len(drops) else "- Größter Absprung liegt meist später (Ø bei %s s)" % dez(sum(d[0] for d in drops) / len(drops)))
        for at, pct, n, plat, what in sorted(drops, key=lambda d: -d[1])[:3]:
            md.append("  - %s (%s): −%.0f %% ab %s s%s" % (n, SHOT_PLATS.get(plat, plat), pct, dez(at), (" – " + ", ".join(what)) if what else ""))
    if len(have) < 2:
        return md + ["- Ab 2 Videos mit Zahlen vergleiche ich – lad noch Screenshots von einem zweiten rein."]
    best = sorted(sc.items(), key=lambda kv: -kv[1])
    if best:
        md.append("- Bestes Video: %s (Leistung %+.1f)" % best[0])
        if len(best) > 2:
            md.append("- Schwächstes: %s (Leistung %+.1f)" % best[-1])
    for feat, d in perf_table(st).items():
        rws = sorted(((m, n, val) for val, (m, n) in d.items()), reverse=True)
        if len(rws) >= 2:
            md.append("- %s: " % feat + ", ".join("%s %+.1f (%d×)" % (val, m, n) for m, n, val in rws))
    ht = hold_table(st)
    lines = []
    for feat in ("Anfang", "Text ab Start", "Erstes Bild", "Erster Schnitt", "Hook-Kamera", "Look", "Schnitt"):
        d = ht.get(feat) or {}
        rws = sorted(((h, n, val) for val, (h, n) in d.items()), reverse=True)
        if len(rws) >= 2:
            lines.append("  - %s: " % feat + ", ".join("%s %.0f %% (%d×)" % (val, 100 * h, n) for h, n, val in rws))
    if lines:
        md += ["- Was die ersten 3 Sekunden hält (Anteil, der dranbleibt):"] + lines
    return md


# ---------------------------------------------------------------- Statistik aus Screenshots (v2.11)
# „Pro Video so ein Token speichern, damit man nachher die Daten zuweisen kann und du noch weißt, wie es geschnitten wurde“:
# Beim Senden bekommt jedes Video einen Fingerabdruck (winzige Graustufen-Bilder alle 0,5 s, exakte Länge, Textzeilen,
# Schnitte). Im Video selbst ist nichts – Instagram/TikTok werfen Metadaten eh weg. Screenshots aus Insights/Dashboard
# werden per Texterkennung (Apple Vision, lokal) gelesen; Vorschaubild, Länge, Datum und Text im Bild sagen, welches
# Video gemeint ist. Die Zuschauer-Kurve wird aus dem Bild ausgelesen und über die Schnitte gelegt.
STATDIR = os.path.join(HOME, "statistik")
FP_W = 27                       # Fingerabdruck: 27 px breit, erste 2 s 8 Bilder/s, danach 4/s (lange Videos weniger)
SHOT_IMG = (".png", ".jpg", ".jpeg", ".heic", ".webp")
_SHOT_LOCK = threading.Lock()
SHOT_PLATS = {"instagram": "Instagram", "tiktok": "TikTok", "youtube": "YouTube"}


def inbox_dir():
    """iCloud-Ordner „clip transfer/Zahlen“: Screenshots vom iPhone dort ablegen (Teilen → In Dateien sichern)."""
    d = export_dir()
    if d == OUT:
        return None
    d = os.path.join(d, "Zahlen")
    try:
        os.makedirs(d, exist_ok=True)
        return d
    except OSError:
        return None


def inbox_dir_name():
    d = inbox_dir()
    return ("%s/Zahlen" % os.path.basename(os.path.dirname(d))) if d else ""


def inbox_scan():
    """Neue Screenshots aus dem iCloud-Ordner einlesen; danach liegen sie in „Zahlen/eingelesen“."""
    d = inbox_dir()
    if not d:
        raise UserError("iCloud-Ordner „clip transfer“ nicht erreichbar.")
    done = os.path.join(d, "eingelesen")
    os.makedirs(done, exist_ok=True)
    ids = []
    for f in sorted(os.listdir(d)):
        src = os.path.join(d, f)
        if not os.path.isfile(src) or not f.lower().endswith(SHOT_IMG) or f.startswith("."):
            continue
        res = shot_ingest(src, os.path.getmtime(src), f)
        ids.append(res["id"])
        try:
            shutil.move(src, os.path.join(done, f))
        except OSError:
            pass
    return ids


def stat_dir(sub):
    d = os.path.join(STATDIR, sub)
    os.makedirs(d, exist_ok=True)
    return d


def fp_path(name):
    return os.path.join(stat_dir("fp"), os.path.basename(name)[:-4] + ".json")


def media_dur(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    m = re.search(r"Duration: (\d+):(\d+):(\d+\.?\d*)", r.stderr.decode("utf-8", "ignore"))
    return int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)) if m else 0.0


def find_video_file(name):
    """Das Video liegt im Videos-Ordner oder (gesendet) im iCloud-Ordner. iCloud-Platzhalter (.icloud) zählen nicht."""
    for d in (OUT, export_dir()):
        p = os.path.join(d, name)
        if os.path.isfile(p) and os.path.getsize(p) > 10000:
            return p
    return None


def fp_make(name, path=None, force=False):
    """Fingerabdruck eines Videos – ein paar KB, reicht, um es auf einem Screenshot wiederzuerkennen."""
    f = fp_path(name)
    if os.path.isfile(f) and not force:
        old = load_json(f, None)
        if old and old.get("v") == 5:
            return old
    path = path or find_video_file(name)
    if not path:
        return None
    dur = media_dur(path)
    W, H = video_size(path)
    fw, fh = FP_W, max(8, int(round(FP_W * H / float(W))))
    fps = 4 if dur <= 45 else 2 if dur <= 120 else 1     # „Hart“ hat Einstellungen unter 0,5 s
    n = fw * fh * 3
    raw, ft = b"", []
    # Vorschaubilder sind fast immer aus der ersten Sekunde → dort dicht (8/s), danach 2/s
    for ss, tt, f_ in ((0.0, min(2.0, dur), 8), (2.0, max(0.0, dur - 2.0), fps)):
        if tt <= 0.05:
            continue
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % ss, "-i", path, "-t", "%.2f" % tt, "-vf",
                            "fps=%d,scale=%d:%d:flags=area,format=rgb24" % (f_, fw, fh), "-an", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
        c = len(r.stdout) // n
        raw += r.stdout[:c * n]
        ft += [round(ss + i / float(f_), 3) for i in range(c)]
    k = len(raw) // n
    if k < 1:
        return None
    g, rgb = bytearray(), []
    for i in range(k):
        fr = raw[i * n:(i + 1) * n]
        R, G, B = fr[0::3], fr[1::3], fr[2::3]
        g += bytes((299 * a + 587 * b + 114 * c) // 1000 for a, b, c in zip(R, G, B))
        rgb.append([round(sum(R) / len(R)), round(sum(G) / len(G)), round(sum(B) / len(B))])
    try:
        run_ff(["-ss", "0.4", "-i", path, "-frames:v", "1", "-vf", "scale=240:-2", "-q:v", "4",
                os.path.join(stat_dir("thumbs"), os.path.basename(name)[:-4] + ".jpg")])
    except Exception:
        pass
    rec = load_json(recipe_path(rec_name(name)), {}) or {}
    picks = rec.get("picks") or []
    cuts, t = [], 0.0
    for p in picks[:-1]:
        t += float(p.get("L") or 0)
        cuts.append(round(t, 3))
    h = next((i for i, p in enumerate(picks) if p.get("hookat")), None)
    if h is not None and picks[h].get("intro") == "build":    # „Ohne Hook, direkt im Takt“
        h = None
    meta = load_json(base_paths(os.path.join(OUT, rec_name(name)))[1], {})
    caps = [{"t": t_, "s": round(s_, 2), "e": round(e_, 2)} for t_, s_, e_ in clean_caps(meta.get("captions"))]
    fp = {"v": 5, "dur": round(dur, 3), "W": W, "H": H, "fw": fw, "fh": fh, "fps": fps, "n": k, "ft": ft,
          "g": base64.b64encode(bytes(g)).decode(), "rgb": rgb, "cuts": cuts, "caps": caps,
          "hook": [round(sum(float(q.get("L") or 0) for q in picks[:h]), 3), round(sum(float(q.get("L") or 0) for q in picks[:h + 1]), 3)] if h is not None else None,
          "intro": picks[h].get("intro") if h is not None else None, "look": rec.get("look"), "cut": rec.get("cut"),
          "made": time.strftime("%Y-%m-%d %H:%M:%S")}
    try:
        save_json(f, fp)
    except Exception as e:
        logline("Fingerabdruck nicht gespeichert: %r" % e)
    return fp


def fp_backfill():
    """Gesendete Videos ohne Fingerabdruck (vor v2.11) nachholen, solange die Datei noch im iCloud-Ordner liegt."""
    n = 0
    for name in list(stats_load()["videos"].keys()):
        if not name.endswith(".mp4"):
            continue
        old = load_json(fp_path(name), None)
        redo = bool(old) and not old.get("cuts") and os.path.isfile(recipe_path(rec_name(name)))   # v2.12: gestaucht
        if not old or redo:
            try:
                if fp_make(name, force=redo):
                    n += 1
            except Exception as e:
                logline("Fingerabdruck %s: %r" % (name, e))
    if n:
        logline("STATISTIK: %d Fingerabdrücke nachgeholt" % n)


def fp_frames(fp):
    """Graustufen-Bilder des Fingerabdrucks als PIL-Bilder."""
    Image = lazy_import("PIL.Image", ["pillow"])
    raw, fw, fh = base64.b64decode(fp["g"]), fp["fw"], fp["fh"]
    return [Image.frombytes("L", (fw, fh), raw[i * fw * fh:(i + 1) * fw * fh]) for i in range(len(raw) // (fw * fh))]


# ---- Texterkennung
def _ocr_vision(path):
    objc = lazy_import("objc", ["pyobjc-core"])
    Vision = lazy_import("Vision", ["pyobjc-framework-Vision"])
    Quartz = lazy_import("Quartz", ["pyobjc-framework-Quartz"])
    NSURL = lazy_import("Foundation", ["pyobjc-framework-Cocoa"]).NSURL
    out = []
    with objc.autorelease_pool():
        src = Quartz.CGImageSourceCreateWithURL(NSURL.fileURLWithPath_(path), None)
        img = Quartz.CGImageSourceCreateImageAtIndex(src, 0, None) if src else None
        if img is None:
            raise RuntimeError("Bild nicht lesbar")
        req = Vision.VNRecognizeTextRequest.alloc().init()
        req.setRecognitionLevel_(Vision.VNRequestTextRecognitionLevelAccurate)
        try:
            req.setRecognitionLanguages_(["de-DE", "en-US"])
        except Exception:
            pass
        req.setUsesLanguageCorrection_(False)            # Zahlen nicht „korrigieren“
        handler = Vision.VNImageRequestHandler.alloc().initWithCGImage_options_(img, None)
        ok = handler.performRequests_error_([req], None)
        if isinstance(ok, tuple):
            ok = ok[0]
        if not ok:
            raise RuntimeError("Vision hat nichts geliefert")
        for obs in req.results() or []:
            c = obs.topCandidates_(1)
            if not c:
                continue
            bb = obs.boundingBox()
            out.append({"t": str(c[0].string()), "x": float(bb.origin.x), "y": float(1 - bb.origin.y - bb.size.height),
                        "w": float(bb.size.width), "h": float(bb.size.height), "c": float(c[0].confidence())})
    return out


def _ocr_tesseract(path):
    """Ersatz ohne Mac (Linux/Tests). Dunkle Screenshots werden vorher invertiert – Tesseract mag dunkle Schrift."""
    Image = lazy_import("PIL.Image", ["pillow"])
    ImageOps = lazy_import("PIL.ImageOps", ["pillow"])
    im = Image.open(path).convert("L")
    W, H = im.size
    if sum(im.resize((32, 64)).getdata()) / 2048.0 < 110:
        im = ImageOps.invert(im)
    k = 2 if W < 1000 else 1
    if k > 1:
        im = im.resize((W * k, H * k))
    tmp = os.path.join(stat_dir("tmp"), "ocr_%d.png" % threading.get_ident())
    im.save(tmp)
    r = subprocess.run(["tesseract", tmp, "-", "-l", "deu+eng", "--psm", "11", "tsv"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
    words = []
    for ln in r.stdout.decode("utf-8", "ignore").splitlines()[1:]:
        p = ln.split("\t")
        if len(p) < 12 or not p[11].strip() or float(p[10]) < 20:
            continue
        x, y, w, h = (int(v) / float(k) for v in p[6:10])
        words.append({"t": p[11].strip(), "x": x / W, "y": y / H, "w": w / W, "h": h / H, "c": float(p[10]) / 100})
    words.sort(key=lambda d: (round((d["y"] + d["h"] / 2) * 200), d["x"]))
    out = []
    for d in words:                                       # Wörter auf einer Zeile mit kleiner Lücke → eine Phrase
        o = out[-1] if out else None
        if o and abs((o["y"] + o["h"] / 2) - (d["y"] + d["h"] / 2)) < 0.5 * max(o["h"], d["h"]) and \
                0 <= d["x"] - (o["x"] + o["w"]) < 1.6 * max(o["h"], d["h"]) * H / W:
            x2, y2 = max(o["x"] + o["w"], d["x"] + d["w"]), max(o["y"] + o["h"], d["y"] + d["h"])
            o["t"] += " " + d["t"]
            o["y"] = min(o["y"], d["y"])
            o["w"], o["h"] = x2 - o["x"], y2 - o["y"]
            o["c"] = min(o["c"], d["c"])
        else:
            out.append(dict(d))
    return out


def ocr_image(path):
    if sys.platform == "darwin" and not os.environ.get("REELGEN_OCR_TESS"):
        try:
            return _ocr_vision(path)
        except UserError:
            raise
        except Exception as e:
            logline("OCR (Apple Vision) ging nicht: %r" % e)
    if shutil.which("tesseract"):
        return _ocr_tesseract(path)
    raise UserError("Texterkennung geht hier nicht (Apple Vision fehlt).")


# ---- Zahlen und Bildschirme lesen
def ntext(s):
    s = str(s or "").lower().replace("\u00a0", " ")
    s = re.sub(r"[„“”\"'‚‘’«»…]", "", s)
    return re.sub(r"\s+", " ", s).strip()


def parse_val(s, kind):
    """„86,0%“ → 86.0 · „1.9 Sek.“ → 1.9 · „0 Std.:22 Min.:05 Sek.“ → 1325 · „1.234“ → 1234 · „12,3k“ → 12300."""
    t = ntext(s).replace(" ", "")
    if kind == "pct":
        m = re.search(r"(\d+(?:[.,]\d+)?)%", t)
        return float(m.group(1).replace(",", ".")) if m else None
    if kind == "sec":
        hms = re.findall(r"(\d+(?:[.,]\d+)?)(std|h|min|m|sek|s)", t)
        if not hms:
            m = re.match(r"^(\d+(?:[.,]\d+)?)$", t)
            return float(m.group(1).replace(",", ".")) if m else None
        mul = {"std": 3600, "h": 3600, "min": 60, "m": 60, "sek": 1, "s": 1}
        return sum(float(v.replace(",", ".")) * mul[u] for v, u in hms)
    t = re.sub(r"^[^\d]+", "", t)                         # Symbol davor (♡, Q …) weg
    m = re.match(r"^(\d+(?:[.,]\d+)*(?:k|tsd\.?|t|m|mio\.?)?)", t)
    return parse_count(m.group(1)) if m else None


def is_num(tok, kind):
    t = ntext(tok["t"])
    if kind == "pct":
        return bool(re.fullmatch(r"\d+(?:[.,]\d+)?\s?%", t))
    if kind == "sec":
        return bool(re.fullmatch(r"[\d.,:\s]*(std\.?|min\.?|sek\.?|s)[\d.,:\s\w]*", t)) and bool(re.search(r"\d", t))
    return bool(re.fullmatch(r"[^\w\s]?\s?\d+(?:[.,]\d+)*\s?(k|tsd\.?|mio\.?)?", t))


# (Plattform, Schlüssel, Beschriftungen, Art, wo der Wert steht)  – „below“: Kachel (Wert darunter), „right“: Zeile/Balken
SHOT_LABELS = [
    ("instagram", "views", ["aufrufe"], "count", "below"),
    ("instagram", "reach", ["betrachter", "erreichte konten"], "count", "below"),
    ("tiktok", "views", ["videoaufrufe"], "count", "below"),
    ("tiktok", "total_watch", ["gesamtabspielzeit"], "sec", "below"),
    (None, "avg_watch", ["durchschnittliche wiedergabezeit", "durchschnittliche wi"], "sec", "below"),
    ("tiktok", "completion", ["ganzes video angesc"], "pct", "below"),
    (None, "follows", ["neue follower"], "count", "below"),
    ("instagram", "skip_rate", ["übersprungen-rate", "ubersprungen-rate", "übersprungen"], "pct", "right"),
    ("instagram", "share_rate", ["geteilt-rate"], "pct", "right"),
    ("instagram", "like_rate", ["gefällt mir-rate", "gefallt mir-rate"], "pct", "right"),
    ("instagram", "save_rate", ["gespeichert-rate"], "pct", "right"),
    ("instagram", "repost_rate", ["repost-rate"], "pct", "right"),
    ("instagram", "comment_rate", ["kommentarrate", "kommentar-rate"], "pct", "right"),
    ("instagram", "src_reels", ["reels-tab"], "pct", "right"),
    ("instagram", "src_explore", ["explore", "entdecken"], "pct", "right"),
    ("instagram", "src_profile", ["profil"], "pct", "right"),
    ("instagram", "src_feed", ["feed"], "pct", "right"),
    ("instagram", "src_stories", ["stories"], "pct", "right"),
    ("tiktok", "src_fyp", ["für dich", "fur dich"], "pct", "right"),
    ("tiktok", "src_other", ["andere"], "pct", "right"),
    ("tiktok", "src_profile", ["persönliches profil", "personliches profil"], "pct", "right"),
    ("tiktok", "src_search", ["suchen"], "pct", "right"),
    ("tiktok", "src_follow", ["gefolgt"], "pct", "right"),
    ("tiktok", "src_dm", ["direktnachrichten"], "pct", "right"),
    ("tiktok", "src_sound", ["sound"], "pct", "right"),
]
STAT_NAMES = {"views": "Aufrufe", "reach": "Betrachter", "likes": "Likes", "comments": "Kommentare", "shares": "Geteilt",
              "saves": "Gespeichert", "reposts": "Reposts", "follows": "Neue Follower", "avg_watch": "Ø Wiedergabe (s)",
              "total_watch": "Abspielzeit gesamt (s)", "completion": "Ganz angesehen %", "avg_pct": "Ø angesehen %",
              "skip_rate": "Übersprungen %", "share_rate": "Geteilt %", "like_rate": "Gefällt mir %", "save_rate": "Gespeichert %",
              "repost_rate": "Repost %", "comment_rate": "Kommentare %", "views7d": "Aufrufe (7 Tage)", "drop_at": "Meiste weg bei (s)",
              "src_reels": "Quelle Reels-Tab %", "src_explore": "Quelle Explore %", "src_profile": "Quelle Profil %", "src_feed": "Quelle Feed %",
              "src_stories": "Quelle Stories %", "src_fyp": "Quelle Für dich %", "src_other": "Quelle Andere %", "src_search": "Quelle Suche %",
              "src_follow": "Quelle Gefolgt %", "src_dm": "Quelle Nachrichten %", "src_sound": "Quelle Sound %"}
MONATE = {"jan": 1, "feb": 2, "mär": 3, "mar": 3, "märz": 3, "apr": 4, "mai": 5, "jun": 6, "jul": 7, "aug": 8, "sep": 9, "okt": 10,
          "oct": 10, "nov": 11, "dez": 12, "dec": 12}


def yc(t):
    return t["y"] + t["h"] / 2


def text_lines(toks):
    """Textstücke einer Bildschirmzeile zusammenfassen (Tesseract zerlegt Überschriften in Wörter, Vision nicht)."""
    out = []
    for t in sorted(toks, key=lambda t: (yc(t), t["x"])):
        o = next((o for o in out if abs(yc(o) - yc(t)) < 0.5 * max(o["h"], t["h"]) and t["x"] - (o["x"] + o["w"]) < 0.08), None)
        if o:
            x2, y2 = max(o["x"] + o["w"], t["x"] + t["w"]), max(o["y"] + o["h"], t["y"] + t["h"])
            o["parts"].append(t)
            o["parts"].sort(key=lambda q: q["x"])
            o["t"] = " ".join(q["t"] for q in o["parts"])
            o["x"], o["y"] = min(o["x"], t["x"]), min(o["y"], t["y"])
            o["w"], o["h"] = x2 - o["x"], y2 - o["y"]
        else:
            out.append(dict(t, parts=[t]))
    return out


def shot_kind(toks):
    txt = " | ".join(ntext(t["t"]) for t in toks)
    ig = any(k in txt for k in ("übersprungen", "betrachter", "dein dashboard", "reels-tab", "so lange haben personen", "insights"))
    tt = any(k in txt for k in ("videoanalysen", "tiktok studio", "schlüsselmetriken", "beibehaltungsrate", "für dich", "ansichten in den letzten"))
    plat = "tiktok" if tt and not ig else "instagram" if ig else ("tiktok" if "zuschauer*innen" in txt else None)
    if plat == "instagram" and "dein dashboard" in txt or (plat == "instagram" and sum(1 for t in toks if ntext(t["t"]) == "aufrufe") >= 3):
        kind = "list"
    elif plat == "tiktok" and "ansichten in den letzten" in txt:
        kind = "list"
    else:
        kind = "detail"
    return plat, kind


def _label_hit(t, labels):
    s = ntext(t["t"])
    for lab in labels:
        if s == lab or (s.startswith(lab) and len(s) <= len(lab) + 14):
            return True
    return False


def read_labels(toks, plat, ar):
    """Beschriftung finden, Wert daneben (gleiche Zeile/Balken) oder darunter (Kachel) holen."""
    m, used = {}, set()
    for p_, key, labels, kind, where in SHOT_LABELS:
        if p_ not in (None, plat) or key in m:
            continue
        for lt in toks:
            if not _label_hit(lt, labels) or id(lt) in used:
                continue
            if where == "right":                          # Wert steht mit im selben Textstück („Für dich 99.4%“)
                mm = re.search(r"(\d+(?:[.,]\d+)?\s?%)$", ntext(lt["t"]))
                if mm and kind == "pct":
                    m[key] = parse_val(mm.group(1), "pct")
                    used.add(id(lt))
                    break
            best, bd = None, 9.0
            for vt in toks:
                if vt is lt or id(vt) in used or not is_num(vt, kind):
                    continue
                dy = yc(vt) - yc(lt)
                hh = max(lt["h"], 0.008)
                if where == "right":
                    if vt["x"] > lt["x"] + lt["w"] * 0.8 and -0.8 * hh <= dy <= 3.2 * hh and vt["x"] > 0.45:
                        d = abs(dy) + 0.02
                    else:
                        continue
                else:
                    ox = min(lt["x"] + lt["w"], vt["x"] + vt["w"]) - max(lt["x"], vt["x"])
                    if 0 < dy <= 4.5 * hh and (ox > 0 or abs(vt["x"] - lt["x"]) < 0.06):
                        d = dy
                    else:
                        continue
                if d < bd:
                    best, bd = vt, d
            if best is not None:
                v = parse_val(best["t"], kind)
                if v is not None:
                    m[key] = v
                    used.add(id(best))
                    used.add(id(lt))
                    break
    return m


def parse_when(toks, shot_t):
    """Veröffentlichungszeit: „Veröffentlicht am 5. Dez. 2026, 21:19“ oder Alter wie „2 Std.“, „1 Tag(e)“, „vor 6 Tagen“."""
    for t in toks:
        s = ntext(t["t"])
        mm = re.search(r"(\d{1,2})\.\s*([a-zä]{3,5})\.?\s*(\d{4})?,?\s*(\d{1,2}):(\d{2})", s)
        if mm and mm.group(2)[:3] in MONATE or (mm and mm.group(2) in MONATE):
            mon = MONATE.get(mm.group(2), MONATE.get(mm.group(2)[:3]))
            yr = int(mm.group(3) or time.strftime("%Y", time.localtime(shot_t)))
            try:
                return time.mktime((yr, mon, int(mm.group(1)), int(mm.group(4)), int(mm.group(5)), 0, 0, 0, -1)), 60
            except (OverflowError, ValueError):
                pass
    return None, None


def age_of(s):
    """„2 Std.“ → (7200, 3600) – Alter in Sekunden + Unschärfe."""
    s = ntext(s)
    m = re.search(r"(\d+)\s*(min|std|h|tag|tage|woche|wochen|w)\b", s.replace("(e)", "").replace("(n)", ""))
    if not m:
        return None
    n, u = int(m.group(1)), m.group(2)
    sec = {"min": 60, "std": 3600, "h": 3600, "tag": 86400, "tage": 86400, "woche": 604800, "wochen": 604800, "w": 604800}[u]
    return n * sec, sec


def status_time(toks, mtime):
    """Uhrzeit oben in der Statusleiste („22:31“) + Datum der Datei = wann der Screenshot gemacht wurde."""
    for t in toks:
        if t["y"] < 0.045 and t["x"] < 0.3:
            m = re.fullmatch(r"(\d{1,2})[:.](\d{2})", ntext(t["t"]).replace(" ", ""))
            if m:
                lt = list(time.localtime(mtime))
                cand = time.mktime((lt[0], lt[1], lt[2], int(m.group(1)), int(m.group(2)), 0, 0, 0, -1))
                return cand - 86400 if cand > mtime + 600 else cand
    return mtime


def img_bg(arr):
    np = lazy_import("numpy", ["numpy"])
    edge = np.concatenate([arr[:, :max(2, arr.shape[1] // 40)].reshape(-1, 3), arr[:, -max(2, arr.shape[1] // 40):].reshape(-1, 3)])
    return np.median(edge, axis=0)


def blob_box(arr, x0, y0, x1, y1, thr=18):
    """Größter zusammenhängender Bildbereich (Vorschaubild) zwischen y0 und y1 – Ränder per Abweichung vom Hintergrund."""
    np = lazy_import("numpy", ["numpy"])
    H, W = arr.shape[:2]
    X0, X1, Y0, Y1 = int(x0 * W), int(x1 * W), int(y0 * H), int(y1 * H)
    if X1 - X0 < 10 or Y1 - Y0 < 10:
        return None
    sub = arr[Y0:Y1, X0:X1].astype(np.int16)
    bg = np.median(np.concatenate([sub[:, :4].reshape(-1, 3), sub[:, -4:].reshape(-1, 3)]), axis=0)
    mask = np.abs(sub - bg).max(axis=2) > thr
    cs = np.where(mask.mean(axis=0) > 0.25)[0]
    if len(cs) < 8:
        return None
    # längste zusammenhängende Strecke nehmen (Text daneben fällt raus)
    def run(ix):
        best, cur = (ix[0], ix[0]), [ix[0], ix[0]]
        for i in ix[1:]:
            if i <= cur[1] + 3:
                cur[1] = i
            else:
                cur = [i, i]
            if cur[1] - cur[0] > best[1] - best[0]:
                best = tuple(cur)
        return best
    cx0, cx1 = run(cs)
    rs = np.where(mask[:, cx0:cx1 + 1].mean(axis=1) > 0.15)[0]     # Zeilen nur innerhalb der gefundenen Spalten zählen
    if len(rs) < 8:
        return None
    ry0, ry1 = run(rs)
    return ((X0 + cx0) / float(W), (Y0 + ry0) / float(H), (cx1 - cx0 + 1) / float(W), (ry1 - ry0 + 1) / float(H))


def read_curve(arr, toks, plat):
    """Zuschauer-Kurve („So lange haben Personen …“ / „Beibehaltungsrate“) Pixel für Pixel auslesen → [(Anteil der Länge, %)]."""
    np = lazy_import("numpy", ["numpy"])
    H, W = arr.shape[:2]
    lab = lambda pat: [t for t in toks if re.fullmatch(pat, ntext(t["t"]).replace(" ", ""))]
    l100, l50 = lab(r"100%"), lab(r"50%")
    if not l100 or not l50:
        return None, None
    a, b = l100[0], min(l50, key=lambda t: abs(t["x"] - l100[0]["x"]))
    y100, y50 = yc(a) * H, yc(b) * H
    if y50 <= y100:
        return None, None
    y0 = y100 + 2 * (y50 - y100)
    R, G, B = arr[..., 0].astype(int), arr[..., 1].astype(int), arr[..., 2].astype(int)
    if plat == "instagram":
        mask = (R > 160) & (B > 130) & (G < 120) & (R - G > 80)
    else:
        mask = (B > 180) & (R < 90) & (G > 70) & (G < 175) & (B - R > 120)
    top, bot = int(max(0, y100 - 0.012 * H)), int(min(H, y0 + 0.012 * H))
    band = mask[top:bot]
    cnt = band.sum(axis=0)
    xs = np.where(cnt > 0)[0]
    if len(xs) < W * 0.2:
        return None, None
    med = np.median(cnt[xs])
    pts = []
    for x in range(xs[0], xs[-1] + 1):
        if cnt[x] == 0 or cnt[x] > 3.5 * med + 2:          # Lücke oder senkrechte Linie (Abspielmarke)
            continue
        ys = np.where(band[:, x])[0]
        yy = top + ys.min() + (min(ys.max() - ys.min(), med) / 2.0)
        pts.append((x, max(0.0, min(100.0, (y0 - yy) / (y0 - y100) * 100))))
    if len(pts) < 10:
        return None, None
    x_a, x_b = pts[0][0], pts[-1][0]
    out, j = [], 0
    for i in range(51):                                   # gleichmäßig 51 Punkte
        xq = x_a + (x_b - x_a) * i / 50.0
        while j + 1 < len(pts) and pts[j + 1][0] <= xq:
            j += 1
        out.append([round(i / 50.0, 3), round(pts[j][1], 1)])
    # Endzeit von der Achse („0:16“, „00:17“)
    ends = [t for t in toks if re.fullmatch(r"0?\d:\d{2}", ntext(t["t"])) and yc(t) * H > y0 - 0.01 * H and yc(t) * H < y0 + 0.08 * H]
    end = max(ends, key=lambda t: t["x"]) if ends else None
    endsec = None
    if end and end["x"] > 0.5:
        mm, ss = ntext(end["t"]).split(":")
        endsec = int(mm) * 60 + int(ss)
    return out, endsec


def parse_shot(path, mtime=None):
    """Ein Screenshot → Plattform, Art, Zahlen, Kurve, Vorschaubilder (mit Text darin) – noch ohne Zuordnung."""
    Image = lazy_import("PIL.Image", ["pillow"])
    np = lazy_import("numpy", ["numpy"])
    toks = ocr_image(path)
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im)
    Wp, Hp = im.size
    ar = Hp / float(Wp)
    mtime = mtime or os.path.getmtime(path)
    t_shot = status_time(toks, mtime)
    plat, kind = shot_kind(toks)
    res = {"plat": plat, "kind": kind, "t": t_shot, "items": [], "ntok": len(toks)}
    if not plat:
        res["error"] = "Nicht erkannt – ist das ein Insights-/Analyse-Screenshot von Instagram oder TikTok?"
        return res, toks

    def thumb_of(box):
        if not box or box[2] < 0.04 or box[3] < 0.04:
            return None
        x, y, w, h = box
        crop = im.crop((int(x * Wp), int(y * Hp), int((x + w) * Wp), int((y + h) * Hp)))
        inner = [t for t in toks if x <= t["x"] + t["w"] / 2 <= x + w and y <= yc(t) <= y + h]
        keep = 1.0
        for t in inner:                                   # Plattform-Einblendung (Länge, Aufrufe) unten im Bild → abschneiden
            if re.fullmatch(r"[\d.,]+\s*(sek\.?|k|tsd\.?)?|▷?\s*[\d.,]+", ntext(t["t"])) and (t["y"] - y) / h > 0.6:
                keep = min(keep, max(0.5, (t["y"] - y) / h - 0.02))
        return {"box": [round(v, 4) for v in box], "img": crop, "text": [t["t"] for t in inner], "keep": round(keep, 3)}

    if kind == "detail":
        m = read_labels(toks, plat, ar)
        it = {"m": m, "thumbs": [], "dur": None, "dur_exact": False, "posted": None, "post_tol": None, "title": ""}
        posted, tol = parse_when(toks, t_shot)
        it["posted"], it["post_tol"] = posted, tol
        secs = [(t, float(mm.group(1).replace(",", "."))) for t in toks
                for mm in [re.fullmatch(r"(\d+[.,]\d+)\s*sek\.?", ntext(t["t"]))] if mm]
        full = " ".join(ntext(t["t"]) for t in sorted(toks, key=lambda t: (round(yc(t), 2), t["x"])))
        mm = re.search(r"durchschnitt\s+(\d+(?:[.,]\d+)?)\s*%", full)
        if mm:
            m["avg_pct"] = float(mm.group(1).replace(",", "."))
        mm = re.search(r"bei (\d+):(\d{2}) aufgeh", full)
        if mm:
            m["drop_at"] = int(mm.group(1)) * 60 + int(mm.group(2))
        if plat == "tiktok":                              # Zahlenreihe unter „Veröffentlicht am“: ▶ ♡ 💬 ↗ 🔖
            pub = [t for t in text_lines(toks) if re.match(r"ver(ö|o)ffentlicht", ntext(t["t"]))]
            if pub:
                row = sorted([t for t in toks if is_num(t, "count") and 0 < yc(t) - yc(pub[0]) < 0.08], key=lambda t: t["x"])
                if len(row) >= 4:
                    r0 = [t for t in row if abs(yc(t) - yc(row[0])) < 0.012]
                    for k_, t in zip(("views", "likes", "comments", "shares", "saves"), r0):
                        v = parse_val(t["t"], "count")
                        if v is not None:
                            m.setdefault(k_, v)
        ret, endsec = read_curve(arr, toks, plat)
        if ret:
            it["ret"] = ret
            if endsec and not it["dur"]:
                it["dur"] = endsec
        # Vorschaubilder: zwischen Überschrift und Kurve bzw. oben im Kopf
        lines = text_lines(toks)
        heads = [t for t in lines if re.search(r"(so lange haben|beibehaltungsrate|deinem video an|interesse verloren|zuschauer\*innen das)", ntext(t["t"]))]
        l100 = [t for t in toks if ntext(t["t"]).replace(" ", "") == "100%"]
        if heads and l100:
            hb = max((t for t in heads if yc(t) < yc(l100[0])), key=lambda t: t["y"] + t["h"], default=None)
            if hb:
                th = thumb_of(blob_box(arr, 0.12, hb["y"] + hb["h"] + 0.004, 0.88, l100[0]["y"] - 0.006))
                if th:
                    it["thumbs"].append(th)
        if plat == "tiktok":
            ttl = [t for t in lines if ntext(t["t"]) == "videoanalysen"]
            pub = [t for t in lines if re.match(r"ver(ö|o)ffentlicht", ntext(t["t"]))]
            if ttl and pub and pub[0]["y"] > ttl[0]["y"]:
                th = thumb_of(blob_box(arr, 0.2, ttl[0]["y"] + ttl[0]["h"] + 0.01, 0.8, pub[0]["y"] - 0.004))
                if th:
                    it["thumbs"].append(th)
        if plat == "tiktok" and secs:                     # Länge steht auf dem Vorschaubild („16.94 Sek.“), nicht Ø-Wiedergabe
            inb = [v for t, v in secs for th in it["thumbs"] if th["box"][0] <= t["x"] + t["w"] / 2 <= th["box"][0] + th["box"][2]
                   and th["box"][1] <= yc(t) <= th["box"][1] + th["box"][3] + 0.01]
            cand = inb or [v for t, v in secs if v != m.get("avg_watch")]
            if cand:
                it["dur"], it["dur_exact"] = max(cand), True
        for th in it["thumbs"]:
            th["text"] = [x for x in th["text"] if not re.fullmatch(r"\d+[.,]\d+\s*sek\.?", ntext(x))]
        if m or it.get("ret") or it["thumbs"]:
            res["items"].append(it)
        return res, toks

    # Listen: eine Zeile pro Video
    if plat == "instagram":
        anchors = [t for t in toks if ntext(t["t"]) in ("aufrufe", "aufruf") and t["x"] > 0.6]
    else:
        anchors = [t for t in toks if "ansichten in den letzten" in ntext(t["t"])]
    anchors.sort(key=yc)
    for i, a in enumerate(anchors):
        it = {"m": {}, "thumbs": [], "dur": None, "dur_exact": False, "posted": None, "post_tol": None, "title": ""}
        if plat == "instagram":
            num = [t for t in toks if is_num(t, "count") and t["x"] > 0.6 and 0 < yc(a) - yc(t) < 0.05]
            if not num:
                continue
            nv = max(num, key=yc)
            v = parse_val(nv["t"], "count")
            if v is not None:
                it["m"]["views"] = v
            lo = (yc(anchors[i - 1]) + 0.01) if i else nv["y"] - 0.06
            ttl = [t for t in toks if 0.12 < t["x"] < 0.6 and lo < yc(t) < yc(nv) + 0.012 and not is_num(t, "count")]
            if ttl:
                tl = min(ttl, key=lambda t: abs(yc(t) - yc(nv)))
                title = re.sub(r"\s*\d+\s*(std|min|tag|woche)\S*\.?$", "", tl["t"], flags=re.I).strip()
                it["title"] = title.rstrip(".… ")
                ag = age_of(tl["t"]) or age_of(" ".join(t["t"] for t in toks if abs(yc(t) - yc(tl)) < 0.01 and t["x"] > tl["x"]))
                if ag:
                    it["posted"], it["post_tol"] = res["t"] - ag[0], ag[1]
                cnt = sorted([t for t in toks if 0.12 < t["x"] < 0.6 and 0.005 < yc(t) - yc(tl) < 0.045], key=lambda t: t["x"])
                nums = []
                for t in cnt:
                    nums += [int(x) for x in re.findall(r"\d+", ntext(t["t"]).replace(".", ""))]
                if len(nums) == 4:
                    it["m"].update(likes=nums[0], comments=nums[1], reposts=nums[2], shares=nums[3])
                y_top, y_bot = tl["y"] - 0.035, yc(a) + 0.035
                th = thumb_of(blob_box(arr, 0.02, max(0, y_top), max(0.1, tl["x"] - 0.01), min(1, y_bot), thr=14))
                if th:
                    it["thumbs"].append(th)
        else:
            v = parse_val(ntext(a["t"]).split(" ")[0], "count")
            if v is not None:
                it["m"]["views7d"] = v
            ttl = [t for t in toks if 0.25 < t["x"] < 0.9 and -0.07 < yc(a) - yc(t) < 0.075 and t is not a]
            above = sorted([t for t in ttl if yc(t) < yc(a)], key=yc)
            it["title"] = " ".join(t["t"] for t in above)[:120]
            below = [t for t in ttl if yc(t) > yc(a)]
            for t in below:
                ag = age_of(t["t"])
                if ag:
                    it["posted"], it["post_tol"] = res["t"] - ag[0], ag[1]
            y_top = (above[0]["y"] if above else a["y"]) - 0.01
            y_bot = max([yc(t) for t in below] + [yc(a)]) + 0.02
            th = thumb_of(blob_box(arr, 0.06, y_top, 0.3, y_bot, thr=14))
            if th:
                it["thumbs"].append(th)
        if it["m"]:
            res["items"].append(it)
    return res, toks


# ---- Zuordnung: welcher Screenshot gehört zu welchem Video?
def _zncc(a, b):
    n = len(a)
    ma, mb = sum(a) / float(n), sum(b) / float(n)
    da = [x - ma for x in a]
    db = [x - mb for x in b]
    va, vb = math.sqrt(sum(x * x for x in da)), math.sqrt(sum(x * x for x in db))
    if va < 1e-6 or vb < 1e-6:
        return 0.0
    return sum(x * y for x, y in zip(da, db)) / (va * vb)


def thumb_vec(img, aspect, w=12):
    """Flächen-Mittelung (BOX) wie beim Fingerabdruck (ffmpeg area) – sonst bleiben im Vorschaubild Textkanten übrig,
    die im Fingerabdruck längst verwischt sind."""
    Image = lazy_import("PIL.Image", ["pillow"])
    h = max(6, int(round(w / aspect)))
    im = img.convert("L")
    if im.size[0] > 4 * FP_W:
        im = im.resize((FP_W * 2, max(4, int(round(FP_W * 2 * im.size[1] / float(im.size[0]))))), Image.BOX)
    return list(im.resize((w, h), Image.BOX).getdata()), (w, h)


def vis_score(th_img, fp, frames=None, keep=1.0):
    """Wie gut passt das Vorschaubild zu irgendeinem Bild des Videos? (Ausschnitt auf das Format des Vorschaubilds;
    `keep` < 1: nur der obere Teil zählt, unten steht eine Einblendung der Plattform)"""
    frames = frames if frames is not None else fp_frames(fp)
    tw, tH = th_img.size
    a_t = tw / float(tH)
    th_img = th_img.crop((0, 0, tw, max(4, int(tH * keep)))) if keep < 0.99 else th_img
    tv, (w, h) = thumb_vec(th_img, th_img.size[0] / float(th_img.size[1]))
    st = math.sqrt(sum((x - sum(tv) / len(tv)) ** 2 for x in tv) / len(tv))
    best, at = -1.0, 0
    fw, fh = fp["fw"], fp["fh"]
    a_f = fw / float(fh)
    if a_t > a_f:
        cw, ch = fw, fw / a_t
    else:
        cw, ch = fh * a_t, fh
    # mittig ausgeschnitten (Plattform-Vorschau) – oder oben/unten bündig, wenn ein dunkler Rand nicht mitgefunden wurde
    oys = [(fh - ch) / 2] + ([0.0, fh - ch] if fh - ch > 1 else [])
    boxes = [((fw - cw) / 2, oy, (fw + cw) / 2, oy + ch * keep) for oy in oys]
    Image = lazy_import("PIL.Image", ["pillow"])
    for i, fr in enumerate(frames):
        for box in boxes:
            fv = list(fr.crop(box).resize((w, h), Image.BOX).getdata())
            z = _zncc(tv, fv)
            if z > best:
                best, at = z, i
    ft = fp.get("ft") or []
    return best, (ft[at] if at < len(ft) else at / float(fp.get("fps") or 2)), st


def text_score(words, fp):
    caps = " ".join(c["t"] for c in fp.get("caps") or [])
    A = set(w for w in re.findall(r"[a-zäöüß]{3,}", ntext(" ".join(words))))
    B = set(re.findall(r"[a-zäöüß]{3,}", ntext(caps)))
    if not A or not B:
        return 0.0
    return len(A & B) / float(len(A))


def cand_videos():
    st = stats_load()
    out = []
    for name, v in st["videos"].items():
        fp = load_json(fp_path(name), None)
        if fp:
            out.append((name, v, fp))
    for f in sorted(os.listdir(stat_dir("fp"))):           # auch Videos mit Fingerabdruck, die (noch) nicht gesendet sind
        n = f[:-5] + ".mp4"
        if f.endswith(".json") and n not in st["videos"]:
            fp = load_json(os.path.join(stat_dir("fp"), f), None)
            if fp:
                out.append((n, {}, fp))
    return out


def match_item(it, cands, frames_cache):
    """Punkte je Video: Vorschaubild (Bild-Vergleich), Länge, Datum, Text im Bild / Titel. Höchste Punktzahl gewinnt."""
    scores = []
    for name, v, fp in cands:
        s, why, zv = 0.0, [], None
        if it.get("thumbs"):
            fr = frames_cache.get(name)
            if fr is None:
                fr = frames_cache[name] = fp_frames(fp)
            best = None
            for th in it["thumbs"]:
                z, at, sd = vis_score(th["img"], fp, fr, th.get("keep") or 1.0)
                if best is None or z > best[0]:
                    best = (z, at, sd)
            z, at, sd = best
            zv = z
            wv = 3.0 if sd > 10 else 1.5 if sd > 5 else 0.6     # fast einfarbige Vorschau sagt wenig
            s += wv * max(-0.5, (z - 0.6) / 0.4)                 # gleiches Bild ≈ 0,97+, ähnliches Material ≈ 0,8
            why.append("Bild %.0f%%" % (max(0, z) * 100))
        d = it.get("dur")
        if d:
            dd = abs(float(fp["dur"]) - d)
            if it.get("dur_exact"):
                s += 2.5 if dd < 0.08 else 1.0 if dd < 0.3 else -0.5 if dd < 1.0 else -2.5
            else:
                s += 0.8 if dd < 1.2 else 0 if dd < 2.5 else -1.0
            why.append("Länge %.1f s" % fp["dur"])
        words = sum((th["text"] for th in it.get("thumbs") or []), []) + [it.get("title") or ""]
        ts = text_score(words, fp)
        if ts:
            s += 2.0 * ts
            why.append("Text %.0f%%" % (ts * 100))
        sent = v.get("sent")
        if it.get("posted") and sent:
            try:
                ts_ = time.mktime(time.strptime(sent[:19], "%Y-%m-%d %H:%M:%S"))
            except ValueError:
                ts_ = None
            if ts_:
                dt = (it["posted"] - ts_) / 3600.0
                tol = (it.get("post_tol") or 3600) / 3600.0
                s += -2.0 if dt < -1 - tol else 0.8 if dt < 48 + tol else 0.3 if dt < 24 * 21 else -0.5
        scores.append((round(s, 2), name, why, zv))
    scores.sort(key=lambda c: -c[0])
    return scores


def group_details(shots):
    """Mehrere Screenshots desselben Videos (durchgescrollt) zusammenfassen: gleiche Plattform, kurz nacheinander,
    keine widersprüchlichen Zahlen."""
    groups = []
    for sh in sorted([s for s in shots if s.get("kind") == "detail" and s.get("items")], key=lambda s: s["t"]):
        it = sh["items"][0]
        g = groups[-1] if groups else None
        if g and g["plat"] == sh["plat"] and sh["t"] - g["t1"] < 240:
            clash = any(k in g["m"] and abs(float(g["m"][k]) - float(v_)) > 0.01 * max(1, abs(float(v_)))
                        for k, v_ in it["m"].items() if k in ("views", "reach", "avg_watch", "skip_rate", "completion"))
            if not clash:
                g["m"].update(it["m"])
                g["thumbs"] += it["thumbs"]
                g["shots"].append(sh["id"])
                g["t1"] = sh["t"]
                for k in ("ret", "dur", "dur_exact", "posted", "post_tol"):
                    if it.get(k) and not g.get(k) or (k == "dur" and it.get("dur_exact") and not g.get("dur_exact")):
                        g[k] = it[k]
                continue
        groups.append(dict(it, m=dict(it["m"]), thumbs=list(it["thumbs"]), plat=sh["plat"], kind="detail", shots=[sh["id"]], t=sh["t"], t1=sh["t"]))
    return groups


def shot_review(ids):
    """Für die Oberfläche: Screenshots (schon gelesen) → Einträge mit Vorschlag, welches Video es ist."""
    shots = []
    for sid in ids:
        sh = load_json(os.path.join(stat_dir("shots"), sid + ".json"), None)
        if sh:
            shots.append(sh)
    Image = lazy_import("PIL.Image", ["pillow"])
    for sh in shots:                                       # Vorschaubilder wieder ausschneiden
        img = None
        for it in sh.get("items") or []:
            for th in it.get("thumbs") or []:
                th["sid"] = sh["id"]
                if img is None:
                    img = Image.open(sh["path"]).convert("RGB")
                W, H = img.size
                x, y, w, h = th["box"]
                th["img"] = img.crop((int(x * W), int(y * H), int((x + w) * W), int((y + h) * H)))
    items = group_details(shots)
    for sh in shots:
        if sh.get("kind") == "list":
            for it in sh.get("items") or []:
                items.append(dict(it, plat=sh["plat"], kind="list", shots=[sh["id"]], t=sh["t"]))
    cands, cache, out = cand_videos(), {}, []
    scored = [match_item(it, cands, cache) if cands else [] for it in items]
    def sure_of(sc):
        """Sicher: klar vorn – oder das Bild ist eindeutig (gleiches Bild ≥ 94 %, alle anderen deutlich drunter)."""
        if not sc or sc[0][0] < 2.2:
            return False
        if len(sc) < 2 or sc[0][0] - sc[1][0] >= 0.9:
            return True
        z1, zs = sc[0][3], [c[3] for c in sc[1:] if c[3] is not None]
        return z1 is not None and z1 >= 0.94 and (not zs or z1 - max(zs) >= 0.08)
    for k, it in enumerate(items):
        # Detail ohne klares Bild, aber gleiche Aufrufe wie ein sicher erkannter Listen-Eintrag (kurz davor/danach) → dasselbe Video
        if it["kind"] == "detail" and not sure_of(scored[k]) and it["m"].get("views") is not None:
            twin = [j for j, o in enumerate(items) if o["kind"] == "list" and o["plat"] == it["plat"] and sure_of(scored[j])
                    and o["m"].get("views") == it["m"]["views"] and abs(o["t"] - it["t"]) < 3600]
            names = set(scored[j][0][1] for j in twin)
            if len(names) == 1:
                nm = names.pop()
                scored[k] = sorted([(s_ + (3.0 if n_ == nm else 0), n_, w_ + (["gleiche Aufrufe wie in der Liste"] if n_ == nm else []), z_)
                                    for s_, n_, w_, z_ in scored[k]], key=lambda c: -c[0])
    for k, it in enumerate(items):
        sc = scored[k]
        top = sc[0] if sc else None
        sure = sure_of(sc)
        out.append({"iid": "%s_%d" % (it["shots"][0], k), "plat": it["plat"], "kind": it["kind"], "shots": it["shots"], "t": it["t"],
                    "m": it["m"], "ret": it.get("ret"), "dur": it.get("dur"), "title": it.get("title") or "",
                    "thumb": ("/shot/%s.jpg?b=%s" % (it["thumbs"][0].get("sid") or it["shots"][0], ",".join("%.4f" % v for v in it["thumbs"][0]["box"])))
                    if it.get("thumbs") else "",
                    "pick": top[1] if sure else (top[1] if top and top[0] >= 1.2 else ""), "sure": sure,
                    "cands": [{"file": n, "score": s, "why": " · ".join(w)} for s, n, w, _ in sc[:6]]})
    return out


def shot_ingest(path, mtime=None, orig=""):
    """Screenshot ablegen (nach Inhalt benannt – doppelt reinziehen schadet nicht), lesen, Ergebnis merken."""
    sid = file_sha1(path)[:16]
    d = stat_dir("shots")
    ext = os.path.splitext(path)[1].lower() or ".png"
    dst = os.path.join(d, sid + ext)
    if ext == ".heic":                                     # iPhone-Format → PNG (macOS sips)
        png = os.path.join(d, sid + ".png")
        if not os.path.isfile(png):
            subprocess.run(["sips", "-s", "format", "png", path, "--out", png], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        dst = png
    elif not os.path.isfile(dst):
        shutil.copyfile(path, dst)
    meta = os.path.join(d, sid + ".json")
    old = load_json(meta, None)
    if old and old.get("parser") == SHOT_PARSER:
        return old
    res, toks = parse_shot(dst, mtime)
    for it in res["items"]:
        for th in it["thumbs"]:
            th.pop("img", None)
    res.update(id=sid, path=dst, orig=os.path.basename(orig or path)[:80], parser=SHOT_PARSER, toks=[
        {k: (round(v, 4) if isinstance(v, float) else v) for k, v in t.items()} for t in toks])
    save_json(meta, res)
    logline("SCREENSHOT gelesen: %s → %s/%s, %d Einträge, %d Textstücke%s" % (
        res["orig"], res.get("plat"), res.get("kind"), len(res["items"]), len(toks), (" – " + res["error"]) if res.get("error") else ""))
    return res


SHOT_PARSER = 1
FP_BACKFILL = {"started": False}


def shot_crop(path, b):
    """Screenshot (oder ein Ausschnitt daraus) als kleines JPEG für die Prüfliste."""
    Image = lazy_import("PIL.Image", ["pillow"])
    import io
    im = Image.open(path).convert("RGB")
    W, H = im.size
    if b:
        x, y, w, h = (float(v) for v in b.split(",")[:4])
        im = im.crop((int(x * W), int(y * H), int((x + w) * W), int((y + h) * H)))
    im.thumbnail((360, 720))
    out = io.BytesIO()
    im.save(out, "JPEG", quality=82)
    return out.getvalue()


def shots_md(n=12):
    """Für den Bericht: was ich aus deinen letzten Screenshots gelesen habe (Zahlen + erkannter Text) – damit Claude
    Lesefehler bei echten Screenshots findet."""
    d = os.path.join(STATDIR, "shots")
    if not os.path.isdir(d):
        return ""
    fs = sorted((f for f in os.listdir(d) if f.endswith(".json")), key=lambda f: os.path.getmtime(os.path.join(d, f)), reverse=True)[:n]
    if not fs:
        return ""
    out = ["\n## Letzte Screenshots (Statistik)"]
    for f in fs:
        sh = load_json(os.path.join(d, f), {})
        out.append("- %s → %s/%s, %d Einträge%s" % (sh.get("orig"), sh.get("plat"), sh.get("kind"), len(sh.get("items") or []),
                                                  (" – " + sh["error"]) if sh.get("error") else ""))
        for it in sh.get("items") or []:
            out.append("  - Zahlen %s · Länge %s · Kurve %s · Vorschaubilder %d%s" % (
                json.dumps(it.get("m"), ensure_ascii=False), it.get("dur"), "ja" if it.get("ret") else "nein", len(it.get("thumbs") or []),
                (" · „%s“" % it["title"]) if it.get("title") else ""))
        out.append("  - Text: " + " | ".join("%s@%.2f,%.2f" % (t.get("t"), t.get("x", 0), t.get("y", 0)) for t in (sh.get("toks") or [])[:70]))
    return "\n".join(out) + "\n"


def snap_save(name, it):
    """Zahlen eines Screenshots an ein Video hängen (Verlauf über die Zeit). Gleiche Plattform + gleiche Viertelstunde =
    ein Stand (durchgescrollte Screenshots ergänzen sich)."""
    with _SLOCK:
        st = stats_load()
        v = st["videos"].setdefault(name, {})
        snaps = v.setdefault("snaps", [])
        t = float(it.get("t") or time.time())
        tag = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t))
        cur = next((s for s in snaps if s.get("plat") == it["plat"] and abs(s.get("ts", 0) - t) < 900), None)
        if not cur:
            cur = {"plat": it["plat"], "ts": t, "t": tag, "m": {}, "shots": []}
            snaps.append(cur)
        cur["m"].update({k: v_ for k, v_ in (it.get("m") or {}).items() if isinstance(v_, (int, float))})
        if it.get("ret"):
            cur["ret"] = it["ret"]
        cur["shots"] = sorted(set(cur["shots"]) | set(it.get("shots") or []))
        snaps.sort(key=lambda s: s.get("ts", 0))
        v["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
        save_json(STATS, st)
    logline("ZAHLEN (Screenshot) %s → %s: %s" % (it["plat"], name, json.dumps(it.get("m"), ensure_ascii=False)[:300]))


def plat_latest(v):
    """Neuester Stand je Plattform (Feld für Feld – Liste und Detailansicht ergänzen sich). Von Hand Eingetragenes zählt
    für seine Plattform, wenn es dort noch nichts aus Screenshots gibt."""
    out = {}
    for s in sorted(v.get("snaps") or [], key=lambda s: s.get("ts", 0)):
        p = out.setdefault(s["plat"], {"m": {}})
        p["m"].update(s.get("m") or {})
        if s.get("ret"):
            p["ret"] = s["ret"]
        p["t"] = s.get("t")
    if float(v.get("views") or 0) > 0:
        p = out.setdefault(v.get("platform") or "instagram", {"m": {}, "t": v.get("updated")})
        for k in STAT_KEYS:
            if v.get(k) is not None:
                p["m"].setdefault(k, v[k])
    return out


def ret_at(ret, dur, sec):
    """Zuschauer-Anteil (0…1) nach `sec` Sekunden aus der ausgelesenen Kurve."""
    if not ret or not dur:
        return None
    f = sec / float(dur)
    for (f0, p0), (f1, p1) in zip(ret, ret[1:]):
        if f0 <= f <= f1:
            return (p0 + (p1 - p0) * ((f - f0) / (f1 - f0) if f1 > f0 else 0)) / 100.0
    return ret[-1][1] / 100.0 if f > ret[-1][0] else None


def hold3(p, dur):
    """Wie viele bleiben die ersten 3 Sekunden? Instagram: 1 − „Übersprungen“-Rate; sonst aus der Kurve."""
    m = p.get("m") or {}
    if m.get("skip_rate") is not None:
        return max(0.005, min(0.995, 1 - float(m["skip_rate"]) / 100.0))
    h = ret_at(p.get("ret"), dur, 3.0)
    return max(0.005, min(0.995, h)) if h is not None else None


def perf_rows(st):
    """(Video, Plattform) → Aufrufe, Interaktion, Halten – Grundlage für den Vergleich mit deinem eigenen Mittel."""
    rows = []
    for n, v in st.get("videos", {}).items():
        fp = load_json(fp_path(n), None) or {}
        for plat, p in plat_latest(v).items():
            m = p["m"]
            views = float(m.get("views") or 0)
            if views <= 0:
                continue
            if any(m.get(k) is not None for k in ("likes", "comments", "shares", "saves")):
                eng = (float(m.get("likes") or 0) + 2 * float(m.get("comments") or 0) + 3 * float(m.get("shares") or 0) +
                       3 * float(m.get("saves") or 0)) / max(1.0, views)
            elif any(m.get(k) is not None for k in ("like_rate", "comment_rate", "share_rate", "save_rate")):
                eng = (float(m.get("like_rate") or 0) + 2 * float(m.get("comment_rate") or 0) + 3 * float(m.get("share_rate") or 0) +
                       3 * float(m.get("save_rate") or 0)) / 100.0
            else:
                eng = None
            rows.append({"file": n, "plat": plat, "views": views, "eng": eng, "hold": hold3(p, fp.get("dur") or 0),
                         "avgw": (float(m["avg_watch"]) / fp["dur"]) if m.get("avg_watch") and fp.get("dur") else None})
    return rows


def perf_scores(st):
    """Leistung je Video, getrennt pro Plattform gegen DEIN Mittel (TikTok-Aufrufe sind anders als Instagram-Aufrufe):
    log2(Aufrufe/Median) + ½·log2(Interaktion/Median) + 0,8·(logit Halten − Median). Mehrere Plattformen → Mittelwert.
    Begrenzt auf ±2,5."""
    rows = perf_rows(st)
    med = lambda xs: (xs[(len(xs) - 1) // 2] + xs[len(xs) // 2]) / 2.0 if xs else None
    logit = lambda p: math.log(p / (1 - p))
    acc = {}
    for plat in set(r["plat"] for r in rows):
        R = [r for r in rows if r["plat"] == plat]
        if len(R) < 2:
            continue
        mv = med(sorted(r["views"] for r in R))
        me = med(sorted(r["eng"] for r in R if r["eng"] is not None))
        mh = med(sorted(logit(r["hold"]) for r in R if r["hold"] is not None))
        for r in R:
            sc = math.log2(max(1.0, r["views"]) / max(1.0, mv))
            if r["eng"] is not None and me is not None:
                sc += 0.5 * math.log2(max(1e-4, r["eng"]) / max(1e-4, me))
            if r["hold"] is not None and mh is not None:
                sc += 0.8 * (logit(r["hold"]) - mh)
            acc.setdefault(r["file"], []).append(sc)
    return {n: max(-2.5, min(2.5, sum(v) / len(v))) for n, v in acc.items()}


def dez(x, n=1):
    return ("%.*f" % (n, x)).replace(".", ",")


def ret_story(fp, ret, dur=None):
    """Kurve × Schnitt: wo springen die Leute ab, und was läuft da gerade (Hook, Schnitt, Textzeile)?"""
    dur = dur or fp.get("dur")
    if not ret or not dur:
        return None
    pts = [(f * dur, p) for f, p in ret]
    keys = {s: ret_at(ret, dur, s) for s in (1, 2, 3, 5)}
    worst, wt = 0.0, 0.0
    step = max(0.25, dur / 60.0)
    t = 0.0
    while t + 1.0 <= dur:
        a, b = ret_at(ret, dur, t), ret_at(ret, dur, t + 1.0)
        if a is not None and b is not None and a - b > worst:
            worst, wt = a - b, t
        t += step
    what = []
    hk = fp.get("hook")
    if hk and hk[0] <= wt + 0.5 < hk[1] + 0.01:
        what.append("Hook (%s, %s s)" % (INTROS.get(fp.get("intro"), (fp.get("intro") or "?",))[0], dez(hk[1] - hk[0])))
    near = [c for c in fp.get("cuts") or [] if wt - 0.3 <= c <= wt + 1.3]
    if near:
        what.append("Schnitt bei %s" % ", ".join("%s s" % dez(c) for c in near[:3]))
    caps = [c["t"] for c in fp.get("caps") or [] if c["s"] <= wt + 1.0 and c["e"] >= wt]
    if caps:
        what.append("Text „%s“" % caps[0][:40])
    flat = next((round(s, 1) for s, p in pts if p <= pts[-1][1] + 2.0), None)
    return {"hold": {str(k): (round(v * 100, 1) if v is not None else None) for k, v in keys.items()},
            "drop": {"at": round(wt, 1), "pct": round(worst * 100, 1), "what": what}, "flat_from": flat}


def stats_feats(name, rec):
    """Merkmale aus Rezept + Fingerabdruck (Anfang, Text ab Sekunde 0, erstes Bild hell/dunkel …)."""
    f = video_features(rec) if rec else {}
    fp = load_json(fp_path(name), None)
    if fp:
        caps = fp.get("caps") or []
        f["Text ab Start"] = "ja (in der 1. Sekunde)" if caps and caps[0]["s"] < 1.0 else "später/kein Text"
        if fp.get("rgb"):
            lum = sum(fp["rgb"][0]) / 3.0
            f["Erstes Bild"] = "dunkel" if lum < 60 else "mittel" if lum < 130 else "hell"
        if fp.get("cuts"):
            f["Erster Schnitt"] = "vor 1 s" if fp["cuts"][0] < 1 else "1–2,5 s" if fp["cuts"][0] < 2.5 else "nach 2,5 s"
    return f


def perf_table(st=None):
    """Pro Merkmal: mittlere Leistung (geschrumpft Richtung 0, damit 1 Glückstreffer nicht alles kippt) + Anzahl."""
    st = st or stats_load()
    sc = perf_scores(st)
    agg = {}
    for n, v in sc.items():
        rec = load_json(recipe_path(rec_name(n)), None)
        if not rec:
            continue
        for k, val in stats_feats(n, rec).items():
            a = agg.setdefault(k, {}).setdefault(val, [0.0, 0])
            a[0] += v
            a[1] += 1
    return {k: {val: (s_ / (n_ + 2.0), n_) for val, (s_, n_) in d.items()} for k, d in agg.items()}


def hold_table(st=None):
    """Was die ersten 3 Sekunden hält: mittleres Halten je Merkmal (nur Videos mit Übersprungen-Rate oder Kurve)."""
    st = st or stats_load()
    agg = {}
    for r in perf_rows(st):
        if r["hold"] is None:
            continue
        rec = load_json(recipe_path(rec_name(r["file"])), None)
        for k, val in stats_feats(r["file"], rec).items():
            a = agg.setdefault(k, {}).setdefault(val, [])
            a.append(r["hold"])
    return {k: {val: (sum(xs) / len(xs), len(xs)) for val, xs in d.items()} for k, d in agg.items()}


def record_event(e):
    e = dict(e)
    e["t"] = time.strftime("%Y-%m-%d %H:%M:%S")
    typ = e.get("type")
    if typ == "ui":
        # Bedienung aus dem Browser (gesammelt alle paar Sekunden): jede Aktion eine eigene Zeile in events.jsonl
        sid, lines = str(e.get("sid") or "")[:12], []
        for x in [x for x in (e.get("items") or []) if isinstance(x, dict)][:300]:
            y = {k: _clean(v) for k, v in x.items() if k not in ("type", "t", "sid")}
            ts = x.get("ts")
            y.update(type="ui", sid=sid, t=time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts / 1000.0)) if isinstance(ts, (int, float)) else e["t"])
            lines.append(y)
        _append_events(lines)
        if lines:
            logline("BEDIENUNG [%s]: %s" % (lines[-1].get("tab") or "-", " · ".join(ui_line(x) for x in lines))[:1500])
        return
    _append_events([e])
    clip = e.get("clip") or {}
    desc = lambda c: "%s %s %.0fs „%s“ %s" % (c.get("id"), src_key(c), float(c.get("dur") or 0), c.get("term", ""), c.get("page", ""))
    if typ in ("select", "deselect", "open"):
        logline({"select": "AUSGEWÄHLT", "deselect": "ABGEWÄHLT", "open": "ANGESEHEN"}[typ] + ": " + desc(clip))
        if typ != "open":
            learn(typ, clip)
    elif typ == "shown":
        for c in e.get("clips") or []:
            learn("shown", c)
        logline("GEZEIGT (%s): %s" % (e.get("term"), ", ".join(c.get("id", "") for c in e.get("clips") or [])))
    elif typ == "refresh":
        for c in e.get("rejected") or []:
            learn("reject", c)
        logline("NEUE GEWÜNSCHT (%s), weggeklickt: %s" % (e.get("term"), ", ".join(desc(c) for c in e.get("rejected") or [])))
    elif typ == "variant_pick":
        with _PLOCK:
            P = load_json(PREFS, {})
            for v in e.get("shown") or []:
                for dim, key in (("v_look", v.get("look")), ("v_style", v.get("style")), ("v_chaos", FX_KEY(v.get("chaos")))):
                    d = P.setdefault(dim, {})
                    d.setdefault(key, [0, 0])[0] += 1
            v = e.get("picked") or {}
            for dim, key in (("v_look", v.get("look")), ("v_style", v.get("style")), ("v_chaos", FX_KEY(v.get("chaos")))):
                P.setdefault(dim, {}).setdefault(key, [0, 0])[1] += 1
            save_json(PREFS, P)
        logline("FAVORIT ⭐ %s (%s) aus: %s" % (v.get("name"), v.get("label"),
                                              " | ".join("%s: %s" % (x.get("name"), x.get("label")) for x in e.get("shown") or [])))
    elif typ == "rating":
        logline("BEWERTUNG %s für %s: %s" % ({"up": "👍", "down": "👎"}.get(e.get("value"), e.get("value")),
                                             e.get("file"), e.get("comment") or "(kein Kommentar)"))
        if e.get("value") in ("up", "down") and e.get("file"):
            learn_video(e["file"], 2 if e["value"] == "up" else -2, "Bewertung")
    elif typ == "export":
        learn_video(e.get("video") or "", 3, "gesendet")
        if e.get("video"):
            stats_sent(os.path.basename(str(e["video"])))
    elif typ == "relook":
        logline("NEU RENDERN gewünscht: %s → Look %s, Schnitt %s (vorher %s / %s)" % (e.get("video"), e.get("look"), e.get("cut"),
                                                                                 e.get("from_look"), e.get("from_cut")))
        learn_video(e.get("video") or "", -1, "Look/Schnitt ersetzt")
        auto_fix_note(e)
    elif typ == "generate":
        pass                                   # steht schon als „=== NEUES VIDEO ===“ im Log
    else:
        logline("EVENT %s: %s" % (typ, json.dumps({k: v for k, v in e.items() if k not in ("t", "type")}, ensure_ascii=False)[:300]))


# ---------------------------------------------------------------- Auswertung: was ich über dich gelernt habe
def read_events(limit=200000):
    out = []
    try:
        with open(EVENTS, encoding="utf-8") as f:
            for line in f:
                try:
                    out.append(json.loads(line))
                except ValueError:
                    pass
    except OSError:
        pass
    return out[-limit:]


def _rate(d):
    sh, se = d
    return (se + 0.5) / (sh + 2.0)


def build_insights():
    """Liest alles mit, was du getan hast (events.jsonl, prefs.json, Rezepte) und zieht Schlüsse daraus.
    Ergebnis: Markdown für die Oberfläche und ~/ReelGenerator/insights.md (für Claude lesbar)."""
    from collections import Counter, defaultdict
    ev = read_events()
    P = load_json(PREFS, {})
    T = Counter(e.get("type") for e in ev)
    ui = [e for e in ev if e.get("type") == "ui"]
    days = sorted({str(e.get("t", ""))[:10] for e in ev if e.get("t")})
    md, concl = [], []
    built = max(T["generate"], sum(1 for line in tail_log(200000) if "=== NEUES VIDEO ===" in line))
    sent = [e.get("video") for e in ev if e.get("type") == "export"]
    ups = [e for e in ev if e.get("type") == "rating" and e.get("value") == "up"]
    downs = [e for e in ev if e.get("type") == "rating" and e.get("value") == "down"]
    md += ["# Was ich über dich gelernt habe", "",
           "_Stand %s · %d Aktionen an %d Tagen (%s bis %s)_" % (time.strftime("%d.%m.%Y %H:%M"), len(ev), len(days),
                                                                days[0] if days else "–", days[-1] if days else "–"), "",
           "## Überblick",
           "- Videos gebaut: **%d** · gesendet: **%d** · 👍 %d · 👎 %d" % (built, len(sent), len(ups), len(downs)),
           "- Clips angesehen: %d · ausgewählt: %d · „neue Clips“ verlangt: %d" % (T["open"], T["select"], T["refresh"]),
           "- Neu gerendert (Look/Schnitt getauscht): %d · Texte erkannt: %d · Text geändert: %d" % (T["relook"], T["transcribed"], T["recaption"] + T["finish"])]
    try:
        lyr = [load_json(os.path.join(LYRICS_DIR, f), {}) for f in os.listdir(LYRICS_DIR) if f.endswith(".json")]
    except OSError:
        lyr = []
    if lyr:
        md.append("- 📚 Song-Gedächtnis: %d Songs, %d Textzeilen gespeichert (%s)" % (
            len(lyr), sum(len(d.get("lines") or []) for d in lyr),
            ", ".join("%s: %d Zeilen" % (os.path.splitext(d.get("name") or "?")[0], len(d.get("lines") or [])) for d in lyr[:6])))
    if built:
        r = len(sent) / float(built)
        concl.append("Du sendest %.0f %% deiner gebauten Videos weiter%s." % (100 * r, " – die Trefferquote ist hoch" if r >= 0.5 else
                                                                            " – die meisten Versuche verwirfst du, ich sollte gezielter vorschlagen"))
    # ---- Gewinner: was du sendest / gut bewertest
    win, lose = Counter(), Counter()
    win_cut, win_fmt = Counter(), Counter()
    for v in sent:
        rec = load_json(recipe_path(rec_name(os.path.basename(str(v)))), None) if v else None
        if rec:
            win[LOOK_NAMES.get(rec.get("look"), rec.get("look"))] += 1
            win_cut[CUT_NAMES.get(rec.get("cut"), rec.get("cut"))] += 1
            win_fmt["%sx%s" % (rec.get("W"), rec.get("H"))] += 1
    replaced = Counter(LOOK_NAMES.get(e.get("from_look"), e.get("from_look")) for e in ev if e.get("type") == "relook" and e.get("from_look"))
    chosen = Counter(LOOK_NAMES.get(e.get("look"), e.get("look")) for e in ev if e.get("type") == "relook" and e.get("look"))
    for e in downs:
        rec = load_json(recipe_path(rec_name(os.path.basename(str(e.get("file") or "")))), None)
        if rec:
            lose[LOOK_NAMES.get(rec.get("look"), rec.get("look"))] += 1
    md += ["", "## Looks & Schnitt"]
    if win:
        md.append("- Gesendet mit Look: " + ", ".join("%s (%d×)" % x for x in win.most_common()))
        md.append("- Gesendet mit Schnitt: " + ", ".join("%s (%d×)" % x for x in win_cut.most_common()))
        md.append("- Formate der gesendeten Videos: " + ", ".join("%s (%d×)" % x for x in win_fmt.most_common()))
        concl.append("Dein Gewinner-Look ist **%s** (%d× gesendet)." % win.most_common(1)[0])
    if chosen:
        md.append("- Beim Neu-Rendern gewählt: " + ", ".join("%s (%d×)" % x for x in chosen.most_common()))
    if replaced:
        md.append("- Weg-gerendert (gefiel nicht): " + ", ".join("%s (%d×)" % x for x in replaced.most_common()))
        lk, n = replaced.most_common(1)[0]
        if n >= 2:
            concl.append("Den Look **%s** ersetzt du oft (%d×) – ich schlage ihn seltener vor." % (lk, n))
    if lose:
        md.append("- 👎 bei Look: " + ", ".join("%s (%d×)" % x for x in lose.most_common()))
    vl = P.get("v_look") or {}
    if vl:
        md.append("- Gelernte Look-Vorliebe (Wahl-Quote): " + ", ".join("%s %.0f %%" % (LOOK_NAMES.get(k, k), 100 * _rate(v))
                                                                      for k, v in sorted(vl.items(), key=lambda kv: -_rate(kv[1]))))
    # ---- Clips & Quellen
    md += ["", "## Clips & Suche"]
    for dim, title in (("src", "Quelle"), ("dur", "Cliplänge"), ("aspect", "Ausrichtung")):
        d = {k: v for k, v in (P.get(dim) or {}).items() if v[0] >= 5}
        if not d:
            continue
        nice = {"Internet": "Internet Archive", "Wikimedia": "Wikimedia Commons", "hoch": "Hochformat", "quer": "Querformat"}
        rates = sorted(((nice.get(k, k), _rate(v), v) for k, v in d.items()), key=lambda x: -x[1])
        md.append("- %s – Wahl-Quote: %s" % (title, ", ".join("%s %.0f %% (%d/%d)" % (k, 100 * r, v[1], v[0]) for k, r, v in rates)))
        if len(rates) >= 2 and rates[-1][1] > 0 and rates[0][1] / rates[-1][1] >= 1.8:
            concl.append("Bei der %s nimmst du **%s** deutlich lieber als %s (%.1f× so oft)." % (title, rates[0][0], rates[-1][0], rates[0][1] / rates[-1][1]))
    terms, sel_terms, refresh_terms = Counter(), Counter(), Counter()
    for e in ev:
        if e.get("type") == "shown" and e.get("term"):
            terms[e["term"].lower()] += 1
        elif e.get("type") == "select":
            sel_terms[str((e.get("clip") or {}).get("term") or "").lower()] += 1
        elif e.get("type") == "refresh" and e.get("term"):
            refresh_terms[e["term"].lower()] += 1
    if terms:
        md.append("- Häufigste Suchbegriffe: " + ", ".join("„%s“ (%d)" % x for x in terms.most_common(15)))
    if sel_terms:
        md.append("- Begriffe, aus denen du am meisten auswählst: " + ", ".join("„%s“ (%d)" % x for x in sel_terms.most_common(10) if x[0]))
    bad = [(t, n) for t, n in refresh_terms.most_common(8) if n >= 3]
    if bad:
        md.append("- Hier verlangst du oft neue Clips (wenig Passendes): " + ", ".join("„%s“ (%d×)" % x for x in bad))
        concl.append("Bei „%s“ findest du selten Passendes (%d× neue Clips verlangt) – verwandte Begriffe oder andere Quellen probieren." % bad[0])
    # ---- Song & Takt
    songs = [e for e in ev if e.get("type") == "song"]
    ai = [e for e in ev if e.get("type") == "beats_ai"]
    regions = [e for e in ev if e.get("type") == "song_region"]
    if songs or ai:
        md += ["", "## Song & Takt", "- Songs geladen: %d · KI-Takt erkannt: %d" % (len(songs), len(ai))]
        bpms = [float(e.get("bpm")) for e in ai if e.get("bpm")]
        if bpms:
            md.append("- Tempo deiner Songs (KI): " + ", ".join("%.0f" % b for b in bpms[-10:]) + " BPM")
        if regions:
            lens = sorted(float(e.get("end", 0)) - float(e.get("start", 0)) for e in regions)
            md.append("- Typische Ausschnittlänge: %.1f s (Median aus %d Einstellungen)" % (lens[len(lens) // 2], len(lens)))
    # ---- Bedienung
    if ui:
        clicks = Counter(str(e.get("el")) for e in ui if e.get("k") == "click")
        sets, txedits = defaultdict(Counter), []
        for e in ui:
            if e.get("k") == "set":
                el = str(e.get("el"))
                if el.startswith(("Textzeile", "Zeile geteilt", "Zeilen verbunden", "Zeile gelöscht")):
                    txedits.append((el.split(" ")[0] if el.startswith("Textzeile") else el, str(e.get("v"))))
                else:
                    sets[el][json.dumps(e.get("v"), ensure_ascii=False)[:120]] += 1
        tabt = Counter()
        prev = None
        for e in ui:
            ts = e.get("ts")
            if isinstance(ts, (int, float)) and prev and isinstance(prev.get("ts"), (int, float)) and prev.get("sid") == e.get("sid"):
                gap = (ts - prev["ts"]) / 1000.0
                if 0 < gap < 120 and prev.get("k") != "hide":
                    tabt[str(prev.get("tab") or "-")] += gap
            prev = e
        watch = defaultdict(float)
        start = {}
        for e in ui:
            if e.get("k") == "play":
                start[e.get("v")] = e.get("at") or 0
            elif e.get("k") in ("pause", "ended") and e.get("v") in start:
                watch[e.get("v")] += max(0.0, float(e.get("at") or 0) - float(start.pop(e.get("v")) or 0))
        md += ["", "## Bedienung", "- Sitzungen im Browser: %d · erfasste Aktionen: %d" % (len({e.get("sid") for e in ui}), len(ui))]
        if tabt:
            md.append("- Zeit pro Schritt: " + ", ".join("%s %d min" % (k, round(v / 60)) for k, v in tabt.most_common()))
        if clicks:
            md.append("- Meistgeklickt: " + ", ".join("„%s“ (%d)" % x for x in clicks.most_common(12)))
        for el, c in sorted(sets.items(), key=lambda kv: -sum(kv[1].values()))[:10]:
            md.append("- Einstellung `%s`: " % el + ", ".join("%s (%d×)" % x for x in c.most_common(4)))
        if watch:
            top = sorted(watch.items(), key=lambda kv: -kv[1])[:6]
            md.append("- Am längsten angeschaut: " + ", ".join("%s (%d s)" % (k, v) for k, v in top))
        if txedits:
            kinds = Counter(k for k, _ in txedits)
            md += ["", "## Deine Text-Korrekturen", "- " + ", ".join("%s: %d×" % kv for kv in kinds.most_common())]
            md += ["- %s: „%s“" % (k, v[:140]) for k, v in txedits[-15:]]
            if kinds.get("Zeile geteilt", 0) + kinds.get("Zeilen verbunden", 0) >= 3:
                concl.append("Du teilst/verbindest Textzeilen oft von Hand – daraus lerne ich, welche Wörter bei dir zusammenbleiben.")
        errs = [e for e in ui if e.get("k") == "jserr"]
        if errs:
            md.append("- ⚠️ Fehler in der Oberfläche: %d (zuletzt: %s)" % (len(errs), errs[-1].get("msg")))
    # ---- Deine Worte
    words, verdict = [], {}
    for e in ev:
        if e.get("type") != "rating":
            continue
        if e.get("value") in ("up", "down"):
            verdict[e.get("file")] = e["value"]
        if e.get("comment"):
            v = e.get("value") if e.get("value") in ("up", "down") else verdict.get(e.get("file"))
            words.append((e.get("t"), {"up": "👍", "down": "👎"}.get(v, "💬"), e.get("comment"), e.get("file") or ""))
    if words:
        md += ["", "## Was du gesagt hast"] + ["- %s %s „%s“ _(%s)_" % w for w in words[-25:]]
    errs = [line for line in tail_log(3000) if "ERGEBNIS: " in line and "Fertig" not in line]
    if errs:
        md += ["", "## Zuletzt schiefgegangen"] + ["- " + line.strip()[:200] for line in errs[-5:]]
    try:
        smd = stats_md()
    except Exception as e:
        smd = ["", "## Echte Zahlen", "- Auswertung ging nicht: %r" % e]
    if smd:
        md += smd
        tops = []
        for line in smd:
            m = re.match(r"^- ([^:]+): (.+?) ([+-]\d+\.\d) \((\d+)×\)", line)
            if m and float(m.group(3)) >= 0.2 and int(m.group(4)) >= 2:
                tops.append("%s **%s**" % (m.group(1), m.group(2)))
        if tops:
            concl.append("Bei deinem Publikum zieht laut deinen Zahlen: " + ", ".join(tops[:4]) + " – davon plane ich jetzt mehr ein.")
    if not concl:
        concl.append("Noch zu wenig Daten für Schlüsse – nach ein paar gesendeten oder bewerteten Videos wird es konkreter.")
    md[4:4] = ["## Schlüsse", ""] + ["- " + c for c in concl] + [""]
    text = "\n".join(md) + "\n"
    try:
        with open(os.path.join(HOME, "insights.md"), "w", encoding="utf-8") as f:
            f.write(text)
    except OSError:
        pass
    return {"md": text, "conclusions": concl}


def tail_log(n):
    try:
        with open(LOGFILE, encoding="utf-8", errors="replace") as f:
            return f.readlines()[-n:]
    except OSError:
        return []


def write_claude_report():
    """Eine Datei mit allem, was Claude braucht, um dich zu verstehen: Auswertung + letzte Aktionen + Einstellungen."""
    ins = build_insights()
    cfg = load_json(CFG, {})
    d = os.path.join(HOME, "berichte")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, "claude-bericht-%s.md" % time.strftime("%Y%m%d-%H%M"))
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Reelation v%s – Bericht für Claude\n\n" % VERSION)
        f.write("> Nur lokal erzeugt. Enthält keine API-Schlüssel.\n\n")
        f.write(ins["md"] + "\n## Letzte Einstellungen\n```json\n%s\n```\n" % json.dumps(cfg.get("last") or {}, ensure_ascii=False, indent=1))
        f.write("\n## Gelernte Gewichte (prefs.json, ohne Clip-IDs)\n```json\n%s\n```\n" % json.dumps(
            {k: v for k, v in load_json(PREFS, {}).items() if k != "id"}, ensure_ascii=False, indent=1))
        f.write(shots_md())
        f.write("\n## Letzte 1500 Log-Zeilen\n```\n%s```\n" % "".join(tail_log(1500)))
    logline("BERICHT FÜR CLAUDE: %s" % path)
    return path


# ---------------------------------------------------------------- Quellen
LOGFILE = os.path.join(HOME, "log.txt")
_CACHE_LOCK = threading.Lock()


def logline(msg):
    try:
        with open(LOGFILE, "a", encoding="utf-8") as f:
            f.write(time.strftime("%Y-%m-%d %H:%M:%S ") + msg + "\n")
    except Exception:
        pass


def http_json(url, headers=None):
    """JSON holen; Suchergebnisse werden 24 h zwischengespeichert (Pixabay verlangt das)."""
    ckey = re.sub(r"([?&])key=[^&]*", r"\1", url)
    cpath = os.path.join(HOME, "search_cache.json")
    with _CACHE_LOCK:
        cache = load_json(cpath, {})
        hit = cache.get(ckey)
        if hit and time.time() - hit[0] < 86400:
            return hit[1]
    data = _http_json(url, headers)
    with _CACHE_LOCK:
        cache = load_json(cpath, {})
        cache = {k: v for k, v in cache.items() if time.time() - v[0] < 86400}
        cache[ckey] = [time.time(), data]
        try:
            save_json(cpath, cache)
        except Exception:
            pass
    return data


def _http_json(url, headers=None, tries=3):
    h = {"User-Agent": user_agent(), "Accept": "application/json"}
    h.update(headers or {})
    for k in range(tries):
        req = urllib.request.Request(url, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=30, context=SSLCTX) as r:
                return json.loads(r.read().decode("utf-8"))
        except urllib.error.HTTPError as e:
            # Zu viele Anfragen / kurz überlastet: so lange warten, wie der Dienst sagt (höchstens 8 s)
            if e.code not in (429, 503) or k == tries - 1:
                raise
            try:
                wait = float(e.headers.get("Retry-After") or 0)
            except (TypeError, ValueError):
                wait = 0
            time.sleep(min(8.0, max(1.5 * (k + 1), wait)))


def pb_thumb(h):
    for k in ("tiny", "small", "medium"):
        t = ((h.get("videos") or {}).get(k) or {}).get("thumbnail")
        if t:
            return t
    return ""


def search_pixabay(key, term, n=60, page=1):
    """Englisch + Deutsch, seitenweise. Gibt (Clips, gibt_es_mehr) zurück."""
    out, ids, more = [], set(), False
    for lang in ("en", "de"):
        q = urllib.parse.urlencode({"key": key, "q": term[:100], "per_page": n, "page": page,
                                    "safesearch": "true", "lang": lang, "video_type": "film"})
        try:
            data = http_json("https://pixabay.com/api/videos/?" + q)
        except urllib.error.HTTPError as e:
            if e.code in (400, 401, 403):
                raise UserError("Pixabay lehnt den Schlüssel ab. Prüf ihn oben unter „Schlüssel“.")
            raise
        # Pixabay liefert höchstens 500 Treffer pro Suche
        if min(int(data.get("totalHits") or 0), 500) > page * n:
            more = True
        for h in data.get("hits", []):
            vid = "pb%s" % h.get("id")
            if vid in ids:
                continue
            ids.add(vid)
            var = []
            for v in (h.get("videos") or {}).values():
                if v.get("url") and v.get("width"):
                    var.append((int(v["width"]), int(v["height"]), v["url"]))
            if var:
                out.append({"id": vid, "dur": float(h.get("duration") or 0), "var": var,
                            "term": term, "src": "Pixabay", "page": h.get("pageURL", ""), "tags": h.get("tags", ""),
                            "thumb": pb_thumb(h), "preview": ((h.get("videos") or {}).get("tiny") or {}).get("url", "")})
    return out, more


def search_pexels(key, term, orientation=None, n=40, page=1):
    params = {"query": term, "per_page": n, "page": page}
    if orientation:
        params["orientation"] = orientation
    data = None
    for base in ("https://api.pexels.com/videos/search", "https://api.pexels.com/v1/videos/search"):
        try:
            data = http_json(base + "?" + urllib.parse.urlencode(params), {"Authorization": key})
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                continue
            if e.code in (401, 403):
                raise UserError("Pexels lehnt den Schlüssel ab. Prüf ihn oben unter „Schlüssel“.")
            raise
    out = []
    for v in (data or {}).get("videos", []):
        var = [(int(f["width"]), int(f["height"]), f["link"]) for f in v.get("video_files", [])
               if f.get("link") and f.get("width") and f.get("height") and "mp4" in (f.get("file_type") or "mp4")]
        if var:
            out.append({"id": "px%s" % v.get("id"), "dur": float(v.get("duration") or 0), "var": var,
                        "term": term, "src": "Pexels", "page": v.get("url", ""), "thumb": v.get("image", ""),
                        "preview": min(var, key=lambda x: x[0] * x[1])[2]})
    return out, bool((data or {}).get("next_page"))


def parse_len(v):
    try:
        if isinstance(v, (int, float)):
            return float(v)
        parts = [float(x) for x in str(v).split(":")]
        s = 0.0
        for p in parts:
            s = s * 60 + p
        return s
    except Exception:
        return 0.0


def search_archive(term, n=12, page=1):
    """Internet Archive: nur gemeinfreie Filme (Prelinger-Sammlung oder Public-Domain-Lizenz)."""
    q = '(%s) AND mediatype:(movies) AND (collection:(prelinger) OR licenseurl:(*publicdomain*))' % term
    params = [("q", q), ("fl[]", "identifier"), ("rows", str(n)), ("page", str(page)), ("output", "json")]
    data = http_json("https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(params))
    resp = data.get("response", {})
    ids = [d["identifier"] for d in resp.get("docs", []) if d.get("identifier")]

    def meta(ident):
        try:
            m = http_json("https://archive.org/metadata/%s" % urllib.parse.quote(ident))
        except Exception:
            return None
        files = []
        for f in m.get("files", []):
            name = f.get("name", "")
            if not name.lower().endswith((".mp4", ".mpeg4", ".m4v")):
                continue
            size = int(f.get("size") or 0)
            if size <= 0 or size > 400 * 1024 * 1024:
                continue
            files.append((size, name, parse_len(f.get("length")), int(f.get("width") or 640), int(f.get("height") or 480)))
        if not files:
            return None
        files.sort()
        size, name, length, w, h = files[0]  # kleinste Datei reicht für den Look
        if length < 4:
            return None
        url = "https://archive.org/download/%s/%s" % (urllib.parse.quote(ident), urllib.parse.quote(name))
        return {"id": "ia_" + re.sub(r"[^\w-]", "_", ident)[:60], "dur": length, "var": [(w, h, url)],
                "term": term, "src": "Internet Archive (gemeinfrei)",
                "page": "https://archive.org/details/%s" % ident,
                "thumb": "https://archive.org/services/img/%s" % urllib.parse.quote(ident), "preview": ""}

    with ThreadPoolExecutor(6) as ex:
        res = [r for r in ex.map(meta, ids) if r]
    return res, int(resp.get("numFound") or 0) > page * n


def search_wikimedia(term, n=40, page=1):
    """Wikimedia Commons: nur Videos mit Public Domain oder CC0."""
    params = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": "6",
              "gsrsearch": "filetype:video %s" % term, "gsrlimit": str(n), "gsroffset": str((page - 1) * n), "prop": "videoinfo",
              "viprop": "url|size|mime|extmetadata|derivatives", "viurlwidth": "320"}
    data = http_json("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params))
    out, stems = [], set()
    for p in (data.get("query") or {}).get("pages", {}).values():
        stem = re.sub(r"\(.*?\)|\d+|file:|\.\w+$", "", (p.get("title") or "").lower())
        stem = re.sub(r"[^a-z]+", " ", stem).strip()[:28]
        if stem in stems:
            continue
        stems.add(stem)
        vi = (p.get("videoinfo") or [{}])[0]
        lic = ((vi.get("extmetadata") or {}).get("LicenseShortName") or {}).get("value", "").lower()
        if not ("public domain" in lic or "cc0" in lic or lic.startswith("pd")):
            continue
        dur = float(vi.get("duration") or 0)
        var = []
        for d in vi.get("derivatives") or []:
            if d.get("src") and d.get("width") and d.get("height"):
                var.append((int(d["width"]), int(d["height"]), d["src"]))
        if not var and vi.get("url") and vi.get("width"):
            var.append((int(vi["width"]), int(vi["height"]), vi["url"]))
        if var and dur >= 3:
            out.append({"id": "wm%s" % p.get("pageid"), "dur": dur, "var": var, "term": term,
                        "src": "Wikimedia Commons (%s)" % lic, "page": vi.get("descriptionurl", ""),
                        "thumb": vi.get("thumburl", ""),
                        "preview": next((d["src"] for d in sorted(vi.get("derivatives") or [], key=lambda d: d.get("width") or 9999)
                                         if "mp4" in (d.get("type") or "")), "")})
    return out, "continue" in data


def pick_variant(c, W, H):
    var = sorted(c["var"], key=lambda x: x[0] * x[1])
    capped = [v for v in var if max(v[0], v[1]) <= 2560] or var[:1]
    for v in capped:
        if max(W / v[0], H / v[1]) <= 1.05:
            return v
    return capped[-1]


def download(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 10000:
        try:
            os.utime(path)                      # v2.18: „zuletzt gebraucht“ für das Aufräumen
        except OSError:
            pass
        return path
    req = urllib.request.Request(url, headers={"User-Agent": user_agent()})
    with urllib.request.urlopen(req, timeout=120, context=SSLCTX) as r, open(path + ".part", "wb") as f:
        shutil.copyfileobj(r, f, 1 << 20)
    os.replace(path + ".part", path)
    return path


# ---------------------------------------------------------------- Eigene Clips (v2.20)
# Bericht 10.12.: „Bentley gibt's in unseren Bibliotheken nicht, bei Pexels 10.000 – aber die API-Schlüssel sind gesperrt“
# (pexels.com: „New API key issuance is currently paused“). Runterladen von Hand ist erlaubt → eigene Videos reinziehen.
# Liegen in ~/ReelGenerator/eigene/ (das Aufräumen fasst den Ordner nie an), Liste in eigene/eigene.json.
OWN = os.path.join(HOME, "eigene")
OWN_JSON = os.path.join(OWN, "eigene.json")
OWN_LOCK = threading.Lock()
# v2.21 – „am einfachsten: von Pexels direkt in einen Ordner speichern, und er zeigt es mir bei meinen eigenen Clips“. Der Ordner
# ~/Downloads/Reel-Clips ist die Sammlung: was drin liegt, ist ein eigener Clip; reingezogene Videos landen auch dort; im Finder
# gelöscht = weg. eigene/ hält nur die vorbereiteten Fassungen (gedreht, ≤ 2560 px) + Vorschauen.
OWN_INBOX_DEFAULT = os.path.expanduser("~/Downloads/Reel-Clips")
VID_EXT = (".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi")
OWN_BUSY, OWN_SKIP = set(), set()
OWN_WAKE = threading.Event()      # v2.43: „↻ Neu laden“ weckt den Ordner-Abgleich sofort
OWN_STOP = set("""pexels pixabay mixkit coverr videvo stock video videos clip clips footage free uhd fhd hd sd qhd fps mp4 mov m4v
webm final copy kopie img mvi dsc vid pxl export edit edited new neu und and the der die das ein eine of in on at by from
production productions studio""".split())


def own_list():
    return [x for x in load_json(OWN_JSON, []) if isinstance(x, dict) and x.get("id")]


def own_save(lst):
    os.makedirs(OWN, exist_ok=True)
    save_json(OWN_JSON, lst)


def own_path(cid):
    e = next((x for x in own_list() if x["id"] == cid), None)
    p = os.path.join(OWN, os.path.basename(e["file"])) if e else None
    return p if p and os.path.isfile(p) else None


def own_clip(e):
    """Listeneintrag → Clip, wie ihn die Oberfläche und build() kennen."""
    u = "/own/" + urllib.parse.quote(e["file"])
    return {"id": e["id"], "dur": e["dur"], "var": [[e["w"], e["h"], u]], "term": e.get("term") or "eigener Clip",
            "src": e.get("src") or "Eigener Clip", "page": "Datei: " + (e.get("name") or e["file"]),
            "thumb": "/own/" + urllib.parse.quote(e["thumb"]) if e.get("thumb") else "",
            "preview": "/own/" + urllib.parse.quote(e["prev"]) if e.get("prev") else u, "own": True, "guess": bool(e.get("guess"))}


def name_term(name):
    """Begriff aus dem Dateinamen: „bentley-continental-gt-at-night.mp4“ → „bentley continental gt night“ (ohne Zahlen, Füllwörter)."""
    toks = [w for w in re.split(r"[^a-zA-Z0-9äöüÄÖÜß]+", os.path.splitext(os.path.basename(name))[0].lower()) if w]
    ws, skip = [], False
    for w in toks:
        if w == "pexels":                                # „pexels-cottonbro-5765454“: direkt danach kommt der Fotograf
            skip = True
            continue
        if any(ch.isdigit() for ch in w):                # Nummern, 4k, 2160p, 3840x2160, 25fps
            skip = False
            continue
        if skip:
            skip = False
            continue
        if len(w) >= 3 and w not in OWN_STOP:
            ws.append(w)
    return " ".join(ws[:4])


def media_probe(path):
    """(Breite, Höhe, Dauer, Codec, Drehung) aus „ffmpeg -i“ (ffprobe gibt es mit imageio-ffmpeg nicht)."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    t = r.stderr.decode("utf-8", "ignore")
    m = re.search(r"Duration: (\d+):(\d+):([\d.]+)", t)
    v = re.search(r"Stream #\S+.*?Video: (\w+).*?, (\d{2,5})x(\d{2,5})", t)
    if not m or not v:
        return None
    rot = re.search(r"rotat\w* *:? *(?:of )?(-?\d+)", t)          # „displaymatrix: rotation of -90.00 degrees“ / „rotate: 90“
    return (int(v.group(2)), int(v.group(3)), int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3)),
            v.group(1), int(rot.group(1)) % 360 if rot else 0)


# v2.28 – Bericht 14.12.: „ProRes-Video ließ sich nicht reinladen“ (handling_1_00103174.mov, Upload-Grenze 300 MB, kein Log).
# Profi-Material (ProRes, 10 Bit, HDR/HLG vom iPhone, 4K) wird beim Laden EINMAL in eine Arbeitskopie umgewandelt – wie die
# „optimierten Medien/Proxys“ in Schnittprogrammen: H.264, 8 Bit, Rec.709 (SDR), höchstens 1440 px an der kurzen Seite (reicht für
# 1350×1080 und 1080×1920 mit Ausschnitt), Ton AAC. Danach läuft alles wie mit Handy-Videos; das Ergebnis hat die normale Größe.
_FF_CAPS = {}


def ff_has(kind, name):
    """Kann dieses ffmpeg den Filter/Encoder? (imageio-ffmpeg auf dem Mac hat nicht alles, z. B. zscale oder videotoolbox.)"""
    if kind not in _FF_CAPS:
        try:
            r = subprocess.run([FFMPEG, "-hide_banner", "-" + kind], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=20)
            _FF_CAPS[kind] = r.stdout.decode("utf-8", "ignore")
        except Exception:
            _FF_CAPS[kind] = ""
    return re.search(r"\s%s\s" % re.escape(name), _FF_CAPS[kind]) is not None


def media_color(path):
    """Farb-Infos des ersten Videostreams: {bits, hdr ('hlg'|'pq'|None), prim, codec}."""
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    t = r.stderr.decode("utf-8", "ignore")
    v = re.search(r"Stream #\S+.*?Video: (\w+)[^,]*, (\w+)(?:\(([^)]*)\))?", t)
    if not v:
        return {}
    pix, tags = v.group(2), (v.group(3) or "")
    bits = 10 if re.search(r"p1[0-6]|10le|12le|16le", pix) else 8
    hdr = "hlg" if "arib-std-b67" in tags else "pq" if "smpte2084" in tags else None
    return {"codec": v.group(1), "pix": pix, "bits": bits, "hdr": hdr, "bt2020": "bt2020" in tags}


def sdr_chain(col):
    """ffmpeg-Filter: HDR (HLG/PQ) → SDR Rec.709. Mit zscale echte Tonwert-Abbildung (HLG: mobius, PQ: hable), sonst Näherung."""
    if not col.get("hdr"):
        return "colorspace=all=bt709:iall=bt2020:format=yuv420p" if col.get("bt2020") else ""
    tin = "arib-std-b67" if col["hdr"] == "hlg" else "smpte2084"
    if ff_has("filters", "zscale"):
        return ("zscale=tin=%s:min=bt2020nc:pin=bt2020:t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
                "tonemap=tonemap=%s:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p" % (tin, "mobius" if col["hdr"] == "hlg" else "hable"))
    return "colorspace=all=bt709:iall=bt2020:itrc=bt2020-10:format=yuv420p"     # HLG ist SDR-verträglich – Farben grob umrechnen


def h264_args(q="hq"):
    """Schnellster gute Encoder: Apple-Chip (videotoolbox) wenn da, sonst x264."""
    if ff_has("encoders", "h264_videotoolbox"):
        return ["-c:v", "h264_videotoolbox", "-b:v", "26M" if q == "hq" else "12M", "-allow_sw", "1"]
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16" if q == "hq" else "18"]


def ff_h264(pre, post, q="hq"):
    """ffmpeg mit H.264 – erst Apple-Chip-Encoder, wenn der scheitert, x264."""
    try:
        run_ff(pre + h264_args(q) + post)
    except Exception as e:
        if "videotoolbox" not in " ".join(h264_args(q)):
            raise
        logline("videotoolbox ging nicht (%s) – nehme x264" % str(e)[-200:])
        run_ff(pre + ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16" if q == "hq" else "18"] + post)


def rec_prepare(src, dst, short=1440, audio=True, say=None):
    """Arbeitskopie für Profi-Material. Gibt (Pfad, Beschreibung) zurück; normales H.264-SDR bleibt unangetastet."""
    pr = media_probe(src)
    if not pr:
        raise UserError("In dieser Datei finde ich kein Video.")
    w, h, dur, codec, rot = pr
    col = media_color(src)
    sw, sh = (h, w) if rot in (90, 270) else (w, h)
    if codec == "h264" and col.get("bits", 8) == 8 and not col.get("hdr") and not col.get("bt2020") and min(sw, sh) <= 2160 \
            and src.lower().endswith((".mp4", ".mov", ".m4v")):
        return src, ""
    k = min(1.0, float(short) / max(1, min(sw, sh)))
    W, H = int(sw * k) // 2 * 2, int(sh * k) // 2 * 2
    vf = ",".join(x for x in (sdr_chain(col), "scale=%d:%d:flags=lanczos" % (W, H), "setsar=1", "format=yuv420p") if x)
    desc = "%s %d×%d%s%s → H.264 %d×%d" % (codec.upper() if codec != "prores" else "ProRes", sw, sh,
                                          " %d Bit" % col["bits"] if col.get("bits", 8) > 8 else "",
                                          " " + col["hdr"].upper() if col.get("hdr") else "", W, H)
    if say:
        say("Wandle um: %s …" % desc)
    t0 = time.time()
    args = ["-i", src, "-map", "0:v:0"] + (["-map", "0:a:0?"] if audio else []) + ["-vf", vf]
    tail = (["-c:a", "aac", "-b:a", "256k"] if audio else ["-an"]) + ["-movflags", "+faststart",
                                                                       "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", dst]
    ff_h264(args, tail)
    desc += " (%.0f s)" % (time.time() - t0)
    logline("ARBEITSKOPIE: %s ← %s" % (desc, os.path.basename(src)))
    return dst, desc


def clip_guess(path, dur, crop=None):
    """Was ist drauf? Bestes Wort aus IDEA_VOCAB per Bild-KI – nur ein Vorschlag, du kannst es ändern."""
    clip_start()
    for _ in range(60):                                  # lädt gerade (z. B. kurz nach dem Start) → bis 30 s warten
        if clip_ready() or CLIP_STATE["state"] != "loading":
            break
        time.sleep(0.5)
    m = clip_ready()
    if not m:
        return ""
    try:
        fr = [f for f in clip_frames(path, [dur * q for q in (0.2, 0.5, 0.8)], crop) if f is not None]
        if not fr:
            return ""
        with _CLIP_LOCK:
            im = m.images(fr).mean(0)
            T = m.texts(["a photo of %s" % v for v in IDEA_VOCAB])
            s = T @ (im / im.norm())
        return IDEA_VOCAB[int(s.argmax())]
    except Exception as e:
        logline("Eigener Clip, Bild-KI: %r" % e)
        return ""


def own_inbox():
    d = (load_json(CFG, {}).get("own_dir") if os.path.exists(CFG) else "") or OWN_INBOX_DEFAULT
    try:
        os.makedirs(d, exist_ok=True)
    except OSError:
        d = os.path.join(OWN, "Reel-Clips")
        os.makedirs(d, exist_ok=True)
    return d


def own_import(tmp, name, src_file=None):
    """Datei vorbereiten: aufrecht drehen, höchstens 2560 px, H.264 ohne Ton, Vorschau + Standbild. Das Original (src_file im
    Ordner Reel-Clips) bleibt unangetastet. → (Eintrag, schon_da) – gleicher Inhalt schon da → der alte Eintrag."""
    os.makedirs(OWN, exist_ok=True)
    digest = file_sha1(tmp)
    with OWN_LOCK:
        old = next((x for x in own_list() if x.get("sha1") == digest), None)
    if old and os.path.isfile(os.path.join(OWN, old["file"])):
        return old, True
    info = media_probe(tmp)
    if not info or info[2] < 0.5:
        raise UserError("„%s“ kann ich nicht als Video lesen." % name)
    w, h, dur, codec, rot = info
    cid = "own_" + digest[:12]
    dst = os.path.join(OWN, cid + ".mp4")
    if rot in (90, 270):
        w, h = h, w
    sc = min(1.0, 2560.0 / max(w, h))
    W, H = even(w * sc), even(h * sc)
    col = media_color(tmp)                               # v2.28: ProRes/10 Bit/HDR (iPhone HLG) → SDR, sonst falsche Farben
    try:
        if codec == "h264" and sc >= 1.0 and not rot and col.get("bits", 8) == 8 and not col.get("hdr") and not col.get("bt2020") \
                and tmp.lower().endswith((".mp4", ".m4v", ".mov")):
            run_ff(["-i", tmp, "-map", "0:v:0", "-c:v", "copy", "-an", "-movflags", "+faststart", dst])
        else:
            vf = ",".join(x for x in (sdr_chain(col), "scale=%d:%d:flags=lanczos,setsar=1,format=yuv420p" % (W, H)) if x)
            ff_h264(["-i", tmp, "-map", "0:v:0", "-vf", vf], ["-an", "-movflags", "+faststart", dst])
    except Exception:
        try:
            os.remove(dst)
        except OSError:
            pass
        raise
    info = media_probe(dst) or (W, H, dur, "h264", 0)
    W, H, dur = info[0], info[1], info[2]
    pv, th = cid + "_prev.mp4", cid + "_thumb.jpg"
    t0 = max(0.0, min(dur * 0.3, dur - 6))
    pw = 360 if W >= H else 202
    try:
        run_ff(["-ss", "%.2f" % t0, "-i", dst, "-t", "6", "-vf", "scale=%d:-2" % pw, "-an", "-c:v", "libx264", "-preset", "veryfast",
                "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", os.path.join(OWN, pv)])
        run_ff(["-ss", "%.2f" % (t0 + 0.5), "-i", dst, "-frames:v", "1", "-vf", "scale=%d:-2" % (pw * 2), "-q:v", "4", os.path.join(OWN, th)])
    except Exception as e:
        logline("Eigener Clip Vorschau: %s" % str(e)[-200:])
    term, guess = name_term(name), False
    if not term:
        term, guess = clip_guess(dst, dur), True
    src = "Pexels (selbst geladen)" if "pexels" in name.lower() else "Pixabay (selbst geladen)" if "pixabay" in name.lower() else "Eigener Clip"
    e = {"id": cid, "file": os.path.basename(dst), "prev": pv if os.path.isfile(os.path.join(OWN, pv)) else "",
         "thumb": th if os.path.isfile(os.path.join(OWN, th)) else "", "w": W, "h": H, "dur": round(dur, 2),
         "term": term or "eigener Clip", "guess": guess, "name": os.path.basename(name)[:120], "src": src, "sha1": digest,
         "added": time.strftime("%Y-%m-%d %H:%M"), "t": time.time(), "src_file": src_file}
    with OWN_LOCK:
        lst = [x for x in own_list() if x["id"] != cid]
        own_save([e] + lst)
    logline("EIGENER CLIP: %s → %s (%dx%d, %.1f s, „%s“%s)" % (name, e["file"], W, H, dur, e["term"], ", Bild-KI geraten" if guess else ""))
    return e, False


def own_forget(cid, why="entfernt"):
    """Eintrag + vorbereitete Fassung weg (das Original im Ordner fasst das nicht an)."""
    with OWN_LOCK:
        lst = own_list()
        e = next((x for x in lst if x["id"] == cid), None)
        if not e:
            return None
        own_save([x for x in lst if x["id"] != cid])
    for k in ("file", "prev", "thumb"):
        try:
            if e.get(k):
                os.remove(os.path.join(OWN, os.path.basename(e[k])))
        except OSError:
            pass
    logline("EIGENER CLIP %s: %s" % (why, e.get("src_file") or e.get("name")))
    return e


def own_remove(cid):
    """🗑 in der App: Original aus Reel-Clips in den Papierkorb (zurücklegbar), vorbereitete Fassung weg."""
    e = next((x for x in own_list() if x["id"] == cid), None)
    if not e:
        return False
    if e.get("src_file"):
        p = os.path.join(own_inbox(), os.path.basename(e["src_file"]))
        OWN_BUSY.add(e["src_file"])
        try:
            if os.path.isfile(p):
                to_trash(p)
        finally:
            OWN_BUSY.discard(e["src_file"])
    own_forget(cid, "in den Papierkorb")
    return True


def own_scan(settle=3):
    """Ordner Reel-Clips abgleichen: neue Videos vorbereiten, im Finder gelöschte vergessen. Läuft alle 3 s im Hintergrund.
    settle = so lange muss die Datei unverändert sein (Neu laden: 1 s)."""
    d = own_inbox()
    files = {}
    for f in os.listdir(d):
        if f.startswith(".") or not f.lower().endswith(VID_EXT):
            continue                                     # .crdownload/.download/.part (lädt noch) haben andere Endungen
        try:
            st = os.stat(os.path.join(d, f))
        except OSError:
            continue
        if st.st_size >= 50000 and time.time() - st.st_mtime >= settle:   # erst, wenn die Datei fertig geschrieben ist
            files[f] = st
    lst = own_list()
    for e in lst:
        sf = e.get("src_file")
        if sf and sf not in OWN_BUSY and not os.path.exists(os.path.join(d, sf)):
            own_forget(e["id"], "im Finder gelöscht")
        elif not sf and os.path.isfile(os.path.join(OWN, e["file"])):
            # aus v2.20 (nur hochgeladen): die vorbereitete Fassung in den Ordner legen, damit alles an einem Ort ist
            nm = own_unique(d, e.get("name") or e["file"])
            shutil.copy2(os.path.join(OWN, e["file"]), os.path.join(d, nm))
            with OWN_LOCK:
                l2 = own_list()
                for x in l2:
                    if x["id"] == e["id"]:
                        x["src_file"] = nm
                own_save(l2)
    known = {e.get("src_file") for e in own_list()}
    for f, st in sorted(files.items(), key=lambda x: x[1].st_mtime):
        key = (f, st.st_size)
        if f in known or f in OWN_BUSY or key in OWN_SKIP:
            continue
        OWN_BUSY.add(f)
        try:
            e, dup = own_import(os.path.join(d, f), f, src_file=f)
            if dup:
                if e.get("src_file") and os.path.exists(os.path.join(d, e["src_file"])):
                    OWN_SKIP.add(key)                    # dieselbe Datei liegt zweimal im Ordner → einmal reicht
                    logline("EIGENER CLIP doppelt im Ordner: %s = %s" % (f, e["src_file"]))
                else:
                    with OWN_LOCK:
                        l2 = own_list()
                        for x in l2:
                            if x["id"] == e["id"]:
                                x["src_file"] = f
                        own_save(l2)
            else:
                record_event({"type": "own_add", "id": e["id"], "dur": e["dur"], "term": e["term"], "via": "ordner"})
        except Exception as ex:
            OWN_SKIP.add(key)
            logline("EIGENER CLIP FEHLER %s: %s" % (f, str(ex)[-300:]))
        finally:
            OWN_BUSY.discard(f)


def own_unique(d, name):
    base, ext = os.path.splitext(os.path.basename(name) or "clip.mp4")
    nm, k = base + (ext or ".mp4"), 2
    while os.path.exists(os.path.join(d, nm)):
        nm, k = "%s %d%s" % (base, k, ext or ".mp4"), k + 1
    return nm


def own_watch():
    while True:
        quick = OWN_WAKE.is_set()
        OWN_WAKE.clear()
        try:
            own_scan(1 if quick else 3)
        except Exception as e:
            logline("Ordner Reel-Clips: %r" % e)
        OWN_WAKE.wait(3)


# ---------------------------------------------------------------- Schnitt
def even(x):
    return int(round(x / 2.0)) * 2


STYLES = {"calm": "Ruhig (alle 2–4 Takte)", "slow": "Langsam", "mid": "Mittel", "fast": "Schnell", "hook": "Hook (ruhig → Drop → schnell)",
          "flow": "Fluss (lange, ruhige Einstellungen)", "burst": "Salven (harte schnelle Schnitte)"}


def plan_rhythm(total, tempo, bpm, rnd, drop=None):
    """Schnittrhythmus im Takt. Stile:
    slow/mid/fast  normale Schnitte, lange Halter, gelegentliche Salven
    hook           vor dem Drop nur lange Einstellungen, danach schnell mit Salven
    flow           lange Einstellungen (für Überblendungen)
    burst          fast nur harte schnelle Schnitte und Salven"""
    if tempo not in STYLES:
        tempo = "mid"
    b = 60.0 / (bpm if bpm and bpm > 0 else 120)

    def fit(base):
        while base * b < 0.3:
            base *= 2
        return base

    if tempo == "hook":
        # Drop: angegebene Sekunde oder ca. 35 % der Länge, auf den nächsten Takt (4 Schläge) gerundet
        d = drop if drop and 0 < drop < total else total * 0.35
        bar = 4 * b
        d = max(bar, round(d / bar) * bar)
    L = []
    while sum(L) < total - 0.05:
        t = sum(L)
        r = rnd.random()
        if tempo == "calm":
            L.append(fit(4) * rnd.choice([2, 2, 3, 4]) * b)   # 2–4 Takte pro Einstellung, keine Salven
        elif tempo == "flow":
            L.append(fit(4) * rnd.choice([2, 2, 3, 4]) * b)
        elif tempo == "burst":
            base = fit(1)
            if r < 0.35 and len(L) > 1:
                half = base / 2.0 if base * b / 2 >= 0.18 else base
                L += [half * b] * rnd.choice([4, 6, 8])
            elif r < 0.45:
                L.append(base * 4 * b)
            else:
                L.append(base * rnd.choice([1, 1, 2]) * b)
        elif tempo == "hook" and t < d - 0.01:
            seg = fit(4) * rnd.choice([2, 2, 4]) * b
            L.append(min(seg, d - t))                    # genau auf den Drop schneiden
        else:
            base = fit({"slow": 4, "mid": 2, "fast": 1, "hook": 1}[tempo])
            if r < (0.25 if tempo == "hook" else 0.15) and len(L) > 1:
                half = base / 2.0 if base * b / 2 >= 0.2 else base
                L += [half * b] * 4                      # Salve: 4 schnelle Schnitte
            elif r < 0.35:
                L.append(base * 4 * b)                   # langer Halter
            else:
                L.append(base * rnd.choice([1, 2, 2]) * b)
    while len(L) > 1 and sum(L) - L[-1] >= total:
        L.pop()
    L[-1] = total - (sum(L) - L[-1])
    if L[-1] < 0.25 and len(L) > 1:
        L[-2] += L.pop()
    return L


def plan_lengths(total, tempo, bpm, rnd):
    L = []
    if bpm and bpm > 0:
        b = 60.0 / bpm
        opts = {"slow": [8, 8, 4], "mid": [4, 4, 2, 8], "fast": [2, 2, 1, 4]}[tempo]
        while sum(L) < total - 0.05:
            k = rnd.choice(opts)
            while k * b < 0.4:
                k *= 2
            L.append(k * b)
    else:
        lo, hi = {"slow": (2.8, 5.0), "mid": (1.4, 2.8), "fast": (0.6, 1.4)}[tempo]
        while sum(L) < total - 0.05:
            L.append(rnd.uniform(lo, hi))
    over = sum(L) - total
    if over > 0:
        L[-1] -= over
        if L[-1] < 0.35 and len(L) > 1:
            L[-2] += L.pop()
    return L


# ---------------------------------------------------------------- Film-LUTs (v2.3)
# Echte 3D-Farbtabellen (.cube, 33³) statt nur eq/colorbalance: eine LUT kann Farben abhängig von Helligkeit UND
# Farbton verbiegen (Schatten türkis, Haut warm, Lichter weich abgerundet, Grün Richtung Oliv) – das macht den
# Unterschied zwischen „Filter drauf“ und „gegradet“. Die Tabellen werden hier selbst berechnet (keine fremden
# Dateien, keine Lizenzfragen) und in ~/ReelGenerator/luts/ zwischengespeichert. Vorbilder: Kino-Kopierfilm,
# Portrait-Negativfilm, Kunstlicht-Film bei Tageslicht, Bleichbad-Entwicklung.
LUT_DIR = os.path.join(HOME, "luts")
LUT_VER = 1
LUT_SIZE = 33


def _lut_apply(name, c, np):
    def luma(x):
        return (x[..., 0] * 0.2126 + x[..., 1] * 0.7152 + x[..., 2] * 0.0722)[..., None]

    def sat(x, k):
        y = luma(x)
        return y + (x - y) * k

    def scurve(x, k):                                       # Kontrast mit weichem Fuß und weicher Schulter
        x = np.clip(x, 0, 1)
        return x + k * (x * x * (3 - 2 * x) - x)

    def split(x, sh, hi):                                   # Farbe in Schatten bzw. Lichter mischen
        y = luma(x)
        return x + (1 - y) ** 2 * np.array(sh) + y ** 2 * np.array(hi)

    def lift(x, b, w):                                      # Film erreicht nie ganz Schwarz/Weiß
        return b + x * (w - b)

    def dominant(x, ch):                                    # wie stark ein Kanal die Farbe bestimmt (0…1)
        o = [i for i in range(3) if i != ch]
        return np.clip((x[..., ch] - np.maximum(x[..., o[0]], x[..., o[1]])) * 3.0, 0, 1)[..., None]
    if name == "kino":
        c = sat(c, 1.06)
        c = scurve(c, 0.55)
        c = split(c, (-0.035, 0.012, 0.04), (0.045, 0.015, -0.045))
        y = luma(c)
        c = y + (c - y) * (1 - 0.4 * y ** 2)               # Lichter entsättigen, wie Kopierfilm
        c = c + dominant(c, 1) * np.array([0.02, -0.03, 0.03])   # Grün → leicht türkis
        c = lift(c, 0.035, 0.955)
    elif name == "portrait":
        c = scurve(c, 0.15)
        c = c * np.array([1.03, 1.0, 0.95])                # warmes Licht
        c = split(c, (0.02, 0.012, -0.005), (0.05, 0.025, -0.035))
        c = sat(c, 0.88)
        c = c + dominant(c, 1) * np.array([0.05, 0.0, -0.03])    # Grün → Oliv/Gelbgrün, Pastell
        c = c + dominant(c, 0) * np.array([0.0, 0.025, 0.015])   # Rot/Haut weicher, Richtung Pfirsich
        c = lift(c, 0.05, 0.97)
    elif name == "kunstlicht":
        c = c * np.array([0.93, 1.0, 1.09])                # Kunstlicht-Film bei Tageslicht: kühl
        c = scurve(c, 0.35)
        c = split(c, (-0.02, 0.02, 0.05), (0.0, 0.015, 0.03))
        c = c + dominant(c, 0) * np.array([0.06, -0.01, -0.02])  # Rot bleibt kräftig (Neon, Rücklichter)
        c = sat(c, 1.05)
        c = lift(c, 0.03, 0.97)
    elif name == "bleich":
        c = sat(c, 0.45)
        c = scurve(c, 0.85)
        c = split(c, (0.0, 0.006, 0.02), (0.01, 0.005, -0.005))
        c = lift(c, 0.02, 0.98)
    return np.clip(c, 0, 1)


def film_lut(name):
    """Pfad zur .cube-Datei (wird beim ersten Mal berechnet) – oder None, wenn numpy fehlt."""
    path = os.path.join(LUT_DIR, "%s_v%d.cube" % (name, LUT_VER))
    if os.path.isfile(path):
        return path
    try:
        np = lazy_import("numpy", ["numpy"])
    except Exception:
        return None
    n = LUT_SIZE
    g = np.linspace(0, 1, n)
    b_, g_, r_ = np.meshgrid(g, g, g, indexing="ij")         # .cube: Rot läuft am schnellsten
    c = _lut_apply(name, np.stack([r_, g_, b_], axis=-1).reshape(-1, 3), np)
    os.makedirs(LUT_DIR, exist_ok=True)
    tmp = path + ".part"
    with open(tmp, "w") as f:
        f.write('TITLE "Reelation %s"\nLUT_3D_SIZE %d\n' % (name, n))
        f.write("\n".join("%.5f %.5f %.5f" % tuple(v) for v in c) + "\n")
    os.replace(tmp, path)
    return path


def ff_quote(path):
    """Pfad für einen ffmpeg-Filter in einfache Anführungszeichen setzen."""
    return "'" + path.replace("\\", "/").replace("'", "'\\''") + "'"


def halation(W, H, opacity, tint=None, rgb=False):
    """Lichthof um helle Stellen (Licht streut im Film zurück) – optional rot gefärbt wie bei Kunstlicht-Film.
    Achtung: ohne rgb=True landet ein gefärbter Schein in YUV-Ebenen (verschiebt Farben Richtung Magenta) – Neon Noir,
    Infrarot und Kunstlicht sind genau SO abgestimmt und bleiben so. Neue Looks nehmen rgb=True (echtes Mischen in RGB)."""
    mix = ",colorchannelmixer=rr=1:gg=%.2f:bb=%.2f" % tint if tint else ""
    if rgb:
        return ("format=gbrp,split[ha][hb];[hb]scale=%d:%d,curves=all='0/0 0.68/0 1/1',gblur=sigma=3%s,format=gbrp,scale=%d:%d[hg];"
                "[ha][hg]blend=all_mode=screen:all_opacity=%.2f,format=yuv420p" % (even(W / 4), even(H / 4), mix, W, H, opacity))
    return ("split[ha][hb];[hb]scale=%d:%d,curves=all='0/0 0.68/0 1/1',gblur=sigma=3%s,scale=%d:%d[hg];"
            "[ha][hg]blend=all_mode=screen:all_opacity=%.2f" % (even(W / 4), even(H / 4), mix, W, H, opacity))


def color_stats(path, start, dur, crop=None):
    """Farbe einer Einstellung: Mittelwert R/G/B, Helligkeit + Kontrast (Std.), Farbigkeit – aus 3 Bildern (32×18)."""
    dur = max(0.4, float(dur))
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + \
        "fps=%.4f,scale=32:18:flags=area,format=rgb24" % (3.0 / dur)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, start), "-t", "%.2f" % dur, "-i", path,
                            "-vf", vf, "-frames:v", "3", "-an", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    except Exception:
        return None
    raw = r.stdout
    n = len(raw) // 3
    if n < 32 * 18:
        return None
    R, G, B = raw[0::3], raw[1::3], raw[2::3]
    mr, mg, mb = sum(R) / n / 255.0, sum(G) / n / 255.0, sum(B) / n / 255.0
    Y = [(0.299 * a + 0.587 * b + 0.114 * c) / 255.0 for a, b, c in zip(R, G, B)]
    my = sum(Y) / n
    sy = (sum((y - my) ** 2 for y in Y) / n) ** 0.5
    chroma = sum(max(a, b, c) - min(a, b, c) for a, b, c in zip(R[::4], G[::4], B[::4])) / len(R[::4]) / 255.0
    return {"r": round(mr, 4), "g": round(mg, 4), "b": round(mb, 4), "y": round(my, 4), "sy": round(sy, 4),
            "sat": round(chroma, 4)}


def _blur(np, a, r):
    """Schnelle Box-Unschärfe (2 Durchgänge ≈ Gauß) über die letzten zwei Achsen."""
    k = 2 * r + 1
    for _ in range(2):
        for ax in (a.ndim - 1, a.ndim - 2):
            pw = [(0, 0)] * a.ndim
            pw[ax] = (r + 1, r)
            c = np.cumsum(np.pad(a, pw, mode="edge"), axis=ax)
            n = a.shape[ax]
            a = (np.take(c, range(k, k + n), axis=ax) - np.take(c, range(0, n), axis=ax)) / k
    return a


def subject_track(path, start, dur, crop=None, fps=4):
    """v2.15 – Bericht 08.12. 19:15: „der Fußballer ist im Mittelpunkt, er zoomt einfach nach rechts irgendwohin – anhand
    von was?“ Bisher: gar nichts, Ausschnitt und Schwenk waren Zufall. Jetzt wird pro Einstellung das Motiv gesucht:
    auffällige Stellen (Spectral-Residual-Saliency nach Hou & Zhang 2007, auf Helligkeit und zwei Farbachsen) plus
    Bewegung, die sich vom Rest des Bildes abhebt (Kameraschwenk zählt nicht). Ergebnis: Liste (Zeit, x, y, Sicherheit),
    x/y als Anteil der Bildbreite/-höhe im (zugeschnittenen) Quellbild, zeitlich geglättet."""
    try:
        np = lazy_import("numpy", ["numpy"])
    except Exception:
        return None
    dur = max(0.4, float(dur))
    Wa, Ha = 96, 54
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + \
        "fps=%d,scale=%d:%d:flags=area,format=rgb24" % (fps, Wa, Ha)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, start), "-t", "%.2f" % dur, "-i", path,
                            "-vf", vf, "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=90)
    except Exception:
        return None
    n = Wa * Ha * 3
    k = len(r.stdout) // n
    if k < 1:
        return None
    fr = np.frombuffer(r.stdout[:k * n], dtype=np.uint8).reshape(k, Ha, Wa, 3).astype(np.float32) / 255.0
    R, G, B = fr[..., 0], fr[..., 1], fr[..., 2]
    chans = [0.299 * R + 0.587 * G + 0.114 * B, R - G, (R + G) / 2 - B]
    sal = np.zeros((k, Ha, Wa), np.float32)
    for c in chans:
        F = np.fft.fft2(c)
        A = np.log(np.abs(F) + 1e-6)
        res = A - _blur(np, A, 1)
        sm = np.abs(np.fft.ifft2(np.exp(res + 1j * np.angle(F)))) ** 2
        sal += sm / (sm.reshape(k, -1).max(axis=1)[:, None, None] + 1e-9)
    sal = _blur(np, sal, 3)
    sal[:, :2, :] = 0; sal[:, -2:, :] = 0; sal[:, :, :2] = 0; sal[:, :, -2:] = 0     # Ränder (Bildfehler, Balken)
    Y = chans[0]
    mot = np.zeros_like(sal)
    if k > 1:
        d = np.abs(np.diff(Y, axis=0))
        d = _blur(np, d, 2)
        d = np.maximum(0, d - np.median(d.reshape(k - 1, -1), axis=1)[:, None, None] * 1.5)   # Schwenk/Rauschen raus
        mot[1:] = d; mot[0] = d[0]
    # Haut (YCbCr-Bereich nach Chai & Ngan 1999): Menschen sind fast immer das Motiv, Schrift/Kanten nicht
    Yc = chans[0]
    Cb = 0.5 - 0.168736 * R - 0.331264 * G + 0.5 * B
    Cr = 0.5 + 0.5 * R - 0.418688 * G - 0.081312 * B
    skin = ((Cb > 77 / 255.0) & (Cb < 127 / 255.0) & (Cr > 137 / 255.0) & (Cr < 173 / 255.0) & (Yc > 0.12) & (Yc < 0.95)).astype(np.float32)
    skin = _blur(np, skin, 2)
    skin_frac = skin.reshape(k, -1).mean(axis=1)
    yy, xx = np.mgrid[0:Ha, 0:Wa]
    cx, cy = (xx + 0.5) / Wa, (yy + 0.5) / Ha
    bias = np.exp(-((cx - 0.5) ** 2) / (2 * 0.32 ** 2) - ((cy - 0.48) ** 2) / (2 * 0.34 ** 2))   # leichte Mitte-Vorliebe
    out = []
    for i in range(k):
        s_ = sal[i] / (sal[i].max() + 1e-9)
        m_ = mot[i] / (mot[i].max() + 1e-9) if mot[i].max() > 0.012 else 0 * mot[i]
        sk = skin[i] / (skin[i].max() + 1e-9) if 0.003 < skin_frac[i] < 0.45 else 0 * skin[i]   # zu viel = Wüste/Holz
        M = (0.6 * s_ + 0.55 * m_ + 0.7 * sk) * bias
        th = np.percentile(M, 92)
        w = np.maximum(0, M - th)
        sw = float(w.sum())
        if sw <= 1e-9:
            out.append([i / float(fps), 0.5, 0.5, 0.0])
            continue
        x, y = float((w * cx).sum() / sw), float((w * cy).sum() / sw)
        spread = float(np.sqrt((w * ((cx - x) ** 2 + (cy - y) ** 2)).sum() / sw))
        out.append([i / float(fps), x, y, max(0.0, min(1.0, 1.0 - spread / 0.22))])
    # Glätten wie ein Kameramann: Median gegen Ausreißer, dann vor- und rückwärts nachziehen (kein Wackeln, kein Vorlauf)
    for j in (1, 2):
        v = [o[j] for o in out]
        med = [sorted(v[max(0, i - 2):i + 3])[len(v[max(0, i - 2):i + 3]) // 2] for i in range(len(v))]
        a_ = 0.45
        for _ in range(2):
            for i in range(1, len(med)):
                med[i] = med[i - 1] + a_ * (med[i] - med[i - 1])
            med.reverse()
        for i, o in enumerate(out):
            o[j] = round(med[i], 4)
    conf = sum(o[3] for o in out) / len(out)
    return {"pts": [[round(o[0], 2), o[1], o[2]] for o in out], "conf": round(conf, 3)}


def motion_profile(path, start, dur, crop=None, fps=10):
    """Bewegungsrichtung am Anfang und am Ende einer Einstellung (v2.3, für Match-Cuts):
    Graubild 64×36, je zwei Bilder im Abstand 0,1 s werden gegeneinander verschoben (±4 px waagrecht, ±3 senkrecht)
    – die Verschiebung mit dem kleinsten Unterschied ist die Hauptbewegung (Kameraschwenk oder großes Motiv).
    Ergebnis in Bildbreiten pro Sekunde: + = Bild läuft nach rechts / unten."""
    try:
        np = lazy_import("numpy", ["numpy"])
    except Exception:
        return None
    dur = max(0.4, float(dur))
    W_, H_ = 64, 36
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + \
        "fps=%d,scale=%d:%d:flags=area,format=gray" % (fps, W_, H_)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, start), "-t", "%.2f" % dur, "-i", path,
                            "-vf", vf, "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
    except Exception:
        return None
    n = W_ * H_
    k = len(r.stdout) // n
    if k < 3:
        return None
    fr = np.frombuffer(r.stdout[:k * n], dtype=np.uint8).reshape(k, H_, W_).astype(np.float32)
    m, my_, gap = 6, 3, 3                                # Bilder 0,3 s auseinander → auch langsame Schwenks messbar

    def shift(a, b):
        core = a[my_:H_ - my_, m:W_ - m]
        if core.std() < 4:                              # leere Fläche: keine verlässliche Richtung
            return None
        err = {}
        for dy in range(-my_, my_ + 1):
            for dx in range(-m, m + 1):
                err[(dx, dy)] = float(np.abs(core - b[my_ + dy:H_ - my_ + dy, m + dx:W_ - m + dx]).mean())
        (bx, by), best = min(err.items(), key=lambda kv: kv[1])
        if best > 28:                                   # Schnitt im Clip oder Chaos
            return None

        def sub(e0, em, ep):                            # Parabel durch die drei Fehler → Bruchteil eines Pixels
            den = em - 2 * e0 + ep
            return 0.0 if den <= 1e-6 else max(-0.5, min(0.5, (em - ep) / (2 * den)))
        fx = sub(best, err.get((bx - 1, by), best), err.get((bx + 1, by), best)) if abs(bx) < m else 0.0
        fy = sub(best, err.get((bx, by - 1), best), err.get((bx, by + 1), best)) if abs(by) < my_ else 0.0
        return (bx + fx, by + fy)

    def mean_vec(pairs):
        v = [shift(fr[i], fr[i + gap]) for i in pairs if i + gap < k]
        v = [x for x in v if x]
        if not v or len(v) < len(pairs) // 2:
            return (0.0, 0.0)
        vx = sorted(x for x, _ in v)[len(v) // 2]
        vy = sorted(y for _, y in v)[len(v) // 2]
        return (round(vx * fps / gap / float(W_), 3), round(vy * fps / gap / float(H_), 3))
    if k < gap + 2:
        return None
    w = min(4, k - gap - 1)
    return {"a": mean_vec(range(0, w)), "e": mean_vec(range(k - gap - w, k - gap))}


def match_order(picks, rnd, lock=()):
    """Match-Cuts (v2.3): Läuft die Bewegung am Ende einer Einstellung nach rechts, soll die nächste auch nach
    rechts laufen (oder ruhig sein) – nicht gegenläufig, das stört das Auge (Bewegungs-Kontinuität, „match on action“).
    Tauscht dafür nur Einstellungen gleicher Länge (±4 %), damit Schnitte auf dem Beat bleiben; Hook/Anfang (lock)
    bleiben stehen, nie zwei Einstellungen aus demselben Clip direkt nacheinander. Gibt die Zahl der Tausche zurück."""
    n = len(picks)

    def mv(i, side):
        m_ = picks[i].get("mot") or {}
        return m_.get(side) or (0.0, 0.0)

    def pair(i, j):                                     # Ende von i → Anfang von j
        (ax, ay), (bx, by) = mv(i, "e"), mv(j, "a")
        if abs(ax) < 0.04 or abs(bx) < 0.04:
            return 0.0
        sc = 1.0 if ax * bx > 0 else -1.0
        return sc * min(abs(ax), abs(bx)) ** 0.5 + 0.3 * (1 if ay * by > 0 else -1 if ay * by < 0 else 0) * min(abs(ay), abs(by)) ** 0.5

    def same_src(i, j):
        return picks[i]["c"].get("id") == picks[j]["c"].get("id")

    def local(i):
        return (pair(i - 1, i) if i > 0 else 0.0) + (pair(i, i + 1) if i + 1 < n else 0.0)

    def backs(paths):                                   # v2.7: Rücksprünge in der Zeit innerhalb eines Clips
        out = 0
        for pa in paths:
            st = [p["start"] for p in picks if p["path"] == pa]
            out += sum(y < x - 0.1 for x, y in zip(st, st[1:]))
        return out

    def swap(a, b):                                     # Inhalt tauschen, Länge (= Beat-Raster) bleibt am Platz
        La, Lb = picks[a]["L"], picks[b]["L"]
        pa, pb = picks[a], picks[b]
        picks[a] = dict(pb, L=La, need=round(La * pb["speed"], 3))
        picks[b] = dict(pa, L=Lb, need=round(Lb * pa["speed"], 3))
    swaps = 0
    for _ in range(3):
        changed = False
        idx = [i for i in range(n) if i not in lock]
        rnd.shuffle(idx)
        for a in idx:
            for b in idx:
                if b <= a or abs(picks[a]["L"] - picks[b]["L"]) > 0.04 * max(picks[a]["L"], picks[b]["L"]):
                    continue
                if picks[a]["path"] == picks[b]["path"]:
                    continue                            # würde die Zeit im Clip rückwärts laufen lassen
                before = local(a) + local(b) - (pair(a, b) if b == a + 1 else 0)
                pths = (picks[a]["path"], picks[b]["path"])
                bk = backs(pths)
                swap(a, b)
                after = local(a) + local(b) - (pair(a, b) if b == a + 1 else 0)
                bad = any(same_src(x, x + 1) for x in (a - 1, a, b - 1, b) if 0 <= x < n - 1) or backs(pths) > bk
                if after > before + 0.15 and not bad:
                    swaps += 1
                    changed = True
                else:
                    swap(a, b)
        if not changed:
            break
    return swaps


def match_grades(picks, strength=0.6):
    """Farbabgleich (v2.3): Stockclips kommen aus zig Kameras – einer zu blau, einer zu dunkel, einer flau.
    Jede Einstellung wird ein Stück (nicht ganz – sonst wirkt alles gleich grau) zum gemeinsamen Mittel gezogen:
    Weißabgleich über Kanal-Verstärkung, Helligkeit + Kontrast über eq. Danach legt der Look alles in einen Guss.
    Schwarzweiß-Material wird nicht eingefärbt, nur in Helligkeit/Kontrast angepasst."""
    st = [p.get("cstat") for p in picks]
    ok = [(x, p["L"]) for x, p in zip(st, picks) if x]
    if len(ok) < 2:
        return [None] * len(picks), 0

    def wmed(key, rows):
        rows = sorted(rows, key=lambda q: q[0][key])
        half, acc = sum(w for _, w in rows) / 2.0, 0.0
        for x, w in rows:
            acc += w
            if acc >= half:
                return x[key]
        return rows[-1][0][key]
    col = [(x, w) for x, w in ok if x["sat"] > 0.05] or ok
    T = {k: wmed(k, col) for k in ("r", "g", "b")}
    T["y"], T["sy"] = wmed("y", ok), wmed("sy", ok)
    ty = max(0.02, 0.299 * T["r"] + 0.587 * T["g"] + 0.114 * T["b"])
    out, n = [], 0
    for x in st:
        if not x:
            out.append(None)
            continue
        f = []
        if x["sat"] > 0.05:
            py = max(0.02, 0.299 * x["r"] + 0.587 * x["g"] + 0.114 * x["b"])
            g = [min(1.1, max(0.9, ((T[k] / ty) / max(0.02, x[k] / py)) ** strength)) for k in ("r", "g", "b")]
            norm = 0.299 * g[0] + 0.587 * g[1] + 0.114 * g[2]       # Helligkeit macht eq, nicht der Weißabgleich
            g = [v / norm for v in g]
            if max(abs(v - 1) for v in g) > 0.015:
                f.append("colorchannelmixer=rr=%.3f:gg=%.3f:bb=%.3f" % tuple(g))
        c = min(1.2, max(0.85, (T["sy"] / max(0.03, x["sy"])) ** (strength * 0.8)))
        b = min(0.1, max(-0.1, strength * (T["y"] - ((x["y"] - 0.5) * c + 0.5))))
        if abs(c - 1) > 0.02 or abs(b) > 0.012:
            f.append("eq=contrast=%.3f:brightness=%.3f" % (c, b))
        out.append(",".join(f) or None)
        n += bool(f)
    return out, n


def look_chain(look, W, H, rnd, chaos, seglen=1.0):
    if look == "mix":
        look = rnd.choice(MIX_LOOKS)
    lowres = lambda d: "scale=%d:%d,scale=%d:%d" % (even(W / d), even(H / d), W, H)
    L = {
        "clean": ["eq=saturation=1.08:contrast=1.03"],
        "roh": [lowres(2.6), "gblur=sigma=0.6", "rgbashift=rh=-2:bh=2",
                "eq=saturation=1.22:contrast=1.06:brightness=0.01", "noise=alls=12:allf=t+u", "vignette=PI/4.5"],
        "vhs": [lowres(4), "gblur=sigma=1.1", "rgbashift=rh=-4:bh=4:rv=1",
                "eq=saturation=1.45:contrast=1.08:brightness=0.03:gamma=1.05", "noise=alls=18:allf=t+u", "vignette=PI/4.5"],
        "dream": [lowres(2.5), "split[a][b];[b]gblur=sigma=14[g];[a][g]blend=all_mode=screen:all_opacity=0.55",
                  "eq=saturation=1.3:brightness=0.02", "noise=alls=12:allf=t+u", "vignette=PI/5"],
        "film": ["eq=contrast=0.92:saturation=0.8:brightness=0.03",
                 "colorbalance=rs=0.06:gs=0.02:bs=-0.06:rh=0.04:bh=-0.04", "noise=alls=20:allf=t+u", "vignette=PI/4"],
        "dusk": [lowres(2), "gblur=sigma=0.7",
                 "curves=all='0/0.07 0.5/0.47 1/0.93'",
                 "colorbalance=rs=0.05:gs=-0.02:bs=0.16:rm=0.03:bm=0.09:rh=-0.02:bh=0.05",
                 "eq=saturation=0.85:contrast=1.04:brightness=-0.03", "noise=alls=9:allf=t+u", "vignette=PI/4"],
        # Organisch (v2.9, Nutzer: „zu unbearbeitet, ich check nicht, was da anders ist“): jetzt Super-8-Heimfilm –
        # warm, Schwarz milchig angehoben, Lichter weich, sichtbares Korn, kräftige Vignette, leichtes Helligkeits-Pumpen.
        "organic": [lowres(2.2), "gblur=sigma=0.6",
                    "curves=all='0/0.07 0.25/0.24 0.5/0.53 0.8/0.84 1/0.93'",
                    "colorbalance=rs=0.08:gs=0.02:bs=-0.09:rm=0.05:bm=-0.05:rh=0.05:gh=0.02:bh=-0.08",
                    "eq=saturation=0.92:contrast=1.04:brightness='0.012*sin(2*PI*t*5.3)+0.008*sin(2*PI*t*11.7)':eval=frame",
                    halation(W, H, 0.3, (0.8, 0.55), rgb=True), "noise=alls=22:allf=t+u", "vignette=PI/3.4"],
        "night": ["eq=saturation=0.75:contrast=1.15:brightness=-0.04",
                  "colorbalance=rs=0.08:bs=0.18:rm=0.05:bm=0.12", "noise=alls=10:allf=t", "vignette=PI/4"],
        # v2.4 „wenige, aber krass verschiedene“: vier Looks, die man auf den ersten Blick auseinanderhält
        # Neon Noir: Schwarz abgesoffen, Schatten türkis, Lichter magenta und glühend
        "neonnoir": ["curves=all='0/0 0.18/0.03 0.5/0.45 0.85/0.93 1/1'",
                     "colorbalance=rs=-0.18:gs=0.04:bs=0.16:rm=-0.04:bm=0.06:rh=0.14:gh=-0.1:bh=0.1",
                     "eq=saturation=1.45:contrast=1.08", halation(W, H, 0.45, (0.25, 0.85)), "noise=alls=8:allf=t", "vignette=PI/3.6"],
        # Schwarzweiß hart: tiefes Schwarz, helle Lichter, grobes Korn
        # v2.17: Schein jetzt in RGB – vorher landete er in den Farbebenen und das „Schwarzweiß“ war lila (G ≈ 17 unter R/B)
        "sw": ["hue=s=0", "curves=all='0/0 0.12/0.02 0.5/0.5 0.88/0.98 1/1'", "eq=contrast=1.22",
               halation(W, H, 0.2, rgb=True), "noise=alls=22:allf=t", "vignette=PI/4"],
        # Infrarot (wie Aerochrome-Film): Grün wird pink-rot, Himmel bleibt blau, Haut gelblich
        "infrarot": ["colorchannelmixer=rr=0.6:rg=0.55:rb=0:gr=0.75:gg=0.15:gb=0.1:br=0:bg=0.15:bb=0.85",
                     "eq=saturation=1.6:contrast=1.12", halation(W, H, 0.22, (0.55, 0.8)), "noise=alls=10:allf=t", "vignette=PI/4.5"],
        # Digicam 2003: kleine Auflösung, überbelichtet, kühl, überschärft, Farbrauschen
        "y2k": [lowres(3), "eq=brightness=0.1:gamma=1.3:saturation=1.4:contrast=1.05",
                "colorbalance=rs=-0.1:gs=0.02:bs=0.14:rm=-0.06:gm=0.04:bm=0.1:rh=-0.04:bh=0.06",
                "curves=all='0/0.05 0.6/0.8 0.85/1 1/1'",
                "unsharp=5:5:2.2:5:5:0.0", "noise=c0s=5:c1s=18:c2s=18:allf=t"],
    }.get(look)
    if L is None:                                           # Film-LUT-Looks (v2.3)
        lut = film_lut(look if look in FILM_LUTS else "kino")
        L = ["lut3d=file=%s:interp=tetrahedral" % ff_quote(lut)] if lut else ["eq=contrast=1.08:saturation=0.95"]
        L += {"kino": [halation(W, H, 0.16), "noise=alls=8:allf=t", "vignette=PI/5"],
              "portrait": ["gblur=sigma=0.45", halation(W, H, 0.12), "noise=alls=9:allf=t", "vignette=PI/5.5"],
              "kunstlicht": [halation(W, H, 0.34, (0.38, 0.22)), "noise=alls=11:allf=t", "vignette=PI/4.6"],
              "bleich": ["noise=alls=13:allf=t", "vignette=PI/4.3"]}.get(look, [])
    extra = []
    rate = 0.7 if chaos in (True, "on") else (0.45 if seglen <= 2.0 else 0.0) if chaos == "light" else 0
    if rate and rnd.random() < rate:
        fx = {
            "farbe": "hue=h=t*%d" % rnd.choice([120, 240, 360]),            # Farben laufen durch
            "sw": "hue=s=0,eq=contrast=1.35",                                  # hartes Schwarzweiß
            "rgb": "rgbashift=rh=-16:bh=16:gv=6",                              # starker Farbversatz
            "spiegel": "crop=%d:%d:0:0,split[ma][mb];[mb]hflip[mc];[ma][mc]hstack" % (even(W / 2), H),
            "invert": "negate",
            "blitz": "eq=brightness=0.55:enable='lt(t,0.07)'",                 # Blitz am Schnitt
            "flip": "hflip",
        }
        keys = rnd.sample(list(fx), rnd.choice([1, 1, 2]))
        extra += [fx[k] for k in keys]
    return L + extra


def ramp_need(L, speed, ramp):
    """Wie viele Sekunden Quellmaterial eine Einstellung mit Tempo-Rampe verbraucht."""
    if not ramp:
        return L * speed
    _, R, s1 = ramp
    return speed * (L - R) + (speed + s1) / 2.0 * R


def ramp_filters(L, speed, ramp):
    """Tempo-Rampe (v2.3): Tempo ändert sich weich (linear über die Zeit des Videos), statt zu springen.
    „up“ = die letzten R Sekunden beschleunigen von speed auf s1 – zieht in den Drop hinein;
    „down“ = die ersten R Sekunden kommen schnell an und bremsen auf speed ab. setpts bildet die Quellzeit T
    auf die Videozeit ab (Umkehrung der quadratischen Kurve); im schnellen Teil werden 3 Bilder gemischt
    (Bewegungsunschärfe wie bei einer echten Kamera), sonst ruckelt es."""
    kind, R, s1 = ramp
    s0, T = speed, "(PTS-STARTPTS)*TB"
    if kind == "up":
        A = max(0.0, L - R)
        k = (s1 - s0) / R
        ex = "if(lt(%s\\,%.4f)\\,%s/%.4f\\,%.4f+(sqrt(%.5f+%.5f*(%s-%.4f))-%.4f)/%.5f)" % (
            T, s0 * A, T, s0, A, s0 * s0, 2 * k, T, s0 * A, s0, k)
        en = "gte(t\\,%.3f)" % (A + R * 0.25)
    else:
        a = (s1 - s0) / (2.0 * R)
        inR = (s1 + s0) / 2.0 * R
        ex = "if(lt(%s\\,%.4f)\\,(%.4f-sqrt(max(0\\,%.5f-%.5f*%s)))/%.5f\\,%.4f+(%s-%.4f)/%.4f)" % (
            T, inR, s1, s1 * s1, 4 * a, T, 2 * a, R, T, inR, s0)
        en = "lt(t\\,%.3f)" % (R * 0.75)
    return ["setpts='(%s)/TB'" % ex,
            "split[ra][rb];[rb]tmix=frames=3[rt];[ra][rt]overlay=enable='%s'" % en]


def subj_expr(subj, L, speed, reverse, axis=1):
    """Motiv-Lage (aus subject_track) als ffmpeg-Ausdruck über die Zeit t der Einstellung → Anteil 0…1 (stückweise linear).
    Unsichere Motive werden zur Mitte gezogen."""
    if not subj or not subj.get("pts"):
        return None
    conf = float(subj.get("conf") or 0)
    if conf < 0.1:
        return None
    w = min(1.0, conf / 0.3) * (1.0 if axis == 1 else 0.5)
    lo, hi = (0.18, 0.82) if axis == 1 else (0.3, 0.7)
    pts = [(float(q[0]), min(hi, max(lo, 0.5 + (float(q[axis]) - 0.5) * w))) for q in subj["pts"]]
    step = max(1, int(len(pts) / 12.0 + 0.999))
    pts = pts[::step] + ([pts[-1]] if (len(pts) - 1) % step else [])
    span = L * speed
    T = "(%.4f-t*%.4f)" % (span, speed) if reverse else "(t*%.4f)" % speed
    if len(pts) == 1:
        return "%.4f" % pts[0][1]
    e = "%.4f" % pts[-1][1]
    for (t0, v0), (t1, v1) in reversed(list(zip(pts, pts[1:]))):
        e = "if(lt(%s\\,%.3f)\\,%.4f+(%.4f)*(%s-%.3f)/%.3f\\,%s)" % (T, t1, v0, v1 - v0, T, t0, max(0.01, t1 - t0), e)
    return "if(lt(%s\\,%.3f)\\,%.4f\\,%s)" % (T, pts[0][0], pts[0][1], e)


def zoom_mid(W, H, z, dx="0", dy="0"):
    """v2.35: Zoom um die Mitte eines W×H-Bilds. Vorher hinter scale(eval=frame) ein crop mit x='(iw-ow)/2' – crop kennt aber nur
    die Größe vom Start (iw ändert sich pro Bild nicht mit), also zoomte alles aus der Ecke oben links und das Bild rutschte schräg weg
    (Hook-Push-in, Zoom-Durchflug, Fokus, Zoom-Punch). Jetzt rechnet crop die Größe pro Bild selbst aus demselben Ausdruck."""
    sw, sh = "2*trunc(%d*(%s)/2)" % (W, z), "2*trunc(%d*(%s)/2)" % (H, z)
    return ["scale=w='%s':h='%s':eval=frame:flags=bicubic" % (sw, sh),
            "crop=%d:%d:x='max(0\\,min(%s-%d\\,(%s-%d)/2+%s))':y='max(0\\,min(%s-%d\\,(%s-%d)/2+%s))'"
            % (W, H, sw, W, sw, W, dx, sh, H, sh, H, dy)]


def seg_filter(W, H, L, speed, look, chaos, rnd, reverse, crop=None, hook=False, edge=None, grade=None, ramp=None, pan=0, subj=None, tight=False):
    """Pro Einstellung: Ausschnitt, Tempo, Kamerabewegung, Look.
    v1.8: „organische“ Kamera statt starrem Ken-Burns – langsamer, weich beschleunigter Schwenk (höchstens ~3 %
    der Bildbreite pro Sekunde) plus ganz leichtes Atmen wie aus der Hand. Die Hook-Einstellung am Anfang
    bekommt stattdessen einen langsamen Push-in (zieht hinein, ohne zu hetzen)."""
    p = []
    if reverse:
        p.append("reverse")
    if crop:
        p.append(crop)
    if ramp:
        p += ramp_filters(L, speed, ramp)
    elif abs(speed - 1) > 0.01:
        p.append("setpts=PTS/%.3f" % speed)
    z = rnd.uniform(1.07, 1.13) * (PUNCH_ZOOM if tight and subj is not None else 1.0)   # v2.15 Ranschnitt: enger
    p.append("scale=%d:%d:force_original_aspect_ratio=increase" % (even(W * z), even(H * z)))
    SX, SY = subj_expr(subj, L, speed, reverse, 1), subj_expr(subj, L, speed, reverse, 2)
    if subj is not None:
        # v2.15: Ausschnitt sitzt auf dem Motiv und folgt ihm (statt Zufallsstelle + Zufallsschwenk). Ohne klares Motiv: Mitte.
        cxe = "iw*(%s)-ow/2" % (SX or "0.5")
        cye = "ih*(%s)-oh/2" % (SY or "0.5")
        aw_, ah_ = W * 0.0022, H * 0.0022
        f1_, f2_, q1, q2 = rnd.uniform(1.1, 2.0), rnd.uniform(2.6, 3.8), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
        wob_ = lambda a, ph: "%.2f*(sin(t*%.2f+%.2f)+0.45*sin(t*%.2f+%.2f))" % (a, f1_, ph, f2_, ph * 1.7)
        cam = (hook if isinstance(hook, str) else "push") if hook else rnd.choice(["push", "hold", "hold"])
        zpost = None
        if tight:
            cam = "hold"                                               # nah: ruhig auf dem Motiv bleiben
        E_ = "(1-cos(PI*min(t/%.3f\\,1)))/2" % max(0.3, L)
        if cam in ("push", "pull"):
            k = rnd.uniform(0.06, 0.09) if hook else rnd.uniform(0.03, 0.05)
            Z = E_ if cam == "push" else "(1-%s)" % E_
            zpost = "1+%.3f*%s" % (k, Z)                               # v2.35: nach dem Ausschnitt, um dessen Mitte (= Motiv)
        elif cam == "drift":                                           # vom Rand her aufs Motiv gleiten
            sd = rnd.choice([-1, 1])
            cxe = "iw*(%s)-ow/2+(iw-ow)*%.3f*(1-%s)" % (SX or "0.5", 0.25 * sd, E_)
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,%s+%s))':y='max(0\\,min(ih-oh\\,%s+%s))'"
                 % (W, H, cxe, wob_(aw_ * (1.3 if cam == "still" else 1), q1), cye, wob_(ah_ * (1.3 if cam == "still" else 1), q2)))
        if zpost:
            p += zoom_mid(W, H, zpost)
        if grade:
            p.append(grade)
        p += edge_filters(W, H, L, edge)
        p += look_chain(look, W, H, rnd, chaos, L)
        p.append("fps=30,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=3")
        return ",".join(p)
    E = "(1-cos(PI*min(t/%.3f\\,1)))/2" % max(0.3, L)          # weich an- und auslaufen
    aw, ah = W * 0.0022, H * 0.0022
    f1, f2, ph1, ph2 = rnd.uniform(1.1, 2.0), rnd.uniform(2.6, 3.8), rnd.uniform(0, 6.3), rnd.uniform(0, 6.3)
    wob = lambda a, ph: "%.2f*(sin(t*%.2f+%.2f)+0.45*sin(t*%.2f+%.2f))" % (a, f1, ph, f2, ph * 1.7)
    cam = (hook if isinstance(hook, str) else "push") if hook else None
    if cam in ("push", "pull"):
        k = rnd.uniform(0.06, 0.09)
        Z = E if cam == "push" else "(1-%s)" % E                     # rein- bzw. rausziehen
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,(iw-ow)/2+%s))':y='max(0\\,min(ih-oh\\,(ih-oh)/2+%s))'"
                 % (W, H, wob(aw, ph1), wob(ah, ph2)))
        p += zoom_mid(W, H, "1+%.3f*%s" % (k, Z))
    elif cam == "still":                                               # ruhig aus der Hand, nur Atmen
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,(iw-ow)/2+%s))':y='max(0\\,min(ih-oh\\,(ih-oh)/2+%s))'"
                 % (W, H, wob(aw * 1.3, ph1), wob(ah * 1.3, ph2)))
    elif cam == "drift":                                               # langsam seitlich gleiten, über die ganze Breite
        sd = rnd.choice([-1, 1])
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,(iw-ow)*(%.3f+(%.3f)*%s)+%s))':y='max(0\\,min(ih-oh\\,(ih-oh)/2+%s))'"
                 % (W, H, 0.5 - 0.42 * sd, 0.84 * sd, E, wob(aw, ph1), wob(ah, ph2)))
    else:
        d = min(0.4, 0.03 * max(L, 0.3) / (z - 1))                       # Schwenk-Weg relativ zum Spielraum
        x0, y0 = rnd.uniform(0.2, 0.8), rnd.uniform(0.25, 0.75)
        sd = rnd.choice([-1, 1])
        dx, dy = d * (pan or sd) * rnd.uniform(0.5, 1), d * rnd.uniform(-0.5, 0.5)   # pan: Richtung vom Match-Cut
        x0, y0 = min(max(x0, max(0, -dx)), min(1, 1 - dx)), min(max(y0, max(0, -dy)), min(1, 1 - dy))
        p.append("crop=%d:%d:x='max(0\\,min(iw-ow\\,(iw-ow)*(%.3f+(%.3f)*%s)+%s))':y='max(0\\,min(ih-oh\\,(ih-oh)*(%.3f+(%.3f)*%s)+%s))'"
                 % (W, H, x0, dx, E, wob(aw, ph1), y0, dy, E, wob(ah, ph2)))
    if grade:
        p.append(grade)                                               # Farbabgleich vor Übergang + Look
    p += edge_filters(W, H, L, edge)
    p += look_chain(look, W, H, rnd, chaos, L)
    p.append("fps=30,format=yuv420p,setsar=1,tpad=stop_mode=clone:stop_duration=3")
    return ",".join(p)


# Übergänge v2.0: keine Überblendung zweier Bilder mehr (das wirkt wie Diashow/PowerPoint), sondern eine
# KAMERABEWEGUNG, die über einen harten Schnitt hinwegläuft – so wie Cutter „unsichtbare Übergänge“ bauen:
# die alte Einstellung reißt weg / zoomt hinein / verschwimmt, Schnitt, die neue kommt aus derselben Bewegung an.
# Alles läuft innerhalb der Einstellung (scale/crop/eq mit Zeitausdruck, Unschärfe stufenweise) – schnell, kein xfade.
EDGE_KINDS = {"whip": "Reißschwenk", "zoom": "Zoom-Durchflug", "focus": "Unschärfe-Schnitt", "flash": "Blitz-Schnitt",
              "glitch": "Glitch-Schnitt", "punch": "Punch-in"}


def edge_filters(W, H, L, edge):
    """Filter für Ein- und Ausgang einer Einstellung. edge = {"in": (art, dauer, richtung), "out": (…)}."""
    if not edge:
        return []
    f, Z, DX, DY, B = [], [], [], [], []
    blur = []                                          # (start, ende, sigmaX, sigmaY)

    def stages(a, b, peak, axis, rising):
        n = 4
        for k in range(n):
            s0, s1 = a + (b - a) * k / n, a + (b - a) * (k + 1) / n
            lvl = peak * ((k + 1) / float(n) if rising else (n - k) / float(n)) ** 1.6
            blur.append((s0, s1, lvl if axis in ("x", "xy") else 0.01, lvl if axis in ("y", "xy") else 0.01))
    for side in ("out", "in"):
        e = edge.get(side)
        if not e:
            continue
        kind, d, dr = e
        d = max(1 / 30.0, min(d, L * 0.45))
        if side == "out":
            a, b = L - d, L
            u = "clip((t-%.4f)/%.4f\\,0\\,1)" % (a, d)        # 0 → 1 bis zum Schnitt
        else:
            a, b = 0.0, d
            u = "(1-clip(t/%.4f\\,0\\,1))" % d               # 1 → 0 nach dem Schnitt
        if kind == "whip":
            Z.append("0.24*%s" % u)
            sg = (-1 if dr in ("l", "u") else 1) * (1 if side == "out" else -1)   # raus und rein in dieselbe Richtung
            (DX if dr in ("l", "r") else DY).append("%d*0.11*pow(%s\\,1.7)" % (sg, u))
            stages(a, b, 46 if dr in ("l", "r") else 40, "x" if dr in ("l", "r") else "y", side == "out")
        elif kind == "zoom":
            Z.append("%s*pow(%s\\,2)" % ("0.65" if side == "out" else "0.45", u))
            stages(a, b, 9, "xy", side == "out")
        elif kind == "focus":
            Z.append("0.05*%s" % u)
            stages(a, b, 26, "xy", side == "out")
            B.append("0.06*%s" % u)
        elif kind == "flash":
            B.append("%s*pow(%s\\,%s)" % ("0.75" if side == "out" else "0.55", u, "1.5" if side == "out" else "2.5"))
        elif kind == "punch":
            Z.append("0.16*pow(%s\\,2.2)" % u)
        elif kind == "glitch":
            for k in range(3):
                s0 = a + d * k / 3.0
                f.append("rgbashift=rh=%d:bh=%d:rv=%d:enable='between(t\\,%.4f\\,%.4f)'"
                         % (-(8 + 6 * k), 8 + 6 * k, 3 * k, s0, s0 + d / 3.0))
            DX.append("%s*%d*(mod(floor(t*60)\\,2)*2-1)*%s" % ("1", int(W * 0.012), u))
    if Z or DX or DY:
        zs = "(1+%s)" % "+".join(Z) if Z else "1"
        dx = "+".join("(%s)*iw" % x for x in DX) or "0"
        dy = "+".join("(%s)*ih" % x for x in DY) or "0"
        f += zoom_mid(W, H, zs, dx.replace("iw", str(W)), dy.replace("ih", str(H)))
    for s0, s1, sx, sy in blur:
        f.append("gblur=sigma=%.2f:sigmaV=%.2f:steps=2:enable='between(t\\,%.4f\\,%.4f)'" % (sx, sy, s0, s1))
    if B:
        f.append("eq=brightness='%s':eval=frame" % "+".join(B))
    return f


def find_shot_cuts(motion, fps=4):
    """Harte Schnitte im Quellclip: ein einzelner Sprung der Bildänderung, deutlich über der
    Bewegung davor und danach (adaptiver Schwellwert wie bei Szenenerkennern). Getestet an
    dunklem Unterwasser-Material, wo Standard-Szenenerkenner die Schnitte übersehen."""
    out = []
    for i in range(1, len(motion)):
        nb = sorted(motion[max(1, i - 6):i] + motion[i + 1:i + 7])
        med = nb[len(nb) // 2] if nb else 0.0
        if motion[i] >= 14 and motion[i] >= 2.6 * med + 5 and motion[i] == max(motion[max(1, i - 1):i + 2]):
            out.append(round((i - 0.5) / fps, 2))
    return out


def crosses_cut(s, start, length, edge=0.15):
    """Liegt ein harter Schnitt des Quellclips mitten im geplanten Stück?"""
    return any(start + edge < c < start + length - edge for c in s.get("cuts") or ())


def measure_activity(path, crop=None, fps=4, cuts_out=None):
    """Wie viel passiert wann im Clip? Pro 1/4 Sekunde: Bewegung (Bildänderung) + etwas Bilddetail.
    Damit landen Schnitte nicht auf Stellen, wo 2–3 Sekunden nur eine leere Fläche steht.
    Nebenbei werden harte Schnitte im Clip erkannt (in cuts_out)."""
    W, H = 48, 27
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + "scale=%d:%d,fps=%d,format=gray" % (W, H, fps)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-t", "300", "-i", path, "-vf", vf, "-an", "-f", "rawvideo", "-"],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)
        raw = r.stdout
    except Exception:
        return None
    n = W * H
    frames = [raw[i:i + n] for i in range(0, len(raw) - n + 1, n)]
    if len(frames) < 3:
        return None
    out, prev, mot = [], None, []
    for f in frames:
        m = sum(f) / n
        detail = (sum((x - m) ** 2 for x in f[::3]) / (n / 3)) ** 0.5
        motion = sum(abs(a - b) for a, b in zip(f[::2], prev[::2])) / (n / 2) if prev else 0.0
        out.append(motion * 3.0 + detail * 0.15)
        mot.append(motion)
        prev = f
    out[0] = out[1]
    if cuts_out is not None:
        cuts_out[:] = find_shot_cuts(mot, fps)
    return out


def window_activity(act, start, length, fps=4):
    if not act:
        return 1.0
    a, b = int(start * fps), max(int(start * fps) + 1, int((start + length) * fps))
    seg = act[a:b] or act[-1:]
    seg = sorted(seg)
    # schwächstes Viertel zählt stark: ein toter Moment ruiniert den ganzen Schnitt
    low = seg[:max(1, len(seg) // 4)]
    return 0.6 * sum(low) / len(low) + 0.4 * sum(seg) / len(seg)


def bar_scan(path, dur):
    """v2.35 – Bericht 15.12. 21:03 („ist das so gewollt, dass es angeschnitten ist?“, Pixabay 232 „Rocket“: 4:3-Archivfilm mit
    eingebrannten Seitenbalken). cropdetect (limit 16) hält graue/verrauschte Balken für Bild, und die Regel „beide Seiten gleich,
    oben/unten nichts“ ließ einseitige oder gemischte Balken durch → die Kamerafahrt schob den Balken ins Video.
    Eigene Messung auf 18 Bildern verteilt über den Clip (192×108 grau): eine Spalte/Zeile ist Balken, wenn sie IMMER fast so dunkel
    ist wie das Dunkelste im Bild (98. Perzentil ≤ Boden + 14) und sich über die Zeit kaum ändert. Dazu muss danach eine echte Kante
    kommen (Bild ≥ Boden + 28 in den nächsten 3 %). Weltall/Nacht: Sterne, Lichter und Bewegung → keine durchgehend gleiche Fläche."""
    W, H = 192, 108
    frames, iw, ih = [], 0, 0
    for frac in (0.08, 0.22, 0.36, 0.5, 0.64, 0.78):
        try:
            ss = max(0.0, min(dur * frac, dur - 1.6))
            r = subprocess.run([FFMPEG, "-hide_banner", "-ss", "%.2f" % ss, "-i", path, "-t", "1.5", "-vf",
                                "fps=2,scale=%d:%d:flags=area,format=gray" % (W, H), "-frames:v", "3", "-an", "-f", "rawvideo", "-"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
            m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", r.stderr.decode("utf-8", "ignore"))
            if m:
                iw, ih = int(m.group(1)), int(m.group(2))
            raw = r.stdout
            frames += [raw[i:i + W * H] for i in range(0, len(raw) - W * H + 1, W * H)]
        except Exception:
            pass
    if len(frames) < 6 or not iw:
        return None
    def pct(v, q):
        v = sorted(v)
        return v[min(len(v) - 1, int(q * len(v)))]
    rows = range(int(H * 0.2), int(H * 0.8))
    cols = range(int(W * 0.2), int(W * 0.8))
    colp = [pct([f[y * W + x] for f in frames for y in rows[::2]], 0.98) for x in range(W)]
    rowp = [pct([f[y * W + x] for f in frames for x in cols[::2]], 0.98) for y in range(H)]
    colm = [[sum(f[y * W + x] for y in rows) / len(rows) for f in frames] for x in range(W)]
    rowm = [[sum(f[y * W + x] for x in cols) / len(cols) for f in frames] for y in range(H)]
    floor = min(min(colp), min(rowp))
    def run(prof, means, idx, n):
        k = 0
        for i in idx:
            if prof[i] <= floor + 14 and max(means[i]) - min(means[i]) <= 8:
                k += 1
            else:
                break
        if k < n * 0.025 or k > n * 0.3:
            return 0
        nxt = [prof[i] for i in idx[k:k + max(2, int(n * 0.03))]]
        return k if nxt and max(nxt) >= floor + 28 else 0
    L = run(colp, colm, list(range(W)), W)
    R = run(colp, colm, list(range(W - 1, -1, -1)), W)
    T = run(rowp, rowm, list(range(H)), H)
    B = run(rowp, rowm, list(range(H - 1, -1, -1)), H)
    if not (L or R or T or B):
        return None
    pad = lambda k, n, size: 0 if not k else min(size // 2, int(round((k / n + 0.006) * size)))   # +0,6 %: weiche Kante mit weg
    x0, x1 = (pad(L, W, iw) + 1) // 2 * 2, iw - pad(R, W, iw)          # gerade Anfänge: Halbbilder/Farbebenen bleiben sauber
    y0, y1 = (pad(T, H, ih) + 1) // 2 * 2, ih - pad(B, H, ih)
    w, h = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    if w < iw * 0.5 or h < ih * 0.5:
        return None
    return "crop=%d:%d:%d:%d" % (w, h, x0, y0)


def frame_fix(path):
    """v2.35 – weitere Bildfehler, die das Framing kaputt machen (Nachricht 15.12.: „schau dir weitere Sachen an, die in die Richtung
    gehen“). Archiv-Material (DV/MPEG-2, 720×480/576) hat oft nicht-quadratische Pixel (SAR 8:9, 32:27 …): ohne Ausgleich wird alles
    gestaucht/gestreckt, weil die Kette am Ende setsar=1 setzt. Und Zeilensprung (Halbbilder) gibt bei Bewegung Kämme.
    Gibt (Pixel-Faktor, zeilensprung) aus „ffmpeg -i“ zurück."""
    try:
        r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        t = r.stderr.decode("utf-8", "ignore")
    except Exception:
        return 1.0, False
    v = re.search(r"Stream #\S+.*?Video: .*", t)
    if not v:
        return 1.0, False
    line = v.group(0)
    k = 1.0
    m = re.search(r"SAR (\d+):(\d+)", line)
    if m and int(m.group(1)) > 0 and int(m.group(2)) > 0:
        k = int(m.group(1)) / float(m.group(2))
        if abs(k - 1) < 0.02 or not 0.5 < k < 2.5:
            k = 1.0
    inter = bool(re.search(r"\b(top first|bottom first|top coded first|bottom coded first)\b", line))
    return k, inter


def fix_chain(path, crop):
    """Zuschnitt + Zeilensprung + Pixel-Ausgleich als eine Kette, die immer mit crop= beginnt (Messungen erwarten das)."""
    k, inter = frame_fix(path)
    if k == 1.0 and not inter:
        return crop, []
    c, said = crop or "crop=iw:ih:0:0", []
    if inter:
        c += ",bwdif=mode=send_frame:deint=interlaced" if ff_has("filters", "bwdif") else ",yadif=mode=send_frame:deint=interlaced"
        said.append("Zeilensprung entfernt")
    if k != 1.0:
        c += ",scale=trunc(iw*%.4f/2)*2:ih,setsar=1" % k
        said.append("Pixel entzerrt (×%.2f)" % k)
    return c, said


def detect_crop(path, dur):
    try:
        c = bar_scan(path, dur)
        if c:
            return c
    except Exception:
        pass
    return detect_crop_old(path, dur)


def detect_crop_old(path, dur):
    """Findet nur echte eingebaute Balken: an 3 Stellen gemessen, auf beiden Seiten gleich breit
    und mindestens 4 % groß. Dunkle Bildinhalte (Weltall, Nacht) werden so nicht angeschnitten."""
    boxes, iw, ih = [], 0, 0
    for frac in (0.2, 0.5, 0.8):
        try:
            ss = max(0.0, min(dur * frac, dur - 2))
            r = subprocess.run([FFMPEG, "-hide_banner", "-ss", "%.2f" % ss, "-i", path, "-t", "1.5",
                                "-vf", "cropdetect=limit=16:round=2:reset=0", "-an", "-f", "null", "-"],
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
            err = r.stderr.decode("utf-8", "ignore")
            m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", err)
            c = re.findall(r"crop=(\d+):(\d+):(\d+):(\d+)", err)
            if m and c:
                iw, ih = int(m.group(1)), int(m.group(2))
                boxes.append(tuple(map(int, c[-1])))
        except Exception:
            pass
    if len(boxes) < 2 or not iw:
        return None
    # Gesamtfläche, die irgendwann Bild zeigt: alles außerhalb ist wirklich immer schwarz
    x0 = min(b[2] for b in boxes); y0 = min(b[3] for b in boxes)
    x1 = max(b[2] + b[0] for b in boxes); y1 = max(b[3] + b[1] for b in boxes)
    left, right, top, bottom = x0, iw - x1, y0, ih - y1
    sym = lambda a, b, size: a >= size * 0.04 and b >= size * 0.04 and abs(a - b) <= size * 0.02
    pillar = sym(left, right, iw) and top <= ih * 0.01 and bottom <= ih * 0.01
    letter = sym(top, bottom, ih) and left <= iw * 0.01 and right <= iw * 0.01
    if pillar or letter:
        w, h = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
        return "crop=%d:%d:%d:%d" % (w, h, x0, y0)
    return None


def run_ff(args):
    r = subprocess.run([FFMPEG, "-y", "-hide_banner", "-loglevel", "error"] + args,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise RuntimeError(r.stderr.decode("utf-8", "ignore")[-600:])


def slug(s):
    s = re.sub(r"[^a-zA-Z0-9äöüÄÖÜß]+", "-", s).strip("-").lower()
    return s[:30] or "reel"


# ---------------------------------------------------------------- Jobs
JOBS = {}


def job_wait(t=20.0):
    """Ein abgebrochener Job räumt noch auf (laufendes ffmpeg-Stück) – kurz warten, statt „läuft schon“ zu melden."""
    end = time.time() + t
    while time.time() < end and any(j.state == "running" and j.cancel for j in JOBS.values()):
        time.sleep(0.2)


class JobCancel(Exception):
    """v2.42 – Bericht 18.12. 23:09: „mittendrin abgebrochen, was geändert, neu gerendert – trotzdem kam das alte Video“.
    Zurück aus dem Bauen bricht jetzt wirklich ab: der nächste say() des Jobs wirft das hier."""


class Job:
    def __init__(self, opts):
        self.id = uuid.uuid4().hex[:8]
        self.opts = opts
        self.log = []
        self.progress = 0.0
        self.state = "running"
        self.file = None
        self.error = None
        self.result = None
        self.credits = []
        self.files = []
        self.cancel = False

    def say(self, msg, p=None):
        if self.cancel:
            raise JobCancel()
        self.log.append(msg)
        print("  " + msg)
        logline(msg)
        if p is not None:
            self.progress = p


def run_job(job):
    o = {k: v for k, v in job.opts.items() if k not in ("selected", "captions", "lyrics")}
    if job.opts.get("captions"):
        o["captions"] = "%d Zeilen: %s" % (len(job.opts["captions"]), " / ".join(str(c.get("t")) for c in job.opts["captions"])[:300])
    selp = ["%s(%s,%.0fs,„%s“)" % (c.get("id"), src_key(c), float(c.get("dur") or 0), c.get("term", ""))
            for c in job.opts.get("selected") or []]
    logline(("=== NEU RENDERN === " if job.opts.get("_relook") else "=== NEUES VIDEO === ") + json.dumps(o, ensure_ascii=False) + (" | AUSWAHL: " + ", ".join(selp) if selp else " | AUTOMATISCH"))
    try:
        relook(job) if job.opts.get("_relook") else build(job)
        job.state = "done"
        job.progress = 100
    except JobCancel:
        job.state, job.error = "cancelled", "Abgebrochen."
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:  # noqa
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Fehler: %s" % e
    print("  " + (job.error or "Fertig: %s" % job.file))
    logline("ERGEBNIS: " + (job.error or "Fertig: %s" % job.file))


def search_term(job, t, o, cfg, W, H, page=1):
    """Eine Seite Treffer zu einem Begriff aus allen eingeschalteten Quellen → (Clips, gibt_es_mehr)."""
    use_pb = o.get("pixabay", True) and cfg.get("pixabay")
    use_px = o.get("pexels", True) and cfg.get("pexels")
    c, more = [], False
    for name, fn in (("Pixabay", use_pb and (lambda: search_pixabay(cfg["pixabay"], t, page=page))),
                     ("Pexels", use_px and (lambda: search_pexels(cfg["pexels"], t, "portrait" if H > W else "landscape", page=page))),
                     ("Internet Archive", o.get("archive") and (lambda: search_archive(t, page=page))),
                     ("Wikimedia", o.get("wikimedia") and (lambda: search_wikimedia(t, page=page)))):
        if not fn:
            continue
        try:
            got, m = fn()
            for k, x in enumerate(got):                  # Platz in der Trefferliste der Quelle (= deren Relevanz) merken
                x["rk"] = k + (page - 1) * max(12, len(got))
            c += got
            more = more or m
        except UserError:
            raise
        except Exception as e:
            job.say("  %s nicht erreichbar (%s)" % (name, e))
    return [x for x in c if x["dur"] >= 2], more


# v2.43 – Bericht 19.12.: „zu manchen Themen einfach keine coolen Videos, z. B. Rolls-Royce Cullinan – kaum was“. Freie Archive haben
# selten ein bestimmtes Modell (Markenrecht, kaum jemand lädt so was hoch). Kommt zu wenig, sucht er automatisch eine Stufe allgemeiner
# mit (Modell → Marke → Kategorie) und zeigt das als eigene Reihe darunter.
BROADER = {
    "cullinan": "rolls royce", "phantom": "rolls royce", "wraith": "rolls royce", "spectre": "rolls royce", "ghost rolls": "rolls royce",
    "rolls royce": "luxury car", "rolls": "luxury car", "rr": "luxury car",
    "maybach": "mercedes", "s klasse": "mercedes", "s-klasse": "mercedes", "s class": "mercedes", "amg": "mercedes", "g63": "g class",
    "g wagon": "g class", "g-wagon": "g class", "g klasse": "g class", "g-klasse": "g class", "g class": "suv", "mercedes": "luxury car",
    "benz": "luxury car", "bentayga": "bentley", "continental gt": "bentley", "bentley": "luxury car",
    "urus": "lamborghini", "huracan": "lamborghini", "aventador": "lamborghini", "lambo": "lamborghini", "lamborghini": "sports car",
    "sf90": "ferrari", "f40": "ferrari", "ferrari": "sports car", "911": "porsche", "gt3": "porsche", "cayenne": "porsche",
    "taycan": "porsche", "porsche": "sports car", "m3": "bmw", "m4": "bmw", "m5": "bmw", "bmw": "car", "rs6": "audi", "r8": "audi",
    "audi": "car", "tesla": "electric car", "mclaren": "sports car", "bugatti": "sports car", "koenigsegg": "sports car",
    "aston martin": "sports car", "range rover": "suv", "escalade": "suv", "luxury car": "car", "sports car": "car", "supercar": "sports car",
    "rolex": "luxury watch", "audemars": "luxury watch", "patek": "luxury watch", "richard mille": "luxury watch", "ap": "luxury watch",
    "tag heuer": "watch", "luxury watch": "watch", "cartier": "jewelry", "vvs": "diamonds", "cuban link": "gold chain",
    "louis vuitton": "luxury fashion", "gucci": "luxury fashion", "prada": "luxury fashion", "balenciaga": "fashion",
    "lv": "luxury fashion", "luxury fashion": "fashion", "jordans": "sneakers", "jordan": "sneakers", "nike": "sneakers",
    "yeezy": "sneakers", "dior": "luxury fashion", "hennessy": "cognac", "dom perignon": "champagne", "moet": "champagne",
    "ace of spades": "champagne", "yacht": "boat", "jet": "airplane", "privatjet": "private jet", "private jet": "airplane",
}
SEARCH_FEW = 8


def broader_term(t):
    """Eine Stufe allgemeiner: bekanntes Modell/Marke → nächste Stufe, sonst bei mehreren Wörtern das letzte weglassen."""
    k = re.sub(r"[-_]+", " ", t.lower()).strip()
    k = re.sub(r"\s+", " ", k)
    if k in BROADER:
        return BROADER[k]
    ws = k.split()
    for n in range(len(ws) - 1, 0, -1):              # „schwarzer urus nachts“ → „urus“ (bekanntes Stück im Begriff, hinten zuerst)
        for i in range(len(ws) - n, -1, -1):
            sub = " ".join(ws[i:i + n])
            if sub in BROADER:
                return sub
    return ""


def search_all(job, terms, o, cfg, W, H):
    use_pb = o.get("pixabay", True) and cfg.get("pixabay")
    use_px = o.get("pexels", True) and cfg.get("pexels")
    use_ia = bool(o.get("archive"))
    use_wm = bool(o.get("wikimedia"))
    if not (use_pb or use_px or use_ia or use_wm):
        raise UserError("Trag deinen Pixabay-Schlüssel ein (oben unter „Schlüssel“) "
                        "oder hak Internet Archive / Wikimedia an.")
    pools, job.more = {}, {}
    for i, t in enumerate(terms):
        job.say("Suche „%s“ …" % t, 2 + 8.0 * i / len(terms))
        pools[t], job.more[t] = search_term(job, t, o, cfg, W, H, 1)
        job.say("  %d Clips gefunden" % len(pools[t]))
        if not pools[t]:                                 # Tippfehler/Zusammengeschrieben („Streetrace“): nächstbester Begriff
            b1 = broader_term(t)                         # v2.43: erst allgemeiner (Cullinan → Rolls-Royce), dann ähnliche Begriffe
            for alt in [x for x in (b1, b1 and broader_term(b1)) if x] + related_terms(t, [], 3):
                got, more = search_term(job, alt, o, cfg, W, H, 1)
                if got:
                    job.say("  Nichts zu „%s“ – ich zeige stattdessen „%s“ (%d Clips)" % (t, alt, len(got)))
                    del pools[t], job.more[t]
                    pools[alt], job.more[alt] = got, more
                    break
    for t in list(pools):                                # v2.43: wenig gefunden → eine Stufe allgemeiner dazu (höchstens 2 Stufen)
        if len(pools[t]) >= SEARCH_FEW:
            continue
        alt, n_have = t, len(pools[t])
        for _ in range(2):
            alt = broader_term(alt)
            if not alt or alt in pools or alt.lower() in (x.lower() for x in terms):
                break
            got, more = search_term(job, alt, o, cfg, W, H, 1)
            if got:
                job.say("  Wenig zu „%s“ (%d) – dazu allgemeiner: „%s“ (%d Clips)" % (t, n_have, alt, len(got)))
                pools[alt], job.more[alt] = got, more
                if len(got) >= SEARCH_FEW:
                    break
    active = [t for t in pools if pools[t]]
    if not active:
        raise UserError("Zu den Suchbegriffen wurde nichts gefunden. Probier englische Begriffe, "
                        "z. B. „purple sky“, „crows“, „city lights night“.")

    return pools


def build(job):
    o, cfg = job.opts, load_json(CFG, {})
    if os.environ.get("REELGEN_NO_CLIP") != "1":
        clip_start(job.say)
        msg = {"ready": "Bild-KI aktiv: Texttafeln, Abspann und Logos werden gemieden, der Hook passt zum Begriff",
               "loading": "Bild-KI lädt noch im Hintergrund – dieses Video noch ohne"}.get(CLIP_STATE["state"])
        if msg:
            job.say(msg)
    terms = [t.strip() for t in re.split(r"[,\n;]+", o.get("terms", "")) if t.strip()][:12]
    fmt = o.get("format", "wide")
    W, H = FORMATS.get(fmt, FORMATS["wide"])[:2]
    total = None if str(o.get("length") or "auto") == "auto" else max(5.0, min(120.0, float(o.get("length"))))
    song = o.get("song") or None
    if song:
        song["path"] = os.path.join(SONGS, os.path.basename(str(song.get("id") or "")))
        if not os.path.isfile(song["path"]):
            raise UserError("Song-Datei nicht gefunden. Bitte den Song nochmal reinziehen.")
        song["start"] = max(0.0, float(song.get("start") or 0))
        song["end"] = float(song.get("end") or 0)
        total = max(3.0, min(180.0, song["end"] - song["start"]))
        job.say("Song-Ausschnitt: %.1f s ab %d:%04.1f" % (total, song["start"] // 60, song["start"] % 60))
    tempo = o.get("tempo") if o.get("tempo") in STYLES else "mid"
    try:
        drop = float(o.get("drop") or 0)
    except ValueError:
        drop = 0
    try:
        bpm = float(o.get("bpm") or 0)
    except ValueError:
        bpm = 0
    grid = beat_grid(song, total) if song else None
    if grid:
        if not bpm or abs(bpm - grid["bpm"]) <= 1.5 or o.get("bpm_auto", True):
            bpm = grid["bpm"]
        drop = snap_drop(drop, grid)
        job.say("Takt (KI): %.1f BPM, %d Schläge im Ausschnitt – Schnitte rasten auf die echten Beats ein" % (grid["bpm"], len(grid["beats"])))
    look = o.get("look", "vhs")
    rnd = random.Random()
    mode = o.get("mode")
    nsel = len([c for c in (o.get("selected") or []) if isinstance(c, dict)])
    if mode == "auto":
        # Anzahl der Clips entscheidet: 1 Clip = eine durchgehende Einstellung, ab 2 = Schnitte im Takt
        mode = "eins" if nsel == 1 else "multi"
        o["mode"] = mode
        tempo, fx = ("calm", "off") if mode == "eins" else CUTS.get(o.get("cut"), CUTS["normal"])
        # v2.17: neue Videos wählen den Look selbst nach dem Material („auto“); nur ein ausdrücklich gesetzter Look bleibt
        look = o.get("look") if o.get("lookFix") and o.get("look") in PICK_LOOKS else "auto"
        job.say("%s · Look: %s" % ("Eine Einstellung (1 Clip)" if mode == "eins" else "%d Clips, Schnitt: %s" % (nsel or (int(o["clips"]) if str(o.get("clips") or "").isdigit() else 5), CUT_NAMES.get(o.get("cut"), "Normal")),
                                    "wird nach deinem Material gewählt" if look == "auto" else LOOK_NAMES.get(look, look)))
    elif mode in MODES:
        look, tempo, fx = MODES[mode]
    else:
        fx = o.get("fx") or ("on" if o.get("chaos") else "off")
    chaos = {"on": "on", "light": "light"}.get(fx, 0)
    slowmo = bool(o.get("slowmo"))
    # Varianten: (Look, Schnitt-Stil, Chaos, Name)
    if o.get("variants"):
        variants = choose_variants(look, tempo, fx, rnd)
    elif fx == "both":
        variants = [(look, tempo, 0, "Normal"), (look, tempo, "on", "Chaos")]
    else:
        variants = [(look, tempo, chaos, "")]

    sel = [c for c in (o.get("selected") or []) if isinstance(c, dict) and c.get("var") and c.get("id")]
    if sel:
        for c in sel:
            c["dur"] = float(c.get("dur") or 0)
            c["var"] = [tuple(v) for v in c["var"]]
            c["id"] = re.sub(r"[^\w-]", "_", str(c["id"]))[:80]
        if mode == "eins" and len(sel) > 1:
            job.say("Eine Einstellung: nehme nur deinen ersten Clip (%s)" % sel[0].get("term", ""), 10)
            sel = sel[:1]
        job.say("%d ausgewählte Clips" % len(sel), 10)
        nsrc, inter = len(sel), sel
    else:
        if not terms:
            raise UserError("Bitte mindestens einen Suchbegriff eingeben.")
        pools = search_all(job, terms, o, cfg, W, H)
        active = [t for t in pools if pools[t]]
        if not active:
            raise UserError("Zu den Suchbegriffen wurde nichts gefunden. Probier englische Begriffe, "
                            "z. B. „purple sky“, „crows“, „city lights night“.")

        # 2) Wenige Quellclips auswählen (abwechselnd aus allen Suchbegriffen)
        nsrc = max(2, min(12, int(o.get("clips") or 5)))
        used = set(load_json(USED, []))
        order = active[:]
        rnd.shuffle(order)
        if clip_ready():                                 # Bild-KI: Vorschaubilder prüfen, bevor geladen wird
            clip_score_thumbs([c for t in order for c in pools[t][:24]], limit=96)
            cs_ = load_json(CLIP_SCORES, {})
            drop = 0
            for t in order:                              # Archiv-Vorschaubilder sind oft die Titelkarte → dort nur weich
                keep = [c for c in pools[t] if src_key(c) == "Internet" or clip_penalty((cs_.get(c["id"]) or [0, 0, 0])[2]) < 0.8]
                if len(keep) >= 3:
                    drop += len(pools[t]) - len(keep)
                    pools[t] = keep
            if drop:
                job.say("  Bild-KI: %d Treffer mit Text/Screenshot/Abspann im Vorschaubild aussortiert" % drop)
        for t in order:
            pools[t] = rank(pools[t])
            pools[t].sort(key=lambda c: c["id"] in used)
        iters = {t: iter([c for c in pools[t] if c["dur"] >= 3]) for t in order}
        inter, ids = [], set()
        while len(inter) < nsrc + 8 and iters:
            for t in list(iters):
                c = next(iters[t], None)
                if c is None:
                    del iters[t]
                elif c["id"] not in ids:
                    ids.add(c["id"])
                    inter.append(c)
        if not inter:
            raise UserError("Keine passenden Clips gefunden. Probier andere Suchbegriffe.")

    # 3) Laden (fehlgeschlagene Clips werden durch Reserve ersetzt)
    def dl(c):
        if str(c.get("id") or "").startswith("own_"):    # v2.20: eigener Clip liegt schon da
            p = own_path(c["id"])
            if not p:
                raise UserError("Eigener Clip „%s“ ist nicht mehr da." % (c.get("term") or c["id"]))
            os.utime(p)
            return p
        v = pick_variant(c, W, H)
        path = os.path.join(CLIPS, "%s_%dx%d.mp4" % (c["id"], v[0], v[1]))
        download(v[2], path)
        return path

    job.say("Lade %d Clips …" % min(nsrc, len(inter)), 12)
    sources, queue = [], inter[:]
    while len(sources) < nsrc and queue:
        batch = [queue.pop(0) for _ in range(min(nsrc - len(sources), len(queue)))]
        with ThreadPoolExecutor(4) as ex:
            futs = [(c, ex.submit(dl, c)) for c in batch]
        for c, f in futs:
            try:
                c = dict(c)
                c["path"] = f.result()
                sources.append(c)
            except Exception as e:
                job.say("  Clip übersprungen (%s): %s" % (c["src"], str(e)[:90]))
                logline("Download-Fehler %s: %r" % (c.get("page"), e))
        job.progress = 12 + 38.0 * len(sources) / nsrc
    if not sources:
        raise UserError("Kein Clip ließ sich laden. Prüf deine Internetverbindung.")
    def analyze(s):
        s["crop"] = detect_crop(s["path"], s["dur"])
        bar = bool(s["crop"])
        s["crop"], said = fix_chain(s["path"], s["crop"])
        if said:
            job.say("  %s: %s" % (s["term"], ", ".join(said)))
        if fmt == "squash":                              # v2.22: hochkant ins Breitbild → in die Breite ziehen statt Streifen
            k = squash_stretch(s["path"], s["crop"])
            if k:
                s["crop"] = (s["crop"] or "crop=iw:ih:0:0") + ",scale=trunc(iw*%.3f/2)*2:ih,setsar=1" % k
                job.say("  %s: hochkant → in die Breite gezogen (×%.1f), damit alles drauf ist" % (s["term"], k))
        if bar:
            job.say("  Balken am Rand entfernt (%s)" % s["term"])
        s["cuts"] = []
        s["act"] = measure_activity(s["path"], s.get("crop"), cuts_out=s["cuts"])
        if s["act"] and float(s.get("dur") or 0) > len(s["act"]) / 4.0 + 5:
            s["dur"] = round(len(s["act"]) / 4.0, 2)    # lange Filme: nur im gemessenen Teil schneiden (v2.3 – sonst blind, z. B. Abspann)
        if s["cuts"]:
            job.say("  %s: %d harte Schnitte im Material erkannt – Einstellungen werden nicht darüber gelegt" % (s["term"], len(s["cuts"])))
        if s["act"]:
            dead = sum(1 for x in s["act"] if x < 1.2) / 4.0
            if dead >= 1.5:
                job.say("  %s: ca. %.0f s ohne viel Bewegung – die Stellen werden gemieden" % (s["term"], dead))
        if clip_ready():
            bad = apply_clip_scan(s, clip_scan(s, s.get("term") or ""))
            if bad >= 1:
                job.say("  %s: ca. %.0f s Texttafel/Abspann/Screenshot/Schwarzbild erkannt (Bild-KI) – die Stellen werden gemieden"
                        % (s["term"], bad))
    for s in sources:
        analyze(s)
    swaps = 0                                            # Clips, die fast nur aus Text/Abspann bestehen, gegen Reserve tauschen
    for k, s in enumerate(list(sources)):
        if s.get("clean", 1.0) >= 0.35 or sel or swaps >= 3:
            continue
        while queue and swaps < 3:
            c = dict(queue.pop(0))
            try:
                c["path"] = dl(c)
            except Exception:
                continue
            analyze(c)
            swaps += 1
            if c.get("clean", 1.0) >= 0.35:
                job.say("  Bild-KI: Clip „%s“ war fast nur Text/Abspann/Screenshot – durch einen anderen ersetzt" % s["term"])
                sources[sources.index(s)] = c
                break
    if not sel and len(sources) > 1:                     # bleibt einer fast unbrauchbar: lieber weglassen, wenn genug andere da sind
        good = [s for s in sources if s.get("clean", 1.0) >= 0.35]
        if len(good) < 2:                                # sonst nur, was praktisch ganz Abspann/Schwarzbild ist
            good = [s for s in sources if s.get("clean", 1.0) > 0.15]
        if good and len(good) < len(sources):
            job.say("  Bild-KI: %d Clip(s) mit fast nur Text/Abspann weggelassen" % (len(sources) - len(good)))
            sources = good
    for s in sources:
        s["mixlook"] = rnd.choice(MIX_LOOKS)
        s["last"] = None
    job.say("  %d Clips: %s" % (len(sources), ", ".join(s["term"] for s in sources)))
    if mode == "eins" and len(sources) == 1 and total and sources[0]["dur"] < total * 0.8:
        s0 = sources[0]
        reps = max(1, int(math.ceil(total / (2 * max(1.0, s0["dur"] - 0.2)))))
        boom = os.path.join(TMP, "boom_%s.mp4" % re.sub(r"\W", "", str(s0.get("id", "x")))[:40])
        try:
            run_ff(["-i", s0["path"], "-filter_complex",
                    "[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,loop=%d:32767:0,setpts=N/FRAME_RATE/TB[v]" % (reps - 1),
                    "-map", "[v]", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", boom])
            s0["path"], s0["dur"] = boom, s0["dur"] * 2 * reps
            job.say("  Clip kürzer als dein Ausschnitt → läuft vor und zurück (Bumerang) statt in Zeitlupe")
        except Exception as e:
            logline("Bumerang fehlgeschlagen: %r" % e)

    stamp = time.strftime("%Y%m%d-%H%M%S")
    job.rec_sources = [{k: v for k, v in s_.items() if k in ("path", "dur", "crop", "act", "cuts", "term", "src", "page", "id", "mixlook", "clean", "from0")} for s_ in sources]
    job.rec_sources_idx = {id(s_): i for i, s_ in enumerate(sources)}
    job.rec_ctx = {"total": total, "bpm": bpm, "drop": drop, "slowmo": slowmo}
    plans = {}
    alook = None
    say_wishes(job, sources, set_wishes(sources, clean_caps(o.get("captions")), first=bool(sel)), bool(sel))
    for vi, (vlook, vstyle, vchaos, vname) in enumerate(variants):
        if vstyle not in plans:   # gleicher Stil = gleiche Schnitte (fairer Vergleich Normal/Chaos)
            vtotal = total or organic_length(sources, vstyle, bpm, rnd)
            if not total:
                job.say("  Länge %s: %.1f s (organisch, endet auf vollem 8-Takt-Abschnitt)" % (STYLES[vstyle].split(" (")[0], vtotal))
            intro = pick_intro(rnd, vtotal, vstyle, len(sources))
            plans[vstyle] = plan_best(sources, vtotal, vstyle, bpm, slowmo, fx == "on" and not o.get("variants"), rnd, drop, intro,
                                      grid, cap_starts(o), job)
            say_intro(job, plans[vstyle])
        if vlook == "auto":
            # v2.17: bewertet genau die Stellen, die im Video landen (die längsten Einstellungen) – nicht irgendwo im Clip
            if not alook:
                big = sorted(plans[vstyle], key=lambda q: -q["L"])[:6]
                alook, why = auto_look(sources, W, H, pts=[(q["c"], q["start"] + q["L"] * q.get("speed", 1.0) * 0.5) for q in big])
                job.say("Look automatisch: %s (%s)" % (LOOK_NAMES.get(alook, alook), why))
                o["_autolook"] = alook                   # v2.43: steht im Rezept → „gleich wieder weggemacht“ zählt gegen den Look
            vlook = alook
        render_variant(job, plans[vstyle], W, H, o, terms, vchaos, stamp, vi, len(variants),
                       vlook, vstyle, vname)
    _finish_build(job, [p for pl in plans.values() for p in pl])


# v2.22 – Bericht 10.12. 21:58: „vertikales Video für die Smash-Geschichte – hat es gar nicht gescheit verzerrt. Der kann es ja in
# die Breite verzerren und dann minimal noch stauchen, damit es witzig reinpasst“. Vorher: Ausschnitt füllt 16:9 → bei 9:16 blieb
# ein Streifen von 32 % der Höhe (Gesichter weg). Jetzt erst waagrecht strecken (Faktor (16/9 ÷ Seitenverhältnis)^0,8, bei 9:16
# ×2,5 – im Vergleichsbogen mit 0/0,5/0,65/0,8/1,0 der beste: ganze Szene drin, deutlich verzerrt), der Rest wird beschnitten.
# Steht im „crop“ des Clips → Bewegungsmessung, Motiv-Kamera, Bild-KI und Neu-Rendern sehen dasselbe Bild.
SQUASH_STRETCH = 0.8


def squash_stretch(path, crop=None):
    info = media_probe(path)
    if not info:
        return None
    w, h = (info[1], info[0]) if info[4] in (90, 270) else (info[0], info[1])
    m = re.match(r"crop=(\d+):(\d+)", crop or "")
    if m:
        w, h = int(m.group(1)), int(m.group(2))
    a = w / float(h or 1)
    for f in re.findall(r"scale=trunc\(iw\*([\d.]+)/2\)\*2:ih", crop or ""):   # v2.35: Pixel-Ausgleich mitrechnen
        a *= float(f)
    if a >= 0.9:
        return None
    return round((16 / 9.0 / a) ** SQUASH_STRETCH, 3)


# v2.22 – „einen Clip von Anfang an laufen lassen – wo ich den Anfang definitiv haben muss, weil danach verschickte Sachen passieren“.
# Clip mit „from0“ (Schalter ⏮ in „Deine Auswahl“): seine erste Einstellung im Video beginnt bei Sekunde 0 des Clips, die anderen
# Einstellungen dieses Clips werden dahinter neu gelegt (relay_clip, vorwärts). Auch wenn es der Hook ist.
def pin_start(picks, sources, rnd, job=None):
    for c in sources:
        if not c.get("from0"):
            continue
        idx = [i for i, p in enumerate(picks) if p["path"] == c["path"]]
        if not idx or picks[idx[0]]["start"] < 0.05:
            if idx:
                picks[idx[0]]["pin0"] = True
            continue
        f = idx[0]
        items = [{"w": picks[k]["L"] * picks[k]["speed"], "glue": n > 0 and k == idx[n - 1] + 1,   # direkt danach: läuft nahtlos weiter
                  "fixed": 0.0 if k == f else None} for n, k in enumerate(idx)]
        st = relay_clip(picks[f]["c"], items, rnd)
        if st:
            for k, x in zip(idx, st):
                picks[k] = dict(picks[k], start=x)
        else:                                            # passt nicht anders: nur die erste setzen, die anderen bleiben
            picks[f] = dict(picks[f], start=0.0)
        picks[f]["pin0"] = True
        if job:
            job.say("  %s läuft ab der ersten Sekunde (wie gewünscht)" % (c.get("term") or "Clip"))
    return picks


def organic_length(sources, style, bpm, rnd, lo=15.0, hi=40.0):
    """Länge nach Material und Stil, eingerastet auf volle 8-Takt-Abschnitte (32 Schläge)."""
    b = 60.0 / (bpm if bpm and bpm > 0 else 120)
    material = sum(min(float(s.get("dur") or 0), 25.0) for s in sources)
    factor = {"flow": 1.3, "slow": 1.2, "hook": 1.0, "mid": 1.0, "fast": 0.85, "burst": 0.75}.get(style, 1.0)
    want = max(lo, min(hi, material * 1.3 * factor * rnd.uniform(0.85, 1.15)))
    for unit in (32 * b, 16 * b, 4 * b):          # 8 Takte, sonst 4 Takte, sonst 1 Takt
        cands = [k * unit for k in range(1, 400) if lo - 0.01 <= k * unit <= hi + 0.01]
        if cands:
            return min(cands, key=lambda x: abs(x - want))
    return want


def best_start(s, need, rnd, avoid=()):
    """Startpunkt mit viel Bewegung, möglichst nicht dort, wo der Clip schon lief."""
    hi = max(0.3, s["dur"] - need - 0.3)
    cands = [rnd.uniform(0.3, hi) for _ in range(24)] + [0.3]
    act = s.get("act")
    top = (sorted(act)[int(len(act) * 0.75)] or 1.0) if act else 1.0

    cands += [c + 0.05 for c in s.get("cuts") or () if 0.3 <= c + 0.05 <= hi]   # direkt nach einem Schnitt beginnen

    def score(x):
        a = min(1.0, window_activity(act, x, max(0.5, need - 0.9)) / top) if act else 0.5
        fresh = min(1.0, min([abs(x - u) for u in avoid] or [99]) / max(2.0, need))
        return a + 0.4 * fresh - (1.5 if crosses_cut(s, x, need) else 0.0)
    return max(cands, key=score)


def frame_aesthetics(path, t, crop=None):
    """Grobe Bild-Ästhetik eines Standbilds (64×36), angelehnt an die Forschung (siehe docs/SCHNITT-RECHERCHE.md):
    Farbigkeit (Hasler & Süsstrunk 2003), Kontrast/Figur-Grund (Verarbeitungsflüssigkeit, Reber et al. 2004),
    mittlere Detaildichte statt leer oder chaotisch (umgekehrtes U, Berlyne / Nadal et al. 2010) und
    vernünftige Belichtung. Ergebnis 0…1 – oder None, wenn das Bild nicht gelesen werden kann."""
    W, H = 64, 36
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + "scale=%d:%d,format=rgb24" % (W, H)
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, t), "-i", path, "-frames:v", "1", "-vf", vf,
                            "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        raw = r.stdout
    except Exception:
        return None
    n = W * H
    if len(raw) < n * 3:
        return None
    R, G, B = raw[0:n * 3:3], raw[1:n * 3:3], raw[2:n * 3:3]
    Y = [0.299 * r_ + 0.587 * g_ + 0.114 * b_ for r_, g_, b_ in zip(R, G, B)]
    rg = [r_ - g_ for r_, g_ in zip(R, G)]
    yb = [0.5 * (r_ + g_) - b_ for r_, g_, b_ in zip(R, G, B)]

    def ms(v):
        m = sum(v) / len(v)
        return m, (sum((x - m) ** 2 for x in v) / len(v)) ** 0.5
    mrg, srg = ms(rg)
    myb, syb = ms(yb)
    colorful = (srg ** 2 + syb ** 2) ** 0.5 + 0.3 * (mrg ** 2 + myb ** 2) ** 0.5
    my, contrast = ms(Y)
    grad = sum(abs(Y[i] - Y[i + 1]) + abs(Y[i] - Y[i + W]) for i in range(n - W - 1)) / (n - W - 1)
    expo = 1.0 if 40 <= my <= 200 else max(0.0, 1 - min(abs(my - 40), abs(my - 200)) / 40.0)
    mid = max(0.0, 1 - abs(grad - 14.0) / 14.0)          # Detail: nicht leer (≈0), nicht Rauschen (≫28)
    return round(0.32 * min(1, colorful / 55.0) + 0.3 * min(1, contrast / 55.0) + 0.23 * mid + 0.15 * expo, 3)


def choose_hook(picks, sources, rnd):
    """Die erste Einstellung ist der Hook: sie steht länger und soll das schönste/spannendste Bild sein.
    Probiert pro Clip ein paar Stellen und nimmt die mit der besten Bild-Ästhetik (ruhige Bewegung erlaubt)."""
    h = next((i for i, p in enumerate(picks[:6]) if p.get("hookat")), 0)
    if len(picks) < 2 or picks[h]["L"] < 1.8:
        return picks
    p0 = picks[h]
    is_hook = p0.get("intro") != "build"                # „ohne Hook“: schönste Stelle ja, aber keine Hook-Kamera
    L, sp = p0["L"], p0["speed"]
    need = L * sp + 1.0
    best = None
    T_h = sum(p["L"] for p in picks[:h])                 # v2.19: Hook aus dem gewünschten Clip (dein Clip 1 / passt zum Text)
    want = [s_ for s_ in sources if wish_of(s_, T_h, L) >= 0.5 and float(s_.get("dur") or 0) >= need + 0.6]
    if T_h < 0.05 and any(s_.get("first") for s_ in want):
        want = [s_ for s_ in want if s_.get("first")]
    for s_ in (want[:1] or sources):
        dur = float(s_.get("dur") or 0)
        if dur < need + 0.6:
            continue
        hi = dur - need - 0.3
        lo = min(12.0, dur * 0.03) if dur > 120 else 0.3
        cands = [lo + (hi - lo) * min(0.97, max(0.03, f + rnd.uniform(-0.12, 0.12))) for f in (0.15, 0.45, 0.75)]  # jedes Mal andere Stellen
        act = s_.get("act")
        if act:
            top = sorted(act)[int(len(act) * 0.75)] or 1.0
        for st in cands:
            cross = crosses_cut(s_, st, L * sp + 0.4)
            if cross and not want:                       # gewünschter Clip (Clip 1 / Text): lieber mit Schnitt als gar nicht
                continue
            a = frame_aesthetics(s_["path"], st + L * sp * 0.5, s_.get("crop"))
            if a is None:
                continue
            liv = min(1.0, window_activity(act, st, L * sp) / top) if act else 0.6
            sc = a * (0.75 + 0.25 * liv) * rnd.uniform(0.88, 1.12) * (0.5 if cross else 1.0)
            j = clip_judge_at(s_, [st + L * sp * 0.3, st + L * sp * 0.7], s_.get("term") or "")
            if j:                                        # Bild-KI: keine Texttafel als Hook, lieber schön + passend
                pb = max(clip_penalty(x["bad"]) for x in j)
                ae = sum(x["aes"] for x in j) / len(j)
                rel = sum(x["rel"] for x in j) / len(j)
                sc *= (1 - 0.85 * pb) * max(0.8, min(1.25, 1 + 0.12 * (ae - 4.5))) * max(0.85, min(1.15, 1 + 2 * (rel - 0.22)))
            if best is None or sc > best[0]:
                best = (sc, s_, st, a)
    if best:
        _, s_, st, a = best
        q = dict(p0, c=s_, path=s_["path"], start=st, need=need, hook=is_hook, aesth=a)
        picks = picks[:h] + [q] + picks[h + 1:]
        for j in (h - 1, h + 1):                         # Nachbarn nicht aus derselben Stelle schneiden
            if 0 <= j < len(picks) and picks[j]["c"] is s_ and abs(picks[j]["start"] - st) < need:
                picks[j] = dict(picks[j], start=min(max(0.0, float(s_.get("dur") or 0) - picks[j]["need"] - 0.3), st + need + 0.5))
    else:
        picks[h] = dict(p0, hook=is_hook)
    return picks


def polish_picks(picks, rnd, job=None):
    """Tote Bilder vermeiden: jede längere Einstellung bekommt eine Stichprobe (Ästhetik in der Mitte).
    Ist das Bild fast leer (schwarz, Abspann, Testbild …), werden andere Stellen im selben Clip probiert."""
    fixed = 0
    for i, p in enumerate(picks):
        if p.get("hook") or p["L"] < 1.0:
            continue
        s_, vis = p["c"], p["L"] * p["speed"]
        dur = float(s_.get("dur") or 0)
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.3      # lange Archiv-Rollen: Vorspann/Startband meiden

        def look_at(st):          # zwei Stichproben – ein schönes Bild in der Mitte rettet keinen leeren Anfang
            v = [frame_aesthetics(s_["path"], st + vis * f, s_.get("crop")) for f in (0.2, 0.75)]
            v = [x for x in v if x is not None]
            if not v:
                return None
            j = clip_judge_at(s_, [st + vis * 0.5]) if clip_ready() else None
            pb = clip_penalty(j[0]["bad"]) if j else 0.0  # Bild-KI: Texttafel/Abspann/Logo zählt wie ein leeres Bild
            return min(v) * (1 - 0.8 * pb)
        a = look_at(p["start"])
        if a is None or (a >= 0.33 and p["start"] >= lead):
            continue
        hi = dur - p["need"] - 0.3
        if hi <= lead + 0.5:
            continue
        best = (a if p["start"] >= lead else -1, p["start"])
        for _ in range(4):
            st = rnd.uniform(lead, hi)
            if crosses_cut(s_, st, vis + 0.4):
                continue
            b = look_at(st)
            if b is not None and b > best[0] + 0.08:
                best = (b, st)
        if best[1] != p["start"]:
            picks[i] = dict(p, start=best[1])
            fixed += 1
    if fixed and job:
        job.say("  %d fast leere Stellen (schwarz/Abspann%s) durch bessere ersetzt" % (fixed, "/Texttafel – Bild-KI" if clip_ready() else ""))
    return picks


def pack_all(picks, sources, rnd):
    """Letzter sauberer Ausweg (v2.6, „am Ende wiederholt sich bisschen“): Wenn Schritt für Schritt kein Platz mehr frei
    ist, obwohl insgesamt genug Material da ist, ALLE Einstellungen neu verteilen – größte zuerst in die Abschnitte
    zwischen harten Schnitten (aller Clips), darin in Video-Reihenfolge. Reicht es nicht, laufen alle gleichmäßig
    etwas langsamer (nie unter halbe Geschwindigkeit). Gibt die Anzahl gebremster Einstellungen zurück, sonst None."""
    segs0 = []
    for s_ in sources:
        dur = float(s_.get("dur") or 0)
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.15
        b = sorted(set([lead, dur - 0.05] + [c for c in s_.get("cuts") or () if lead < c < dur - 0.05]))
        segs0 += [(s_, a_, b_) for a_, b_ in zip(b, b[1:]) if b_ - a_ > 0.4]
    for f in (1.0, 0.92, 0.85, 0.78, 0.7, 0.62, 0.55):
        sp = [max(0.5, p["speed"] * f) for p in picks]
        w = [p["L"] * sp[i] + 0.12 for i, p in enumerate(picks)]
        segs = [[s_, a_, b_, []] for s_, a_, b_ in segs0]
        ok = True
        for i in sorted(range(len(picks)), key=lambda i: -w[i]):
            home = picks[i]["path"]
            fit = [g for g in segs if (g[2] - g[1]) - sum(w[k] for k in g[3]) >= w[i] - 0.001]
            if not fit:
                ok = False
                break
            # am liebsten im eigenen Clip, sonst dort, wo am wenigsten übrig bleibt (Platz für die Großen)
            g = min(fit, key=lambda g: (g[0]["path"] != home, (g[2] - g[1]) - sum(w[k] for k in g[3])))
            g[3].append(i)
        if not ok:
            continue
        slowed = 0
        for s_, a_, b_, js in segs:
            js.sort()
            slack = (b_ - a_) - sum(w[k] for k in js)
            x = a_ + slack * rnd.uniform(0.1, 0.9) / max(1, len(js)) if js else a_
            for k in js:
                p = picks[k]
                slowed += sp[k] < p["speed"] - 1e-6
                dur = float(s_.get("dur") or 0)
                q = {kk: v for kk, v in p.items() if not (kk in ("mot", "cstat") and (s_ is not p["c"] or sp[k] != p["speed"]))}
                picks[k] = dict(q, c=s_, path=s_["path"], speed=round(sp[k], 3), start=round(x, 3),
                                need=min(max(p["need"], w[k]), dur - x))
                x += w[k] + slack * rnd.uniform(0.1, 0.9) / max(1, len(js))
                x = min(x, b_ - sum(w[j] for j in js[js.index(k) + 1:]))
        return slowed
    return None


def remember_look(look, mode=None):
    """v2.8 – Bericht 20:16: „den organischen Look mach ich immer weg“. Neue Videos starteten mit dem Look vom letzten
    BAUEN – auch wenn du danach jedes Mal umgestellt hast. Jetzt merkt sich das Programm den Look, den du zuletzt
    gewählt oder gesendet hast, als Start für das nächste Video."""
    if look not in LOOK_NAMES or look == "mix":
        return
    c = load_json(CFG, {})
    last = c.setdefault("last", {})
    last["lookEins" if mode == "eins" else "lookMulti"] = look
    save_json(CFG, c)


def plan_score(picks, style="mid"):
    """v2.8 – Wie würde ein Cutter diesen Schnittplan finden? Höher = besser. Bewertet nur, was man sieht:
    Clip-Sprünge, ungleich gebremste Einstellungen, tote Stellen, Mini-Schnitte ohne Grund, doppelte Stellen, Rücksprünge."""
    n = len(picks)
    if not n:
        return -99.0
    sc = 1.2 * wish_score(picks)                         # v2.19: dein Clip 1 vorne, Bild passt zum Text
    sc -= 3.0 * sum(same_clip_jump(a, b) for a, b in zip(picks, picks[1:]))
    sp = [round(p["speed"], 2) for p in picks]
    base = max(set(sp), key=lambda v: (sum(1 for x in sp if abs(x - v) < 0.01), v))
    sc -= 0.5 * sum(max(0.0, base - x) / 0.1 for x in sp)          # einzelne gebremste Einstellungen sieht man
    acts = []
    for p in picks:
        act = p["c"].get("act")
        if act:
            top = sorted(act)[int(len(act) * 0.75)] or 1.0
            acts.append(min(1.0, window_activity(act, p["start"], max(0.5, p["L"] * p["speed"])) / top))
    if acts:
        sc += 2.0 * sum(acts) / len(acts)
    h = next((i for i, p in enumerate(picks) if p.get("hookat")), -1)
    if style in ("mid", "flow", "slow", "calm"):
        sc -= 0.4 * sum(1 for i, p in enumerate(picks) if p["L"] < 0.5 and i > h)   # Mini-Schnitte nach dem Anfang
        sc -= 0.3 * sum(1 for i, p in enumerate(picks) if p["L"] > 6.5 and i != h)  # sehr lange Standbilder
    tgt = ASL_TARGET.get(style)
    if tgt and any(p.get("scene") for p in picks):       # v2.23: Szenen sind länger, der Takt kommt über scene_split
        tgt = sum(SCENE_LEN.get(style, SCENE_LEN["mid"])) / 2.0
    body = [p["L"] for i, p in enumerate(picks) if i != h]
    if tgt and body:                                     # v2.13: Tempo des Schnitts passt zum Stil (Umpacken kann zusammenlegen)
        sc -= 1.2 * abs(math.log((sum(body) / len(body)) / tgt))
        sc -= 0.4 * sum(1 for x in body if x > 2.4 * tgt)
    by = {}
    for i, p in enumerate(picks):
        by.setdefault(p["path"], []).append(i)
    for idx in by.values():
        iv = [(picks[i]["start"], picks[i]["start"] + picks[i]["L"] * picks[i]["speed"], i) for i in idx]
        for a, b in zip(iv, iv[1:]):
            if b[0] < a[0] - 0.1 and h not in (a[2], b[2]):
                sc -= 0.3                                # Rücksprung in der Zeit
        for j, a in enumerate(iv):
            for b in iv[j + 1:]:
                if min(a[1], b[1]) - max(a[0], b[0]) > 0.04:
                    sc -= 3.0                            # dieselbe Stelle zweimal
    return sc


def plan_best(sources, total, style, bpm, slowmo, speedups, rnd, drop, intro, grid, anchors, job=None, n=6, budget=8.0):
    """v2.8 – Bericht 20:16: „ist bisher Glücksspiel, ob richtig cool oder mega AI und kacke geschnippelt“. Statt EINEN
    Schnittplan zu würfeln, werden mehrere gewürfelt, schnell durchgerechnet (Verteilen, Abwechseln) und wie von einem
    Cutter bewertet (`plan_score`). Nur der beste geht weiter in Hook-Suche, Feinschliff und Rendern. Neu mischen = neue
    Kandidaten, also trotzdem jedes Mal anders – aber nie der schlechteste Wurf."""
    t0, cands = time.time(), []
    for k in range(n):
        r_ = random.Random(rnd.random())
        pk = snap_to_beats(plan_picks(sources, total, style, bpm, slowmo, speedups, r_, drop, intro), grid, total, anchors, drop)
        try:
            test = unique_windows([dict(p) for p in pk], sources, random.Random(r_.random()), None)
            sc = plan_score(test, style)
        except Exception as e:                           # Bewertung darf nie das Video kosten
            logline("plan_score: %r" % e)
            sc = -50.0
        cands.append((sc, k, pk))
        if time.time() - t0 > budget and cands:
            break
    cands.sort(key=lambda c: (-c[0], c[1]))
    sc, k, picks = cands[0]
    if job and len(cands) > 1:
        job.say("  Schnittplan: bester von %d Entwürfen (Bewertung %.1f, schwächster %.1f)" % (len(cands), sc, cands[-1][0]))
    picks = choose_hook(picks, sources, rnd)
    picks = polish_picks(picks, rnd, job)
    return mark_wished(pin_start(unique_windows(picks, sources, rnd, job), sources, rnd, job))


def same_clip_jump(a, b):
    """Zwei Einstellungen hintereinander aus demselben Clip, die NICHT nahtlos weiterlaufen und nicht durch einen harten
    Schnitt im Clip getrennt sind (= andere Szene) – das sieht man sofort als sinnlosen Sprung."""
    if a["path"] != b["path"]:
        return False
    ea = a["start"] + a["L"] * a["speed"]
    if -0.05 <= b["start"] - ea <= 0.25:
        return False
    lo, hi = sorted((a["start"], b["start"]))
    return not any(lo + 0.05 < c < hi + 0.05 for c in a["c"].get("cuts") or ())


def relay_clip(c, items, rnd, gap=0.3, step=0.1):  # noqa: C901
    """Legt Einstellungen in EINEM Clip neu hin – in Video-Reihenfolge vorwärts durch die Zeit. items: dicts mit
    w (sichtbare Länge), fixed (Startpunkt, der bleiben muss, z. B. Hook – ein Hindernis, um das herum gelegt wird)
    und glue (läuft nahtlos an die vorige an). Dynamische Programmierung auf einem 0,1-s-Raster: die Reihenfolge
    bleibt, gesucht wird die Lage mit der meisten Bewegung (etwas Zufall, damit „Neu mischen“ variiert).
    → Startpunkte oder None, wenn es nicht passt."""
    dur = float(c.get("dur") or 0)
    lead = min(12.0, dur * 0.03) if dur > 120 else 0.15
    end = dur - 0.05
    act = c.get("act")
    walls = [(it["fixed"] - gap, it["fixed"] + it["w"] + 0.15 + gap) for it in items if it["fixed"] is not None]
    fi = [m for m, it in enumerate(items) if it["fixed"] is None]
    if not fi:
        return [it["fixed"] for it in items]
    blocks = []                                          # nahtlos verbundene Einstellungen = ein Block
    for m in fi:
        if blocks and items[m]["glue"] and items[m - 1]["fixed"] is None and blocks[-1][-1] == m - 1:
            blocks[-1].append(m)
        else:
            blocks.append([m])
    P = int((end - lead) / step) + 1
    if P <= 0:
        return None
    if sum(it["w"] for it in items) + 0.15 > end - lead:
        return None
    NEG = float("-inf")
    prev_best, prev_arg, choice, W_prev = None, None, [], 0.0
    for bi, bl in enumerate(blocks):
        offs, o = [], 0.0
        for m in bl:
            offs.append(o)
            o += items[m]["w"]
        W = o
        f = [NEG] * P
        back = [-1] * P
        need = (W_prev + 0.15 + gap) if bi else 0.0
        for i in range(P):
            x = lead + i * step
            if x + W + 0.15 > end + 1e-6:
                break
            if any(x < w1 and x + W + 0.15 > w0 for w0, w1 in walls):
                continue
            if any(crosses_cut(c, x + of, items[m]["w"]) for of, m in zip(offs, bl)):
                continue
            if bi:
                j = int(math.floor((x - need - lead) / step + 1e-6))
                if j < 0 or prev_best[j] == NEG:
                    continue
                base, back[i] = prev_best[j], prev_arg[j]
            else:
                base = 0.0
            sc = sum(window_activity(act, x + of, max(0.5, items[m]["w"])) for of, m in zip(offs, bl)) if act else 1.0
            f[i] = base + sc * (0.9 + 0.2 * rnd.random())
        best, arg, cb, ca = [NEG] * P, [-1] * P, NEG, -1
        for i in range(P):                               # bestes Ende bis Rasterpunkt i
            if f[i] > cb:
                cb, ca = f[i], i
            best[i], arg[i] = cb, ca
        choice.append((bl, offs, back))
        prev_best, prev_arg, W_prev = best, arg, W
    if prev_best[-1] == NEG:                             # knapp: wie beim dichten Packen nur 0,15 s Abstand
        if gap > 0:
            return relay_clip(c, items, rnd, 0.0, step)
        return relay_clip(c, items, rnd, 0.0, 0.02) if step > 0.03 and dur < 60 else None   # feineres Raster
    starts = [it["fixed"] for it in items]
    i = prev_arg[-1]
    for bl, offs, back in reversed(choice):
        x = lead + i * step
        for of, m in zip(offs, bl):
            starts[m] = round(x + of, 3)
        i = back[i]
    for m in range(len(items)):                          # nahtlos an den Hook anschließen, wenn dort Platz ist
        if items[m]["fixed"] is not None or not items[m]["glue"] and not (m + 1 < len(items) and items[m + 1]["glue"]):
            continue
        w = items[m]["w"]
        for k_, x in ((m - 1, None), (m + 1, None)):
            if not 0 <= k_ < len(items) or items[k_]["fixed"] is None:
                continue
            if k_ == m - 1 and items[m]["glue"]:
                x = items[k_]["fixed"] + items[k_]["w"]
            elif k_ == m + 1 and items[k_]["glue"]:
                x = items[k_]["fixed"] - w
            if x is None or x < lead or x + w + 0.15 > end or crosses_cut(c, x, w):
                continue
            if all(x + w + 0.15 <= starts[q] - 0.001 or x >= starts[q] + items[q]["w"] + 0.15 - 0.001
                   for q in range(len(items)) if q not in (m, k_)) and \
                    all(q <= m or starts[q] >= x for q in range(len(items)) if items[q]["fixed"] is None and q != m) and \
                    all(q >= m or starts[q] <= x for q in range(len(items)) if items[q]["fixed"] is None and q != m):
                starts[m] = round(x, 3)
                break
    return starts


def relabel(picks, sources, rnd, locked, tries=80):  # noqa: C901
    """Letzter Ausweg (v2.7), wenn Tauschen/Umziehen nicht reicht – typisch bei zwei kurzen Clips, die fast ganz
    gebraucht werden: Clips neu auf die Einstellungen verteilen (abwechselnd, A B A B), jeden Clip vorwärts durch
    die Zeit neu legen. Passt das Material nicht, läuft eine Einstellung nahtlos in der nächsten weiter (wirkt wie
    ein Schnitt innerhalb derselben Einstellung, nicht wie ein Sprung). Gibt die Zahl reparierter Stellen zurück."""
    n = len(picks)
    srcs = {s_["path"]: s_ for s_ in sources}
    for p in picks:
        srcs.setdefault(p["path"], p["c"])
    paths = list(srcs)
    cur = [p["path"] for p in picks]

    def layout(lab):
        res = {}
        for path in set(lab):
            idx = [k for k in range(n) if lab[k] == path]
            items = [{"w": picks[k]["L"] * picks[k]["speed"],
                      "fixed": picks[k]["start"] if locked(k) else None,
                      "glue": k > 0 and lab[k - 1] == path} for k in idx]
            st = relay_clip(srcs[path], items, rnd)
            if st is None and not any(it["glue"] for it in items) and all(cur[k] == path for k in idx) and \
                    sum(cur[k] == path for k in range(n)) == len(idx):
                st = [picks[k]["start"] for k in idx]    # Clip bleibt wie er ist
            if st is None:
                return None
            res.update(zip(idx, st))
        return res
    cands = [cur]
    for t in range(tries):                               # abwechselnd vorwärts und rückwärts aufbauen (Hook in der Mitte)
        order = range(n) if t % 2 == 0 else range(n - 1, -1, -1)
        step = 1 if t % 2 == 0 else -1
        lab, cap = [None] * n, {pa: float(srcs[pa].get("dur") or 0) for pa in paths}
        for i in order:
            if locked(i):
                lab[i] = cur[i]
            else:
                prv = lab[i - step] if 0 <= i - step < n else None
                nxt = cur[i + step] if 0 <= i + step < n and locked(i + step) else None
                ch = [pa for pa in paths if pa != prv and pa != nxt] or [pa for pa in paths if pa != prv] or paths
                wts = [max(0.1, cap[pa]) * (1.5 if pa == cur[i] else 1.0) * (0.5 + rnd.random()) for pa in ch]
                lab[i] = ch[wts.index(max(wts))]
            cap[lab[i]] -= picks[i]["L"] * picks[i]["speed"] + 0.45
        cands.append(lab)
    best, seen = None, set()
    keyed = sorted(((sum(lab[k] == lab[k - 1] for k in range(1, n)), sum(a != b for a, b in zip(lab, cur))), lab)
                   for lab in cands)
    tries_left = 14                                      # Rechenzeit begrenzen (lange Archivfilme)
    for key, lab in keyed:
        if tuple(lab) in seen:
            continue
        seen.add(tuple(lab))
        res = layout(lab)
        if res is not None:
            best = (key, lab, res)
            break
        tries_left -= 1
        if tries_left <= 0 and tuple(cur) in seen:
            break
        if tries_left <= 0:                              # wenigstens die jetzige Verteilung (nahtlos) probieren
            res = layout(cur)
            best = (None, cur, res) if res is not None else None
            break
    if best is None:
        return 0
    before = sum(same_clip_jump(picks[k - 1], picks[k]) for k in range(1, n))
    old = list(picks)
    _, lab, res = best
    for k in range(n):
        p, s_ = picks[k], srcs[lab[k]]
        if locked(k):
            continue
        dur = float(s_.get("dur") or 0)
        picks[k] = dict({kk: v for kk, v in p.items() if kk not in ("mot", "cstat")}, c=s_, path=lab[k], start=res[k],
                        need=min(max(p["need"], p["L"] * p["speed"] + 0.15), dur - res[k]))
    after = sum(same_clip_jump(picks[k - 1], picks[k]) for k in range(1, n))
    if after >= before:
        picks[:] = old
        return 0
    return before - after


def keep_sequence(picks, sources, rnd, span, place, crosses, used):  # noqa: C901
    """v2.7 – so wie ein Cutter mit wenigen Clips arbeitet: (1) nie zweimal derselbe Clip direkt hintereinander
    (Tauschen gleich langer Einstellungen → Takt bleibt; sonst in einen anderen Clip umziehen; sonst nahtlos
    weiterlaufen lassen), (2) innerhalb eines Clips geht es vorwärts durch die Zeit. Gibt (Reparaturen, Umsortiert) zurück."""
    n = len(picks)
    if n < 2 or len({p["path"] for p in picks}) < 2:
        return 0, 0, 0                                   # v2.15 fix: drei Werte (1 Clip stürzte ab)
    locked = lambda i: bool(picks[i].get("hook") or picks[i].get("hookat"))

    def bad_at(i):
        return 0 < i < n and same_clip_jump(picks[i - 1], picks[i])

    def total_bad():
        return sum(bad_at(i) for i in range(1, n))

    def swap(a, b):
        pa, pb = picks[a], picks[b]
        picks[a] = dict(pb, L=pa["L"], need=pb["need"])
        picks[b] = dict(pa, L=pb["L"], need=pa["need"])
    fixed = 0
    for _ in range(3 * n):
        bads = [i for i in range(1, n) if bad_at(i)]
        if not bads:
            break
        i = bads[0]
        cur = total_bad()
        best = None
        for t in (i, i - 1):                             # die zweite oder die erste der beiden tauschen
            if locked(t):
                continue
            for j in range(n):
                if j in (t,) or locked(j) or abs(picks[j]["L"] - picks[t]["L"]) > 0.035 or picks[j]["path"] == picks[t]["path"]:
                    continue
                swap(t, j)
                nb = total_bad()
                swap(t, j)
                if nb < cur and (best is None or nb < best[0]):
                    best = (nb, t, j)
        if best:
            swap(best[1], best[2])
            fixed += 1
            continue
        t = i if not locked(i) else i - 1                # umziehen in einen Clip, der weder davor noch danach dran ist
        if locked(t):
            break
        p = picks[t]
        used.clear()                                     # belegte Stellen frisch, ohne die umziehende Einstellung
        for k, q in enumerate(picks):
            if k != t:
                used.setdefault(q["path"], []).append((q["start"], q["start"] + span(q)))
        nb_paths = {picks[k]["path"] for k in (t - 1, t + 1) if 0 <= k < n}
        moved = False
        for s_ in sorted(sources, key=lambda z: -float(z.get("dur") or 0)):
            if s_["path"] in nb_paths:
                continue
            x = place(s_, p, span(p), 0.0)
            if x is not None:
                picks[t] = dict({k: v for k, v in p.items() if k not in ("mot", "cstat")}, c=s_, path=s_["path"], start=round(x, 3),
                                need=min(max(p["need"], span(p)), float(s_.get("dur") or 0) - x))
                moved = True
                break
        if not moved:                                    # nahtlos an die vorige anschließen (wirkt wie eine Einstellung)
            a = picks[t - 1] if t == i else picks[t + 1]
            if t == i:
                x = a["start"] + a["L"] * a["speed"]
            else:
                x = a["start"] - p["L"] * p["speed"]
            dur = float(p["c"].get("dur") or 0)
            w = p["L"] * p["speed"]
            others = [q for k, q in enumerate(picks) if k not in (t, i - 1 if t == i else i) and q["path"] == p["path"]]
            if 0.1 <= x and x + w <= dur - 0.05 and not crosses(p["c"], x, w) and \
                    all(x + w <= q["start"] or x >= q["start"] + q["L"] * q["speed"] for q in others):
                picks[t] = dict(p, start=round(x, 3), need=min(max(p["need"], w + 0.1), dur - x))
                moved = True
        if not moved:
            break
        fixed += 1
    if any(bad_at(i) for i in range(1, n)):
        fixed += relabel(picks, sources, rnd, locked)
    i = 1
    while i < len(picks):                                # v2.8 letzter Ausweg: Sprung schlucken – die vorige läuft länger
        if not same_clip_jump(picks[i - 1], picks[i]) or locked(i):
            i += 1
            continue
        a_, b_ = picks[i - 1], picks[i]
        dur = float(a_["c"].get("dur") or 0)
        L = a_["L"] + b_["L"]
        w = L * a_["speed"]
        others = [q for k, q in enumerate(picks) if k not in (i - 1, i) and q["path"] == a_["path"]]
        if a_["start"] + w <= dur - 0.05 and not crosses(a_["c"], a_["start"], w) and \
                all(a_["start"] + w + 0.15 <= q["start"] or a_["start"] >= q["start"] + q["L"] * q["speed"] + 0.15 for q in others):
            picks[i - 1:i + 1] = [dict({kk: v for kk, v in a_.items() if kk not in ("mot", "cstat")}, L=round(L, 4),
                                       need=min(max(a_["need"], w + 0.15), dur - a_["start"]))]
            fixed += 1
            n = len(picks)
            continue
        i += 1
    # (2) vorwärts durch die Zeit: die Einstellungen eines Clips in Video-Reihenfolge neu legen (der Hook bleibt)
    chrono = 0
    for path in sorted({p["path"] for p in picks}):
        idx = [k for k in range(n) if picks[k]["path"] == path]
        st = [picks[k]["start"] for k in idx if not locked(k)]
        if len(st) < 2 or all(a <= b + 0.1 for a, b in zip(st, st[1:])):
            continue
        c = picks[idx[0]]["c"]
        items = [{"w": picks[k]["L"] * picks[k]["speed"], "fixed": picks[k]["start"] if locked(k) else None,
                  "glue": k > 0 and picks[k - 1]["path"] == path and not same_clip_jump(picks[k - 1], picks[k])} for k in idx]
        new = relay_clip(c, items, rnd)
        if new is None:
            continue
        act = c.get("act")
        if act:                                          # nicht in tote Stellen rutschen
            old_a = sum(window_activity(act, picks[k]["start"], max(0.5, it["w"])) for k, it in zip(idx, items))
            new_a = sum(window_activity(act, x, max(0.5, it["w"])) for x, it in zip(new, items))
            if new_a < 0.85 * old_a:
                continue
        before, snap = total_bad(), {k: picks[k] for k in idx}
        dur = float(c.get("dur") or 0)
        for k, x in zip(idx, new):
            if locked(k):
                continue
            p = picks[k]
            picks[k] = dict({kk: v for kk, v in p.items() if kk not in ("mot", "cstat")}, start=x,
                            need=min(max(p["need"], span(p)), dur - x))
        if total_bad() > before:                         # nahtlose Übergänge nicht kaputt machen
            for k in idx:
                picks[k] = snap[k]
            continue
        chrono += 1
    # (3) v2.8: Läuft ein Clip über einen Schnitt nahtlos weiter, ist das ein Schein-Schnitt (gleiches Bild, nur die Kamera
    # ruckt) – das sieht man als Fehler. Dann lieber kein Schnitt: beide werden eine Einstellung.
    merged, k = 0, 1
    while k < len(picks):
        a, b = picks[k - 1], picks[k]
        if a["path"] == b["path"] and not same_clip_jump(a, b) and abs(a["speed"] - b["speed"]) < 0.01 and \
                not locked(k) and -0.05 <= b["start"] - (a["start"] + a["L"] * a["speed"]) <= 0.25 and \
                not any(a["start"] + 0.05 < cu < b["start"] + b["L"] * b["speed"] - 0.05 for cu in a["c"].get("cuts") or ()) and \
                not (locked(k - 1) and a["L"] + b["L"] > HOOK_MAX):     # v2.14: Hook nicht über 5 s wachsen lassen
            dur = float(a["c"].get("dur") or 0)
            L = round(a["L"] + b["L"], 4)
            m = dict({kk: v for kk, v in a.items() if kk not in ("mot", "cstat")}, L=L,
                     need=min(max(a["need"], L * a["speed"] + 0.15), dur - a["start"]))
            for kk in ("intro", "hookcam"):
                if b.get(kk) and not m.get(kk):
                    m[kk] = b[kk]
            picks[k - 1:k + 1] = [m]
            merged += 1
            continue
        k += 1
    used.clear()
    for q in picks:
        used.setdefault(q["path"], []).append((q["start"], q["start"] + span(q)))
    return fixed, chrono, merged


def unique_windows(picks, sources, rnd, job=None, gap=0.3):  # noqa: C901
    """Bericht 06.12.: „es darf nicht genau die gleiche Einstellung im gleichen Clip nochmal kommen“. Jede Stelle im
    Quellmaterial wird höchstens einmal gezeigt (mit Abstand). Überschneidet sich eine Einstellung mit einer schon
    benutzten, sucht sie sich eine freie Stelle (viel Bewegung, kein harter Schnitt, nah an der alten), sonst einen
    anderen Clip. Der Hook wird zuerst verteilt – er behält immer seine Stelle."""
    used, moved, swapped, left, merged, lefts = {}, 0, 0, 0, 0, []
    gap = [gap]
    order = sorted(range(len(picks)), key=lambda i: (not picks[i].get("hook"), i))

    def span(p):
        return p["L"] * p["speed"] + 0.15

    def free(path, a, w):
        return all(a + w + gap[0] <= u0 or a >= u1 + gap[0] for u0, u1 in used.get(path, ()))

    def place(s_, p, w, near):
        dur = float(s_.get("dur") or 0)
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.15
        hi = dur - w - 0.05                              # Reserve hinter dem sichtbaren Teil ist nicht nötig
        if hi < lead:
            return None
        act = s_.get("act")
        top = (sorted(act)[int(len(act) * 0.75)] or 1.0) if act else 1.0
        edges = [lead] + [u1 + gap[0] for u0, u1 in used.get(s_["path"], ())] + [u0 - gap[0] - w for u0, u1 in used.get(s_["path"], ())]
        xs = [lead + k * 0.1 for k in range(int((hi - lead) / 0.1) + 1)] + [hi] + [e for e in edges if lead <= e <= hi] + \
             [c + 0.05 for c in s_.get("cuts") or () if lead <= c + 0.05 <= hi]
        ok = [x for x in xs if free(s_["path"], x, w) and not crosses_cut(s_, x, w)]
        if not ok:
            return None

        def waste(x):                                    # kleine Reste zwischen zwei Einstellungen sind verschenktes Material
            iv = sorted(list(used.get(s_["path"], ())) + [(x, x + w)])
            k = iv.index((x, x + w))
            lo_ = iv[k - 1][1] + gap[0] if k else lead
            hi_ = iv[k + 1][0] - gap[0] if k + 1 < len(iv) else dur - 0.05
            return sum(g for g in (x - lo_, hi_ - (x + w)) if 0.05 < g < 1.2)
        return max(ok, key=lambda x: (min(1.0, window_activity(act, x, max(0.5, w - 0.2)) / top) if act else 0.5)
                   - 0.015 * abs(x - near) - 0.35 * waste(x) + rnd.uniform(0, 0.03))
    owner = {}                                           # (pfad, start) → Index der Einstellung

    def repack(s_, extra, keep_hook=True):
        """Platz reicht, ist aber zerstückelt: alle Einstellungen dieses Clips neu verteilen (Hook bleibt stehen).
        Größte zuerst in die Abschnitte zwischen harten Schnitten, darin in der alten Reihenfolge."""
        dur = float(s_.get("dur") or 0)
        lead = min(12.0, dur * 0.03) if dur > 120 else 0.15
        mine = [j for (pth, _), j in owner.items() if pth == s_["path"]]
        fixed = [(picks[j]["start"], picks[j]["start"] + span(picks[j])) for j in mine if picks[j].get("hook") and keep_hook]
        movable = [j for j in mine if not (picks[j].get("hook") and keep_hook)] + [extra]
        bounds = sorted(set([lead, dur - 0.05] + [c for c in s_.get("cuts") or () if lead < c < dur - 0.05]))
        segs = []
        for a_, b_ in zip(bounds, bounds[1:]):
            pts = [a_, b_]
            for f0, f1 in fixed:
                if f0 < b_ and f1 > a_:
                    pts += [f0 - gap[0], f1 + gap[0]]
            pts = sorted(min(b_, max(a_, x_)) for x_ in pts)
            segs += [[pts[k], pts[k + 1], []] for k in range(0, len(pts) - 1, 2) if pts[k + 1] - pts[k] > 0.3]
        for j in sorted(movable, key=lambda j: -span(picks[j])):
            w_ = span(picks[j])
            fit = [g for g in segs if (g[1] - g[0]) - sum(span(picks[k]) + gap[0] for k in g[2]) >= w_ - 0.001]
            if not fit:
                return None
            min(fit, key=lambda g: (g[1] - g[0]) - sum(span(picks[k]) + gap[0] for k in g[2]))[2].append(j)
        out = {}
        for a_, b_, js in segs:
            js.sort(key=lambda j: picks[j]["start"])
            slack = (b_ - a_) - sum(span(picks[k]) for k in js) - gap[0] * max(0, len(js) - 1)
            x_ = a_ + slack * rnd.uniform(0.2, 0.8) if js else a_   # nicht alles an den Anfang quetschen
            for j in js:
                out[j] = round(x_, 3)
                x_ += span(picks[j]) + gap[0]
        return out

    def take(j, x):
        p_ = picks[j]
        dur = float(p_["c"].get("dur") or 0)
        picks[j] = dict(p_, start=x, need=min(max(p_["need"], span(p_)), dur - x))
    for i in order:
        p = picks[i]
        w = span(p)
        if free(p["path"], p["start"], w):
            used.setdefault(p["path"], []).append((p["start"], p["start"] + w))
            owner[(p["path"], p["start"])] = i
            continue
        x = place(p["c"], p, w, p["start"])
        rp = (repack(p["c"], i) or repack(p["c"], i, keep_hook=False)) if x is None else None
        if rp:
            for j, x_ in rp.items():
                if j != i:
                    owner.pop((picks[j]["path"], picks[j]["start"]), None)
                take(j, x_)
                if j != i:
                    owner[(picks[j]["path"], picks[j]["start"])] = j
            used[p["path"]] = [(picks[j]["start"], picks[j]["start"] + span(picks[j])) for (pth, _), j in owner.items() if pth == p["path"]]
            p = picks[i]
            moved += 1
        elif x is not None:
            picks[i] = p = dict(p, start=round(x, 3), need=min(p["need"], float(p["c"].get("dur") or 0) - x))
            moved += 1
        else:
            alt = None
            for s_ in sorted(sources, key=lambda z: -float(z.get("dur") or 0)):
                if s_ is p["c"] or float(s_.get("dur") or 0) < w + 0.5:
                    continue
                x = place(s_, p, w, 0.0)
                if x is not None:
                    alt = (s_, x)
                    break
                old = picks[i]                           # zerstückelt? Probehalber dorthin umziehen und neu verteilen
                picks[i] = dict(p, c=s_, path=s_["path"])
                rp = repack(s_, i)
                picks[i] = old
                if rp:
                    alt = (s_, rp)
                    break
            if alt:
                s_, x = alt
                rp = x if isinstance(x, dict) else {i: x}
                picks[i] = dict({k: v for k, v in p.items() if k not in ("mot", "cstat")}, c=s_, path=s_["path"])
                for j, x_ in rp.items():
                    if j != i:
                        owner.pop((picks[j]["path"], picks[j]["start"]), None)
                    take(j, round(x_, 3))
                    if j != i:
                        owner[(picks[j]["path"], picks[j]["start"])] = j
                used[s_["path"]] = [(picks[j]["start"], picks[j]["start"] + span(picks[j])) for (pth, _), j in owner.items() if pth == s_["path"]]
                p = picks[i]
                swapped += 1
            else:
                slow = None                              # letzter Ausweg: etwas langsamer abspielen, braucht weniger Material
                for f in (0.85, 0.75, 0.65):
                    q = dict(p, speed=round(max(0.5, p["speed"] * f), 3))
                    for s_ in [p["c"]] + [z for z in sources if z is not p["c"]]:
                        x = place(s_, q, span(q), p["start"] if s_ is p["c"] else 0.0)
                        if x is not None:
                            slow = (s_, q, x)
                            break
                    if slow:
                        break
                if slow:
                    s_, q, x = slow
                    picks[i] = p = dict({k: v for k, v in q.items() if k not in ("mot", "cstat")}, c=s_, path=s_["path"], start=round(x, 3),
                                        need=min(max(q["need"], span(q)), float(s_.get("dur") or 0) - x))
                    w = span(p)
                    moved += 1
                else:
                    lefts.append(i)
                    continue
        used.setdefault(p["path"], []).append((p["start"], p["start"] + w))
        owner[(p["path"], p["start"])] = i
    gap[0] = 0.0                                        # knapp: direkt anschließend weiterlaufen ist okay (wie nach einem Zwischenschnitt)
    for i in list(lefts):
        p = picks[i]
        for f in (1.0, 0.85, 0.7, 0.55):
            q = dict(p, speed=round(max(0.5, p["speed"] * f), 3))
            hit = next(((s_, x) for s_ in [p["c"]] + [z for z in sources if z is not p["c"]]
                        for x in [place(s_, q, span(q), p["start"])] if x is not None), None)
            if hit:
                s_, x = hit
                picks[i] = p = dict({k: v for k, v in q.items() if k not in ("mot", "cstat")}, c=s_, path=s_["path"], start=round(x, 3),
                                    need=min(max(q["need"], span(q)), float(s_.get("dur") or 0) - x))
                used.setdefault(s_["path"], []).append((p["start"], p["start"] + span(p)))
                lefts.remove(i)
                moved += 1
                break
    packed = None
    if lefts:                                            # zerstückelt statt zu wenig Material: alles neu verteilen
        snap = [dict(p) for p in picks]
        packed = pack_all(picks, sources, rnd)
        if packed is None:
            picks[:] = snap
        else:
            lefts = []
            used = {}
            for p in picks:
                used.setdefault(p["path"], []).append((p["start"], p["start"] + span(p)))
    for i in sorted(lefts, reverse=True):               # gar kein Platz: Schnitt weglassen, Nachbar läuft einfach länger
        p, done = picks[i], False
        for j, back in ((i - 1, False), (i + 1, True)):
            if not 0 <= j < len(picks) or j in lefts:
                continue
            q = picks[j]
            if (q.get("hook") or q.get("hookat") or p.get("hook") or p.get("hookat")) and q["L"] + p["L"] > HOOK_MAX:
                continue                                 # v2.14: Bericht 08.12. „Hook 7.7 s“ – lieber der andere Nachbar
            ext = p["L"] * q["speed"]
            a0 = q["start"] - ext if back else q["start"]
            w2 = span(q) + ext
            dur = float(q["c"].get("dur") or 0)
            others = [(u0, u1) for u0, u1 in used.get(q["path"], ()) if abs(u0 - q["start"]) > 0.001]
            if a0 >= 0.1 and a0 + w2 <= dur - 0.05 and not crosses_cut(q["c"], a0, w2) and \
                    all(a0 + w2 + gap[0] <= u0 or a0 >= u1 + gap[0] for u0, u1 in others):
                used[q["path"]] = others + [(a0, a0 + w2)]
                picks[j] = dict(q, L=round(q["L"] + p["L"], 4), start=round(a0, 3), need=min(dur - a0, q["need"] + ext))
                for k in ("hookat", "intro", "hookcam"):
                    if p.get(k) and not picks[j].get(k):
                        picks[j][k] = p[k]
                del picks[i]
                merged += 1
                done = True
                break
        if not done:
            left += 1
    fixed_n, chrono, glued = keep_sequence(picks, sources, rnd, span, place, crosses_cut, used)
    merged += glued
    if job and (moved or swapped or left or merged or packed is not None or fixed_n):
        bits = (["%d an eine freie Stelle verschoben" % moved] if moved and packed is None else []) + \
               (["alle Einstellungen neu verteilt" + (", %d etwas langsamer" % packed if packed else "")] if packed is not None else []) + \
               (["%d aus einem anderen Clip" % swapped] if swapped else []) + \
               (["%d Schnitt%s weggelassen (Nachbar läuft länger)" % (merged, "" if merged == 1 else "e")] if merged else []) + \
               (["%d ließ sich nicht trennen – mehr oder längere Clips helfen" % left] if left else []) + \
               (["Clips wechseln sich ab (%d× nachgebessert)" % fixed_n] if fixed_n else [])
        job.say("  Keine Stelle doppelt: " + " · ".join(bits))
    return picks


# v2.2: Der Anfang darf nicht bei jedem Video gleich sein (sonst merkt man sofort das Programm). Mehrere Arten
# zu starten + Hook-Kamera, gewichtet zufällig; was in den letzten Videos dran war, wird seltener (intros.json).
INTROS = {"hold_move": ("Langer Hook + Kamera-Übergang", 2.5), "hold_cut": ("Langer Hook + harter Schnitt", 2.0),
          "short": ("Kurzer Hook", 2.0), "cold": ("Kaltstart: schnelle Schnitte, dann Hook", 2.0),
          "build": ("Ohne Hook, direkt im Takt", 1.2)}
HOOK_CAMS = {"push": ("fährt langsam rein", 3.0), "pull": ("zieht langsam raus", 2.0),
             "drift": ("gleitet seitlich", 2.0), "still": ("steht ruhig", 1.2)}
INTRO_MEM = os.path.join(HOME, "intros.json")


def intro_memory():
    m = load_json(INTRO_MEM, [])
    return m if isinstance(m, list) else []


def remember_intro(entry):
    m = intro_memory()[-19:] + [entry]
    try:
        save_json(INTRO_MEM, m)
    except Exception:
        pass


def fresh_weight(key, base, field, mem):
    """Basisgewicht, aber seltener, wenn es eben erst dran war."""
    last = [x.get(field) for x in mem[-3:]]
    if last and last[-1] == key:
        return base * 0.12
    return base * (0.5 if key in last else 1.0)


def pick_intro(rnd, total, style, nsrc=3):
    mem = intro_memory()
    kinds = [k for k in INTROS
             if not (k == "cold" and (total < 12 or style in ("calm", "flow", "slow") or nsrc < 2))
             and not (k in ("hold_move", "hold_cut") and total < 9)]
    base = {k: INTROS[k][1] * (1.6 if k == "cold" and style in ("fast", "burst", "hook") else 1.0) for k in kinds}
    try:
        tab = perf_table()                               # echte Zahlen: was bei deinem Publikum lief, kommt öfter
    except Exception:
        tab = {}
    kind = rnd.choices(kinds, [fresh_weight(k, base[k], "intro", mem) * perf_factor("Anfang", INTROS[k][0], tab) for k in kinds])[0]
    cams = list(HOOK_CAMS)
    cam = rnd.choices(cams, [fresh_weight(k, HOOK_CAMS[k][1], "cam", mem) * perf_factor("Hook-Kamera", HOOK_CAMS[k][0], tab) for k in cams])[0]
    return {"kind": kind, "cam": cam}


HOOK_MAX = 5.0       # v2.14: so lang darf der Hook nach dem Zusammenlegen höchstens werden (geplant: ≤ 4,8 s)


def shape_intro(lens, bar, intro, rnd, drop=0):
    """Längen am Anfang je nach Intro umbauen. Rückgabe: (neue Längen, Index der Hook-Einstellung oder None).
    Die Schnitte danach bleiben, wo sie waren (sie liegen ja schon auf dem Takt)."""
    kind = (intro or {}).get("kind") or "hold_move"
    total = sum(lens)
    if len(lens) < 3 or total < 8 or kind == "build":
        return list(lens), (0 if kind == "build" else None)
    beat = bar / 4.0
    pick = lambda opts, lo, hi, dflt: rnd.choice([k * bar for k in opts if lo <= k * bar <= hi] or [dflt])
    if kind in ("hold_move", "hold_cut"):
        prefix, at = [pick((1, 1.5, 2, 3), 2.4, 4.8, min(4.6, 2 * bar))], 0   # v2.13: max 4,8 s (vorher 7,2 – bei 81 BPM 6,3 s Hook)
    elif kind == "short":
        prefix, at = [pick((0.5, 1), 1.3, 3.4, bar)], 0
    else:                                                # Kaltstart: 2–4 schnelle Bilder auf den Schlägen, dann der Hook
        unit = beat * (2 if beat < 0.42 else 1)
        quick = [u * unit for u in rnd.choice([[1, 1, 2], [2, 1, 1], [1, 1, 1, 1], [2, 2], [1, 2, 1]])]
        prefix = quick + [pick((1, 1.5, 2), 2.2, 4.8, min(4.6, 2 * bar))]
        at = len(quick)
    T0 = sum(prefix)
    if T0 > total - 2.0 or (drop and drop < T0 + 0.5):
        return list(lens), 0                             # passt nicht (zu kurz / Drop zu früh) → wie gehabt
    cuts, acc = [], 0.0
    for x in lens[:-1]:
        acc += x
        cuts.append(acc)
    rest = [c for c in cuts if c > T0 + 0.45]
    pts = [T0] + rest + [total]
    return prefix + [pts[i + 1] - pts[i] for i in range(len(pts) - 1)], at


def say_intro(job, picks):
    h = next((i for i, p in enumerate(picks[:6]) if p.get("hookat")), None)
    if h is None or len(picks) < 2:
        return
    p = picks[h]
    txt = "  Anfang: %s" % INTROS.get(p.get("intro"), ("?",))[0]
    if p.get("hook"):
        txt += " · Hook %.1f s, Kamera %s (%s)%s" % (p["L"], HOOK_CAMS.get(p.get("hookcam"), ("?",))[0], p["c"]["term"],
                                                       " · Bild-Ästhetik %.2f" % p["aesth"] if p.get("aesth") is not None else "")
    job.say(txt)


def mark_intro(picks, at, intro):
    """Merkt sich am Clip, wo der Hook sitzt und wie der Anfang gebaut ist (steht so auch im Rezept)."""
    if at is not None and 0 <= at < len(picks):
        picks[at] = dict(picks[at], hookat=True, intro=(intro or {}).get("kind") or "hold_move",
                         hookcam=(intro or {}).get("cam") or "push")
    return picks


# v2.13 – Bericht 07.12. 01:43: „der lässt eiskalt ein Video nach dem anderen ein paar Sekunden laufen – das ist nicht mal
# cutten“. Gemessen: „Normal“ hatte im Schnitt 3–5 s pro Einstellung (bei 62 BPM 5 s), weil in TAKTEN gerechnet wurde (2 Takte
# bei 81 BPM = 5,9 s); „Hart“ 0,5–0,8 s, dazwischen nichts. Jetzt: Puls = Schlag (oder 2 Schläge bei schnellen Songs), so dass
# er 0,55–1,15 s lang ist → Normal ≈ 1,5–2 s, Weich ≈ 3 s, Hart ≈ 1 s, egal wie schnell der Song ist. Geschnitten wird in
# Phrasen von 8 Pulsen mit Mustern, wie Cutter sie benutzen (Halten → Aufbauen, schneller werden in die nächste Phrase,
# Salven). Muster wiederholen sich nicht direkt; vor dem Drop wird beschleunigt, auf dem Drop gehalten.
PHRASES = {
    "mid": [([2, 2, 2, 2], 3.0), ([4, 2, 2], 2.0), ([2, 2, 4], 2.0), ([1, 1, 2, 2, 2], 2.0), ([2, 2, 2, 1, 1], 2.5),
            ([3, 3, 2], 1.5), ([2, 1, 1, 4], 1.5), ([4, 4], 0.6), ([2, 2, 1, 1, 1, 1], 1.0), ([3, 1, 2, 2], 1.0)],
    "flow": [([4, 4], 3.0), ([5, 3], 1.0), ([4, 2, 2], 1.5), ([2, 2, 4], 1.5), ([6, 2], 1.0), ([3, 5], 0.8), ([4, 3, 1], 0.6)],
    "burst": [([1, 1, 1, 1, 2, 2], 2.0), ([2, 1, 1, 2, 1, 1], 2.5), ([2, 2, 1, 1, 1, 1], 2.0), ([1, 1, 2, 1, 1, 2], 1.5),
              ([4, 1, 1, 1, 1], 1.0), ([0.5, 0.5, 0.5, 0.5, 1, 1, 2, 2], 0.8), ([2, 2, 2, 0.5, 0.5, 0.5, 0.5], 0.8),
              ([1, 1, 1, 1, 1, 1, 1, 1], 0.7)],
}
PHRASE_ACCEL = {"mid": ([2, 2, 2, 1, 1], [2, 2, 1, 1, 1, 1], [4, 2, 1, 1]), "flow": ([4, 2, 2], [6, 1, 1]),
                "burst": ([2, 2, 2, 0.5, 0.5, 0.5, 0.5], [1, 1, 1, 1, 0.5, 0.5, 0.5, 0.5, 1, 1])}
PHRASE_HOLD = {"mid": ([4, 2, 2], [4, 4], [3, 1, 2, 2]), "flow": ([6, 2], [5, 3]), "burst": ([4, 1, 1, 1, 1], [2, 2, 1, 1, 1, 1])}
SHOT_MAX = 5.5      # v2.14: längste geplante Einstellung (Sekunden)
ASL_TARGET = {"mid": 1.8, "flow": 3.2, "burst": 1.1}


def pulse_len(bpm):
    """Schnitt-Puls in Sekunden: ein Schlag, bei schnellen Songs zwei (immer auf dem Takt, aber 0,55–1,15 s lang)."""
    b = 60.0 / (bpm if bpm and bpm > 0 else 120)
    k = 1.0
    while b * k < 0.55:
        k *= 2
    while b * k > 1.15 and k > 0.5:
        k /= 2
    return b * k


def phrase_lengths(total, bpm, style, rnd, drop=0):
    """Einstellungslängen in Phrasen à 8 Pulsen (siehe PHRASES). Gesamtlänge stimmt genau, Drop liegt auf einem Schnitt."""
    st = style if style in PHRASES else "mid"
    P = pulse_len(bpm)
    pats, w = [x[0] for x in PHRASES[st]], [x[1] for x in PHRASES[st]]
    secs = [total]
    if drop and 2 * P < drop < total - 2 * P:
        d = round(drop / P) * P
        secs = [d, total - d]
    out, last = [], None
    for si, sec in enumerate(secs):
        n = sec / P                                       # Pulse in diesem Abschnitt (der Rest landet im letzten Schnitt)
        got, k = 0.0, 0
        while got < n - 0.25:
            left = n - got
            if si == 1 and k == 0:
                pat = list(rnd.choice(PHRASE_HOLD[st]))   # auf dem Drop: erst mal stehen lassen
            elif left <= 8.01 and len(secs) == 2 and si == 0 and n >= 6:
                pat = list(rnd.choice(PHRASE_ACCEL[st]))  # in den Drop hinein schneller werden
            else:
                cand = [(p_, w_) for p_, w_ in zip(pats, w) if p_ != last] or list(zip(pats, w))
                pat = list(rnd.choices([c[0] for c in cand], [c[1] for c in cand])[0])
            last = pat
            if sum(pat) > left:                           # letzte, angeschnittene Phrase: hinten abschneiden
                if left < 8 and len(secs) == 2 and si == 0:
                    acc, keep = 0.0, []                   # vor dem Drop das ENDE behalten (die Beschleunigung)
                    for x in reversed(pat):
                        if acc + x > left + 0.01:
                            break
                        keep.insert(0, x)
                        acc += x
                    if left - acc > 0.25:
                        keep.insert(0, left - acc)
                    pat = keep or [left]
                else:
                    keep, acc = [], 0.0
                    for x in pat:
                        if acc + x > left + 0.01:
                            break
                        keep.append(x)
                        acc += x
                    if left - acc > 0.25:
                        keep.append(left - acc)
                    pat = keep or [left]
            for x in pat:                                 # v2.14: keine Einstellung über ~5,5 s (8 Pulse = bis 9 s)
                while x * P > SHOT_MAX and x >= 2:
                    h_ = math.ceil(x / 2.0)
                    out.append(h_ * P)
                    x -= h_
                out.append(x * P)
            got += sum(pat)
            k += 1
        if out:
            out[-1] += sum(secs[:si + 1]) - sum(out)      # Rundung: Abschnitt endet genau auf dem Drop / am Ende
    while len(out) > 1 and out[-1] < 0.3:
        out[-2] += out.pop()
    return [round(x, 4) for x in out if x > 0.01]


# v2.19 – Bericht 10.12.: „wenn ich Clip 1 und 2 auswähle, soll er mit Clip 1 anfangen – das ist meistens, was ich zuerst sage“
# und „am liebsten erkennt er, was im Bild ist, und passt es an den Text an“. Jeder Clip bekommt Wünsche `wish` =
# [(von, bis, stärke)] in Video-Zeit; der Schnittplan nimmt dort bevorzugt diesen Clip (plan_phrase/plan_picks), der Hook
# auch (choose_hook), plan_score belohnt Treffer, match_order tauscht sie nicht weg.
# Text → Bild: Wörter werden ins Englische übersetzt (LYRIC_EN, CLIP versteht kein Deutsch – „Handy“ landete beim Auto),
# dann mit CLIP gegen den Suchbegriff des Clips (stärkstes Signal, gemessen: richtiger Begriff z ≈ 2,7–5, andere ≈ 0,5–1,9)
# und gegen Bilder aus dem Clip verglichen (je Clip gegen IDEA_VOCAB normiert – sonst gewinnt immer derselbe Clip).
LYRIC_EN = {
    "handy": "phone", "handys": "phone", "telefon": "phone", "iphone": "phone", "smartphone": "phone", "phone": "phone",
    "geld": "money", "guap": "money", "cash": "money", "kohle": "money", "knete": "money", "para": "money", "racks": "money",
    "bands": "money", "scheine": "money", "euro": "money", "euros": "money", "money": "money", "patte": "money", "flous": "money",
    "auto": "car", "autos": "car", "wagen": "car", "karre": "car", "benz": "car", "mercedes": "car", "bmw": "car", "audi": "car",
    "porsche": "sports car", "lambo": "sports car", "ferrari": "sports car", "bentley": "luxury car", "rolls": "luxury car",
    "maybach": "luxury car", "car": "car", "whip": "car", "lane": "highway", "autobahn": "highway", "highway": "highway",
    "rennen": "race", "race": "race", "racing": "race", "drift": "drift", "motorrad": "motorcycle", "bike": "motorcycle",
    "himmel": "sky", "sky": "sky", "stern": "star", "sterne": "stars", "star": "star", "stars": "stars", "mond": "moon",
    "moon": "moon", "sonne": "sun", "sun": "sun", "sonnenuntergang": "sunset", "sunset": "sunset", "wolke": "cloud",
    "wolken": "clouds", "regen": "rain", "rain": "rain", "gewitter": "lightning", "blitz": "lightning", "sturm": "storm",
    "polarlicht": "aurora", "nordlicht": "aurora", "polarisierst": "aurora", "meer": "ocean", "ozean": "ocean", "ocean": "ocean",
    "see": "lake", "wasser": "water", "water": "water", "welle": "wave", "wellen": "waves", "strand": "beach", "beach": "beach",
    "insel": "island", "palme": "palm tree", "palmen": "palm trees", "pool": "pool", "feuer": "fire", "fire": "fire",
    "flamme": "flame", "flammen": "flames", "rauch": "smoke", "smoke": "smoke", "nebel": "fog", "schnee": "snow", "snow": "snow",
    "eis": "ice", "berg": "mountain", "berge": "mountains", "wald": "forest", "baum": "tree", "blume": "flower",
    "blumen": "flowers", "rose": "rose", "rosen": "roses", "wüste": "desert", "nacht": "night", "night": "night",
    "stadt": "city", "city": "city", "straße": "street", "strasse": "street", "street": "street", "brücke": "bridge",
    "bridge": "bridge", "hood": "street", "block": "street", "club": "club", "party": "party", "bühne": "stage",
    "tanzen": "dancing", "tanz": "dance", "dance": "dance", "herz": "heart", "heart": "heart", "kuss": "kiss", "kiss": "kiss",
    "tränen": "tears", "träne": "tear", "blut": "blood", "augen": "eyes", "auge": "eye", "eyes": "eyes", "lippen": "lips",
    "haare": "hair", "hair": "hair", "gesicht": "face", "hand": "hand", "hände": "hands", "mädchen": "girl", "girl": "girl",
    "baby": "girl", "frau": "woman", "bh": "lingerie", "dessous": "lingerie", "kleid": "dress", "gold": "gold",
    "kette": "gold chain", "chain": "gold chain", "uhr": "watch", "rolex": "luxury watch", "diamant": "diamond",
    "diamanten": "diamonds", "diamond": "diamond", "diamonds": "diamonds", "ice": "diamonds", "schmuck": "jewelry",
    "ring": "ring", "safe": "safe", "tresor": "safe", "champagner": "champagne", "flasche": "bottle", "wein": "wine",
    "lean": "purple drink", "becher": "cup", "zigarette": "cigarette", "kippe": "cigarette", "joint": "smoke", "weed": "weed",
    "flugzeug": "airplane", "jet": "private jet", "privatjet": "private jet", "boot": "boat", "yacht": "yacht",
    "zug": "train", "bahn": "train", "train": "train", "hund": "dog", "dog": "dog", "katze": "cat", "pferd": "horse",
    "vogel": "bird", "vögel": "birds", "fisch": "fish", "hai": "shark", "löwe": "lion", "tiger": "tiger", "wolf": "wolf",
    "schlange": "snake", "snake": "snake", "hirsch": "deer", "reh": "deer", "ball": "ball", "fußball": "soccer",
    "fussball": "soccer", "basketball": "basketball", "skate": "skateboard", "longboard": "skateboard", "gym": "gym",
    "schuhe": "sneakers", "sneaker": "sneakers", "sneakers": "sneakers", "spiegel": "mirror", "kamera": "camera",
    "fernseher": "television", "laptop": "laptop", "macbook": "laptop", "computer": "computer", "kerze": "candle",
    "licht": "light", "lichter": "lights", "neon": "neon lights", "laser": "laser", "tempel": "temple", "kirche": "church",
    "haus": "house", "villa": "villa", "penthouse": "penthouse", "fenster": "window", "bett": "bed", "dach": "rooftop",
}


def _word_set(text):
    return [w.replace("*", "") for w in re.findall(r"[a-zäöüß*]+", str(text or "").lower()) if len(w.replace("*", "")) >= 2]


_WISH_BASE = {}


def _clip_wish_scores(sources, queries):
    """CLIP: pro Anfrage (englisches Bildwort) und Clip ein z-Wert = Begriff + 0,6 × Bild, je Clip gegen IDEA_VOCAB normiert.
    → {anfrage: [z je Clip]} oder None ohne Bild-KI."""
    m = clip_ready()
    if not m or not queries:
        return None
    try:
        with _CLIP_LOCK:
            B = m.texts(["a photo of a %s" % v for v in IDEA_VOCAB])
            T = m.texts(["a photo of a %s" % (s_.get("term") or "thing") for s_ in sources])
            ims = []
            for s_ in sources:
                key = (s_.get("path"), round(float(s_.get("dur") or 0), 1))
                if key not in _WISH_BASE:
                    d = float(s_.get("dur") or 0)
                    fr = [f for f in clip_frames(s_["path"], [d * q for q in (0.15, 0.35, 0.55, 0.75)], s_.get("crop")) if f is not None]
                    e = m.images(fr).mean(0) if fr else None
                    _WISH_BASE[key] = None if e is None else e / e.norm()
                ims.append(_WISH_BASE[key])
            Q = m.texts(["a photo of a %s" % q for q in queries])

            def z(E):
                bb = E @ B.T
                return ((E @ Q.T) - bb.mean(1, keepdim=True)) / bb.std(1, keepdim=True)
            zt = z(T)                                    # Clips × Anfragen
            out = {}
            ok = [i for i, e in enumerate(ims) if e is not None]
            zi = z(m.torch.stack([ims[i] for i in ok])) if ok else None
            for qi, q in enumerate(queries):
                row = []
                for ci in range(len(sources)):
                    v = float(zt[ci, qi])
                    if zi is not None and ci in ok:
                        v += 0.6 * float(zi[ok.index(ci), qi])
                    row.append(v)
                out[q] = row
            return out
    except Exception as e:
        logline("Text ↔ Bild: %r" % e)
        return None


def set_wishes(sources, caps, first=True):
    """Wünsche an die Clips hängen (siehe oben). caps = [(text, von, bis)] in Video-Zeit. → Liste (zeile, clip) fürs Log."""
    for s_ in sources:
        s_["wish"] = []
        s_.pop("first", None)
    if len(sources) < 2:
        return []
    if first:                                            # Anfang = dein erster Clip (Reihenfolge der Auswahl)
        sources[0]["wish"].append((0.0, 0.01, 1.0))
        sources[0]["first"] = True                       # v2.23: hat am Anfang Vorrang vor Textzeilen-Wünschen
    lines = [(t, a, e, [LYRIC_EN[w] for w in _word_set(t) if w in LYRIC_EN]) for t, a, e in caps or []]
    tw = [set(_word_set(s_.get("term"))) for s_ in sources]
    sc = _clip_wish_scores(sources, sorted({q for *_, qs in lines for q in qs}))
    hits = []
    for t, a, e, qs in lines:
        best = None
        for w in _word_set(t):                           # Wort steht wörtlich im Suchbegriff („Longboard“, „Bentley“)
            if len(w) >= 4:
                ks = [i for i, ws in enumerate(tw) if any(x.startswith(w) or w.startswith(x) for x in ws if len(x) >= 4)]
                if len(ks) == 1:
                    best = (9.0, ks[0])
        for q in qs:
            if sc:
                row = sc[q]
                o = sorted(range(len(row)), key=lambda i: -row[i])
                if row[o[0]] >= 2.4 and row[o[0]] - row[o[1]] >= 0.9 and (best is None or row[o[0]] > best[0]):
                    best = (row[o[0]], o[0])
            else:                                        # ohne Bild-KI: Übersetzung steckt im Suchbegriff („phone“ ⊂ „smartphone“)
                ks = [i for i, ws in enumerate(tw) if any(q.split()[-1] in x for x in ws)]
                if len(ks) == 1 and best is None:
                    best = (5.0, ks[0])
        if best:
            sources[best[1]]["wish"].append((a, e, 0.85))
            hits.append((t, sources[best[1]].get("term") or "?"))
    return hits


def say_wishes(job, sources, hits, first):
    if len(sources) < 2:
        return
    if first:
        job.say("  Anfang mit deinem ersten Clip (%s)" % (sources[0].get("term") or "Clip 1"))
    if hits:
        job.say("  Text ↔ Bild: " + " · ".join("„%s“ → %s" % (t[:28], c) for t, c in hits[:6]) + (" …" if len(hits) > 6 else ""))


def wish_of(s_, T, L):
    """Wie sehr soll Clip s_ im Zeitraum T … T+L laufen? 0 … 1 (Anteil des kürzeren Stücks × Stärke)."""
    best = 0.0
    for a, b, w in s_.get("wish") or ():
        ov = min(b, T + L) - max(a, T)
        if ov > 0:
            best = max(best, w * min(1.0, ov / max(0.01, min(b - a, L))))
    return best


def wish_score(picks):
    """Für plan_score: je Einstellung +1, wenn der gewünschte Clip läuft, −1, wenn ein anderer gewünscht war."""
    cs = list({id(p["c"]): p["c"] for p in picks}.values())
    if not any(c.get("wish") for c in cs):
        return 0.0
    T, sc = 0.0, 0.0
    for p in picks:
        own = wish_of(p["c"], T, p["L"])
        other = max([wish_of(c, T, p["L"]) for c in cs if c is not p["c"]] or [0.0])
        sc += own - other
        T += p["L"]
    return sc


def mark_wished(picks):
    T = 0.0
    for p in picks:
        if wish_of(p["c"], T, p["L"]) >= 0.5:
            p["wished"] = True
        T += p["L"]
    return picks


def hook_lengths(lengths, bar, drop=0):
    """Erste Einstellung länger halten (1–2 Takte, ca. 2–4,5 s): ein Bild, das hookt – danach baut es sich auf."""
    if len(lengths) < 3 or sum(lengths) < 8:
        return lengths
    nb = 2 if bar <= 2.3 else 1
    target = min(4.6, max(2.0, nb * bar))
    if drop and drop < target + 1.0:
        return lengths
    L = list(lengths)
    while L[0] < target - 0.05 and len(L) > 2:
        L[0] += L.pop(1)
    return L


# v2.23 – Bericht 10.12. 22:30: „die Reihenfolge und Sinnhaftigkeit – Tunnel ganz kurz, dann Medieval, so kurz, dass man nichts
# checkt, dann wieder Tunnel … so würde ein Mensch nie entscheiden“. Vorher wurde für JEDEN Takt-Schnitt neu gewürfelt, welcher Clip
# kommt (bei 3 Clips: 15 Szenenwechsel in 19 s). Jetzt zwei Ebenen wie beim Cutter: SZENEN (welcher Clip läuft, 2–4 s bei Normal,
# erster Auftritt ≥ READ_MIN, Clips in deiner Reihenfolge eingeführt, zurück nur zum am längsten nicht gesehenen) und darin der
# RHYTHMUS (die Takt-Schnitte bleiben, werden aber zu Ranschnitten im selben Clip – scene_split() beim Rendern, Zeit läuft weiter).
SCENE_LEN = {"mid": (2.0, 3.8), "flow": (3.0, 5.2), "burst": (1.3, 2.6)}
READ_MIN = 1.5           # so lange braucht ein neues Bild, bis man es versteht
SPLIT_P = {"mid": 0.55, "flow": 0.3, "burst": 0.8}


def scene_blocks(lens, at, drop, style, rnd):
    """Takt-Raster (lens) zu Szenen bündeln. → [(Länge, [innere Schnitt-Offsets])]. Kurze Anfangsbilder (cold) und der Hook
    bleiben einzeln; am Drop beginnt immer eine neue Szene, kurz davor werden Szenen kürzer (Steigerung in den Drop)."""
    lo, hi = SCENE_LEN.get(style, SCENE_LEN["mid"])
    first = (at + 1) if at is not None else 0
    out = [(L, []) for L in lens[:first]]
    cur, T = [], sum(lens[:first])
    tgt = lambda t: rnd.uniform(lo, hi) * (0.6 if drop and drop - 2.6 < t < drop - 0.05 else 1.0)
    target, t0 = None, T
    for L in lens[first:]:
        at_drop = bool(drop) and abs(T - drop) < 0.06
        if cur and (at_drop or sum(cur) >= target):
            out.append((sum(cur), cur))
            cur = []
        if not cur:
            t0 = T
            target = max(READ_MIN, tgt(t0))
        cur.append(L)
        T += L
    if cur:
        if out and sum(cur) < 0.9 and len(out) > first and not (drop and abs(t0 - drop) < 0.06):
            pl, pg = out.pop()
            cur = pg + cur if pg else [pl] + cur
        out.append((sum(cur), cur))
    res = []
    for L, parts in out:
        offs, acc = [], 0.0
        for x in parts[:-1]:
            acc += x
            offs.append(round(acc, 3))
        res.append((round(L, 4), offs))
    return res


def scene_split(picks, style, rnd):
    """Szenen auf ihren Takt-Schnitten teilen: gleiche Zeit im Clip, abwechselnd weit/nah (Ranschnitt). → (Liste, Anzahl)."""
    pr, out, n = SPLIT_P.get(style, 0.5), [], 0
    for p in picks:
        offs = p.get("grid") or []
        if not offs or p.get("hook") or p.get("hookat") or p.get("intro") or p.get("tight") is not None:
            out.append(p)
            continue
        cuts, last = [], 0.0
        for o in offs:
            if o - last >= 0.55 and p["L"] - o >= 0.55 and rnd.random() < pr:
                cuts.append(o)
                last = o
        if not cuts:
            out.append(p)
            continue
        keep = {k: v for k, v in p.items() if k not in ("mot", "cstat", "subj", "grid")}
        tight, prev, dur, sp = rnd.random() < 0.3, 0.0, float(p["c"].get("dur") or 0), p["speed"]
        for k, o in enumerate(cuts + [p["L"]]):
            st = round(p["start"] + prev * sp, 3)
            L = round(o - prev, 3)
            q = dict(keep, L=L, start=st, need=round(min(L * sp + 0.3, max(0.3, dur - st)), 3), tight=tight)
            if k:
                q["punch"] = True
            out.append(q)
            tight, prev = not tight, o
        n += len(cuts)
    return out, n


def plan_phrase(sources, total, bpm, slowmo, rnd, intro=None, drop=0, style="mid"):
    """Für 2–4 Clips: ruhige, musikalische Montage. Schnitte auf Taktgrenzen (meist 2 Takte),
    Clips wechseln sich ab und laufen dabei weiter statt wild zu springen – wirkt wie von Hand geschnitten."""
    bar = 4 * 60.0 / (bpm if bpm and bpm > 0 else 120)
    lens = phrase_lengths(total, bpm, style, rnd, drop)  # v2.13: Puls statt Takt (vorher 2 Takte = bei 81 BPM 5,9 s)
    lens, at = shape_intro(lens, bar, intro, rnd, drop)
    order = sorted(sources, key=lambda x: -float(x.get("dur") or 0))
    for s in order:
        s["pos"], s["usedw"] = None, []
    # v2.8: Wenig Material (Bericht 20:16: 10 s + 16 s für 20,6 s) → EIN Tempo für alles, leicht langsamer. Vorher wurden
    # einzelne Einstellungen zufällig bis ×0,55 gebremst, damit alles reinpasst – das wirkte zusammengeschustert.
    mat = sum(max(0.0, float(x.get("dur") or 0) - 0.6) for x in order) or 1.0
    uni = 1.0
    if slowmo and total / mat > 0.55:
        uni = max(0.75, min(1.0, round(0.65 * mat / total / 0.05) * 0.05))
    picks, prev, T = [], None, 0.0
    solo = at if at is not None and (intro or {}).get("kind") != "build" else None   # „ohne Hook“: von Anfang an bündeln
    blocks = scene_blocks([x for x in lens if x > 0.05], solo, drop, style, rnd)   # v2.23: Szenen statt Einzelschnitte
    first = (solo + 1) if solo is not None else 0
    seen, intro_q = {}, [x for x in sources]            # Einführen in deiner Reihenfolge (Clip 1 zuerst)
    for bi, (L, offs) in enumerate(blocks):
        pool = [x for x in order if x is not prev] or order
        if bi == 0 and any(x.get("first") for x in pool):     # v2.23: Clip 1 macht immer den Anfang
            pool = [x for x in pool if x.get("first")]
        fresh = [x for x in intro_q if x in pool and id(x) not in seen]
        if bi >= first and fresh and (L >= READ_MIN - 0.05 or len(seen) < 1) and \
                not any(wish_of(x, T, L) >= 0.5 for x in pool if x not in fresh):
            s = fresh[0]                                 # noch nicht gezeigt → jetzt einführen
        elif len(pool) == 1:
            s = pool[0]
        else:                                            # zurück zum am längsten nicht gesehenen (mit etwas Zufall + Wünschen)
            if L < READ_MIN - 0.05 and bi >= first:      # kurze Szene: nur Bekanntes, nichts Neues einführen
                pool = [x for x in pool if id(x) in seen] or pool
            left = [max(0.5, float(x.get("dur") or 0) - (x["pos"] or 0)) for x in pool]
            age = [bi - seen.get(id(x), -3) for x in pool]
            s = rnd.choices(pool, [(a ** 2) * min(1.0, lf / 3.0) * rnd.uniform(0.8, 1.25) * (1 + 30 * wish_of(x, T, L))
                                   for a, lf, x in zip(age, left, pool)])[0]
        seen[id(s)] = bi
        T += L
        prev = s
        speed = uni if uni < 1.0 else (0.8 if slowmo and style != "burst" and L >= 2.5 and rnd.random() < 0.25 else 1.0)
        need = L * speed + 0.6
        if need > s["dur"] - 0.2:
            speed = max(0.6, (s["dur"] - 0.8) / L)
            need = L * speed + 0.4
        st = s["pos"]
        if st is None or st + need > s["dur"] - 0.2 or crosses_cut(s, st, need):
            st = best_start(s, need, rnd, s["usedw"])     # Anfang bzw. neuer Abschnitt mit viel Bewegung
        st = max(0.0, min(st, s["dur"] - need - 0.1))
        s["usedw"].append(st)
        s["pos"] = st + L * speed                       # nächstes Mal geht's dort weiter
        q = {"c": s, "L": round(L, 3), "speed": speed, "need": need, "path": s["path"], "start": st, "phrase": True, "scene": True}
        if offs:
            q["grid"] = offs
        picks.append(q)
    return mark_intro(picks, (min(at, len(picks) - 1) if at is not None else None), intro)


def plan_picks(sources, total, style, bpm, slowmo, speedups, rnd, drop=0, intro=None):
    if style in ("mid", "flow", "burst") and 2 <= len(sources) <= 4:
        return plan_phrase(sources, total, bpm, slowmo, rnd, intro, drop, style)
    """Schnittfolge: zufällig springen, nie zweimal derselbe Clip direkt hintereinander,
    außer als bewusster Rücksprung (Stotterer)."""
    for s in sources:
        s["last"], s["usedw"] = None, []
    rstyle = style
    if len(sources) <= 2 and style in ("mid", "fast"):
        rstyle = {"mid": "slow", "fast": "mid"}[style]   # wenig Material → weniger, längere Schnitte
    raw = (phrase_lengths(total, bpm, style, rnd, drop) if style in PHRASES      # v2.13: auch bei 1 oder 5+ Clips
           else plan_rhythm(total, rstyle, bpm, rnd, drop))
    b = 60.0 / (bpm if bpm and bpm > 0 else 120)
    cap = max(2 * 4 * b, 3.0)                     # höchstens ~2 Takte am Stück
    if style != "flow":
        r2 = []
        for x in raw:
            while x > cap + 0.01:
                r2.append(cap); x -= cap
            r2.append(x)
        raw = r2
    raw, at = shape_intro(raw, 4 * b, intro, rnd, drop) if intro else (hook_lengths(raw, 4 * b, drop), 0)
    if len(sources) == 1 and style in ("calm", "slow", "flow"):
        raw, at = [total], 0   # nur ein Clip gewählt: eine durchgehende Einstellung ohne Schnitt
    cuts, acc = [0], 0.0
    for x in raw:
        acc += x
        cuts.append(int(round(acc * 30)))
    lengths = [(cuts[i + 1] - cuts[i]) / 30.0 for i in range(len(raw)) if cuts[i + 1] > cuts[i]]
    picks, prev, T = [], None, 0.0
    for L in lengths:
        T0, T = T, T + L
        # v2.7: „zeigt beim ersten Schnitt das gleiche Video ein paar Sekunden später – macht keinen Sinn, wirkt KI“.
        # Absichtliche Sprünge/Stotterer im selben Clip gibt es nur noch, wenn es nur einen Clip gibt.
        stutter = len(sources) == 1 and style != "flow" and prev is not None and prev["last"] is not None and rnd.random() < 0.12
        if stutter:
            s = prev
        else:
            pool = [x for x in sources if x is not prev] or sources
            s = rnd.choices(pool, [min(30.0, max(3.0, float(x.get("dur") or 10))) * x.get("clean", 1.0) * (1 + 30 * wish_of(x, T0, L))
                                   for x in pool])[0]   # lange Clips öfter, Abspann-Rollen seltener; v2.19: Wunsch (Clip 1, Text)
        speed = rnd.choice([0.5, 0.6, 0.75]) if slowmo and L >= 1.0 and rnd.random() < 0.4 else 1.0
        if speedups and rnd.random() < 0.2:
            speed = rnd.choice([1.6, 2.0])
        need = L * speed + 1.0
        if s["dur"] < need + 0.6:
            speed = max(0.25, (s["dur"] - 1.4) / L)
            need = L * speed + 0.9
        vis = L * speed + 0.4                # tatsächlich sichtbarer Teil (need enthält Reserve)
        if stutter and s.get("act"):
            st0 = max(0.0, min(s["last"], s["dur"] - need - 0.3))
            top = sorted(s["act"])[int(len(s["act"]) * 0.75)] or 1.0
            if window_activity(s["act"], st0, max(0.5, need - 0.9)) < 0.45 * top:
                stutter = False          # Rücksprung würde in eine tote Stelle laufen
        if stutter and crosses_cut(s, max(0.0, min(s["last"], s["dur"] - need - 0.3)), vis):
            stutter = False
        if stutter:
            start = max(0.0, min(s["last"], s["dur"] - need - 0.3))
        else:
            hi = max(0.3, s["dur"] - need - 0.3)
            cands = [rnd.uniform(0.3, hi) for _ in range(24)]
            cands += [c + 0.05 for c in s.get("cuts") or () if 0.3 <= c + 0.05 <= hi]
            act = s.get("act")
            if act:
                top = sorted(act)[int(len(act) * 0.75)] or 1.0
                capped = [min(v, top * 1.5) for v in act]      # harte Schnitte im Clip nicht überbewerten
                def score(x):
                    fresh = min(1.0, min([abs(x - u) for u in s["usedw"]] or [99]) / max(2.0, need))
                    rep = 0.45 if fresh < 0.5 else 0.0             # fast gleiche Stelle wie schon benutzt
                    return (min(1.0, window_activity(capped, x, max(0.5, need - 0.9)) / top) + 0.25 * fresh - rep
                            - (1.5 if crosses_cut(s, x, vis) else 0.0))
                start = max(cands, key=score)
            else:
                start = max(cands, key=lambda x: min([abs(x - u) for u in s["usedw"]] or [999]) - (999 if crosses_cut(s, x, vis) else 0))
            s["usedw"].append(start)
        s["last"] = start
        picks.append({"c": s, "L": L, "speed": speed, "need": need, "path": s["path"], "start": start})
        prev = s
    return mark_intro(picks, at, intro)


FX_NAMES = {"light": " · Effekte leicht", "on": " · Chaos", True: " · Chaos"}
FX_KEY = lambda c: {"light": "leicht", "on": "stark", True: "stark"}.get(c, "aus")
CUTS = {"weich": ("flow", "off"), "normal": ("mid", "light"), "hart": ("burst", "on")}
CUT_NAMES = {"weich": "Weich", "normal": "Normal", "hart": "Hart"}
MODES = {"eins": ("roh", "calm", "off"), "signature": ("vhs", "mid", "light"), "hart": ("vhs", "burst", "on"), "dreamy": ("dusk", "flow", "off")}
LOOK_NAMES = {"roh": "VHS dezent", "organic": "Super 8", "dream": "Traum", "vhs": "VHS", "film": "Film", "night": "Nacht", "dusk": "Dusk", "clean": "Clean", "mix": "Mix",
              "kino": "Kino-Print", "portrait": "Portrait-Film", "kunstlicht": "Kunstlicht 800", "bleich": "Bleichbad",
              "neonnoir": "Neon Noir", "sw": "Schwarzweiß hart", "infrarot": "Infrarot", "y2k": "Digicam 2003"}


def choose_variants(look, tempo, fx, rnd):
    """A = dein Modus. B = gleicher Schnitt, anderer Look. C = gleicher Look, anderer Schnitt bzw. andere
    Effekt-Stärke. So siehst du genau, was eine einzelne Änderung bewirkt. Gewichtet nach deinen Favoriten."""
    P = load_json(PREFS, {})

    def w(dim, key):
        sh, se = P.get(dim, {}).get(key, [0, 0])
        return (se + 1.0) / (sh + 2.0)

    chaos = {"on": "on", "light": "light"}.get(fx, 0)
    looks = [l for l in PICK_LOOKS if l != look]
    styles = [t for t in ("mid", "fast", "hook", "burst", "flow", "slow") if t != tempo]
    lk = rnd.choices(looks, [w("v_look", l) for l in looks])[0]
    if rnd.random() < 0.5:
        st, ch = rnd.choices(styles, [w("v_style", t) for t in styles])[0], chaos
    else:
        levels = [c for c in (0, "light", "on") if c != chaos]
        st, ch = tempo, rnd.choices(levels, [w("v_chaos", FX_KEY(c)) for c in levels])[0]
    return [(look, tempo, chaos, "A"), (lk, tempo, chaos, "B"), (look, st, ch, "C")]


def cut_times(picks):
    t, out = 0.0, []
    for p in picks[:-1]:
        t += p["L"]
        out.append(t)
    return out


def phrase_marks(grid, n_cuts_times):
    """Welche Schnitte liegen auf einem Taktanfang bzw. auf dem Anfang einer 4-Takt-Phrase?"""
    downs = (grid or {}).get("downs") or []
    tol = 0.14
    res = []
    for t in n_cuts_times:
        k = min(range(len(downs)), key=lambda i: abs(downs[i] - t)) if downs else -1
        on = k >= 0 and abs(downs[k] - t) <= tol
        res.append((on, on and k % 4 == 0))
    return res


EDGE_BY_LOOK = {   # Gewichte pro Look: ruhige Looks eher Unschärfe/Zoom, VHS eher Reißschwenk/Blitz
    "organic": {"whip": 3, "zoom": 2, "focus": 3, "flash": 1},
    "dream": {"focus": 4, "zoom": 3, "whip": 1, "flash": 1},
    "dusk": {"focus": 3, "zoom": 3, "whip": 2, "flash": 1},
    "film": {"whip": 3, "flash": 3, "focus": 2, "zoom": 1},
    "night": {"zoom": 3, "flash": 2, "whip": 2, "focus": 2},
    "vhs": {"whip": 3, "flash": 3, "zoom": 2, "focus": 1},
    "roh": {"whip": 3, "flash": 2, "zoom": 2, "focus": 1},
    "clean": {"whip": 3, "zoom": 3, "focus": 1, "flash": 1},
    "kino": {"whip": 3, "focus": 3, "zoom": 2, "flash": 1},
    "portrait": {"focus": 4, "zoom": 2, "whip": 2, "flash": 1},
    "kunstlicht": {"zoom": 3, "whip": 3, "flash": 2, "focus": 2},
    "bleich": {"whip": 3, "flash": 3, "zoom": 2, "focus": 1},
    "neonnoir": {"flash": 3, "zoom": 3, "whip": 2, "focus": 1},
    "sw": {"whip": 3, "flash": 3, "zoom": 2, "focus": 1},
    "infrarot": {"focus": 3, "zoom": 3, "whip": 2, "flash": 1},
    "y2k": {"whip": 3, "zoom": 3, "flash": 2, "focus": 1},
}
EDGE_DUR = {"whip": (0.17, 0.20), "zoom": (0.23, 0.30), "focus": (0.30, 0.36), "flash": (0.07, 0.22),
            "glitch": (0.10, 0.13), "punch": (0, 0.30)}


# v2.35 – Nachricht 15.12.: „die Cuts sind nice, aber hin und wieder zieht er diese Effekte rein – wenn er das bei jedem Video macht,
# ist es voll auffällig, generated shit. Ein Mensch ist dynamisch, passt es dem Takt an und variiert. Variation ist das Zauberwort.“
# Gezählt (104 Videos aus den Berichten): Blitz-Schnitt + Zoom-Durchflug = 2/3 aller Übergänge, Zoom-Punch 73 von 105 Akzenten,
# jedes 4. Video exakt dieselbe Kombination wie das davor. Jetzt bekommt jedes neue Video EINE Handschrift (wie ein Cutter, der sich
# pro Edit für ein Vokabular entscheidet und es durchzieht), gewählt mit Gedächtnis (intros.json „fx“), Effektarten der letzten zwei
# Videos werden seltener. Steht im Rezept (`_fx`, `_fxr`) → gleicher Seed = gleiches Video; alte Rezepte ohne `_fx` rendern wie bisher.
FX_HANDS = {"pur": ("Pur – nur harte Schnitte im Takt", 1.8), "druck": ("Druck – kurze Punches auf den starken Schlägen", 1.5),
            "fluss": ("Fluss – die Kamera trägt über die Schnitte", 1.5), "licht": ("Licht – Blitze und Lichtlecks", 1.1),
            "mix": ("Gemischt, sparsam", 1.0)}


def pick_hand(rnd, chaos, mem):
    keys = list(FX_HANDS)
    w = [fresh_weight(k, FX_HANDS[k][1] * (0.5 if k == "pur" and chaos else 1.0), "fx", mem) for k in keys]
    hand = rnd.choices(keys, w)[0]
    recent = sorted({k for x in mem[-2:] for k in (x.get("kinds") or [])})
    return hand, recent


def plan_transitions(picks, style, chaos, level, rnd, grid=None, look="vhs", drop=0, avoid=None, hand=None, recent=()):
    """Pro Schnitt: harter Schnitt (meistens) oder ein Kamera-Übergang (EDGE_KINDS) über den Schnitt hinweg.
    Weniger ist mehr: nur an Phrasen-Grenzen (4 Takte), aus dem Hook heraus und auf dem Drop – nie in Salven,
    nie zweimal dieselbe Art hintereinander, mindestens ~2,5 s Abstand. Rückgabe pro Schnitt i (zwischen i-1 und i):
    None oder (art, dauer_raus, dauer_rein, richtung)."""
    n = len(picks)
    trans = [None] * n
    if level == "off" or n < 2:
        return trans
    pal = dict(EDGE_BY_LOOK.get(look if look in EDGE_BY_LOOK else "vhs"))
    if chaos:
        pal["glitch"] = 3 if chaos in (True, "on") else 1
    if hand:                                             # v2.35: Vokabular der Handschrift, Kürzliches seltener
        pal = {"fluss": {"whip": 3, "focus": 3, "zoom": 1}, "licht": {"flash": 4, "focus": 1}}.get(hand, pal)
        pal = {k: v * (0.35 if k in recent else 1.0) for k, v in pal.items()}
    phrase_k = {"pur": 0.0, "druck": 0.0, "fluss": 1.25, "licht": 0.8, "mix": 0.7}.get(hand, 1.0)
    drop_k = {"pur": 0.0, "druck": 0.15, "fluss": 0.85, "licht": 0.6, "mix": 0.6}.get(hand, 0.85)
    times = cut_times(picks)
    marks = phrase_marks(grid, times)
    last_t, prev = -9.0, None
    dirs = rnd.sample(["l", "r", "l", "r", "u"], 5)
    h = next((k for k, p in enumerate(picks[:6]) if p.get("hookat")), 0)
    intro = picks[h].get("intro") or ("hold_move" if picks[h].get("hook") else None)
    for i in range(1, n):
        a, b = picks[i - 1]["L"], picks[i]["L"]
        t = times[i - 1]
        on_bar, on_phrase = marks[i - 1]
        if not grid:
            on_bar, on_phrase = min(a, b) >= 1.2, min(a, b) >= 1.2 and rnd.random() < 0.35
        at_drop = bool(drop) and abs(t - drop) < 0.2
        if min(a, b) < 0.55 or (t - last_t < 2.5 and not at_drop):
            continue
        if at_drop:
            chance, choices = drop_k, ({"zoom": 3, "flash": 3, "whip": 1} if not hand or hand in ("druck", "mix") else pal)
        elif i == h + 1 and intro == "hold_move":       # der „Swoosh“ aus dem Hook – aber nie zweimal gleich
            chance, choices = 1.0, {k: v for k, v in pal.items() if k in ("zoom", "whip", "focus", "flash") and k != avoid}
        elif i == h + 1 and intro in ("hold_cut", "build"):
            continue                                     # bewusst harter Schnitt aus dem Hook
        elif i <= h and intro == "cold":
            continue                                     # Kaltstart: schnelle harte Schnitte
        elif on_phrase:
            chance, choices = (0.65 if level == "viel" else 0.45 if style in ("flow", "calm") else 0.38) * phrase_k, pal
        elif on_bar and level == "viel" and phrase_k:
            chance, choices = 0.2 * min(1.0, phrase_k), pal
        else:
            continue
        if rnd.random() >= chance:
            continue
        cand = [(k, w) for k, w in choices.items() if k != prev] or list(choices.items())
        kind = rnd.choices([k for k, _ in cand], [w for _, w in cand])[0]
        dout, din = EDGE_DUR[kind]
        j = rnd.uniform(0.9, 1.15) if not hand else rnd.uniform(0.75, 1.3)   # nie zweimal exakt gleich lang
        dr = dirs[i % len(dirs)] if kind == "whip" else ""
        trans[i] = (kind, round(min(dout * j, 0.4 * a), 3), round(min(din * j, 0.4 * b), 3), dr)
        last_t, prev = t, kind
    return trans


RAMP_CHANCE = {"burst": 0.7, "fast": 0.65, "hook": 0.6, "mid": 0.5, "slow": 0.35, "flow": 0.3, "calm": 0.2}


def plan_ramps(picks, drop, style, chaos, rnd, grid=None, bpm=120.0):
    """Tempo-Rampen (v2.3) – der Klassiker aus Musikvideos: die Einstellung vor dem Drop wird auf den letzten
    1–2 Schlägen immer schneller und „zieht“ in den Drop; manchmal kommt die Drop-Einstellung schnell an und
    bremst auf normal ab. Länge der Rampe = ganze Schläge, damit sie mit der Musik atmet. Bei „Hart“/Chaos
    selten auch an einer späteren Phrasen-Grenze. Nie zweimal direkt hintereinander, nie bei Rückwärts-Clips."""
    n = len(picks)
    ramps = [None] * n
    if n < 2:
        return ramps
    bpm_ = (grid or {}).get("bpm") or bpm or 120.0
    beat = 60.0 / max(40.0, min(220.0, float(bpm_)))
    unit = beat * (2 if beat < 0.42 else 1)
    times = cut_times(picks)
    cands = []
    if drop:
        d = min(range(1, n), key=lambda i: abs(times[i - 1] - drop))
        if abs(times[d - 1] - drop) < 0.2:
            cands.append((d, RAMP_CHANCE.get(style, 0.45)))
    if style in ("burst", "fast") or chaos in (True, "on"):
        marks = phrase_marks(grid, times)
        late = [i for i in range(2, n) if times[i - 1] > 5 and marks[i - 1][1] and all(abs(i - c) > 2 for c, _ in cands)]
        if late:
            cands.append((rnd.choice(late), 0.35))
    for d, ch in cands:
        if rnd.random() >= ch:
            continue
        a, b = picks[d - 1], picks[d]
        R = min(unit * rnd.choice([1, 1, 2]), 0.6 * a["L"])
        if R >= 0.3 and not ramps[d - 2 if d >= 2 else 0]:
            ramps[d - 1] = ("up", round(R, 3), round(a["speed"] * rnd.uniform(2.6, 3.6), 3))
        if rnd.random() < 0.5 and b["L"] >= 0.9 and not b.get("hook"):
            R2 = min(unit * rnd.choice([1, 2]), 0.5 * b["L"])
            if R2 >= 0.3:
                ramps[d] = ("down", round(R2, 3), round(b["speed"] * rnd.uniform(2.2, 3.0), 3))
    return ramps


LEAK_COLORS = {"organic": (255, 170, 110), "dusk": (255, 110, 150), "film": (255, 150, 60), "dream": (255, 225, 190), "vhs": (255, 70, 140),
               "roh": (255, 130, 80), "night": (90, 140, 255), "clean": (255, 200, 140), "kino": (255, 160, 90),
               "portrait": (255, 190, 150), "kunstlicht": (255, 80, 60), "bleich": (240, 240, 230),
               "neonnoir": (255, 40, 200), "sw": (240, 240, 240), "infrarot": (255, 90, 160), "y2k": (180, 220, 255)}


def plan_accents(picks, trans, grid, drop, style, chaos, level, rnd, hand=None, recent=()):
    """Akzente direkt auf dem Schnitt statt Überblendung: kurzer Zoom-Punch, Licht-Leck / Blitz, Wackler.
    Nicht auf jeden Schnitt (das wirkt maschinell) – stark auf dem Drop, deutlich an Phrasen-Anfängen,
    sonst nur ab und zu. Rückgabe: [(Zeit, Art, Stärke)]."""
    if level == "off" or len(picks) < 2:
        return []
    k = 1.5 if level == "viel" else 1.0
    times = cut_times(picks)
    marks = phrase_marks(grid, times)
    if hand:
        return hand_accents(picks, trans, marks, times, grid, drop, chaos, k, rnd, hand, recent)
    acc, prev_salvo = [], False
    for i, t in enumerate(times, start=1):
        if trans[i]:
            continue
        a, b = picks[i - 1]["L"], picks[i]["L"]
        on_bar, on_phrase = marks[i - 1]
        salvo = min(a, b) < 0.6
        if drop and abs(t - drop) < 0.2:
            acc += [(t, "punch", 0.11 * k), (t, "shake", 1.0), (t, "flash", 0.3)]
        elif salvo:
            if not prev_salvo:
                acc.append((t, "punch", 0.05 * k))
            elif rnd.random() < 0.3:
                acc.append((t, "punch", 0.025 * k))
        elif on_phrase and rnd.random() < 0.6:
            acc.append((t, "punch", 0.05 * k))
            if chaos and rnd.random() < 0.5:
                acc.append((t, "flash", 0.14))
        elif (on_bar or not grid) and rnd.random() < (0.35 if level == "viel" else 0.15):
            acc.append((t, "punch", (0.03 + 0.02 * rnd.random()) * k))
        prev_salvo = salvo
    return acc


def hand_accents(picks, trans, marks, times, grid, drop, chaos, k, rnd, hand, recent):
    """v2.35: Akzente nach der Handschrift. Nur auf Takt-Akzenten (Drop, Phrasen-Anfang), Stärke jedes Mal anders,
    nie dieselbe Kombination auf dem Drop. Salven (Mini-Schnitte) bekommen nur bei „Druck“ einen Punch."""
    acc, used, prev_salvo = [], 0, False
    vary = lambda a, b: a + (b - a) * rnd.random()
    rk = lambda kind: 0.5 if kind in recent else 1.0
    for i, t in enumerate(times, start=1):
        if trans[i]:
            continue
        a, b = picks[i - 1]["L"], picks[i]["L"]
        on_bar, on_phrase = marks[i - 1]
        salvo = min(a, b) < 0.6
        if drop and abs(t - drop) < 0.2:
            if hand == "pur":
                if rnd.random() < 0.45:
                    acc.append((t, "punch", vary(0.03, 0.06) * k))
            elif hand == "druck":
                acc.append((t, "punch", vary(0.08, 0.13) * k))
                if rnd.random() < 0.5:
                    acc.append((t, "shake", vary(0.6, 1.1)))
            elif hand == "fluss":
                if rnd.random() < 0.4:
                    acc.append((t, "punch", vary(0.04, 0.07) * k))
            elif hand == "licht":
                acc.append((t, rnd.choices(["flash", "leak"], [rk("flash"), rk("leak")])[0], vary(0.22, 0.34)))
            else:
                opts = [("punch", vary(0.06, 0.11) * k), ("shake", vary(0.6, 1.0)), ("flash", vary(0.2, 0.3))]
                for kd, sv in rnd.sample(opts, rnd.choice([1, 1, 2])):
                    acc.append((t, kd, sv))
        elif hand == "druck" and salvo:
            if not prev_salvo and rnd.random() < 0.6:
                acc.append((t, "punch", vary(0.03, 0.055) * k))
        elif on_phrase and not salvo and used < 4:
            p = {"pur": 0.0, "druck": 0.6 * rk("punch"), "fluss": 0.0, "licht": 0.55, "mix": 0.3}[hand]
            if rnd.random() < p:
                if hand == "druck":
                    acc.append((t, "punch", vary(0.035, 0.07) * k))
                elif hand == "licht":
                    acc.append((t, rnd.choices(["flash", "leak"], [rk("flash"), rk("leak")])[0], vary(0.1, 0.2)))
                else:
                    kd = rnd.choices(["punch", "flash"], [rk("punch"), rk("flash") * (2 if chaos else 1)])[0]
                    acc.append((t, kd, vary(0.03, 0.05) * k if kd == "punch" else vary(0.1, 0.16)))
                used += 1
        prev_salvo = salvo
    return acc


def accent_filters(cur, acc, W, H, total, look):
    """ffmpeg-Filter für die Akzente (alles in einem Durchgang, ausgewertet pro Bild)."""
    if not acc:
        return [], cur
    fc = []
    pun = [(t, s) for t, kd, s in acc if kd == "punch"]
    shk = [(t, s) for t, kd, s in acc if kd == "shake"]
    fl = [(t, s) for t, kd, s in acc if kd == "flash"]
    lk = [(t, s) for t, kd, s in acc if kd == "leak"]
    out = cur
    if pun:
        # Punch: springt auf 1+s und federt in ~0,25 s zurück
        P = "+".join("%.3f*exp(-(t-%.3f)*11)*gte(t\\,%.3f)" % (s, t, t) for t, s in pun)
        S = "+".join("%.1f*sin(t*71)*exp(-(t-%.3f)*7)*gte(t\\,%.3f)" % (W * 0.012 * s, t, t) for t, s in shk) or "0"
        fc.append("%s%s,setsar=1[ac1]" % (out, ",".join(zoom_mid(W, H, "1+" + P, S, "0.6*(%s)" % S))))
        out = "[ac1]"
    if fl:
        B = "+".join("%.3f*exp(-(t-%.3f)*16)*gte(t\\,%.3f)" % (s, t, t) for t, s in fl)
        fc.append("%seq=brightness='%s':eval=frame[ac2]" % (out, B))
        out = "[ac2]"
    if lk:
        # Licht-Leck: weiches, warmes Licht wandert kurz durchs Bild (klein berechnet, groß gezogen)
        r, g, b = LEAK_COLORS.get(look, LEAK_COLORS["dusk"])
        I = "+".join("%.2f*exp(-pow((T-%.3f)/0.22\\,2))" % (s, t) for t, s in lk)
        G = "exp(-(pow(X/W-0.5-0.55*sin(T*1.3)\\,2)*2.2+pow(Y/H-0.35+0.25*cos(T*0.9)\\,2)*1.6))"
        en = "+".join("between(t\\,%.3f\\,%.3f)" % (t - 0.6, t + 0.6) for t, s in lk)
        fc.append("color=c=black:s=36x64:r=30:d=%.3f,format=rgb24,geq=r='min(255\\,%d*(%s)*%s)':g='min(255\\,%d*(%s)*%s)':b='min(255\\,%d*(%s)*%s)',"
                  "scale=%d:%d:flags=bilinear,setsar=1,format=gbrp[lkl]" % (total + 0.5, r, I, G, g, I, G, b, I, G, W, H))
        fc.append("%ssetsar=1,format=gbrp[lkm]" % out)
        fc.append("[lkm][lkl]blend=all_mode=screen:shortest=1:enable='%s',format=yuv420p[ac3]" % en)
        out = "[ac3]"
    return fc, out


def slim_clips(cs):
    keep = ("id", "dur", "var", "term", "src", "page", "thumb", "preview")
    return [{k: c.get(k, "") for k in keep} for c in rank([c for c in cs if c["dur"] >= 3])]


# v2.4: Begriffs-Ideen. Datamuse (englische Wortassoziationen) lieferte Unsinn („race“ → households, laps;
# „purple“ → anthers, centimeter). Jetzt: eigene Liste von Suchbegriffen, die bei Stock-Footage für Musikvideos
# wirklich gute Treffer bringen – mit Bild-KI nach Bedeutungsnähe sortiert, sonst über Themen (auch deutsche Wörter).
IDEA_THEMES = {
    "nacht": ("night nacht city stadt neon dark dunkel club street straße urban tokyo light licht",
              ["neon signs", "city lights at night", "rain on window", "night highway", "tunnel lights", "car interior at night",
               "light trails", "rooftop at night", "empty parking garage", "street lamp", "subway train", "taxi at night",
               "night drive", "skyline at night", "gas station at night", "tokyo street", "wet street reflections"]),
    "auto": ("car auto race rennen racing drift speed tempo highway autobahn street motor fahren drive lane wagen bmw porsche",
             ["drifting car", "burnout smoke", "sports car", "speedometer", "race track", "motorcycle", "drag race",
              "tire smoke", "car headlights", "supercar", "highway timelapse", "car chase", "steering wheel",
              "street racing", "night race", "exhaust flames", "car wheel spinning", "dashboard at night"]),
    "luxus": ("money geld cash rich reich gold diamond diamant luxury luxus jewelry schmuck chain kette watch uhr ice safe bling earring ohrring",
              ["money", "cash counting", "gold chain", "diamonds", "jewelry", "luxury watch", "champagne", "yacht",
               "private jet", "penthouse", "designer sneakers", "gold bars", "sparkling diamond", "earrings close up"]),
    "stimmung": ("sad traurig alone allein lonely rain regen smoke rauch fog nebel dream traum mood melancholy emotional heart herz cry",
                 ["smoke", "cigarette smoke", "fog", "rain", "lonely man", "silhouette", "slow motion water", "rain drops",
                  "foggy forest", "dark clouds", "candle flame", "empty room", "window light"]),
    "himmel": ("sky himmel star stern stars sterne space weltall galaxy moon mond sun sonne sunset cloud wolke polar aurora nordlicht",
               ["stars timelapse", "milky way", "aurora borealis", "moon", "sunset", "golden hour", "clouds timelapse",
                "galaxy", "nebula", "planet earth from space", "rocket launch", "astronaut", "lightning storm", "pink sky", "blue hour"]),
    "abstrakt": ("abstract abstrakt dreamy trippy psychedelic color farbe purple lila pink vapor vaporwave glitch magic magie liquid flüssig",
                 ["ink in water", "light leaks", "bokeh", "lens flare", "glitch", "kaleidoscope", "liquid metal", "holographic",
                  "prism light", "particles", "lava lamp", "colored smoke", "purple smoke", "neon purple", "chrome liquid", "oil and water"]),
    "party": ("party club dance tanzen concert konzert crowd menge stage bühne festival laser rave bass",
              ["laser lights", "stage lights", "disco ball", "crowd at concert", "club dancing", "strobe lights", "dj mixing",
               "confetti", "fireworks", "pool party", "smoke machine"]),
    "natur": ("nature natur mountain berg berge water wasser ocean meer sea see waterfall wasserfall desert wüste volcano vulkan lava ice eis snow schnee forest wald earth erde deep tief",
              ["mountains", "waterfall", "desert", "volcano", "lava", "glacier", "ice cave", "jungle", "ocean waves",
               "underwater", "jellyfish", "storm waves", "canyon", "drone shot mountains", "crystal cave", "deep sea"]),
    "tiere": ("animal tier wolf lion löwe tiger snake schlange eagle adler shark hai horse pferd dog hund bird vogel",
              ["wolf", "lion", "tiger", "snake", "eagle", "shark", "black panther", "horse running", "birds flying", "butterfly"]),
    "strasse": ("street straße hood ghetto graffiti skate basketball sport ball court training gym sweat schweiß fitness bridge brücke concrete beton",
                ["graffiti", "skateboard", "basketball court", "street basketball", "street dance", "breakdance", "train station",
                 "bridge at night", "concrete", "brutalist architecture", "stairs", "alley", "boxing", "gym workout", "sweat close up"]),
    "retro": ("retro vintage old alt vhs 80s 90s film analog tv fernseher arcade cassette kassette y2k",
              ["vhs footage", "old film", "retro arcade", "tv static", "film burn", "vintage car", "cassette tape", "old tv",
               "polaroid", "1990s home video"]),
    "feuer": ("fire feuer flame flamme hot heiß burn brennen explosion spark funken energy energie hell hölle",
              ["fire", "flames", "sparks", "explosion", "smoke bomb", "burning paper", "fire in slow motion", "embers"]),
    "reise": ("travel reise country land asia asien cambodia kambodscha thailand vietnam japan beach strand palm palme island insel temple tempel miami",
              ["temple", "jungle temple", "rice fields", "tuk tuk", "street food market", "palm trees", "beach", "tropical island",
               "drone shot city", "airplane window", "boat on river", "floating market", "monks walking"]),
}
IDEA_VOCAB = sorted({t for _, (_, ts) in IDEA_THEMES.items() for t in ts})
_IDEA_HUB = {}
IDEA_STOP = set("""video videos footage background backgrounds stock 4k hd uhd free nature landscape abstract
beautiful view scene shot clip motion movement outdoor outdoors day light color colors blue green red white black
the and of a in on with people person man woman men women slow""".split())


def related_terms(term, hits, n=3):
    """2–6 Suchbegriffe, die zum Begriff passen UND gutes Material liefern: kuratierte Liste + Schlagwörter der Treffer
    (nur, was mehrfach vorkommt). Mit Bild-KI nach Bedeutungsnähe (CLIP-Text) und abwechslungsreich ausgewählt."""
    term = (term or "").strip()
    words = set(re.findall(r"\w+", term.lower()))
    if not words:
        return []

    def ok(w):
        w = w.strip().lower()
        ws = set(w.split())
        return len(w) >= 3 and w not in IDEA_STOP and not ws <= words and w != term.lower() and len(ws) <= 3
    cnt = {}
    for c in hits or []:
        for tag in str(c.get("tags") or "").lower().split(","):
            tag = tag.strip()
            if ok(tag):
                cnt[tag] = cnt.get(tag, 0) + 1
    tags = [t for t, k in sorted(cnt.items(), key=lambda x: -x[1]) if k >= 2][:15]
    cands = list(dict.fromkeys([t for t in IDEA_VOCAB if ok(t)] + tags))
    def match(w, trig):                                  # „autorennen“ → auto, „streetrace“ → race; nicht „diamond“ → mond
        return w in trig or any(len(t) >= 4 and (w.startswith(t) or w.endswith(t)) for t in trig)
    score = {th: sum(1 for w in words if match(w, trig.split())) for th, (trig, _) in IDEA_THEMES.items()}
    hit = sorted((th for th in score if score[th]), key=lambda th: -score[th])
    themed = {t for th in hit for t in IDEA_THEMES[th][1]}
    m = clip_ready()
    if m and cands:
        try:
            with _CLIP_LOCK:
                q = m.texts([term])[0]
                E = m.texts(cands)
                if _IDEA_HUB.get("_k") != tuple(cands):
                    S = E @ E.T                                  # „Allerwelts“-Wörter (money, fire …) sind jedem nah:
                    S.fill_diagonal_(-1.0)                       # um ihre mittlere Nähe zu den Nachbarn bereinigen (CSLS)
                    _IDEA_HUB.clear()
                    _IDEA_HUB.update({t: float(v) for t, v in zip(cands, S.topk(min(10, len(cands) - 1), dim=1).values.mean(1))})
                    _IDEA_HUB["_k"] = tuple(cands)
            sim = [2 * float(x) - _IDEA_HUB.get(t, 0.0) for t, x in zip(cands, E @ q)]
            out = []
            while len(out) < n:                              # nah am Begriff, aber nicht fünfmal dasselbe
                best, bv = None, -9.0
                for k, t in enumerate(cands):
                    if t in out:
                        continue
                    red = max((float(E[k] @ E[cands.index(o)]) for o in out), default=0.0)
                    v = sim[k] + (0.12 if t in themed else 0.0) + (0.04 if t in tags else 0.0) - 0.5 * max(0.0, red - 0.75)
                    if v > bv:
                        best, bv = t, v
                if best is None:
                    break
                out.append(best)
            return out
        except Exception as e:
            logline("Begriffs-Ideen (Bild-KI): %r" % e)
    rnd = random.Random(term.lower())
    pool = []
    for th in hit:                                       # bestes Thema zuerst, darin gemischt
        ms = [t for t in IDEA_THEMES[th][1] if ok(t) and t not in pool]
        rnd.shuffle(ms)
        pool += ms
    out = list(dict.fromkeys(tags[:1] + pool + tags[1:]))
    if not out:
        out = [t for t in IDEA_VOCAB if ok(t)]
        rnd.shuffle(out)
    return out[:n]


PUNCH_P = {"flow": 0.45, "mid": 0.32, "burst": 0.12, "hook": 0.25, "fast": 0.2, "slow": 0.4}
PUNCH_ZOOM = 1.32        # Ranschnitt: so viel enger als die normale Einstellung


def punch_split(picks, style, grid, bpm, rnd):
    """v2.15 – Bericht 08.12. 19:15: „sieht jedes Mal genau gleich aus“. Mit 2 Clips lief es immer A-B-A-B (Ping-Pong).
    Ein Cutter macht stattdessen Ranschnitte: Die Einstellung läuft weiter, auf einem Schlag wird nur enger auf das Motiv
    geschnitten (oder umgekehrt von nah auf weit). Die Zeit im Clip springt nicht – es ist kein Sprung im selben Clip,
    sondern ein Wechsel der Einstellungsgröße. Teilt dafür einzelne lange Einstellungen (nie Hook/Anfang) auf einem Schlag.
    Gibt (neue Liste, Anzahl) zurück."""
    if len(picks) < 2:
        return picks, 0
    nclips = len({p["path"] for p in picks})
    base = PUNCH_P.get(style, 0.25) * (1.3 if nclips == 2 else 1.0)
    beats = [b - CUT_LEAD for b in ((grid or {}).get("beats") or [])]
    ib = 60.0 / (bpm if bpm and bpm > 0 else 120)
    out, t0, n, last = [], 0.0, 0, False
    for p in picks:
        L = p["L"]
        cut = None
        if (not last and not p.get("hook") and not p.get("hookat") and not p.get("intro") and p.get("tight") is None
                and L >= 1.15 and rnd.random() < base):
            lo, hi = t0 + max(0.5, L * 0.3), t0 + L - max(0.5, L * 0.3)
            cand = [b for b in beats if lo <= b <= hi] if beats else \
                [t0 + k * ib for k in range(1, int(L / ib) + 1) if lo <= t0 + k * ib <= hi]
            if cand:
                cut = min(cand, key=lambda b: abs(b - (t0 + L / 2)) + rnd.uniform(0, ib * 0.6))
        if cut is None:
            out.append(p)
            last = False
        else:
            aL, sp = round(cut - t0, 3), p["speed"]
            bL = round(L - aL, 3)
            dur = float(p["c"].get("dur") or 0)
            tight2 = rnd.random() < 0.75                 # meist weit → nah, manchmal nah → weit
            keep = {k: v for k, v in p.items() if k not in ("mot", "cstat", "subj")}
            b_st = round(p["start"] + aL * sp, 3)
            out.append(dict(keep, L=aL, need=round(min(aL * sp + 0.3, dur - p["start"]), 3), tight=not tight2))
            out.append(dict(keep, L=bL, start=b_st, need=round(min(max(p["need"] - aL * sp, bL * sp + 0.3), dur - b_st), 3),
                            tight=tight2, punch=True))
            n += 1
            last = True
        t0 += L
    return out, n


def render_variant(job, picks, W, H, o, terms, chaos, stamp, vi, nv, look="dream", style="mid", vname="", seed=None, dry=False):
    # Seed wird im Rezept gemerkt: „neuer Look“ = gleiche Übergänge (fairer Vergleich), „neuer Schnitt“ = neuer Seed
    seed_given = seed is not None
    seed = seed if seed_given else zlib.crc32(stamp.encode()) + vi + random.randrange(1 << 20)
    rnd = random.Random(seed)
    work = os.path.join(TMP, "%s_%d" % (job.id, vi))
    segs = []
    label = "%s · %s%s" % (LOOK_NAMES.get(look, look), STYLES.get(style, style).split(" (")[0], FX_NAMES.get(chaos, ""))
    tag = " [%s: %s]" % (vname, label) if nv > 1 else ""
    level = "off" if o.get("mode") == "eins" else (o.get("trans") or "dezent")
    total = sum(p["L"] for p in picks)
    grid = beat_grid(o.get("song"), total) if o.get("song") else None
    try:
        drop = float(o.get("drop") or 0) if o.get("song") else 0.0
    except (TypeError, ValueError):
        drop = 0.0
    drop = snap_drop(drop, grid) if drop else 0.0
    mem = intro_memory()
    if not seed_given and o.get("mode") != "eins" and any(p.get("grid") for p in picks):   # v2.23: Takt in der Szene
        picks, nsc = scene_split(list(picks), style, random.Random(zlib.crc32(stamp.encode()) ^ 0x5CE))
        nscn = sum(1 for i, p in enumerate(picks) if not p.get("punch"))
        job.say("  Szenen: %d Szenen, darin %d Ranschnitte im Takt (statt ständig den Clip zu wechseln)%s" % (nscn, nsc, tag))
    if not seed_given and o.get("mode") != "eins":       # v2.15: Ranschnitte (eigener Zufall – rnd bleibt wie vorher)
        picks, npun = punch_split(list(picks), style, grid, float(o.get("bpm") or 0) or (grid or {}).get("bpm") or 120,
                                     random.Random(zlib.crc32(stamp.encode()) ^ 0xC07))   # Varianten: gleiche Schnitte
        if npun:
            job.say("  Ranschnitte: %d× läuft die Einstellung weiter, nur enger aufs Motiv (statt A-B-A-B)%s" % (npun, tag))
    match = o.get("match", True) and len(picks) > 2
    pans, cont = [0] * len(picks), 0
    if match:
        for p in picks:                                  # einmal messen, steht danach im Rezept
            if "mot" not in p:
                p["mot"] = motion_profile(p["path"], p["start"], p["need"], p["c"].get("crop"))
        h = next((i for i, p in enumerate(picks) if p.get("hookat")), 0)
        # v2.10: eigener Zufall für das Tauschen – sonst lief rnd beim ersten Rendern anders als bei „neuer Look“
        # (gleicher Seed, aber ohne Tauschen) und Übergänge/Akzente waren nach dem ersten Look-Wechsel andere
        nsw = 0 if seed_given else match_order(picks, random.Random(seed ^ 0x5EED), lock=set(range(h + 1)) |
                                                 {j for i, p in enumerate(picks) if p.get("punch") for j in (i - 1, i)} |
                                                 {i for i, p in enumerate(picks) if p.get("wished") or p.get("pin0")})
        for _ in range(int(o.get("_pre") or 0) if seed_given else 0):
            idx = [i for i in range(len(picks)) if i > h]     # v2.12: Video von vor v2.10 – Zufall wie beim ersten
            rnd.shuffle(idx)                                  # Rendern verbrauchen (dort mischte match_order mit rnd)
        vx = lambda i, side: ((picks[i].get("mot") or {}).get(side) or (0.0, 0.0))[0]
        for i in range(1, len(picks)):
            a, b = vx(i - 1, "e"), vx(i, "a")
            if abs(a) >= 0.04 and abs(b) >= 0.04 and a * b > 0:
                cont += 1
            elif abs(a) >= 0.06 and abs(b) < 0.04:
                pans[i] = -1 if a > 0 else 1             # ruhige Einstellung: virtuelle Kamera nimmt die Bewegung mit
                cont += 1
        if cont:
            job.say("  Match-Cuts: an %d %s läuft die Bewegung weiter%s%s"
                    % (cont, "Schnitt" if cont == 1 else "Schnitten", " (%d %s dafür getauscht)" % (nsw, "Einstellung" if nsw == 1 else "Einstellungen") if nsw else "", tag))
    if not seed_given:                                   # im Rezept merken → gleicher Seed = exakt gleiche Übergänge
        o["_avoid"] = mem[-1].get("trans") if mem else None
        if o.get("mode") != "eins" and level != "off":   # v2.35: Handschrift (eigener Zufall – rnd bleibt wie vorher)
            o["_fx"], o["_fxr"] = pick_hand(random.Random(seed ^ 0xF0F0), chaos, mem)
    hand, recent = o.get("_fx"), tuple(o.get("_fxr") or ())
    if hand and vi == 0 and not dry:
        job.say("  Handschrift: %s" % FX_HANDS.get(hand, (hand,))[0])
    trans = plan_transitions(picks, style, chaos, level, rnd, grid, look, drop, avoid=o.get("_avoid"), hand=hand, recent=recent)
    for i, p in enumerate(picks):                        # Ranschnitt = harter Schnitt, keine Kamerafahrt drüber
        if p.get("punch") and i < len(trans):
            trans[i] = None
    if match:
        for i, t in enumerate(trans):                    # Reißschwenk in die Richtung, in die das Bild schon läuft
            if t and t[0] == "whip" and i > 0:
                v = ((picks[i - 1].get("mot") or {}).get("e") or (0.0, 0.0))[0]
                if abs(v) >= 0.05:
                    trans[i] = (t[0], t[1], t[2], "l" if v > 0 else "r")
    if not seed_given and vi == 0:
        h = next((i for i, p in enumerate(picks) if p.get("hookat")), 0)
        acc = plan_accents(picks, trans, grid, drop, style, chaos, level, rnd, hand, recent)
        remember_intro({"intro": picks[h].get("intro"), "cam": picks[h].get("hookcam"),
                        "trans": (trans[h + 1] or [None])[0] if h + 1 < len(trans) else None, "hookL": picks[h]["L"],
                        "fx": hand, "kinds": sorted({t[0] for t in trans if t} | {a[1] for a in acc})})
    else:
        acc = plan_accents(picks, trans, grid, drop, style, chaos, level, rnd, hand, recent)
    ramps = plan_ramps(picks, drop, style, chaos, rnd, grid, float(o.get("bpm") or 120)) if level != "off" else [None] * len(picks)
    for i, rp in enumerate(ramps):                       # genug Material für die schnellere Stelle?
        if rp:
            p, need = picks[i], ramp_need(picks[i]["L"], picks[i]["speed"], rp)
            dur = float(p["c"].get("dur") or 0)
            if dur and need + 0.3 > dur:
                ramps[i] = None
            elif dur and p["start"] + need + 0.3 > dur:
                st = max(0.0, dur - need - 0.3)
                if any(j != i and q["path"] == p["path"] and st < q["start"] + q["L"] * q["speed"] + 0.5
                       and q["start"] < st + need + 0.5 for j, q in enumerate(picks)):
                    ramps[i] = None                      # zurückschieben würde eine schon gezeigte Stelle wiederholen
                else:
                    picks[i] = dict(p, start=st)
    if any(ramps):
        tt = [0.0] + cut_times(picks)
        job.say("  Tempo-Rampe: %s%s" % (", ".join("%s @%.1fs (bis %.1f×)" % ("rein in den Schnitt" if r_[0] == "up" else "raus aus dem Schnitt",
                                                                             tt[i] + (picks[i]["L"] - r_[1] if r_[0] == "up" else 0), r_[2])
                                                    for i, r_ in enumerate(ramps) if r_), tag))
    grades = [None] * len(picks)
    if o.get("match", True) and len(picks) > 1:
        for p in picks:                                  # einmal messen, steht danach im Rezept
            if "cstat" not in p:
                p["cstat"] = color_stats(p["path"], p["start"], p["need"], p["c"].get("crop"))
        grades, ng = match_grades(picks)
        if ng:
            job.say("  Farben angeglichen: %d von %d Einstellungen (Weißabgleich, Helligkeit, Kontrast)%s" % (ng, len(picks), tag))
    ntr = sum(1 for t in trans if t)
    if ntr:
        tt = cut_times(picks)
        job.say("  %d Übergänge: %s%s" % (ntr, ", ".join("%s @%.1fs" % (EDGE_KINDS.get(t[0], t[0]), tt[i - 1])
                                                       for i, t in enumerate(trans) if t), tag))
    if acc:
        kinds = {"punch": "Zoom-Punch", "leak": "Licht-Leck", "flash": "Blitz", "shake": "Wackler"}
        cnt = {}
        for _, kd, _ in acc:
            cnt[kinds[kd]] = cnt.get(kinds[kd], 0) + 1
        job.say("  Akzente auf dem Beat: %s%s" % (", ".join("%d× %s" % (v, k) for k, v in cnt.items()), tag))
    if dry:
        return
    os.makedirs(work, exist_ok=True)
    seglens = []
    p0, pw = 50 + 45.0 * vi / nv, 45.0 / nv
    for i, p in enumerate(picks):
        job.say("Schnitt %d/%d (%s)%s" % (i + 1, len(picks), p["c"]["term"], tag), p0 + pw * i / len(picks))
        start = p["start"]
        rev = bool(chaos) and rnd.random() < (0.2 if chaos in (True, "on") else 0.08)
        seglook = p["c"].get("mixlook", "dream") if look == "mix" else look
        segL = p["L"]
        seglens.append(segL)
        if p.get("hook") or p.get("tight") is not None or ramps[i] or (match and max(abs(v) for v in ((p.get("mot") or {}).get("a") or (0, 0)) + ((p.get("mot") or {}).get("e") or (0, 0))) >= 0.04):
            rev = False                                  # rückwärts würde die Bewegungsrichtung umdrehen
        edge = {}
        if trans[i]:
            edge["in"] = (trans[i][0], trans[i][2], trans[i][3])
        if i + 1 < len(picks) and trans[i + 1]:
            edge["out"] = (trans[i + 1][0], trans[i + 1][1], trans[i + 1][3])
        at_ = [round(start, 2), round(max(segL * p["speed"], 0.5), 2)]
        if (p.get("subj") or {}).get("at") != at_:      # v2.15: Motiv suchen (steht danach im Rezept)
            p["subj"] = dict(subject_track(p["path"], start, at_[1], p["c"].get("crop")) or {"pts": [], "conf": 0}, at=at_)
        vf = seg_filter(W, H, segL, p["speed"], seglook, chaos if not p.get("hook") else 0, rnd, rev, p["c"].get("crop"),
                        (p.get("hookcam") or True) if p.get("hook") else False, edge, grades[i], ramps[i], pans[i],
                        subj=p.get("subj") or {}, tight=bool(p.get("tight")))
        # letzter Schnitt: kein Ausblenden am Ende (Video soll sauber loopen)
        out = os.path.join(work, "s%03d.mp4" % i)
        args = ["-ss", "%.2f" % start, "-t", "%.2f" % (max(p["need"], ramp_need(segL, p["speed"], ramps[i])) + 0.3), "-i", p["path"],
                "-frames:v", str(int(round(segL * 30))), "-vf", vf, "-an", "-r", "30",
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", out]
        try:
            run_ff(args)
        except RuntimeError:
            run_ff(["-ss", "0", "-i", p["path"]] + args[6:])  # Fallback ohne Sprung
        segs.append(out)
        job.credits.append("%s · %s" % (p["c"]["src"], p["c"]["page"]))

    # 5) Zusammenfügen
    job.say("Füge zusammen …%s" % tag, p0 + pw)
    lst = os.path.join(work, "list.txt")
    with open(lst, "w", encoding="utf-8") as f:
        for s in segs:
            f.write("file '%s'\n" % s.replace("'", "'\\''"))
    name = "%s_%s%s.mp4" % (slug(terms[0] if terms else picks[0]["c"].get("term", "reel")), stamp,
                             "_" + slug(vname + "-" + label) if nv > 1 else "")
    final = os.path.join(OUT, name)
    padf = "scale=1080:-2,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:black,setsar=1" if o.get("pad916") and H < W else None
    fc = []
    args, cur = ["-f", "concat", "-safe", "0", "-i", lst], "[0:v]"     # Übergänge stecken schon in den Einstellungen
    afc, cur = accent_filters(cur, acc, W, H, total, look if look != "mix" else "dusk")
    fc += afc
    if padf:
        fc.append("%s%s[xp]" % (cur, padf))
        cur = "[xp]"
    if fc:
        run_ff(args + ["-filter_complex", ";".join(fc), "-map", cur, "-c:v", "libx264", "-preset", "veryfast",
                       "-crf", "19", "-pix_fmt", "yuv420p", "-r", "30", "-movflags", "+faststart", final])
    else:
        run_ff(["-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-movflags", "+faststart", final])
    shutil.rmtree(work, ignore_errors=True)
    song = o.get("song")
    if song and song.get("path"):
        job.say("Lege deinen Song drunter …%s" % tag)
        vdur = sum(p["L"] for p in picks)
        tmpf = final[:-4] + ".audio.mp4"
        run_ff(["-i", final, "-ss", "%.3f" % song["start"], "-t", "%.3f" % vdur, "-i", song["path"],
                "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k",
                "-af", "afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.03" % max(0, vdur - 0.03),
                "-shortest", "-movflags", "+faststart", tmpf])
        os.replace(tmpf, final)
    lofi = o.get("lofi") or "leicht"
    if o.get("captions") or LOFI.get(lofi):
        job.say("Letzter Schliff: %s …%s" % (" + ".join(x for x in ("Text" if o.get("captions") else "", "Lo-Fi" if LOFI.get(lofi) else "") if x), tag))
    r = finish_video(final, o.get("captions") or [], o.get("capstyle") or {}, lofi, seed=zlib.crc32(stamp.encode()) % 100000 + vi)
    if r["lines"]:
        job.say("  %d Textzeilen eingeblendet" % r["lines"] + (" · %d davon mit Schatten/Abdunklung, weil der Hintergrund hell oder unruhig ist"
                                                               % r["boosted"] if r.get("boosted") else ""))
    try:
        with open(final[:-4] + "_quellen.txt", "w", encoding="utf-8") as f:
            f.write("Clips in %s\n\n" % name + "\n".join(sorted(set(job.credits))) + "\n")
    except Exception:
        pass
    save_recipe(name, {"o": {k: v for k, v in o.items() if k not in ("selected", "captions", "lyrics")},
                       "sources": job.rec_sources, "picks": [dict(p, c=job.rec_sources_idx[id(p["c"])]) for p in picks],
                       "W": W, "H": H, "stamp": stamp, "vi": vi, "look": look, "style": style, "chaos": chaos,
                       "terms": terms, "cut": o.get("cut") or "normal", "seed": seed,
                       "fx": {"trans": ntr, "ramps": sum(1 for r_ in ramps if r_), "match": cont, "graded": sum(1 for g in grades if g)}})
    job.files.append({"file": name, "label": label, "name": vname, "look": look, "style": style, "chaos": chaos})
    job.file = job.files[0]["file"]
    job.say("Fertig: %s" % name)


def rec_name(name):
    """Gestauchte Fassung (…_squash408.mp4) hat dieselben Schnitte wie das Original → dessen Rezept/Text."""
    # v2.19: auch …_squash1600x408 und nochmal Gesendetes (…_v2.mp4)
    return re.sub(r"(_squash[\dx]+)?(_v\d+)?\.mp4$", ".mp4", os.path.basename(str(name)))


def recipe_path(name):
    return os.path.join(TMP, "recipe_" + os.path.basename(name)[:-4] + ".json")


def save_recipe(name, rec):
    try:
        json.dump(rec, open(recipe_path(name), "w", encoding="utf-8"), ensure_ascii=False)
    except Exception as e:
        logline("Rezept nicht gespeichert: %r" % e)


# v2.10: „erste Runde brutal nice, Modus gewechselt, zurück – und Schnitt + Effekte waren ganz anders“. Jede Fassung
# eines Videos (Rezept = Schnitte + Seed + Look) kommt vor dem Neu-Rendern in einen Verlauf. Zurück auf einen Schnitt-Stil,
# den das Video schon hatte → genau diese Schnitte wieder; „Frühere Fassungen“ holt jede alte Fassung 1:1 zurück.
HIST_MAX = 8


def hist_path(name):
    return os.path.join(TMP, "hist_" + os.path.basename(name)[:-4] + ".json")


def hist_sig(rec):
    return [rec.get("seed"), rec.get("look"), rec.get("cut") or "normal"]


def hist_id(rec):
    return "%08x" % zlib.crc32(json.dumps(hist_sig(rec)).encode())


# v2.12: Videos von vor v2.10 – beim ersten Rendern lief der Zufall anders als bei jedem „neuen Look“ danach (match_order
# mischte mit demselben rnd, „avoid“ kam aus intros.json). Die erste Fassung lässt sich trotzdem genau nachbauen: log.txt
# sagt, welche Übergänge/Akzente/Tempo-Rampen sie hatte → die paar möglichen Zufalls-Zustände durchprobieren (nur planen,
# nicht rendern), bis dasselbe herauskommt. Gefunden → steht im Rezept (`_pre`, `_avoid`), jeder Look-Wechsel passt dazu.
_LEGACY = {}


def first_render_log(name):
    """Was beim allerersten Rendern von `name` im Protokoll steht: Look + Übergänge/Akzente/Tempo-Rampe."""
    try:
        with open(LOGFILE, encoding="utf-8", errors="replace") as f:
            lines = [ln.rstrip("\n")[20:] for ln in f]
    except OSError:
        return None
    end = next((i for i, ln in enumerate(lines) if ln == "Fertig: " + name), None)
    if end is None:
        return None
    beg = next((i for i in range(end, -1, -1) if lines[i].startswith("=== NEUES VIDEO ===")), None)
    if beg is None or any(ln.startswith("Fertig: ") for ln in lines[beg:end]):
        return None                                      # mehrere Varianten in einem Durchgang → nicht eindeutig
    blk = lines[beg:end]
    look = None
    for ln in blk:
        m = re.search(r"Schnitt: .* · Look: (.+)$", ln)
        if m:
            look = next((k for k, v in LOOK_NAMES.items() if v == m.group(1).strip()), None)
    keep = [ln for ln in blk if re.match(r"  (\d+ Übergänge|Akzente auf dem Beat|Tempo-Rampe): ", ln)]
    return {"look": look, "lines": keep}


def legacy_fix(name, rec):
    """Zufalls-Zustand der ersten Fassung eines alten Videos finden → {pre, avoid, look} oder None."""
    o = rec.get("o") or {}
    if "_avoid" in o or rec.get("vi") or o.get("mode") == "eins":
        return None
    key = (name, rec.get("seed"), json.dumps(rec.get("picks"), sort_keys=True)[:4000])
    if key in _LEGACY:
        return _LEGACY[key]
    res = None
    try:
        fr = first_render_log(name)
        if fr and all(os.path.isfile(s_["path"]) for s_ in rec["sources"]):
            look = fr["look"] or rec["look"]
            got = []

            class _Dry:
                id = "dry"

                def say(self, msg, *a):
                    got.append(msg)
            n = len(rec["picks"])
            pres = [1, 2, 3] if o.get("match", True) and n > 2 else [0]
            for pre in pres:
                for av in [None] + list(EDGE_KINDS):
                    srcs = json.loads(json.dumps(rec["sources"]))
                    picks = [dict(p, c=srcs[p["c"]]) for p in json.loads(json.dumps(rec["picks"]))]
                    del got[:]
                    render_variant(_Dry(), picks, rec["W"], rec["H"], dict(o, _avoid=av, _pre=pre), rec["terms"], rec["chaos"],
                                   rec["stamp"], 0, 1, look, rec["style"], "", seed=rec.get("seed"), dry=True)
                    if [g for g in got if re.match(r"  (\d+ Übergänge|Akzente auf dem Beat|Tempo-Rampe): ", g)] == fr["lines"]:
                        res = {"pre": pre, "avoid": av, "look": look}
                        break
                if res:
                    break
    except Exception as e:
        logline("Erste Fassung nicht nachbaubar (%s): %r" % (name, e))
        res = None
    _LEGACY[key] = res
    return res


def hist_list(name):
    """Frühere Fassungen fürs Menü (neueste zuerst), ohne die, die gerade zu sehen ist."""
    cur = load_json(recipe_path(name), None)
    out = []
    fx = legacy_fix(name, cur) if cur else None
    if fx:
        out.append({"id": "first", "look": LOOK_NAMES.get(fx["look"], fx["look"]), "cut": CUT_NAMES.get(cur.get("cut") or "normal"),
                    "t": "Erste", "n": len(cur.get("picks") or [])})
    for e in reversed(load_json(hist_path(name), [])):
        r = e.get("rec") or {}
        if cur and hist_sig(r) == hist_sig(cur):
            continue
        out.append({"id": e.get("id"), "look": LOOK_NAMES.get(r.get("look"), r.get("look")),
                    "cut": CUT_NAMES.get(r.get("cut") or "normal", r.get("cut")), "t": time.strftime("%H:%M", time.localtime(e.get("t") or 0)),
                    "n": len(r.get("picks") or [])})
    return out


def hist_push(name, rec, drop_id=None):
    h = [e for e in load_json(hist_path(name), []) if e.get("sig") != hist_sig(rec) and e.get("id") != drop_id]
    h.append({"id": hist_id(rec), "t": time.time(), "sig": hist_sig(rec), "rec": rec})
    try:
        save_json(hist_path(name), h[-HIST_MAX:])
    except Exception as e:
        logline("Verlauf nicht gespeichert: %r" % e)


def relook(job):
    """Gleiche Clips, gleicher Song – nur neuer Look (gleiche Schnitte) oder neuer Schnitt."""
    name = os.path.basename(job.opts["_relook"])
    rec = load_json(recipe_path(name), None)
    if not rec:
        raise UserError("Zu diesem Video fehlen die Bau-Infos – bitte einmal neu bauen.")
    old = json.loads(json.dumps(rec))
    hist = load_json(hist_path(name), [])
    want, ent = job.opts.get("restore"), None
    first = want == "first"
    if first:
        want = None
        if not legacy_fix(name, rec):
            raise UserError("Die erste Fassung lässt sich nicht mehr nachbauen.")
    if want:
        ent = next((e for e in hist if e.get("id") == want), None)
        if not ent:
            raise UserError("Diese Fassung ist nicht mehr gespeichert.")
    elif (job.opts.get("cut") in CUTS and job.opts.get("cut") != (rec.get("cut") or "normal") and not job.opts.get("remix")
          and rec["o"].get("mode") != "eins"):
        ent = next((e for e in reversed(hist) if ((e.get("rec") or {}).get("cut") or "normal") == job.opts["cut"]), None)
    if ent:                                              # alte Fassung: ihre Schnitte, ihr Seed (= ihre Übergänge/Kamera)
        er = ent["rec"]
        if not all(os.path.isfile(s_["path"]) for s_ in er["sources"]):
            raise UserError("Die Clips dieser Fassung sind nicht mehr da.")
        o_keep = rec["o"]
        rec = dict(er, o=dict(o_keep, cut=er.get("cut") or "normal", _avoid=(er.get("o") or {}).get("_avoid"),
                              _pre=(er.get("o") or {}).get("_pre")))
        if not want:
            rec["look"] = old["look"]                    # nur der Schnitt kommt zurück, dein aktueller Look bleibt
    sources = rec["sources"]
    if not all(os.path.isfile(s_["path"]) for s_ in sources):
        raise UserError("Die Clips dazu sind nicht mehr da – bitte neu bauen.")
    o = rec["o"]
    m = load_json(base_paths(os.path.join(OUT, name))[1], {})
    o["captions"], o["capstyle"], o["lofi"] = m.get("captions") or [], m.get("capstyle") or {}, m.get("lofi") or o.get("lofi") or "leicht"
    if o.get("song") and not os.path.isfile(o["song"].get("path") or ""):
        raise UserError("Der Song dazu ist nicht mehr da.")
    look = job.opts.get("look") if job.opts.get("look") in LOOK_NAMES else rec["look"]
    if not ent and "_avoid" not in o:                    # altes Video (vor v2.10): Zufall wie beim ersten Rendern
        fx = legacy_fix(name, rec)
        o["_avoid"], o["_pre"] = (fx["avoid"], fx["pre"]) if fx else (None, 0)
        if first:
            look = fx["look"]
    style, chaos, cut = rec["style"], rec["chaos"], rec.get("cut") or "normal"
    picks = [dict(p, c=sources[p["c"]]) for p in rec["picks"]]
    newcut = None if ent else job.opts.get("cut")
    remix = bool(job.opts.get("remix")) and not ent
    if remix and newcut not in CUTS:
        newcut = cut if cut in CUTS else "normal"
    fresh = remix or (newcut in CUTS and newcut != cut)     # neuer Schnitt → neue Clips, neue Übergänge, neue Kamera
    if fresh and o.get("mode") != "eins":
        style, fx = CUTS[newcut]
        chaos = {"on": "on", "light": "light"}.get(fx, 0)
        cut = o["cut"] = newcut
        total = sum(p["L"] for p in picks)
        for s_ in sources:
            s_["last"], s_["usedw"] = None, []
        rnd = random.Random()
        grid = beat_grid(o.get("song"), total)
        bpm = grid["bpm"] if grid else (float(o.get("bpm") or 0) or 120)
        drop = float(o.get("drop") or 0) if str(o.get("drop") or "").replace(".", "", 1).isdigit() else 0
        intro = pick_intro(rnd, total, style, len(sources))
        say_wishes(job, sources, set_wishes(sources, clean_caps(m.get("captions"))), True)
        picks = plan_best(sources, total, style, bpm, bool(o.get("slowmo")), fx == "on", rnd, snap_drop(drop, grid), intro,
                          grid, cap_starts(o), job)
        say_intro(job, picks)
        job.say("%s: %s · Look: %s" % ("Neu gemischt" if remix else "Neuer Schnitt", CUT_NAMES[cut], LOOK_NAMES.get(look, look)), 5)
    elif first:
        job.say("Erste Fassung zurück (aus dem Protokoll nachgebaut): %s · %s" % (CUT_NAMES.get(cut, cut), LOOK_NAMES.get(look, look)), 5)
    elif want:
        job.say("Frühere Fassung zurück: %s · %s (gleiche Schnitte und Effekte wie damals)" % (CUT_NAMES.get(cut, cut), LOOK_NAMES.get(look, look)), 5)
    elif ent:
        job.say("Schnitt „%s“ wie vorhin (gemerkt) · Look: %s – für einen neuen Schnitt: 🎲 Neu mischen"
                % (CUT_NAMES.get(cut, cut), LOOK_NAMES.get(look, look)), 5)
    else:
        job.say("Neuer Look: %s (gleiche Schnitte)" % LOOK_NAMES.get(look, look), 5)
    job.rec_sources = sources
    job.rec_sources_idx = {id(s_): i for i, s_ in enumerate(sources)}
    final = os.path.join(OUT, name)
    drop_base(final)
    o["cut"] = cut
    render_variant(job, picks, rec["W"], rec["H"], o, rec["terms"], chaos, rec["stamp"], rec["vi"], 1, look, style, "",
                   seed=None if fresh else rec.get("seed"))
    if job.file and job.file != name and os.path.isfile(hist_path(name)):
        os.replace(hist_path(name), hist_path(job.file))    # Name hat sich geändert → Verlauf zieht mit
    hist_push(job.file or name, old, drop_id=ent.get("id") if ent else None)
    if job.file != name and os.path.isfile(final):      # Name hat sich geändert (z. B. aus 3er-Variante) → altes weg
        try:
            os.remove(final)
        except OSError:
            pass
    logline("NEU GERENDERT: %s → Look %s, Schnitt %s%s" % (name, look, cut, " (erste Fassung, nachgebaut)" if first else " (frühere Fassung)" if want else " (gemerkter Schnitt)" if ent else ""))


# v2.4: „bei den Looks gerne reduzieren, dafür paar krasse unterschiedliche“ – 8 statt 12. Deine Favoriten (Dusk,
# Organisch, VHS) + ein Film-Look + vier neue, die sich deutlich unterscheiden. Alte Looks rendern weiter (alte Rezepte).
# v2.15 – Bericht 08.12. 19:15: „nur 3, 4 richtig gute Stile für das Video“. Ausgesucht nach deinen Daten: Wahl-Quote
# Schwarzweiß hart 70 %, Kino-Print 70 %, Dusk 68 %, Digicam 2003 50 % (am öftesten gesendet, 3×). Super 8 hast du 13× ersetzt,
# VHS bekam ein 👎. Die anderen Looks bleiben in look_chain, damit alte Rezepte weiter rendern.
PICK_LOOKS = ["y2k", "kino", "dusk", "sw"]

# v2.17 – Bericht 08.12. 20:38: „die ganze Zeit Digicam“ (neue Videos nahmen den zuletzt gewählten Look) und „anhand der Footage
# entscheiden, welcher Filter am sinnvollsten, am ästhetischsten wäre“. Jedes neue Video startet jetzt mit „auto“:
# ein paar Bilder aus deinen Clips werden in allen vier Looks gerendert und bewertet.
AUTO_LOOK_PROMPTS = {   # wofür ein Look gemacht ist – CLIP vergleicht die Bilder mit diesen Beschreibungen
    "y2k": ["people outdoors on a sunny day", "friends having fun at a party", "a busy city street in daylight",
            "sports or a skateboarder in action", "a colorful toy or object"],
    "kino": ["a city at night with street lights", "a moody portrait of a person in low light", "a car driving at night",
             "neon lights in the dark", "a person walking alone in the rain"],
    "dusk": ["a sunset", "ocean waves and the sea", "clouds in the sky", "a calm landscape in nature", "mountains and hills"],
    "sw": ["a black and white photograph", "architecture with hard shadows", "a gritty urban street scene",
           "a high contrast portrait", "smoke and silhouettes"],
}
AUTO_AES_BIAS = {"y2k": -0.24, "kino": 0.48, "dusk": 0.02, "sw": -0.26}
AUTO_LOOK_WHY = {"y2k": "Tageslicht/Alltag/Action", "kino": "Nacht/Stadt/Personen", "dusk": "Himmel/Landschaft/Natur",
                 "sw": "Archiv/Kontrast/Architektur"}


def _skin_mask(a):
    """Hautton-Maske (YCbCr-Bereich wie in subject_track) für ein H×W×3-uint8-Bild."""
    f = a.astype("float32")
    R, G, B = f[..., 0], f[..., 1], f[..., 2]
    Y = 0.299 * R + 0.587 * G + 0.114 * B
    cb = 128 - 0.168736 * R - 0.331264 * G + 0.5 * B
    cr = 128 + 0.5 * R - 0.418688 * G - 0.081312 * B
    return (cb >= 77) & (cb <= 127) & (cr >= 135) & (cr <= 173) & (Y > 45) & (Y < 235)


def _skin_ok(a, m):
    """Anteil der Haut-Pixel, die noch nach Haut aussehen: R ≥ G ≥ B (warm), nicht grau, nicht übersättigt."""
    f = a.astype("float32")[m]
    if not len(f):
        return 1.0
    R, G, B = f[:, 0], f[:, 1], f[:, 2]
    ok = (R >= G - 2) & (G >= B - 6) & (R - B >= 12) & (R - B <= 120)
    return float(ok.mean())


def auto_fix_note(e):
    """v2.43: Look eines Videos, das „auto“ bekommen hat, gleich ersetzt → merken (je Video einmal, die letzten 40)."""
    try:
        v, lk, fr = rec_name(os.path.basename(str(e.get("video") or ""))), e.get("look"), e.get("from_look")
        if not v or not lk or lk == fr:
            return
        rec = load_json(recipe_path(v), None) or {}
        al = (rec.get("o") or {}).get("_autolook")
        if not al or al != fr:
            return
        c = load_json(CFG, {})
        fx = c.get("autoFix") or {}
        if v in fx:
            return
        fx[v] = [al, lk]
        c["autoFix"] = dict(list(fx.items())[-40:])
        save_json(CFG, c)
        logline("AUTO-LOOK ersetzt: %s → %s (%s)" % (al, lk, v))
    except Exception as ex:
        logline("Auto-Look merken: %r" % ex)


def auto_look(sources, W, H, say=lambda m: None, rnd=None, pts=None):
    """Wählt den Look, der zu deinem Material passt (v2.17). Jeder der vier Looks wird auf ein paar Bilder aus deinen Clips
    gerendert und bekommt Punkte für:
    1. Licht und Farbe des Materials: fast schwarzweiß → S/W; dunkel → kein überbelichteter Digicam-Look.
    2. Sieht es noch normal aus? Haut muss hautfarben bleiben (nicht lila/blau, S/W ausgenommen), Lichter dürfen
       nicht ausfressen, Schatten nicht großflächig absaufen – jeweils verglichen mit dem Original.
    3. Inhalt (nur mit Bild-KI): CLIP vergleicht die Bilder mit Beschreibungen, wofür jeder Look gemacht ist
       (Nacht/Stadt → Kino-Print, Himmel/Meer/Landschaft → Dusk, Tageslicht/Party/Sport → Digicam, Kontrast/Architektur → S/W).
    4. Wie schön (nur mit Bild-KI): LAION-Ästhetik der gerenderten Fassung, abzüglich dessen, was der Schätzer einem Look
       sowieso immer gibt.
    5. Deine gelernte Vorliebe – und gegen „immer das Gleiche“: Abzug für die Looks der letzten Videos; liegen zwei Looks
       knapp beieinander, wird zwischen ihnen gewürfelt.
    Gibt (look, grund) zurück."""
    rnd = rnd or random.Random()
    np = lazy_import("numpy", ["numpy"])
    seen = None
    pts = [(s_, t) for s_, t in (pts or []) if isinstance(s_, dict) and os.path.isfile(s_.get("path") or "")]
    for s_ in ([] if pts else sources[:5]):
        d = float(s_.get("dur") or 0)
        if d <= 0 or not os.path.isfile(s_.get("path") or ""):
            continue
        for f in ((0.35,) if len(sources) >= 3 else (0.3, 0.68)):
            pts.append((s_, min(d - 0.3, max(0.2, d * f))))
    score = {lk: 0.0 for lk in PICK_LOOKS}
    why = []
    if not pts:
        return rnd.choice(PICK_LOOKS), "kein Material zum Messen"
    raw = [clip_frames(s_["path"], [t], s_.get("crop"))[0] for s_, t in pts]

    def graded(args):
        lk, (s_, t) = args
        vf = seg_filter(216, 384, 1.0, 1.0, lk, 0, random.Random(7), False, s_.get("crop"), subj={}) + "," + CLIP_VF
        try:
            r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % t, "-i", s_["path"], "-frames:v", "1", "-vf", vf,
                                "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=60)
        except Exception:
            return None
        return np.frombuffer(r.stdout, dtype=np.uint8).reshape(224, 224, 3) if len(r.stdout) == 224 * 224 * 3 else None
    jobs = [(lk, p) for lk in PICK_LOOKS for p in pts]
    with ThreadPoolExecutor(4) as ex:
        gr = dict(zip([(lk, i) for lk in PICK_LOOKS for i in range(len(pts))], ex.map(graded, jobs)))
    # 1. Licht und Farbe
    ok_raw = [a for a in raw if a is not None]
    if ok_raw:
        st = np.stack(ok_raw).astype("float32")
        Y = float((0.299 * st[..., 0] + 0.587 * st[..., 1] + 0.114 * st[..., 2]).mean())
        # v2.43 – Bericht 19.12.: „wählt super oft den Schwarz-Weiß-Modus“. Vorher zählte die mittlere Farbigkeit (< 14 = „fast ohne
        # Farbe“) – dunkles Material (schwarzer Maybach bei Nacht) hat aber automatisch wenig Farbe. Jetzt: Anteil der farbigen Pixel unter
        # den hellen. Gemessen an 61 Clips: echte S/W-Filme 0,0 %, die falsch erkannten Farb-Clips 13–83 %.
        mx = st.max(-1)
        ch = mx - st.min(-1)
        S = float(ch.mean())
        br = mx > 50
        colf = float(((ch > 14) & (ch > 0.18 * mx))[br].mean()) if br.any() else 1.0
        if colf < 0.03:
            score["sw"] += 1.2
            score["y2k"] -= 0.5
            score["dusk"] -= 0.2
            why.append("Material ohne Farbe")
        elif colf < 0.08:
            score["sw"] += 0.3
        if Y < 70:
            score["y2k"] -= 0.8
            score["kino"] += 0.25
            why.append("eher dunkel")
        elif Y > 125 and S >= 28:
            score["y2k"] += 0.2
    # 2. Sieht es noch normal aus?
    skin_n = 0
    for i, a in enumerate(raw):
        if a is None:
            continue
        Yr = 0.299 * a[..., 0] + 0.587 * a[..., 1] + 0.114 * a[..., 2]
        m = _skin_mask(a)
        frac = float(m.mean())
        use_skin = 0.02 <= frac <= 0.45 and _skin_ok(a, m) > 0.6
        skin_n += use_skin
        for lk in PICK_LOOKS:
            g = gr.get((lk, i))
            if g is None:
                continue
            Yg = 0.299 * g[..., 0] + 0.587 * g[..., 1] + 0.114 * g[..., 2]
            blown = float((Yg > 247).mean() - (Yr > 247).mean())
            crushed = float((Yg < 10).mean() - (Yr < 10).mean())
            pen = 2.0 * max(0.0, blown - 0.04) + 0.8 * max(0.0, crushed - 0.15)
            if use_skin and lk != "sw":
                pen += 1.2 * max(0.0, _skin_ok(a, m) - _skin_ok(g, m) - 0.1)
            elif use_skin:
                # v2.43: S/W war hier ausgenommen – und gewann deshalb immer, sobald Haut im Bild war (alle 6 S/W-Wahlen im Bericht 19.12.).
                # Haut ganz ohne Farbe ist auch nicht „normal“, nur weniger schlimm als lila Haut. Echtes S/W-Material hat keine Haut-Pixel.
                pen += 0.7 * max(0.0, _skin_ok(a, m) - 0.1)
            score[lk] -= pen / len(ok_raw)
    if skin_n:
        why.append("Haut im Bild")
    # 3. + 4. Bild-KI
    m = clip_ready()
    if m and ok_raw:
        try:
            torch = m.torch
            with _CLIP_LOCK:
                im = m.images(ok_raw)
                prompts = [(lk, p) for lk in PICK_LOOKS for p in AUTO_LOOK_PROMPTS[lk]]
                pr = torch.softmax((im @ m.texts([p for _, p in prompts]).T) * 100, 1).mean(0)
                for lk in PICK_LOOKS:
                    score[lk] += 2.0 * (float(sum(pr[i] for i, (k, _) in enumerate(prompts) if k == lk)) - 0.25)
                seen = prompts[int(pr.argmax())]
                aes = {}
                for lk in PICK_LOOKS:
                    arr = [gr[(lk, i)] for i in range(len(pts)) if gr.get((lk, i)) is not None]
                    if arr:
                        aes[lk] = float(((m.images(arr) @ m.aes_w.T).squeeze(1) + m.aes_b).mean())
                if len(aes) == len(PICK_LOOKS):
                    # LAION mag manche Looks grundsätzlich mehr (Kino-Print dunkel + kontrastreich ≈ +0,5, Digicam
                    # überbelichtet ≈ −0,25, gemessen an 12 Clips) – zählt nur, was auf DIESEM Material besser ist als sonst
                    mu = sum(aes.values()) / len(aes)
                    for lk in PICK_LOOKS:
                        score[lk] += 0.8 * (aes[lk] - mu - AUTO_AES_BIAS.get(lk, 0))
        except Exception as e:
            logline("Auto-Look Bild-KI: %r" % e)
    # 5. Vorliebe + Abwechslung
    P = load_json(PREFS, {}).get("v_look") or {}
    for lk in PICK_LOOKS:
        if lk in P:
            score[lk] += 0.5 * (_rate(P[lk]) - 0.6)
    cfg = load_json(CFG, {})
    hist = (cfg.get("last") or {}).get("autoLooks") or []
    for i, lk in enumerate(hist[-3:][::-1]):
        if lk in score:
            score[lk] -= (0.25, 0.12, 0.06)[i]
    # v2.43: was du nach der Auto-Wahl gleich wieder wegmachst, kommt seltener (Quote der letzten 30 Auto-Wahlen)
    ah = cfg.get("autoHist") or []
    fix = [v[0] for v in (cfg.get("autoFix") or {}).values() if isinstance(v, list) and v]
    for lk in PICK_LOOKS:
        n_fix = fix.count(lk)
        if n_fix:
            score[lk] -= min(0.9, 1.2 * n_fix / (ah.count(lk) + 2))
    order = sorted(PICK_LOOKS, key=lambda k: -score[k])
    close = [k for k in order if score[order[0]] - score[k] < 0.15]
    if len(close) > 1 and "sw" in close:
        close.remove("sw")                       # v2.43: knapp → nie S/W würfeln (der krasseste Look braucht einen klaren Grund)
    look = rnd.choice(close) if len(close) > 1 else close[0]
    if seen and seen[0] == look:
        why.append("Bild-KI sieht: „%s“" % seen[1])
    logline("Auto-Look: " + ", ".join("%s %.2f" % (k, score[k]) for k in order) + (" → knapp, gewürfelt: %s" % look if len(close) > 1 else
                                                                                   " → knapp, %s statt S/W" % look if look != order[0] else ""))
    try:
        c = load_json(CFG, {})
        c.setdefault("last", {})["autoLooks"] = (hist + [look])[-6:]
        c["autoHist"] = ((c.get("autoHist") or []) + [look])[-30:]
        save_json(CFG, c)
    except Exception:
        pass
    return look, "passt zu %s" % AUTO_LOOK_WHY[look] + (" · " + " · ".join(why) if why else "")


def look_previews(name):
    """Dein Material in jedem Look – zum Ausprobieren, bevor neu gerendert wird. v2.9: neben dem Standbild ein kurzer
    bewegter Ausschnitt (2,5 s, Viertel-Auflösung), weil man Korn, Flackern und Unschärfe nur in Bewegung beurteilen kann."""
    rec = load_json(recipe_path(name), None)
    if not rec:
        return None
    W, H = rec["W"], rec["H"]
    w, h = (W // 4) // 2 * 2, (H // 4) // 2 * 2
    p = max(rec["picks"], key=lambda q: q["L"])
    src = rec["sources"][p["c"]]
    if not os.path.isfile(src["path"]):
        return None
    t = p["start"] + min(p["L"] * p["speed"] * 0.4, 2.0)
    key = zlib.crc32((name + str(t)).encode()) % 10 ** 8
    out = {}

    vids = {}
    clip_len = max(1.2, min(2.5, p["L"] * p["speed"]))

    def one(lk):
        f = os.path.join(TMP, "lp_%d_%s.jpg" % (key, lk))
        if not os.path.isfile(f):
            vf = seg_filter(w, h, 1.0, 1.0, lk, 0, random.Random(7), False, src.get("crop"), subj={})
            try:
                run_ff(["-ss", "%.2f" % t, "-i", src["path"], "-vf", vf, "-frames:v", "1", "-q:v", "3", f])
            except Exception as e:
                logline("Look-Vorschau %s: %s" % (lk, str(e)[-200:]))
                return
        out[lk] = os.path.basename(f)
        v = os.path.join(TMP, "lp_%d_%s.mp4" % (key, lk))
        if not os.path.isfile(v):
            vf = seg_filter(w, h, clip_len, 1.0, lk, 0, random.Random(7), False, src.get("crop"), subj={})
            try:
                run_ff(["-ss", "%.2f" % p["start"], "-i", src["path"], "-t", "%.2f" % clip_len, "-vf", vf, "-an", "-r", "24",
                        "-c:v", "libx264", "-preset", "veryfast", "-crf", "28", "-pix_fmt", "yuv420p", "-movflags", "+faststart", v])
            except Exception as e:
                logline("Look-Vorschau (bewegt) %s: %s" % (lk, str(e)[-200:]))
                return
        vids[lk] = os.path.basename(v)
    with ThreadPoolExecutor(4) as ex:
        list(ex.map(one, PICK_LOOKS))
    m = load_json(base_paths(os.path.join(OUT, name))[1], {})
    return {"look": rec["look"], "cut": rec.get("cut") or "normal", "mode": rec["o"].get("mode"),
            "lofi": m.get("lofi") or "aus", "ratio": "%d/%d" % (W, H),
            "caps": bool(clean_caps(m.get("captions"))), "capstyle": m.get("capstyle") or {}, "hist": hist_list(name),
            "looks": [{"key": k, "name": LOOK_NAMES.get(k, k), "img": "/lp/" + out[k],
                       "vid": ("/lp/" + vids[k]) if k in vids else ""} for k in PICK_LOOKS if k in out]}


def _finish_build(job, picks):
    used =list(load_json(USED, [])) + [p["c"]["id"] for p in picks]
    save_json(USED, used[-3000:])


# ---------------------------------------------------------------- Text: Erkennung + Untertitel
FONTS_DIR = os.path.join(HOME, "fonts")
FONTS = {   # Name, Datei im Google-Fonts-Repo, Streckung (Höhe), Gewicht (variable Schriften), Größenfaktor
    "anton":   ("Anton", "ofl/anton/Anton-Regular.ttf", 1.5, 0, 1.0),
    "bebas":   ("Bebas Neue", "ofl/bebasneue/BebasNeue-Regular.ttf", 1.55, 0, 1.1),      # schmal → etwas größer
    "archivo": ("Archivo Black", "ofl/archivoblack/ArchivoBlack-Regular.ttf", 1.2, 0, 0.82),
    "inter":   ("Inter", "ofl/inter/Inter[opsz,wght].ttf", 1.0, 600, 0.8),            # clean, modern
    "serif":   ("Instrument Serif", "ofl/instrumentserif/InstrumentSerif-Italic.ttf", 1.0, 0, 1.05),  # editorial
    "mono":    ("Space Mono", "ofl/spacemono/SpaceMono-Bold.ttf", 1.0, 0, 0.7),       # Schreibmaschine
    "arimo":   ("Arimo", "ofl/arimo/Arimo[wght].ttf", 1.0, 400, 1.0),                  # v2.15: wie Arial/Helvetica
    "marker":  ("Covered By Your Grace", "ofl/coveredbyyourgrace/CoveredByYourGrace.ttf", 1.0, 0, 1.0),  # Edding-Handschrift
    # v2.26 – Schrift-Profile nach den Beispielbildern (alle OFL). Gewicht als dict = mehrere Achsen.
    "shoulders": ("Big Shoulders Display", "ofl/bigshouldersdisplay/BigShouldersDisplay[wght].ttf", 1.0, 900, 1.0),  # Röhre
    "archivoc": ("Archivo Condensed", "ofl/archivo/Archivo[wdth,wght].ttf", 1.0, {"Weight": 900, "Width": 62}, 1.0),  # Plakat
    "bagel":   ("Bagel Fat One", "ofl/bagelfatone/BagelFatOne-Regular.ttf", 1.0, 0, 1.0),                 # Sticker
    "grenze":  ("Grenze Gotisch", "ofl/grenzegotisch/GrenzeGotisch[wght].ttf", 1.0, 800, 1.0),           # Gotik
    "dafoe":   ("Mr Dafoe", "ofl/mrdafoe/MrDafoe-Regular.ttf", 1.0, 0, 1.0),                              # Pinsel-Schreibschrift
    # v2.27 Untertitel nach den Beispielbildern (Netflix-artig / gelbe Serifen-Kursive / clean)
    "arimosub": ("Arimo", "ofl/arimo/Arimo[wght].ttf", 1.0, 500, 1.0),
    "garamondi": ("EB Garamond Italic", "ofl/ebgaramond/EBGaramond-Italic[wght].ttf", 1.0, 500, 1.0),
    "manrope": ("Manrope", "ofl/manrope/Manrope[wght].ttf", 1.0, 500, 1.0),
    "courier": ("Courier Prime", "ofl/courierprime/CourierPrime-Bold.ttf", 1.0, 0, 1.0),
    "doto":    ("Doto", "ofl/doto/Doto[ROND,wght].ttf", 1.0, {"Weight": 900, "Roundness": 100}, 1.0),   # Punktmatrix
    # v2.44 Collage (TikTok-Beispiele 19.12.): schmale Grotesk, gestreckt + eine breite für gedehnte Wörter („waaaater.“)
    "archivon": ("Archivo Narrow", "ofl/archivo/Archivo[wdth,wght].ttf", 1.0, {"Weight": 560, "Width": 62}, 1.0),
    "archivow": ("Archivo Wide", "ofl/archivo/Archivo[wdth,wght].ttf", 1.0, {"Weight": 800, "Width": 125}, 1.0),
}
FONT_FALLBACK = ["/System/Library/Fonts/Supplemental/Impact.ttf",
                 "/System/Library/Fonts/Supplemental/Arial Black.ttf",
                 "/Library/Fonts/Arial Black.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
CAP_BASE = 0.1           # Schriftgröße bei 100 % (Anteil der Videobreite) – v2.3: 0.08 war auf dem Handy zu klein
CAP_FILL = 0.5           # kurze Zeilen wachsen, bis sie etwa die halbe Bildbreite füllen …
CAP_GROW = 1.3           # … aber höchstens um 30 %
CAP_FLASH_BASE = "#ff62b4"   # hell genug, dass jede Farbe der Drehung (gleiche Helligkeit) gut lesbar bleibt
CAP_COLORS = ["#c8fff4", "#4b4bff", "#ff3b1f", "#ff3cf0", "#b8ff1a", "#c9a8ff", "#e01b1b", "#3fe0ff"]
# v2.4 „richtig neon“: volle Sättigung (vorher z. T. leicht entsättigt), Reihenfolge so, dass Nachbarn sich beißen
CAP_PALETTES = {"neon": ["#ff00d4", "#00f0ff", "#39ff14", "#ffe600", "#ff2a2a", "#8a2bff", "#ff7a00"],
                "pastell": ["#ffd1dc", "#c1f0dc", "#fdfd96", "#d9c2f0", "#aed8ef", "#ffdac1"]}
CAP_SOLID = {"weiss": "#f4f4f0", "creme": "#f3e6cc", "schwarz": "#111111"}
CAP_FLASH_STEP = 0.34    # Flash: Farbwechsel alle 0,34 s (unter 3 pro Sekunde – Grenze für Lichtempfindliche)
CAP_FLASH_NEON = "#ff1fd2"   # Flash im Neon-Stil: satte Grundfarbe – der weiße Kern hält die Lesbarkeit
CAP_LOOKS = ("vhs", "clean", "spaced", "glow", "outline", "neon", "raster", "soft", "marker", "copy",
             "crt", "plakat", "sticker", "gotik", "mix", "digital", "fill", "streu", "film", "filmgelb", "filmclean", "filmbox", "filmmono")
# v2.15 – Bericht 08.12. 19:15: „wir brauchen keine 27 Stile, sondern 3, die richtig gut sind“ + Beispielbilder:
# weiche Arial im Blocksatz (klein geschrieben, leicht unscharf), Edding-Handschrift, Kopierer-Schrift mit Scan-Schlieren.
# v2.26 – Bericht 11.12. 22:29 + Beispielbilder („kombiniere Types, forme richtig geile Schrift-Profile und Anzeige-Muster“):
# Profil = Schrift + Satz (align) + Effekt (fx). per = höchstens Wörter/Zeichen je Zeile, maxw = Blockbreite (Anteil W),
# cap = größte Schrift (Anteil W), gap = Abstand zwischen den Zeilen (Anteil der Schriftgröße), sy = Höhe strecken.
CAP_PROF = {
    "soft":    {"font": "arimo", "case": "lower", "per": (3, 16), "maxw": 0.66, "cap": 0.13, "gap": 0.22, "align": "justify", "fx": "soft"},
    "marker":  {"font": "marker", "case": "marker", "per": (3, 16), "maxw": 0.66, "cap": 0.15, "gap": 0.2, "align": "center", "fx": "marker"},
    "copy":    {"font": "anton", "case": "upper", "per": (3, 13), "maxw": 0.68, "cap": 0.16, "gap": 0.1, "align": "center", "fx": "copy"},
    "crt":     {"font": "shoulders", "case": "upper", "per": (3, 14), "maxw": 0.66, "cap": 0.15, "gap": 0.1, "sy": 1.3, "ws": 1.3, "align": "center", "fx": "crt"},
    "plakat":  {"font": "archivoc", "case": "upper", "per": (2, 11), "maxw": 0.72, "cap": 0.28, "gap": 0.06, "ws": 1.7, "align": "stack", "fx": "solid"},
    "sticker": {"font": "bagel", "case": "lower", "per": (3, 13), "maxw": 0.66, "cap": 0.15, "gap": 0.16, "tilt": 4.0, "align": "center", "fx": "sticker"},
    "gotik":   {"font": "grenze", "case": "title", "per": (3, 15), "maxw": 0.68, "cap": 0.15, "gap": 0.18, "arch": 0.05, "align": "center", "fx": "gotik"},
    "mix":     {"font": "archivoc", "font2": "dafoe", "case": "upper", "per": (2, 11), "maxw": 0.7, "cap": 0.24, "cap2": 0.42, "gap": 0.06, "ws": 1.7, "align": "mix", "fx": "mix"},
    # v2.27 Mini-Musikvideo: schlicht wie ein Film-Untertitel, unten, immer gleich groß (Größe nach der kurzen Bildseite)
    # Beispiele 12.12.: klein, dezent, Unterkante knapp über dem Rand – Netflix-artig, gelbe Serifen-Kursive, clean linksbündig
    "film":    {"font": "arimosub", "case": "keep", "per": (8, 42), "maxw": 0.86, "cap": 0.042, "gap": 0.2, "minref": True, "align": "center", "fx": "sub", "maxl": 2},
    "filmgelb": {"font": "garamondi", "case": "keep", "per": (12, 66), "maxw": 0.9, "cap": 0.047, "gap": 0.16, "minref": True, "align": "center", "fx": "sub", "maxl": 2},
    "filmclean": {"font": "manrope", "case": "keep", "per": (6, 34), "maxw": 0.8, "cap": 0.04, "gap": 0.22, "minref": True, "align": "left", "fx": "sub", "maxl": 2},
    # v2.28 – „alle sehen gleich aus“: zwei klar andere dazu – Kasten (wie YouTube/Doku) und Schreibmaschine
    "filmbox": {"font": "arimosub", "case": "keep", "per": (8, 42), "maxw": 0.84, "cap": 0.04, "gap": 0.42, "minref": True, "align": "center", "fx": "box", "maxl": 2, "pad": 1.05},
    "filmmono": {"font": "courier", "case": "keep", "per": (7, 38), "maxw": 0.84, "cap": 0.042, "gap": 0.24, "minref": True, "align": "center", "fx": "sub", "maxl": 2},
    "digital": {"font": "doto", "case": "upper", "per": (3, 12), "maxw": 0.72, "cap": 0.11, "gap": 0.3, "align": "center", "fx": "led"},
    # v2.38 Vollschreiben: eigener Satz in burn_fill/fill_image – der Eintrag hier nur, damit Vorschau/Prüfungen den Stil kennen
    "fill":    {"font": "arimosub", "case": "keep", "per": (3, 16), "maxw": 0.93, "cap": 0.2, "gap": 0.13, "align": "justify", "fx": "soft"},
    "streu":   {"font": "archivon", "font2": "archivow", "case": "keep", "per": (3, 16), "maxw": 0.9, "cap": 0.2, "gap": 0.13,
                "align": "center", "fx": "soft"},   # v2.44 Collage: eigener Weg (burn_streu), Eintrag nur für Vorschau/Schriften
}
CAP_NEW = {k: v["font"] for k, v in CAP_PROF.items()}
CAP_BOIL = {"copy": (3, 0.125), "gotik": (3, 0.2)}   # v2.38: (Varianten, Sekunden je Bild) – lebendige Kopie / flimmernde Abnutzung
CAP_AUTO = ("#f4f4f0", "#111111")                 # v2.15 Farbe „Auto“: Weiß oder Schwarz je Zeile
CAP_AUTO_LOOK = {"crt": ("#6cf3ff", "#111111"), "sticker": ("#f4f4f0",), "film": ("#f4f4f0",),
                 "filmgelb": ("#f5d142",), "filmclean": ("#f4f4f0",), "filmbox": ("#f4f4f0",), "filmmono": ("#f1e8d6",)}   # Röhre leuchtet cyan, Sticker ist immer lesbar
CAP_ACCENT = "#ff2a3a"                            # Mix: rote Schreibschrift (wie „Destiny“, „Girls Don't Cry“)
# v2.37 – „Mix ist kacke, dass es immer die gleiche Farbe ist – so 4 Farben wählen“: Farbe der Schreibschrift (style.acc), „wechsel“ = je Zeile eine
CAP_ACCENTS = {"rot": "#ff2a3a", "pink": "#ff3cf0", "gelb": "#ffd400", "cyan": "#3fe0ff"}
CAP_ANIMS = ("aus", "flacker", "wort", "tippen", "pop")
HALLU = re.compile(r"untertitel|zdf|amara|vielen dank f(ü|ue)rs zuschauen|thanks for watching|subscribe|abonnier", re.I)
WHISPER_MODELS = {}


def lazy_import(mod, pkgs, job=None, msg=None):
    """Importiert ein Paket; fehlt es, wird es einmalig installiert (ohne Neustart)."""
    import importlib
    try:
        return importlib.import_module(mod)
    except ImportError:
        pass
    if job and msg:
        job.say(msg)
    if not pip_install(pkgs):
        raise UserError("Konnte %s nicht installieren. Schick mir das Terminal-Fenster." % ", ".join(pkgs))
    import site
    try:
        site.addsitedir(site.getusersitepackages())
    except Exception:
        pass
    importlib.invalidate_caches()
    return importlib.import_module(mod)


def font_path(key):
    name, rel = FONTS.get(key, FONTS["anton"])[:2]
    os.makedirs(FONTS_DIR, exist_ok=True)
    dst = os.path.join(FONTS_DIR, os.path.basename(rel))
    if os.path.isfile(dst) and os.path.getsize(dst) > 10000:
        return dst
    for local in (os.path.expanduser("~/Library/Fonts/" + os.path.basename(rel)),
                  "/Library/Fonts/" + os.path.basename(rel),
                  "/usr/share/fonts/truetype/google-fonts/" + rel):
        if os.path.isfile(local):
            shutil.copyfile(local, dst)
            return dst
    for base in ("https://raw.githubusercontent.com/google/fonts/main/", "https://github.com/google/fonts/raw/main/"):
        try:
            return download(base + urllib.parse.quote(rel), dst)
        except Exception as e:
            logline("Schrift %s nicht ladbar über %s: %r" % (name, base, e))
    for f in FONT_FALLBACK:
        if os.path.isfile(f):
            return f
    raise UserError("Schrift „%s“ konnte nicht geladen werden (Internet?)." % name)


def norm_word(w):
    return re.sub(r"[^\w']+", "", w.lower().replace("’", "'"))


def align_lyrics(words, lyrics):
    """Erkannte Wörter (mit Zeiten) auf deinen eingefügten Songtext legen: Schreibweise von dir, Timing von der Erkennung."""
    import difflib
    lyr, brk = [], set()
    for line in lyrics.strip().splitlines():
        ws = [w for w in line.split() if norm_word(w)]
        lyr += ws
        if ws:
            brk.add(len(lyr) - 1)              # Zeilenende im Songtext = natürliche Pause
    if not lyr or not words:
        return words
    a, b = [norm_word(w["w"]) for w in words], [norm_word(w) for w in lyr]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    blocks = [m for m in sm.get_matching_blocks() if m.size]
    if not blocks or sum(m.size for m in blocks) < max(2, len(words) * 0.25):
        return words                       # passt nicht zusammen → Erkennung behalten
    # Bereich im Songtext, der im Ausschnitt vorkommt (erste bis letzte Übereinstimmung)
    j0 = max(0, blocks[0].b - blocks[0].a)
    j1 = min(len(lyr), blocks[-1].b + blocks[-1].size + (len(a) - blocks[-1].a - blocks[-1].size))
    times = {}
    for m in blocks:
        for k in range(m.size):
            times[m.b + k] = (words[m.a + k]["s"], words[m.a + k]["e"], m.a + k)
    t_first, t_last = words[0]["s"], words[-1]["e"]
    out, j, la = [], j0, -1
    while j < j1:
        if j in times:
            s, e, la = times[j]
            out.append({"w": lyr[j], "s": s, "e": e, "br": j in brk})
            j += 1
            continue
        k = j
        while k < j1 and k not in times:
            k += 1
        na = times[k][2] if k in times else len(words)
        # Zeitspanne der erkannten (aber anders geschriebenen) Wörter zwischen den Treffern
        ps = words[la + 1]["s"] if la + 1 < na else (out[-1]["e"] if out else t_first)
        ns = words[na - 1]["e"] if na - 1 > la else (times[k][0] if k in times else t_last)
        n = k - j
        step = max(0.08, (ns - ps) / max(1, n))
        for q in range(n):
            out.append({"w": lyr[j + q], "s": ps + q * step, "e": ps + (q + 1) * step, "br": (j + q) in brk})
        j = k
    return out or words


def tidy_words(words):
    """Whisper hängt Pausen gern an ein Wort an (Wort „beginnt“ schon in der Stille oder hört erst
    viel später auf). Solche überlangen Wörter auf eine realistische Sprechdauer kürzen –
    und zwar an der Seite, an der das Wort am Nachbarn „klebt“. So erscheint Text nicht in Pausen."""
    out = [dict(w) for w in words]
    for i, w in enumerate(out):
        est = 0.16 + 0.07 * max(1, len(norm_word(w["w"])))
        d = w["e"] - w["s"]
        if d <= 2.0 * est:
            continue
        prev_e = out[i - 1]["e"] if i else 0.0
        next_s = out[i + 1]["s"] if i + 1 < len(out) else w["e"] + 9
        glued_before = w["s"] - prev_e < 0.06
        glued_after = next_s - w["e"] < 0.06
        keep = 1.5 * est
        if glued_before and (not glued_after or (i == 0 and w["s"] < 0.15)):
            w["s"] = round(w["e"] - keep, 3)      # Start lag zu früh (in der Pause davor)
        else:
            w["e"] = round(w["s"] + keep, 3)      # Ende lag zu spät (in der Pause danach)
    return out


# v2.24 – Bericht 11.12.: „bei den Lyrics muss ich immer noch viel Hand anlegen – Slang und Verständlichkeit“. Ausgewertet: 102
# Korrekturen, fast jede nur einmal („Takoya → Tag Heuer“, „schau dich → shawty“, „meinem → meim“) – eine Ersetzungsliste bringt
# nichts. Whisper soll stattdessen VORHER wissen, wie du redest: Hotwords = dein Wortschatz (Wörter, die du in Korrekturen neu
# geschrieben hast, zählen dreifach; dazu Wörter aus allen von dir bearbeiteten Zeilen), und bei neuen Songs deine Zeilen aus anderen
# Songs als Schreibweise-Vorlage (Whisper übernimmt Stil und Schreibweise des Prompts: „meim“, „spieln“, „is“).
LEX_SKIP = set("""ich du er sie es wir ihr nicht auch noch schon mal dann jetzt hier da was wer wie so ja nein mehr
immer alles alle ganz gar nur sein bin bist ist sind war hab habe hat haben mach macht machen geht gehen kommt kommen will kann
mir dir mich dich uns euch ihm ihn neu neue neues neuer genau viel viele nett davor danach warn musste muss wow yeah okay oh ey
schwarz weiß gut gute guten heute morgen nacht tag""".split())


def lyric_lexicon(limit=36):
    """Dein Wortschatz für die Erkennung (häufigste zuerst, Schreibweise wie bei dir)."""
    from collections import Counter
    cnt, case = Counter(), {}

    def add(text, w8):
        for raw in re.findall(r"[A-Za-zÄÖÜäöüß*'][\wÄÖÜäöüß*'-]*", str(text or "")):
            k = raw.lower().strip("'-")
            if len(k) < 3 or k in LEX_SKIP or k in FUNC_WORDS or k.isdigit():
                continue
            cnt[k] += w8
            case.setdefault(k, Counter())[raw] += 1
    try:
        files = [f for f in os.listdir(LYRICS_DIR) if f.endswith(".json")]
    except OSError:
        files = []
    for f in files:
        for l in load_json(os.path.join(LYRICS_DIR, f), {}).get("lines") or []:
            if l.get("u"):
                add(re.sub(r"/", " ", l.get("t") or ""), 1)
    for e in read_events(60000):
        if e.get("type") == "ui" and e.get("k") == "set" and str(e.get("el") or "").startswith("Textzeile") and " → " in str(e.get("v") or ""):
            a, b = str(e["v"]).split(" → ", 1)
            old = {w.lower() for w in a.split()}
            add(" ".join(w for w in b.split() if w.lower() not in old), 3)     # was Whisper falsch hatte, zählt mehr
    best = [k for k, n in cnt.most_common() if n >= 2][:limit]
    return [case[k].most_common(1)[0][0] for k in best]


def style_prompt(exclude_key=None, chars=320):
    """Deine bearbeiteten Zeilen aus ANDEREN Songs (neueste zuerst) – für Songs ohne eigenes Gedächtnis."""
    out = []
    try:
        files = sorted((f for f in os.listdir(LYRICS_DIR) if f.endswith(".json")),
                       key=lambda f: -os.path.getmtime(os.path.join(LYRICS_DIR, f)))
    except OSError:
        files = []
    for f in files:
        if exclude_key and f[:-5] == exclude_key:
            continue
        for l in sorted(load_json(os.path.join(LYRICS_DIR, f), {}).get("lines") or [], key=lambda l: l.get("s", 0)):
            if l.get("u"):
                out.append(re.sub(r"\s*/\s*", " ", l.get("t") or ""))
        if sum(len(x) + 1 for x in out) > chars:
            break
    return " ".join(out)[-chars:]


def get_whisper(fw, name, say):
    if name not in WHISPER_MODELS:
        say("Lade Sprachmodell „%s“ … (beim ersten Mal einmalig %s Download)" % (name, "~1,6 GB" if name != "small" else "~480 MB"), 20)
        try:
            WHISPER_MODELS[name] = fw.WhisperModel(name, device="cpu", compute_type="int8")
        except Exception as e:
            if name == "small":
                raise
            logline("Turbo-Modell nicht ladbar (%r) → nehme medium" % e)
            name = "medium"
            WHISPER_MODELS[name] = fw.WhisperModel(name, device="cpu", compute_type="int8")
    return WHISPER_MODELS[name]


def _norm_tokens(text):
    return [t for t in (re.sub(r"[^a-zäöüß0-9']", "", w.lower().replace("*", "")) for w in re.sub(r"/", " ", text).split()) if t]


def _edits(a, b):
    """Wort-Editierdistanz (so viele Wörter müsstest du ändern/löschen/ergänzen)."""
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        cur = [i] + [0] * len(b)
        for j, y in enumerate(b, 1):
            cur[j] = min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (x != y))
        prev = cur
    return prev[-1]


def sep_windows(maxn=3, span=20.0):
    """Ausschnitte (≤ span s) aus deinen Songs, in denen ALLE Zeilen von dir korrigiert sind → [(sid, key, a, b, lines)]."""
    songs = {}
    for f in os.listdir(SONGS) if os.path.isdir(SONGS) else []:
        if f.endswith(".json") and not f.endswith(".beats.json"):
            sid = f[:-5]
            if os.path.isfile(os.path.join(SONGS, sid)):
                songs.setdefault(song_key(sid)[0], []).append(sid)
    out = []
    try:
        files = sorted((f for f in os.listdir(LYRICS_DIR) if f.endswith(".json")),
                       key=lambda f: -os.path.getmtime(os.path.join(LYRICS_DIR, f)))
    except OSError:
        files = []
    for f in files:
        key = f[:-5]
        if key not in songs:
            continue
        ls = sorted(load_json(os.path.join(LYRICS_DIR, f), {}).get("lines") or [], key=lambda l: l["s"])
        best = None
        for i in range(len(ls)):
            j, words = i, 0
            while j < len(ls) and ls[j]["e"] - ls[i]["s"] <= span and ls[j].get("u"):
                words += len(_norm_tokens(ls[j]["t"]))
                j += 1
            if j - i >= 4 and words >= 12 and (best is None or words > best[0]):
                best = (words, ls[i]["s"] - 0.4, ls[j - 1]["e"] + 0.4, ls[i:j])
        if best:
            out.append((sorted(songs[key])[-1], key, max(0.0, best[1]), best[2], best[3]))
        if len(out) >= maxn:
            break
    return out


class TuneStop(Exception):
    pass


ASR_LOCK = threading.Lock()       # v2.34: Erkennung im Hintergrund-Test und deine Erkennung nie gleichzeitig auf demselben Modell


def sep_windows_sig(wins):
    return "|".join("%s:%.1f-%.1f:%d" % (k, a, b, len(ls)) for _, k, a, b, ls in wins)


def asr_tune(say=lambda m, *a: None, stop=lambda: False):
    """Misst an deinen korrigierten Zeilen (= Musterlösung): wie viele Wörter wären falsch, wie weit liegen Zeilenanfänge daneben,
    wie lange dauert es – einmal ohne, einmal mit Stimm-Trennung. Nur was messbar besser ist (≥ 10 % oder ≥ 3 Wörter weniger falsch),
    wird übernommen. stop() → abbrechen (du hast selbst etwas gestartet)."""
    wins = sep_windows()
    if not wins:
        raise UserError("Noch zu wenig korrigierter Text: Ich brauche Ausschnitte mit mindestens 4 Zeilen, die du bearbeitet hast.")
    fw = lazy_import("faster_whisper", ["faster-whisper"], None, None)
    model = get_whisper(fw, "large-v3-turbo", say)
    lex = lyric_lexicon()
    import inspect
    import difflib
    kw = {"hotwords": " ".join(lex)} if lex and "hotwords" in inspect.signature(model.transcribe).parameters else {}
    sh = timing_shift()
    res = {False: {"err": 0, "ref": 0, "t": 0.0, "dt": []}, True: {"err": 0, "ref": 0, "t": 0.0, "dt": []}}
    sep_model(say)                                       # einmal laden, damit das nicht in die Zeit zählt
    for k, (sid, key, a, b, lines) in enumerate(wins):
        ref = [t for l in lines for t in _norm_tokens(l["t"])]
        for use in (False, True):
            if stop():
                raise TuneStop()
            say("Test %d/%d (%s): %s …" % (k + 1, len(wins), key[:30], "mit Trennung" if use else "ohne Trennung"),
                10 + 80 * (2 * k + use) / (2 * len(wins)))
            t0 = time.time()
            audio = asr_audio(os.path.join(SONGS, sid), a, b, use)
            words, _ = asr_words(model, audio, "de", style_prompt(key), kw, b - a)
            voice = vocal_regions(audio)
            if voice:
                words = gate_words(words, voice)
            words = tidy_words(words)
            if sh and words:
                words = shift_words(words, sh, b - a)
            r = res[use]
            r["t"] += time.time() - t0
            hyp = [t for w in words for t in _norm_tokens(w["w"])]
            r["err"] += _edits(ref, hyp)
            r["ref"] += len(ref)
            hw = [(t, w["s"]) for w in words for t in _norm_tokens(w["w"])[:1]]   # Zeilenanfang: erstes Wort wiederfinden
            sm = difflib.SequenceMatcher(None, ref, [t for t, _ in hw], autojunk=False)
            pos, starts = 0, []
            for l in lines:
                starts.append((pos, l["s"]))
                pos += len(_norm_tokens(l["t"]))
            mp = {}
            for blk in sm.get_matching_blocks():
                for q in range(blk.size):
                    mp[blk.a + q] = blk.b + q
            for p_, s_ in starts:
                if p_ in mp:
                    r["dt"].append(abs(hw[mp[p_]][1] + a - s_))
            logline("STIMM-TEST %s %s: %d/%d Wörter falsch, %.1f s" % (key, "mit" if use else "ohne", _edits(ref, hyp), len(ref),
                                                                         time.time() - t0))
    off, on = res[False], res[True]
    w_off, w_on = off["err"] / float(max(1, off["ref"])), on["err"] / float(max(1, on["ref"]))
    dt = lambda r: sum(r["dt"]) / len(r["dt"]) if r["dt"] else None
    better = on["err"] < off["err"] and (on["err"] <= off["err"] * 0.9 or off["err"] - on["err"] >= 3)   # gleich gut = aus (nur langsamer)
    out = {"on": bool(better), "n": len(wins), "words": off["ref"], "err_off": off["err"], "err_on": on["err"],
           "wer_off": round(w_off, 3), "wer_on": round(w_on, 3), "t_off": round(off["t"] / len(wins), 1),
           "t_on": round(on["t"] / len(wins), 1), "dt_off": dt(off) and round(dt(off), 2), "dt_on": dt(on) and round(dt(on), 2),
           "date": time.strftime("%Y-%m-%d %H:%M"), "sig": sep_windows_sig(wins)}
    c = load_json(CFG, {})
    c["sep_test"] = out
    save_json(CFG, c)
    logline("STIMM-TEST ERGEBNIS: %s" % json.dumps(out, ensure_ascii=False))
    say("Ohne Trennung: %d von %d Wörtern falsch (%.0f %%), %.0f s · Mit Trennung: %d falsch (%.0f %%), %.0f s"
        % (off["err"], off["ref"], 100 * w_off, out["t_off"], on["err"], 100 * w_on, out["t_on"]), 100)
    return out


def sep_test(job):
    job.result = asr_tune(job.say)


# v2.34 – „Punkt vier soweit es Sinn macht – bisher hat das Lernen nicht viel gebracht“: Der Test läuft jetzt von selbst im Hintergrund,
# sobald es neue korrigierte Stellen gibt, nie während du etwas renderst oder erkennst (dann bricht er sofort ab). Er übernimmt nur, was
# gemessen besser ist, und die Oberfläche zeigt die Zahl („bei deinen Songs 22 % → 16 % Wörter falsch“). REELGEN_NO_TUNE=1 schaltet ab.
TUNE = {"state": "", "msg": ""}


def tune_due():
    if os.environ.get("REELGEN_NO_TUNE") or (load_json(CFG, {}).get("sep") or "auto") != "auto":
        return None
    c = load_json(CFG, {})
    t = c.get("sep_test") or {}
    fail = c.get("tune_fail") or {}
    if fail.get("until", 0) > time.time():
        return None
    wins = sep_windows()
    if len(wins) < 2:
        return None
    if t.get("sig") == sep_windows_sig(wins):
        return None                                      # nichts Neues korrigiert seit dem letzten Test
    try:
        last = time.mktime(time.strptime(t.get("date", ""), "%Y-%m-%d %H:%M"))
    except (ValueError, OverflowError):
        last = 0
    return wins if time.time() - last > 6 * 3600 else None


def tune_loop():
    time.sleep(600)                                      # nicht direkt beim Start (da lädt eh schon viel)
    busy = lambda: any(j.state == "running" for j in JOBS.values())
    while True:
        try:
            if not busy() and tune_due():
                TUNE.update(state="running", msg="Teste die Erkennung an deinen korrigierten Zeilen …")
                logline("=== ERKENNUNG SELBST-TEST (Hintergrund) ===")
                out = asr_tune(lambda m, *a: TUNE.update(msg=m), busy)
                TUNE.update(state="done", msg="")
                logline("SELBST-TEST: Stimm-Trennung %s (%d → %d Wörter falsch von %d)" % ("AN" if out["on"] else "aus", out["err_off"],
                                                                                    out["err_on"], out["words"]))
        except TuneStop:
            TUNE.update(state="", msg="")
            logline("SELBST-TEST abgebrochen – du hast selbst etwas gestartet; später nochmal")
        except Exception as e:
            TUNE.update(state="", msg="")
            logline("SELBST-TEST geht nicht: %s" % str(e)[-200:])
            c = load_json(CFG, {})
            c["tune_fail"] = {"until": time.time() + 7 * 86400, "why": str(e)[-200:]}
            save_json(CFG, c)
        time.sleep(900)


def run_sep_test(job):
    try:
        sep_test(job)
        job.state, job.progress = "done", 100
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Test fehlgeschlagen: %s" % e


def asr_audio(path, start, end, sep=False, say=lambda m, *a: None):
    """Ausschnitt (mit 0,3 s Vorlauf) als 16-kHz-Mono-Zahlen. sep: vorher die Stimme vom Beat trennen (Demucs), sonst nur filtern
    (Mitte L+R, Bass und Zischen raus). Audio selbst einlesen – so braucht faster-whisper kein PyAV
    (manche PyAV-Versionen passen nicht → „unexpected keyword argument 'metadata_errors'“)."""
    import wave
    np = lazy_import("numpy", ["numpy"])
    wav = os.path.join(TMP, "asr_%s.wav" % uuid.uuid4().hex[:8])
    a0, dur = max(0.0, start - 0.3), end - start + 0.6
    done = False
    if sep:
        try:
            t0 = time.time()
            separate_vocals(path, a0, dur, wav, say)
            say("Stimme vom Beat getrennt (%.0f s)" % (time.time() - t0), 40)
            done = True
        except Exception as e:
            logline("STIMM-TRENNUNG FEHLER: %s" % str(e)[-300:])
            say("Stimm-Trennung ging nicht – erkenne ohne")
    if not done:
        run_ff(["-ss", "%.3f" % a0, "-t", "%.3f" % dur, "-i", path,
                "-af", "pan=mono|c0=0.5*c0+0.5*c1,highpass=f=140,lowpass=f=7500,dynaudnorm", "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", wav])
    try:
        with wave.open(wav, "rb") as wf:
            x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
        # v2.34: Ausschnitt ab 0:00 hatte KEINEN Vorlauf, asr_words/vocal_regions ziehen aber immer 0,3 s ab → alle Wörter 0,3 s zu früh.
        # Fehlenden Vorlauf mit Stille auffüllen, damit es immer genau 0,3 s sind.
        miss = int(round((0.3 - (start - a0)) * 16000))
        if miss > 0:
            x = np.concatenate([np.zeros(miss, np.float32), x])
        return x
    finally:
        try:
            os.remove(wav)
        except OSError:
            pass


def junk_word(t):
    """v2.34 – Bruchstücke, die Whisper bei Ton ohne (klare) Stimme erfindet: „-0“, „-128“, „-c“, „-hung“ (Log 14.12. 18:53:
    „T -Rex -en -hung M | -128 -0 -1 -0 -0 | -0 -0 -n -c -c“). Echte Zahlen wie „300“ oder „100k“ bleiben."""
    t = t.strip()
    core = re.sub(r"[^\w]", "", t)
    if not core:
        return True
    if t.startswith("-") and (len(core) <= 4 or core.isdigit()):
        return True
    return False


def drop_junk(words):
    """Bruchstücke raus, dazu Wiederholungs-Schleifen (dasselbe Einzelzeichen ≥ 3× hintereinander) und Abschnitte, die zu mehr als
    40 % aus Bruchstücken bestehen (dann ist der ganze Abschnitt erfunden)."""
    out, run = [], 0
    for i, w in enumerate(words):
        if junk_word(w["w"]):
            continue
        same = out and norm_word(out[-1]["w"]) == norm_word(w["w"]) and w["s"] - out[-1]["e"] < 0.3
        run = run + 1 if same else 0
        if run >= 2 and len(norm_word(w["w"])) <= 1:     # „c c c“ – aber „ja ja ja ja“ ist echter Rap und bleibt
            continue
        out.append(w)
    return out


def asr_words(model, audio, lang, prompt, kw, length):
    """Whisper laufen lassen → Wörter mit Zeiten relativ zum Ausschnitt (ohne den 0,3-s-Vorlauf), Halluzinationen raus."""
    with ASR_LOCK:
        return _asr_words(model, audio, lang, prompt, kw, length)


def _asr_words(model, audio, lang, prompt, kw, length):
    segs, info = model.transcribe(audio, language=lang, word_timestamps=True, vad_filter=False, beam_size=5,
                                  condition_on_previous_text=False, initial_prompt=prompt or None, **kw)
    words = []
    for sg in segs:
        if HALLU.search(sg.text or "") or (getattr(sg, "no_speech_prob", 0) > 0.75 and sg.avg_logprob < -0.9):
            continue
        sw = [w for w in (sg.words or []) if (w.word or "").strip()]
        if sw and sum(junk_word(w.word) for w in sw) > 0.4 * len(sw):
            logline("ERKENNUNG: Abschnitt verworfen (Bruchstücke): %s" % (sg.text or "")[:120])
            continue
        for w in sg.words or []:
            t = (w.word or "").strip()
            if not t:
                continue
            s, e = w.start - 0.3, w.end - 0.3           # wieder auf den Ausschnitt beziehen
            if e <= 0 or s >= length:
                continue
            words.append({"w": t, "s": round(max(0.0, s), 3), "e": round(min(length, e), 3),
                          "p": round(getattr(w, "probability", 1.0), 2)})
    return drop_junk(words), info


# v2.25 – „wenn die 10–20 Sekunden dazu führen, dass ich deutlich weniger korrigieren muss, dann natürlich – sonst hinfällig.
# Das müsste man herausfinden können.“ Stimm-Trennung mit Demucs (htdemucs, Meta, MIT-Lizenz, 84 MB) vor der Erkennung. Läuft
# ohne torchaudio (nur torch, das mit der Takt-KI kommt). Ob es bei DIR hilft, misst sep_test() an deinen korrigierten Zeilen.
DEMUCS_URL = "https://dl.fbaipublicfiles.com/demucs/hybrid_transformer/955717e8-8726e21a.th"
_SEP = []


def sep_wanted():
    """Einstellung „Stimme trennen“: an / aus / auto (= Testergebnis; ohne Test aus – erst messen, dann warten lassen)."""
    c = load_json(CFG, {})
    mode = c.get("sep") or "auto"
    if mode in ("an", "aus"):
        return mode == "an"
    return bool((c.get("sep_test") or {}).get("on"))


def sep_model(say=lambda m, *a: None):
    if _SEP:
        return _SEP[0]
    import importlib
    import platform
    if sys.platform == "darwin" and platform.machine() != "arm64":
        raise UserError("Die Stimm-Trennung braucht einen Mac mit Apple-Chip")
    try:
        importlib.import_module("torch")
    except ImportError:
        say("Einmalig: installiere PyTorch (ca. 140 MB) …")
        if not pip_install(["torch", "numpy", "einops"]):
            raise UserError("PyTorch ließ sich nicht installieren")
        _user_site_refresh()
    import torch
    try:
        importlib.import_module("torchaudio")
    except Exception:                                    # openunmix (von Demucs genutzt) importiert torchaudio – Ersatz reicht
        ta = _torchaudio_shim(torch)
        sys.modules.setdefault("torchaudio", ta)
        sys.modules.setdefault("torchaudio.transforms", ta.transforms)
    try:
        importlib.import_module("demucs.apply")
    except ImportError:
        say("Einmalig: installiere die Stimm-Trennung (Demucs) …")
        pip_install(["einops", "tqdm", "pyyaml"])
        if not pip_install(["demucs", "openunmix", "julius"], opts=["--no-deps"]):   # ohne torchaudio (gibt es für 3.14 nicht)
            raise UserError("Demucs ließ sich nicht installieren")
        _user_site_refresh()
    from demucs.states import load_model
    os.makedirs(MODELS, exist_ok=True)
    ck = os.path.join(MODELS, "htdemucs-955717e8.th")
    if not os.path.isfile(ck) or os.path.getsize(ck) < 1000000:
        say("Einmalig: lade das Modell zur Stimm-Trennung (ca. 84 MB) …")
        download(DEMUCS_URL, ck)
    m = load_model(ck)
    m.eval()
    _SEP.append(m)
    return m


def separate_vocals(path, a0, dur, out_wav, say=lambda m, *a: None):
    """Nur die Stimme aus dem Ausschnitt → 16-kHz-Mono-WAV (Hochpass + dynaudnorm wie sonst)."""
    with SEP_LOCK:
        return _separate_vocals(path, a0, dur, out_wav, say)


SEP_LOCK = threading.Lock()


def _separate_vocals(path, a0, dur, out_wav, say=lambda m, *a: None):
    np = lazy_import("numpy", ["numpy"])
    import torch
    m = sep_model(say)
    sr = m.samplerate
    r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.3f" % a0, "-t", "%.3f" % dur, "-i", path, "-f", "f32le", "-ac", "2",
                        "-ar", str(sr), "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    x = torch.from_numpy(np.frombuffer(r.stdout, dtype=np.float32).copy()).view(-1, 2).T
    if x.shape[1] < sr:
        raise RuntimeError("Ausschnitt zu kurz")
    ref = x.mean(0)
    mu, sd = ref.mean(), ref.std() + 1e-8
    from demucs.apply import apply_model
    torch.set_num_threads(max(1, (os.cpu_count() or 4) - 1))
    with torch.no_grad():
        out = apply_model(m, ((x - mu) / sd)[None], shifts=0, split=True, overlap=0.1, progress=False)[0]
    v = (out[m.sources.index("vocals")] * sd + mu).mean(0).clamp(-1, 1).numpy().astype(np.float32)
    p = subprocess.run([FFMPEG, "-v", "error", "-y", "-f", "f32le", "-ar", str(sr), "-ac", "1", "-i", "-",
                        "-af", "highpass=f=100,lowpass=f=8000,dynaudnorm", "-ar", "16000", "-c:a", "pcm_s16le", out_wav],
                       input=v.tobytes(), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError(p.stderr.decode("utf-8", "ignore")[-300:])


def transcribe(job):
    o = job.opts
    song = o.get("song") or {}
    path = os.path.join(SONGS, os.path.basename(str(song.get("id") or "")))
    if not os.path.isfile(path):
        raise UserError("Erst einen Song laden und den Ausschnitt wählen.")
    start, end = float(song.get("start") or 0), float(song.get("end") or 0)
    if end - start < 1:
        raise UserError("Der Ausschnitt ist zu kurz.")
    fw = lazy_import("faster_whisper", ["faster-whisper"], job,
                     "Einmalig: installiere die Spracherkennung (faster-whisper) … das dauert 1–3 Minuten.")
    quality = o.get("quality") or "best"
    name = "large-v3-turbo" if quality == "best" else "small"
    job.say("Schneide den Ausschnitt für die Erkennung …", 10)
    use_sep = sep_wanted()
    audio = asr_audio(path, start, end, use_sep, job.say)
    model = get_whisper(fw, name, job.say)
    job.say("Höre zu und schreibe mit …", 45)
    lyrics = (o.get("lyrics") or "").strip()
    lang = o.get("lang") or None
    prompt = lyrics[-600:]
    if not lyrics:
        # Song-Gedächtnis: deine Zeilen rund um den Ausschnitt als Schreibweise-Vorlage (Namen, Slang, Englisch)
        key, mem = lyrics_load(song.get("id"))
        near = [l["t"].replace("/", " ") for l in sorted(mem["lines"], key=lambda l: l["s"])
                if l["e"] > start - 40 and l["s"] < end + 40]
        prompt = " ".join(near)[-600:]
        if near:
            job.say("Nehme %d bekannte Zeilen aus dem Song-Gedächtnis als Vorlage" % len(near), 46)
        else:                                            # v2.24: neuer Song → deine Schreibweise aus anderen Songs
            prompt = style_prompt(key)
    kw = {}
    try:
        lex = lyric_lexicon()
        import inspect
        if lex and "hotwords" in inspect.signature(model.transcribe).parameters:
            kw["hotwords"] = " ".join(lex)
            job.say("Dein Wortschatz als Hilfe: %d Wörter (z. B. %s)" % (len(lex), ", ".join(lex[:5])), 47)
    except Exception as e:
        logline("Wortschatz: %r" % e)
    words, info = asr_words(model, audio, lang, prompt, kw, end - start)
    voice = vocal_regions(audio)
    if voice:
        words = gate_words(words, voice)
        job.say("Stimme erkannt in %d Abschnitten – Text steht nur, solange gesungen wird" % len(voice))
    words = tidy_words(words)
    if lyrics:
        n0 = len(words)
        words = align_lyrics(words, lyrics)
        job.say("Mit deinem Songtext abgeglichen (%d → %d Wörter)" % (n0, len(words)))
    sh = timing_shift()
    if sh and words:                                     # v2.22: aus deinen Zeitleisten-Korrekturen gelernt
        words = shift_words(words, sh, end - start)
        job.say("Timing nach deinen Korrekturen: Zeilen %+.2f s%s" % (sh["start"], (", Zeilenende +%.2f s" % sh["tail"]) if sh["tail"] > 0.04 else ""))
    t_ = load_json(CFG, {}).get("sep_test") or {}
    if t_.get("words"):                                  # v2.34: die gemessene Zahl zeigen statt „lernt“ zu behaupten
        w_ = t_["wer_on"] if use_sep else t_["wer_off"]
        job.say("Gemessen an deinen Korrekturen: ca. %d %% der Wörter musst du noch ändern%s"
                % (round(100 * w_), " (mit Stimm-Trennung, ohne wären es %d %%)" % round(100 * t_["wer_off"]) if use_sep else ""))
    job.say("%d Wörter erkannt (Sprache: %s)" % (len(words), getattr(info, "language", "?")), 100)
    logline("TEXT ERKANNT: " + " ".join("%s@%.2f-%.2f" % (w["w"], w["s"], w["e"]) for w in words)[:1500])
    job.result = {"words": words, "lang": getattr(info, "language", ""), "voice": voice or []}


# v2.22 – Bericht 10.12. 21:58: „die Texterkennung trifft nicht richtig, wann ich das sage“. Im Log: fast jede von Hand
# verschobene Zeile kam 0,5–0,9 s ZU FRÜH (Whisper legt Wortanfänge bei Gesang über Musik gern vor), Zeilenenden zu kurz.
# Lernen aus deinen Korrekturen: je Zeile (Sitzung + Text) erster → letzter Stand, Median über alle; ab 6 Zeilen angewendet.
_TL_RE = re.compile(r"^(.*?)\s+(-?[\d.]+)–(-?[\d.]+) → (-?[\d.]+)–(-?[\d.]+)\s*$")


def timing_shift(min_lines=6):
    first, last = {}, {}
    for e in read_events(80000):
        el = str(e.get("el") or "")
        if e.get("type") != "ui" or e.get("k") != "set" or not el.startswith("Zeitleiste"):
            continue
        m = _TL_RE.match(str(e.get("v") or ""))
        if not m:
            continue
        key = (e.get("sid"), m.group(1).strip())
        a, b, c, d = (float(m.group(i)) for i in range(2, 6))
        first.setdefault(key, (a, b))
        last[key] = (c, d)
    ds, de = [], []
    for k, (a, b) in first.items():
        c, d = last[k]
        if 0.03 < abs(c - a) < 2.0:
            ds.append(c - a)
        if 0.03 < abs(d - b) < 2.5:
            de.append(d - b)
    if len(ds) < min_lines:
        return None
    med = lambda v: sorted(v)[len(v) // 2]
    st = max(-0.3, min(0.8, med(ds)))
    tail = max(0.0, min(0.6, (med(de) if len(de) >= min_lines else st) - st))
    if abs(st) < 0.05 and tail < 0.05:
        return None
    return {"start": round(st, 2), "tail": round(tail, 2), "n": len(ds)}


def shift_words(words, sh, dur):
    """Alle Wörter um sh.start verschieben; das letzte Wort jeder Phrase (danach ≥ 0,3 s Pause) um sh.tail länger."""
    out = [dict(w, s=round(max(0.0, w["s"] + sh["start"]), 3), e=round(max(0.05, w["e"] + sh["start"]), 3)) for w in words]
    for i, w in enumerate(out):
        nxt = out[i + 1]["s"] if i + 1 < len(out) else dur
        if nxt - w["e"] >= 0.3:
            w["e"] = round(min(nxt - 0.05, w["e"] + sh["tail"]), 3)
        w["e"] = round(min(w["e"], dur), 3)
        if w["e"] <= w["s"]:
            w["e"] = round(w["s"] + 0.08, 3)
    return out


def vocal_regions(audio, sr=16000, offset=0.3):
    """Wo wird wirklich gesungen/gerappt? Silero-VAD (kommt mit faster-whisper) auf der vorgefilterten Stimme.
    Rückgabe: [[start, ende], …] in Sekunden relativ zum Ausschnitt – oder None, wenn das Ergebnis unbrauchbar ist
    (fast alles oder fast nichts „Stimme“ → bei lauter Musik passiert das, dann lieber nichts beschneiden)."""
    try:
        from faster_whisper.vad import get_speech_timestamps, VadOptions
        ts = get_speech_timestamps(audio, VadOptions(threshold=0.5, min_speech_duration_ms=120,
                                                     min_silence_duration_ms=200, speech_pad_ms=60), sampling_rate=sr)
    except Exception as e:
        logline("Stimm-Erkennung (VAD) nicht verfügbar: %r" % e)
        return None
    total = len(audio) / float(sr)
    reg = [[round(t["start"] / float(sr) - offset, 3), round(t["end"] / float(sr) - offset, 3)] for t in ts]
    reg = [[max(0.0, a), b] for a, b in reg if b > 0]
    cover = sum(b - a for a, b in reg) / max(0.1, total)
    if not reg or cover > 0.93 or cover < 0.04:
        return None
    return reg


def gate_words(words, reg):
    """Wörter auf die Stimm-Bereiche begrenzen: Text steht nur, solange wirklich gesungen wird.
    Ein Wort, das in eine Pause hineinragt, wird gekürzt; eins knapp daneben in den nächsten Bereich geschoben."""
    if not reg:
        return words
    out = []
    for w in words:
        s, e = w["s"], w["e"]
        hit = [r for r in reg if r[0] < e and r[1] > s]
        if hit:
            s2, e2 = max(s, hit[0][0] - 0.04), min(e, hit[-1][1] + 0.08)
        else:
            r = min(reg, key=lambda r: min(abs(r[0] - e), abs(r[1] - s)))
            gap = r[0] - e if r[0] >= e else s - r[1]
            if gap > 0.5:
                out.append(w)
                continue
            ln = min(e - s, r[1] - r[0])
            s2 = r[0] if r[0] >= e else max(r[0], r[1] - ln)
            e2 = s2 + ln
        if e2 - s2 < 0.12:
            e2 = s2 + 0.12
        out.append(dict(w, s=round(s2, 3), e=round(e2, 3)))
    return out


def run_transcribe(job):
    try:
        transcribe(job)
        job.state = "done"
        job.progress = 100
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Spracherkennung fehlgeschlagen: %s" % e
    logline("ERKENNUNG: " + (job.error or "ok"))


# ---------------------------------------------------------------- Songtext-Gedächtnis
# Pro Song (erkannt am Dateinamen, egal wie oft du ihn hochlädst) wird jede fertig bearbeitete Zeile mit
# ihrer Zeit im GANZEN Song gespeichert. Jeder Teil muss nur einmal erkannt/korrigiert werden – mit der
# Zeit liegt der komplette Songtext vor. Gespeichert in ~/ReelGenerator/lyrics/<song>.json.
LYRICS_DIR = os.path.join(HOME, "lyrics")
_LY_LOCK = threading.Lock()
# Wörter, auf denen eine Zeile ungern endet (gehören zum nächsten Wort: „von | der Brücke“ ist schlecht)
FUNC_WORDS = set("""der die das den dem des ein eine einen einem einer eines und oder aber doch denn weil dass wenn als
ob wie mit von vom zu zum zur auf aus in im ins an am ans aufs beim fürs bei für fur nach über uber unter vor hinter neben durch
gegen ohne um bis ich du er sie es wir ihr mein meine meinen meinem dein deine deinen deinem sein seine kein keine the a an and or but
of to in on at for with from by my your his her our their i you we they he she it is i'm im it's its no not just like""".split())


def file_sha1(path):
    import hashlib
    h = hashlib.sha1()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def song_key(sid):
    """Stabiler Schlüssel für einen Song: Dateiname ohne Endung (Upload-Zeitstempel egal)."""
    sid = os.path.basename(str(sid or ""))
    meta = load_json(os.path.join(SONGS, sid + ".json"), {})
    name = meta.get("name") or re.sub(r"^\d{8}-\d{6}_", "", sid)
    key = re.sub(r"[^a-z0-9äöüß]+", "-", os.path.splitext(name)[0].lower()).strip("-")[:60] or "song"
    return key, name


def song_duration(sid):
    import wave
    try:
        with wave.open(os.path.join(SONGS, os.path.basename(sid) + ".preview.wav"), "rb") as w:
            return w.getnframes() / float(w.getframerate())
    except Exception:
        return 0.0


def _merge_iv(ivs):
    out = []
    for a, b in sorted((float(a), float(b)) for a, b in ivs if b > a):
        if out and a <= out[-1][1] + 0.3:
            out[-1][1] = max(out[-1][1], b)
        else:
            out.append([a, b])
    return [[round(a, 2), round(b, 2)] for a, b in out]


def lyrics_load(sid):
    key, name = song_key(sid)
    d = load_json(os.path.join(LYRICS_DIR, key + ".json"), {})
    d.setdefault("lines", [])
    d.setdefault("covered", [])
    d.setdefault("name", name)
    return key, d


def lyrics_text(d):
    """Ganzer bekannter Songtext (deine Schreibweise, deine Zeilen) – für die Erkennung als Vorlage."""
    own = "\n".join(re.sub(r"\s*/\s*", " ", l["t"]) for l in sorted(d.get("lines") or [], key=lambda l: l["s"]))
    pasted = (d.get("pasted") or "").strip()
    return pasted if len(pasted) > len(own) else own


def lyrics_bonds():
    """Aus allen gespeicherten, von dir bearbeiteten Zeilen: welche Wortpaare du zusammenlässt (+) oder trennst (−),
    und wie viele Wörter deine Zeilen im Schnitt haben."""
    bond, lens = {}, []
    try:
        files = [f for f in os.listdir(LYRICS_DIR) if f.endswith(".json")]
    except OSError:
        files = []
    for f in files:
        ls = sorted(load_json(os.path.join(LYRICS_DIR, f), {}).get("lines") or [], key=lambda l: l["s"])
        for i, l in enumerate(ls):
            if not l.get("u"):
                continue
            ws = [norm_word(w) for w in re.sub(r"/", " ", l["t"]).split() if norm_word(w)]
            lens.append(len(ws))
            for a, b in zip(ws, ws[1:]):
                bond[a + "|" + b] = bond.get(a + "|" + b, 0) + 1
            nx = ls[i + 1] if i + 1 < len(ls) else None
            if nx and nx["s"] - l["e"] < 0.5 and ws:
                nws = [norm_word(w) for w in nx["t"].split() if norm_word(w)]
                if nws:
                    k = ws[-1] + "|" + nws[0]
                    bond[k] = bond.get(k, 0) - 1
    top = dict(sorted(bond.items(), key=lambda x: -abs(x[1]))[:3000])
    return {"bond": top, "avg": round(sum(lens) / len(lens), 2) if lens else 0, "n": len(lens)}


def lyrics_region(sid, start, end):
    key, d = lyrics_load(sid)
    start, end = float(start), float(end)
    lines = []
    for l in sorted(d["lines"], key=lambda l: l["s"]):
        if l["e"] <= start + 0.05 or l["s"] >= end - 0.05:
            continue
        lines.append({"t": l["t"], "s": round(max(0.0, l["s"] - start), 2), "e": round(min(end - start, l["e"] - start), 2)})
    cov = [[round(max(a, start) - start, 2), round(min(b, end) - start, 2)] for a, b in d["covered"] if b > start and a < end]
    frac = sum(b - a for a, b in cov) / max(0.1, end - start)
    dur, ddur = song_duration(sid), float(d.get("dur") or 0)
    return {"key": key, "name": d["name"], "lines": lines, "covered": cov, "frac": round(min(1.0, frac), 3),
            "text": lyrics_text(d), "pasted": d.get("pasted") or "", "parts": len(d["covered"]),
            "total_lines": len(d["lines"]), "dur_mismatch": bool(ddur and dur and abs(dur - ddur) > 1.0)}


def lyrics_store(sid, start, end, lines, pasted=None, edited=False):
    """Zeilen eines Ausschnitts ins Song-Gedächtnis legen (ersetzt, was dort vorher stand)."""
    start, end = float(start), float(end)
    with _LY_LOCK:
        key, d = lyrics_load(sid)
        new = []
        for l in lines or []:
            t = re.sub(r"\s+", " ", str(l.get("t") or "")).strip()[:200]
            try:
                s, e = float(l["s"]) + start, float(l["e"]) + start
            except (KeyError, TypeError, ValueError):
                continue
            if t and e > s:
                new.append({"t": t, "s": round(s, 2), "e": round(e, 2), "u": 1 if edited else 0})

        def inside(l):      # liegt eine alte Zeile überwiegend in diesem Ausschnitt?
            ov = min(l["e"], end) - max(l["s"], start)
            return ov > 0.5 * (l["e"] - l["s"])
        keep = [l for l in d["lines"] if not inside(l)]
        for l in new:       # angeschnittene Zeilen am Rand nicht doppelt speichern
            if not any(min(l["e"], k["e"]) - max(l["s"], k["s"]) > 0.5 * (l["e"] - l["s"]) for k in keep):
                keep.append(l)
        d["lines"] = sorted(keep, key=lambda l: l["s"])
        d["covered"] = _merge_iv(d["covered"] + [[start, end]])
        if pasted is not None and len(pasted.strip()) > 20:
            d["pasted"] = pasted.strip()[:20000]
        d["dur"] = round(song_duration(sid), 2) or d.get("dur") or 0
        d["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
        os.makedirs(LYRICS_DIR, exist_ok=True)
        save_json(os.path.join(LYRICS_DIR, key + ".json"), d)
    return key, len(new), len(d["lines"])


def split_two(words):
    """Beste Stelle für einen Umbruch in zwei Zeilen: möglichst gleich breit, nie nach „der/von/und …“."""
    best, bi = None, 1
    tot = sum(len(w) for w in words) + len(words) - 1
    for i in range(1, len(words)):
        left = sum(len(w) for w in words[:i]) + i - 1
        c = abs(2 * left - tot) / max(1, tot) * 4
        if norm_word(words[i - 1]) in FUNC_WORDS:
            c += 3
        if re.search(r"[,;:.!?]$", words[i - 1]):
            c -= 1.5
        if best is None or c < best:
            best, bi = c, i
    return [" ".join(words[:bi]), " ".join(words[bi:])]


SAFE_TOP, SAFE_BOTTOM = 0.11, 0.78    # (bis v2.45) Hochformat: oben Kopfzeile, unten Beschreibung – jetzt TEXT_FRAME

# v2.46 – Nachricht 20.12.: „auf Instagram und TikTok darf man nicht zu krass in die Breite gehen, weil da diese Optionen sind –
# man muss links und rechts Abstand lassen. Oben und unten darf man deutlich näher dran, natürlich nicht auf Anschlag, so wie
# es ein Mensch im Programm gesetzt hätte.“ Satzspiegel (Anteile: Rand links/rechts von W, oben, unten von H) je Format-Art.
# Vorher genau andersrum: Vollschreiben/Collage bis 3,5 % an die Seiten, oben 11 % und unten 21 % frei.
TEXT_FRAME = {"hoch": (0.1, 0.075, 0.09), "fast": (0.08, 0.065, 0.075), "quer": (0.085, 0.065, 0.065)}


def text_frame(W, H):
    """Fläche für Text (x0, x1, oben, unten) in Pixeln – seitlich Abstand für die Knöpfe der Apps, oben/unten knapp."""
    a = W / float(H)
    side, top, bot = TEXT_FRAME["hoch" if a < 0.7 else "quer" if a > 1.05 else "fast"]
    return W * side, W * (1 - side), H * top, H * (1 - bot)


def safe_y(y0, bh, W, H, pad=0):
    """Text innerhalb des Satzspiegels halten (v2.46: oben/unten knapp, in jedem Format). pad = leerer Rand des
    PNG-Kastens für Schein/Schatten, der darf drüber."""
    _, _, top, bot = text_frame(W, H)
    return int(max(top - pad, min(y0, bot - bh + pad)))


# v2.26 – Bericht 11.12. 22:29: Blocksatz „doch du bist / ein profi“ mit riesigen Lücken, zweite Zeile klebte links.
# Ursache: Bei Größe < 100 % wurde die Schrift gedeckelt, die Blocksatz-Zeile aber weiter auf die volle Kastenbreite
# gezogen (Lücken bis 1,2 × Schriftgröße), die letzte Zeile stand am linken Kastenrand. Jetzt wird jede Zeile als
# eigene Maske gesetzt, der Block ist so breit wie seine längste Zeile, Blocksatz nur bei kleinen Lücken.
# Gleichzeitig: Schrift-Profile nach den Beispielbildern (Röhre, Plakat, Sticker, Gotik, Mix, Digital) und
# Anzeige-Muster (Wort für Wort, Tippen, Pop). Vorschau und Video kommen aus DEMSELBEN Code (/api/capprev).
_FONT_CACHE = {}


def font_load(key, sz):
    """Schrift in Pixelgröße, mit Achsen für variable Schriften (Gewicht, Breite, Rundung). Je Thread zwischengespeichert –
    FreeType-Objekte sollen nicht von zwei Threads gleichzeitig benutzt werden."""
    from PIL import ImageFont
    sz = max(8, int(round(sz)))
    k = (key, sz, threading.get_ident())
    f = _FONT_CACHE.get(k)
    if f is not None:
        return f
    f = ImageFont.truetype(font_path(key), sz)
    ax = FONTS.get(key, FONTS["anton"])[3]
    if ax:
        want = ax if isinstance(ax, dict) else {"Weight": ax}
        try:
            f.set_variation_by_axes([want.get((a.get("name") or b"").decode("latin-1", "ignore"), a.get("default"))
                                     for a in f.get_variation_axes()])
        except Exception:
            pass
    if len(_FONT_CACHE) > 600:
        _FONT_CACHE.clear()
    _FONT_CACHE[k] = f
    return f


def fonts_prefetch():
    for k in sorted({f for p in CAP_PROF.values() for f in (p["font"], p.get("font2")) if f}):
        try:
            font_path(k)
        except Exception as e:
            logline("Schrift %s vorab laden: %r" % (k, e))


def cap_case(text, case, upper=False):
    if case == "lower":
        return text.upper() if upper else text.lower()
    if case == "marker":                                # Großbuchstaben, aber das „i“ bleibt klein (wie im Beispiel)
        return "".join("i" if ch in "iI" else ch.upper() for ch in text)
    if case == "upper":
        return text.upper()
    if case == "title":
        return text[:1].upper() + text[1:]
    return text


CAP_REF = "abends mit mir liegst du hier noch wach und denkst an alles was war und kommt"


def cap_wrap(ws, wl, sp, T, per0):
    """v2.31 – Umbruch nach echter Breite (Pixel) statt Zeichen: so wenig Zeilen wie nötig, dann ausgeglichen (alle Zeilen
    ähnlich breit, wie ein Grafiker setzt), nie auf „der/und/mit …“ enden, kein einsames Wort hinten. wl = Wortbreiten."""
    n = len(ws)
    if n <= 1:
        return [ws]

    def wid(i, j):
        return sum(wl[i:j]) + sp * (j - i - 1)
    k, cur, cnt = 1, 0, 0                               # gierig: wie viele Zeilen braucht es mindestens?
    for i in range(n):
        if cnt and (cnt >= per0 or wid(cur, i + 1) > T):
            k, cur, cnt = k + 1, i, 0
        cnt += 1
    if k == 1:
        return [ws]
    avg = wid(0, n) / k
    INF = float("inf")
    best = {(0, 0): (0.0, None)}                        # (Wörter gesetzt, Zeilen) → (Kosten, vorher)
    for li in range(k):
        for i in range(n):
            if (i, li) not in best:
                continue
            c0 = best[(i, li)][0]
            for j in range(i + 1, n + 1):
                if j - i > per0 + 1 or (wid(i, j) > T and j - i > 1):     # ein Wort mehr als üblich nur gegen Aufpreis
                    break
                if li == k - 1 and j < n:
                    continue
                w = wid(i, j)
                c = ((w - avg) / max(1.0, T)) ** 2
                if j < n and norm_word(ws[j - 1]) in FUNC_WORDS:
                    c += 0.25
                if j < n and re.search(r"[,;:.!?]$", ws[j - 1]):
                    c -= 0.12
                if j - i == 1 and n >= 3:
                    c += 0.12
                if j - i > per0:
                    c += 0.2
                key = (j, li + 1)
                if c0 + c < best.get(key, (INF,))[0]:
                    best[key] = (c0 + c, i)
    if (n, k) not in best:
        return [ws[i:i + max(1, per0)] for i in range(0, n, max(1, per0))]
    out, j, li = [], n, k
    while li:
        i = best[(j, li)][1]
        out.insert(0, ws[i:j])
        j, li = i, li - 1
    return out


# v2.45 – Bericht 20.12.: „bei allen Texten ist die Ausfüllung des Bildschirms in den verschiedenen Formaten nicht immer optimal“.
# Gemessen (v245/fillm.py, 11 Stile × 8 Formate): Satz und Umbruch richteten sich nach der KURZEN Bildseite – im Querformat stand
# deshalb ein schmaler, hoher Block wie im Hochformat in der Mitte (Blocksatz 16:9: 22 % der Breite, 21:9: 16 %; Plakat 24–32 %).
# Jetzt wächst mit der Breite des Formats: Blockbreite (bis zur echten Bildbreite), Wörter/Zeichen je Zeile und etwas die Schrift.
# Hochformat und Quadrat bleiben genau wie bisher (dort hast du Größe und Umbruch eingestellt), Untertitel (minref) auch.
def cap_wide(P, W, H):
    """0 bei Hoch/Quadrat, wächst mit dem Seitenverhältnis (16:9 ≈ 0,78, 21:9 ≈ 1,37 – gedeckelt bei 1,4)."""
    if P.get("minref") or W <= H:
        return 0.0
    return min(1.4, W / float(H) - 1.0)


def cap_per(P, W, H):
    """Wörter/Zeichen je Zeile fürs Format: quer mehr in eine Zeile statt hoher Stapel."""
    k = cap_wide(P, W, H)
    p0, p1 = P["per"]
    return (p0 + int(round(2.4 * k)), int(round(p1 * (1 + 0.35 * k))))


def cap_lines(text, look, upper=False, fit=None, per=None):
    """Zeilen als [(Wörter, Rolle)]. Rolle 0 = Hauptschrift, 1 = zweite Schrift (Mix: Schreibschrift).
    fit = (Schrift, Wortabstand, Zielbreite): v2.31 Umbruch nach Pixeln bei FESTER Größe (sonst nach Zeichen).
    per = (Wörter, Zeichen) je Zeile fürs Format (v2.45, cap_per), sonst das Profil."""
    P = CAP_PROF[look]
    per = per or P["per"]
    text = re.sub(r"\s+", " ", str(text).replace("'", "’")).strip()
    forced = [x.strip() for x in text.split("/") if x.strip()]
    words = " ".join(forced).split() or ["…"]

    def brk(ws, per):
        out, cur = [], []
        for w in ws:
            if cur and (len(cur) >= per[0] or len(" ".join(cur + [w])) > per[1]):
                out.append(cur)
                cur = []
            cur.append(w)
        out.append(cur)
        if len(out) > 1 and len(out[-1]) == 1 and len(out[-2]) >= 3:    # kein einsames Wort hinten, wenn's geht
            out[-1].insert(0, out[-2].pop())
        return out
    if P["align"] == "mix":
        if len(forced) > 1:
            ls = [(f.split(), k % 2) for k, f in enumerate(forced[:4])]
        elif len(words) == 1:
            ls = [(words, 0)]
        else:
            ns = min(3, max(1, int(round(len(words) * 0.4))))          # hinten 1–3 Wörter in Schreibschrift
            ls = [(l, 0) for l in brk(words[:-ns], per)] + [(words[-ns:], 1)]
        return [([cap_case(w, "upper" if r == 0 else "keep") for w in l], r) for l, r in ls]
    case = P["case"]
    if fit and P["align"] != "stack":
        f, wsf, T = fit
        cw = [cap_case(w, case, upper) if case != "title" else w for w in words]
        sp = f.getlength(" ") * wsf
        segs, k = ([f_.split() for f_ in forced[:4]] if len(forced) > 1 else [words]), 0
        ls = []
        for seg in segs:
            sw = cw[k:k + len(seg)]
            k += len(seg)
            ls += cap_wrap(sw, [f.getlength(w) for w in sw], sp, T, per[0] if not P.get("maxl") and len(segs) == 1 else 99)
        if case == "title":
            return [([cap_case(w, "title") if i == 0 and j == 0 else w for j, w in enumerate(l)], 0) for i, l in enumerate(ls)]
        return [(l, 0) for l in ls]
    ls = [l.split() for l in forced[:4]] if len(forced) > 1 else brk(words, per)
    maxl = P.get("maxl")                                # v2.28 nur Untertitel: höchstens 2 Zeilen (wie Netflix) – Reel-Stile bleiben wie sie sind
    if maxl and len(forced) <= 1 and len(ls) > maxl:             # zu viel Text → gleichmäßig auf maxl Zeilen verteilen (Schrift wird kleiner)
        cpl = int(math.ceil(len(" ".join(words)) / float(maxl)))
        while len(ls) > maxl:
            ls = brk(words, (99, cpl))
            cpl += 2
    if case == "title":                                 # nur der allererste Buchstabe groß, nicht jedes Wort
        return [([cap_case(w, "title") if i == 0 and j == 0 else w for j, w in enumerate(l)], 0) for i, l in enumerate(ls)]
    return [([cap_case(w, case, upper) for w in l], 0) for l in ls]


def _cap_vref(f, upper, text=""):
    """Feste Höhen der Schrift über/unter der Grundlinie (Versalhöhe bzw. Oberlänge, Unterlänge) – NICHT nach dem Text,
    sonst steht „ja“ anders als „Hoch“. v2.45: Versalien mit Umlaut-Punkten (ÄÖÜ) bekommen Platz dafür – bei Plakat
    (eng gestapelt) lagen die Punkte sonst in der Zeile darüber („FLÜSSIG“ las sich als „FLUSSIG“ + Punkt zwischen den Wörtern)."""
    top = -f.getbbox("H", anchor="ls")[1]
    if upper:
        if any(ch in "ÄÖÜ" for ch in text):
            top = max(top, -f.getbbox("Ü", anchor="ls")[1] + 0.04 * f.size)
        return float(top), 0.0
    return float(max(top, -f.getbbox("dhklb", anchor="ls")[1])), float(max(0, f.getbbox("gjpqy", anchor="ls")[3]))


def _cap_line_mask(words, f, gaps, sy=1.0, reveal=None, start=(0, 0)):
    """Eine Zeile als L-Maske, waagrecht eng beschnitten nach der VOLLEN Zeile (Teil-Einblendungen stehen gleich), senkrecht
    v2.31 der volle Schriftrahmen – gibt (Maske, Zähler, Grundlinie in der Maske) zurück.
    reveal: None = alles, ("w", k) = die ersten k Wörter (über alle Zeilen gezählt), ("c", k) = die ersten k Zeichen."""
    from PIL import Image, ImageDraw
    asc, desc = f.getmetrics()
    widths = [f.getlength(w) for w in words]
    tw = sum(widths) + sum(gaps)
    m = int(f.size * 0.5)
    im = Image.new("L", (int(tw) + 2 * m, asc + desc + 2 * m), 0)
    part = Image.new("L", im.size, 0) if reveal else None
    d, dp = ImageDraw.Draw(im), ImageDraw.Draw(part) if reveal else None
    x, (wi, ci) = float(m), start
    for j, (w, ww) in enumerate(zip(words, widths)):
        d.text((x, m), w, font=f, fill=255)
        if reveal:
            if reveal[0] == "w" and wi < reveal[1]:      # v2.30: ("w", k, kp) → Wörter ab kp erst halb (weich einblenden)
                dp.text((x, m), w, font=f, fill=255 if len(reveal) < 3 or wi < reveal[2] else 110)
            elif reveal[0] == "c" and ci < reveal[1]:
                dp.text((x, m), w[:max(0, reveal[1] - ci)], font=f, fill=255)
        wi += 1
        ci += len(w) + 1
        x += ww + (gaps[j] if j < len(gaps) else 0)
    bb = im.getbbox() or (0, 0, 1, 1)
    out = (part if reveal else im).crop((bb[0], 0, bb[2], im.height))
    if sy != 1.0:
        out = out.resize((out.width, max(1, int(round(out.height * sy)))), Image.LANCZOS)
    return out, (wi, ci), (m + asc) * sy


def cap_masks(text, style, W, H, reveal=None):
    """Setzt den Text nach dem Profil. Gibt (Masken {Rolle: float-Array}, meta) zurück.
    Alle Einblendungs-Stufen (reveal) haben exakt denselben Rahmen.
    v2.31 – Bericht 14.12. 21:01 „Text springt … muss immer an der gleichen Stelle sein, nicht unterschiedlich hoch“:
    (1) EINE Schriftgröße je Stil (wie ein Grafiker: feste Größe, Umbruch nach Breite) statt „jede Zeile füllt die Breite“
    – nur wenn's sonst nicht passt (lange Wörter, zu viele Zeilen), wird diese eine Zeile kleiner.
    (2) Zeilen stehen auf einem Grundlinien-Raster (Abstand aus der Schrift, nicht aus der Tinte – „ja“ und „Hoch“ gleich).
    (3) meta: l0 = Mitte der Versalhöhe der ersten Zeile (Anker), rows = Zeilen-Rahmen (Kasten), tref = Satzbreite."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    look = style.get("look")
    P = CAP_PROF[look]
    sz_f = max(0.4, min(2.0, float(style.get("size") or 1.0)))
    upr = bool(style.get("upper"))
    kw = cap_wide(P, W, H)                              # v2.45: Querformat füllt die Breite (vorher Block nach der kurzen Seite)
    per = cap_per(P, W, H)
    BW_ = W if (P.get("minref") or W <= H) else min(W, H * (1.15 + 1.2 * kw))
    fx0, fx1, _, _ = text_frame(W, H)
    T = min(P["maxw"] * BW_ * min(1.3, sz_f), fx1 - fx0)  # Zielbreite des Blocks – nie über den Satzspiegel (v2.46)
    cap = P["cap"] * (min(W, H) if P.get("minref") or W > H else W) * sz_f * (1 + 0.3 * kw)    # größte Schrift
    sy = P.get("sy", 1.0)
    wsf = P.get("ws", 1.0)
    tref = None
    if P["align"] in ("stack", "mix"):                  # jede Zeile so groß, dass sie die Blockbreite füllt (Plakat-Stil)
        lines = cap_lines(text, look, upr, per=per)
        keys = [P["font2"] if r == 1 else P["font"] for _, r in lines]
        nat = [font_load(k, 200).getlength(" ".join(l)) for (l, _), k in zip(lines, keys)]
        sizes = []
        for (l, r), n in zip(lines, nat):
            c = cap if r == 0 else P.get("cap2", 0.2) * (min(W, H) if W > H else W) * sz_f * (1 + 0.3 * kw)
            sizes.append(min(c, 200 * T * (0.92 if r else 1.0) / max(1.0, n)))
        if P["align"] == "mix":                         # v2.37 „Rechtsdrall – miteinander bündig, insgesamt mittig“: Schreibschrift nie
            mw = max([n * s_ / 200.0 for (_, r), n, s_ in zip(lines, nat, sizes) if r == 0] or [0])   # breiter als die Hauptzeile
            for i, ((_, r), n) in enumerate(zip(lines, nat)):                                      # (inkl. 7° Drehung)
                if r == 1 and mw:
                    sizes[i] = min(sizes[i], 0.97 * mw / (n / 200.0 * 0.9925 + 0.098))
    else:
        key = P["font"]
        ref = " ".join(cap_case(w, P["case"], upr) for w in (CAP_REF + " " + CAP_REF).split())[:per[1]].strip()
        f200 = font_load(key, 200)
        s = min(cap, 200 * T / max(1.0, f200.getlength(ref)))   # Satzgröße: eine volle Zeile (per[1] Zeichen) füllt die Breite
        tref = min(T, f200.getlength(ref) * s / 200.0)
        maxl = P.get("maxl") or 4
        s0 = s
        for _ in range(10):
            f = font_load(key, s)
            lines = cap_lines(text, look, upr, (f, wsf, T), per)
            sp = f.getlength(" ") * wsf
            wmax = max(sum(f.getlength(w) for w in l) + sp * (len(l) - 1) for l, _ in lines)
            if wmax > T * 1.001:                        # ein Wort allein ist zu breit → nur dann kleiner
                s *= max(0.5, T / wmax)
                continue
            if len(lines) > maxl and s > 0.72 * s0:
                s *= 0.9
                continue
            break
        lines = cap_lines(text, look, upr, (font_load(key, s), wsf, T), per)
        keys = [key] * len(lines)
        sizes = [s] * len(lines)
    # Höhe begrenzen (mehrere Zeilen in Plakat-Größe würden das halbe Bild zudecken)
    est = sum(s * (0.75 if P["case"] == "upper" else 1.0) * sy * (1 + P.get("gap", 0.2)) for s in sizes)
    if est > 0.4 * H:
        sizes = [s * 0.4 * H / est for s in sizes]
    main = max([s for s, (_, r) in zip(sizes, lines) if r == 0] or sizes)
    rend, cnt = [], (0, 0)
    for i_, ((l, r), k, s) in enumerate(zip(lines, keys, sizes)):
        f = font_load(k, s)
        gaps = [f.getlength(" ") * wsf] * (len(l) - 1)
        full, nxt, bl = _cap_line_mask(l, f, gaps, sy, None, cnt)    # nxt = Wörter/Zeichen bis hierher (über alle Zeilen)
        up = r == 0 and (P["case"] in ("upper", "marker") or (P["case"] == "lower" and upr))
        rend.append([l, r, f, s, gaps, full, cnt, bl, _cap_vref(f, up, " ".join(l) if i_ > 0 else "")])
        cnt = nxt
    BW = max(x[5].width for x in rend)
    if P["align"] == "justify":                         # Blocksatz nur, wenn die Lücken dabei klein bleiben
        for i, x in enumerate(rend):
            l, f, s, full = x[0], x[2], x[3], x[5]
            extra = BW - full.width
            if len(l) >= 3 and i < len(rend) - 1 and 0 < extra <= 0.4 * s * (len(l) - 1):   # v2.31: max. 0,4 × Größe je Lücke
                x[4] = [g + extra / (len(l) - 1) for g in x[4]]
                x[5] = _cap_line_mask(l, f, x[4], sy)[0]
                if abs(x[5].width - BW) > 2:            # Rundung/Unterschneidung: lieber normal gesetzt lassen
                    x[4] = [f.getlength(" ") * wsf] * (len(l) - 1)
                    x[5] = _cap_line_mask(l, f, x[4], sy)[0]
    gap_f = P.get("gap", 0.2)
    pos, base = [], 0.0
    for i, x in enumerate(rend):
        r, s, full, bl, (top, dsc) = x[1], x[3], x[5], x[7], x[8]
        if i == 0:
            base = top * sy
        elif r == 1:                                    # Mix: Schreibschrift greift ins untere Drittel darüber
            # v2.37 „manchmal sind die Abstände zu groß“: nach der echten Tinte statt der Oberlänge der Schrift setzen –
            # Mr Dafoe hat riesige Oberlängen, Wörter ohne hohe Buchstaben („cry“) hingen sonst weit unter der Hauptzeile
            rot = full.rotate(7, resample=Image.BICUBIC, expand=True)      # gedreht wird später – Tinte gedreht messen
            ib = rot.getbbox()
            it = ib[1] - (rot.height - full.height) / 2 if ib else bl - top * sy
            base += -0.08 * rend[i - 1][8][0] * sy + (bl - it)
        else:                                           # Grundlinien-Raster: Unterlänge davor + Durchschuss + Versalhöhe
            base += rend[i - 1][8][1] * sy + gap_f * s + top * sy
        if P["align"] == "left":
            px = 0.0
        elif P["align"] == "justify":                   # v2.29 „Linkstouch“: kurze letzte Zeile unter dem Block mitteln
            px = 0.0 if full.width >= BW - 2 else (BW - full.width) / 2
        elif r == 1:
            px = (BW - full.width) / 2                  # v2.37: bündig mittig unter der Hauptzeile (vorher +3 % nach rechts)
        else:
            px = (BW - full.width) / 2
        pos.append((px, base - bl, base))
    M = int(main * max(0.75, P.get("pad", 0.7) + 0.1)) + 4
    yend = max(py + x[5].height for x, (_, py, _) in zip(rend, pos))
    cw, ch = int(BW + 2 * M + 0.2 * BW), int(yend + 2 * M + P.get("arch", 0) * BW)
    rnd_t = random.Random(zlib.crc32(text.encode("utf-8", "ignore")))
    masks, rows = {}, []
    from PIL import ImageChops
    for li, (x, (px, py, base)) in enumerate(zip(rend, pos)):
        l, r, f, s, gaps, full, start, bl, (top, dsc) = x
        if reveal and reveal[0] == "l":                 # v2.30 „2 Zeilen zusammen“: Zeile für Zeile, wie gerappt
            im = full if li < reveal[1] else Image.new("L", full.size, 0)
        else:
            im = _cap_line_mask(l, f, gaps, sy, reveal, start)[0] if reveal else full
        if r == 1:                                      # Schreibschrift schräg drüber
            im = im.rotate(7, resample=Image.BICUBIC, expand=True)
            px -= (im.width - full.width) / 2
            py -= (im.height - full.height) / 2
        if r not in masks:
            masks[r] = Image.new("L", (cw, ch), 0)
        tmp = Image.new("L", (cw, ch), 0)
        tmp.paste(im, (int(round(M + 0.1 * BW + px)), int(round(M + py))))
        rows.append((M + base - top * sy, M + base + dsc * sy))
        masks[r] = ImageChops.lighter(masks[r], tmp)
    out = {}
    for r, im in masks.items():
        if P.get("tilt"):                               # Sticker: ganzer Block leicht schräg (je Text fest)
            im = im.rotate(rnd_t.choice((-1, 1)) * rnd_t.uniform(2.0, P["tilt"]), resample=Image.BICUBIC)
            rnd_t = random.Random(zlib.crc32(text.encode("utf-8", "ignore")))
        a = np.asarray(im, dtype=np.float32) / 255.0
        if P.get("arch"):                               # Gotik: Bogen nach oben (wie „Sticky“)
            xs = np.linspace(-1, 1, a.shape[1])
            sh = np.round(P["arch"] * BW * (xs ** 2)).astype(int)
            b = np.zeros_like(a)
            for c in np.unique(sh):
                cols = sh == c
                b[c:, cols] = a[:a.shape[0] - c, cols] if c > 0 else a[:, cols]
            a = b
        out[r] = a
    t0 = rend[0][8][0] * sy
    out_meta = {"main": main, "l0": M + pos[0][2] - t0 / 2.0, "lines": len(rend), "rows": rows,
                "lh": (rend[0][8][1] * sy + gap_f * rend[0][3] + t0), "tref": tref}
    return out, out_meta


def cap_reveal_plan(text, style, a, b, ws=None, r2=None):
    """Wann welcher Teil sichtbar wird: [(Zeit ab Zeilenstart, reveal oder ("s", Zoom))]. Letzter Eintrag = ganz.
    r2 = Start der zweiten Zeile bei „2 Zeilen zusammen“ (v2.30)."""
    anim = style.get("anim")
    dur = max(0.1, b - a)
    lines = cap_lines(text, style.get("look"), bool(style.get("upper")))
    words = [w for l, _ in lines for w in l]
    if r2 is not None and anim not in ("wort", "tippen") and len(lines) >= 2 and 0.15 < r2 - a < dur - 0.1:
        return [(0.0, ("l", 1)), (r2 - a, None)]        # erste Zeile, dann kommt die zweite dazu, wenn du sie rappst
    if anim == "wort" and len(words) > 1:
        n = len(words)
        if ws and len(ws) == n:                         # echte Wort-Zeiten aus der Erkennung
            ts = [max(0.0, min(dur - 0.1, float(t) - a)) for t in ws]
            ts[0] = 0.0
        else:                                           # sonst nach Wortlänge über ~80 % der Zeile verteilt
            wt = [len(w) + 2 for w in words]
            span = dur * 0.8
            ts, acc = [], 0.0
            for w_ in wt:
                ts.append(span * acc / sum(wt))
                acc += w_
        # v2.30 – „wenn ich schneller rappe, kommt es nicht hinterher und sieht abgehackt aus“: Wörter, die schneller als
        # STEP_MIN aufeinander folgen, kommen zusammen; jede Stufe blendet 2 Bilder lang weich ein (halb → ganz)
        STEP_MIN = 0.2
        steps = []                                      # [(Zeit, bis Wort k)]
        for k, t in enumerate(ts):
            if steps and (t - steps[-1][0] < STEP_MIN or k == 1 and t < STEP_MIN):
                steps[-1] = (steps[-1][0], k + 1)
            else:
                steps.append((t, k + 1))
        out, prev = [], 0
        for j, (t, k) in enumerate(steps):
            if t >= dur - 0.05:
                break
            nxt = steps[j + 1][0] if j + 1 < len(steps) else dur
            if j and nxt - t >= 0.14:
                out.append((t, ("w", k, prev)))
                out.append((t + 0.067, ("w", k) if k < n else None))
            else:
                out.append((t, ("w", k) if k < n else None))
            prev = k
        if not out or out[-1][1] is not None:
            last = out[-1][0] if out else 0.0
            out.append((min(dur - 0.05, max(last + 0.067, steps[-1][0])), None))
        return out
    if anim == "tippen" and ws and len(ws) == len(words) and len(words) > 1:
        # v2.32 – „jeder Modus hat sein anderes Zeitding, dadurch ist alles versetzt“: Tippen läuft jetzt wie „Wort für Wort“
        # nach deinen Wortzeiten – jedes Wort wird getippt, wenn du es sagst (Tempo je Buchstabe wie beim Schreiben, ≤ 0,05 s)
        ts = [max(0.0, min(dur - 0.1, float(t) - a)) for t in ws]
        ts[0] = 0.0
        out, off = [], 0
        for k, w in enumerate(words):
            nxt = ts[k + 1] if k + 1 < len(ts) else dur
            span = max(0.0, min(nxt - ts[k] - 0.02, 0.05 * len(w)))
            for j in range(1, len(w) + 1):
                t_ = ts[k] + span * (j - 1) / max(1, len(w))
                cnt = off + j
                if out and t_ - out[-1][0] < 0.033:         # schneller als ein Bild → zusammen
                    out[-1] = (out[-1][0], ("c", cnt))
                else:
                    out.append((t_, ("c", cnt)))
            off += len(w) + 1
        out[-1] = (out[-1][0], None)
        return out
    if anim == "tippen":
        n = len(" ".join(words))
        steps = max(2, min(12, n))
        span = min(0.55 * dur, 0.04 * n)
        out = [(span * k / steps, ("c", int(math.ceil(n * k / steps)))) for k in range(1, steps)]
        return [(0.0, ("c", 1))] + [o for o in out if o[1][1] > 1] + [(span, None)]
    if anim == "pop":
        zs = (0.62, 0.86, 1.05, 1.08, 1.03)
        return [(k / 30.0, ("s", z)) for k, z in enumerate(zs)] + [(len(zs) / 30.0, None)]
    return [(0.0, None)]


def _hex(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def _ink_bands(m, thr=0.1):
    """Zeilen im Maskenbild: zusammenhängende Zeilen-Bereiche mit Tinte (Lücke ≥ 2 px trennt)."""
    np = lazy_import("numpy", ["numpy"])
    rows = np.nonzero(m.max(axis=1) > thr)[0]
    if not len(rows):
        return []
    bands, a = [], rows[0]
    for r0, r1 in zip(rows, rows[1:]):
        if r1 - r0 > 2:
            bands.append((a, r0))
            a = r1
    bands.append((a, rows[-1]))
    return bands


def cap_fx(masks, look, size, color, boost, rnd, rows=None, accent=None, boil=0):
    """Masken → RGBA (float, nicht vormultipliziert) im Stil des Profils. rows = Zeilen-Rahmen aus cap_masks (Kasten)."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageFilter
    m = masks.get(0)
    if m is None:
        m = np.zeros_like(next(iter(masks.values())))
    acc = masks.get(1)
    h, w = m.shape
    layer = np.zeros((h, w, 4), np.float32)
    rgb = _hex(color)
    dark = sum(rgb) < 200

    def blur(a, r):
        if r < 0.3:
            return a
        return np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r)),
                          dtype=np.float32) / 255.0

    def dil(a, r):                                      # runde Verdickung um r Pixel (Unschärfe + Schwelle, schnell)
        return np.clip((blur(a, max(0.5, r / 1.2)) - 0.08) / 0.14, 0, 1)

    def shift(a, dx, dy=0):
        return np.roll(np.roll(a, int(dy), axis=0), int(dx), axis=1)

    def put(alpha, col):                                # „über“ zusammensetzen (vormultipliziert)
        a = np.clip(alpha, 0, 1)[..., None]
        layer[..., :3] = layer[..., :3] * (1 - a) + np.array(col, np.float32)[None, None, :] / 255.0 * a
        layer[..., 3:] = layer[..., 3:] * (1 - a) + a

    def shadow(a, k=0.08, base=0.38):                   # weicher Schatten – hebt helle Schrift vom Bild ab
        if not dark:
            put(blur(a, size * k) * (base + 0.4 * boost), (0, 0, 0))
        elif boost > 0.05:
            put(blur(a, size * k) * 0.5 * boost, (255, 255, 255))
    fx = CAP_PROF[look]["fx"]
    if fx == "soft":
        core = blur(m, max(0.8, size * 0.018))
        core = np.clip(core * 1.15, 0, 1)
        shadow(m, 0.22, 0.12 + 0.25 * boost)            # v2.26: vorher ohne Schatten → auf hellem Bild grau und blass
        if not dark:
            put(blur(m, size * 0.2) * 0.22, rgb)        # leichter Schein wie im Beispiel
        put(core, rgb)
    elif fx == "marker":
        shadow(m, 0.09, 0.35)
        put(blur(m, max(0.6, size * 0.008)), rgb)
    elif fx == "copy":                                   # Kopierer: Toner verschmiert waagrecht, Scan-Schlieren
        # v2.38 – „Kopierer muss noch geiler werden“: körnige Kanten wie eine schlechte Kopie (Schwelle mit Rauschen), Tonerspritzer
        # rund um die Buchstaben, leicht versetzter Geisterabdruck. boil = Bildnummer beim „Kochen“: nur das Rauschen ändert sich,
        # die Schlieren bleiben stehen (sonst zappelt alles).
        r_ = np.random.default_rng(rnd.randrange(1 << 30) + 7919 * boil)
        lo = blur(r_.random(m.shape).astype(np.float32), max(1.0, size * 0.018))
        lo = (lo - lo.mean()) / (lo.std() + 1e-6)
        m = np.clip((blur(m, max(1.0, size * 0.02)) + 0.09 * lo - 0.5) * 9 + 0.5, 0, 1)
        core = blur(m, max(1.0, size * 0.012))
        k = max(3, int(size * 0.1))
        cs = np.cumsum(np.pad(core, ((0, 0), (k, k)), mode="constant"), axis=1)
        smear = (cs[:, 2 * k:] - cs[:, :-2 * k])[:, :w] / (2 * k)
        a = np.maximum(core * 0.96, smear * 0.55)
        ys, xs = np.nonzero(m > 0.5)
        y_lo, y_hi = (int(ys.min()), int(ys.max())) if len(ys) else (0, h - 1)
        for _ in range(rnd.randint(3, 7)):              # einzelne Zeilen reißen weit aus (Scanner-Zug)
            y0 = rnd.randint(y_lo, max(y_lo + 1, y_hi - 2))
            hh = rnd.randint(1, max(2, int(size * 0.05)))
            sh = rnd.choice([-1, 1]) * rnd.randint(int(size * 0.2), int(size * 0.9))
            band = np.roll(a[y0:y0 + hh], sh, axis=1)
            a[y0:y0 + hh] = np.maximum(a[y0:y0 + hh] * 0.5, band * rnd.uniform(0.4, 0.85))
        a = blur(a, max(0.8, size * 0.006))
        a = a * (0.82 + 0.18 * r_.random(a.shape)) * (r_.random(a.shape) > 0.015)   # Tonerkorn
        a = np.clip((a - 0.08) * 1.25, 0, 1)
        ring = np.clip(dil(m, size * 0.22) - m, 0, 1)
        dots = (r_.random(m.shape) > 0.992).astype(np.float32) * ring
        a = np.maximum(a, blur(dots, max(0.6, size * 0.006)) * 1.6)            # Tonerspritzer
        gx, gy = int(size * 0.035), int(size * 0.02)
        ghost = np.roll(np.roll(a, gx, axis=1), gy, axis=0) * 0.28                 # Geisterabdruck (verrutscht)
        shadow(m, 0.08, 0.4)
        put(np.clip(ghost, 0, 1), rgb if not dark else (24, 22, 20))
        put(a, rgb if not dark else (24, 22, 20))
    elif fx == "crt":                                    # Röhre (wie „SUPERSTAR“): Zeilenraster, Leuchten, Nachzieher
        core = blur(m, max(0.7, size * 0.008))
        p = max(3, int(round(size * 0.07)))
        rows = (np.arange(h) % p) < p * 0.62
        lines = core * np.where(rows, 1.0, 0.22)[:, None]
        ghost = np.maximum(shift(core, size * 0.05) * 0.4, shift(core, size * 0.12) * 0.18)
        ghost = ghost * np.where(rows, 1.0, 0.3)[:, None]
        if dark:
            put(np.maximum(lines, ghost * 0.6), rgb)
        else:
            if boost > 0.05:
                put(blur(m, size * 0.22) * 0.55 * boost, (0, 0, 0))
            put(blur(m, size * 0.45) * 0.35, rgb)           # weiter Schein
            put(blur(m, size * 0.12) * 0.6, rgb)            # naher Schein
            put(ghost, rgb)
            hot = tuple(int(c * 0.45 + 255 * 0.55) for c in rgb)    # Kern fast weiß, wie eine überstrahlte Röhre
            put(lines, hot)
    elif fx == "solid":                                  # Plakat: satt und sauber, nur ein Hauch Schatten
        shadow(m, 0.06, 0.35)
        put(m, rgb)
    elif fx == "sticker":                                # Sticker: dicke Kontur + Stanzrand + Schlagschatten
        fill, line = ((255, 255, 255), (12, 12, 14)) if not dark else ((14, 14, 16), (250, 250, 248))
        if not dark and rgb != (244, 244, 240):
            fill = rgb
        k1, k2 = dil(m, size * 0.075), dil(m, size * 0.16)
        put(shift(blur(k2, size * 0.05), size * 0.05, size * 0.07) * 0.5, (0, 0, 0))
        put(k2, fill)
        put(k1, line)
        put(m, fill)
    elif fx == "gotik":                                  # Gotik: abgenutzter Druck (wie „Sticky“), Bogen kommt aus cap_masks
        r_ = np.random.default_rng(rnd.randrange(1 << 30) + 104729 * boil)
        n1 = blur(r_.random(m.shape).astype(np.float32), max(1.0, size * 0.025))
        n1 = (n1 - n1.mean()) / (n1.std() + 1e-6)
        wear = np.clip(1.9 + 0.7 * n1, 0, 1) * (r_.random(m.shape) > 0.012)   # nur einzelne Fehlstellen
        a = np.clip(blur(m, max(0.6, size * 0.006)) * wear, 0, 1)
        shadow(m, 0.09, 0.4)
        put(a, rgb if dark else tuple(min(255, int(c * 0.96)) for c in rgb))
    elif fx == "mix":                                    # Mix: fette Versalien + rote Schreibschrift drüber
        shadow(m, 0.06, 0.35)
        put(m, rgb)
        if acc is not None:
            put(blur(acc, size * 0.06) * (0.55 + 0.3 * boost), (0, 0, 0))
            put(blur(acc, max(0.5, size * 0.004)), _hex(accent or CAP_ACCENT))
    elif fx == "sub":                                    # Untertitel: klar, weicher Schatten, nur ein Hauch Kante (dezent)
        edge = (0, 0, 0) if not dark else (255, 255, 255)
        put(shift(blur(m, size * 0.08), size * 0.02, size * 0.045) * (0.6 + 0.3 * boost), edge)
        put(dil(m, size * 0.035) * (0.22 + 0.45 * boost), edge)
        put(m, rgb)
    elif fx == "box":                                    # Kasten: halbdurchsichtiges Schwarz hinter der Schrift, runde Ecken
        from PIL import ImageDraw
        box = Image.new("L", (w, h), 0)
        for y_a, y_b in (rows or _ink_bands(m)):         # je Zeile ein Kasten (wie YouTube/Doku-Untertitel) – v2.31 alle gleich
            y_a, y_b = int(y_a), int(math.ceil(y_b))     # hoch (Schriftrahmen statt Tinte, „ja“ = „Hoch“)
            xs_ = np.nonzero(m[max(0, y_a):max(y_a + 1, y_b)].max(axis=0) > 0.1)[0]
            if not len(xs_):
                continue
            px_, py_ = size * 0.32, size * 0.2
            ImageDraw.Draw(box).rounded_rectangle((xs_.min() - px_, y_a - py_, xs_.max() + px_, y_b + py_),
                                                  radius=int(size * 0.18), fill=255)
        put(blur(np.asarray(box, dtype=np.float32) / 255.0, 0.8) * (0.62 + 0.2 * boost), (0, 0, 0) if not dark else (255, 255, 255))
        put(m, rgb)
    elif fx == "led":                                    # Digital: Punktmatrix mit leichtem LED-Leuchten
        if not dark:
            if boost > 0.05:
                put(blur(m, size * 0.15) * 0.6 * boost, (0, 0, 0))
            put(blur(m, size * 0.1) * 0.55, rgb)
        else:
            shadow(m, 0.1, 0.3)
        put(np.clip(m * 1.1, 0, 1), rgb)
    rgba = np.zeros_like(layer)
    al = layer[..., 3:]
    rgba[..., :3] = np.where(al > 1e-4, layer[..., :3] / np.maximum(al, 1e-4), 0)    # vormultipliziert → normal
    rgba[..., 3:] = al
    return rgba


def cap_image(text, style, W, H, color, rnd, boost=0.0, reveal=None):
    """Fertiges RGBA-Bild (beschnitten) + Platz im Video (x0, y0). Gleicher Rahmen für alle reveal-Stufen."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    look = style.get("look")
    zoom = reveal[1] if reveal and reveal[0] == "s" else None
    full, meta = cap_masks(text, style, W, H)
    size = meta["main"]
    masks = cap_masks(text, style, W, H, reveal)[0] if reveal and not zoom else full
    acc = str(style.get("acc") or "rot")
    if acc == "wechsel":
        acc = sorted(CAP_ACCENTS)[zlib.crc32(text.encode("utf-8", "ignore")) % len(CAP_ACCENTS)]
    rgba = cap_fx(masks, look, size, color, boost, random.Random(rnd.random()), meta.get("rows"), CAP_ACCENTS.get(acc, CAP_ACCENT),
                  int(style.get("_boil") or 0))
    ink = np.maximum.reduce([a for a in full.values()])
    ys, xs = np.nonzero(ink > 0.02)
    if not len(xs):
        ys, xs = np.array([0, ink.shape[0] - 1]), np.array([0, ink.shape[1] - 1])
    img = Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA")
    if zoom:                                            # Pop: um die Mitte der Schrift skaliert, Rahmen bleibt gleich
        cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2
        zw, zh = max(1, int(img.width * zoom)), max(1, int(img.height * zoom))
        z = img.resize((zw, zh), Image.BICUBIC)
        img2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
        img2.paste(z, (int(cx - cx * zoom), int(cy - cy * zoom)))
        img = img2
    m = int(size * CAP_PROF[look].get("pad", 0.7)) + 4   # Rand fürs Leuchten/Schatten (Kasten braucht mehr)
    x_a, x_b = max(0, xs.min() - m), min(img.width, xs.max() + m + 1)
    y_a, y_b = max(0, ys.min() - m), min(img.height, ys.max() + m + 1)
    img = img.crop((x_a, y_a, x_b, y_b))
    cxi = (xs.min() + xs.max()) / 2 - x_a               # Mitte der echten Schrift
    P = CAP_PROF[look]
    if look == "copy":                                  # v2.37: Kopierer-Schmiere läuft nur nach rechts → nach dem Gewicht mitteln
        al = np.asarray(img)[..., 3]
        xa = np.nonzero(al.max(axis=0) > 128)[0]
        if len(xa):
            cxi = 0.5 * cxi + 0.5 * (xa.min() + xa.max()) / 2
    cyp = {"mitte": 0.47, "unten": 0.7, "oben": 0.25}.get(style.get("pos") or "mitte", 0.47)
    x0 = int(round(W / 2 - cxi))
    if P["align"] == "left" and meta.get("tref"):       # v2.31 linksbündig: feste linke Kante (sonst wandert sie mit der Zeilenlänge)
        x0 = int(round(W / 2 - meta["tref"] / 2 - (xs.min() - x_a)))
    rows = meta.get("rows") or []
    # v2.33 – „Untertitel in der Höhe verschieben, weil er in einem blöden Bereich gelandet ist“: yoff = Anteil der Bildhöhe
    # (− = höher, + = tiefer), gilt für jeden Stil relativ zu seiner Position; Hochformat bleibt in der sicheren Zone
    try:
        yoff = max(-0.35, min(0.15, float(style.get("yoff") or 0)))
    except (TypeError, ValueError):
        yoff = 0.0
    cyp += yoff
    if style.get("pos") == "untertitel" and rows:
        # v2.31 – „darf nicht springen“: die ERSTE Zeile steht fest. Platz für 2 Zeilen; deren Unterkante bei 89 % der Höhe.
        # Eine Zeile steht oben im Zwei-Zeilen-Platz, eine zweite kommt darunter dazu (auch bei „2 Zeilen zusammen“).
        fh = rows[0][1] - rows[0][0]
        y0 = int(round(H * (0.89 + yoff) - meta["lh"] * max(1, meta["lines"] - 1) - fh - (rows[0][0] - y_a)))
        y0 = max(0, min(y0, H - img.height))           # nach unten geschoben: nie aus dem Bild
    elif meta.get("l0") is not None:
        # v2.30/v2.31 „Zeilen gehen hoch – das darf nicht springen“: die Mitte der Versalhöhe der ERSTEN Zeile steht immer an
        # derselben Stelle (fest aus der Schrift, nicht aus der Tinte), weitere Zeilen wachsen nach unten
        y0 = safe_y(int(round(H * cyp - (meta["l0"] - y_a))), img.height, W, H, m)
    else:
        y0 = safe_y(int(H * cyp - img.height / 2), img.height, W, H, m)
    if x0 < 0 or y0 < 0 or x0 + img.width > W or y0 + img.height > H:   # nichts über den Bildrand hinaus
        l_, t_ = max(0, -x0), max(0, -y0)
        img = img.crop((l_, t_, min(img.width, W - x0), min(img.height, H - y0)))
        x0, y0 = x0 + l_, y0 + t_
    return img, x0, y0


def caption_png2(text, style, W, H, color, rnd, out, boost=0.0, reveal=None):
    """Text-Profile ab v2.15/v2.26 (siehe CAP_PROF). Speichert NUR den Kasten (nicht das ganze Bild) –
    burn_captions legt ihn an (x, y). Gibt (Pfad, Kasten x, y, b, h) zurück."""
    img, x0, y0 = cap_image(text, style, W, H, color, rnd, boost, reveal)
    img.save(out, optimize=False, compress_level=1)
    return out, (x0, y0, img.width, img.height)


_CAPPREV = {}


def cap_preview(text, style, pw, dur=2.0, ws=None, ar=0.5625, r2=None):
    """Vorschau für die Oberfläche – derselbe Code wie beim Einbrennen (v2.26: die alte CSS-Nachbildung konnte abweichen).
    Gibt Stufen [{at, img (data-URL), x, y, w, h (Anteile der Bildgröße)}] zurück."""
    import base64
    import io
    look = style.get("look")
    if look not in CAP_PROF:
        return {"steps": []}
    st = {k: style.get(k) for k in ("look", "size", "pos", "upper", "anim", "color", "custom", "contrast", "yoff", "acc")}
    W = max(180, min(720, int(pw) // 2 * 2))
    ar = max(0.4, min(2.5, float(ar or 0.5625)))         # v2.28: Mini-Video 5:4 / 4:5, Reel 9:16
    H = int(W / ar) // 2 * 2
    key = json.dumps([text, st, W, H, round(float(dur), 2), ws, r2], sort_keys=True)
    if key in _CAPPREV:
        return _CAPPREV[key]
    if look in ("fill", "streu"):
        out = []
        Wf = min(W, 400) // 2 * 2
        for t0, img in (fill_preview if look == "fill" else streu_preview)(text, st, Wf, int(Wf / ar) // 2 * 2, dur, ws):
            bio = io.BytesIO()
            img.save(bio, "PNG", compress_level=1)
            out.append({"at": round(t0, 3), "img": "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode(), "x": 0, "y": 0, "w": 1, "h": 1})
        _CAPPREV[key] = {"steps": out}
        return _CAPPREV[key]
    col = caption_colors(1, st, random.Random(0))[0][0]
    if col == "auto":
        col = CAP_AUTO_LOOK.get(look, CAP_AUTO)[0]
    elif col == "flash":
        col = CAP_FLASH_BASE
    bst = 0.9 if st.get("contrast") == "stark" else 0.0
    rs = zlib.crc32(text.encode("utf-8", "ignore")) / 2.0 ** 32
    plan = cap_reveal_plan(text, st, 0.0, float(dur), ws, r2) if st.get("anim") in ("wort", "tippen", "pop") or r2 is not None \
        else [(0.0, None)]
    boil = CAP_BOIL.get(look) if len(plan) == 1 else None
    if boil:
        plan = [(j * boil[1], None) for j in range(min(16, int(float(dur) / boil[1]) + 1))]
    out = []
    for jb, (t0, rv) in enumerate(plan):
        img, x0, y0 = cap_image(text, dict(st, _boil=jb % boil[0]) if boil else st, W, H, col, random.Random(rs), bst, rv)
        bio = io.BytesIO()
        img.save(bio, "PNG", compress_level=1)
        out.append({"at": round(t0, 3), "img": "data:image/png;base64," + base64.b64encode(bio.getvalue()).decode(),
                    "x": x0 / W, "y": y0 / H, "w": img.width / W, "h": img.height / H})
    r = {"steps": out}
    if len(_CAPPREV) > 300:
        _CAPPREV.clear()
    _CAPPREV[key] = r
    return r


def caption_png(text, style, W, H, color, rnd, out, boost=0.0, reveal=None):
    """Eine Textzeile als durchsichtiges PNG in Videogröße. boost (0…1) kommt aus der Kontrast-Messung
    (legibility_boost): je schlechter lesbar auf dem Hintergrund, desto kräftiger Halo und weiche Abdunklung.
    Gibt (Pfad, Kasten x, y, b, h) zurück."""
    if style.get("look") in CAP_PROF:
        return caption_png2(text, style, W, H, color, rnd, out, boost, reveal)
    lazy_import("PIL", ["pillow"])
    from PIL import Image, ImageDraw, ImageFont, ImageFilter
    key = style.get("font") if style.get("font") in FONTS else "anton"
    _, _, stretch, weight, fscale = FONTS[key]
    fp = font_path(key)
    look = style.get("look") if style.get("look") in CAP_LOOKS else "vhs"
    if style.get("upper", True):
        text = text.upper()
    text = text.replace("'", "’")
    forced = [x.strip() for x in text.split("/") if x.strip()]
    text = " ".join(forced)
    words = text.split()
    lines = [text]
    if len(forced) > 1:
        lines = forced[:3]                              # „/“ im Text = hier umbrechen (von dir gesetzt)
    elif len(words) >= 3 and len(text) > 15:
        lines = split_two(words)                        # längere Zeilen zweizeilig statt winzig
    elif (len(words) == 2 and min(len(w) for w in words) >= 3 and max(len(w) for w in words) <= 5
            and max(len(w) for w in words) <= 1.7 * min(len(w) for w in words) and rnd.random() < 0.5):
        lines = words                                   # gestapelt wie „MOVE / OUT“ – nie bei „I / SEE“
    size = int(W * CAP_BASE * float(style.get("size") or 1.0) * fscale * (0.7 if look == "spaced" else 1.0))
    maxw = W * (0.94 if look in ("vhs", "glow", "neon") else 0.86)
    track = 0.2 if look == "spaced" else 0.0            # gesperrt: Laufweite in Anteilen der Schriftgröße

    def load(sz):
        f = ImageFont.truetype(fp, sz)
        if weight:
            try:                                        # variable Schrift: Gewicht + große optische Größe
                f.set_variation_by_axes([weight if b"eight" in (a.get("name") or b"") else
                                         a.get("maximum", a.get("default")) if b"ptical" in (a.get("name") or b"") else
                                         a.get("default") for a in f.get_variation_axes()])
            except Exception:
                pass
        return f

    def lw_of(f, l):
        if not track:
            return f.getbbox(l)[2] - f.getbbox(l)[0]
        return sum(f.getlength(ch) for ch in l) + track * f.size * (len(l) - 1)

    def measure(sz):
        f = load(sz)
        return f, max(lw_of(f, l) for l in lines)
    f, tw = measure(size)
    if tw > maxw * 1.45 and len(words) >= 3 and len(lines) == 1:
        lines = split_two(words)                        # zu lang für eine Zeile → zweizeilig statt winzig
        f, tw = measure(size)
    while tw > maxw and size > 30:   # lange Zeilen schrumpfen, kurze bleiben groß
        size = int(size * maxw / tw * 0.98)
        f, tw = measure(size)
    want = W * CAP_FILL * min(1.0, float(style.get("size") or 1.0))
    if tw < want * 0.98 and look != "spaced":           # kurze Zeilen („MILANO ICE“) sonst winzig mitten im Bild
        s2 = int(size * min(CAP_GROW, want / max(1.0, tw), maxw / max(1.0, tw) * 0.98))
        if s2 > size:
            size = s2
            f, tw = measure(size)
    hb = f.getbbox("H")
    lh = int((hb[3] - hb[1]) * (1.22 if not track else 1.6))
    pad = int(size * {"glow": 0.9, "neon": 1.3}.get(look, 0.4))
    cw, ch = int(tw + 2 * pad), int(lh * len(lines) + 2 * pad)
    mask = Image.new("L", (cw, ch), 0)
    d = ImageDraw.Draw(mask)
    sw = max(2, size // 22) if look == "outline" else 0
    for i, l in enumerate(lines):
        lw = lw_of(f, l)
        x, y = (cw - lw) / 2, pad + i * lh - hb[1]
        if track:
            for chr_ in l:
                d.text((x, y), chr_, font=f, fill=255)
                x += f.getlength(chr_) + track * f.size
        else:
            d.text((x - f.getbbox(l)[0], y), l, font=f, fill=255, stroke_width=sw, stroke_fill=255)
            if sw:                                      # Kontur: Innenfläche wieder ausstanzen
                d.text((x - f.getbbox(l)[0], y), l, font=f, fill=0)
    mask = mask.resize((cw, int(ch * stretch)), Image.LANCZOS)
    cw, ch = mask.size
    if look == "vhs":
        # VHS: horizontal verschmiert, weich, einzelne Zeilen versetzt
        sm = mask.resize((max(8, cw // 7), max(8, int(ch / 2.2))), Image.BILINEAR).resize((cw, ch), Image.BICUBIC)
        mask = Image.blend(mask.filter(ImageFilter.GaussianBlur(2.2)), sm, 0.5)
        mask = mask.point(lambda v: min(255, int(v * 1.35)))
        for _ in range(rnd.randint(0, 3)):
            y0 = rnd.randint(0, max(1, ch - 12)); hh = rnd.randint(2, max(3, ch // 30))
            band = mask.crop((0, y0, cw, y0 + hh))
            mask.paste(0, (0, y0, cw, y0 + hh))
            mask.paste(band, (rnd.choice([-1, 1]) * rnd.randint(2, max(3, cw // 160)), y0))
    elif look == "raster":
        # v2.14 „aufgerastert“: Schrift aus groben Pixeln mit dunkler Fuge – wie LED-Wand/alter Bildschirm
        b = max(4, int(round(size / 19.0)))
        gx, gy = cw // b + 1, ch // b + 1
        small = mask.resize((gx * b, gy * b)).resize((gx, gy), Image.BOX).point(lambda v: 255 if v > 150 else 0)
        up = small.resize((gx * b, gy * b), Image.NEAREST)
        cell = Image.new("L", (b, b), 0)
        g_ = max(1, b // 5)
        ImageDraw.Draw(cell).rectangle((0, 0, b - 1 - g_, b - 1 - g_), fill=255)
        grid = Image.new("L", (gx * b, gy * b), 0)
        for yy in range(gy):
            for xx in range(gx):
                grid.paste(cell, (xx * b, yy * b))
        mask = Image.composite(up, Image.new("L", up.size, 0), grid).crop((0, 0, cw, ch))
    rgb = tuple(int(color[i:i + 2], 16) for i in (1, 3, 5))
    layer = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    dark = sum(rgb) < 200                              # schwarze Schrift → heller Schatten
    boost = max(0.0, min(1.0, float(boost or 0)))
    if boost > 0.02:
        # Halo: Buchstaben etwas aufgedickt + weich – trennt die Schrift vom Bild, ohne wie ein Kasten auszusehen
        k = max(3, int(size / 13)) | 1
        hal = mask.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(max(2.0, size / 9.0)))
        # v2.14: bei VHS nur ein enger, schwächerer Halo – der große weiche Schatten machte aus VHS „normale Untertitel“
        if look == "vhs":
            hal = mask.filter(ImageFilter.MaxFilter(k)).filter(ImageFilter.GaussianBlur(max(1.5, size / 16.0)))
        hal = hal.point(lambda v, a=(0.5 + 0.9 * boost) * (0.65 if look == "neon" else 0.6 if look == "vhs" else 1.0): min(255, int(v * a)))
        g = Image.new("RGBA", (cw, ch), (255, 255, 255, 0) if dark else (0, 0, 0, 0)); g.putalpha(hal)
        layer.alpha_composite(g)
    if look == "vhs":
        # v2.14 – Bericht 08.12.: „Schrift ist irgendwie nicht VHS“. Die Farbränder waren im Video ~3 px (Vorschau im
        # Programm umgerechnet ~7 px) und gingen auf hellem Bild unter. Jetzt wie die Vorschau + typisches Band-Bild:
        # kräftiger Rot/Blau-Versatz, Nachzieh-Schlieren nach rechts, Zeilenstruktur.
        off = max(3, int(round(W * 0.0065)))
        for k_, a_ in ((1.6, 0.22), (3.2, 0.13), (5.5, 0.07)):    # Luma-Schliere (Band zieht nach)
            tr = Image.new("RGBA", (cw, ch), rgb + (0,)); tr.putalpha(mask.point(lambda v, a_=a_: int(v * a_)))
            layer.alpha_composite(tr, (int(off * k_), 0))
        ghost_r = Image.new("RGBA", (cw, ch), (255, 30, 50, 0)); ghost_r.putalpha(mask.point(lambda v: int(v * 0.75)))
        ghost_b = Image.new("RGBA", (cw, ch), (30, 110, 255, 0)); ghost_b.putalpha(mask.point(lambda v: int(v * 0.75)))
        layer.alpha_composite(ghost_r, (-off, 0)); layer.alpha_composite(ghost_b, (off, 0))
        lines_ = Image.new("L", (1, ch), 255)                    # Zeilen: jede dritte etwas dunkler
        for yy in range(0, ch, 3):
            lines_.putpixel((0, yy), 175)
        mask = Image.composite(mask, Image.new("L", (cw, ch), 0), lines_.resize((cw, ch)))
    elif look == "glow":                                # Neon: weiter Schein + enger Schein, Kern heller als die Farbe
        for rad, k in ((size / 2.2, 0.9), (size / 7, 1.0)):
            g = Image.new("RGBA", (cw, ch), rgb + (0,)); g.putalpha(mask.filter(ImageFilter.GaussianBlur(rad)).point(lambda v, k=k: min(255, int(v * 1.6 * k))))
            layer.alpha_composite(g)
        rgb = tuple(int(c + (255 - c) * 0.55) for c in rgb)
    elif look == "neon":                                # Leuchtröhre: weiter + mittlerer + enger Schein in voller Farbe
        for rad, k in ((size / 1.5, 0.75), (size / 4.0, 1.0), (size / 11.0, 1.0)):
            g = Image.new("RGBA", (cw, ch), rgb + (0,))
            g.putalpha(mask.filter(ImageFilter.GaussianBlur(rad)).point(lambda v, k=k: min(255, int(v * 2.4 * k))))
            layer.alpha_composite(g)
        tube = Image.new("RGBA", (cw, ch), rgb + (0,)); tube.putalpha(mask.filter(ImageFilter.MaxFilter(3)))
        layer.alpha_composite(tube)
    elif look == "raster":                              # Pixel leuchten leicht (wie Bildschirm), dunkle Kante für Lesbarkeit
        sh = Image.new("RGBA", (cw, ch), (255, 255, 255, 0) if dark else (0, 0, 0, 0))
        sh.putalpha(mask.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(max(1, size / 22))).point(lambda v: int(v * 0.6)))
        layer.alpha_composite(sh, (0, max(2, size // 30)))
        g = Image.new("RGBA", (cw, ch), rgb + (0,))
        g.putalpha(mask.filter(ImageFilter.GaussianBlur(max(2.0, size / 7.0))).point(lambda v: min(255, int(v * 0.9))))
        layer.alpha_composite(g)
    elif look == "spaced":                              # Clean gesperrt: nur ein Hauch Schatten, damit es lesbar bleibt
        sh = Image.new("RGBA", (cw, ch), (255, 255, 255, 0) if dark else (0, 0, 0, 0))
        sh.putalpha(mask.filter(ImageFilter.GaussianBlur(max(1, size / 10))).point(lambda v: v * 0.35))
        layer.alpha_composite(sh)
    else:
        sh = Image.new("RGBA", (cw, ch), (255, 255, 255, 0) if dark else (0, 0, 0, 0))
        sh.putalpha(mask.filter(ImageFilter.GaussianBlur(size / 18)).point(lambda v: v * (0.4 if dark else 0.55)))
        layer.alpha_composite(sh, (0, max(2, size // 40)))
    body = Image.new("RGBA", (cw, ch), rgb + (0,)); body.putalpha(mask)
    layer.alpha_composite(body)
    if look == "neon":                                  # glühender Kern: fast weiß, nur innen (Rand bleibt satt farbig)
        k = max(3, int(size / 16)) | 1
        core = Image.new("RGBA", (cw, ch), tuple(int(c + (255 - c) * 0.78) for c in rgb) + (0,))
        core.putalpha(mask.filter(ImageFilter.MinFilter(k)).filter(ImageFilter.GaussianBlur(max(1.0, size / 40.0))))
        layer.alpha_composite(core)
    frame = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    cy = {"mitte": 0.47, "unten": 0.72, "oben": 0.25}.get(style.get("pos") or "mitte", 0.47)
    x0, y0 = int((W - cw) / 2), int(H * cy - ch / 2)
    if boost > 0.4:
        # sehr heller/unruhiger Hintergrund: zusätzlich eine weiche Abdunklung hinter dem Textblock (keine Kante sichtbar)
        sc = Image.new("L", (W, H), 0)
        ImageDraw.Draw(sc).rounded_rectangle((x0 + pad * 0.6, y0 + pad * 0.5, x0 + cw - pad * 0.6, y0 + ch - pad * 0.5),
                                             radius=int(size * 0.5), fill=255)
        sc = sc.filter(ImageFilter.GaussianBlur(size * 0.55)).point(lambda v, a=(boost - 0.4) * (0.3 if look == "vhs" else 0.6): int(v * a))
        s_ = Image.new("RGBA", (W, H), (255, 255, 255, 0) if dark else (0, 0, 0, 0)); s_.putalpha(sc)
        frame.alpha_composite(s_)
    frame.alpha_composite(layer, (x0, y0))
    frame.save(out, optimize=False, compress_level=1)
    return out, (x0, y0, cw, ch)


def caption_colors(n, style, rnd):
    mode = style.get("color") or "bunt"
    if mode == "auto":
        return [["auto"]] * n                          # v2.15: Weiß oder Schwarz, je nachdem was auf dem Bild besser lesbar ist
    if mode in CAP_SOLID:
        return [[CAP_SOLID[mode]]] * n
    if mode == "eigen" and re.match(r"^#[0-9a-fA-F]{6}$", str(style.get("custom") or "")):
        return [[style["custom"]]] * n
    if mode == "flash":
        return [["flash"]] * n                         # wird in burn_captions pro Bild eingefärbt
    if mode in CAP_PALETTES:
        pal = CAP_PALETTES[mode]
        k = rnd.randrange(len(pal))
        return [[pal[(k + i * 2) % len(pal)]] for i in range(n)]
    out, prev = [], None
    for _ in range(n):
        c = rnd.choice([x for x in CAP_COLORS if x != prev])
        seq = [c]
        if rnd.random() < 0.3:                         # Farbe springt mitten in der Zeile (wie im Beispiel)
            seq.append(rnd.choice([x for x in CAP_COLORS if x != c]))
        out.append(seq)
        prev = seq[-1]
    return out


def video_size(path):
    r = subprocess.run([FFMPEG, "-hide_banner", "-i", path], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
    m = re.search(r"Video:.*?(\d{2,5})x(\d{2,5})", r.stderr.decode("utf-8", "ignore"))
    return (int(m.group(1)), int(m.group(2))) if m else FORMATS["reel"][:2]


LOFI = {"aus": None, "leicht": (3.0, 7), "stark": (4.2, 12)}


def clean_caps(captions, words=False):
    """[(Text, Start, Ende)] – mit words=True zusätzlich die Wort-Anfänge aus der Erkennung (oder None)."""
    caps = []
    for c in captions or []:
        try:
            t, s_, e = str(c.get("t") or "").strip(), float(c.get("s")), float(c.get("e"))
        except (TypeError, ValueError, AttributeError):
            continue
        if t and e > s_ + 0.05:
            if words:
                ws = None
                try:
                    ws = [float(x) for x in (c.get("w") or [])][:40] or None
                except (TypeError, ValueError):
                    pass
                try:                                    # v2.30: Start der 2. Zeile bei „2 Zeilen zusammen“
                    r2 = float(c["r2"]) if c.get("r2") is not None else None
                except (TypeError, ValueError):
                    r2 = None
                caps.append((t[:240], s_, e, ws, r2))
            else:
                caps.append((t[:120], s_, e))
    return caps


def lofi_pass(src, dst, level, W, H):
    """Leicht pixelig / low quality wie abgefilmt: klein rechnen, grob komprimieren, wieder hochskalieren."""
    f, q = LOFI[level]
    lw, lh = int(W / f) // 2 * 2, int(H / f) // 2 * 2
    low = os.path.join(TMP, "lofi_%s.avi" % uuid.uuid4().hex[:6])
    try:
        run_ff(["-i", src, "-vf", "scale=%d:%d:flags=area,format=yuv420p" % (lw, lh), "-c:v", "mpeg4", "-q:v", str(q), "-an", low])
        run_ff(["-i", low, "-i", src, "-map", "0:v", "-map", "1:a?", "-vf",
                "scale=%d:%d:flags=bicubic,unsharp=5:5:0.45,setsar=1,format=yuv420p" % (W, H),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-c:a", "copy", "-movflags", "+faststart", dst])
    finally:
        try:
            os.remove(low)
        except OSError:
            pass


def base_paths(video):
    b = os.path.join(TMP, "base_" + os.path.basename(video))
    return b, b[:-4] + ".json"


def finish_video(video, captions=None, capstyle=None, lofi=None, seed=None):
    """Letzter Schliff: Text drauf + Lo-Fi. Die Version ohne beides bleibt als Basis liegen,
    damit Text und Lo-Fi später in Sekunden geändert werden können, ohne neu zu schneiden."""
    base, meta = base_paths(video)
    if not os.path.isfile(base):
        shutil.copyfile(video, base)
    m = {}
    try:
        m = json.load(open(meta, encoding="utf-8"))
    except Exception:
        pass
    if captions is not None:
        m["captions"] = captions
    if capstyle is not None:
        m["capstyle"] = capstyle
    if lofi is not None:
        m["lofi"] = lofi if lofi in LOFI else "aus"
    if seed is not None or "seed" not in m:
        m["seed"] = seed if seed is not None else random.randint(0, 99999)
    W, H = video_size(base)
    cur, tmps = base, []
    caps = clean_caps(m.get("captions"), words=True)
    if LOFI.get(m.get("lofi") or "aus"):               # v2.4: erst Lo-Fi, dann Text – sonst wurde die Schrift mit
        t2 = os.path.join(TMP, "fin_%s_l.mp4" % uuid.uuid4().hex[:6]); tmps.append(t2)   # runtergerechnet (matschig, blass)
        lofi_pass(cur, t2, m["lofi"], W, H)
        cur = t2
    if caps:
        t1 = os.path.join(TMP, "fin_%s_t.mp4" % uuid.uuid4().hex[:6]); tmps.append(t1)
        info = burn_captions(cur, t1, caps, m.get("capstyle") or {}, W, H, m["seed"])
        cur = t1
    try:
        if cur == base:
            shutil.copyfile(base, video)
        else:
            os.replace(cur, video)
    finally:
        for t in tmps:
            if os.path.isfile(t):
                os.remove(t)
    json.dump(m, open(meta, "w", encoding="utf-8"), ensure_ascii=False)
    return {"lines": len(caps), "lofi": m.get("lofi") or "aus", "boosted": info["boosted"] if caps else 0}


# ---------------------------------------------------------------- Mini-Musikvideo (v2.27, umgebaut v2.29)
# v2.27 hatte den Ton der Aufnahme als Song genommen. Bericht 14.12. 19:06: „Totalschaden/Missverständnis – ich konnte gar keinen
# Song auswählen. Die Videos sollen ohne Ton ablaufen, und wie bei dem anderen Modul wird der Song draufgelegt an der Stelle und dann
# der Text dazu.“ Jetzt: Aufnahme (Bild) → Song + Stelle → Text (wie Reel) → Clips in 5:4 (oder 4:5) mit deinem Song drunter.
# Läuft der Song beim Dreh im Hintergrund (Playback), findet audio_sync() die Stelle im Take → lippensynchron. Mehrere Takes
# (harte Schnitte im Video) → je Take, der die Stelle abdeckt, ein eigenes Video („Video mit 4 möglichen Clips → gleich die 4“).
MINI_FMT = {"45": (1080, 1350, "4:5 hochkant"), "54": (1350, 1080, "5:4 quer"), "169": (1920, 1080, "16:9 quer"),
            "239": (1920, 804, "2,39:1 Cinemascope"), "11": (1080, 1080, "1:1 Quadrat"), "916": (1080, 1920, "9:16 Reel")}
MINI_MAX = 6


def audio_env(path, a0=0.0, dur=None, sr=8000, hop=80):
    """Einsatz-Kurve (spektraler Fluss) mit 100 Werten pro Sekunde – robust gegen Hall/Lautstärke, gut zum Synchronisieren."""
    import wave
    np = lazy_import("numpy", ["numpy"])
    wav = os.path.join(TMP, "env_%s.wav" % uuid.uuid4().hex[:8])
    try:
        run_ff((["-ss", "%.3f" % a0] if a0 else []) + (["-t", "%.3f" % dur] if dur else []) +
               ["-i", path, "-vn", "-ac", "1", "-ar", str(sr), "-c:a", "pcm_s16le", wav])
        with wave.open(wav, "rb") as wf:
            x = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    finally:
        try:
            os.remove(wav)
        except OSError:
            pass
    n = 256
    if len(x) < n * 4:
        return np.zeros(0, np.float32)
    k = (len(x) - n) // hop
    idx = np.arange(n)[None, :] + hop * np.arange(k)[:, None]
    S = np.log1p(30 * np.abs(np.fft.rfft(x[idx] * np.hanning(n)[None, :], axis=1)))
    flux = np.maximum(0, np.diff(S, axis=0)).sum(axis=1)
    flux = flux - np.convolve(flux, np.ones(31) / 31, mode="same")          # langsame Lautstärke-Änderungen raus
    return ((flux - flux.mean()) / (flux.std() + 1e-6)).astype(np.float32)


def audio_sync(foot_env, song_env):
    """Wo im Song liegt dieser Take? → (Versatz in s: Songzeit = Takezeit + Versatz, Sicherheit z)."""
    np = lazy_import("numpy", ["numpy"])
    if len(foot_env) < 300 or len(song_env) < len(foot_env):
        return None, 0.0
    n = 1 << int(np.ceil(np.log2(len(song_env) + len(foot_env))))
    c = np.fft.irfft(np.fft.rfft(song_env, n) * np.conj(np.fft.rfft(foot_env, n)), n)[:len(song_env) - len(foot_env) // 2]
    i = int(np.argmax(c))
    z = float((c[i] - np.median(c)) / (c.std() + 1e-6))
    return i / 100.0, z


def sync_runs(foot_env, song_env, chunk=6.0, hop=2.0, zmin=6.5):
    """Läuft der Song im Video mit? 6-s-Stücke einzeln suchen, Stücke mit gleichem Versatz (±0,12 s) zu Läufen zusammenfassen.
    Unabhängig von Bildschnitten (Kamera-Schnitte mitten im Playback stören nicht). → [(von, bis, Versatz)], Songzeit = Videozeit + Versatz."""
    hits = []
    n, h = int(chunk * 100), int(hop * 100)
    for i in range(0, max(1, len(foot_env) - n + 1), h):
        off, z = audio_sync(foot_env[i:i + n], song_env)
        if off is not None and z >= zmin:
            hits.append((i / 100.0, off - i / 100.0, z))
    runs = []
    for t, off, z in hits:
        if runs and abs(runs[-1]["off"] - off) <= 0.12 and t - runs[-1]["b"] <= hop + 0.01:
            r = runs[-1]
            r["b"], r["offs"] = t + chunk, r["offs"] + [off]
        else:
            runs.append({"a": t, "b": t + chunk, "off": off, "offs": [off]})
    out = []
    for r in runs:
        if len(r["offs"]) >= 2 or (r["b"] - r["a"]) >= len(foot_env) / 100.0 - 0.5:   # ein einzelner Treffer allein zählt nur, wenn das ganze Video so kurz ist
            o = sorted(r["offs"])[len(r["offs"]) // 2]
            out.append((round(r["a"], 2), round(r["b"], 2), round(o, 3)))
    return out


def mini_runs(rec, sp, cuts=None):
    """Song-Läufe im Video [(von, bis, Versatz)] (Songzeit = Videozeit + Versatz), Grenzen an Bildschnitte gelegt."""
    try:
        runs = sync_runs(audio_env(rec), audio_env(sp))
    except Exception as e:
        logline("Mini: Synchronisieren ging nicht (%r)" % e)
        return []
    if cuts is None:
        cuts = []
        try:
            measure_activity(rec, None, 4, cuts)
        except Exception:
            pass
    snap = []                                           # Lauf-Grenzen sind grob (6-s-Stücke) → an echte Bildschnitte in der Nähe legen
    for a, b, off in runs:
        ca = [c for c in cuts if a - 0.5 <= c <= a + 4.5]
        cb = [c for c in cuts if b - 4.5 <= c <= b + 0.5]
        snap.append((min(ca, key=lambda c: abs(c - a)) if ca else a, min(cb) if cb else b, off))
    runs = [(a, b, off) for a, b, off in snap if b - a >= 2]
    for a, b, off in runs:
        logline("Mini Sync: Video %.1f–%.1f ↔ Song %.1f–%.1f" % (a, b, a + off, b + off))
    return runs


def mini_takes(dur, cuts):
    """Takes = Abschnitte zwischen harten Schnitten (mind. 1,5 s)."""
    pts = [0.0] + [c for c in sorted(cuts) if 0.5 < c < dur - 0.5] + [dur]
    out = []
    for a, b in zip(pts, pts[1:]):
        if b - a >= 1.5:
            out.append((round(a, 3), round(b, 3)))
        elif out:
            out[-1] = (out[-1][0], round(b, 3))
    return out or [(0.0, dur)]


def mini_plan(dur, takes, L, s0, syncs, n="auto"):
    """Je Take ein Fenster der Länge L. syncs[i] = Versatz (Song = Take + Versatz) oder None.
    Gibt [{"segs": [(a, b, rückwärts)], "sync": bool, "take": i}] zurück."""
    plans = []
    for i, (a, b) in enumerate(takes):
        off = syncs[i] if i < len(syncs) else None
        if off is not None:
            fa = s0 - off                               # Stelle im Take, an der der Song-Ausschnitt beginnt
            if fa >= a - 0.08 and fa + L <= b + 0.08:
                plans.append({"segs": [(max(a, fa), min(b, fa + L), False)], "sync": True, "take": i})
                continue
        if b - a >= L:
            st = a + min(0.6, (b - a - L) / 2) + max(0.0, (b - a - L - 1.2) / 2) * 0.5   # nicht den Anfang (Kamera läuft an)
            plans.append({"segs": [(st, st + L, False)], "sync": False, "take": i})
    plans.sort(key=lambda p: (not p["sync"], p["take"]))
    if not plans:                                       # kein Take lang genug → der Reihe nach füllen, zur Not Bumerang
        segs, t = [], 0.0
        for a, b in takes:
            if t >= L:
                break
            d = min(b - a, L - t)
            segs.append((a, a + d, False))
            t += d
        while t < L - 0.05 and segs:
            a, b, r = segs[-1]
            d = min(b - a, L - t)
            segs.append((b - d, b, not r) if not r else (a, a + d, False))
            t += d
        plans = [{"segs": segs, "sync": False, "take": 0}]
    return plans[:1] if n == "1" else plans[:MINI_MAX]


def mini_crop(path, a, L, sw, sh, ratio):
    """Fester Ausschnitt (ruhig, kein Schwenk) im Seitenverhältnis ratio, so dass das Motiv drin ist – eher Richtung Mitte."""
    x, y = 0.5, 0.45
    try:
        tr = subject_track(path, a, L, None, fps=2)
        if tr and tr.get("conf", 0) >= 0.1 and tr.get("pts"):
            xs = sorted(p[1] for p in tr["pts"])
            ys = sorted(p[2] for p in tr["pts"])
            x, y = 0.5 + (xs[len(xs) // 2] - 0.5) * 0.75, ys[len(ys) // 2]
    except Exception as e:
        logline("Mini: Motiv nicht gefunden (%r)" % e)
    if sw / sh > ratio:                                 # zu breit → links/rechts weg
        cw, ch = int(sh * ratio) // 2 * 2, sh // 2 * 2
        cx, cy = int(max(0, min(sw - cw, x * sw - cw / 2))), 0
    else:                                               # zu hoch → oben/unten weg, Motiv etwas über der Mitte (Platz für Text)
        cw, ch = sw // 2 * 2, int(sw / ratio) // 2 * 2
        cx, cy = 0, int(max(0, min(sh - ch, y * sh - ch * 0.42)))
    return cw, ch, cx, cy


# v2.32 – Bericht 15.12.: „minimaler Zoom rein oder raus, dass ein Standbild sich minimalst bewegt anfühlt – cinematisch ganz leicht“.
# 3,5 % über die ganze Stelle, weich ein- und ausklingend (Kosinus). Gerechnet in doppelter Größe und danach verkleinert: so wandert
# das Bild in halben Pixeln statt in ganzen – kein Ruckeln bei so langsamer Bewegung.
# v2.35 – Bericht 15.12. 18:54: „man sieht einfach nicht, dass das reinzoomt“. Gemessen: 3,5 % über 19 s = 0,2 % pro Sekunde,
# und der Kosinus stand am Anfang/Ende fast still → unsichtbar. Jetzt nach Länge: ~0,42 %/s, 6–10 % gesamt (19 s → 8 %), und
# 60 % linear + 40 % Kosinus – die Bewegung ist ab dem ersten Bild da, klingt nur weich aus. JS-Probe rechnet genauso (zoomAt).
MINI_MOVES = {"aus": 0.0, "rein": 1.0, "raus": -1.0}


def mini_zoom(L):
    return min(0.10, max(0.06, 0.0042 * L))


def mini_move(OW, OH, L, move):
    A = MINI_MOVES.get(move, 0.0) * mini_zoom(L)
    if not A:
        return "scale=%d:%d:flags=lanczos" % (OW, OH)
    # v2.35: vorher scale(eval=frame)+crop – crop rechnete die Mitte mit der Größe vom Start (iw ändert sich nicht mit), der Zoom
    # lief also aus der Ecke oben links (gemessen: Kante links der Mitte wanderte nach innen statt nach außen). Jetzt perspective
    # (pro Bild, Bruchteil-Pixel, kubisch): mittig, Unruhe Ø 0,13 px/Bild (zoompan 0,21 – kennt nur ganze Pixel), schneller als vorher.
    # Fehlt perspective im ffmpeg → zoompan in 1,5-facher Größe.
    u = "min(1\\,in/%.3f)" % (max(0.5, L) * 30)
    e = "(0.6*%s+0.4*(0.5-0.5*cos(PI*%s)))" % (u, u)
    z = "(1+%.4f*%s)" % (A, e) if A > 0 else "(1+%.4f*(1-%s))" % (-A, e)
    if ff_has("filters", "perspective"):
        m = "(0.5-0.5/%s)" % z
        lo, hi = "%s*" + m, "%s*(1-" + m + ")"
        pts = [(lo, lo), (hi, lo), (lo, hi), (hi, hi)]
        corner = ":".join("x%d='%s':y%d='%s'" % (k, px % "W", k, py % "H") for k, (px, py) in enumerate(pts))
        return "fps=30,scale=%d:%d:flags=lanczos,perspective=%s:interpolation=cubic:sense=source:eval=frame" % (OW, OH, corner)
    W2, H2 = 2 * int(OW * 0.75), 2 * int(OH * 0.75)
    return ("fps=30,scale=%d:%d:flags=bicubic,zoompan=z='%s':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=%dx%d:fps=30"
            % (W2, H2, z, OW, OH))


def mini_keep(at, L, cuts, dur, own=False):
    """v2.38 – „ab hier kommt eine Stelle, Cut setzen, nochmal Cut, das rauslöschen, dann klippt es nach vorne“: Stücke des Videos ab `at`
    ohne die rausgeschnittenen Bereiche. Mit Song: so lange weiter, bis die Song-Stelle (L) voll ist. Mit Ton aus dem Video (own): Ton und
    Bild verlieren dieselben Stücke, das Video wird kürzer."""
    cs = sorted((max(at, float(a)), float(b)) for a, b in cuts if float(b) - float(a) > 0.04)
    segs, t, need = [], at, L
    stop = at + L if own else dur
    for a, b in cs:
        if a >= stop or (not own and need <= 1e-3):
            break
        if a > t:
            take = (a - t) if own else min(a - t, need)
            segs.append((t, t + take))
            need -= take
        t = max(t, b)
    if own and t < at + L:
        segs.append((t, at + L))
    elif not own and need > 1e-3 and t < dur:
        segs.append((t, min(dur, t + need)))
    return [(a, b, False) for a, b in segs if b - a > 0.04]


def crop_chain(cw, ch, cx, cy, rot=0.0):
    """Zuschnitt cw×ch ab (cx, cy); v2.42 mit Neigung: der Rahmen ist um `rot` Grad (im Uhrzeigersinn) um seine Mitte gedreht –
    Bild gegen den Uhrzeigersinn drehen, damit er gerade steht. Rand außerhalb des Videos wird schwarz."""
    if abs(rot) < 0.05:
        return "crop=%d:%d:%d:%d" % (cw, ch, cx, cy)
    D = int(math.ceil(math.hypot(cw, ch) / 2.0)) * 2 + 4
    mx, my = cx + cw / 2.0, cy + ch / 2.0
    return ("pad=iw+%d:ih+%d:%d:%d:color=black,crop=%d:%d:%d:%d,rotate=%.6f:ow=%d:oh=%d:c=black,crop=%d:%d:%d:%d"
            % (2 * D, 2 * D, D, D, D, D, int(round(mx + D - D / 2.0)), int(round(my + D - D / 2.0)), -math.radians(rot), D, D,
               cw, ch, (D - cw) // 2, (D - ch) // 2))


def mini_edl(raw, dur):
    """v2.41: Timeline vom Schnittplatz = [[von, bis], …] (Zeit im Video), höchstens 200 Stücke (v2.47: auch kurze Reste zwischen V1 und V2)."""
    out = []
    for c_ in (raw or [])[:200]:
        try:
            a_, b_ = max(0.0, float(c_[0])), min(float(dur), float(c_[1]))
        except (TypeError, ValueError, IndexError):
            continue
        fx = c_[2] if len(c_) > 2 and isinstance(c_[2], dict) and c_[2].get("m") in FX_MODES else None   # v2.42: Effekt je Stück
        if b_ - a_ >= 0.01:
            out.append((round(a_, 3), round(b_, 3), fx))
    return out


def mini_fill(edl, L, dur, own):
    """Mit Song: Timeline genau L lang – zu lang wird hinten gekappt, zu kurz läuft das letzte Stück weiter (wie die Vorschau zeigt),
    reicht das Video nicht, kommt die Timeline nochmal von vorn. Mit Ton aus dem Video: so lang wie die Stücke zusammen."""
    if own:
        return [(a, b, False) for a, b, _ in edl], round(sum(b - a for a, b, _ in edl), 3), \
            [(a, b, False, fx) for a, b, fx in edl]
    segs, t = [], 0.0
    for a, b, fx in edl:
        if t >= L - 1e-3:
            break
        take = min(b - a, L - t)
        segs.append((a, a + take, fx))
        t += take
    if t < L - 1e-3:
        a, b, fx = segs[-1]
        ext = min(dur, b + (L - t)) - b
        if ext > 0.02:
            segs[-1] = (a, b + ext, fx)
            t += ext
        k = 0
        while t < L - 1e-3 and k < 400:
            a, b, fx = edl[k % len(edl)]
            take = min(b - a, L - t)
            segs.append((a, a + take, fx))
            t += take
            k += 1
    segs = [x for x in segs if x[1] - x[0] > 0.02]
    return [(a, b, False) for a, b, _ in segs], L, [(a, b, False, fx) for a, b, fx in segs]


def build_mini(job):
    o = job.opts
    rec = os.path.join(SONGS, os.path.basename(str(o.get("rec") or "")))
    if not os.path.isfile(rec):
        raise UserError("Erst dein Video reinziehen (Schritt Aufnahme).")
    song = o.get("song") or {}
    sp = os.path.join(SONGS, os.path.basename(str(song.get("id") or "")))
    if not os.path.isfile(sp):
        raise UserError("Erst einen Song wählen und die Stelle ziehen (Schritt Song).")
    s0, s1 = float(song.get("start") or 0), float(song.get("end") or 0)
    L = s1 - s0
    if L < 2:
        raise UserError("Die Stelle im Song ist zu kurz.")
    pr = media_probe(rec)
    if not pr:
        raise UserError("In dieser Datei finde ich kein Video.")
    sw, sh, dur, _, rot = pr
    if rot in (90, 270):
        sw, sh = sh, sw
    fmt = o.get("fmt") if o.get("fmt") in MINI_FMT or o.get("fmt") == "frei" else "54"   # Nachricht 12.12.: „horizontal 5:4, cinematic“
    crop = None                                         # v2.30: Rahmen selbst gesetzt (Anteile des Bilds) – „zuschneiden in 16:9, 5:4 … oder frei“
    try:
        c_ = o.get("crop") or {}
        x_, y_, w_, h_ = [max(0.0, min(1.0, float(c_[k]))) for k in ("x", "y", "w", "h")]
        if w_ > 0.05 and h_ > 0.05:
            cw_, ch_ = int(min(w_, 1 - x_) * sw) // 2 * 2, int(min(h_, 1 - y_) * sh) // 2 * 2
            crop = (cw_, ch_, int(x_ * sw), int(y_ * sh))
    except (KeyError, TypeError, ValueError):
        crop = None
    try:                                                # v2.42: Neigung des Rahmens (Grad, im Uhrzeigersinn)
        rot = max(-45.0, min(45.0, float((o.get("crop") or {}).get("r") or 0)))
    except (TypeError, ValueError, AttributeError):
        rot = 0.0
    if fmt in MINI_FMT:
        OW, OH, fname = MINI_FMT[fmt]
    else:                                               # frei: kurze Seite 1080, lange höchstens 1920
        r_ = (crop[0] / float(crop[1])) if crop else sw / float(sh)
        OW, OH = (1080 * r_, 1080) if r_ >= 1 else (1080, 1080 / r_)
        k_ = min(1.0, 1920.0 / max(OW, OH))
        OW, OH, fname = int(OW * k_) // 2 * 2, int(OH * k_) // 2 * 2, "frei"
        fname = "frei %d×%d" % (OW, OH)
    caps = clean_caps(o.get("captions"), words=True)
    style = dict(o.get("capstyle") or {})
    if not style.get("look"):
        style = {"look": "film", "color": "auto", "size": 1.0, "pos": "untertitel", "contrast": "auto", "anim": "aus"}
    job.say("Aufnahme %d×%d, %.1f s · Song-Stelle %.1f–%.1f s (%.1f s) · %d Textzeilen · %s"
            % (sw, sh, dur, s0, s1, L, len(caps), fname), 5)
    at = o.get("at")
    own = os.path.basename(rec) == os.path.basename(sp)  # v2.38: Ton aus dem Video selbst
    edl = mini_edl(o.get("edl"), dur)
    fxr = []
    if edl:                                             # v2.41: Timeline aus dem Schnittplatz – Stücke in deiner Reihenfolge
        segs_, L, segfx = mini_fill(edl, L, dur, own)
        plans = [{"segs": segs_, "sync": bool(o.get("sync")), "take": 0}]
        t_ = 0.0                                        # v2.42: Effekte je Stück → Stellen im fertigen Video
        for a_, b_, _, fx_ in segfx:
            if fx_:
                fxr.append((round(t_, 3), round(t_ + b_ - a_, 3), fx_["m"], fx_.get("c"), bool(fx_.get("h"))))
            t_ += b_ - a_
        at = segs_[0][0]
        job.say("Timeline: %d Stück%s – %s" % (len(edl), "" if len(edl) == 1 else "e",
                                               ", ".join("%s–%s" % (fmt_t(a), fmt_t(b)) for a, b, _ in edl[:8])), 15)
    elif at is not None:                                  # v2.30: Stelle im Video hast du selbst gewählt (Fenster auf dem Filmstreifen)
        at = max(0.0, min(float(at), max(0.0, dur - L)))
        plans = mini_plan(dur, [(0.0, dur)], L, s0, [None], "1") if dur < L else \
            [{"segs": [(at, at + L, False)], "sync": bool(o.get("sync")), "take": 0}]
        job.say("Stelle im Video: %s–%s%s" % (fmt_t(at), fmt_t(min(dur, at + L)), " (lippensynchron)" if o.get("sync") else ""), 15)
        xcut = []
        for c_ in (o.get("cut") or [])[:40]:
            try:
                a_, b_ = float(c_[0]), float(c_[1])
            except (TypeError, ValueError, IndexError):
                continue
            if b_ - a_ > 0.04:
                xcut.append((a_, b_))
        if xcut and dur >= L:
            segs_ = mini_keep(at, L, xcut, dur, own)
            if segs_:
                plans = [{"segs": segs_, "sync": bool(o.get("sync")) and own, "take": 0}]
                if own:
                    L = round(sum(b - a for a, b, _ in segs_), 3)
                job.say("Rausgeschnitten: %s" % ", ".join("%s–%s" % (fmt_t(a), fmt_t(b)) for a, b in xcut), 16)
    else:
        cuts = []
        try:
            measure_activity(rec, None, 4, cuts)
        except Exception as e:
            logline("Mini: Bewegung nicht messbar (%r)" % e)
        takes = mini_takes(dur, cuts)
        job.say("%d Take%s im Video" % (len(takes), "" if len(takes) == 1 else "s"), 12)
        runs = mini_runs(rec, sp, cuts)
        if runs:
            job.say("Song im Video erkannt – %d Take%s laufen lippensynchron" % (len(runs), "" if len(runs) == 1 else "s"), 18)
        # Takes = Song-Läufe + der Rest zwischen ihnen (nach Bildschnitten); Läufe bringen ihren Versatz mit
        rest, t = [], 0.0
        for a, b, _ in runs:
            if a - t >= 1.5:
                rest += [(max(x, t), min(y, a)) for x, y in takes if min(y, a) - max(x, t) >= 1.5]
            t = max(t, b)
        rest += [(max(x, t), y) for x, y in takes if y - max(x, t) >= 1.5]
        allt = sorted([(a, min(b, dur), off) for a, b, off in runs] + [(a, b, None) for a, b in rest])
        takes, syncs = [(a, b) for a, b, _ in allt], [off for _, _, off in allt]
        plans = mini_plan(dur, takes, L, s0, syncs, o.get("n") or "auto")
    job.say("Plan: %d Video%s" % (len(plans), "" if len(plans) == 1 else "s"), 20)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    base = slug(re.sub(r"^\d{8}-\d{6}_", "", os.path.splitext(os.path.basename(rec))[0]))
    seed = int(o.get("seed") or random.randint(1, 99999))
    lut = film_lut("kino") if o.get("grade") == "kino" else None
    move = o.get("move") if o.get("move") in MINI_MOVES else "aus"
    for k, pl in enumerate(plans):
        p0 = 20 + 78 * k / len(plans)
        name = "%s_mini_%s_%d.mp4" % (base, stamp, k + 1)
        out = os.path.join(OUT, name)
        segs = pl["segs"]
        job.say("Video %d/%d: Ausschnitt suchen …" % (k + 1, len(plans)), p0)
        cw, ch, cx, cy = crop or mini_crop(rec, segs[0][0], min(L, segs[0][1] - segs[0][0]), sw, sh, OW / OH)
        vf = "%s,%s,setsar=1,fps=30" % (crop_chain(cw, ch, cx, cy, rot), mini_move(OW, OH, L, move))
        if lut:                                         # „Kino“: Film-Farben zu 70 % + leichte Vignette
            vf += ",split[g0][g1];[g1]lut3d=file=%s:interp=tetrahedral[g2];[g0][g2]blend=all_mode=normal:all_opacity=0.7,vignette=PI/5" % ff_quote(lut)
        job.say("Video %d/%d: %s%s …" % (k + 1, len(plans), " + ".join("%s–%s%s" % (fmt_t(a), fmt_t(b), " rückwärts" if r else "")
                                                                         for a, b, r in segs), " (lippensynchron)" if pl["sync"] else ""),
                p0 + 25 / len(plans))
        fc = []
        for j, (a, b, r) in enumerate(segs):
            fc.append("[0:v]trim=start=%.3f:end=%.3f,setpts=PTS-STARTPTS%s[s%d]" % (a, b, ",reverse" if r else "", j))
        fc.append("%sconcat=n=%d:v=1:a=0[cat];[cat]%s,format=yuv420p[v]" % ("".join("[s%d]" % j for j in range(len(segs))), len(segs), vf))
        fade = "afade=t=in:d=0.02,afade=t=out:st=%.3f:d=0.03" % max(0, L - 0.03)
        if own and (len(segs) > 1 or o.get("aud") or abs(segs[0][0] - s0) > 0.02):   # v2.38/2.41: Ton aus dem Video mit denselben Stücken wie das Bild
            aud = [(a, b, False) for a, b, _ in mini_edl(o.get("aud"), dur)] or segs   # v2.47: V2 legt nur Bild drüber, der Ton bleibt der von V1
            for j, (a, b, r) in enumerate(aud):
                fc.append("[1:a]atrim=start=%.3f:end=%.3f,asetpts=PTS-STARTPTS[t%d]" % (a, b, j))
            fc.append("%sconcat=n=%d:v=0:a=1,%s[aud]" % ("".join("[t%d]" % j for j in range(len(aud))), len(aud), fade))
            fcs = ";".join(fc)
            ff_h264(["-i", rec, "-i", sp, "-filter_complex", fcs, "-map", "[v]", "-map", "[aud]", "-t", "%.3f" % L],
                    ["-c:a", "aac", "-b:a", "256k", "-movflags", "+faststart", out], q="out")
        else:
            fcs = ";".join(fc)
            ff_h264(["-i", rec, "-ss", "%.3f" % s0, "-t", "%.3f" % L, "-i", sp, "-filter_complex", fcs, "-map", "[v]", "-map", "1:a",
                     "-t", "%.3f" % L],
                    ["-c:a", "aac", "-b:a", "256k", "-af", fade, "-movflags", "+faststart", out], q="out")
        _, meta = base_paths(out)
        save_json(meta, {"mini": {"rec": os.path.basename(rec), "song": song, "segs": segs, "sync": pl["sync"], "fmt": fmt,
                                  "grade": o.get("grade") or "original", "move": move, "fx": o.get("fx")}})
        fx = o.get("fx") if isinstance(o.get("fx"), dict) else None
        rr = list(fxr)
        if not rr and fx and fx.get("mode") in FX_MODES:   # v2.41-Form: ein Effekt, ganz oder ein Stück
            try:
                fa = 0.0 if fx.get("a") is None else float(fx["a"])
                fb = L if fx.get("b") is None else float(fx["b"])
                rr = [(fa, fb, fx["mode"], fx.get("c"), bool(fx.get("h")))]
            except (TypeError, ValueError):
                rr = []
        if rr:                                          # v2.41/2.42: Effekte mit Personen-Maske, je Stelle ein eigener
            job.say("Video %d/%d: Effekte – %s …" % (k + 1, len(plans), ", ".join("%s %s–%s" % (FX_MODES[r[2]], fmt_t(r[0]), fmt_t(r[1])) for r in rr[:6])),
                    p0 + 30 / len(plans))
            fx_video(out, out, rr, job.say, p0 + 30 / len(plans), p0 + 55 / len(plans))
        if caps:
            job.say("Video %d/%d: Text drauf (%d Zeilen) …" % (k + 1, len(plans), len(caps)), p0 + 55 / len(plans))
        finish_video(out, o.get("captions") or [], style, "aus", seed=seed + k)
        job.files.append({"file": name, "name": "Video %d" % (k + 1),
                          "label": "ab %s im Video%s" % (fmt_t(segs[0][0]), " · lippensynchron" if pl["sync"] else ""), "a": segs[0][0]})
    job.file = job.files[0]["file"]
    record_event({"type": "mini", "rec": os.path.basename(rec), "song": song.get("id"), "L": round(L, 2), "fmt": fmt,
                  "at": at, "synced": sum(1 for p_ in plans if p_["sync"]), "videos": len(job.files), "capstyle": style.get("look")})
    job.say("Fertig: %d Video%s" % (len(job.files), "" if len(job.files) == 1 else "s"), 100)


# ---------- v2.41 Effekte mit Personen-Maske (Bericht 18.12. + 11 Beispielbilder: leuchtende Gestalten, Wärmebild,
# Schattenriss, Person als Fenster in ein anderes Bild, Personen aus Lichtpunkten) ----------
# v2.48: Schattenriss + Doppelbild raus („trash“ – im Doppelbild lag die Person auf sich selbst), dafür Nachzieher und Strahlen.
# Personen-Erkennung: DeepLabV3 + MobileNetV3-Large (torchvision, BSD-3, Klasse 15 = Person) in reinem PyTorch nachgebaut –
# torchvision gibt es nicht passend zu jeder torch-Version (Mac/Python 3.14), die Gewichte (42 MB) lädt download() selbst.
# Gegen torchvision geprüft (v241/segcheck.py): gleiche Ausgabe bis auf Rundung.
SEG_URL = "https://download.pytorch.org/models/deeplabv3_mobilenet_v3_large-fc3c493d.pth"
_SEG = []
SEG_LOCK = threading.Lock()
FX_MODES = {"leuchten": "Leuchten", "partikel": "Glitzer", "waerme": "Wärmebild", "echo": "Nachzieher", "strahlen": "Strahlen"}
# v2.42 – „bei den Modi die Farben einstellen können“: je Modus ein paar Farben (erste = Standard, wie bisher)
FX_COLS = {"leuchten": [("blau", (0.35, 0.62, 1.0)), ("weiss", (1.0, 0.92, 0.78)), ("rot", (1.0, 0.25, 0.2)), ("lila", (0.72, 0.38, 1.0)), ("gruen", (0.35, 1.0, 0.55))],
           "partikel": [("blau", (0.25, 0.5, 1.0)), ("cyan", (0.2, 0.95, 1.0)), ("pink", (1.0, 0.32, 0.8)), ("gold", (1.0, 0.75, 0.25))],
           "waerme": [("regenbogen", None), ("glut", None), ("nacht", None)],
           "echo": [("szene", None), ("bunt", None), ("blau", (0.25, 0.55, 1.0)), ("rot", (1.0, 0.25, 0.2)), ("weiss", (1.0, 0.95, 0.88)), ("gruen", (0.3, 1.0, 0.5))],
           "strahlen": [("lila", (0.68, 0.36, 1.0)), ("blau", (0.32, 0.6, 1.0)), ("gold", (1.0, 0.74, 0.3)), ("rot", (1.0, 0.28, 0.2)), ("weiss", (1.0, 0.95, 0.88))]}


def fx_col(mode, key):
    cols = FX_COLS.get(mode) or [(None, None)]
    for k, v in cols:
        if k == key:
            return k, v
    return cols[0]


def _fx_glut(x):
    """Glut-Skala: schwarz → lila → rot → orange → gelb → weiß."""
    np = lazy_import("numpy", ["numpy"])
    st = np.array([0, 0.25, 0.5, 0.72, 0.9, 1.0], np.float32)
    cs = np.array([[0.02, 0.0, 0.06], [0.35, 0.05, 0.55], [0.85, 0.15, 0.3], [1.0, 0.5, 0.05], [1.0, 0.85, 0.2], [1.0, 1.0, 0.9]], np.float32)
    x = np.clip(x, 0, 1)
    return np.stack([np.interp(x, st, cs[:, c]) for c in range(3)], -1).astype(np.float32)


def _seg_build(torch):
    nn = torch.nn

    def cna(i, o, k=3, s=1, g=1, d=1, act="hs", eps=0.001):
        L = [nn.Conv2d(i, o, k, s, (k - 1) // 2 * d, dilation=d, groups=g, bias=False), nn.BatchNorm2d(o, eps=eps)]
        if act == "hs":
            L.append(nn.Hardswish())
        elif act == "re":
            L.append(nn.ReLU())
        return nn.Sequential(*L)

    def mkdiv(v, d=8):
        n = max(d, int(v + d / 2) // d * d)
        return n + d if n < 0.9 * v else n

    class SE(nn.Module):
        def __init__(self, c):
            super().__init__()
            sq = mkdiv(c // 4)
            self.fc1, self.fc2 = nn.Conv2d(c, sq, 1), nn.Conv2d(sq, c, 1)

        def forward(self, x):
            s = torch.nn.functional.adaptive_avg_pool2d(x, 1)
            s = torch.nn.functional.hardsigmoid(self.fc2(torch.relu(self.fc1(s))))
            return x * s

    class IR(nn.Module):
        def __init__(self, i, k, e, o, se, act, s, d):
            super().__init__()
            L = []
            if e != i:
                L.append(cna(i, e, 1, act=act))
            L.append(cna(e, e, k, 1 if d > 1 else s, g=e, d=d, act=act))
            if se:
                L.append(SE(e))
            L.append(cna(e, o, 1, act=None))
            self.block = nn.Sequential(*L)
            self.res = s == 1 and i == o

        def forward(self, x):
            y = self.block(x)
            return x + y if self.res else y

    cfg = [(16, 3, 16, 16, 0, "re", 1, 1), (16, 3, 64, 24, 0, "re", 2, 1), (24, 3, 72, 24, 0, "re", 1, 1),
           (24, 5, 72, 40, 1, "re", 2, 1), (40, 5, 120, 40, 1, "re", 1, 1), (40, 5, 120, 40, 1, "re", 1, 1),
           (40, 3, 240, 80, 0, "hs", 2, 1), (80, 3, 200, 80, 0, "hs", 1, 1), (80, 3, 184, 80, 0, "hs", 1, 1),
           (80, 3, 184, 80, 0, "hs", 1, 1), (80, 3, 480, 112, 1, "hs", 1, 1), (112, 3, 672, 112, 1, "hs", 1, 1),
           (112, 5, 672, 160, 1, "hs", 2, 2), (160, 5, 960, 160, 1, "hs", 1, 2), (160, 5, 960, 160, 1, "hs", 1, 2)]

    class ASPP(nn.Module):
        def __init__(self, i=960, o=256, rates=(12, 24, 36)):
            super().__init__()
            m = [nn.Sequential(nn.Conv2d(i, o, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU())]
            for r in rates:
                m.append(nn.Sequential(nn.Conv2d(i, o, 3, padding=r, dilation=r, bias=False), nn.BatchNorm2d(o), nn.ReLU()))
            m.append(nn.Sequential(nn.AdaptiveAvgPool2d(1), nn.Conv2d(i, o, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU()))
            self.convs = nn.ModuleList(m)
            self.project = nn.Sequential(nn.Conv2d(5 * o, o, 1, bias=False), nn.BatchNorm2d(o), nn.ReLU(), nn.Dropout(0.5))

        def forward(self, x):
            r = [c(x) for c in self.convs[:-1]]
            p = self.convs[-1](x)
            r.append(torch.nn.functional.interpolate(p, size=x.shape[-2:], mode="bilinear", align_corners=False))
            return self.project(torch.cat(r, 1))

    class Net(nn.Module):
        def __init__(self):
            super().__init__()
            self.backbone = nn.Sequential(cna(3, 16, 3, 2), *[IR(*c) for c in cfg], cna(160, 960, 1))
            self.classifier = nn.Sequential(ASPP(), nn.Conv2d(256, 256, 3, padding=1, bias=False), nn.BatchNorm2d(256), nn.ReLU(),
                                            nn.Conv2d(256, 21, 1))

        def forward(self, x):
            y = self.classifier(self.backbone(x))
            return torch.nn.functional.interpolate(y, size=x.shape[-2:], mode="bilinear", align_corners=False)

    return Net()


def seg_model(say=lambda m, *a: None):
    """(torch, Netz, Gerät) – lädt beim ersten Mal die Gewichte (42 MB)."""
    if _SEG:
        return _SEG[0]
    import importlib
    try:
        importlib.import_module("torch")
    except ImportError:
        say("Einmalig: installiere PyTorch (ca. 140 MB) …")
        if not pip_install(["torch", "numpy"]):
            raise UserError("PyTorch ließ sich nicht installieren – Effekte gehen ohne nicht")
        _user_site_refresh()
    import torch
    os.makedirs(MODELS, exist_ok=True)
    ck = os.path.join(MODELS, "deeplabv3_mbv3l-fc3c493d.pth")
    if not os.path.isfile(ck) or os.path.getsize(ck) < 1000000:
        say("Einmalig: lade die Personen-Erkennung (ca. 42 MB) …")
        download(SEG_URL, ck)
    net = _seg_build(torch)
    sd = torch.load(ck, map_location="cpu", weights_only=True)
    net.load_state_dict({k: v for k, v in sd.items() if not k.startswith("aux_classifier")})
    net.eval()
    dev = "cpu"
    try:
        if torch.backends.mps.is_available():
            dev = "mps"
    except Exception:
        pass
    net.to(dev)
    _SEG.append((torch, net, dev))
    return _SEG[0]


def seg_person(rgb, short=384):
    """rgb uint8 H×W×3 → Personen-Wahrscheinlichkeit float32 H'×W' (kleiner gerechnet, kurze Seite `short`)."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    torch, net, dev = seg_model()
    H, W = rgb.shape[:2]
    k = short / float(min(H, W))
    w, h = max(32, int(round(W * k))), max(32, int(round(H * k)))
    x = np.asarray(Image.fromarray(rgb).resize((w, h), Image.BILINEAR), np.float32) / 255.0
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    t = torch.from_numpy(np.ascontiguousarray(x.transpose(2, 0, 1)))[None].to(dev)
    with SEG_LOCK, torch.no_grad():
        o = net(t)
        p = torch.softmax(o, 1)[0, 15]
    return p.float().cpu().numpy()


# ---- Bildbausteine (numpy, float32 0..1)
def _fx_resize(a, w, h):
    from PIL import Image
    np = lazy_import("numpy", ["numpy"])
    if a.ndim == 2:
        return np.asarray(Image.fromarray(a.astype(np.float32), "F").resize((w, h), Image.BILINEAR), np.float32)
    return np.stack([_fx_resize(a[..., c], w, h) for c in range(a.shape[2])], -1)


def _fx_box(x, r):
    """Kastenfilter Radius r in beide Richtungen (Summen, Rand wiederholt)."""
    np = lazy_import("numpy", ["numpy"])
    for ax in (0, 1):
        pad = [(0, 0), (0, 0)]
        pad[ax] = (r + 1, r)
        c = np.cumsum(np.pad(x, pad, mode="edge"), ax)
        n = x.shape[ax]
        x = (np.take(c, range(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, range(0, n), ax)) / float(2 * r + 1)
    return x


def _fx_blur(a, r):
    """Weichzeichnen mit Radius r (px): klein rechnen, dreimal Kastenfilter (≈ Gauß), wieder groß – schnell auch für große Radien."""
    np = lazy_import("numpy", ["numpy"])
    if r < 0.5:
        return a
    H, W = a.shape[:2]
    f = max(1, int(r // 4))
    w, h = max(8, W // f), max(8, H // f)

    def one(x):
        y = _fx_resize(x, w, h) if f > 1 else x
        rr = max(1, int(round(r / f * 0.58)))
        for _ in range(3):
            y = _fx_box(y, rr)
        return _fx_resize(y, W, H) if f > 1 else y
    if a.ndim == 2:
        return one(a).astype(np.float32)
    return np.stack([one(a[..., c]) for c in range(a.shape[2])], -1).astype(np.float32)


def _fx_guided(I, p, r, eps=2e-3):
    """Guided Filter (He et al. 2010) – zieht die grobe Maske an die Kanten im Bild. I, p: H×W float."""
    np = lazy_import("numpy", ["numpy"])

    def box(x):
        c = np.cumsum(np.cumsum(np.pad(x, ((r + 1, r), (r + 1, r)), mode="edge"), 0), 1)
        s = c[2 * r + 1:, 2 * r + 1:] - c[:-2 * r - 1, 2 * r + 1:] - c[2 * r + 1:, :-2 * r - 1] + c[:-2 * r - 1, :-2 * r - 1]
        return s / float((2 * r + 1) ** 2)
    mI, mp = box(I), box(p)
    a = (box(I * p) - mI * mp) / (box(I * I) - mI * mI + eps)
    b = mp - a * mI
    return box(a) * I + box(b)


def _fx_turbo(x):
    """Google-Turbo-Farbskala (Polynom-Näherung, Mikhailov 2019): 0 = dunkelblau … 1 = dunkelrot."""
    np = lazy_import("numpy", ["numpy"])
    x = np.clip(x, 0, 1)
    r = 0.13572138 + x * (4.61539260 + x * (-42.66032258 + x * (132.13108234 + x * (-152.94239396 + x * 59.28637943))))
    g = 0.09140261 + x * (2.19418839 + x * (4.84296658 + x * (-14.18503333 + x * (4.27729857 + x * 2.82956604))))
    b = 0.10667330 + x * (12.64194608 + x * (-60.58204836 + x * (110.36276771 + x * (-89.90310912 + x * 27.34824973))))
    return np.clip(np.stack([r, g, b], -1), 0, 1)


def _fx_luma(img):
    return img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114


def _fx_relief(Y, m, S):
    """Innenzeichnung der Person, −1 … 1: Helligkeit gegen die Umgebung IN der Person – Arme, Falten, Gesicht, egal wie dunkel gefilmt."""
    np = lazy_import("numpy", ["numpy"])
    a = _fx_blur(m, S * 0.05) + 1e-3
    lo = _fx_blur(Y * m, S * 0.05) / a
    y = _fx_blur(Y, S * 0.0025)
    return np.clip((y - lo) / (0.35 * lo + 0.05), -1, 1)


_FXF = {}


def _fx_field(H, W):
    """Feste Zufallsfelder je Größe (Punkt ja/nein, Tempo, Takt) – bleiben über die Bilder gleich, damit es funkelt statt rauscht."""
    np = lazy_import("numpy", ["numpy"])
    if (H, W) not in _FXF:
        if len(_FXF) > 6:
            _FXF.clear()
        g = np.random.default_rng(48)
        c = 2 if min(H, W) > 700 else 1                     # Punkte 2×2 px im fertigen Video, sonst frisst die Kompression sie
        h, w = -(-H // c), -(-W // c)
        up = (lambda a: np.repeat(np.repeat(a, c, 0), c, 1)[:H, :W])
        _FXF[(H, W)] = tuple(up(x) for x in (g.random((h, w), np.float32), g.random((h, w), np.float32), g.random((h, w), np.float32) * 6.2832))
    return _FXF[(H, W)]


def _fx_nebula(H, W, k):
    """Zwei weiche Wolkenfelder 0..1, die langsam ineinander wandern."""
    np = lazy_import("numpy", ["numpy"])
    key = ("neb", H, W)
    if key not in _FXF:
        g = np.random.default_rng(5)
        n = 256

        def cloud():
            a = np.zeros((n, n), np.float32)
            for o, w in ((4, 1.0), (8, 0.6), (16, 0.35), (32, 0.2), (64, 0.1)):
                q = g.random((o, o), np.float32)
                q = np.pad(q, ((0, 1), (0, 1)), mode="wrap")                     # nahtlos, damit das Wandern nicht springt
                t = np.arange(n) * o / float(n)
                i, f = t.astype(int), (t - t.astype(int)).astype(np.float32)
                f = f * f * (3 - 2 * f)
                r = q[i][:, i] * (1 - f) + q[i][:, i + 1] * f
                r2 = q[i + 1][:, i] * (1 - f) + q[i + 1][:, i + 1] * f
                a += w * (r * (1 - f[:, None]) + r2 * f[:, None])
            a = (a - a.min()) / (a.max() - a.min())
            return a
        _FXF[key] = (cloud(), cloud(), cloud())
    A, B, D = _FXF[key]
    n = A.shape[0]
    L = float(max(H, W))
    sh = lambda a, vx, vy: _fx_shift(a, k * vx, k * vy)
    a = np.clip((sh(A, 0.10, 0.04) + sh(B, -0.07, 0.05) - 0.62) * 1.7, 0, 1)
    h, w = max(2, int(n * H / L)), max(2, int(n * W / L))
    return np.clip(_fx_resize(a[:h, :w], W, H), 0, 1), np.clip(_fx_resize((np.clip((sh(D, 0.05, -0.06) - 0.35) * 2.2, 0, 1))[:h, :w], W, H), 0, 1)


def _fx_shift(a, dx, dy):
    """a um dx/dy Pixel (auch Bruchteile) im Kreis verschieben."""
    np = lazy_import("numpy", ["numpy"])
    ix, iy = int(np.floor(dx)), int(np.floor(dy))
    fx, fy = float(dx - ix), float(dy - iy)
    r = lambda x, y: np.roll(a, (iy + y, ix + x), (0, 1))
    return (r(0, 0) * (1 - fx) + r(1, 0) * fx) * (1 - fy) + (r(0, 1) * (1 - fx) + r(1, 1) * fx) * fy


def fx_palette(img, m):
    """Zwei Farben aus der Szene: die stärkste an der Person, dazu die stärkste andere im Bild (sonst ein Nachbarton). RGB 0..1, 2×3."""
    np = lazy_import("numpy", ["numpy"])
    st = max(1, min(img.shape[:2]) // 180)
    a, w = img[::st, ::st].reshape(-1, 3), m[::st, ::st].reshape(-1)
    mx, mn = a.max(1), a.min(1)
    ch = mx - mn
    sat = ch / (mx + 1e-4)
    r, g, b = a[:, 0], a[:, 1], a[:, 2]
    d = np.where(ch < 1e-4, 1, ch)
    hue = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60.0
    wt = ch * np.clip((mx - 0.06) / 0.2, 0, 1)

    def hist(ww):
        h = np.bincount((hue / 10).astype(int) % 36, ww, 36)
        return sum(np.roll(h, q) * v for q, v in ((-2, 0.4), (-1, 0.8), (0, 1.0), (1, 0.8), (2, 0.4)))
    hp, hb = hist(wt * w), hist(wt * (1 - w))
    h1 = int(np.argmax(hp / (hp.sum() + 1e-6) + 0.35 * hb / (hb.sum() + 1e-6)))
    al = hp / (hp.sum() + 1e-6) + 0.9 * hb / (hb.sum() + 1e-6)
    far = np.array([min(abs(q - h1), 36 - abs(q - h1)) >= 5 for q in range(36)])
    h2 = int(np.argmax(al * far))
    if al[h2] < 0.18 * al[h1]:
        h2 = (h1 + (3 if h1 < 18 else -3)) % 36

    def rgb(hh):
        sel = np.abs((hue / 10 - hh - 0.5 + 18) % 36 - 18) < 2.5
        s_ = float((sat * wt * sel).sum() / ((wt * sel).sum() + 1e-6))
        s_ = min(0.8, max(0.3, s_ * 1.35))                 # etwas kräftiger als gefilmt, aber nie knallig
        x = ((hh + 0.5) * 10 / 60.0) % 6
        c_ = [abs(x - 3) - 1, 2 - abs(x - 2), 2 - abs(x - 4)]
        return [1 - s_ + s_ * min(1.0, max(0.0, v)) for v in c_]
    return np.array([rgb(h1), rgb(h2)], np.float32)


def _fx_stars(H, W, m, k, S):
    """Einzelne große Glitzer-Sterne (vier Zacken), die kurz aufblitzen."""
    np = lazy_import("numpy", ["numpy"])
    out = np.zeros((H, W), np.float32)
    L0 = max(5, int(S * 0.045))
    ks = []
    for L in (L0, int(L0 * 0.62), int(L0 * 0.4)):           # drei Größen
        ax = np.arange(-L, L + 1, dtype=np.float32)
        arm = (1 - np.abs(ax) / L) ** 3
        thin = np.exp(-(ax / max(0.8, S * 0.0014 * (0.5 + 0.5 * L / L0))) ** 2)
        ks.append((L, np.maximum(arm[:, None] * thin[None, :], thin[:, None] * arm[None, :])))
    g = np.random.default_rng(99)
    R = g.random((1100, 5))
    for q, (a, b, p, v, f) in enumerate(R):
        L, kern = ks[0 if q % 7 == 0 else 1 if q % 3 == 0 else 2]
        t = np.sin(p * 6.2832 + k * (0.1 + 0.14 * v))
        y, x = int(L + a * (H - 2 * L - 2)), int(L + b * (W - 2 * L - 2))
        if t < 0.75 or y < L or x < L or m[y, x] < 0.6:
            continue
        out[y - L:y + L + 1, x - L:x + L + 1] += kern * float((t - 0.75) / 0.25 * (0.5 + 0.6 * f))
    return np.clip(out, 0, 1.3)


def _fx_zoom(a, z, cx, cy):
    """a um den Punkt (cx, cy) um z vergrößern, gleiche Größe."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    H, W = a.shape
    return np.asarray(Image.fromarray(a.astype(np.float32)).transform((W, H), Image.AFFINE, (1 / z, 0, cx - cx / z, 0, 1 / z, cy - cy / z), Image.BILINEAR), np.float32)


FX_ECHO = [(0.2, 0.95, 1.0), (0.2, 0.55, 1.0), (0.45, 0.3, 1.0), (0.85, 0.25, 0.95), (1.0, 0.25, 0.55), (1.0, 0.45, 0.2)]   # Farben der Nachzieher, neu → alt
FX_EGAP = 4                                                 # alle 4 Bilder ein Echo (0,13 s)


def fx_frame(img, m, mode, rng, k=0, echo=None, col=None, pal2=None):
    """Ein Bild: img H×W×3 (0..1), m Maske H×W (0..1, 1 = Person). Gibt das fertige Bild zurück."""
    np = lazy_import("numpy", ["numpy"])
    H, W = m.shape
    S = float(min(W, H))
    Y = _fx_luma(img)
    grain = rng.standard_normal((H, W)).astype(np.float32)
    M = m[..., None]
    ck, cv = fx_col(mode, col)
    C = np.array(cv, np.float32) if cv is not None else None
    if mode == "leuchten":                               # deckend weiße Gestalt, satter Farbrand, Umgebung dunkel und eingefärbt (Bilder 24, 32, 33)
        # v2.48: „man sieht mich da noch ordentlich durch“ – Körper ist zu 100 % deckend, innen nur ein Hauch der tiefsten Falten
        fold = np.clip(-_fx_blur(_fx_relief(Y, m, S), S * 0.007) - 0.4, 0, 0.6)[..., None]
        core = 1.0 - fold * (1.0 - C) * 0.18
        g1, g2, g3 = _fx_blur(m, S * 0.008), _fx_blur(m, S * 0.028), _fx_blur(m, S * 0.1)
        sat = np.clip(C ** 1.8, 0, 1)                      # Rand kräftiger als die Farbe selbst
        bg = (0.45 * img + 0.55 * Y[..., None] * (0.25 + 1.0 * sat)) * 0.42
        halo = np.clip(1.0 * g1[..., None] * (0.5 * C + 0.5 * sat) + 0.95 * g2[..., None] * sat + 0.55 * g3[..., None] * sat, 0, 1)
        out = 1 - (1 - bg) * (1 - halo)
        out = out * (1 - M) + core * M
        out += grain[..., None] * (0.05 - 0.03 * M)
    elif mode == "partikel":                             # Galaxie: Nebel und schwebende Sterne im Körper, sanftes Leuchten (Bilder 31, 33)
        sat = np.clip(C ** 1.8, 0, 1)
        f1, f2, ph = _fx_field(H, W)
        rel = _fx_blur(_fx_relief(Y, m, S), S * 0.006)
        rim = np.clip((m - _fx_blur(m, S * 0.02)) * 2.0, 0, 1)
        neb, neb2 = _fx_nebula(H, W, k)
        neb = np.clip(neb * (0.85 + 0.3 * rel), 0, 1)
        c2 = np.clip(sat * 0.55 + np.array([0.45, 0.12, 0.5], np.float32) * float(sat.max()), 0, 1)     # zweite Nebelfarbe Richtung Violett
        mix = neb2[..., None]
        body = (sat * 0.10 + (sat * (1 - mix) + c2 * mix) * (0.62 * neb ** 1.5)[..., None] + C * (0.30 * neb ** 4)[..., None])
        body = body + (0.42 * rim)[..., None] * (0.5 * sat + 0.5 * C)                  # Kante leuchtet, damit die Gestalt klar bleibt
        light = np.zeros((H, W), np.float32)
        for q, (th, sp, pw, gain) in enumerate(((0.030, 0.10, 2, 0.75), (0.010, 0.22, 3, 1.0), (0.0035, 0.42, 4, 1.3))):     # drei Tiefen: hinten klein + langsam
            dx, dy = int(k * sp * S / 1080.0), int(-k * sp * 0.6 * S / 1080.0)          # sie schweben
            f, p = np.roll(f1, (dy + 131 * q, dx + 257 * q), (0, 1)), np.roll(ph, (dy + 131 * q, dx + 257 * q), (0, 1))
            tw = 0.35 + 0.65 * np.clip(np.sin(p + k * (0.05 + 0.03 * q)), 0, 1) ** pw   # ruhiges Funkeln
            d = ((f < th) * tw * gain).astype(np.float32)
            light += np.clip(_fx_blur(d, 1.2 + 0.7 * q) * (4 + 7 * q), 0, 1.5) if q else d
        light = np.clip(light * (0.55 + 0.75 * neb) + _fx_stars(H, W, m, k, S), 0, 1.6) * m
        glow = _fx_blur(light, S * 0.005) * 0.9 + _fx_blur(light, S * 0.02) * 0.9
        aura = _fx_blur(m, S * 0.012) * 0.38 + _fx_blur(m, S * 0.05) * 0.34             # leuchtet, aber nicht so stark wie „Leuchten“
        bg = (0.25 * img + 0.75 * Y[..., None] * (0.5 + 0.6 * sat)) * 0.3
        out = 1 - (1 - bg) * (1 - np.clip(aura[..., None] * (0.7 * sat + 0.3 * C), 0, 1))
        out = out * (1 - M) + (body + light[..., None] * (0.72 + 0.28 * C)) * M
        out = 1 - (1 - np.clip(out, 0, 1)) * (1 - np.clip(glow[..., None] * (0.55 * sat + 0.45 * C) * 0.75, 0, 1))
        out += grain[..., None] * 0.025
    elif mode == "waerme":                               # Wärmebild: glatter Verlauf über die Person, Raum kühl blau (Reel „treads“, Bilder 28, 29)
        inner = _fx_blur(m, S * 0.05)
        yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
        ys = np.nonzero(m.max(1) > 0.5)[0]                 # Kopf kühler (grün/gelb), unten heißer (rot) – wie im Beispiel
        y0, y1 = (ys[0] / float(H), ys[-1] / float(H)) if len(ys) else (0.0, 1.0)
        yp = np.clip((yy - y0) / max(0.05, y1 - y0), 0, 1)
        soft = _fx_blur(_fx_relief(Y, m, S), S * 0.018)    # nur große Formen (Arm, Kapuze), kein Hemdmuster
        heat = np.clip(0.36 + 0.24 * inner + 0.36 * yp + 0.05 * soft, 0.3, 1)
        person = _fx_glut(heat) if ck == "glut" else (np.array([0.1, 1.0, 0.25], np.float32) * (0.35 + 0.75 * heat[..., None])) if ck == "nacht" else _fx_turbo(heat)
        cv_ = np.clip(0.05 + 0.1 * (1 - yy) + 0.16 * _fx_blur(Y, S * 0.05), 0.02, 0.27)
        cool = (_fx_glut(cv_ * 0.9) if ck == "glut" else (np.array([0.05, 0.4, 0.1], np.float32) * (0.25 + 1.2 * cv_[..., None])) if ck == "nacht"
                else _fx_turbo(cv_))
        edge = np.clip(_fx_blur(m, S * 0.003) * 1.3 - 0.15, 0, 1)[..., None]
        out = cool * (1 - edge) + person * edge
        if ck == "nacht":
            out = out + grain[..., None] * np.array([0.02, 0.06, 0.02], np.float32)
    elif mode == "echo":                                 # Nachzieher: farbige Echos der letzten Bewegungen hinter dir, du selbst normal
        h, w = H // 2, W // 2                                # Echos sind weich: halbe Größe reicht und ist viel schneller
        out = np.stack([_fx_resize(img[..., c], w, h) for c in range(3)], -1)
        out = (0.55 * out + 0.45 * _fx_luma(out)[..., None]) * 0.36
        S2 = S / 2
        es = list(echo or [])
        ys, xs = np.nonzero(m[::8, ::8] > 0.5)
        cx, cy = (xs.mean() * 4, ys.mean() * 4) if len(xs) else (w / 2.0, h / 2.0)
        n = 6
        pal = None
        if ck == "szene":
            pal = fx_palette(img, m) if pal2 is None else pal2
        for q in range(n, 0, -1):                          # ältestes zuerst, neuere liegen drüber
            e = es[min(q, len(es)) - 1] if es else m
            e = _fx_zoom(_fx_resize(e, w, h), 1 + 0.035 * q, cx, cy)         # wächst nach außen – auch wer stillsteht, bekommt Ringe
            t_ = (q - 1) / float(n - 1)
            c_ = ((pal[0] * (1 - t_) + pal[1] * t_) * (1.05 - 0.3 * t_)) if pal is not None else np.array(FX_ECHO[q - 1], np.float32) if C is None else np.clip(C * (1.05 - 0.1 * q) + 0.12 * (n - q) / n, 0, 1)
            a = 0.92 - 0.1 * q
            soft = _fx_blur(e, S2 * 0.004)
            line = np.clip((soft - _fx_blur(e, S2 * 0.022)) * 2.6, 0, 1)
            out = out * (1 - (soft * a * 0.8)[..., None]) + (soft * a * 0.62 + line * a * 0.55)[..., None] * c_
        out = np.stack([_fx_resize(out[..., c], W, H) for c in range(3)], -1) + grain[..., None] * 0.035
        shade = np.clip((_fx_blur(m, S * 0.02) - m) * 1.2, 0, 1)[..., None]
        out = out * (1 - 0.55 * shade)
        out = out * (1 - M) + np.clip((img - 0.5) * 1.12 + 0.54, 0, 1) * M
    elif mode == "strahlen":                             # Lichtstrahlen schießen aus der Gestalt (Bild 33 unten rechts)
        sat = np.clip(C ** 1.8, 0, 1)
        q = 3
        h, w = H // q, W // q
        ms = _fx_resize(m, w, h)
        ys, xs = np.nonzero(ms > 0.5)
        cx, cy = (xs.mean(), ys.min() + 0.42 * (ys.max() - ys.min())) if len(xs) else (w / 2.0, h / 2.0)
        f1, f2, ph = _fx_field(h, w)
        tw = 0.35 + 0.65 * np.clip(np.sin(ph + k * (0.07 + 0.1 * f2)), 0, 1)
        r = ((f1 < 0.035) * tw * ms * 3.2 + 0.05 * ms).astype(np.float32)             # Funken in der Gestalt …
        for z in (0.02, 0.04, 0.08, 0.16, 0.32, 0.6):                                # … zu Strahlen nach außen gezogen
            r = 0.55 * r + 0.55 * _fx_zoom(r, 1 + z, cx, cy)
        r = _fx_resize(np.clip(r, 0, 3), W, H)
        rays = 1 - np.exp(-2.4 * r)
        bg = (0.35 * img + 0.65 * Y[..., None] * (0.3 + 0.9 * sat)) * 0.3
        halo = _fx_blur(m, S * 0.012)[..., None] * C * 0.7 + _fx_blur(m, S * 0.06)[..., None] * sat * 0.5
        out = 1 - (1 - bg) * (1 - np.clip(rays[..., None] * (0.35 * C + 0.75 * sat) + halo, 0, 1))
        rel = _fx_relief(Y, m, S)[..., None]
        body = 1 - (1 - C) * (0.2 + 0.14 * np.clip(-_fx_blur(rel[..., 0], S * 0.007) - 0.2, 0, 0.8)[..., None])      # Gestalt fast weiß, deckend
        out = out * (1 - M) + body * M
        out += grain[..., None] * 0.045
    else:
        out = img
    return np.clip(out, 0, 1)


FX_SEG_SHORT = 512          # v2.42: Netz bei kurzer Seite 512 statt 384 (Finger/Hände), Kanten auf ~640 px
FX_GUIDE_PX = 640
FX_TH = (0.42, 0.22)        # weiche Schwelle: ab 0,42 sichtbar, ab 0,64 ganz


def fx_mask(rgb, prev=None):
    """Maske eines Bilds: Netz → hochrechnen → an die Bildkanten ziehen (Guided Filter, Farbe statt nur Helligkeit) → weiche Schwelle.
    prev = Maske des Bilds davor (gegen Flackern 25 % mitnehmen)."""
    np = lazy_import("numpy", ["numpy"])
    H, W = rgb.shape[:2]
    p = seg_person(rgb, FX_SEG_SHORT)
    small = min(1.0, FX_GUIDE_PX / float(max(H, W)))
    w, h = max(16, int(W * small)), max(16, int(H * small))
    img = _fx_resize(rgb.astype(np.float32) / 255.0, w, h)
    pp = _fx_resize(p, w, h)
    r = max(2, int(w / 110))
    q = sum(_fx_guided(img[..., c], pp, r, 1e-3) for c in range(3)) / 3.0   # je Farbkanal geführt, dann gemittelt
    q = np.clip((q - FX_TH[0]) / FX_TH[1], 0, 1)
    m = _fx_resize(q, W, H) if (w, h) != (W, H) else q
    if prev is not None:
        m = 0.75 * m + 0.25 * prev
    return m.astype(np.float32)


# v2.48 – Bericht 22.12. 19:57: „der erkennt die immer noch nicht gut genug“ + 3 Bilder aus dem eigenen Clip. DeepLab kennt nur
# grobe Klötze (Schrittweite 16): Finger, Brille, Haare, Kragen weg. Jetzt „Robust Video Matting“ (Lin u. a. 2021, MobileNetV3,
# 15 MB ONNX, GPL-3.0 – die App lädt es selbst): gibt echte Deckkraft je Pixel und merkt sich die Bilder davor (halb so viel Flackern).
# Zwei Maßstäbe, der gröbere hell gezogen, davon das Maximum – einzeln fehlte die dunkle Hose vor heller Wand oder das Shirt vor
# der Wand. Läuft über onnxruntime (kommt mit faster-whisper), ohne PyTorch. Geht das nicht, bleibt DeepLab als Rückfall.
RVM_URL = "https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_mobilenetv3_fp32.onnx"
RVM_MIN = 14000000
RVM_LONG = (338, 506)       # lange Seite, auf der das Netz die Person sucht (danach verfeinert es in voller Größe)
_RVM = []


def rvm_model(say=lambda m, *a: None):
    """onnxruntime-Sitzung oder None (dann DeepLab)."""
    if _RVM:
        return _RVM[0]
    ses = None
    try:
        ort = lazy_import("onnxruntime", ["onnxruntime"])
        os.makedirs(MODELS, exist_ok=True)
        ck = os.path.join(MODELS, "rvm_mobilenetv3_fp32.onnx")
        if not os.path.isfile(ck) or os.path.getsize(ck) < RVM_MIN:
            say("Einmalig: lade die Personen-Erkennung (15 MB) …")
            if os.path.exists(ck):
                os.remove(ck)
            download(RVM_URL, ck)
        ses = ort.InferenceSession(ck, providers=["CPUExecutionProvider"])
    except Exception as e:  # noqa
        logline("Feine Personen-Erkennung geht nicht (%s) – nehme die alte" % str(e)[:160])
        return None                                      # nicht merken: beim nächsten Mal nochmal versuchen
    _RVM.append(ses)
    return ses


class Matte:
    """Personen-Maske Bild für Bild: m = Matte(); m(rgb) → H×W float32 0..1. Merkt sich die Bilder davor."""

    def __init__(self, say=lambda m, *a: None):
        self.ses = rvm_model(say)
        if self.ses is None:
            seg_model(say)
        self.reset()

    def reset(self):
        self.rec, self.prev, self.g, self.th = None, None, None, None

    def _run(self, k, x, ds):
        np = lazy_import("numpy", ["numpy"])
        r = self.rec[k]
        o = self.ses.run(None, {"src": x, "r1i": r[0], "r2i": r[1], "r3i": r[2], "r4i": r[3], "downsample_ratio": np.array([ds], np.float32)})
        self.rec[k] = o[2:]
        return o[1][0, 0]

    def __call__(self, rgb):
        np = lazy_import("numpy", ["numpy"])
        self.cut = False
        if self.ses is None:
            self.prev = fx_mask(rgb, self.prev)
            return self.prev
        H, W = rgb.shape[:2]
        x = rgb.astype(np.float32) / 255.0
        th = _fx_luma(x[::24, ::24])                      # harter Schnitt → Gedächtnis leeren, sonst hängt die alte Gestalt nach
        if self.th is not None and (th.shape != self.th.shape or float(np.abs(th - self.th).mean()) > 0.1):
            self.reset()
        self.cut = self.th is None
        self.th = th
        med = max(0.02, float(np.median(_fx_luma(x[::4, ::4]))))
        g = min(1.0, max(0.45, float(np.log(0.42) / np.log(min(0.9, med)))))    # dunkles Bild → aufhellen, helles bleibt
        self.g = g if self.g is None else 0.9 * self.g + 0.1 * g
        n = 1
        if self.rec is None:                             # erstes Bild: dreimal zeigen, damit das Gedächtnis eingeschwungen ist
            self.rec, n = [[np.zeros((1, 1, 1, 1), np.float32)] * 4 for _ in RVM_LONG], 3
        a = np.ascontiguousarray(x.transpose(2, 0, 1))[None]
        b = a if self.g > 0.98 else a ** np.float32(self.g)
        for _ in range(n):
            m = np.maximum(self._run(0, a, min(1.0, RVM_LONG[0] / float(max(H, W)))), self._run(1, b, min(1.0, RVM_LONG[1] / float(max(H, W)))))
        return np.clip((m - 0.06) / 0.86, 0, 1).astype(np.float32)


FX_SOFT = 0.35   # weicher Übergang: so lange blendet der Effekt rein/raus


def fx_video(src, dst, ranges, say=lambda m, p=None: None, p0=0, p1=100):
    """Effekte aufs fertige Video (vor dem Text). ranges = [(von, bis, modus, farbe, hart)] in Sekunden im Video – v2.42: mehrere
    Stellen mit je eigenem Effekt („Stellen raus, Effekt drauf, wieder weg“). ffmpeg liest Bilder → Maske → Effekt → ffmpeg schreibt (Ton bleibt)."""
    np = lazy_import("numpy", ["numpy"])
    pr = media_probe(src)
    W, H, dur = pr[0], pr[1], pr[2]
    rs = []
    for r in ranges:
        a, b, mode = max(0.0, float(r[0])), min(dur, float(r[1])), r[2]
        if mode in FX_MODES and b - a > 0.04:
            rs.append((a, b, mode, r[3] if len(r) > 3 else None, bool(r[4]) if len(r) > 4 else False))
    if not rs:
        return 0
    matte = Matte(say)
    fps = 30.0
    n_all = int(round(dur * fps))
    rd = subprocess.Popen([FFMPEG, "-v", "error", "-i", src, "-vf", "fps=30", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE)
    tmp = dst + ".fx.mp4"
    wr = subprocess.Popen([FFMPEG, "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "%dx%d" % (W, H), "-r", "30", "-i", "-",
                           "-i", src, "-map", "0:v", "-map", "1:a?", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17",
                           "-pix_fmt", "yuv420p", "-c:a", "copy", "-shortest", tmp], stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    from collections import deque
    pool, todo = ThreadPoolExecutor(max(2, min(4, (os.cpu_count() or 4) - 1))), deque()   # v2.48: Masken der Reihe nach, Effekte nebeneinander
    k, t0, last = 0, time.time(), -1
    fsz = W * H * 3
    pal = None
    hist = deque(maxlen=6 * FX_EGAP)                      # Masken der letzten 0,8 s für den Nachzieher

    def pick(t):                                          # welcher Effekt wie stark an Zeit t
        best = (0.0, None)
        for a, b, mode, col, hard in rs:
            if a <= t < b:
                w = 1.0
            elif hard:
                continue
            else:
                d = a - t if t < a else t - b
                w = max(0.0, 1 - d / FX_SOFT)
            if w > best[0]:
                best = (w, (mode, col))
        return best

    def paint(buf, m, fx, w8, k, es, pal):
        img = np.frombuffer(buf, np.uint8).reshape(H, W, 3).astype(np.float32) / 255.0
        out = fx_frame(img, m, fx[0], np.random.default_rng(7000 + k), k, es, fx[1], pal)
        if w8 < 1:
            out = img * (1 - w8) + out * w8
        return (out * 255 + 0.5).astype(np.uint8).tobytes()

    def flush(n):
        while len(todo) > n:
            x = todo.popleft()
            wr.stdin.write(x if isinstance(x, bytes) else x.result())
    try:
        while True:
            buf = rd.stdout.read(fsz)
            if len(buf) < fsz:
                break
            t = k / fps
            w8, fx = pick(t)
            if fx:
                fr = np.frombuffer(buf, np.uint8).reshape(H, W, 3)
                m = matte(fr)
                if matte.cut:
                    hist.clear()
                    pal = None
                hist.append(m)
                es = [hist[-1 - FX_EGAP * q] for q in range(1, 7) if FX_EGAP * q < len(hist)] if fx[0] == "echo" else None
                if fx[0] == "echo" and (pal is None or k % 3 == 0):
                    np_ = fx_palette(fr[::4, ::4].astype(np.float32) / 255.0, m[::4, ::4])
                    pal = np_ if pal is None else 0.85 * pal + 0.15 * np_
                todo.append(pool.submit(paint, buf, m, fx, w8, k, es, pal))
            else:
                matte.reset()
                hist.clear()
                todo.append(buf)
            flush(6)
            k += 1
            pc = int(100 * k / max(1, n_all)) // 10 * 10        # v2.42: nur alle 10 % melden (Log war voll davon)
            if pc != last:
                last = pc
                say("Effekte: %d %% …" % min(99, pc), p0 + (p1 - p0) * min(1.0, k / max(1, n_all)))
        flush(0)
        wr.stdin.close()
        if wr.wait() != 0:
            raise UserError("Effekt ließ sich nicht schreiben")
    finally:
        pool.shutdown(wait=False, cancel_futures=True)
        try:
            rd.kill()
        except Exception:
            pass
    os.replace(tmp, dst)
    logline("Effekte %s auf %s: %d Bilder in %.1f s" % (", ".join("%s %s–%s" % (r[2], fmt_t(r[0]), fmt_t(r[1])) for r in rs),
                                                         os.path.basename(dst), k, time.time() - t0))
    return k


def fx_preview(frames, mode, col=None):
    """Standbild-Vorschau (JPEG-Bytes) für den Bild-Schritt. frames = Bilder bis zur Stelle (0,13 s Abstand), das letzte wird gezeigt."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image
    import io
    matte, ms = Matte(), []
    for f in frames:
        m = matte(f)
        ms = [m] if matte.cut else ms + [m]
    out = fx_frame(frames[-1].astype(np.float32) / 255.0, m, mode, np.random.default_rng(3), 7, ms[-2::-1], col)
    bio = io.BytesIO()
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(bio, "JPEG", quality=85)
    return bio.getvalue()


def fmt_t(t):
    return "%d:%04.1f" % (int(t) // 60, t - 60 * (int(t) // 60))


def run_mini(job):
    logline("=== MINI-VIDEO === " + json.dumps({k: v for k, v in job.opts.items() if k not in ("captions",)}, ensure_ascii=False)[:600])
    try:
        build_mini(job)
        job.state, job.progress = "done", 100
    except JobCancel:
        job.state, job.error = "cancelled", "Abgebrochen."
    except UserError as e:
        job.state, job.error = "error", str(e)
    except Exception as e:  # noqa
        import traceback
        logline(traceback.format_exc())
        job.state, job.error = "error", "Fehler: %s" % e
    logline("ERGEBNIS: " + (job.error or "Fertig: %s" % ", ".join(f["file"] for f in job.files)))


# v2.18 – Bericht 21:31: „ich weiß gar nicht, wo der die Videos speichert, die nicht benutzt wurden … nach jeder Session
# die etwas älteren wegmachen“. Beim Start (und per Knopf in den Einstellungen): nicht gesendete Videos, die älter als
# KEEP_DAYS sind, gehen in den Papierkorb (wiederherstellbar). Heruntergeladene Clips, die KEIN noch vorhandenes Video
# braucht und die CLIP_KEEP_DAYS nicht benutzt wurden, und alte Vorschau-/Zwischendateien werden gelöscht (lädt bei Bedarf neu).
# Rezepte, Text/Stil-Dateien, Song-Gedächtnis, Statistik und Quellenlisten bleiben (klein, für Lernen/Statistik).
KEEP_DAYS = 3
CLIP_KEEP_DAYS = 14


def to_trash(path):
    """In den Papierkorb (Mac, mit „Zurücklegen“), sonst löschen. Gibt die frei gewordenen Bytes zurück."""
    try:
        n = os.path.getsize(path)
    except OSError:
        return 0
    if sys.platform == "darwin":
        try:
            from Foundation import NSFileManager, NSURL
            ok = NSFileManager.defaultManager().trashItemAtURL_resultingItemURL_error_(NSURL.fileURLWithPath_(path), None, None)
            if (ok[0] if isinstance(ok, tuple) else ok) and not os.path.exists(path):
                return n
        except Exception:
            pass
        try:
            trash = os.path.expanduser("~/.Trash")
            dst = os.path.join(trash, os.path.basename(path))
            if os.path.exists(dst):
                dst = "%s %s%s" % (dst[:-4], time.strftime("%H-%M-%S"), dst[-4:])
            shutil.move(path, dst)
            return n
        except Exception:
            pass
    try:
        os.remove(path)
        return n
    except OSError:
        return 0


def _old(p, days, now):
    try:
        st = os.stat(p)
        return now - max(st.st_mtime, st.st_atime if days > 5 else 0) > days * 86400
    except OSError:
        return False


def cleanup_files(say=None):
    """Räumt auf (siehe KEEP_DAYS). Gibt {videos, clips, tmp, freed} zurück."""
    now, res = time.time(), {"videos": 0, "clips": 0, "tmp": 0, "freed": 0}
    if any(j.state == "running" for j in JOBS.values()):
        return res
    vids = [f for f in (os.listdir(OUT) if os.path.isdir(OUT) else []) if f.endswith(".mp4")]
    for f in vids:
        p = os.path.join(OUT, f)
        if _old(p, KEEP_DAYS, now):
            b = to_trash(p)
            if b:
                res["videos"] += 1
                res["freed"] += b
                drop_base(p, keep_meta=True)
    alive = {f for f in (os.listdir(OUT) if os.path.isdir(OUT) else []) if f.endswith(".mp4")}
    need = set()
    # v2.19: gesendete Videos der letzten Tage bleiben im Verlauf und lassen sich neu rendern → ihre Clips bleiben auch
    for f in alive | {n for t, n in sent_videos() if now - t < KEEP_DAYS * 86400}:
        rec = load_json(recipe_path(rec_name(f)), None) or {}
        for s_ in rec.get("sources") or []:
            if s_.get("path"):
                need.add(os.path.abspath(s_["path"]))
    for f in (os.listdir(TMP) if os.path.isdir(TMP) else []):
        p = os.path.join(TMP, f)
        if not f.endswith((".mp4", ".jpg", ".png", ".wav")) or os.path.abspath(p) in need:
            continue
        if (f.startswith("base_") and f[5:] in alive) or not _old(p, 1, now):
            continue
        try:
            b = os.path.getsize(p)
            os.remove(p)
            res["tmp"] += 1
            res["freed"] += b
        except OSError:
            pass
    for f in (os.listdir(CLIPS) if os.path.isdir(CLIPS) else []):
        p = os.path.join(CLIPS, f)
        if os.path.abspath(p) in need or not os.path.isfile(p) or not _old(p, CLIP_KEEP_DAYS, now):
            continue
        try:
            b = os.path.getsize(p)
            os.remove(p)
            res["clips"] += 1
            res["freed"] += b
        except OSError:
            pass
    if res["videos"] or res["clips"] or res["tmp"]:
        logline("AUFGERÄUMT: %d alte Videos in den Papierkorb, %d Clips, %d Zwischendateien – %.1f GB frei"
                % (res["videos"], res["clips"], res["tmp"], res["freed"] / 1e9))
    return res


def sent_videos(limit=40):
    """v2.19: Gesendete Videos (im iCloud-Ordner), die hier gebaut wurden (es gibt ein Rezept) – neueste zuerst.
    Bericht 10.12.: „da sind die letzten Videos nicht drin“ – gesendete lagen nicht mehr in videos/ und fehlten im Verlauf."""
    d = export_dir()
    if d == OUT or not os.path.isdir(d):
        return []
    out = []
    for f in os.listdir(d):
        p = os.path.join(d, f)
        if f.endswith(".mp4") and os.path.isfile(p) and os.path.isfile(recipe_path(rec_name(f))):
            try:
                out.append((os.path.getmtime(p), f))
            except OSError:
                pass
    return sorted(out, reverse=True)[:limit]


def video_path(name):
    """Wo liegt das Video? Erst videos/, dann der iCloud-Ordner (gesendet). None, wenn nirgends."""
    name = os.path.basename(name or "")
    for d in (OUT, export_dir()):
        p = os.path.join(d, name)
        if name.endswith(".mp4") and os.path.isfile(p):
            return p
    return None


def storage_info():
    def size(d, ext=None):
        n = c = 0
        for f in (os.listdir(d) if os.path.isdir(d) else []):
            p = os.path.join(d, f)
            if os.path.isfile(p) and (not ext or f.endswith(ext)):
                n += os.path.getsize(p)
                c += 1
        return n, c
    v, vc = size(OUT, ".mp4")
    cl, cc = size(CLIPS)
    t, _ = size(TMP)
    ow = sum(os.path.getsize(os.path.join(OWN, e["file"])) for e in own_list() if os.path.isfile(os.path.join(OWN, e["file"])))
    return {"videos": v, "videos_n": vc, "clips": cl, "clips_n": cc, "tmp": t, "own": ow, "own_n": len(own_list()), "keep_days": KEEP_DAYS,
            "clip_days": CLIP_KEEP_DAYS, "folder": HOME}


def drop_base(video, keep_meta=False):
    """Basis-Video (+ Text/Stil-Datei) löschen. keep_meta: die kleine Datei mit Text, Stil und Lo-Fi bleibt –
    v2.6: nach dem Senden kam beim Neu-Rendern sonst kein Text mehr (die Datei war mit weg)."""
    for f in base_paths(video)[:1 if keep_meta else 2]:
        try:
            os.remove(f)
        except OSError:
            pass


def bg_frames(src, W, H, fps=3):
    """Das Video ganz klein (54 px breit, 3 Bilder/s) als Zahlen – für die Kontrast-Messung unter dem Text."""
    np = lazy_import("numpy", ["numpy"])
    aw = 54
    ah = max(8, int(round(aw * H / float(W))))
    try:
        r = subprocess.run([FFMPEG, "-v", "error", "-i", src, "-vf", "fps=%d,scale=%d:%d:flags=area,format=rgb24" % (fps, aw, ah),
                            "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    except Exception:
        return None
    n = aw * ah * 3
    k = len(r.stdout) // n
    if k < 1:
        return None
    a = np.frombuffer(r.stdout[:k * n], dtype=np.uint8).reshape(k, ah, aw, 3).astype(np.float32) / 255.0
    lin = np.where(a <= 0.04045, a / 12.92, ((a + 0.055) / 1.055) ** 2.4)          # sRGB → linear
    return {"L": lin @ np.array([0.2126, 0.7152, 0.0722], dtype=np.float32), "fps": fps, "aw": aw, "ah": ah}


def rel_lum(hexcol):
    def ch(v):
        v /= 255.0
        return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4
    r_, g_, b_ = (int(hexcol[i:i + 2], 16) for i in (1, 3, 5))
    return 0.2126 * ch(r_) + 0.7152 * ch(g_) + 0.0722 * ch(b_)


def legibility_boost(bg, png, box, a, b, color, look, W, H):
    """Wie schlecht ist die Zeile auf genau diesem Hintergrund lesbar? 0 = gut, 1 = kaum.
    Gemessen wird der Kontrast (WCAG-Verhältnis) zwischen Schriftfarbe und dem Bild direkt unter und neben
    den Buchstaben, über die ganze Zeit der Zeile, plus wie unruhig das Bild dort ist (Muster frisst Schrift)."""
    if not bg:
        return 0.0
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageFilter
    aw, ah, L = bg["aw"], bg["ah"], bg["L"]
    i0, i1 = int(a * bg["fps"]), int(math.ceil(b * bg["fps"]))
    fr = L[max(0, min(i0, len(L) - 1)):max(1, min(i1, len(L)))]
    if not len(fr):
        return 0.0
    try:
        al = Image.open(png).getchannel("A")
    except Exception:
        return 0.0
    if al.size != (W, H):                               # v2.26: Profile speichern nur den Kasten
        full = Image.new("L", (W, H), 0)
        full.paste(al, (int(box[0]), int(box[1])))
        al = full
    cov = al.resize((aw, ah), Image.BOX)
    ring = np.asarray(cov.filter(ImageFilter.MaxFilter(3)), dtype=np.float32) / 255.0   # Buchstaben + direkter Rand
    if ring.sum() < 0.5:
        return 0.0
    wgt = ring / ring.sum()
    if look == "neon":                                  # sichtbar ist vor allem der fast weiße Kern
        color = "#%02x%02x%02x" % tuple(int(int(color[i:i + 2], 16) * 0.22 + 255 * 0.78) for i in (1, 3, 5))
    tl = rel_lum(color)
    hi, lo = np.maximum(fr, tl), np.minimum(fr, tl)
    cr = (hi + 0.05) / (lo + 0.05)
    bad = float((np.clip((4.5 - cr) / 3.0, 0, 1) * wgt).sum(axis=(1, 2)).mean())   # Anteil mit Kontrast < 4,5:1
    m = (fr * wgt).sum(axis=(1, 2))
    busy = float(np.sqrt((((fr - m[:, None, None]) ** 2) * wgt).sum(axis=(1, 2))).mean())   # Unruhe (Std. der Helligkeit)
    thin = 1.35 if look in ("outline", "spaced") else 1.0                                  # dünne Striche brauchen mehr
    return float(max(0.0, min(1.0, (1.25 * bad + 1.6 * max(0.0, busy - 0.1)) * thin - 0.12)))


def flicker_offs(a, b, rnd):
    """Neon-Flackern: beim Einschalten zweimal kurz aus (wie eine anspringende Röhre), danach ab und zu ein
    Aussetzer von 1–2 Bildern. Höchstens 3 Aussetzer pro Sekunde – Grenze für Lichtempfindliche (WCAG 2.3.1)."""
    offs = []
    f = 1 / 30.0
    if b - a >= 1.2:                                   # Zünden: kurzes Doppel-Zucken, nach ≤ 0,25 s ist sie an
        t = a + 2 * f
        offs.append((t, t + 2 * f))
        t = offs[-1][1] + 2 * f
        offs.append((t, t + rnd.choice((2, 3)) * f))
    elif b - a >= 0.5:                                 # kurze Rap-Zeile: nur ein Zucken, sonst fehlt zu viel
        t = a + 2 * f
        offs.append((t, t + 2 * f))
    t = a + 1.0 + rnd.uniform(0.0, 0.6)
    while t < b - 0.3:
        if rnd.random() < 0.65:
            offs.append((t, t + rnd.choice((1, 2)) / 30.0))
            if rnd.random() < 0.3:                     # Doppel-Zucker
                t2 = offs[-1][1] + 2 / 30.0
                offs.append((t2, t2 + 1 / 30.0))
        t += rnd.uniform(0.9, 2.0)
    out = []
    for o in offs:
        if sum(1 for x in out if o[0] - x[0] < 1.0) < 3:
            out.append(o)
    return out


CAP_MIN_DUR = 5 / 6.0      # v2.28 Untertitel-Regeln (Netflix Timed Text Style Guide): jede Einblendung mind. 5/6 s …
CAP_GAP = 2 / 30.0         # … und 2 Bilder Pause zwischen zwei Zeilen, sonst „klebt“ der Wechsel


def caps_norm(caps):
    """Gleiche Regeln für alle Stile: Reihenfolge, Mindestdauer (wenn Platz bis zur nächsten Zeile), 2 Bilder Abstand."""
    caps = sorted(caps, key=lambda c: c[1])
    out = []
    for i, c in enumerate(caps):
        t, s_, e = c[0], c[1], c[2]
        nx = caps[i + 1][1] if i + 1 < len(caps) else None
        if e - s_ < CAP_MIN_DUR:
            e = s_ + CAP_MIN_DUR if nx is None else max(e, min(s_ + CAP_MIN_DUR, nx - CAP_GAP))
        if nx is not None and e > nx - CAP_GAP:
            e = max(s_ + 0.2, nx - CAP_GAP)
        out.append((t, s_, e) + tuple(c[3:]))
    return out


# v2.38 – Nachricht 17.12. + 2 Beispielbilder (TikTok, „xoxo404 – schülerVZ“): „ein Modus, der den Text so groß hinschreibt, oben anfängt
# und die Seite langsam vollschreibt – pam, pam, pam – und sich dadurch die Abstände verschieben. Nicht mit Swoosh, die Worte kommen einfach
# rein.“ + „gerne variieren: ein bisschen größer, ein bisschen kleiner – den Bildschirm gut füllen“.
# Aufbau: mehrere Textzeilen bilden eine SEITE (bis sie voll ist oder ≥ 2,5 s Pause). Jedes Wort erscheint hart zu seiner Zeit. Gesetzt wird
# jede Stufe NEU: fertige Zeilen im Blocksatz über die volle Breite, die gerade wachsende Zeile linksbündig – wird sie voll, springt sie in den
# Blocksatz (das „Verschieben“ aus dem Beispiel). Größe je Seite aus FILL_SIZES (Anteil der Bildbreite bei 9:16), gewählt nach Füllgrad
# (~90 %), nie dieselbe wie die Seite davor. Schrift + Effekt wie „Blocksatz“ (Arimo, leicht weich), die Lieblings-Schrift.
FILL_SIZES = (0.28, 0.22, 0.18, 0.15, 0.125)
FILL_BIG = (0.62, 0.55, 0.48, 0.42, 0.36, 0.31)   # v2.40: ab und zu eine kurze Zeile riesig (3–4 Wörter füllen das Bild)
FILL_BIG_P = 0.4
FILL_FONT = "arimosub"
FILL_GAP = 2.5


def fill_geo(W, H, style):
    x0, x1, top, bot = text_frame(W, H)                 # v2.46: seitlich Abstand, oben/unten knapp
    try:
        yoff = max(-0.1, min(0.1, float(style.get("yoff") or 0)))
    except (TypeError, ValueError):
        yoff = 0.0
    top, bot = top + yoff * H, bot + yoff * H
    try:
        k = max(0.6, min(1.5, float(style.get("size") or 1)))
    except (TypeError, ValueError):
        k = 1.0
    col = (x1 - x0) / (0.93 * W)                         # Schrift mit der schmaleren Spalte mitskalieren (Wörter je Zeile wie bisher)
    return {"x0": x0, "x1": x1, "top": max(0, top), "bot": min(H, bot), "ref": min(W, H * 0.75) * k * col}


def fill_lines(words, f, width):
    sp = f.getlength(" ")
    lines, cur, cw = [], [], 0.0
    for w in words:
        wd = f.getlength(w)
        need = wd if not cur else cw + sp + wd
        if cur and need > width:
            lines.append(cur)
            cur, cw = [w], wd
        else:
            cur.append(w)
            cw = need
    if cur:
        lines.append(cur)
    return lines


def fill_metrics(S):
    f = font_load(FILL_FONT, S)
    bb = f.getbbox("H")
    return f, bb[3] - bb[1], S * 1.1                   # Versalhöhe, Zeilenabstand (eng wie im Beispiel)


def fill_pages(caps, W, H, style, seed=0):
    """caps → Seiten [{S, words: [(wort, zeit)], a, b}]."""
    g = fill_geo(W, H, style)
    width = g["x1"] - g["x0"]
    items = []
    for c in caps:
        t, s, e = c[0], c[1], c[2]
        ws = c[3] if len(c) > 3 else None
        words = t.replace("/", " ").split()
        if not words:
            continue
        if ws and len(ws) == len(words):
            times = [max(s, float(x)) for x in ws]
        else:
            times = [s + (e - s) * 0.8 * j / len(words) for j in range(len(words))]
        items.append([words, times, s, e])
    rnd = random.Random(seed or 7)
    pages, i, prev = [], 0, None
    while i < len(items):
        big = fill_big(items[i], g, width) if prev != "big" and rnd.random() < FILL_BIG_P else None
        if big:
            pw = list(zip(items[i][0], items[i][1]))
            pages.append({"S": big, "words": pw, "a": pw[0][1], "end": items[i][3], "big": True})
            prev, i = "big", i + 1
            continue
        cands = []
        for sf in FILL_SIZES:
            S = sf * g["ref"]
            f, capH, lh = fill_metrics(S)
            maxl = max(1, int((g["bot"] - g["top"] - capH) // lh) + 1)
            k, words = i, []
            while k < len(items):
                if k > i and items[k][2] - items[k - 1][3] > FILL_GAP:
                    break
                if any(f.getlength(w) > width for w in items[k][0]):
                    break
                trial = words + items[k][0]
                if len(fill_lines(trial, f, width)) > maxl:
                    break
                words, k = trial, k + 1
            if k == i:
                continue
            lns = fill_lines(words, f, width)
            nl = len(lns)
            wpl = len(words) / float(nl)                  # wie im Beispiel: 2–3 Wörter je Zeile, groß
            # v2.46: Blocksatz-Lücken wie ein Grafiker klein halten (schmalerer Satzspiegel → sonst „frag      ich“)
            gaps = [(width - sum(f.getlength(w) for w in ln)) / (len(ln) - 1) for ln in lns[:-1] if len(ln) >= 2]
            gpen = sum(max(0.0, g / S - 1.1) for g in gaps) / max(1, len(gaps)) + (0.4 if any(len(ln) == 1 for ln in lns[:-1]) else 0)
            score = -2.5 * abs(nl / float(maxl) - 0.92) - 0.3 * max(0.0, wpl - 3.0) + 0.05 * min(k - i, 2) \
                + rnd.uniform(0, 0.2) - (0.3 if sf == prev else 0) - 0.5 * gpen
            cands.append((score, sf, k))
        if not cands:                                    # eine Zeile allein ist zu lang → bei kleinster Größe teilen
            sf = FILL_SIZES[-1]
            S = sf * g["ref"]
            f, capH, lh = fill_metrics(S)
            maxl = max(1, int((g["bot"] - g["top"] - capH) // lh) + 1)
            ws_, ts_ = items[i][0], items[i][1]
            n = 1
            while n < len(ws_) and len(fill_lines(ws_[:n + 1], f, width)) <= maxl:
                n += 1
            if n < len(ws_):
                items.insert(i + 1, [ws_[n:], ts_[n:], ts_[n], items[i][3]])
                items[i] = [ws_[:n], ts_[:n], items[i][2], ts_[n] - 0.02]
            cands = [(0, sf, i + 1)]
        _, sf, k = max(cands)
        pw = [(w, t) for it in items[i:k] for w, t in zip(it[0], it[1])]
        pages.append({"S": sf * g["ref"], "words": pw, "a": pw[0][1], "end": items[k - 1][3]})
        prev, i = sf, k
    for j, p in enumerate(pages):                       # stehen lassen bis zur nächsten Seite (höchstens 0,8 s nach dem Gesang)
        nxt = pages[j + 1]["a"] if j + 1 < len(pages) else 1e9
        p["b"] = max(p["a"] + 0.2, min(nxt - 0.02, p["end"] + 0.8))
        p["y"] = fill_top(p, g, width)
    return pages


def fill_big(item, g, width):
    """Kurze Zeile (≤ 4 Wörter, ≥ 0,6 s) riesig: größte Größe, bei der jedes Wort passt und die Zeilen ins Bild gehen."""
    words = item[0]
    if len(words) > 5 or item[3] - item[2] < 0.6:
        return None
    for sf in FILL_BIG:
        S = sf * g["ref"]
        f, capH, lh = fill_metrics(S)
        maxl = max(1, int((g["bot"] - g["top"] - capH) // lh) + 1)
        if any(f.getlength(w) > width for w in words):
            continue
        lns = fill_lines(words, f, width)
        gaps = [(width - sum(f.getlength(w) for w in ln)) / (len(ln) - 1) for ln in lns[:-1] if len(ln) >= 2]
        if gaps and max(gaps) > 1.3 * S:                 # v2.46: kein „girl,      I“ – lieber eine Stufe kleiner
            continue
        if len(lns) <= min(maxl, 4):
            return S
    return None


def fill_top(p, g, width):
    """v2.40 (Bericht 17.12.: „leicht nach oben versetzt“): die FERTIGE Seite steht senkrecht mittig in der Fläche –
    vorher klebte sie oben. Aus der fertigen Seite gerechnet, damit beim Wachsen nichts springt."""
    f, capH, lh = fill_metrics(p["S"])
    nl = len(fill_lines([w for w, _ in p["words"]], f, width))
    h = capH + (nl - 1) * lh
    return g["top"] + max(0.0, (g["bot"] - g["top"] - h) / 2.0)


def fill_image(words, S, W, H, style, color, boost=0.0, rnd=None, top=None):
    """Eine Stufe: die ersten Wörter der Seite, neu gesetzt. Vollbild-RGBA."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageDraw
    g = fill_geo(W, H, style)
    f, capH, lh = fill_metrics(S)
    width = g["x1"] - g["x0"]
    lines = fill_lines(words, f, width)
    im = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(im)
    sp = f.getlength(" ")
    for li, ln in enumerate(lines):
        y = (g["top"] if top is None else top) + capH + li * lh
        wl = [f.getlength(w) for w in ln]
        last = li == len(lines) - 1
        gap = sp if last or len(ln) < 2 else (width - sum(wl)) / (len(ln) - 1)
        x = g["x0"]
        for w, wd in zip(ln, wl):
            d.text((x, y), w, font=f, fill=255, anchor="ls")
            x += wd + gap
    m = np.asarray(im, dtype=np.float32) / 255.0
    rgba = cap_fx({0: m}, "soft", S * 0.55, color, boost, rnd or random.Random(1))
    return Image.fromarray((np.clip(rgba, 0, 1) * 255).astype(np.uint8), "RGBA")


def fill_steps(page):
    """Zeitpunkte, an denen sich die Seite ändert: [(zeit, anzahl_wörter)] (gleichzeitige Wörter = eine Stufe)."""
    out = []
    for n, (_, t) in enumerate(page["words"], start=1):
        if out and t - out[-1][0] < 1 / 30.0:
            out[-1] = (out[-1][0], n)
        else:
            out.append((t, n))
    return out


def burn_fill(src, dst, caps, style, W, H, seed=0):
    pages = fill_pages(caps, W, H, style, seed)
    work = os.path.join(TMP, "fill_%s" % uuid.uuid4().hex[:6])
    os.makedirs(work, exist_ok=True)
    mode = style.get("contrast") if style.get("contrast") in ("auto", "stark", "aus") else "auto"
    col0 = caption_colors(1, style, random.Random(seed))[0][0]
    bg = bg_frames(src, W, H) if mode == "auto" or col0 == "auto" else None
    inputs, fc, cur, boosted = ["-i", src], [], "[0:v]", []
    try:
        for k, p in enumerate(pages, start=1):
            allw = [w for w, _ in p["words"]]
            rs = random.Random(seed * 100 + k)
            full = os.path.join(work, "p%03d.png" % k)
            if col0 == "auto":                               # Weiß oder Schwarz – was auf dieser Seite besser lesbar ist
                score = {}
                for c2 in CAP_AUTO:
                    fill_image(allw, p["S"], W, H, style, c2, 0.0, rs, p["y"]).save(full)
                    score[c2] = legibility_boost(bg, full, (0, 0, W, H), p["a"], p["b"], c2, "soft", W, H)
                col = min(CAP_AUTO, key=lambda c2: score[c2])
            else:
                col = CAP_FLASH_BASE if col0 == "flash" else col0
            fill_image(allw, p["S"], W, H, style, col, 0.0, rs, p["y"]).save(full)
            bst = 0.9 if mode == "stark" else 0.0 if mode == "aus" else legibility_boost(bg, full, (0, 0, W, H), p["a"], p["b"], col, "soft", W, H)
            if bst > 0.05:
                boosted.append(bst)
            steps = fill_steps(p)
            lst = os.path.join(work, "p%03d.txt" % k)
            rows = ["ffconcat version 1.0"]
            last = None
            for j, (t0, n) in enumerate(steps):
                f_ = os.path.join(work, "p%03d_%03d.png" % (k, j))
                fill_image(allw[:n], p["S"], W, H, style, col, bst, rs, p["y"]).save(f_, compress_level=1)
                d_ = (steps[j + 1][0] - t0) if j + 1 < len(steps) else (p["b"] - t0 + 0.1)
                rows += ["file '%s'" % f_.replace("'", "'\\''"), "duration %.4f" % max(0.02, d_)]
                last = f_
            rows.append("file '%s'" % last.replace("'", "'\\''"))
            open(lst, "w").write("\n".join(rows) + "\n")
            inputs += ["-f", "concat", "-safe", "0", "-i", lst]
            fc.append("[%d:v]format=yuva420p,fps=30,setpts=PTS+%.3f/TB[h%d]" % (k, p["a"], k))
            fc.append("%s[h%d]overlay=x=0:y=0:eof_action=pass:enable='between(t,%.3f,%.3f)'[o%d]" % (cur, k, p["a"], p["b"], k))
            cur = "[o%d]" % k
        if not pages:
            shutil.copyfile(src, dst)
        else:
            run_ff(inputs + ["-filter_complex", ";".join(fc), "-map", cur, "-map", "0:a?", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                             "-movflags", "+faststart", dst])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return {"lines": len(caps), "pages": len(pages), "boosted": len(boosted), "max": max(boosted) if boosted else 0.0}


def fill_preview(text, style, W, H, dur, ws=None):
    """Vorschau: eine Zeile als Seite, die sich Wort für Wort füllt."""
    words = text.replace("/", " ").split()
    if not words:
        return []
    pages = fill_pages([(text, 0.0, float(dur), ws)], W, H, style)
    col = caption_colors(1, style, random.Random(0))[0][0]
    col = CAP_AUTO[0] if col in ("auto", "flash") else col
    out, t_base = [], pages[0]["a"] if pages else 0.0
    for p in pages[:1]:
        allw = [w for w, _ in p["words"]]
        for t0, n in fill_steps(p):
            out.append((t0 - t_base, fill_image(allw[:n], p["S"], W, H, style, col, 0.9 if style.get("contrast") == "stark" else 0.0, None, p["y"])))
    return out


# ---------------------------------------------------------------- Collage (v2.44)
# Nachricht 19.12. + 6 TikTok-Bilder („souly archive“): dunkelrote, weiche, halb durchsichtige Schrift, die Wörter VERSTREUT übers Bild –
# schmal und hoch gestreckt („sie sagt“, „flüssig“ senkrecht gezogen), einzelne riesig in Versalien („YAYA“, „JAJA“), gedehnte Wörter breit
# („waaaater.“), ab und zu eines senkrecht („wuuuh“). Mehrere Zeilen stehen zusammen auf einer Seite. „Jedes zweite bis dritte Wort ist
# animiert, aber jedes Mal anders – mal von der Seite, mal einzelne Buchstaben“ → STREU_ANIMS, nie zweimal dieselbe hintereinander.
# Eigener Weg wie Vollschreiben: Vollbild-PNG je Stufe (Wort kommt / Bild einer Animation), ffconcat je Seite.
STREU_RED = "#7e0a10"
STREU_ANIMS = ("slide", "drop", "letters", "pop", "stretch", "focus", "smear")
STREU_GAP = 1.6          # so lange Pause → neue Seite
STREU_WORDS = (6, 5)     # höchstens so viele Wörter je Seite (hoch, quer)


def streu_color(style):
    m = style.get("color") or "auto"
    if m in CAP_SOLID:
        return CAP_SOLID[m]
    if m == "eigen" and re.match(r"^#[0-9a-fA-F]{6}$", str(style.get("custom") or "")):
        return style["custom"]
    if m in CAP_PALETTES:
        return CAP_PALETTES[m][0]
    return STREU_RED


def _streu_long(w):
    """gedehntes Wort wie „waaaater“ / „wuuuh“ (gleicher Buchstabe ≥ 3× hintereinander)."""
    return re.search(r"([a-zäöüß])\1\1", w.lower()) is not None


def _streu_chant(w):
    """Silben-Wiederholung wie „jaja“, „yaya“, „nanana“ → riesig in Versalien."""
    return re.match(r"^(\w{1,3})\1+[.!?]?$", w.lower()) is not None


def streu_layout(items, W, H, style, rnd):
    """Eine Seite: Zeilen → Stücke (1–3 Wörter) mit Art, Größe und Platz. items = [(wörter, zeiten)]."""
    g = fill_geo(W, H, style)
    x0, x1, top, bot = g["x0"], g["x1"], g["top"], g["bot"]
    ref = g["ref"] / min(W, H * 0.75) * min(W, H * 1.3)  # quer größer (Beispiel 16:9: Wörter ¼–⅓ der Bildhöhe)
    up = bool(style.get("upper"))
    chunks = []
    for words, times in items:
        i, n = 0, len(words)
        whole = n <= 5 and len(" ".join(words)) <= 22 and rnd.random() < 0.25
        solo = [_streu_long(x) or _streu_chant(x) for x in words]
        if any(solo):
            whole = False
        while i < n:
            k = n - i if whole else min(n - i, rnd.choices((1, 2, 3), (0.45, 0.4, 0.15))[0])
            if solo[i]:
                k = 1                                    # gedehnte/wiederholte Wörter stehen allein
            elif any(solo[i:i + k]):
                k = solo[i:i + k].index(True)
            chunks.append({"w": words[i:i + k], "t": times[i:i + k]})
            i += k
    big_done = False
    has_chant = any(len(c["w"]) == 1 and _streu_chant(c["w"][0]) and len(c["w"][0]) <= 7 for c in chunks)
    for c in chunks:
        one = len(c["w"]) == 1
        w = c["w"][0]
        r = rnd.random()
        if one and _streu_chant(w) and len(w) <= 7 and not big_done:
            kind, big_done = "big", True                 # höchstens EIN Riesenwort je Seite
        elif one and _streu_long(w) and len(w) >= 5:
            kind = "vert" if rnd.random() < 0.35 and len(w) <= 9 else "wide"
        elif one and 2 <= len(w) <= 6 and not big_done and not has_chant and r < 0.22:
            kind, big_done = "big", True
        elif one and 3 <= len(w) <= 8 and r < 0.4:
            kind = "vert" if rnd.random() < 0.3 else "norm"
        else:
            kind = "norm"
        c["kind"] = kind
        c["font"] = "archivow" if kind == "wide" else "archivon"
        c["sx"] = 1.0
        # Größen nach den Beispielen (Anteil der kurzen Bildseite): normale Stücke 12–21 % hoch, riesige bis 60 %
        if kind == "big":
            c["sy"], c["cap"], c["up"] = rnd.uniform(2.3, 3.0), rnd.uniform(0.45, 0.6) * ref, True
        elif kind == "wide":
            c["sy"], c["cap"], c["up"] = rnd.uniform(0.75, 0.95), rnd.uniform(0.08, 0.11) * ref, up
        elif kind == "vert":
            c["sy"], c["cap"], c["up"] = rnd.uniform(1.4, 1.9), rnd.uniform(0.11, 0.15) * ref, up
        else:
            c["sy"], c["cap"], c["up"] = rnd.uniform(1.6, 2.5), rnd.uniform(0.12, 0.21) * ref, up
        if c["up"]:
            c["w"] = [x.upper() for x in c["w"]]
    placed, n = [], len(chunks)
    for k, c in enumerate(chunks):
        best = None
        for shrink in range(4):                          # passt es nirgends ohne Überlappen → kleiner und nochmal
            for _ in range(8):                           # Größe so lange verkleinern, bis das Stück in die Fläche passt
                f = font_load(c["font"], 100)
                hb = f.getbbox("H")
                c["S"] = max(10.0, c["cap"] / max(1.0, hb[3] - hb[1]) * 100 / c["sy"])
                streu_measure(c)
                ik = c["ink"]
                if ik[2] - ik[0] <= (x1 - x0) * 0.98 and ik[3] - ik[1] <= (bot - top) * 0.96:
                    break
                c["cap"] *= 0.82
            ik = c["ink"]
            bw, bh = ik[2] - ik[0], ik[3] - ik[1]
            gm = min(W, H) * 0.015                       # Luft zwischen den Wörtern
            yt = top + (bot - top) * (k + 0.5) / max(1, n)
            xt = x0 + (x1 - x0) * (0.3 if k % 2 == 0 else 0.7)
            prev = placed[-1] if placed else None
            best = None
            for _ in range(160):
                x = rnd.uniform(x0, max(x0, x1 - bw))
                y = rnd.uniform(top, max(top, bot - bh))
                ovr = 0.0                                 # Anteil am kleineren der beiden – ein kleines Wort unter einem großen zählt voll
                for (px, py, pw, ph) in placed:
                    ix = max(0.0, min(x + bw + gm, px + pw) - max(x - gm, px))
                    iy = max(0.0, min(y + bh + gm, py + ph) - max(y - gm, py))
                    ovr += ix * iy / max(1.0, min(bw * bh, pw * ph))
                sc = -30.0 * ovr - 1.1 * abs(y + bh / 2 - yt) / (bot - top) \
                    - 0.5 * abs(x + bw / 2 - xt) / (x1 - x0) + rnd.uniform(0, 0.25)
                if prev:                                  # Lesereihenfolge: nicht über und nicht links neben das vorige Stück
                    above = y + bh < prev[1] + prev[3] * 0.35
                    rowov = min(y + bh, prev[1] + prev[3]) - max(y, prev[1]) > 0.3 * min(bh, prev[3])
                    if above or (rowov and x + bw / 2 < prev[0] + prev[2] / 2):
                        sc -= 1.5
                if best is None or sc > best[0]:
                    best = (sc, x, y, ovr)
            if best[3] < 0.03:
                break
            c["cap"] *= 0.8
        ik = c["ink"]
        c["x"], c["y"] = best[1] - ik[0], best[2] - ik[1]
        placed.append((best[1], best[2], ik[2] - ik[0], ik[3] - ik[1]))
    # Animationen: jedes 2.–3. Wort, nie dieselbe zweimal hintereinander
    wait, prev = rnd.choice((0, 1)), None
    for c in chunks:
        c["an"] = []
        for _ in c["w"]:
            if wait <= 0:
                a = rnd.choice([x for x in STREU_ANIMS if x != prev])
                prev, wait = a, rnd.choice((1, 1, 2))
                c["an"].append((a, rnd.choice((-1, 1)), rnd.uniform(0.22, 0.32)))
            else:
                wait -= 1
                c["an"].append(None)
    return chunks


def streu_measure(c):
    """Maße eines Stücks: Wort-Abstände, Polster, Kasten (nach Streckung/Drehung)."""
    f = font_load(c["font"], c["S"])
    asc, desc = f.getmetrics()
    c["pad"] = pad = c["S"] * 0.3
    c["xs"] = [f.getlength(" ".join(c["w"][:j]) + (" " if j else "")) for j in range(len(c["w"]))]
    tw = f.getlength(" ".join(c["w"]))
    ew, eh = (tw + 2 * pad) * c["sx"], (asc + desc + 2 * pad) * c["sy"]
    c["ew"], c["eh"] = ew, eh
    c["box"] = (eh, ew) if c["kind"] == "vert" else (ew, eh)
    b = f.getbbox(" ".join(c["w"]), anchor="ls")          # echte Tinte – der Schriftkasten ist mit Polster viel größer
    ix0, iy0, ix1, iy1 = (pad + b[0]) * c["sx"], (pad + asc + b[1]) * c["sy"], (pad + b[2]) * c["sx"], (pad + asc + b[3]) * c["sy"]
    c["ink"] = (iy0, ew - ix1, iy1, ew - ix0) if c["kind"] == "vert" else (ix0, iy0, ix1, iy1)


_STREU_PIECE = {}


def streu_piece(c, j, nl=None):
    """Maske (float, 0–1) eines Wortes im Stück, gestreckt und gedreht; nl = nur die ersten Buchstaben."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageDraw
    w = c["w"][j] if nl is None else c["w"][j][:nl]
    key = (c["font"], round(c["S"], 1), round(c["sx"], 3), round(c["sy"], 3), c["kind"], w, c["w"][j])
    m = _STREU_PIECE.get(key)
    if m is not None:
        return m
    f = font_load(c["font"], c["S"])
    asc, desc = f.getmetrics()
    pad = c["pad"]
    full = f.getlength(c["w"][j])
    im = Image.new("L", (max(1, int(full + 2 * pad)), max(1, int(asc + desc + 2 * pad))), 0)
    if w:
        ImageDraw.Draw(im).text((pad, pad + asc), w, font=f, fill=255, anchor="ls")
    im = im.resize((max(1, int(im.width * c["sx"])), max(1, int(im.height * c["sy"]))), Image.BICUBIC)
    if c["kind"] == "vert":
        im = im.rotate(90, expand=True)
    m = np.asarray(im, dtype=np.float32) / 255.0
    if len(_STREU_PIECE) > 3000:
        _STREU_PIECE.clear()
    _STREU_PIECE[key] = m
    return m


def streu_frame(chunks, t, W, H, color, boost=0.0, hk=0.45):
    """Vollbild-RGBA der Seite zur Zeit t (Seiten-Zeit = Song-Zeit)."""
    np = lazy_import("numpy", ["numpy"])
    from PIL import Image, ImageFilter
    M = np.zeros((H, W), np.float32)
    for c in chunks:
        for j, ta in enumerate(c["t"]):
            if t < ta - 1e-4:
                continue
            an = c["an"][j]
            p = 1.0
            if an:
                p = max(0.0, min(1.0, (t - ta) / an[2]))
            e = 1 - (1 - p) ** 3
            kind = an[0] if an and p < 1 else None
            nl = None
            if kind == "letters":
                nl = max(1, int(np.ceil(len(c["w"][j]) * p)))
            piece = streu_piece(c, j, nl)
            ph, pw = piece.shape
            lx = c["xs"][j] * c["sx"]
            if c["kind"] == "vert":
                px, py = c["x"], c["y"] + c["ew"] - lx - ph
            else:
                px, py = c["x"] + lx, c["y"]
            alpha, dx, dy, kx, ky, ax, ay, blur = 1.0, 0.0, 0.0, 1.0, 1.0, 0.5, 0.5, 0.0
            if kind == "slide":
                dx, alpha = (1 - e) * an[1] * 0.4 * W, min(1.0, p * 2)
            elif kind == "drop":
                dy, alpha = -(1 - e) * 0.16 * H * an[1], min(1.0, p * 2)
            elif kind == "pop":
                kx = ky = 1 + 0.8 * (1 - e)
                alpha = min(1.0, p * 1.6)
            elif kind == "stretch":
                ky, ay = 0.12 + 0.88 * e, 1.0
                if c["kind"] == "vert":
                    kx, ky, ax, ay = ky, 1.0, 0.0, 0.5
            elif kind == "focus":
                blur, alpha = (1 - e) * c["S"] * 0.22, 0.25 + 0.75 * e
            elif kind == "smear":
                kx, ax, alpha = 1 + 2.2 * (1 - e), (0.0 if an[1] > 0 else 1.0), 0.4 + 0.6 * e
            if kx != 1.0 or ky != 1.0 or blur > 0.3:
                im = Image.fromarray((piece * 255).astype(np.uint8), "L")
                if kx != 1.0 or ky != 1.0:
                    nw, nh = max(1, int(pw * kx)), max(1, int(ph * ky))
                    im = im.resize((nw, nh), Image.BILINEAR)
                    px -= (nw - pw) * ax
                    py -= (nh - ph) * ay
                if blur > 0.3:
                    im = im.filter(ImageFilter.GaussianBlur(blur))
                piece_ = np.asarray(im, dtype=np.float32) / 255.0
            else:
                piece_ = piece
            X, Y = int(round(px + dx)), int(round(py + dy))
            h_, w_ = piece_.shape
            a0, b0 = max(0, -Y), max(0, -X)
            a1, b1 = min(h_, H - Y), min(w_, W - X)
            if a1 <= a0 or b1 <= b0:
                continue
            reg = M[Y + a0:Y + a1, X + b0:X + b1]
            np.maximum(reg, piece_[a0:a1, b0:b1] * alpha, out=reg)
    im = Image.fromarray((M * 255).astype(np.uint8), "L")
    r = max(1.2, min(W, H) * 0.0045)                     # weich wie im Beispiel (abgefilmt, unscharf)
    core = np.asarray(im.filter(ImageFilter.GaussianBlur(r)), dtype=np.float32) / 255.0
    halo = np.asarray(im.filter(ImageFilter.GaussianBlur(min(W, H) * 0.014)), dtype=np.float32) / 255.0
    rgb = np.array([int(color[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255.0
    out = np.zeros((H, W, 4), np.float32)
    a_core = np.clip(core * 0.8, 0, 1)                   # halb durchsichtig – das Bild schimmert durch
    a_halo = np.clip(halo * (0.4 + 0.5 * boost), 0, 1)
    a = a_core + a_halo * (1 - a_core)
    dark = rgb * hk                                      # Schein dunkler als die Schrift (rotes Glühen im Wasser)
    out[..., :3] = (rgb * a_core[..., None] + dark * (a_halo * (1 - a_core))[..., None]) / np.maximum(a, 1e-4)[..., None]
    out[..., 3] = a
    return Image.fromarray((np.clip(out, 0, 1) * 255).astype(np.uint8), "RGBA")


def streu_bg_lum(bg, p, W, H):
    """Mittlere Helligkeit (linear) des Videos unter den Wörtern einer Seite, während sie steht."""
    L, fps, aw, ah = bg["L"], bg["fps"], bg["aw"], bg["ah"]
    i0 = max(0, min(len(L) - 1, int(p["a"] * fps)))
    i1 = max(i0 + 1, min(len(L), int(p["b"] * fps) + 1))
    vals = []
    for c in p["chunks"]:
        ik = c["ink"]
        x0 = max(0, int((c["x"] + ik[0]) / W * aw))
        x1 = min(aw, max(x0 + 1, int((c["x"] + ik[2]) / W * aw) + 1))
        y0 = max(0, int((c["y"] + ik[1]) / H * ah))
        y1 = min(ah, max(y0 + 1, int((c["y"] + ik[3]) / H * ah) + 1))
        reg = L[i0:i1, y0:y1, x0:x1]
        if reg.size:
            vals.append(float(reg.mean()))
    return sum(vals) / len(vals) if vals else None


def streu_pages(caps, W, H, style, seed=0):
    items = []
    for c in caps:
        t, s, e = c[0], c[1], c[2]
        ws = c[3] if len(c) > 3 else None
        words = t.replace("/", " ").split()
        if not words:
            continue
        if ws and len(ws) == len(words):
            times = [max(s, float(x)) for x in ws]
        else:
            times = [s + (e - s) * 0.8 * j / len(words) for j in range(len(words))]
        items.append((words, times, s, e))
    pages, cur = [], []
    for it in items:
        nw = sum(len(x[0]) for x in cur)
        if cur and (it[2] - cur[-1][3] > STREU_GAP or nw + len(it[0]) > STREU_WORDS[W > H] or len(cur) >= 2):
            pages.append(cur)
            cur = []
        cur.append(it)
    if cur:
        pages.append(cur)
    out = []
    for k, pg in enumerate(pages):
        rnd = random.Random((seed or 7) * 7919 + k * 31 + zlib.crc32(" ".join(w for it in pg for w in it[0]).encode()) % 997)
        out.append({"chunks": streu_layout([(it[0], it[1]) for it in pg], W, H, style, rnd),
                    "a": pg[0][1][0], "end": pg[-1][3]})
    for j, p in enumerate(out):
        nxt = out[j + 1]["a"] if j + 1 < len(out) else 1e9
        p["b"] = max(p["a"] + 0.2, min(nxt - 0.02, p["end"] + 0.8))
    return out


def streu_steps(page):
    """Zeitpunkte, an denen sich die Seite ändert: jedes Wort + jedes Bild einer laufenden Animation (30 fps)."""
    ts = set()
    for c in page["chunks"]:
        for ta, an in zip(c["t"], c["an"]):
            ts.add(round(ta, 4))
            if an:
                k = 1
                while k / 30.0 < an[2] + 1e-6:
                    ts.add(round(ta + k / 30.0, 4))
                    k += 1
                ts.add(round(ta + an[2] + 0.001, 4))
    out = []
    for t in sorted(ts):
        if t >= page["b"]:
            break
        if out and t - out[-1] < 1 / 60.0:
            continue
        out.append(t)
    return out


def burn_streu(src, dst, caps, style, W, H, seed=0):
    pages = streu_pages(caps, W, H, style, seed)
    work = os.path.join(TMP, "streu_%s" % uuid.uuid4().hex[:6])
    os.makedirs(work, exist_ok=True)
    col0 = streu_color(style)
    bst = 0.9 if style.get("contrast") == "stark" else 0.0
    auto = (style.get("color") or "auto") == "auto" and style.get("contrast") != "aus"
    bg = bg_frames(src, W, H) if auto and pages else None
    inputs, fc, cur, nimg, lit = ["-i", src], [], "[0:v]", 0, 0
    try:
        for k, p in enumerate(pages, start=1):
            steps = streu_steps(p)
            if not steps:
                continue
            col, hk = col0, 0.45
            L = streu_bg_lum(bg, p, W, H) if bg else None
            if L is not None and L < 0.14:               # dunkles Bild: Dunkelrot ginge unter → heller, Schein nicht dunkler
                q = max(0.0, min(1.0, (0.14 - L) / 0.11))
                a_, b_ = [int(col0[i:i + 2], 16) for i in (1, 3, 5)], (0xe8, 0x2a, 0x30)
                col = "#%02x%02x%02x" % tuple(int(round(x + (y - x) * q)) for x, y in zip(a_, b_))
                hk, lit = 0.45 + 0.5 * q, lit + 1
            lst = os.path.join(work, "p%03d.txt" % k)
            rows, last = ["ffconcat version 1.0"], None
            for j, t0 in enumerate(steps):
                f_ = os.path.join(work, "p%03d_%04d.png" % (k, j))
                streu_frame(p["chunks"], t0, W, H, col, bst, hk).save(f_, compress_level=1)
                nimg += 1
                d_ = (steps[j + 1] - t0) if j + 1 < len(steps) else (p["b"] - t0 + 0.1)
                rows += ["file '%s'" % f_.replace("'", "'\\''"), "duration %.4f" % max(0.02, d_)]
                last = f_
            rows.append("file '%s'" % last.replace("'", "'\\''"))
            open(lst, "w").write("\n".join(rows) + "\n")
            n_in = len([x for x in inputs if x == "-i"])
            inputs += ["-f", "concat", "-safe", "0", "-i", lst]
            a = steps[0]
            fc.append("[%d:v]format=yuva420p,fps=30,setpts=PTS+%.3f/TB[h%d]" % (n_in, a, k))
            fc.append("%s[h%d]overlay=x=0:y=0:eof_action=pass:enable='between(t,%.3f,%.3f)'[o%d]" % (cur, k, a, p["b"], k))
            cur = "[o%d]" % k
        if cur == "[0:v]":
            shutil.copyfile(src, dst)
        else:
            run_ff(inputs + ["-filter_complex", ";".join(fc), "-map", cur, "-map", "0:a?", "-c:v", "libx264",
                             "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                             "-movflags", "+faststart", dst])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    anims = [a[0] for p in pages for c in p["chunks"] for a in c["an"] if a]
    logline("Collage: %d Seiten (%d heller wegen dunklem Bild), %d Bilder, Animationen: %s" % (len(pages), lit, nimg,
            ", ".join("%s %d" % (a, anims.count(a)) for a in STREU_ANIMS if anims.count(a))))
    return {"lines": len(caps), "pages": len(pages), "boosted": 0, "max": 0.0}


def streu_preview(text, style, W, H, dur, ws=None):
    """Vorschau: eine Zeile als Seite, mit allen Animationsbildern."""
    pages = streu_pages([(text, 0.0, float(dur), ws)], W, H, style, zlib.crc32(text.encode()) % 1000 + 1)
    if not pages:
        return []
    p = pages[0]
    col = streu_color(style)
    bst = 0.9 if style.get("contrast") == "stark" else 0.0
    return [(t0 - p["a"], streu_frame(p["chunks"], t0, W, H, col, bst)) for t0 in streu_steps(p)]


def burn_captions(src, dst, caps, style, W, H, seed=0):
    """Text ins Video. caps = [(Text, Start, Ende[, Wort-Anfänge])]. Profile (CAP_PROF) kommen als Kasten-PNG an ihren
    Platz; Anzeige-Muster (Wort für Wort, Tippen, Pop) als Bildfolge je Zeile (ffconcat mit Dauer je Stufe)."""
    try:
        sh = max(-1.0, min(1.0, float(style.get("shift") or 0)))
    except (TypeError, ValueError):
        sh = 0.0
    caps = [(c[0], max(0.0, c[1] + sh), max(0.05, c[2] + sh), [x + sh for x in c[3]] if len(c) > 3 and c[3] else None,
             (c[4] + sh) if len(c) > 4 and c[4] is not None else None) for c in caps]
    if str(style.get("look") or "").startswith("film"):  # Nachricht 14.12.: „wie es war, gar nicht schlecht“ → Regeln nur für Untertitel
        caps = caps_norm(caps)
    if style.get("look") == "fill":                     # v2.38 Vollschreiben: eigener Weg (Seiten statt Einzelzeilen)
        return burn_fill(src, dst, caps, style, W, H, seed)
    if style.get("look") == "streu":                    # v2.44 Collage: verstreute Wörter, jedes 2.–3. animiert
        return burn_streu(src, dst, caps, style, W, H, seed)
    rnd = random.Random(seed)
    work = os.path.join(TMP, "cap_%s" % uuid.uuid4().hex[:6])
    os.makedirs(work, exist_ok=True)
    cols = caption_colors(len(caps), style, rnd)
    mode = style.get("contrast") if style.get("contrast") in ("auto", "stark", "aus") else "auto"
    look = style.get("look") or "vhs"
    prof = look in CAP_PROF
    anim = style.get("anim") if style.get("anim") in CAP_ANIMS else "aus"
    autos = CAP_AUTO_LOOK.get(look, CAP_AUTO)
    auto_col = any(c == ["auto"] for c in cols)
    bg = bg_frames(src, W, H) if mode == "auto" or auto_col else None
    boosted, prev_auto = [], None
    inputs, fc, cur, k = ["-i", src], [], "[0:v]", 0
    stepped = set()                                     # Eingaben, die eine Bildfolge sind (Anzeige-Muster)
    for i, (t, s, e, ws, row2) in enumerate(caps):
        seq = cols[i]
        parts = [(s, e)] if len(seq) == 1 else [(s, s + (e - s) * 0.5), (s + (e - s) * 0.5, e)]
        r2 = random.Random(seed * 1000 + i)
        for (a, b), col in zip(parts, seq):
            k += 1
            flash = col == "flash"
            c_ = (CAP_FLASH_NEON if look in ("neon", "glow") else CAP_FLASH_BASE) if flash else col
            rs = r2.random()
            out_ = os.path.join(work, "c%03d.png" % k)
            if col == "auto":                          # beide Farben probieren, die lesbarere nehmen; knapp → wie davor
                if len(autos) == 1:
                    c_ = autos[0]
                else:
                    score = {}
                    for c2 in autos:
                        png, box = caption_png(t, style, W, H, c2, random.Random(rs), out_)
                        score[c2] = legibility_boost(bg, png, box, a, b, c2, look, W, H)
                    c_ = min(autos, key=lambda c2: score[c2])
                    if prev_auto in score and prev_auto != c_ and score[prev_auto] - score[c_] < 0.15:
                        c_ = prev_auto
                    prev_auto = c_
            png, box = caption_png(t, style, W, H, c_, random.Random(rs), out_)
            bst = 0.9 if mode == "stark" else 0.0 if mode == "aus" else legibility_boost(bg, png, box, a, b, c_, look, W, H)
            if flash and mode == "auto":
                bst = max(bst, 0.3)                    # Flash wechselt die Farbe – nicht jede ist auf jedem Bild gleich gut
            if bst > 0.05:
                png, box = caption_png(t, style, W, H, c_, random.Random(rs), png, boost=bst)
                boosted.append(bst)
            plan = cap_reveal_plan(t, style, a, b, ws if len(parts) == 1 else None, row2 if len(parts) == 1 else None) \
                if prof and (anim in ("wort", "tippen", "pop") or row2 is not None) else [(0.0, None)]
            boil = CAP_BOIL.get(look) if len(plan) == 1 and len(parts) == 1 else None
            if boil:                                   # v2.38 Kopierer/Gotik „kochen“: 3 Varianten im Wechsel (nur das Rauschen ändert sich)
                n_v, stp = boil
                files = [png] + [caption_png(t, dict(style, _boil=j), W, H, c_, random.Random(rs),
                                             os.path.join(work, "c%03d_b%d.png" % (k, j)), bst)[0] for j in range(1, n_v)]
                lst = os.path.join(work, "c%03d.txt" % k)
                rows, tt, j = ["ffconcat version 1.0"], 0.0, 0
                while tt < b - a + 0.1:
                    rows += ["file '%s'" % files[j % n_v].replace("'", "'\\''"), "duration %.4f" % stp]
                    tt += stp
                    j += 1
                rows.append("file '%s'" % files[(j - 1) % n_v].replace("'", "'\\''"))
                open(lst, "w").write("\n".join(rows) + "\n")
                inputs += ["-f", "concat", "-safe", "0", "-i", lst]
                stepped.add(k)
            elif len(plan) > 1 and a == s:             # Stufen nur am Zeilenanfang (bei Farbwechsel nicht nochmal)
                lst = os.path.join(work, "c%03d.txt" % k)
                rows = ["ffconcat version 1.0"]
                for j, (t0, rv) in enumerate(plan):
                    f_ = png if rv is None else caption_png(t, style, W, H, c_, random.Random(rs),
                                                            os.path.join(work, "c%03d_%02d.png" % (k, j)), bst, rv)[0]
                    d_ = (plan[j + 1][0] - t0) if j + 1 < len(plan) else (b - a - t0 + 0.1)
                    rows += ["file '%s'" % f_.replace("'", "'\\''"), "duration %.4f" % max(0.02, d_)]
                rows.append("file '%s'" % png.replace("'", "'\\''"))    # letzter Eintrag doppelt (sonst zählt seine Dauer nicht)
                open(lst, "w").write("\n".join(rows) + "\n")
                inputs += ["-f", "concat", "-safe", "0", "-i", lst]
                stepped.add(k)
            else:
                # Jede Zeile als Endlos-Bild für genau ihre Dauer, zeitlich an ihren Platz geschoben. (Bis v2.3 kamen nicht-
                # Flash-Zeilen als Einzelbild: das lag bei t=0 – außerhalb von enable – und war danach zu Ende → unsichtbar.)
                inputs += ["-loop", "1", "-framerate", "30", "-t", "%.3f" % (b - a + 0.1), "-i", png]
            if flash:
                # Flash in allen Farben: Farbton springt alle 0,34 s um den „goldenen Winkel“ → nie zweimal ähnlich
                fc.append("[%d:v]format=yuva420p,hue=h='137.5*floor(t/%.2f+%d)':s=1.15,setpts=PTS+%.3f/TB[h%d]"
                          % (k, CAP_FLASH_STEP, i * 3, a, k))
            else:
                # v2.32 – Bericht 15.12. „Text hat die ganze Zeit voll geflackert“: Die Bildfolge (ffconcat) hat keine feste Bildrate;
                # beim Wechsel auf das letzte Bild fehlte für EIN Bild der Text (gemessen bei Tippen, Wort für Wort, 2 Zeilen
                # zusammen). fps=30 füllt jede Lücke mit dem letzten Bild.
                fc.append("[%d:v]format=yuva420p,%ssetpts=PTS+%.3f/TB[h%d]" % (k, "fps=30," if k in stepped else "", a, k))
            src_ = "[h%d]" % k
            en = "between(t,%.3f,%.3f)" % (a, b)
            if anim == "flacker":
                offs = flicker_offs(a, b, random.Random(rs))
                if offs:
                    en += "*not(%s)" % "+".join("between(t,%.3f,%.3f)" % o for o in offs)
            x0, y0 = (box[0], box[1]) if prof else (0, 0)  # Profile: nur der Kasten, an seinen Platz
            jit = "%d+(random(0)-0.5)*%d*gt(random(1),0.75)" % (x0, 8 if look == "vhs" else 0)
            ye = "%d" % y0
            if look == "gotik":                        # v2.38 „Sticky leicht animiert“: schwebt sanft auf und ab
                ye = "%d+%.1f*sin(2*PI*0.45*(t-%.3f))" % (y0, H * 0.0045, a)
            fc.append("%s%soverlay=x='%s':y='%s':eval=frame:eof_action=pass:enable='%s'[o%d]"
                      % (cur, src_, jit, ye, en, k))
            cur = "[o%d]" % k
    try:
        run_ff(inputs + ["-filter_complex", ";".join(fc), "-map", cur, "-map", "0:a?", "-c:v", "libx264",
                         "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy",
                         "-movflags", "+faststart", dst])
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return {"lines": len(caps), "boosted": len(boosted), "max": max(boosted) if boosted else 0.0}


# ---------------------------------------------------------------- Takt: KI-Beaterkennung (Beat This!)
# Beat This! (CPJKU, ISMIR 2024, MIT-Lizenz) findet Schläge und Taktanfänge direkt im Song.
# Es braucht PyTorch (nur Mac mit Apple-Chip, macOS 14+). torchaudio gibt es für Python 3.14 auf dem
# Mac nicht – Beat This! braucht davon nur das Mel-Spektrogramm, das hier 1:1 nachgebaut ist
# (gegen das Original geprüft: identische Werte).
MODELS = os.path.join(HOME, "models")
BEAT_CKPT = "final0"
BEATS = {}                 # Song-ID → {"state": running|done|error|unavailable, "msg": …}
_BEAT_LOCK = threading.Lock()
_BEAT_MODEL = []


def _torchaudio_shim(torch):
    """Ersatz für das einzige Stück torchaudio, das Beat This! braucht (MelSpectrogram)."""
    def hz2mel(f):
        f_sp, min_log_hz = 200.0 / 3, 1000.0
        m = f / f_sp
        if f >= min_log_hz:
            m = min_log_hz / f_sp + math.log(f / min_log_hz) / (math.log(6.4) / 27.0)
        return m

    def mel2hz(m):
        f_sp, min_log_hz = 200.0 / 3, 1000.0
        min_log_mel, logstep = min_log_hz / f_sp, math.log(6.4) / 27.0
        f = f_sp * m
        log_t = m >= min_log_mel
        f[log_t] = min_log_hz * torch.exp(logstep * (m[log_t] - min_log_mel))
        return f

    class MelSpectrogram(torch.nn.Module):
        def __init__(self, sample_rate=16000, n_fft=400, hop_length=None, f_min=0.0, f_max=None, n_mels=128,
                     mel_scale="htk", normalized=False, power=2.0, **_):
            super().__init__()
            if mel_scale != "slaney":
                raise ValueError("Ersatz kann nur mel_scale='slaney'")
            self.n_fft, self.hop, self.power, self.norm = n_fft, hop_length or n_fft // 2, power, normalized
            self.register_buffer("window", torch.hann_window(n_fft))
            all_f = torch.linspace(0, sample_rate // 2, n_fft // 2 + 1)
            f_pts = mel2hz(torch.linspace(hz2mel(f_min), hz2mel(f_max or sample_rate / 2.0), n_mels + 2))
            f_diff = f_pts[1:] - f_pts[:-1]
            slopes = f_pts.unsqueeze(0) - all_f.unsqueeze(1)
            fb = torch.clamp(torch.min(-slopes[:, :-2] / f_diff[:-1], slopes[:, 2:] / f_diff[1:]), min=0.0)
            self.register_buffer("fb", fb)

        def forward(self, x):
            spec = torch.stft(x, self.n_fft, self.hop, self.n_fft, self.window, center=True, pad_mode="reflect",
                              normalized=self.norm == "frame_length", onesided=True, return_complex=True)
            if self.norm is True or self.norm == "window":
                spec = spec / self.window.pow(2.0).sum().sqrt()
            spec = spec.abs().pow(self.power)
            return torch.matmul(spec.transpose(-1, -2), self.fb).transpose(-1, -2)

    ta = types.ModuleType("torchaudio")
    ta.transforms = types.ModuleType("torchaudio.transforms")
    ta.transforms.MelSpectrogram = MelSpectrogram

    def _no_load(*a, **k):
        raise RuntimeError("torchaudio.load ist im Ersatz nicht verfügbar")
    ta.load = _no_load
    return ta


def _user_site_refresh():
    import importlib
    import site
    try:
        site.addsitedir(site.getusersitepackages())
    except Exception:
        pass
    importlib.invalidate_caches()


def beat_model(say=lambda m: None):
    if _BEAT_MODEL:
        return _BEAT_MODEL[0]
    import importlib
    import platform
    if sys.platform == "darwin" and platform.machine() != "arm64":
        raise UserError("Die Takt-KI braucht einen Mac mit Apple-Chip (M1 oder neuer)")
    try:
        importlib.import_module("torch")
    except ImportError:
        say("Einmalig: installiere die Takt-KI (PyTorch, ca. 140 MB) …")
        if not pip_install(["torch", "numpy", "soxr", "einops", "rotary-embedding-torch"]):
            raise UserError("PyTorch ließ sich nicht installieren (braucht macOS 14 oder neuer)")
        _user_site_refresh()
    try:
        importlib.import_module("beat_this")
    except ImportError:
        say("Einmalig: installiere Beat This! …")
        if not pip_install(["beat-this"], opts=["--no-deps"]):   # ohne torchaudio, siehe oben
            raise UserError("Beat This! ließ sich nicht installieren")
        _user_site_refresh()
    import torch
    try:
        importlib.import_module("torchaudio")
    except Exception:
        ta = _torchaudio_shim(torch)
        sys.modules["torchaudio"], sys.modules["torchaudio.transforms"] = ta, ta.transforms
    from beat_this.inference import Audio2Beats, CHECKPOINT_URL
    os.makedirs(MODELS, exist_ok=True)
    ck = os.path.join(MODELS, "beat_this-%s.ckpt" % BEAT_CKPT)
    if not os.path.isfile(ck):
        say("Einmalig: lade das Takt-Modell (ca. 80 MB) …")
        download("%s/%s.ckpt" % (CHECKPOINT_URL, BEAT_CKPT), ck)   # eigener Download → certifi-SSL
    _BEAT_MODEL.append(Audio2Beats(checkpoint_path=ck, device="cpu", dbn=False))
    return _BEAT_MODEL[0]


def beats_path(sid):
    return os.path.join(SONGS, os.path.basename(str(sid)) + ".beats.json")


def steady_beats(d):
    """Beat This! zählt bei Trap-Hi-Hats/Triolen manchmal Zwischenschläge mit (Bericht 06.12.: 130-BPM-Song → im
    Ausschnitt „250 BPM“, Schnitte auf Off-Beats). Produzierte Songs haben ein festes Tempo: Grundschlag = häufigster
    Abstand, Phase = wo die meisten Schläge liegen, dann Schlag für Schlag weiter (folgt kleinen Schwankungen, Extra-
    Schläge fallen raus, Lücken werden gefüllt). Passt das Raster zu weniger als der Hälfte: Original lassen."""
    b = sorted(float(x) for x in d.get("beats") or [])
    if len(b) < 8:
        return d
    cand = [y - x for x, y in zip(b, b[1:]) if 0.25 <= y - x <= 1.5]
    if len(cand) < 6:
        return d
    best = max(sorted(set(round(x, 3) for x in cand)), key=lambda c: sum(1 for x in cand if abs(x - c) <= 0.04 * c))
    near = sorted(x for x in cand if abs(x - best) <= 0.06 * best)
    P = near[len(near) // 2]
    ph = [(x % P) / P for x in b]                       # Phase: Mittelwert auf dem Kreis über die Schläge im Raster
    phase = max(ph, key=lambda q: sum(1 for r in ph if min(abs(r - q), 1 - abs(r - q)) <= 0.1))
    first = next(x for x, r in zip(b, ph) if min(abs(r - phase), 1 - abs(r - phase)) <= 0.1)
    out, t, hit, i = [first], first, 1, 0
    while t + 0.5 * P <= b[-1]:
        exp = t + P
        while i < len(b) and b[i] < exp - 0.2 * P:
            i += 1
        j = min((k for k in range(i, min(len(b), i + 4)) if abs(b[k] - exp) <= 0.2 * P), key=lambda k: abs(b[k] - exp), default=None)
        if j is not None:
            t, hit = exp + 0.7 * (b[j] - exp), hit + 1  # dem Song folgen, aber nicht jedem Wackler
        else:
            t = exp
        out.append(t)
    while out[0] - P >= -0.02:                          # auch vor dem ersten erkannten Schlag
        out.insert(0, out[0] - P)
    if hit < 0.5 * len(out):
        return d
    dn = sorted(float(x) for x in d.get("downbeats") or [])
    k = max(range(4), key=lambda k_: sum(1 for x in out[k_::4] if dn and min(abs(x - y) for y in dn) <= 0.12 * P)) if dn else 0
    out = [round(max(0.0, x), 3) for x in out]
    return dict(d, beats=out, downbeats=out[k::4], bpm=round(60.0 / P, 2), raw_bpm=d.get("bpm"), steady=round(hit / float(len(out)), 2))


def song_beats(sid):
    d = load_json(beats_path(sid), None) if sid else None
    return steady_beats(d) if d and len(d.get("beats") or []) >= 4 else None


def analyze_beats(sid):
    """Läuft im Hintergrund, sobald ein Song geladen ist. Ergebnis landet neben dem Song (…beats.json)."""
    import wave
    with _BEAT_LOCK:
        if song_beats(sid):
            BEATS[sid] = {"state": "done", "msg": ""}
            return
        st = BEATS[sid] = {"state": "running", "msg": "Takt-KI startet …"}

        def say(m):
            st["msg"] = m
            logline("TAKT: " + m)
        try:
            model = beat_model(say)
            np = lazy_import("numpy", ["numpy"])
            with wave.open(os.path.join(SONGS, sid + ".preview.wav"), "rb") as wf:
                sr, ch = wf.getframerate(), wf.getnchannels()
                a = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
            if ch > 1:
                a = a.reshape(-1, ch).mean(axis=1)
            st["msg"] = "KI hört den Takt …"
            t0 = time.time()
            b, d = model(a, sr)
            b, d = [round(float(x), 3) for x in b], [round(float(x), 3) for x in d]
            if len(b) < 4:
                raise UserError("Kein klarer Takt gefunden")
            ibi = sorted(b[i + 1] - b[i] for i in range(len(b) - 1))
            bpm = 60.0 / ibi[len(ibi) // 2]
            save_json(beats_path(sid), {"bpm": round(bpm, 2), "beats": b, "downbeats": d, "model": "beat_this-" + BEAT_CKPT})
            st.update(state="done", msg="")
            sd = song_beats(sid) or {}                  # v2.12: geloggt wurde nur der Rohwert (z. B. „230 BPM“ bei 62,5)
            logline("TAKT ERKANNT: %s → %.1f BPM (roh %.1f, Raster trifft %s), %d Schläge, %d Takte (%.1f s)"
                    % (sid, float(sd.get("bpm") or bpm), bpm, "%d %%" % (100 * sd["steady"]) if sd.get("steady") else "–",
                       len(b), len(d), time.time() - t0))
        except UserError as e:
            st.update(state="unavailable", msg=str(e))
            logline("TAKT-KI NICHT VERFÜGBAR: %s" % e)
        except Exception as e:
            import traceback
            logline(traceback.format_exc())
            st.update(state="error", msg="Takt-KI hat nicht geklappt (%s)" % str(e)[:120])


def beat_status(sid, retry=False):
    sid = os.path.basename(str(sid or ""))
    if not sid or not os.path.isfile(os.path.join(SONGS, sid + ".preview.wav")):
        return {"state": "error", "msg": "Song nicht gefunden"}
    d = song_beats(sid)
    if d:
        B, D = grid_to_zero(d["beats"], d["downbeats"])
        return {"state": "done", "bpm": d["bpm"], "beats": B, "downbeats": D}
    st = BEATS.get(sid)
    if not st or (retry and st["state"] in ("error", "unavailable")):
        BEATS[sid] = {"state": "running", "msg": "Takt-KI startet …"}
        threading.Thread(target=analyze_beats, args=(sid,), daemon=True).start()
        st = BEATS[sid]
    return dict(st)


def grid_to_zero(beats, downs):
    """v2.15 – Bericht 08.12. 19:15: „kann den Track nicht von vorne laufen lassen“. Die Takt-KI findet in leisen Intros
    oft erst nach ein paar Sekunden den ersten Schlag. Das Raster wird mit dem üblichen Abstand bis zum Songanfang
    nach vorne verlängert, damit Ausschnitt und Schnitte auch dort auf dem Takt liegen."""
    B, D = sorted(float(x) for x in beats or []), sorted(float(x) for x in downs or [])
    if len(B) < 4:
        return B, D
    ibi = sorted(B[i + 1] - B[i] for i in range(min(len(B) - 1, 32)))
    P = ibi[len(ibi) // 2]
    pre = []
    t = B[0] - P
    while t > -0.03:
        pre.insert(0, round(max(0.0, t), 4))
        t -= P
    preD = []
    if D:
        t = D[0] - 4 * P
        while t > -0.03:
            preD.insert(0, round(max(0.0, t), 4))
            t -= 4 * P
    return pre + B, preD + D


def beat_grid(song, total):
    """Schläge/Taktanfänge des Songs relativ zum gewählten Ausschnitt (oder None ohne KI-Takt)."""
    d = song_beats(os.path.basename(str((song or {}).get("id") or "")))
    if not d:
        return None
    st = float(song.get("start") or 0)
    B, D = grid_to_zero(d["beats"], d["downbeats"])
    b = [x - st for x in B if -0.05 <= x - st <= total + 0.05]
    dn = [x - st for x in D if -0.05 <= x - st <= total + 0.05]
    if len(b) < 4:
        return None
    ibi = sorted(b[i + 1] - b[i] for i in range(len(b) - 1))
    return {"beats": b, "downs": dn, "bpm": float(d.get("bpm") or 0) or 60.0 / ibi[len(ibi) // 2]}


def snap_drop(drop, grid):
    if not grid or not drop or not grid["downs"]:
        return drop
    return max(0.0, min(grid["downs"], key=lambda x: abs(x - drop)))


def cap_starts(o):
    out = []
    for c in o.get("captions") or []:
        try:
            out.append(float(c.get("s")))
        except (TypeError, ValueError, AttributeError):
            pass
    return out


CUT_LEAD = 1 / 30.0      # Schnitt ein Bild VOR dem Schlag – so machen es Cutter, wirkt „auf den Punkt“ statt verspätet


def snap_to_beats(picks, grid, total, anchors=None, drop=0):
    """Jeden Schnitt auf den nächsten echten Schlag schieben (gleicht Tempo-Schwankungen aus).
    Gibt es Text, ziehen Zeilenanfänge Schnitte an (Schnitt, wenn eine neue Zeile einsetzt – wirkt geplant).
    Die Gesamtlänge bleibt gleich, die Clip-Startpunkte bleiben, nur die Längen ändern sich minimal."""
    if not grid or len(picks) < 2:
        return picks
    period = 60.0 / grid["bpm"]
    bs = grid["beats"]
    pts = sorted(bs + [(a + b) / 2.0 for a, b in zip(bs, bs[1:])])      # Schläge + Achtel dazwischen (Salven)
    anc = sorted(min(pts, key=lambda b: abs(b - a)) for a in (anchors or []) if 0.3 < a < total - 0.3)
    t, ends, used = 0.0, [], set()
    for p in picks[:-1]:
        t += p["L"]
        near = min(pts, key=lambda b: abs(b - t))
        snapped = abs(near - t) <= 0.3 * period
        x = near if snapped else t
        if p["L"] >= 0.6 and anc:                     # nicht in Salven
            a = min(anc, key=lambda b: abs(b - t))
            if abs(a - t) <= 0.55 * period and a not in used and (not ends or a - ends[-1] > 0.5):
                x, snapped = a, True
                used.add(a)
        ends.append(round((x - (CUT_LEAD if snapped else 0)) * 30) / 30.0)
    ends.append(round(total * 30) / 30.0)
    if drop and 0.5 < drop < total - 0.5 and len(ends) > 1:
        # Auf dem Drop MUSS ein Schnitt sein: nächsten Schnitt dorthin ziehen, wenn's nicht zu weit ist
        i = min(range(len(ends) - 1), key=lambda k: abs(ends[k] - drop))
        x = round((drop - CUT_LEAD) * 30) / 30.0
        lo, hi = (ends[i - 1] if i else 0.0), ends[i + 1]
        if abs(ends[i] - drop) > 0.1 and abs(ends[i] - drop) <= 1.5 and x - lo >= 0.45 and hi - x >= 0.45:
            ends[i] = x
    out, a = [], 0.0
    for p, e in zip(picks, ends):
        L = round(e - a, 4)
        if L < 0.15:
            return picks                      # zu eng → lieber ungeschoben lassen
        q = dict(p)
        q["need"] = p["need"] + (L - p["L"]) * p["speed"]
        dur = float(q["c"].get("dur") or 0)
        if dur and q["start"] + q["need"] > dur - 0.05:
            q["start"] = max(0.0, dur - q["need"] - 0.05)
        q["L"] = L
        out.append(q)
        a = e
    return out


# ---------------------------------------------------------------- Bild-KI: CLIP (v2.3)
# CLIP (OpenAI 2021, MIT-Lizenz) versteht Bild und Text im selben Raum. Damit erkennt das Programm, was
# Bewegungsmessung und Helligkeit nicht sehen: Texttafeln, Abspann, Logos, Schwarzbilder, Testbilder – und wie gut
# ein Clip zum Suchbegriff passt. Dazu LAIONs Ästhetik-Schätzer (lineare Schicht auf CLIP, MIT-Lizenz).
# Läuft nur, wenn PyTorch schon da ist (kommt mit der Takt-KI); das Modell (ViT-B/32) ist hier in ~120 Zeilen
# nachgebaut – keine neuen Pakete. Gewichte einmalig ~600 MB von Hugging Face, im Hintergrund.
CLIP_DIR = os.path.join(MODELS, "clip-vit-b32")
CLIP_URL = "https://huggingface.co/openai/clip-vit-base-patch32/resolve/main/"
CLIP_AES_URL = "https://raw.githubusercontent.com/LAION-AI/aesthetic-predictor/main/sa_0_4_vit_b_32_linear.pth"
CLIP_STATE = {"state": "idle", "msg": ""}         # idle | loading | ready | unavailable | error
_CLIP = []
_CLIP_LOCK = threading.Lock()
CLIP_SCORES = os.path.join(HOME, "clipscores.json")
# Beschreibungen gegen echtes Archiv-Material abgestimmt: „a logo“ hielt Anime-Maskottchen für Logos,
# deshalb Zeichentrick/abstrakt/Nahaufnahme ausdrücklich auf der guten Seite (Abspann 0,9–1,0, normale Bilder ≤ 0,45).
# Graue Wochenschau- und Lehrfilm-Bilder (Soldaten, Werkstatt, 50er-Zeichentrick) galten als „Bildschirmaufnahme“
# → „historical photo“/„crowd“/„old educational film“ dazu (54 beschriftete Bilder: 13 → 6 Fehler, Rest = kleine Schrift).
CLIP_BAD = ["text on a screen", "a title card with words", "film credits on black", "a black screen",
            "a test pattern", "a map", "a TV channel logo and text banner", "a screenshot of a website",
            "a screen recording of a computer or phone", "a social media video with a watermark and captions"]
CLIP_GOOD = ["a cinematic film still", "a beautiful photo of a scene", "people in a city", "a landscape",
             "a close-up shot", "an interesting moment", "an anime scene", "a cartoon character",
             "an abstract colorful image", "a close-up of an object", "a historical photo", "a crowd of people",
             "a scene from an old educational film"]


def _clip_bpe_tables():
    bs = list(range(ord("!"), ord("~") + 1)) + list(range(ord("¡"), ord("¬") + 1)) + list(range(ord("®"), ord("ÿ") + 1))
    cs = bs[:]
    n = 0
    for b in range(256):
        if b not in bs:
            bs.append(b)
            cs.append(256 + n)
            n += 1
    return dict(zip(bs, [chr(c) for c in cs]))


class ClipTokenizer:
    """CLIPs Byte-Pair-Encoding (wie im Original simple_tokenizer), ohne ftfy/regex-Pakete."""
    def __init__(self, d):
        self.enc = json.load(open(os.path.join(d, "vocab.json"), encoding="utf-8"))
        merges = open(os.path.join(d, "merges.txt"), encoding="utf-8").read().split("\n")[1:]
        self.rank = {tuple(m.split()): i for i, m in enumerate(m for m in merges if m.strip())}
        self.b2u = _clip_bpe_tables()
        self.pat = re.compile(r"'s|'t|'re|'ve|'m|'ll|'d|[^\W\d_]+|\d|[^\s\w]+|_+", re.I)
        self.cache = {}

    def bpe(self, tok):
        if tok in self.cache:
            return self.cache[tok]
        word = list(tok[:-1]) + [tok[-1] + "</w>"]
        while len(word) > 1:
            pairs = [(self.rank.get((a, b), 1e9), i) for i, (a, b) in enumerate(zip(word, word[1:]))]
            r, i = min(pairs)
            if r >= 1e9:
                break
            word = word[:i] + [word[i] + word[i + 1]] + word[i + 2:]
        self.cache[tok] = word
        return word

    def __call__(self, text, n=77):
        text = re.sub(r"\s+", " ", html.unescape(str(text))).strip().lower()
        ids = [49406]
        for t in self.pat.findall(text):
            t = "".join(self.b2u[b] for b in t.encode("utf-8"))
            ids += [self.enc[w] for w in self.bpe(t) if w in self.enc]
        ids = ids[:n - 1] + [49407]
        return ids + [0] * (n - len(ids))


def _clip_forward(torch, sd, pre, x, heads, causal=False):
    F = torch.nn.functional
    i = 0
    while pre + "encoder.layers.%d.layer_norm1.weight" % i in sd:
        L = pre + "encoder.layers.%d." % i
        g = lambda k: sd[L + k]
        h = F.layer_norm(x, x.shape[-1:], g("layer_norm1.weight"), g("layer_norm1.bias"))
        B, T, C = h.shape
        q, k, v = (F.linear(h, g("self_attn.%s_proj.weight" % c), g("self_attn.%s_proj.bias" % c))
                   .view(B, T, heads, C // heads).transpose(1, 2) for c in "qkv")
        a = F.scaled_dot_product_attention(q, k, v, is_causal=causal).transpose(1, 2).reshape(B, T, C)
        x = x + F.linear(a, g("self_attn.out_proj.weight"), g("self_attn.out_proj.bias"))
        h = F.layer_norm(x, x.shape[-1:], g("layer_norm2.weight"), g("layer_norm2.bias"))
        h = F.linear(h, g("mlp.fc1.weight"), g("mlp.fc1.bias"))
        h = h * torch.sigmoid(1.702 * h)                     # quick_gelu wie im Original
        x = x + F.linear(h, g("mlp.fc2.weight"), g("mlp.fc2.bias"))
        i += 1
    return x


class Clip:
    MEAN = (0.48145466, 0.4578275, 0.40821073)
    STD = (0.26862954, 0.26130258, 0.27577711)

    def __init__(self, d):
        import torch
        self.torch = torch
        self.sd = torch.load(os.path.join(d, "pytorch_model.bin"), map_location="cpu", weights_only=True)
        aes = torch.load(os.path.join(d, "aesthetic_b32.pth"), map_location="cpu", weights_only=True)
        self.aes_w, self.aes_b = aes["weight"].float(), aes["bias"].float()
        self.tok = ClipTokenizer(d)
        self.tcache = {}
        torch.set_grad_enabled(False)

    def images(self, arrs):
        """Liste von 224×224×3-uint8-Bildern (numpy) → normierte Bild-Vektoren (N×512)."""
        torch, sd, F = self.torch, self.sd, self.torch.nn.functional
        x = torch.stack([torch.from_numpy(a.copy()).permute(2, 0, 1).float() / 255.0 for a in arrs])
        x = (x - torch.tensor(self.MEAN).view(1, 3, 1, 1)) / torch.tensor(self.STD).view(1, 3, 1, 1)
        P = "vision_model."
        h = F.conv2d(x, sd[P + "embeddings.patch_embedding.weight"], stride=32).flatten(2).transpose(1, 2)
        cls = sd[P + "embeddings.class_embedding"].expand(h.shape[0], 1, -1)
        h = torch.cat([cls, h], 1) + sd[P + "embeddings.position_embedding.weight"]
        h = F.layer_norm(h, h.shape[-1:], sd[P + "pre_layrnorm.weight"], sd[P + "pre_layrnorm.bias"])
        h = _clip_forward(torch, sd, P, h, 12)
        h = F.layer_norm(h[:, 0], h.shape[-1:], sd[P + "post_layernorm.weight"], sd[P + "post_layernorm.bias"])
        e = F.linear(h, sd["visual_projection.weight"])
        return e / e.norm(dim=-1, keepdim=True)

    def texts(self, ts):
        torch, sd, F = self.torch, self.sd, self.torch.nn.functional
        new = [t for t in ts if t not in self.tcache]
        if new:
            ids = torch.tensor([self.tok(t) for t in new])
            P = "text_model."
            h = sd[P + "embeddings.token_embedding.weight"][ids] + sd[P + "embeddings.position_embedding.weight"]
            h = _clip_forward(torch, sd, P, h, 8, causal=True)
            h = F.layer_norm(h, h.shape[-1:], sd[P + "final_layer_norm.weight"], sd[P + "final_layer_norm.bias"])
            h = h[torch.arange(len(new)), ids.argmax(-1)]           # Ende-Token hat die höchste Nummer
            e = F.linear(h, sd["text_projection.weight"])
            for t, v in zip(new, e / e.norm(dim=-1, keepdim=True)):
                self.tcache[t] = v
        return torch.stack([self.tcache[t] for t in ts])

    def judge(self, arrs, term=""):
        """Pro Bild: bad (0…1, Text/Abspann/Schwarz/Logo …), aes (LAION-Ästhetik, ~1…10), rel (Nähe zum Suchbegriff)."""
        torch = self.torch
        im = self.images(arrs)
        tb, tg = self.texts(CLIP_BAD), self.texts(CLIP_GOOD)
        sb, sg = (im @ tb.T) * 100, (im @ tg.T) * 100
        p = torch.softmax(torch.cat([sb, sg], 1), 1)
        bad = p[:, :len(CLIP_BAD)].sum(1)
        aes = (im @ self.aes_w.T).squeeze(1) + self.aes_b
        if term:
            rel = (im @ self.texts(["a photo of %s" % term]).T).squeeze(1)
        else:
            rel = torch.zeros(len(arrs))
        return [{"bad": round(float(b), 3), "aes": round(float(a), 3), "rel": round(float(r), 4)}
                for b, a, r in zip(bad, aes, rel)]


def clip_penalty(bad):
    """CLIP-„schlecht“-Wahrscheinlichkeit → Abzug 0…1 (ab ~0,35 spürbar, ab 0,75 voll)."""
    return max(0.0, min(1.0, (float(bad) - 0.35) / 0.4))


def clip_ready():
    return _CLIP[0] if _CLIP else None


def clip_start(say=lambda m: None):
    """Im Hintergrund vorbereiten (einmalig laden). Nur mit PyTorch – sonst bleibt alles wie vorher."""
    with _CLIP_LOCK:
        if CLIP_STATE["state"] == "unavailable":          # PyTorch inzwischen da (Takt-KI installiert)?
            import importlib.util
            if importlib.util.find_spec("torch"):
                CLIP_STATE["state"] = "idle"
        if CLIP_STATE["state"] != "idle":
            return
        CLIP_STATE["state"] = "loading"

    def run():
        import importlib
        try:
            try:
                importlib.import_module("torch")
            except ImportError:
                CLIP_STATE.update(state="unavailable", msg="ohne PyTorch (kommt mit der Takt-KI)")
                return
            os.makedirs(CLIP_DIR, exist_ok=True)
            need = [("vocab.json", CLIP_URL + "vocab.json"), ("merges.txt", CLIP_URL + "merges.txt"),
                    ("aesthetic_b32.pth", CLIP_AES_URL), ("pytorch_model.bin", CLIP_URL + "pytorch_model.bin")]
            for f, url in need:
                dst = os.path.join(CLIP_DIR, f)
                if not os.path.isfile(dst) or os.path.getsize(dst) < 1000:
                    if f == "pytorch_model.bin":
                        say("Einmalig: lade die Bild-KI (CLIP, ca. 600 MB) im Hintergrund …")
                    download(url, dst)
            _CLIP.append(Clip(CLIP_DIR))
            CLIP_STATE.update(state="ready", msg="")
            logline("Bild-KI (CLIP) bereit")
            related_terms("night city", [], 1)          # Begriffs-Ideen vorwärmen (Liste einmal durchrechnen, ~4 s)
        except Exception as e:
            CLIP_STATE.update(state="error", msg=str(e)[:200])
            logline("Bild-KI (CLIP) FEHLER: %r" % e)
    threading.Thread(target=run, daemon=True).start()


CLIP_VF = "scale=224:224:force_original_aspect_ratio=increase,crop=224:224,format=rgb24"
# Geprüft (v2.3): genau den 9:16-Streifen zu zeigen (gekachelt, gestaucht oder aufgefüllt) brachte Fehlalarme bei
# normalen Bildern (Parade, Zeichentrick) – das quadratische Mittelstück ist bei ViT-B/32 am zuverlässigsten.


def clip_frames(path, times, crop=None):
    """Einzelbilder als 224×224 (Mitte quadratisch ausgeschnitten) – für CLIP."""
    np = lazy_import("numpy", ["numpy"])
    vf = (crop + "," if isinstance(crop, str) and crop.startswith("crop=") else "") + CLIP_VF
    out = []
    for t in times:
        try:
            r = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.2f" % max(0.0, t), "-i", path, "-frames:v", "1", "-vf", vf,
                                "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=30)
        except Exception:
            out.append(None)
            continue
        out.append(np.frombuffer(r.stdout, dtype=np.uint8).reshape(224, 224, 3) if len(r.stdout) == 224 * 224 * 3 else None)
    return out


def clip_judge_at(src, times, term=""):
    """CLIP-Urteil an Stellen eines heruntergeladenen Clips – oder None ohne Bild-KI."""
    m = clip_ready()
    if not m:
        return None
    ok = [f for f in clip_frames(src["path"], times, src.get("crop")) if f is not None]
    if not ok:
        return None
    try:
        with _CLIP_LOCK:
            return m.judge(ok, term)
    except Exception as e:
        logline("CLIP: %r" % e)
        return None


def clip_scan(src, term="", maxn=60):
    """Ganzen Clip einmal durchsehen (höchstens 60 Bilder, ein ffmpeg-Durchlauf): wo sind Texttafeln, Abspann,
    Screenshots, Schwarzbild? Ergebnis [(sekunde, abzug 0…1), …] – oder None ohne Bild-KI."""
    m = clip_ready()
    if not m:
        return None
    np = lazy_import("numpy", ["numpy"])
    dur = float(src.get("dur") or 0)
    if dur <= 0:
        return None
    step = max(1.0, dur / maxn)
    vf = (src["crop"] + "," if isinstance(src.get("crop"), str) and src["crop"].startswith("crop=") else "") + \
        "fps=1/%.3f," % step + CLIP_VF
    try:
        # Ohne -ss: fps (round=near) liefert dann genau Bilder bei step/2 + i·step (nachgemessen; mit -ss lag alles
        # eine halbe Lücke zu spät, und Texttafeln wurden neben die echte Stelle gelegt)
        r = subprocess.run([FFMPEG, "-v", "error", "-t", "%.2f" % dur, "-i", src["path"], "-vf", vf,
                            "-frames:v", str(maxn), "-an", "-f", "rawvideo", "-"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=240)
    except Exception:
        return None
    n = 224 * 224 * 3
    k = len(r.stdout) // n
    if not k:
        return None
    fr = np.frombuffer(r.stdout[:k * n], dtype=np.uint8).reshape(k, 224, 224, 3)
    out = []
    try:
        for i in range(0, k, 16):
            with _CLIP_LOCK:
                res = m.judge(list(fr[i:i + 16]), term)
            out += [(round(step / 2 + (i + j) * step, 2), round(clip_penalty(x["bad"]), 3)) for j, x in enumerate(res)]
    except Exception as e:
        logline("CLIP-Scan: %r" % e)
        return None
    return out


def apply_clip_scan(src, scan, fps=4):
    """Erkannte Text-/Abspann-Stellen zählen in der Bewegungsmessung wie tote Stellen → der Schnitt-Planer
    (best_start, plan_picks, Hook) meidet sie von selbst. Gibt die Sekunden „schlecht“ zurück."""
    if not scan:
        return 0.0
    ts = [t for t, _ in scan]
    pb = [p for _, p in scan]
    step = ts[1] - ts[0] if len(ts) > 1 else 1.0
    wide = [max(pb[max(0, i - 1):i + 2]) for i in range(len(pb))]   # Schrift bleibt meist stehen: Nachbarn mitnehmen
    act = src.get("act")
    if act:
        for i in range(len(act)):
            j = min(len(ts) - 1, max(0, int(round((i / float(fps) - ts[0]) / step))))
            act[i] *= (1 - 0.95 * wide[j])
    bad = sum(1 for x in pb if x > 0.5) * step
    src["clean"] = round(max(0.1, 1 - sum(1 for x in pb if x > 0.5) / float(len(pb))), 3)
    return bad


def clip_score_thumbs(cands, limit=80):
    """Hintergrund: Vorschaubilder der Suchtreffer bewerten und merken (clipscores.json) – rank() nutzt das beim
    nächsten Blättern/Suchen. Nur kleine Vorschaubilder, keine Videos."""
    m = clip_ready()
    if not m:
        return
    from PIL import Image
    import io
    np = lazy_import("numpy", ["numpy"])
    sc = load_json(CLIP_SCORES, {})
    todo = [c for c in cands if c.get("thumb") and c.get("id") not in sc][:limit]

    def fetch(c):
        try:
            req = urllib.request.Request(c["thumb"], headers={"User-Agent": user_agent()})
            raw = urllib.request.urlopen(req, timeout=15, context=SSLCTX).read()
            im = Image.open(io.BytesIO(raw)).convert("RGB")
            w, h = im.size
            s_ = min(w, h)
            im = im.crop(((w - s_) // 2, (h - s_) // 2, (w - s_) // 2 + s_, (h - s_) // 2 + s_)).resize((224, 224), Image.BICUBIC)
            return np.asarray(im, dtype=np.uint8)
        except Exception:
            return None
    with ThreadPoolExecutor(12) as ex:
        got = list(ex.map(fetch, todo))
    by = {}
    for c, a in zip(todo, got):
        if a is not None:
            by.setdefault(c.get("term") or "", []).append((c, a))
    for term, items in by.items():                       # pro Begriff gebündelt (ein Text, viele Bilder)
        for i in range(0, len(items), 16):
            part = items[i:i + 16]
            try:
                with _CLIP_LOCK:
                    res = m.judge([a for _, a in part], term)
            except Exception as e:
                logline("CLIP Vorschau: %r" % e)
                return
            for (c, _), r in zip(part, res):
                sc[c["id"]] = [r["rel"], r["aes"], r["bad"]]
    if len(sc) > 20000:
        sc = dict(list(sc.items())[-15000:])
    save_json(CLIP_SCORES, sc)


# ---------------------------------------------------------------- Web-Oberfläche
PAGE = r"""<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Reelation</title>
<style>
:root{--bg:#0b0d14;--card:#151826;--line:#2a2f45;--ink:#f3f4fa;--mut:#9aa1bd;--acc:#ffd60a;--acc2:#8b7bff}
*{box-sizing:border-box}body{margin:0;background:radial-gradient(1200px 600px at 70% -10%,#2a1f5c 0,transparent 60%),var(--bg);color:var(--ink);font:16px/1.5 -apple-system,BlinkMacSystemFont,"Inter",sans-serif}
.wrap{max-width:1100px;margin:0 auto;padding:28px 20px 60px}h1{font:600 34px/1.1 -apple-system,sans-serif;margin:0 0 4px;letter-spacing:-.5px}
.sub{color:var(--mut);margin:0 0 22px}.grid{display:grid;gap:18px}@media(min-width:900px){.grid{grid-template-columns:420px 1fr}}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;padding:18px;margin-bottom:16px}
h2{font-size:16px;margin:0 0 10px}label{display:block;font-size:14px;color:var(--mut);margin:12px 0 4px}
input[type=text],input[type=number],textarea,select{width:100%;font:16px inherit;font-family:inherit;color:var(--ink);background:#0d0f19;border:1px solid var(--line);border-radius:10px;padding:10px 12px}
textarea{min-height:90px;resize:vertical}.row{display:grid;grid-template-columns:1fr 1fr;gap:10px}
.chk{display:flex;gap:8px;align-items:center;color:var(--ink);margin:8px 0}.chk input{width:18px;height:18px;accent-color:var(--acc)}
button{font:600 16px inherit;font-family:inherit;min-height:46px;padding:0 18px;border-radius:12px;border:1px solid var(--line);background:#20243a;color:var(--ink);cursor:pointer}
button.pri{background:var(--acc);border-color:var(--acc);color:#14121f;width:100%;margin-top:16px}button:disabled{opacity:.5}
#find.stop{background:#3a1f24;border-color:#c0505a;color:#fff}#exportBtn.done{background:#183526;border-color:#2f8a55;color:#b6f0c9}
.btns{display:flex;gap:10px;flex-wrap:wrap;margin-top:10px}summary{cursor:pointer;font-weight:600}
.hint{font-size:13px;color:var(--mut);margin:6px 0 0}a{color:var(--acc2)}
.bar{height:6px;background:#0d0f19;border-radius:3px;overflow:hidden;margin:6px 0 10px}.bar i{display:block;height:100%;width:0;background:var(--acc);transition:width .3s}
#log{font:13px/1.5 ui-monospace,Menlo,monospace;color:var(--mut);max-height:160px;overflow:auto;white-space:pre-wrap}
.stage{background:#000;border-radius:12px;display:flex;align-items:center;justify-content:center;min-height:260px;overflow:hidden;position:relative}
.stage video{max-width:100%;max-height:70vh;display:block}
.chips{display:flex;flex-wrap:wrap;gap:6px;margin:4px 0 10px}.chip{min-height:30px;padding:4px 10px;font-size:13px;font-weight:500;border-radius:999px}
.chips.rel{margin:0 auto 0 12px}.rowhead{flex-wrap:wrap;gap:6px}
.sqGrid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;margin:8px 0 12px;align-items:center}
.sq{cursor:pointer;border:3px solid transparent;border-radius:8px;padding:4px;background:#000;text-align:center}.sq.on{border-color:var(--acc)}
.sq video{width:100%;object-fit:fill;display:block}.sq span{font-size:12px;color:var(--mut)}.empty{color:var(--mut);padding:40px;text-align:center}
.learn h3{margin:16px 0 6px}.learn .li{padding:3px 0 3px 14px;position:relative;font-size:14px;line-height:1.45}.learn .li:before{content:"•";position:absolute;left:2px;color:var(--acc)}.learn code{background:#0006;padding:0 4px;border-radius:4px}
.recent{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:10px}
.stat{border:1px solid var(--line);border-radius:10px;padding:10px 12px;margin:0 0 10px}.stat .nm{font-size:13px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.stat .sub{font-size:12px;opacity:.7;margin:2px 0 8px}.stat .g{display:grid;grid-template-columns:repeat(3,1fr);gap:6px}.stat .g label{font-size:11px;margin:0;opacity:.75}
.stat input,.stat select{width:100%;min-height:32px;font-size:13px}.stat .ft{display:flex;gap:8px;align-items:center;margin-top:8px}.stat .sc{font-size:12px;font-weight:600}
.sbox.wide{width:min(980px,100%)}
.drop{border:1.5px dashed var(--line);border-radius:12px;padding:14px 16px;margin:4px 0 16px;transition:.15s}.drop.over{border-color:var(--acc);background:#2a261033}
.drop .btns{display:flex;gap:8px;margin-top:10px;flex-wrap:wrap}
#shotReview{border:1px solid var(--acc);border-radius:12px;padding:12px 14px;margin:0 0 18px;background:#2a261018}
#shotReview h3{margin:0 0 8px;font-size:15px}.rv{display:grid;grid-template-columns:54px 1fr 250px;gap:10px;align-items:center;padding:8px 0;border-top:1px solid var(--line)}
.rv img{width:54px;height:72px;object-fit:cover;border-radius:6px;background:#000}.rv .k{font-size:12px;color:var(--mut)}.rv .ch{display:flex;flex-wrap:wrap;gap:4px;margin-top:4px}
.chip{font-size:11.5px;border:1px solid var(--line);border-radius:99px;padding:2px 8px;white-space:nowrap}.chip.ig{border-color:#e23ad855;color:#ff9cf3}.chip.tt{border-color:#1677e855;color:#8fc4ff}
.rv select{width:100%;min-height:34px;font-size:12.5px}.rv .ok{font-size:11.5px;margin-top:3px}.rv .ok.q{color:#ffb35a}.rv .ok.y{color:#7be08f}
.rvft{display:flex;gap:8px;align-items:center;margin-top:10px;flex-wrap:wrap}
.vcard{border:1px solid var(--line);border-radius:12px;padding:12px;margin:0 0 12px;display:grid;grid-template-columns:72px 1fr;gap:12px}
.vcard>img,.vcard>.noimg{width:72px;height:128px;object-fit:cover;border-radius:8px;background:#000}.vcard .nm{font-size:13px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.vcard .sub{font-size:12px;color:var(--mut);margin:2px 0 6px}.vcard .pl{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0}
.rc{width:100%;height:150px;display:block;margin-top:6px}.rc text{font:11px -apple-system,sans-serif;fill:var(--mut)}.vcard .story{font-size:12.5px;margin-top:4px;line-height:1.45}
.vcard details{margin-top:8px}.vcard details summary{font-size:12.5px;color:var(--mut)}.vcard .stat{border:0;padding:6px 0 0;margin:0}
.badge{font-size:12px;font-weight:700;padding:2px 8px;border-radius:99px;background:#0006}
.recent button{min-height:38px;font-size:13px;font-weight:500;text-align:left;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.recent button.sent{color:var(--muted,#9aa)}
.err{color:#ff8080}
.modes{display:grid;grid-template-columns:1fr 1fr;gap:8px}.modes button{min-height:58px;text-align:left;display:flex;flex-direction:column;justify-content:center;gap:2px;padding:8px 12px}
.modes button b{font-size:15px}.modes button span{font-size:12px;color:var(--mut);font-weight:400}.modes button.on{border-color:var(--acc);background:#2a2610}
.wave{position:relative;height:120px;background:#0d0f19;border:1px solid var(--line);border-radius:10px;overflow:hidden;cursor:crosshair;margin-top:10px}
.wave canvas{position:absolute;inset:0;width:100%;height:100%}.info{font-size:14px;margin:8px 0 0}
details.more{margin-top:14px;border-top:1px solid var(--line);padding-top:10px}details.more summary{color:var(--mut);font-weight:500;font-size:15px}
#up.on,.vstar.on{background:#1f7a3a;border-color:#3fd36a}.vplay.on{border-color:var(--acc)}.vbar .btns{margin-top:6px}#down.on{background:#7a1f2a;border-color:#ff5a6a}
.pickhead{display:flex;justify-content:space-between;align-items:baseline;gap:10px;flex-wrap:wrap}
.trow{margin:14px 0}.rowhead{display:flex;justify-content:space-between;align-items:center;margin-bottom:6px}
.rowhead b{font-size:15px}.rowhead button{min-height:34px;font-size:14px;padding:0 12px}
.strip{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:8px}
.clip{position:relative;aspect-ratio:16/9;border-radius:8px;overflow:hidden;background:#000;cursor:pointer;border:3px solid transparent}
.clip video,.clip img{width:100%;height:100%;object-fit:cover;display:block}
.clip.on{border-color:var(--acc)}.clip .tag{position:absolute;left:4px;bottom:4px;font-size:11px;background:rgba(0,0,0,.65);padding:1px 5px;border-radius:4px}
.clip .num{position:absolute;right:4px;top:4px;background:var(--acc);color:#14121f;font-weight:700;font-size:12px;border-radius:10px;padding:0 7px;display:none}
.clip.on .num{display:block}
.clip .zoom{position:absolute;left:4px;top:4px;min-height:28px;width:30px;padding:0;font-size:15px;border-radius:7px;background:rgba(0,0,0,.6);border:0}
.clip .rm{position:absolute;right:4px;bottom:4px;min-height:26px;width:28px;padding:0;border-radius:7px;background:rgba(0,0,0,.7);border:0}
#modal{position:fixed;inset:0;background:rgba(0,0,0,.85);display:flex;align-items:center;justify-content:center;z-index:9;padding:20px}
#modal[hidden]{display:none}.mbox{width:min(1100px,100%)}#mBody video,#mBody img{width:100%;max-height:75vh;background:#000;border-radius:10px;display:block}
.mbar{display:flex;gap:12px;align-items:center;flex-wrap:wrap;margin-top:10px}.mbar .hint{flex:1;margin:0}.selbar{display:flex;gap:10px;flex-wrap:wrap}.selbar .pri{width:auto;flex:1;margin-top:0}
@media(max-width:700px){.strip{grid-template-columns:repeat(3,minmax(0,1fr))}}
.tabs{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:0 0 18px}.tabs button{min-height:64px;text-align:left;display:flex;flex-direction:column;justify-content:center;gap:2px;padding:8px 16px}
.tabs button b{font-size:17px}.tabs button span{font-size:13px;color:var(--mut);font-weight:400}.tabs button.on{border-color:var(--acc);background:#2a2610}
.caps{display:flex;flex-direction:column;gap:6px;margin:10px 0;max-height:340px;overflow:auto}
.cap{display:grid;grid-template-columns:36px 1fr 32px;gap:6px;align-items:center}.cap .tm{grid-column:2/3;display:none;gap:6px}.caps.times .cap .tm{display:flex}.cap .tm input{width:72px}.cap.now{outline:2px solid var(--acc);outline-offset:-1px;border-radius:8px;background:color-mix(in srgb,var(--acc) 14%,transparent)}
.cap button{min-height:36px;padding:0;font-size:14px}.cap input{padding:6px 8px;font-size:15px}.cap input[type=number]{font-size:13px;padding:6px 4px}
.fonts{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.fonts button{min-height:70px;font-size:22px;font-weight:400;line-height:1;overflow:hidden;white-space:nowrap;padding:6px 4px}.fonts button.on{border-color:var(--acc);background:#2a2610}
.presets{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:4px}
.styles3{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-bottom:8px}.styles3 button{min-height:76px;padding:8px 4px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:6px;background:#0b0c12}
.styles3 button.on{border-color:var(--acc);background:#1c1a0c}.styles3 small{font:12px -apple-system,sans-serif;color:var(--mut)}.styles3 button.on small{color:var(--acc)}
.styles3 button[hidden],#txtChips button[hidden]{display:none!important}.st3{display:flex;align-items:center;justify-content:center;height:50px;width:100%}.st3 img{max-width:100%;max-height:50px}
#capAnimSeg{display:grid;grid-template-columns:repeat(5,1fr)}#capAnimSeg button{padding:6px 0;font-size:12px;min-width:0;min-height:38px}#capPrevI{position:absolute;pointer-events:none;height:auto}.styles3 small{white-space:nowrap}
.seg{display:flex;border:1px solid var(--line);border-radius:10px;overflow:hidden;margin-bottom:6px}.seg button{flex:1;border:0;border-radius:0;min-height:34px;background:transparent}.seg button+button{border-left:1px solid var(--line)}.seg button.on{background:var(--acc)!important;color:#111!important;font-weight:600}.presets button{min-height:32px;padding:0 12px;font-size:13px;border-radius:99px}.presets button.on{border-color:var(--acc);color:var(--acc)}
.fonts button small{display:block;font:12px -apple-system,sans-serif;color:var(--mut);margin-top:4px}
.txwrap{display:grid;grid-template-columns:1fr 112px;gap:10px;align-items:start}.capPrev{width:112px;aspect-ratio:9/16;background:#05060a;border:1px solid var(--line);border-radius:8px;position:relative;overflow:hidden}
.capPrev span{position:absolute;left:4px;right:4px;top:47%;text-align:center;line-height:1;white-space:pre-line;transform-origin:center}
.updb{font:600 12px/1 -apple-system,system-ui,sans-serif;color:#10131c;background:var(--acc);border:0;border-radius:6px;padding:4px 8px;margin-left:8px;vertical-align:middle;cursor:pointer;width:auto;min-height:0}
.warn{color:#ffb35a}.ver{font:600 12px/1 ui-monospace,Menlo,monospace;color:var(--mut);border:1px solid var(--line);border-radius:6px;padding:3px 6px;vertical-align:middle;margin-left:6px}
#changelog ul{margin:4px 0 10px;padding-left:18px}#changelog b{color:var(--ink)}.tapbtn.on{background:#7a1f2a;border-color:#ff5a6a}
.grid>div{counter-reset:none}.wrap{counter-reset:st}.step{counter-increment:st}
.step>h2{display:flex;align-items:center;gap:10px;font-size:17px}.step>h2::before{content:counter(st);display:inline-flex;align-items:center;justify-content:center;width:26px;height:26px;border-radius:50%;background:var(--acc);color:#14121f;font-size:14px;font-weight:700;flex:none}
h3{font-size:14px;margin:18px 0 4px;color:var(--ink);text-transform:uppercase;letter-spacing:.06em;opacity:.75}h3:first-of-type{margin-top:6px}
.seg{display:grid;grid-template-columns:repeat(3,1fr);gap:8px}.seg button{min-height:52px;display:flex;flex-direction:column;justify-content:center;align-items:center;gap:1px;padding:4px 8px;font-size:15px}
.seg button small{font-size:11px;color:var(--mut);font-weight:400}.seg button.on{border-color:var(--acc);background:#2a2610}
.filebtn{display:flex;align-items:center;justify-content:center;min-height:42px;margin:8px 0 0;border:1px dashed var(--line);border-radius:12px;color:var(--ink);font-weight:600;font-size:15px;cursor:pointer}
.filebtn:hover{border-color:var(--acc)}.filebtn input{display:none}
details.help{margin-top:12px}details.help summary{color:var(--mut);font-weight:500;font-size:14px}
button.link{background:none;border:0;color:var(--mut);font-weight:500;font-size:14px;min-height:36px;padding:0;margin-top:10px;text-decoration:underline;width:100%}
#pickEmpty{padding:18px 0}
.looks{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:8px}.lk{padding:4px;min-height:0;display:flex;flex-direction:column;gap:4px;align-items:stretch;border-width:2px}
.lk img,.lk video{width:100%;flex:none;display:block;border-radius:6px;background:#000;object-fit:cover}.lk.prev{border-color:#fff}
#lkPrev{position:absolute;inset:0;background:#000;display:flex;flex-direction:column;z-index:3}#lkPrev video{flex:1;min-height:0;width:100%;max-height:none;object-fit:contain;image-rendering:auto}
#lkPrev .pbar{display:flex;gap:8px;align-items:center;padding:8px;background:#111}#lkPrev .pbar b{flex:1;font-size:14px}#lkPrev .pbar button{width:auto;margin:0;min-height:36px;padding:0 14px}.lk span{font-size:12px;font-weight:500;line-height:1.25;min-height:2.5em;overflow-wrap:anywhere;hyphens:auto}.lk.on{border-color:var(--acc);background:#2a2610}#resBtns .pri{margin-top:6px}
.wrap{max-width:1280px;padding-top:18px}
.top{display:flex;align-items:center;gap:16px;margin:0 0 18px;flex-wrap:wrap}.brand{font:700 20px/1 -apple-system,sans-serif;letter-spacing:-.3px}
.brand .logo{font:800 23px/1 -apple-system,"SF Pro Display",sans-serif;letter-spacing:-.9px;background:linear-gradient(92deg,#fff 0%,#fff 38%,var(--acc) 62%,#ff5fb8 100%);
 -webkit-background-clip:text;background-clip:text;color:transparent}.brand .logo i{font-style:italic;font-weight:900;letter-spacing:-.4px;padding-right:1px}
.stepper{display:flex;gap:6px;flex:1;justify-content:center;flex-wrap:wrap}.st{min-height:38px;padding:0 14px 0 8px;border-radius:999px;font-size:14px;display:flex;gap:8px;align-items:center;background:transparent}
.st i{font-style:normal;width:24px;height:24px;border-radius:50%;background:#20243a;display:inline-flex;align-items:center;justify-content:center;font-size:12px}
.st.on{border-color:var(--acc);color:var(--acc)}.st.on i{background:var(--acc);color:#14121f}.st.done i{background:#2f6b3f}
.accSeg button i{display:inline-block;width:18px;height:18px;border-radius:50%;vertical-align:middle;box-shadow:0 0 0 1px #0006}.accSeg button.on i{box-shadow:0 0 0 2px var(--ink)}
details.more{margin:14px 0 0;border-top:1px solid var(--line);padding-top:10px}details.more>summary{cursor:pointer;font-weight:600;font-size:14px;list-style:none;display:flex;gap:8px;align-items:baseline}details.more>summary::before{content:'▸';transition:transform .15s}details.more[open]>summary::before{transform:rotate(90deg)}details.more>summary small{color:var(--mut);font-weight:400;font-size:12px}
.recPick{display:flex;gap:10px;justify-content:center;flex-wrap:wrap}.ownSnd{margin:12px 0 4px;padding:12px 14px;border:1px dashed var(--line);border-radius:12px;display:flex;gap:10px;align-items:center;flex-wrap:wrap}.ownSnd button,.ownSnd .filebtn{width:auto;margin:0}
.recStrip .rx{position:absolute;top:0;bottom:0;background:repeating-linear-gradient(45deg,rgba(255,60,80,.55) 0 6px,rgba(255,60,80,.25) 6px 12px);border-left:2px solid #ff3c50;border-right:2px solid #ff3c50;pointer-events:none;z-index:3}.recStrip .cin{position:absolute;top:-4px;bottom:-4px;width:3px;background:#ff3c50;pointer-events:none;z-index:4}#recCutB.on{border-color:#ff3c50;color:#ff3c50}
.tools{display:flex;gap:8px}.undoGrp{display:flex;gap:0;margin-right:6px}.undoGrp button{min-width:42px;font-size:18px!important;padding:0 10px!important}.undoGrp button:first-child{border-radius:10px 0 0 10px}.undoGrp button:last-child{border-radius:0 10px 10px 0;border-left:0}.undoGrp button:disabled{opacity:.35}
#uToast{position:fixed;left:50%;bottom:92px;transform:translateX(-50%) translateY(8px);background:#1c1f2e;border:1px solid #3a3f5c;color:var(--ink);padding:10px 16px;border-radius:12px;font-size:14px;opacity:0;pointer-events:none;transition:opacity .15s,transform .15s;z-index:200;box-shadow:0 8px 24px rgba(0,0,0,.4)}#uToast.on{opacity:1;transform:translateX(-50%)}.tools button{min-height:38px;font-size:14px;padding:0 12px}
.pane{min-height:calc(100vh - 170px)}.pane[hidden]{display:none}
.hero{max-width:880px;margin:5vh auto 0;text-align:center}.hero h2{font-size:30px;margin-bottom:4px}
.tabs.big{grid-template-columns:1fr 1fr 1fr;gap:18px;margin-top:28px}.tabs.big button{min-height:220px;align-items:flex-start;justify-content:flex-start;padding:26px;text-align:left;gap:10px}
.tabs.big em{font-style:normal;font-size:44px;line-height:1;color:var(--acc)}.tabs.big b{font-size:24px}.tabs.big span{font-size:15px;line-height:1.4}
#p-rec .seg button.on small{color:#4a3d00}.seg.seg2{grid-template-columns:1fr 1fr}.seg.seg3{grid-template-columns:1fr 1fr 1fr}
.card.solo{max-width:920px;margin:0 auto}.card.solo .wave{height:170px}
.cols2{display:grid;grid-template-columns:1fr 1fr;gap:18px;align-items:start}
.cols-clips{display:grid;grid-template-columns:340px 1fr;gap:18px;align-items:start}
.cols-res{display:grid;grid-template-columns:1fr 400px;gap:18px;align-items:start}
.rowsScroll{max-height:calc(100vh - 250px);overflow:auto;padding-right:4px}
.side{position:sticky;top:12px;max-height:calc(100vh - 150px);overflow:auto}
.tray{grid-template-columns:repeat(3,minmax(0,1fr))}#build{margin-top:10px}
.navrow{display:flex;align-items:center;gap:12px;position:sticky;bottom:0;background:linear-gradient(transparent,var(--bg) 35%);padding:22px 0 14px;z-index:3}
.navrow .pri{width:auto;margin:0;padding:0 28px}#navHint{flex:1;text-align:center;margin:0}
.sheet{position:fixed;inset:0;background:rgba(0,0,0,.6);z-index:8;display:flex;justify-content:flex-end}.sheet[hidden]{display:none}
.sbox{width:min(540px,100%);height:100%;overflow:auto;background:var(--card);border-left:1px solid var(--line);padding:18px 20px}.shead{display:flex;justify-content:space-between;align-items:center;font-size:18px}.shead button{min-height:36px}
.stage{min-height:320px}.stage video{max-height:72vh}#pickCard .empty{padding:80px 20px}
@media(max-width:900px){.cols2,.cols-clips,.cols-res,.tabs.big{grid-template-columns:1fr}.side{position:static;max-height:none}}
/* ---- v1.8 Layout: ein Raster für alle Schritte, gleiche Kanten, Abstände in 4er-Schritten ---- */
:root{--gap:20px;--pad:22px;--r:16px;--r2:10px;--side:368px;--line:#262b40;--card:#141726;--field:#0c0e18}
body{font-size:15px}
.wrap{max-width:1320px;padding:20px 28px 0}
.top{margin:0 0 20px;padding-bottom:16px;border-bottom:1px solid var(--line)}
.pane{min-height:calc(100vh - 190px)}
.card{border-radius:var(--r);padding:var(--pad);margin:0}
.card h2{font-size:18px;font-weight:650;margin:0 0 14px;letter-spacing:-.2px}
h3{font-size:11.5px;letter-spacing:.09em;margin:22px 0 8px;opacity:.6;font-weight:700}
label{font-size:13px;margin:14px 0 6px}
input[type=text],input[type=number],textarea,select{background:var(--field);border-radius:var(--r2);padding:9px 12px;font-size:15px;min-height:42px}
input[type=range]{width:100%;accent-color:var(--acc);margin:4px 0 0}
button{min-height:42px;border-radius:var(--r2);font-size:15px;padding:0 16px}
button.pri{margin-top:14px}
.btns{gap:8px;margin-top:12px}.row{gap:12px}
.hint{font-size:13px;line-height:1.5}.center{text-align:center}
.lay{display:grid;grid-template-columns:minmax(0,1fr) var(--side);gap:var(--gap);align-items:start}
.lay>.side{position:sticky;top:16px;max-height:calc(100vh - 120px);overflow:auto}
.chead{display:flex;align-items:baseline;gap:14px;flex-wrap:wrap;margin-bottom:6px}.chead h2{margin:0}.chead .hint{margin:0;flex:1}
/* Format */
.hero{max-width:none;margin:4vh 0 0;text-align:left}.hero h2{font-size:28px;margin:0 0 6px}
.tabs.big{gap:var(--gap);margin-top:24px}.tabs.big button{min-height:240px;border-radius:var(--r);padding:28px}
/* Song */
.card.solo{max-width:none}.card.solo .wave{height:180px}
/* Text */
.txtop{display:grid;grid-template-columns:160px 160px minmax(0,1fr);gap:12px;align-items:end}.txtop label{margin-top:0}.txgo .pri{margin:0;min-height:42px}.txgo{min-width:0}.txgo button{width:100%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}@media(max-width:1180px){.txtop{grid-template-columns:minmax(0,1fr) minmax(0,1fr) minmax(0,1.4fr)}}
.tl{position:relative;height:132px;background:var(--field);border:1px solid var(--line);border-radius:var(--r2);overflow:hidden;cursor:pointer;touch-action:none}
.tl canvas{position:absolute;inset:0;width:100%;height:100%}.tlhint{margin-top:8px}
.caps{max-height:min(44vh,420px);overflow:auto;margin:0;gap:6px;position:relative;padding:2px 4px 2px 2px;overscroll-behavior:contain}
.cap{grid-template-columns:38px minmax(0,1fr) 38px;gap:8px}.cap button{min-height:38px}
.cap input[type=text]{min-height:38px;padding:6px 10px}
.side .capPrev{width:min(100%,176px);margin:0 auto;border-radius:12px}
.tray .hint{grid-column:1/-1;margin:0}.tray .clip{cursor:grab}.tray .clip.dragging{opacity:.3}
.tray .clip.dropL{box-shadow:-4px 0 0 var(--acc)}.tray .clip.dropR{box-shadow:4px 0 0 var(--acc)}.ghostDrag{border-radius:10px;overflow:hidden;box-shadow:0 8px 24px #0008}.tray .clip .tag{display:none}.hold .btns .pri{width:auto;margin:0}
.side .fonts{grid-template-columns:repeat(3,1fr)}.fonts button{min-height:64px;font-size:20px}
.hold{margin-top:14px;border:1px solid var(--acc);background:#1d1a0b;border-radius:var(--r);padding:18px}
.holdTop{display:flex;gap:12px;align-items:center}.holdTop .hint{flex:1;margin:0}.holdTop select{width:auto;min-height:36px;padding:4px 8px;font-size:13px}
.holdNow{font:700 26px/1.2 -apple-system,sans-serif;margin:16px 0 4px;min-height:32px}.holdNext{color:var(--mut);font-size:15px;min-height:22px}
.holdBtn{width:100%;min-height:84px;margin-top:14px;font-size:17px;border:2px dashed var(--acc);background:transparent;user-select:none;-webkit-user-select:none}
.holdBtn.on{background:var(--acc);color:#14121f;border-style:solid}
/* Clips */
.search{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:10px;align-items:stretch}
.search textarea{min-height:46px;height:46px;resize:none;padding:11px 14px;line-height:1.4}.search .pri{margin:0;width:auto;min-height:46px;padding:0 24px}
#typeIdeas{margin:10px 0 0}#typeIdeas:empty{display:none}
.srcs{margin-top:10px}.srcrow{display:flex;flex-wrap:wrap;gap:4px 22px}
#pickCard .empty{padding:72px 20px}
#rows{margin-top:6px}
.trow{margin:0;padding:18px 0;border-top:1px solid var(--line);position:relative}.trow:first-child{border-top:0}
.rowhead{display:flex;align-items:center;gap:10px;margin-bottom:10px;flex-wrap:nowrap}
.rowhead b{font-size:16px;white-space:nowrap}.chips.rel{margin:0;flex:1;min-width:0;flex-wrap:nowrap;overflow:hidden}
.rnav{display:flex;align-items:center;gap:6px;flex:none}.rnav button{min-height:34px;min-width:38px;padding:0 10px;font-size:14px}
#remix{width:100%;margin-top:8px;background:transparent}.rnav .ghost{background:transparent}.rnav .ghost.on{border-color:var(--acc);color:var(--acc)}
.rpos{font:500 13px/1 ui-monospace,Menlo,monospace;color:var(--mut);min-width:92px;text-align:center}
.strip{grid-template-columns:repeat(var(--per,4),minmax(0,1fr));gap:10px}
.strip.all{grid-template-columns:repeat(auto-fill,minmax(180px,1fr))}
.ownAdd{display:flex;align-items:center;gap:12px;margin:10px 0 0}.ownAdd .filebtn{margin:0;min-height:36px;padding:0 14px;font-size:14px;flex:none}.ownAdd button{white-space:nowrap;flex:none}
.ownAdd .hint{margin:0}.ownAdd #ownDir{min-height:36px;font-size:14px;padding:0 12px;flex:none;background:transparent}body.dropping::after{content:'Loslassen = als eigene Clips hinzufügen';position:fixed;inset:12px;border:3px dashed var(--acc);border-radius:18px;
 display:flex;align-items:center;justify-content:center;font-size:22px;font-weight:700;background:#0b0a12cc;z-index:200;pointer-events:none}
.clip .ed,.clip .del{position:absolute;top:4px;min-height:28px;min-width:30px;padding:0 6px;font-size:13px;border-radius:7px;background:rgba(0,0,0,.6);border:0}
.clip .ed{left:38px}.clip .del{right:4px}.clip.on .del{right:34px}.clip .del.warn,#ownAll.warn{background:#c0392b;color:#fff}
.clip .f0{position:absolute;left:4px;bottom:4px;min-height:24px;padding:0 6px;font-size:11px;border-radius:7px;background:rgba(0,0,0,.65);border:0;white-space:nowrap}
.clip .f0.on{background:var(--acc);color:#14121f;font-weight:700}
.clip .tagIn{position:absolute;left:4px;right:4px;bottom:4px;font-size:13px;min-height:28px;padding:2px 6px;border-radius:6px}
.moreBtn{aspect-ratio:16/9;min-height:0;border-style:dashed}
.clip{border-radius:10px;border-width:2px}.clip .tag{font-size:11px;left:6px;bottom:6px}
.flash{position:absolute;right:0;bottom:-4px;margin:0;color:var(--acc)}
.tray{grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:10px}
/* Ergebnis */
.stage{min-height:360px;border-radius:var(--r2)}
/* Navigation unten: gleiche Kanten wie der Inhalt */
.navrow{margin-top:var(--gap);padding:16px 0 18px;border-top:1px solid var(--line);background:var(--bg)}
@media(max-width:980px){.lay{grid-template-columns:1fr}.lay>.side{position:static;max-height:none}.txtop{grid-template-columns:1fr 1fr}.txgo{grid-column:1/-1}.tabs.big{grid-template-columns:1fr}}
/* v2.29 – Bericht 19:06: „Layout total Schaden auf dem MacBook“, Startseite „als ob da 9 hinkommen“ */
.tabs.big{grid-template-columns:1fr 1fr!important;gap:var(--gap);margin-top:20px}.tabs.big button{min-height:max(190px,calc((100vh - 330px)/2))}
.recDrop{border:2px dashed var(--line);border-radius:var(--r);min-height:min(46vh,420px);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:12px;text-align:center;padding:24px}
.recDrop em{font-style:normal;font-size:46px;line-height:1}.recDrop b{font-size:20px}.recDrop span{color:var(--mut);max-width:440px}.recDrop .filebtn{width:auto;padding:0 26px}
body.dropping .recDrop{border-color:var(--acc);background:#1c1a0c}
#recDrop[hidden],#recStage[hidden]{display:none}
.recBox{position:relative;margin:0 auto;background:#000;border-radius:10px;overflow:hidden;touch-action:none;user-select:none}
.recBox video{width:100%;height:100%;object-fit:fill;display:block}
.recBox .crop{position:absolute;border:2px solid var(--acc);box-shadow:0 0 0 2000px rgba(5,6,10,.6);cursor:move;overflow:hidden}
.recBox .hdl{position:absolute;right:-2px;bottom:-2px;width:18px;height:18px;background:var(--acc);border-radius:4px 0 6px 0;cursor:nwse-resize}
#recCap{position:absolute;pointer-events:none;height:auto}
/* v2.31 Song-Leiste: Welle der Song-Stelle, Textzeilen, Drop – antippen = Probe startet dort */
.recSong{position:relative;margin-top:10px;height:64px;border-radius:10px;background:#0d1020;overflow:hidden;cursor:pointer;touch-action:none;user-select:none}
.recSong canvas{position:absolute;inset:0;width:100%;height:100%;display:block}
.recSong #recSongT{position:absolute;left:10px;top:7px;font:600 12px/1 system-ui,sans-serif;color:#fff;text-shadow:0 1px 3px #000;pointer-events:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;max-width:calc(100% - 20px)}
.recSong #recSongBar{position:absolute;left:0;top:0;bottom:0;width:0;background:rgba(255,214,0,.13);border-right:2px solid #fff;pointer-events:none}
.recSong .ps{position:absolute;top:0;bottom:0;width:2px;margin-left:-1px;background:var(--acc);pointer-events:none}
.recSong .ps b{position:absolute;top:22px;left:4px;padding:2px 5px;border-radius:4px;background:var(--acc);color:#111;font:700 11px/1 system-ui,sans-serif;white-space:nowrap}
.recSong .ps.r b{left:auto;right:4px}
.recCtl .chip{width:auto;padding:0 12px;min-height:34px;font-size:13px}
/* v2.31 Drittel-Raster im Zuschnitt (wie in der Kamera-App) – beim Ziehen deutlicher */
.recBox .crop::before,.recBox .crop::after{content:'';position:absolute;inset:0;pointer-events:none;opacity:.5;transition:opacity .15s}
.recBox .crop::before{background:linear-gradient(90deg,transparent calc(33.333% - .5px),#fff calc(33.333% - .5px),#fff calc(33.333% + .5px),transparent calc(33.333% + .5px),transparent calc(66.667% - .5px),#fff calc(66.667% - .5px),#fff calc(66.667% + .5px),transparent calc(66.667% + .5px))}
.recBox .crop::after{background:linear-gradient(180deg,transparent calc(33.333% - .5px),#fff calc(33.333% - .5px),#fff calc(33.333% + .5px),transparent calc(33.333% + .5px),transparent calc(66.667% - .5px),#fff calc(66.667% - .5px),#fff calc(66.667% + .5px),transparent calc(66.667% + .5px))}
.recBox.drag .crop::before,.recBox.drag .crop::after{opacity:.9}
.recBox.nogrid .crop::before,.recBox.nogrid .crop::after{opacity:0}
.recStrip{position:relative;height:62px;margin-top:12px;border-radius:10px;background:#05060a center/100% 100% no-repeat;overflow:hidden;touch-action:none;cursor:pointer;user-select:none}
.recStrip .win{position:absolute;top:0;bottom:0;border:3px solid var(--acc);border-radius:9px;box-shadow:0 0 0 2000px rgba(5,6,10,.62);cursor:grab}
.recStrip .win:active{cursor:grabbing}.recStrip .win b{position:absolute;left:6px;bottom:3px;font:600 12px/1 system-ui,sans-serif;color:#fff;text-shadow:0 1px 3px #000;white-space:nowrap}
.recStrip .ph{position:absolute;top:0;bottom:0;width:2px;background:#fff;z-index:2;pointer-events:none}
.recStrip .win::before,.recStrip .win::after{content:'';position:absolute;top:50%;width:4px;height:24px;margin-top:-12px;border-radius:2px;background:var(--acc);box-shadow:0 0 0 1px rgba(0,0,0,.4)}
.recStrip .win::before{left:-4px}.recStrip .win::after{right:-4px}.recStrip.sizing .win{border-style:dashed}
.recCtl{display:flex;gap:8px;align-items:center;margin-top:12px;flex-wrap:wrap}.recCtl button{width:auto;padding:0 16px}
.recBar{display:flex;gap:8px;margin-top:12px}.recBar select{flex:1}.recBar .filebtn{width:auto;padding:0 16px;margin:0}
#p-rec .side h3:first-child{margin-top:0}
#recNew[hidden]{display:none}.recDrop .filebtn{background:var(--acc);color:#111;border-color:var(--acc);font-weight:600;min-height:44px}
@media(max-width:1180px){.stepper{flex-wrap:nowrap;gap:4px}.st{padding:0 10px 0 6px;gap:6px;font-size:13px;white-space:nowrap}.st i{width:22px;height:22px}}
/* v2.35: Kopfzeile bleibt einzeilig (↶ ↷ kamen dazu) – schmaler: Verlauf nur als Symbol, Knöpfe kompakter, Liste bekommt die Höhe */
@media(max-width:1180px){.top{flex-wrap:nowrap;gap:10px}.tools{gap:6px}.tools button{padding:0 9px}#btnRecent .tx{display:none}.undoGrp{margin-right:2px}.undoGrp button{min-width:36px;padding:0 7px!important}}
@media(max-width:1060px){.brand .ver{display:none}.st{padding:0 8px 0 5px}}
@media(max-width:640px){.tabs.big{grid-template-columns:1fr!important}}

/* ===== v2.31 Feinschliff – Bericht 14.12. 21:01: „tight wie von 'nem Graphic Designer“ =====
   Regeln: ein 4er-Raster für Abstände, eine Höhe für Knöpfe in einer Reihe (40 px), eine Schriftskala (12/13/15/17/24/30),
   gleiche Formensprache für Icons (Umriss-Rahmen statt gemischter Emojis), ruhige Flächen, Akzentfarbe nur für „aktiv“. */
:root{--h-btn:40px}
.hero h2{font-size:30px;letter-spacing:-.01em;margin:8px 0 0}
.tabs.big{grid-template-columns:repeat(3,minmax(0,1fr))!important;gap:var(--gap);margin-top:24px}
.tabs.big button{min-height:max(300px,calc(100vh - 330px));padding:32px;justify-content:flex-end;gap:12px;position:relative;transition:border-color .15s,background .15s,transform .15s}
.tabs.big button:hover{border-color:#4a5070;transform:translateY(-2px)}
.tabs.big button.on{border-color:var(--acc);background:linear-gradient(180deg,#221f0c,#171a28)}
.tabs.big em.fr{position:absolute;left:0;right:0;top:0;bottom:46%;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:10px;font-size:0}
.tabs.big em.fr i{display:block;width:var(--w);height:var(--h);border:2px solid var(--acc);border-radius:6px;position:relative}
.tabs.big em.fr i.sq{border-style:solid;opacity:.55}
.tabs.big em.fr u{position:absolute;left:18%;right:18%;bottom:22%;height:3px;border-radius:2px;background:var(--acc);opacity:.8}
.tabs.big em.fr u.sub{bottom:12%;left:26%;right:26%}
.tabs.big b{font-size:24px;letter-spacing:-.01em}.tabs.big span{font-size:15px;line-height:1.45;color:var(--mut);max-width:34ch;min-height:4.35em}
.tabs.big small{font-size:12px;letter-spacing:.04em;text-transform:uppercase;color:#6f7694;font-weight:600;margin-top:4px}
.tabs.big em.fr{position:static;flex:1;min-height:110px;align-self:stretch}.tabs.big span{min-height:0}
.tabs.big em.fr i{transition:width .22s ease,height .22s ease}
/* v2.41 Schnittplatz: Quelle + Timeline */
.recBox .crop .h{position:absolute;width:14px;height:14px;background:var(--acc);border-radius:3px;z-index:3;box-shadow:0 0 0 1px rgba(0,0,0,.4)}
.recBox .crop .h.nw{left:-7px;top:-7px;cursor:nwse-resize}.recBox .crop .h.ne{right:-7px;top:-7px;cursor:nesw-resize}.recBox .crop .h.se{right:-7px;bottom:-7px;cursor:nwse-resize}.recBox .crop .h.sw{left:-7px;bottom:-7px;cursor:nesw-resize}
.recBox .crop .h.n,.recBox .crop .h.s{left:50%;margin-left:-14px;width:28px;height:8px;cursor:ns-resize}.recBox .crop .h.n{top:-4px}.recBox .crop .h.s{bottom:-4px}
.recBox .crop .h.e,.recBox .crop .h.w{top:50%;margin-top:-14px;width:8px;height:28px;cursor:ew-resize}.recBox .crop .h.e{right:-4px}.recBox .crop .h.w{left:-4px}
.recBox .crop{overflow:visible}
.recDialR{display:flex;align-items:center;gap:6px}.recDialR canvas{flex:1;min-width:0;height:44px;cursor:ew-resize;touch-action:none}.recDialR .chip{flex:none;width:32px!important;min-height:32px!important;height:32px;padding:0!important;margin:0}
.recDeg{cursor:pointer;font-variant-numeric:tabular-nums}
.recTag{position:absolute;left:10px;top:10px;padding:3px 8px;border-radius:6px;background:rgba(0,0,0,.6);color:#fff;font:600 12px/1.2 system-ui,sans-serif;pointer-events:none;z-index:4}.recTag:empty{display:none}
.recGridB{position:absolute;right:8px;top:8px;z-index:4;width:30px!important;height:30px!important;min-height:0!important;padding:0!important;border-radius:8px;background:rgba(0,0,0,.55);color:#fff;font-size:15px;border:1px solid rgba(255,255,255,.2)}.recGridB.on{color:var(--acc);border-color:var(--acc)}
.recTl{position:relative;height:166px;margin-top:10px;border-radius:8px;background:#0b0d18;touch-action:none;user-select:none;-webkit-user-select:none;overflow:hidden}
.recTl canvas{position:absolute;left:0;top:0;width:100%;height:166px;display:block}
.recTl .ph{position:absolute;top:0;bottom:0;width:2px;margin-left:-1px;background:#fff;box-shadow:0 0 0 1px rgba(0,0,0,.5);pointer-events:none;z-index:5}
.recTl .ph::before{content:'';position:absolute;top:0;left:-6px;width:14px;height:11px;background:#fff;clip-path:polygon(0 0,100% 0,100% 45%,50% 100%,0 45%)}
.recTl .rz{position:absolute;top:36px;bottom:0;width:0;border-left:2px dashed #ff5a6e;margin-left:-1px;pointer-events:none;z-index:6}
.recSb{position:relative;height:10px;margin:5px 0 0 30px;border-radius:5px;background:#12152a;touch-action:none;cursor:pointer}
.recSb i{position:absolute;top:0;bottom:0;min-width:24px;border-radius:5px;background:#3d4468;cursor:grab}.recSb i:hover{background:#525a86}
.recSb i::before,.recSb i::after{content:'';position:absolute;top:0;width:10px;height:10px;border-radius:50%;background:#8a92bd;cursor:ew-resize}.recSb i::before{left:0}.recSb i::after{right:0}
.recShelf{display:flex;align-items:center;gap:10px;margin-top:10px}.recShelf[hidden]{display:none}.recShelf>b{flex:none;font:600 11px/1.2 system-ui,sans-serif;color:var(--mut)}
#recShelfB{display:flex;gap:6px;overflow-x:auto;flex:1;min-width:0;scrollbar-width:none}
.recShelf .sx{position:relative;flex:none;width:64px;height:36px;border-radius:6px;overflow:hidden;border:1px solid #3a4160;background:#1c2134;cursor:grab;touch-action:none}.recShelf .sx:hover{border-color:var(--acc)}
.recShelf .sx canvas{width:100%;height:100%;display:block}.recShelf .sx b{position:absolute;left:4px;bottom:3px;font:700 10px/1 system-ui,sans-serif;color:#fff;text-shadow:0 1px 3px #000,0 0 2px #000}
.recBox #recVid2{position:absolute;inset:0;opacity:0;pointer-events:none}
.recTools{display:inline-flex;gap:0}.recTools .chip:first-child{border-radius:10px 0 0 10px}.recTools .chip:last-child{border-radius:0 10px 10px 0;margin-left:-1px}
.recCtl{position:relative}.recCtl .chip.zq{padding:0 10px;min-width:38px;justify-content:center}#recZo{margin-left:auto}.recCtl .recTools .chip.on{background:var(--acc);color:#111;border-color:var(--acc)}
.recKeyBox{position:absolute;right:0;bottom:calc(100% + 8px);z-index:20;display:grid;grid-template-columns:auto auto;gap:7px 14px;padding:14px 16px;border-radius:12px;background:#1b1f33;border:1px solid var(--line);box-shadow:0 12px 40px rgba(0,0,0,.6);font-size:13px;color:var(--mut)}.recKeyBox[hidden]{display:none}.recKeyBox b{color:var(--ink);white-space:nowrap}
#recGhost{position:fixed;z-index:9999;padding:5px 9px;border-radius:7px;background:var(--acc);color:#111;font:700 12px/1.2 system-ui,sans-serif;pointer-events:none;box-shadow:0 6px 20px rgba(0,0,0,.5)}
.recCtl .rtime{font:600 13px/1 ui-monospace,Menlo,monospace;color:var(--mut);min-width:96px}
#recPlay{min-width:52px;font-size:16px}
.stage .empty .jobX{display:block;margin:14px auto 0;width:auto;padding:0 16px}
.recBox .crop #recFxImg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;z-index:1;pointer-events:none}
.recBox .crop #recCap{z-index:2}
#recFxSeg{grid-template-columns:repeat(3,1fr)}
.fxFor{font-weight:600;color:var(--acc);text-transform:none;letter-spacing:0}
.fxcols{display:flex;gap:8px;margin:8px 0 2px}.fxcols .fxc{width:28px!important;height:28px!important;min-height:0!important;padding:0!important;border-radius:50%;border:2px solid rgba(255,255,255,.25);color:#fff;font-size:13px;cursor:pointer}
.fxcols .fxc.on{border-color:#fff;box-shadow:0 0 0 2px var(--acc)}
#recFxHard{margin-top:8px}.fxall{margin-top:8px;width:100%}
#recFxSeg button{font-size:13px;padding:0 4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.st3 img.fillT{object-fit:cover;object-position:50% 50%;width:100%;height:56px;max-height:56px}
.styles3 .psep{grid-column:1/-1;font-size:12px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--mut);margin:8px 0 0}
.tabs.big em.fr u.l2{bottom:calc(22% + 9px);left:28%;right:28%;opacity:.45}
.tabs.big em.fr s{text-decoration:none;font-size:13px;font-weight:600;letter-spacing:.04em;text-transform:uppercase;color:var(--acc);opacity:.85;margin-top:6px}
.tabs.big .vfmts{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px;max-width:none;width:100%;min-height:0;margin-top:4px;color:inherit}
.tabs.big .vfmts .vf{display:flex;flex-direction:column;align-items:center;justify-content:flex-end;gap:5px;min-height:0;max-width:none;padding:10px 2px 8px;border:1px solid var(--line);border-radius:10px;background:rgba(255,255,255,.02);line-height:1;transition:border-color .15s,background .15s}
.tabs.big .vfmts .vf i{display:block;border:1.5px solid #8a90ad;border-radius:3px;margin-bottom:3px;transition:border-color .15s}
.tabs.big .vfmts .vf b{font-size:12px;font-weight:600;color:var(--ink);letter-spacing:0}
.tabs.big .vfmts .vf small{font-size:11px;margin:0;letter-spacing:0;text-transform:none;font-weight:500;color:var(--mut)}
.tabs.big .vfmts .vf:hover{border-color:#6a7090;background:rgba(255,255,255,.05)}.tabs.big .vfmts .vf:hover i{border-color:var(--ink)}
.tabs.big .vfmts .vf.on{border-color:var(--acc);background:rgba(255,214,0,.08)}.tabs.big .vfmts .vf.on i{border-color:var(--acc);background:rgba(255,214,0,.15)}
.tabs.big .vfmts .vf.on b{color:var(--acc)}
@media(max-width:1180px){.tabs.big .vfmts{gap:4px}.tabs.big .vfmts .vf{padding:8px 0 7px}.tabs.big .vfmts .vf b{display:none}}
@media(max-height:820px){.tabs.big em.fr{min-height:0}.tabs.big em.fr i{transform:scale(.72)}.tabs.big em.fr s{margin-top:-8px}}
@media(max-width:900px){.tabs.big{grid-template-columns:1fr!important}.tabs.big button{min-height:200px}}
/* Bild-Schritt: eine Reihe, eine Höhe */
.recCtl{gap:8px;align-items:center}.recCtl button,.recCtl .chip{min-height:var(--h-btn);height:var(--h-btn);margin:0;width:auto;flex:none;font-size:14px;font-weight:600;padding:0 14px;border-radius:10px;display:inline-flex;align-items:center;gap:6px}
.recCtl .chip.on{border-color:var(--acc);color:var(--acc)}
.recCtl #recSync{margin-left:auto}@media(max-width:1300px){.recCtl #recSync{margin-left:0}}
.recCtl .hint{flex-basis:100%;margin:0;min-height:18px}

/* ===== v2.33 App-Gerüst – Nachricht 15.12.: „Layout so komisch, dass man dämlich scrollen muss, null responsive und intuitiv – wir haben
   bald 2027, das geht eleganter, auf App-Standard“. Prinzip wie Schnitt-Apps: feste Fensterhöhe, oben Leiste, Mitte Arbeitsfläche,
   rechts Einstellungen (Inspector), unten EINE Aktionsleiste. Die Seite scrollt nie – nur Listen scrollen in sich. ===== */
.btns.tbar{display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin:10px 0 8px}.btns.tbar button{width:auto;margin:0;min-height:40px;padding:0 14px;font-size:14px}
.btns.tbar .tsp{flex:1}.btns.tbar .chk{margin:0}label.inl{margin:0;font-size:12px;color:var(--mut);white-space:nowrap}
select.sm{width:auto;min-height:40px;padding:0 30px 0 12px;font-size:14px}
button.pri2{border-color:var(--acc);color:var(--acc);background:transparent}
.hint{font-size:12px;line-height:1.45}
.tlhint{margin:6px 0 0}
.side h3{margin:18px 0 8px}.side h3:first-child{margin-top:0}
.side .capYV,.side h3 .capYV{font-weight:600;color:var(--ink)}
@media (min-width:981px) and (min-height:600px){
 html,body{height:100%;overflow:hidden}
 .wrap{height:100vh;box-sizing:border-box;display:flex;flex-direction:column;padding:14px 28px 0;max-width:1440px}
 .top{flex:none;margin-bottom:14px;padding-bottom:12px}
 .pane:not([hidden]){flex:1;min-height:0;display:flex;flex-direction:column}
 #textCard{flex:1;min-height:0;display:flex;flex-direction:column}
 .pane .lay{flex:1;min-height:0;align-items:stretch}
 .lay>.card{margin:0;min-height:0;overflow:auto;overscroll-behavior:contain}
 .lay>.side{position:static;max-height:none}
 .navrow{flex:none;position:static;margin:12px 0 0;padding:12px 0 14px;background:transparent}
 /* Song: Karte mittig in der Höhe, Welle wächst mit */
 #p-song{justify-content:center}#p-song .card.solo{width:100%;max-width:1100px;margin:0 auto;overflow:auto}
 #p-song .card.solo .wave{height:clamp(140px,28vh,260px)}
 /* Text: Werkzeuge oben fest, die Zeilen-Liste nimmt den Rest und scrollt allein */
 #p-text .card.main{display:flex;flex-direction:column;overflow:hidden}
 #p-text .card.main>*{flex:none}
 /* v2.35: „#p-text .card.main>*{flex:none}“ ist spezifischer als „#p-text .caps“ → die Liste wuchs auf volle Höhe, die Karte schnitt ab,
    nichts scrollte (Bericht 18:54). Deshalb hier mit demselben Gewicht + min-height:0. */
 #p-text .card.main>.caps{flex:1 1 0;max-height:none;min-height:90px;margin-top:2px;overflow-y:auto}
 #p-text .tl{height:clamp(104px,16vh,150px)}
 #p-text .side .capPrev{width:auto;height:min(34vh,320px);max-width:100%;margin:0 auto}
 /* Clips: Suche oben, Reihen scrollen */
 #pickCard{display:flex;flex-direction:column}#pickCard>*{flex:none}#pickBody{flex:1 1 auto;min-height:0;overflow:auto}
 /* Ergebnis: Video füllt die Fläche */
 #resCard{display:flex;flex-direction:column;overflow:hidden}#resCard>*{flex:none}
 #resCard .stage{flex:1 1 auto;min-height:200px}.stage video{max-height:100%;max-width:100%;height:100%;object-fit:contain}
 #logBox[open] #log{max-height:18vh;overflow:auto}
 /* Startseite: drei Kacheln füllen die Höhe */
 #p-format .hero{flex:1;display:flex;flex-direction:column;margin:0}#p-format .tabs.big{flex:1;min-height:0;margin-top:20px}
 #p-format .tabs.big button{min-height:0;height:100%}
 /* Mini Bild-Schritt: Video wird so groß, wie Platz ist (recLayout rechnet nach) */
 #p-rec .card.main{display:flex;flex-direction:column}#p-rec .recDrop{flex:1;min-height:0}
}
#build{display:none}   /* v2.33: gebaut wird über den Hauptknopf unten rechts */
.chead .recBar{margin:0 0 0 auto;display:flex;gap:8px}.chead .recBar select{width:auto;min-height:36px;font-size:13px;padding:0 30px 0 10px}
.chead .recBar .filebtn{min-height:36px;font-size:13px;padding:0 12px;margin:0;display:inline-flex;align-items:center}
.recCtl{flex-wrap:nowrap}.recCtl .hint:empty{display:none}.recCtl .hint{flex:1 1 0;flex-basis:0;min-width:0;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#p-text .side .seg button{min-height:40px;font-size:13px}
@media (min-width:981px) and (min-height:600px) and (max-height:820px){
 .top{margin-bottom:10px;padding-bottom:10px}.card{padding:16px 18px}.navrow{padding:8px 0 10px;margin-top:8px}
 #p-text .tlhint{display:none}
 #p-text #tapHint{display:none}   /* v2.35: kleine Fenster – Platz für die Zeilen */
 #p-text .txgo button{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
}
/* v2.48 Mittig: gemessen mit v248/ctr.py (Tinte im Knopf gegen Knopf-Mitte) */
@media(min-width:981px){.top{display:grid;grid-template-columns:minmax(max-content,1fr) auto minmax(max-content,1fr)}.top .tools{justify-self:end}}
.st,.st.done{padding:0 11px 0 9px}.st i{flex:none;line-height:1}
.seg{gap:4px;padding:4px;border-radius:12px;background:#0f1220;overflow:visible}
.seg button,.seg button+button{border:0;border-radius:8px;min-height:44px;min-width:0;width:100%;margin:0;padding:4px 6px;color:var(--ink);transition:background .12s}
.seg button:hover:not(.on){background:rgba(255,255,255,.05)}
.fxseg button{font-size:14px;white-space:nowrap}
#recFmt button:last-child{grid-column:1/-1;min-height:36px}
.recSvg{display:block;margin:0 auto}
.recDialR .chip,.recGridB{display:flex;align-items:center;justify-content:center;line-height:1}
#p-song .row{align-items:center}#p-song .row .filebtn{margin:0;min-height:44px}#p-song .row select{min-height:44px;margin:0}
#p-song .ownSnd{padding:0;border:0;display:grid;grid-template-columns:1fr 1fr;gap:12px;margin:12px 0 4px}#p-song .ownSnd button,#p-song .ownSnd .filebtn{width:100%;min-height:44px;font-size:15px}
.tabs.big button{gap:0}.tabs.big b{margin-top:14px}.tabs.big button>span{margin-top:6px}.tabs.big .vf b{margin-top:0}
.tabs.big .vfmts,.tabs.big .vfgap{order:-1;margin:0;height:76px;min-height:76px}.tabs.big em.fr{order:-2}.tabs.big .vfgap{display:block;width:100%}
.tabs.big .vfmts .vf{padding:0;gap:0;justify-content:center}.tabs.big .vfmts .vf .bx{display:flex;align-items:center;justify-content:center;height:30px;margin-bottom:5px}.tabs.big .vfmts .vf i{margin:0}.tabs.big .vfmts .vf small{margin-top:4px}
.tabs.big em.fr{position:relative}.tabs.big em.fr s{position:absolute;left:0;right:0;text-align:center;top:calc(50% + 66px);margin:0}
.styles3 .st3{flex:1;height:auto;min-height:50px}.styles3 button{gap:4px;padding:8px 4px 9px}
@media(max-width:900px){.tabs.big .vfgap{display:none}}
@media(max-width:1300px){.recCtl .hint:not(:empty){position:absolute;left:0;bottom:calc(100% + 6px);flex:none;max-width:100%;padding:4px 10px;border-radius:8px;background:rgba(11,12,18,.88);z-index:5;pointer-events:none}}
</style></head><body><div class="wrap">
<header class="top"><div class="brand"><span class="logo">Re<i>el</i>ation</span> <span class="ver" id="ver">v__VERSION__</span><button type="button" class="updb" id="updBtn" hidden></button></div><nav class="stepper" id="stepper"></nav>
<div class="tools"><span class="undoGrp"><button type="button" id="undoB" title="Rückgängig (⌘Z)" aria-label="Rückgängig" disabled>↶</button><button type="button" id="redoB" title="Wiederholen (⇧⌘Z)" aria-label="Wiederholen" disabled>↷</button></span><button type="button" id="btnRecent" title="Deine letzten Videos">🕘<span class="tx"> Verlauf</span></button><button type="button" id="btnStats" title="Statistik: Zahlen deiner gesendeten Videos (Screenshots reinziehen)">📊</button><button type="button" id="btnLearn" title="Was ich über dich gelernt habe">🧠</button><button type="button" id="btnSettings" title="Einstellungen">⚙️</button></div></header>

<section class="pane" id="p-format"><div class="hero">
<h2>Was für ein Video machst du?</h2>
<div class="tabs big" id="tabs">
<button type="button" data-t="squash"><em class="fr"><i style="--w:150px;--h:32px"></i></em><b>Squash</b><span>Stock-Clips im Takt, flach gestaucht.</span><span class="vfgap"></span></button>
<button type="button" data-t="text"><em class="fr"><i id="vfIcon" style="--w:56px;--h:100px"><u></u><u class="l2"></u></i><s id="vfCap">Reel · 9:16</s></em><b>Video + Text</b><span>Stock-Clips im Takt, dein Text drauf.</span><span class="vfmts" id="vfmts"></span></button>
<button type="button" data-t="mini"><em class="fr"><i style="--w:90px;--h:72px"><u class="sub"></u></i></em><b>Mini-Musikvideo</b><span>Dein Video, dein Song, Untertitel.</span><span class="vfgap"></span></button></div></div></section>

<section class="pane" id="p-rec" hidden><div class="lay">
<div class="card main"><div class="chead"><h2>Dein Video</h2><span class="hint" id="recInfo"></span><div class="recBar"><select id="recLib"><option value="">Frühere Aufnahme …</option></select><label class="filebtn" id="recNew" hidden>Anderes Video<input type="file" id="fRec2" accept="video/*,.mov,.mp4,.m4v"></label></div></div>
<div class="recDrop" id="recDrop"><em>🎬</em><b>Video hier reinziehen</b><span id="recWait">ProRes, 4K, iPhone</span>
<div class="recPick"><button type="button" id="recLastB" hidden></button><label class="filebtn pri">Video wählen<input type="file" id="fRec" accept="video/*,.mov,.mp4,.m4v"></label></div></div>
<div id="recStage" hidden><div class="recBox" id="recBox"><video id="recVid" muted playsinline preload="auto"></video><video id="recVid2" muted playsinline preload="auto"></video>
<div class="crop" id="recCrop"><img id="recFxImg" alt="" hidden><img id="recCap" alt="" hidden><i class="h nw" data-h="nw"></i><i class="h n" data-h="n"></i><i class="h ne" data-h="ne"></i><i class="h e" data-h="e"></i><i class="h se" data-h="se"></i><i class="h s" data-h="s"></i><i class="h sw" data-h="sw"></i><i class="h w" data-h="w"></i></div>
<span class="recTag" id="recTag"></span><button type="button" class="recGridB" id="recGrid" title="Drittel-Raster an/aus"><svg class="recSvg" width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5"><rect x="1" y="1" width="14" height="14" rx="2"/><path d="M5.7 1v14M10.3 1v14M1 5.7h14M1 10.3h14"/></svg></button></div>
<div class="recCtl"><button type="button" class="pri" id="recPlay" title="Abspielen (Leertaste)"><svg class="recSvg" width="14" height="16" viewBox="0 0 14 16"><path d="M1.5 1.2v13.6L13.3 8z" fill="currentColor"/></svg></button><span class="rtime" id="recTime"></span>
<span class="recTools"><button type="button" class="chip on" id="recToolV" title="Auswählen + ziehen (V)" aria-label="Auswahl"><svg viewBox="0 0 16 16" width="16" height="16"><path d="M4 1.5v12l3-3 2 4.3 1.9-.9-2-4.1h4.1z" fill="currentColor"/></svg></button><button type="button" class="chip" id="recToolC" title="Klinge: Klick ins Stück schneidet dort (C)" aria-label="Klinge"><svg viewBox="0 0 16 16" width="16" height="16"><path d="M10.5 1 15 5.5 7 13.5 2.5 9z" fill="currentColor"/><path d="M1.5 10.5 5.5 14.5" stroke="currentColor" stroke-width="1.6"/></svg></button></span>
<button type="button" class="chip" id="recSplit" title="Am Spielkopf schneiden (S oder ⌘K)">✂ Schneiden</button><button type="button" class="chip" id="recDel" title="Ausgewähltes Stück raus, der Rest rückt nach (⌫)">🗑</button><span class="hint" id="recMsg"></span>
<button type="button" class="chip zq" id="recZo" title="Rauszoomen (−)">−</button><button type="button" class="chip zq" id="recZf" title="Alles / Song-Länge zeigen (0)">⤢</button><button type="button" class="chip zq" id="recZi" title="Reinzoomen (+)">＋</button><button type="button" class="chip zq" id="recKeys" title="Tasten">⌨</button><button type="button" class="chip zq" id="recReset" title="Von vorn anfangen">↺</button>
<div class="recKeyBox" id="recKeyBox" hidden><b>S</b><span>am Spielkopf schneiden</span><b>C / V</b><span>Klinge / Auswahl</span><b>⌫</b><span>Stück raus, Rest rückt nach</span><b>Q / W</b><span>links / rechts vom Spielkopf weg</span><b>⌘X ⌘C ⌘V</b><span>ausschneiden, kopieren, einfügen</span><b>⌥ + ziehen</b><span>Stück verdoppeln</span><b>← →</b><span>1 Bild (⇧ 1 s)</span><b>↑ ↓</b><span>zum Schnitt davor / danach</span><b>+ − 0</b><span>Zoom</span><b>⌘Z</b><span>zurück</span></div></div>
<div class="recTl" id="recTl"><canvas id="recCv"></canvas><i class="ph" id="recTlPh"></i><i class="rz" id="recRz" hidden></i></div>
<div class="recSb" id="recSb"><i id="recSbT"></i></div>
<div class="recShelf" id="recShelf" hidden><b>Raus&shy;geschnitten</b><div id="recShelfB"></div></div></div>
</div>
<aside class="card side">
<h3>Zuschnitt</h3><div class="seg" id="recFmt"><button type="button" data-v="54">5:4</button><button type="button" data-v="169">16:9</button><button type="button" data-v="239">2,39:1</button>
<button type="button" data-v="45">4:5</button><button type="button" data-v="11">1:1</button><button type="button" data-v="916">9:16</button>
<button type="button" data-v="frei" style="grid-column:1/-1">Frei</button></div>
<h3>Drehen <b class="fxFor recDeg" id="recDeg" title="Zurück auf 0°">0°</b></h3><div class="recDialR"><button type="button" class="chip" id="recRm" aria-label="Halbes Grad nach links">−</button><canvas id="recDial"></canvas><button type="button" class="chip" id="recRp" aria-label="Halbes Grad nach rechts">＋</button></div>
<h3>Untertitel-Höhe <b class="capYV">±0</b></h3><input type="range" id="recCapY" class="capYr" min="-15" max="15" step="0.5" value="0" title="Doppelklick = zurück auf 0">
<h3>Bewegung</h3><div class="seg seg3" id="recMove"><button type="button" data-v="aus">Aus</button><button type="button" data-v="rein">Rein</button><button type="button" data-v="raus">Raus</button></div>
<h3>Farben</h3><div class="seg seg2" id="recGrade"><button type="button" data-v="original">Original</button><button type="button" data-v="kino">Kino</button></div>
<h3>Effekt <b class="fxFor" id="recFxFor"></b></h3><div class="seg fxseg" id="recFxSeg"><button type="button" data-v="aus">Aus</button><button type="button" data-v="leuchten">Leuchten</button><button type="button" data-v="partikel">Glitzer</button><button type="button" data-v="waerme">Wärmebild</button><button type="button" data-v="echo">Nachzieher</button><button type="button" data-v="strahlen">Strahlen</button></div>
<div class="fxcols" id="recFxCol" hidden></div>
<div class="seg seg2" id="recFxHard" hidden><button type="button" data-v="weich">Weicher Übergang</button><button type="button" data-v="hart">Harter Übergang</button></div>
<button type="button" class="chip fxall" id="recFxAll" hidden>Auf alle Stücke</button>

</aside></div></section>

<section class="pane" id="p-song" hidden><div class="card main solo">
<h2>Song &amp; Ausschnitt</h2>
<div class="row"><div><select id="songLib"><option value="">Song aus deiner Bibliothek wählen …</option></select></div>
<div><label class="filebtn">+ Neuen Song laden<input type="file" id="fSong" accept="audio/*,.mp3,.wav,.m4a,.aac,.flac,.aif,.aiff"></label></div></div>
<div class="ownSnd" id="ownSnd" hidden><button type="button" id="ownSndB">🎥 Ton aus dem Video</button><label class="filebtn">Anderes Video<input type="file" id="fRecA" accept="video/*,.mov,.mp4,.m4v"></label></div>
<p class="hint" id="songWait"></p>
<div id="songUI" hidden>
<div class="wave"><canvas id="wave"></canvas></div>
<p class="info" id="songInfo"></p>
<div class="btns"><button id="sPlay">▶ Ausschnitt anhören</button><button id="sClear">Entfernen</button></div>
</div></div></section>

<section class="pane" id="p-text" hidden><div id="textCard"><div class="lay">
<div class="card main"><div class="chead"><h2>Text</h2><span class="hint" id="txMsg"></span></div>
<div class="txtop"><div><label for="lang">Sprache</label><select id="lang"><option value="de">Deutsch</option><option value="en">Englisch</option><option value="">Automatisch</option></select></div>
<div><label for="quality">Erkennung</label><select id="quality"><option value="best">Sehr genau</option><option value="fast">Schnell</option></select></div>
<div class="txgo"><button class="pri" id="txGo">🎤 Text aus dem Ausschnitt erkennen</button></div></div>
<details class="help"><summary>Songtext einfügen (optional)</summary>
<textarea id="lyrics" placeholder="Einfach den kompletten Songtext reinkopieren. Die passende Stelle findet er selbst und übernimmt deine Schreibweise und Zeilenumbrüche."></textarea></details>
<div class="tl" id="tl" title="Ziehen = verschieben · Ränder = Anfang/Ende · Klick = ab da abspielen · Doppelklick = ganze Zeile"><canvas id="tlc"></canvas></div>

<div class="btns tbar"><button id="capPlay">▶ Mit Text anhören</button><button id="capAdd">+ Zeile</button>
<span class="tsp"></span><label class="inl" for="wpc" title="Wie viel Text pro Einblendung, wenn er neu aufteilt">Pro Einblendung</label><select id="wpc" class="sm"><option value="1">1 Wort</option><option value="2">2 Wörter</option><option value="3">3 Wörter</option><option value="4">4 Wörter</option><option value="6" selected>Zweizeilig</option></select>
<label class="chk"><input type="checkbox" id="showTimes" onchange="document.getElementById('caps').classList.toggle('times',this.checked)"> Zeiten</label></div>
<div class="caps" id="caps"></div>
</div>
<aside class="card side"><div class="capPrev" id="capPrev"><span id="capPrevT"></span><svg width="0" height="0" style="position:absolute" aria-hidden="true"><filter id="rgPix" x="0" y="0" width="1" height="1"><feFlood x="0" y="0" width="1" height="1" flood-color="#fff"/><feComposite id="rgPixC" width="4" height="4"/><feTile result="t"/><feComposite in="SourceGraphic" in2="t" operator="in"/><feMorphology id="rgPixM" operator="dilate" radius="1"/></filter></svg></div>
<h3>Stil</h3><div class="styles3" id="presets"></div>
<div class="fonts" id="fonts" style="display:none"></div><select id="capLook" hidden><option value="film">Untertitel</option><option value="filmgelb">Kursiv gelb</option><option value="filmclean">Clean</option><option value="filmbox">Kasten</option><option value="filmmono">Schreibmaschine</option><option value="soft">Blocksatz</option><option value="marker">Marker</option><option value="copy">Kopierer</option><option value="crt">Röhre</option><option value="plakat">Plakat</option><option value="sticker">Sticker</option><option value="gotik">Gotik</option><option value="mix">Mix</option><option value="fill">Vollschreiben</option><option value="streu">Collage</option><option value="digital">Digital</option></select>
<label class="chk" title="Je zwei deiner Zeilen als eine Einblendung – die zweite Zeile kommt dazu, wenn du sie rappst"><input type="checkbox" id="capPair"> Zwei Zeilen zusammen</label>
<div id="capAccBox" hidden><label>Farbe der Schreibschrift</label><div class="seg accSeg" id="capAccSeg"><button type="button" data-v="rot" title="Rot"><i style="background:#ff2a3a"></i></button><button type="button" data-v="pink" title="Pink"><i style="background:#ff3cf0"></i></button><button type="button" data-v="gelb" title="Gelb"><i style="background:#ffd400"></i></button><button type="button" data-v="cyan" title="Cyan"><i style="background:#3fe0ff"></i></button><button type="button" data-v="wechsel" title="Jede Zeile eine andere Farbe">Wechsel</button></div></div>
<details class="more" id="capMore"><summary>Anpassen <small>Anzeige · Farbe · Größe · Höhe</small></summary>
<label>Anzeige</label><div class="seg" id="capAnimSeg"><button type="button" data-v="aus" title="Ganze Zeile auf einmal">Ganz</button><button type="button" data-v="wort" title="Wort für Wort, wie gesungen">Wort</button><button type="button" data-v="tippen" title="Buchstabe für Buchstabe, wie getippt">Tippen</button><button type="button" data-v="pop" title="Zeile springt rein">Pop</button><button type="button" data-v="flacker" title="Flackert wie eine Röhre">Flackern</button></div>
<label>Farbe</label><div class="seg" id="capColSeg"><button type="button" data-v="auto" title="Pro Zeile Weiß oder Schwarz – was auf dem Bild darunter besser lesbar ist">Auto</button><button type="button" data-v="weiss">Weiß</button><button type="button" data-v="schwarz">Schwarz</button></div>
<select id="capColor" hidden><option value="auto">Auto</option><option value="weiss">Weiß</option><option value="schwarz">Schwarz</option></select><input type="color" id="capCustom" value="#ff3cf0" hidden>
<div class="row"><div><label for="capSize">Größe <b id="capSizeV">100</b> %</label><input type="range" id="capSize" min="50" max="200" step="5" value="100"></div>
<div><label for="capPos">Position</label><select id="capPos"><option value="mitte">Mitte</option><option value="unten">Unten</option><option value="oben">Oben</option><option value="untertitel">Ganz unten (Untertitel)</option></select></div></div>
<label for="capY" title="Doppelklick = zurück auf 0">Höhe <b class="capYV">±0</b></label><input type="range" id="capY" class="capYr" min="-15" max="15" step="0.5" value="0">
<label for="capContrast">Lesbarkeit</label><select id="capContrast" title="Auto misst den Hintergrund unter jeder Zeile und legt nur dort einen Schatten drunter, wo es nötig ist"><option value="auto">Auto</option><option value="stark">Schatten</option><option value="aus">Aus</option></select>
<label for="capShift">Alles verschieben <b id="capShiftV">0.00 s</b></label><input type="range" id="capShift" min="-0.6" max="0.6" step="0.05" value="0">
<select id="capAnim" hidden><option value="aus">Ganz</option><option value="wort">Wort für Wort</option><option value="tippen">Tippen</option><option value="pop">Pop</option><option value="flacker">Flackern</option></select>
<label class="chk"><input type="checkbox" id="capUpper"> GROSSBUCHSTABEN (Blocksatz)</label></details></aside>
</div></div></section>

<section class="pane" id="p-clips" hidden><div class="lay">
<div class="card main" id="pickCard"><div class="search"><textarea id="terms" rows="1" placeholder="Wonach suchen? Englisch findet mehr · Enter = suchen"></textarea><button class="pri" id="find">🔎 Suchen</button></div>
<div class="chips" id="typeIdeas"></div>
<details class="help srcs"><summary>Quellen</summary><div class="srcrow">
<label class="chk"><input type="checkbox" id="pixabay" checked> Pixabay</label>
<label class="chk"><input type="checkbox" id="pexels" checked> Pexels (mit Schlüssel)</label>
<label class="chk"><input type="checkbox" id="archive" checked> Internet Archive (alte Filme)</label>
<label class="chk"><input type="checkbox" id="wikimedia" checked> Wikimedia Commons</label></div></details>
<div class="ownAdd"><label class="filebtn" id="ownBtn">📁 Eigene Videos hinzufügen<input type="file" id="fOwn" accept="video/*,.mp4,.mov,.m4v,.webm,.mkv" multiple></label><button type="button" class="ghost" id="ownRe" title="Ordner jetzt neu einlesen">↻ Neu laden</button><button type="button" class="ghost" id="ownDir" title="Ordner im Finder öffnen">Ordner öffnen</button><button type="button" class="ghost" id="ownAll" hidden title="Alle eigenen Clips in den Papierkorb (zurücklegbar)">🗑 Alle entfernen</button><span class="hint" id="ownMsg"></span></div>
<div id="pickEmpty" class="empty">Such oben nach Clips.</div>
<div id="pickBody" hidden><div id="rows"></div></div></div>
<aside class="card side"><h2>Deine Auswahl</h2><p class="hint" id="selInfo"></p><div class="strip tray" id="tray"></div>
<button class="pri" id="build" disabled>🎬 Video bauen</button>
<div class="btns"><button id="clear">Auswahl leeren</button><button id="go" class="link" style="width:auto;margin:0">oder automatisch wählen</button></div></aside>
</div></section>

<section class="pane" id="p-result" hidden><div class="lay">
<div class="card main" id="resCard"><div class="stage" id="stage"><div class="empty">Noch kein Video.</div></div>
<div class="bar"><i id="barI"></i></div><details class="help" id="logBox"><summary>Protokoll</summary><div id="log"></div></details>
<div id="vbox"></div></div>
<aside class="card side" id="post" hidden>
<div id="txtBox" hidden><h3>1 · Text</h3><div class="presets" id="txtChips"></div>
<label for="resCapY" title="Doppelklick = zurück auf 0">Höhe <b class="capYV">±0</b></label><input type="range" id="resCapY" class="capYr" min="-15" max="15" step="0.5" value="0"><p class="hint" id="txtMsg"></p></div>
<div id="lookBox" hidden><h3 id="lookH">Look</h3><div class="looks" id="looks"></div></div>
<div id="cutBox" hidden><h3>Schnitt</h3><div class="seg" id="cutBtns"><button type="button" data-c="weich">Weich<small>lang, ruhig</small></button><button type="button" data-c="normal">Normal<small>im Takt</small></button><button type="button" data-c="hart">Hart<small>Salven + Chaos</small></button></div><button type="button" class="ghost" id="remix" title="Gleicher Stil, aber neue Clip-Stellen, neue Übergänge, neue Kamera">🎲 Neu mischen</button></div>
<div id="histBox" hidden><h3>↶ Frühere Fassungen</h3><div class="presets" id="histChips"></div></div>
<h3>Finish</h3><div class="seg" id="finBtns"><button type="button" data-l="aus">Sauber</button><button type="button" data-l="leicht">Lo-Fi</button><button type="button" data-l="stark">Lo-Fi stark</button></div>
<p class="hint" id="finMsg"></p>
<div id="sqBox" hidden><h3>Stauchen</h3><div class="sqGrid" id="sqGrid"></div>
<label for="sqH">Höhe: <b id="sqHv">408</b> px</label><input type="range" id="sqH" min="150" max="1080" step="2" value="408">
<label for="sqW">Breite: <b id="sqWv">1920</b> px</label><input type="range" id="sqW" min="300" max="1920" step="2" value="1920">
<div class="btns"><button id="sqOff">Ungestaucht</button><span class="hint" id="sqMsg" style="align-self:center"></span></div></div>
<button id="recap" hidden style="width:100%;margin-top:12px">✏️ Text-Änderungen übernehmen</button>
<button id="exportBtn" class="pri">☁️ An Clip Transfer senden</button>
<button id="newVid" style="width:100%;margin-top:8px" title="Auswahl, Suchen, Song und Video-Ansicht leeren – nichts wird gelöscht">＋ Neues Video</button>
<div class="btns"><button id="reveal" class="link" style="width:auto;margin:0">Im Finder zeigen</button></div>
<h3>Feedback</h3><div class="btns" style="margin-top:4px"><button id="up">👍</button><button id="down">👎</button><span class="hint" id="rMsg" style="align-self:center"></span></div>
<div class="row" style="grid-template-columns:1fr auto;margin-top:8px"><input type="text" id="rComment" placeholder="Was soll anders sein?"><button id="rSend">Senden</button></div>
</aside></div></section>

<div class="navrow" id="navrow"><button id="navBack">← Zurück</button><span class="hint" id="navHint"></span><button id="navNext" class="pri">Weiter →</button></div>

<input type="hidden" id="cut" value="normal"><input type="hidden" id="lookEins" value="y2k"><input type="hidden" id="lookMulti" value="y2k"><input type="hidden" id="lofi" value="leicht">

<div class="sheet" id="sheet" hidden><div class="sbox">
<div class="shead"><b id="sheetTitle"></b><button id="sheetClose">✕</button></div>
<div id="sheetRecent"><div class="recent" id="recent"></div>
<p class="hint">☁️ = gesendet</p></div>
<div id="sheetLearn"><div class="btns"><button id="lReport" class="pri">📄 Bericht für Claude speichern</button><button id="lRefresh">↻ Neu auswerten</button></div>
<p class="hint" id="lMsg">Bleibt auf deinem Mac.</p><div id="learnBody" class="learn"></div></div>
<div id="sheetStats"><div id="shotDrop" class="drop"><b>📸 Screenshots reinziehen</b>
<p class="hint">Insights-Screenshots von Instagram oder TikTok.</p>
<div class="btns"><button type="button" id="shotPick" class="pri">Bilder wählen …</button><button type="button" id="shotInbox">☁️ Aus iCloud holen</button></div>
<p class="hint" id="shotHint">iCloud: <b id="shotInboxName">clip transfer/Zahlen</b> · ⌘V geht auch</p>
<input type="file" id="shotFile" accept="image/*,.heic" multiple hidden></div>
<div id="shotReview" hidden></div>
<div id="statsMd" class="learn"></div><div id="statsList"></div></div>
<div id="sheetSettings"><div id="keys">
<h3>Schlüssel</h3>
<label for="kPix">Pixabay-API-Schlüssel</label><input type="text" id="kPix" autocomplete="off" placeholder="kostenlos auf pixabay.com/api/docs">
<p class="hint">Bei Pixabay anmelden, dann auf <a href="https://pixabay.com/api/docs/" target="_blank">pixabay.com/api/docs</a> runterscrollen: dort steht dein Key (grün markiert).</p>
<label for="kPex">Pexels-API-Schlüssel (optional)</label><input type="text" id="kPex" autocomplete="off" placeholder="leer lassen, wenn du keinen hast">
<div class="btns"><button id="saveKeys">Speichern</button><span class="hint" id="keyMsg"></span></div>
<h3>Feintuning</h3>
<div class="row"><div><label for="trans">Übergänge</label><select id="trans"><option value="dezent" selected>Dezent</option><option value="viel">Viele</option><option value="off">Keine</option></select></div>
<div><label for="length">Länge ohne Song</label><select id="length"><option value="auto" selected>Organisch (15–40 s)</option><option>15</option><option>30</option><option>45</option><option>60</option><option>90</option></select></div></div>
<div class="row"><div><label for="bpm">BPM</label><input type="number" id="bpm" min="0" max="250" placeholder="kommt vom Song"></div>
<div><label for="drop">Drop bei Sekunde</label><input type="number" id="drop" min="0" max="120" step="0.1" placeholder="automatisch"></div></div>
<label class="chk"><input type="checkbox" id="slowmo" checked> Zeitlupe bei manchen Clips</label>
<label class="chk"><input type="checkbox" id="match" checked> Farben angleichen</label>
<p class="hint">Protokoll für Fehlersuche: ~/ReelGenerator/log.txt</p>
<h3>Updates</h3><p class="hint" id="updInfo">Kommen automatisch.</p>
<ul class="hint" id="updNews"></ul><div class="btns"><button id="updCheck">🔄 Jetzt nach Updates schauen</button><button class="pri" id="updGo" hidden>⬆ Jetzt neu starten</button></div>
<h3>Texterkennung: Stimme vom Beat trennen</h3><p class="hint" id="sepInfo"></p>
<div class="btns"><select id="sepMode"><option value="auto">Automatisch (nach Test)</option><option value="an">Immer an</option><option value="aus">Aus</option></select>
<button id="sepTest">🧪 Testen: bringt es bei mir was?</button></div><p class="hint" id="sepMsg"></p>
<h3>Speicher</h3><p class="hint" id="storeInfo"></p>
<div class="btns"><button id="cleanNow">🧹 Jetzt aufräumen</button><button id="openHome" class="link" style="width:auto;margin:0">Ordner zeigen</button></div>
<h3>Mac-App</h3><p class="hint" id="appInfo"></p>
<div class="btns"><button id="appInstall">🖥 Als Mac-App installieren</button><button id="appQuit">⏻ Beenden</button></div>
<h3>Version __VERSION__ – Neu</h3><div id="changelog" class="hint"></div></div></div></div></div>
</div>
<div id="modal" hidden><div class="mbox"><div id="mBody"></div><div class="mbar"><span id="mInfo" class="hint"></span>
<a id="mLink" target="_blank">Quelle ↗</a><button class="pri" id="mSel" style="width:auto;margin:0">Auswählen</button><button id="mClose">Schließen</button></div></div></div>
<script>
const TOKEN='__TOKEN__';{const f0=window.fetch.bind(window);window.fetch=(u,o)=>{o=Object.assign({},o||{});o.headers=Object.assign({},o.headers||{},{'X-RG-Token':TOKEN});return f0(u,o)}}
const $=id=>document.getElementById(id);
let cur=null,last=null;
const fields=['terms','length','bpm','drop','trans','lofi','cut','lookEins','lookMulti'],checks=['slowmo','match','pixabay','pexels','archive','wikimedia'];
function opts(){const o={};fields.forEach(f=>o[f]=$(f).value);checks.forEach(c=>o[c]=$(c).checked);if(song&&song.id)o.song={id:song.id,start:song.start,end:song.end,name:song.name};o.bpm_auto=!!$('bpm').dataset.auto;
 o.mode='auto';o.look=sel.size===1?o.lookEins:o.lookMulti;o.tab=TAB;o.format=TAB==='text'?VFMT:'squash';o.pad916=false;if(TAB==='text'){const c=capsOut();if(c.length){o.captions=c;o.capstyle=capStyle()}}return o}
async function api(p,b){const r=await fetch(p,b?{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(b)}:{});const j=await r.json();
 // v2.18 – Bericht 21:31: nach Senden Look gewechselt → „kann es nicht mehr senden“. Neu gerendert = neue Fassung = darf wieder raus.
 if(b&&b.file&&(p==='/api/relook'||p==='/api/refinish')&&j&&!j.error&&sentF)sentF.delete(b.file);return j}
async function init(){const c=await api('/api/config');$('kPix').value=c.pixabay||'';$('kPex').value=c.pexels||'';if(!c.pixabay)openSheet('settings');
 const l=c.last||{};fields.forEach(f=>{if(l[f]!==undefined)$(f).value=l[f]});checks.forEach(k=>{if(l[k]!==undefined)$(k).checked=l[k]});recent();setLofi($('lofi').value||'leicht');setTab(TAB)}
$('saveKeys').onclick=async()=>{await api('/api/config',{pixabay:$('kPix').value.trim(),pexels:$('kPex').value.trim()});$('keyMsg').textContent='Gespeichert.';if($('kPix').value.trim())closeSheet()};
const SQ=[['Smash',408],['Kino',698],['Breit',768],['Schlitz',256]];let sqH=0,sqW=1920;
function sqApply(h,w){sqH=h;sqW=w||1920;const v=$('stage').querySelector('video');if(!v)return;
 if(h||sqW<1920){const hh=h||1080;v.style.width=(sqW/1920*100)+'%';v.style.aspectRatio=sqW+'/'+hh;v.style.objectFit='fill';v.style.height='auto';v.style.margin='0 auto'}else{v.style.width='';v.style.aspectRatio='';v.style.objectFit=''}
 $('sqH').value=h||1080;$('sqHv').textContent=h||1080;$('sqW').value=sqW;$('sqWv').textContent=sqW;document.querySelectorAll('.sq').forEach(d=>d.classList.toggle('on',+d.dataset.h===h&&sqW===1920));if(window.exportUI&&last)exportUI()}
function sqSetup(f,v){$('sqBox').hidden=true;v.addEventListener('loadedmetadata',()=>{const r=v.videoWidth/v.videoHeight;const ok=Math.abs(r-16/9)<0.05;$('sqBox').hidden=!ok;if(!ok)return exportUI();
 const g=$('sqGrid');freeIn(g);g.innerHTML='';SQ.forEach(([n,h])=>{const d=document.createElement('div');d.className='sq';d.dataset.h=h;
  const m=document.createElement('video');m.src=v.src;m.muted=true;m.loop=true;m.playsInline=true;m.autoplay=true;m.style.aspectRatio='1920/'+h;d.appendChild(m);
  const s=document.createElement('span');s.textContent=n+' '+h;d.appendChild(s);d.onclick=()=>sqApply(h,1920);g.appendChild(d);m.play().catch(()=>{})});
 // v2.19 – Bericht 10.12.: gestaucht gewählt, dann Look gewechselt → Stauchen war still wieder aus, ungestaucht gesendet.
 // Gleiches Video (neu gerendert) behält die Wahl; ein neues startet mit dem, was du zuletzt gesendet hast (anfangs Smash 408).
 if(f===sqFile)sqApply(sqH,sqW);else{const p=sqPref();sqApply(p.h,p.w)}sqFile=f;$('sqMsg').textContent='';exportUI()},{once:true})}
let sqFile='';function sqPref(){try{const p=JSON.parse(localStorage.sqPref||'null');if(p&&p.w)return p}catch(e){}return{h:408,w:1920}}
// v2.17 – Bericht 20:38: „nicht immer beim ersten Mal Senden abgeschickt“. Laut Log WAR es beim ersten Klick gesendet
// (20:36:42), der Knopf sprang aber nach 3,5 s zurück – also nochmal geklickt, zweite Kopie. Jetzt: gesperrt während es läuft,
// danach bleibt „✓ Gesendet“ stehen, und „Neues Video“ wird zum Hauptknopf.
var sentF=new Set();const EXPORT_TXT='☁️ An Clip Transfer senden';let askT=0;
function exportUI(){const b=$('exportBtn'),done=sentF.has(last);b.disabled=false;delete b.dataset.ask;b.classList.toggle('done',done);b.textContent=done?'✓ Gesendet · nochmal senden?':($('sqBox').hidden?EXPORT_TXT:(sqH||sqW<1920)?'☁️ Gestaucht senden · '+(sqW<1920?sqW+'×':'')+(sqH||1080)+' px':'☁️ Ungestaucht senden');$('newVid').classList.toggle('pri',done)}
let lastSq='';$('exportBtn').onclick=async()=>{if(!last)return;const btn=$('exportBtn');if(btn.disabled)return;
 if(sentF.has(last)&&!btn.dataset.ask){btn.dataset.ask='1';btn.textContent='Wirklich nochmal senden? Nochmal tippen';clearTimeout(askT);askT=setTimeout(exportUI,4000);return}
 clearTimeout(askT);btn.disabled=true;let f=last;const src=last;
 try{if(!$('sqBox').hidden&&(sqH||sqW<1920)){btn.textContent='Staucht …';const q=await api('/api/squash',{file:last,h:sqH||1080,w:sqW});if(q.error){btn.textContent='⚠ '+q.error;btn.disabled=false;return}f=q.file}
  btn.textContent='Sendet …';const j=await api('/api/export',{file:f});
  if(j.error){btn.textContent='⚠ '+j.error+' – nochmal tippen';btn.disabled=false;return}
  if(!$('sqBox').hidden)localStorage.sqPref=JSON.stringify({h:sqH,w:sqW});
  ev('sent',{file:j.file||f});lastSq='';sentF.add(src);recent();if(last===src)exportUI()}
 catch(e){btn.textContent='⚠ Senden hat nicht geklappt – nochmal tippen';btn.disabled=false}};
$('sqH').oninput=e=>{sqApply(+e.target.value,sqW);sentF.delete(last);exportUI()};$('sqW').oninput=e=>{sqApply(sqH||1080,+e.target.value);sentF.delete(last);exportUI()};$('sqOff').onclick=()=>sqApply(0,1920);
function show(f){lastSq='';freeIn($('stage'));$('stage').innerHTML='';const v=document.createElement('video');v.src='/v/'+encodeURIComponent(f)+'?t='+Date.now();v.controls=true;v.loop=true;v.playsInline=true;$('stage').appendChild(v);sqSetup(f,v);v.play().catch(()=>{v.muted=true;v.play().catch(()=>{})});last=f;closeSheet();goStep('result');$('post').hidden=false;$('finMsg').textContent='';
 $('recap').hidden=!(TAB==='text');exportUI();api('/api/finish_info?file='+encodeURIComponent(f)).then(r=>{if(r&&r.lofi)finUI(r.lofi)}).catch(()=>{});loadLooks(f);$('rMsg').textContent='';curRating=null;$('up').classList.remove('on');$('down').classList.remove('on')}
async function recent(){const r=await api('/api/videos');$('recent').innerHTML='';r.forEach(x=>{const f=x.f||x,b=document.createElement('button');
 // v2.19: gesendete stehen mit ☁️ drin (liegen in der Cloud) – ansehen, neu rendern und danach nochmal senden geht
 b.textContent=(x.sent?'☁️ ':'')+f;b.title=x.sent?f+' – schon gesendet':f;if(x.sent)b.classList.add('sent');b.onclick=()=>{if(x.sent)sentF.add(f);show(f)};$('recent').appendChild(b)})}
// v2.42 – „mittendrin abgebrochen … trotzdem kam das alte Video“: Zurück (oder ✕) während es baut = wirklich abbrechen
let jobRun=false,jobFrom='';
function jobCancel(){if(!jobRun||!cur)return;const id=cur;jobRun=false;cur=null;api('/api/cancel',{id}).catch(()=>{});ev('cancel',{id});$('go').disabled=false;$('build').disabled=!sel.size}
function jobGo(id){if(!jobRun){api('/api/cancel',{id}).catch(()=>{});return}cur=id;poll()}   // schon abgebrochen, bevor die Antwort kam
function busyUI(msg){jobFrom=STEP;goStep('result');jobRun=true;$('post').hidden=true;$('stage').innerHTML='<div class="empty"><span></span><button type="button" class="chip jobX">✕ Abbrechen</button></div>';$('stage').querySelector('span').textContent=msg||'Wird gebaut …';
 $('stage').querySelector('.jobX').onclick=()=>{if(jobFrom==='result'){jobCancel();if(last)show(last);return}goStep(jobFrom||steps()[steps().length-2][0])};$('vbox').innerHTML=''}
async function go(){$('go').disabled=true;$('log').textContent='';$('barI').style.width='0';busyUI();
 const r=await api('/api/generate',opts());if(r.error){$('log').innerHTML='<span class="err"></span>';$('log').firstChild.textContent=r.error;$('go').disabled=false;return}jobGo(r.id)}
async function poll(){if(!cur)return;const id=cur,s=await api('/api/status?id='+id);if(id!==cur)return;$('barI').style.width=s.progress+'%';$('log').textContent=s.log.join('\n');$('log').scrollTop=1e9;
 if(s.state==='running'){setTimeout(poll,600);return}jobRun=false;$('go').disabled=false;$('build').disabled=!sel.size;if(s.state==='cancelled')return;
 if(s.state==='error'){$('stage').innerHTML='<div class="empty">Hat nicht geklappt.</div>';const e=document.createElement('div');e.className='err';e.textContent=s.error;$('log').appendChild(e);if(/Schlüssel/.test(s.error))openSheet('settings');return}
 $('vbox').innerHTML='';show(s.file);if(s.files&&s.files.length>1)variantBar(s.files,s.files[0].a!=null?s.files.length+' Clips aus deiner Aufnahme. ▶ ansehen, jeden einzeln senden. ⭐ = Favorit (daraus lernt er).':null);recent()}
function variantBar(files,hint){const box=document.createElement('div');box.className='vbar';const h=document.createElement('p');h.className='hint';
 h.textContent=hint||'A = dein Modus · B = anderer Look · C = anderer Schnitt/Effekte. ▶ ansehen, ⭐ = Favorit (daraus lernt er).';box.appendChild(h);
 files.forEach(f=>{const r=document.createElement('div');r.className='btns';const pl=document.createElement('button');pl.textContent='▶ '+f.name+': '+f.label;
  pl.onclick=()=>{show(f.file);box.querySelectorAll('.vplay').forEach(x=>x.classList.remove('on'));pl.classList.add('on')};pl.className='vplay';
  const st=document.createElement('button');st.textContent='⭐ Favorit';st.onclick=()=>{ev('variant_pick',{picked:f,shown:files});box.querySelectorAll('.vstar').forEach(x=>{x.classList.remove('on');x.textContent='⭐ Favorit'});st.classList.add('on');st.textContent='⭐ Gemerkt'};st.className='vstar';
  r.append(pl,st);box.appendChild(r)});box.querySelector('.vplay').classList.add('on');$('vbox').appendChild(box)}

let pools={},more={},pg={},pos={},allMode={},loading={},shownOnce=new Set(),rejOnce=new Set(),sel=new Map(),lastMode='auto';
const ev=(type,extra)=>api('/api/event',Object.assign({type},extra||{})).catch(()=>{});
let tiT=0,tiQ='';$('terms').addEventListener('input',()=>{clearTimeout(tiT);tiT=setTimeout(async()=>{const parts=$('terms').value.split(/[,\n;]+/);const q=(parts[parts.length-1]||'').trim();if(q===tiQ)return;tiQ=q;const box=$('typeIdeas');box.innerHTML='';if(q.length<3)return;
 let arr=[];try{arr=await api('/api/related?q='+encodeURIComponent(q))}catch(e){}if(tiQ!==q)return;arr.forEach(t=>{const b=document.createElement('button');b.type='button';b.className='chip';b.textContent='+ '+t;b.onclick=()=>{addTerm(t);b.remove()};box.appendChild(b)})},500)});
function addTerm(t){const cur=$('terms').value.split(/[,\n;]+/).map(x=>x.trim()).filter(Boolean);if(!cur.includes(t))cur.push(t);$('terms').value=cur.join(', ');ev('idea',{term:t})}
function chip(t,box){const b=document.createElement('button');b.type='button';b.className='chip';b.textContent='+ '+t;b.title='Als weitere Suche hinzufügen';b.onclick=()=>{addTerm(t);find()};box.appendChild(b)}
const slim=c=>({id:c.id,src:c.src,dur:c.dur,term:c.term,page:c.page,var:c.var});
const sid=t=>'strip_'+t.replace(/\W/g,'_');
// Clip-Auswahl (v1.8): jede Reihe blättert durch ALLE Treffer (◀ ▶, am Ende wieder von vorn),
// lädt am Ende automatisch die nächste Seite nach und kann alles als Raster zeigen (▦ Alle).
const perPage=()=>{const w=($('rows')&&$('rows').clientWidth)||900;return Math.max(3,Math.min(6,Math.floor((w+10)/200)))};
let PER=4;
// v2.17 – Bericht 20:38: „wenn man sich vertippt und schon auf Abschicken drückt, kann man gar nicht neu laden“.
// Während der Suche wird der Knopf zu „✕ Abbrechen“; Enter mit geändertem Begriff startet sofort neu (die alte Suche wird ignoriert).
let findSeq=0,finding=false;
function findIdle(){finding=false;$('find').textContent='🔎 Suchen';$('find').classList.remove('stop');$('find').disabled=false}
function findCancel(){findSeq++;findIdle();ev('click',{label:'Suche abgebrochen'});const has=Object.keys(pools).length;$('pickEmpty').hidden=!!has;$('pickBody').hidden=!has;if(!has)$('pickEmpty').textContent='Abgebrochen – Begriff ändern und nochmal suchen.';$('terms').focus()}
async function find(){if(finding){findCancel();return}return findNow()}
async function findNow(){const o=opts();if(!o.terms.trim()){$('terms').focus();return}const my=++findSeq;finding=true;$('find').textContent='✕ Abbrechen';$('find').classList.add('stop');
 $('pickEmpty').hidden=false;$('pickBody').hidden=true;$('pickEmpty').textContent='Suche „'+o.terms.trim()+'“ …';
 let r;try{r=await api('/api/search',o)}catch(e){r={error:'Suche fehlgeschlagen – Internet da?'}}
 if(my!==findSeq)return;findIdle();
 if(r.error){$('pickEmpty').innerHTML='<span class="err"></span>';$('pickEmpty').firstChild.textContent=r.error;if(/Schlüssel/.test(r.error))openSheet('settings');return}
 // v2.15: alte Suchen bleiben stehen (neue oben, ✕ entfernt eine Reihe) – vorher war alles weg und man musste neu suchen
 const fresh=Object.keys(r.pools),old=Object.keys(pools).filter(t=>!fresh.includes(t));
 const P2={};fresh.forEach(t=>{P2[t]=r.pools[t];pg[t]=1;pos[t]=0;allMode[t]=false;loading[t]=null;more[t]=!!(r.more||{})[t];IDEAS[t]=(r.ideas||{})[t]||[]});
 (r.log||[]).forEach(l=>{const m=/Nichts zu „(.+?)“ – ich zeige stattdessen „(.+?)“/.exec(l);if(m)NOTE[m[2]]='„'+m[1]+'“ fand nichts – allgemeiner';const w=/Wenig zu „(.+?)“ \(\d+\) – dazu allgemeiner: „(.+?)“/.exec(l);if(w)NOTE[w[2]]='wenig zu „'+w[1]+'“ – allgemeiner'});
 old.forEach(t=>P2[t]=pools[t]);pools=P2;drawRows()}
let NOTE={};
let IDEAS={};
function drawRows(){freeIn($('rows'));$('rows').innerHTML='';
 $('pickEmpty').hidden=true;$('pickBody').hidden=false;PER=perPage();$('rows').style.setProperty('--per',PER);
 for(const t of Object.keys(pools).sort((a,b)=>(b===OWN_T)-(a===OWN_T))){const row=document.createElement('div');row.className='trow';row.dataset.t=t;
  const h=document.createElement('div');h.className='rowhead';const b=document.createElement('b');b.textContent=t;if(NOTE[t]){const n=document.createElement('small');n.className='hint';n.textContent=' '+NOTE[t];b.appendChild(n)}
  const ch=document.createElement('span');ch.className='chips rel';(IDEAS[t]||[]).forEach(x=>chip(x,ch));
  const nav=document.createElement('div');nav.className='rnav';
  const pv=document.createElement('button');pv.textContent='◀';pv.title='Zurück blättern';pv.onclick=()=>step(t,-1);
  const ps=document.createElement('span');ps.className='rpos';
  const nx=document.createElement('button');nx.textContent='▶';nx.title='Weitere Clips';nx.onclick=()=>step(t,1);
  const al=document.createElement('button');al.className='ghost';al.textContent='▦ Alle';al.title='Alle Treffer als Raster zeigen';al.onclick=()=>{allMode[t]=!allMode[t];ev('click',{label:'Alle '+t,on:allMode[t]});showRow(t)};
  const cl=document.createElement('button');cl.className='ghost rx';cl.textContent='✕';cl.title='Diese Suche ausblenden';cl.onclick=()=>{delete pools[t];ev('click',{label:'Suche ausblenden '+t});drawRows()};
  nav.append(pv,ps,nx,al);if(t!==OWN_T)nav.append(cl);h.append(b,ch,nav);
  const st=document.createElement('div');st.className='strip';st.id=sid(t);row.append(h,st);$('rows').appendChild(row);showRow(t)}
 if(!Object.keys(pools).length){$('pickEmpty').hidden=false;$('pickBody').hidden=true;$('pickEmpty').textContent='Such oben nach Clips.'}
 renderTray();$('rows').scrollTop=0}
function rowEl(t){return [...document.querySelectorAll('#rows .trow')].find(r=>r.dataset.t===t)}
function showRow(t){const P=pools[t]||[],row=rowEl(t);if(!row)return;const st=row.querySelector('.strip');
 const all=!!allMode[t];st.classList.toggle('all',all);row.querySelector('.ghost').classList.toggle('on',all);
 freeIn(st);st.innerHTML='';if(!P.length){st.innerHTML='<p class="hint">Keine Clips.</p>'}
 const items=all?P:P.slice(pos[t],pos[t]+PER);items.forEach(c=>st.appendChild(card(c)));
 if(all&&more[t]){const m=document.createElement('button');m.className='moreBtn';m.textContent=loading[t]?'Lade …':'＋ Mehr laden';m.onclick=async()=>{await loadMore(t);showRow(t)};st.appendChild(m)}
 const n=P.length+(more[t]?'+':'');row.querySelector('.rpos').textContent=all?n+' Clips':P.length?(pos[t]+1)+'–'+Math.min(P.length,pos[t]+PER)+' von '+n:'0';
 row.querySelectorAll('.rnav button:not(.ghost)').forEach(b=>b.disabled=all||P.length<=PER&&!more[t]);
 const fresh=items.filter(c=>!shownOnce.has(c.id));fresh.forEach(c=>shownOnce.add(c.id));if(fresh.length)ev('shown',{term:t,clips:fresh.map(slim)});
 upd()}
async function loadMore(t){if(!more[t])return 0;if(loading[t])return loading[t];
 loading[t]=(async()=>{const o=opts();o.term=t;o.page=(pg[t]||1)+1;let r={};try{r=await api('/api/more',o)}catch(e){r={error:String(e)}}
  if(r.error){more[t]=false;return 0}pg[t]=o.page;const have=new Set(pools[t].map(c=>c.id));const add=(r.clips||[]).filter(c=>!have.has(c.id));
  pools[t]=pools[t].concat(add);more[t]=!!r.more&&add.length>0;return add.length})();
 const n=await loading[t];loading[t]=null;return n}
async function step(t,dir){const P=pools[t]||[];if(!P.length)return;
 if(dir>0){const gone=P.slice(pos[t],pos[t]+PER).filter(c=>!sel.has(c.id)&&!rejOnce.has(c.id));gone.forEach(c=>rejOnce.add(c.id));if(gone.length)ev('refresh',{term:t,rejected:gone.map(slim)});
  let np=pos[t]+PER;if(np>=pools[t].length&&more[t]){const row=rowEl(t);row.querySelector('.rpos').textContent='lade mehr …';await loadMore(t)}
  if(np>=pools[t].length){np=0;flash(t,'Alle '+pools[t].length+' durch – wieder von vorn.')}pos[t]=np;
  if(more[t]&&pos[t]+2*PER>=pools[t].length)loadMore(t).then(()=>{if(!allMode[t])rowEl(t).querySelector('.rpos').textContent=(pos[t]+1)+'–'+Math.min(pools[t].length,pos[t]+PER)+' von '+pools[t].length+(more[t]?'+':'')})}
 else{let np=pos[t]-PER;if(np<0)np=Math.max(0,Math.floor((P.length-1)/PER)*PER);pos[t]=np}
 showRow(t)}
function flash(t,msg){const row=rowEl(t);if(!row)return;const n=document.createElement('p');n.className='hint flash';n.textContent=msg;row.appendChild(n);setTimeout(()=>n.remove(),2600)}
window.addEventListener('resize',()=>{const n=perPage();if(n!==PER&&Object.keys(pools).length){PER=n;$('rows').style.setProperty('--per',PER);Object.keys(pools).forEach(t=>{pos[t]=Math.floor(pos[t]/PER)*PER;showRow(t)})}});
// Vorschauen erst laden/abspielen, wenn sie sichtbar sind (sonst laufen 50 Videos gleichzeitig)
// v2.17 – Bericht 20:38: „die Hälfte jetzt schwarz“ nach „Alle“ + Neu laden. WebKit hat nur eine begrenzte Zahl
// Video-Decoder; versteckte/entfernte Vorschauen hielten ihren weiter fest. Jetzt: höchstens PREV_MAX gleichzeitig,
// was aus dem Bild geht oder entfernt wird, gibt den Decoder sofort frei; ohne Decoder zeigt die Kachel das Standbild.
const PREV_MAX=8,liveV=new Set();
function vFree(v){if(!v)return;try{v.pause()}catch(e){}if(v.getAttribute('src')){v.removeAttribute('src');try{v.load()}catch(e){}}liveV.delete(v)}
function freeIn(el){if(!el)return;el.querySelectorAll('video').forEach(v=>{if(vio)vio.unobserve(v);vFree(v)})}
function vLoad(v,force){if(!v.dataset.src||v.dataset.err)return;if(!v.getAttribute('src')){
  for(const o of [...liveV]){if(liveV.size<PREV_MAX)break;if(!o.isConnected||(!o._vis&&!o._hov)||(force&&!o._hov))vFree(o)}
  if(liveV.size>=PREV_MAX)return;v.src=v.dataset.src;liveV.add(v)}v.play().catch(()=>{})}
const vio='IntersectionObserver' in window?new IntersectionObserver(es=>es.forEach(e=>{const v=e.target;v._vis=e.isIntersecting;if(e.isIntersecting)vLoad(v);else vFree(v)}),{rootMargin:'60px'}):null;
function mediaEl(c,big){let m;const src=big?bigSrc(c):c.preview;
 if(src){m=document.createElement('video');m.muted=true;m.loop=true;m.playsInline=true;if(c.thumb)m.poster=c.thumb;
  if(big){m.autoplay=true;m.preload='auto';m.controls=true;const alts=[src].concat((c.var||[]).map(v=>v[2]).filter(u=>u!==src));alts.slice(0,4).forEach(u=>{const so=document.createElement('source');so.src=u;m.appendChild(so)});
   m.addEventListener('loadedmetadata',()=>{if(m.duration>60)m.currentTime=m.duration*0.3})}
  else if(vio){m.preload='none';m.dataset.src=src;vio.observe(m);m.addEventListener('error',()=>{m.dataset.err=1;vFree(m)});
   m.addEventListener('mouseenter',()=>{m._hov=true;vLoad(m,true)});m.addEventListener('mouseleave',()=>{m._hov=false})}else{m.autoplay=true;m.src=src}}
 else{m=document.createElement('img');m.src=c.thumb||'';m.alt='';m.loading='lazy'}return m}
function bigSrc(c){const v=(c.var||[]).slice().sort((a,b)=>a[0]*a[1]-b[0]*b[1]);const ok=v.find(x=>Math.max(x[0],x[1])>=960&&/\.(mp4|webm)(\?|$)/i.test(x[2]))||v.find(x=>/\.(mp4|webm)(\?|$)/i.test(x[2]))||v[v.length-1];return ok?ok[2]:c.preview}
function card(c,inTray){const d=document.createElement('div');d.className='clip'+(sel.has(c.id)?' on':'');d.title=c.src+' · '+Math.round(c.dur)+' s · '+c.term;
 const m=mediaEl(c,false);const tg=document.createElement('span');tg.className='tag';tg.textContent=c.own?'📁 '+c.term+(c.guess?' ?':'')+' · '+Math.round(c.dur)+'s':c.src.split(' ')[0]+' · '+Math.round(c.dur)+'s';
 if(c.own&&!inTray)ownBtns(d,c,tg);
 const n=document.createElement('span');n.className='num';const z=document.createElement('button');z.className='zoom';z.textContent='⤢';z.title='Groß ansehen';
 z.onclick=e=>{e.stopPropagation();openModal(c)};d.append(m,tg,n,z);d.dataset.id=c.id;
 d.onclick=()=>toggle(c);d.ondblclick=e=>{e.preventDefault();openModal(c)};return d}
// v2.20 – Bericht 10.12.: Pexels gibt keine neuen API-Schlüssel mehr raus („New API key issuance is currently paused“).
// Von Hand laden ist erlaubt → eigene Videos rein (Knopf oder ins Fenster ziehen). Sie bleiben gespeichert (eigene/), stehen als
// erste Reihe „📁 Eigene Clips“, frisch hinzugefügte sind gleich ausgewählt. Begriff aus dem Dateinamen (sonst rät die Bild-KI) –
// er zählt für „Text ↔ Bild“, deshalb ✎ zum Ändern.
// v2.21: Der Ordner Downloads › Reel-Clips IST die Sammlung – von Pexels direkt dort speichern, taucht hier von selbst auf
// (alle 4 s nachsehen, solange die Clips offen sind). Was neu dazukommt, während die App offen ist, wird gleich ausgewählt.
const OWN_T='📁 Eigene Clips';let OWN=[],ownDir='~/Downloads/Reel-Clips',ownSig='',ownSeen=null,ownBusy=[];
const ownHint=()=>'Von Pexels direkt in „'+ownDir.replace(/^~\//,'').replace(/\//g,' › ')+'“ speichern oder reinziehen.';
const isVid=f=>/^video\//.test(f.type)||/\.(mp4|mov|m4v|webm|mkv|avi)$/i.test(f.name);
async function ownLoad(quiet,r0){let r=r0;if(!r)try{r=await api('/api/own')}catch(e){return}if(!r||!r.clips)return;ownDir=r.folder||ownDir;
 const busy=(r.busy||[]).filter(n=>!n.startsWith('.'));const sig=r.clips.map(c=>c.id+':'+c.term).join('|');
 const fresh=ownSeen?r.clips.filter(c=>!ownSeen.has(c.id)):[];ownSeen=new Set(r.clips.map(c=>c.id));
 if(sig!==ownSig){ownSig=sig;const gone=OWN.filter(c=>!ownSeen.has(c.id));OWN=r.clips;gone.forEach(c=>sel.delete(c.id));
  fresh.forEach(c=>{if(!sel.has(c.id))sel.set(c.id,c)});if(fresh.length)pos[OWN_T]=0;ownPool();if(gone.length||fresh.length)upd()}
 const msg=$('ownMsg');
 if(busy.length)msg.textContent='Bereite „'+busy[0]+'“ vor …'+(busy.length>1?' (+'+(busy.length-1)+')':'');
 else if(fresh.length&&quiet)msg.textContent='✓ Neu aus dem Ordner: '+fresh.map(c=>c.term).join(', ')+' – ausgewählt';
 else if(ownBusy.length&&!busy.length&&!fresh.length)msg.textContent=ownHint();
 else if(!quiet&&!msg.dataset.keep)msg.textContent=ownHint();ownBusy=busy}
setInterval(()=>{if(STEP==='clips'&&!document.hidden)ownLoad(true)},4000);
// v2.43 – „Knopf, um selber die Clips zu reloaden“: Ordner sofort einlesen, danach 20 s lang jede Sekunde nachsehen
let ownReT=0;$('ownRe').onclick=async()=>{const b=$('ownRe');b.disabled=true;b.textContent='↻ …';let r;try{r=await api('/api/own_rescan',{})}catch(e){}
 b.disabled=false;b.textContent='↻ Neu laden';if(!r||!r.clips)return;const n0=OWN.length;await ownLoad(true,r);const msg=$('ownMsg');
 if(r.loading&&r.loading.length)msg.textContent='Lädt noch: „'+r.loading[0].replace(/\.(crdownload|download|part)$/i,'')+'“';
 else if(!(r.busy||[]).length&&OWN.length===n0)msg.textContent='✓ Alles da ('+OWN.length+')';
 clearInterval(ownReT);let k=0;ownReT=setInterval(()=>{if(++k>20||document.hidden)clearInterval(ownReT);else ownLoad(true)},1000)};
$('ownDir').onclick=()=>{api('/api/reveal',{own:1}).catch(()=>{});$('ownMsg').textContent=ownHint()};
function ownPool(){$('ownAll').hidden=OWN.length<2;if(OWN.length){pools[OWN_T]=OWN;more[OWN_T]=false;if(!(pos[OWN_T]<OWN.length))pos[OWN_T]=0}else delete pools[OWN_T];
 if(Object.keys(pools).length)drawRows();else{$('pickEmpty').hidden=false;$('pickBody').hidden=true}}
function ownSwap(c){OWN=OWN.map(x=>x.id===c.id?c:x);ownSig=OWN.map(x=>x.id+':'+x.term).join('|');if(sel.has(c.id))sel.set(c.id,c);ownPool();renderTray(true)}
function ownBtns(d,c,tg){const ed=document.createElement('button');ed.className='ed';ed.textContent='✎';ed.title='Was ist drauf? (zählt für „Bild passt zum Text“)';
 ed.onclick=e=>{e.stopPropagation();const i=document.createElement('input');i.className='tagIn';i.value=c.term;i.onclick=x=>x.stopPropagation();
  let done=false;const save=async()=>{if(done)return;done=true;const t=i.value.trim();if(!t||t===c.term){i.remove();return}
   const r=await api('/api/own_term',{id:c.id,term:t});if(r.clip){ev('own_term',{id:c.id,from:c.term,to:t});ownSwap(r.clip)}else i.remove()};
  i.onkeydown=x=>{x.stopPropagation();if(x.key==='Enter')save();if(x.key==='Escape'){done=true;i.remove()}};i.onblur=save;d.appendChild(i);i.focus();i.select()};
 const del=document.createElement('button');del.className='del';del.textContent='🗑';del.title='Aus deinen Clips entfernen';let t0=0;
 del.onclick=async e=>{e.stopPropagation();if(!del.classList.contains('warn')){del.classList.add('warn');del.textContent='Weg?';clearTimeout(t0);t0=setTimeout(()=>{del.classList.remove('warn');del.textContent='🗑'},3000);return}
  await api('/api/own_del',{id:c.id});ev('own_del',{id:c.id,term:c.term});OWN=OWN.filter(x=>x.id!==c.id);ownSig=OWN.map(x=>x.id+':'+x.term).join('|');sel.delete(c.id);ownPool();upd();$('ownMsg').textContent='Im Papierkorb – dort kannst du es zurücklegen.'};
 ed.ondblclick=del.ondblclick=e=>{e.stopPropagation();e.preventDefault()};   // v2.28: 2× tippen auf 🗑 = Doppelklick → öffnete groß
 d.append(ed,del)}
async function ownAdd(files){files=[...files].filter(isVid);const msg=$('ownMsg');if(!files.length){msg.textContent='Das sind keine Videos.';return}
 if(STEP!=='clips'&&steps().some(x=>x[0]==='clips'))goStep('clips');let k=0;const added=[];$('ownBtn').classList.add('busy');
 for(const f of files){k++;msg.textContent=(files.length>1?k+'/'+files.length+' · ':'')+'„'+f.name+'“ wird hochgeladen und vorbereitet …';
  let j;try{const r=await fetch('/api/own',{method:'POST',headers:{'X-Filename':encodeURIComponent(f.name)},body:f});j=await r.json()}catch(e){j={error:'Hochladen hat nicht geklappt.'}}
  if(j.error){msg.textContent='⚠ '+j.error;continue}
  const c=j.clip;OWN=[c].concat(OWN.filter(x=>x.id!==c.id));if(ownSeen)ownSeen.add(c.id);ownSig=OWN.map(x=>x.id+':'+x.term).join('|');if(!sel.has(c.id))sel.set(c.id,c);added.push(c)}
 $('ownBtn').classList.remove('busy');$('fOwn').value='';pos[OWN_T]=0;ownPool();upd();
 if(added.length)msg.textContent='✓ '+added.length+(added.length>1?' Clips':' Clip')+' drin und ausgewählt'+(added.some(c=>c.guess)?' · „?“ = Begriff von der Bild-KI geraten, ✎ zum Ändern':'')}
$('fOwn').onchange=e=>ownAdd(e.target.files);
{let t0=0;$('ownAll').onclick=async()=>{const b=$('ownAll');if(!b.classList.contains('warn')){b.classList.add('warn');b.textContent='Wirklich alle '+OWN.length+' weg?';clearTimeout(t0);
  t0=setTimeout(()=>{b.classList.remove('warn');b.textContent='🗑 Alle entfernen'},3500);return}
 clearTimeout(t0);b.classList.remove('warn');b.textContent='🗑 Alle entfernen';const r=await api('/api/own_del_all',{});ev('own_del_all',{n:r.n});
 OWN.forEach(c=>sel.delete(c.id));OWN=[];ownSig='';ownPool();upd();$('ownMsg').textContent='✓ '+(r.n||0)+' Clips im Papierkorb – dort kannst du sie zurücklegen.'}}
function toggle(c){if(sel.has(c.id)){sel.delete(c.id);ev('deselect',{clip:slim(c)});UNDO.clips.lab='Clip abgewählt'}else{sel.set(c.id,c);ev('select',{clip:slim(c)});UNDO.clips.lab='Clip ausgewählt'}upd()}
function upd(){const ids=[...sel.keys()];document.querySelectorAll('.clip').forEach(e=>{const i=ids.indexOf(e.dataset.id);e.classList.toggle('on',i>=0);e.querySelector('.num').textContent=i+1});
 $('selInfo').textContent=ids.length?ids.length+' ausgewählt':'';$('build').disabled=!ids.length;buildLabel();renderTray();
 if(modalClip){$('mSel').textContent=sel.has(modalClip.id)?'✓ Ausgewählt (abwählen)':'Auswählen'}try{uSync('clips')}catch(e){}}
let traySig=null;
function renderTray(force){const tr=$('tray'),sig=[...sel.keys()].join('|');if(!force&&sig===traySig&&tr.childElementCount){upd2();return}traySig=sig;freeIn(tr);tr.innerHTML='';if(!sel.size)return;
 [...sel.values()].forEach(c=>{const d=card(c,true);const x=document.createElement('button');x.className='rm';x.textContent='×';x.title='Entfernen';
  x.onclick=e=>{e.stopPropagation();toggle(c)};d.appendChild(x);
  // v2.22: „⏮ ab Anfang“ – der Clip läuft ab seiner ersten Sekunde (wenn am Anfang was Wichtiges passiert)
  const f0=document.createElement('button');f0.className='f0'+(c.from0?' on':'');f0.textContent=c.from0?'⏮ ab Anfang':'⏮';
  f0.title='Ab der ersten Sekunde zeigen (wenn am Anfang was Wichtiges passiert)';
  f0.onclick=e=>{e.stopPropagation();c.from0=!c.from0;ev('click',{label:'Ab Anfang',id:c.id,on:c.from0});renderTray(true);uSync('clips','Ab Anfang')};
  d.appendChild(f0);d.onclick=null;trayDrag(d,c);tr.appendChild(d)});
 if(sel.size>1){const h=document.createElement('p');h.className='hint trayHint';h.textContent='Ziehen = Reihenfolge · 1 = Anfang · ⏮ = ab erster Sekunde';tr.appendChild(h)}upd2()}
// v2.15 – Bericht 08.12. 19:15: „warum kann ich die nicht einfach ziehen, dass das andere die 1 wird?“ Zeiger-Ereignisse statt
// HTML-Drag&Drop (geht im App-Fenster zuverlässiger). Antippen ohne Ziehen = groß ansehen (Abwählen über ×).
function trayDrag(d,c){d.style.touchAction='none';d.addEventListener('pointerdown',e=>{if(e.button||e.target.closest('button'))return;
 const x0=e.clientX,y0=e.clientY;let on=false,ghost=null;const tr=$('tray');
 const mv=ev2=>{const dx=ev2.clientX-x0,dy=ev2.clientY-y0;if(!on&&Math.hypot(dx,dy)<6)return;
  if(!on){on=true;d.classList.add('dragging');ghost=d.cloneNode(true);ghost.className='clip ghostDrag';const r=d.getBoundingClientRect();
   Object.assign(ghost.style,{position:'fixed',width:r.width+'px',height:r.height+'px',left:r.left+'px',top:r.top+'px',pointerEvents:'none',zIndex:99,opacity:.85});document.body.appendChild(ghost)}
  ghost.style.transform='translate('+dx+'px,'+dy+'px)';
  const cards=[...tr.querySelectorAll('.clip:not(.dragging)')];let best=null,bd=1e9;
  cards.forEach(k=>{const q=k.getBoundingClientRect(),cx=q.left+q.width/2,cy=q.top+q.height/2,dd=Math.hypot(ev2.clientX-cx,ev2.clientY-cy);if(dd<bd){bd=dd;best=k}});
  cards.forEach(k=>k.classList.remove('dropL','dropR'));if(best){const q=best.getBoundingClientRect();best.classList.add(ev2.clientX<q.left+q.width/2?'dropL':'dropR')}};
 const up=ev2=>{window.removeEventListener('pointermove',mv);window.removeEventListener('pointerup',up);
  if(!on){openModal(c);return}ghost&&ghost.remove();d.classList.remove('dragging');
  const t=tr.querySelector('.dropL,.dropR');if(!t)return renderTray();const before=t.classList.contains('dropL'),tid=t.dataset.id;
  const ids=[...sel.keys()].filter(i=>i!==c.id);let k=ids.indexOf(tid)+(before?0:1);ids.splice(k,0,c.id);
  const m=new Map();ids.forEach(i=>m.set(i,sel.get(i)));sel=m;ev('click',{label:'Reihenfolge',v:ids.join(',')});UNDO.clips.lab='Reihenfolge';upd()};
 window.addEventListener('pointermove',mv);window.addEventListener('pointerup',up)})}
function upd2(){const ids=[...sel.keys()];document.querySelectorAll('#tray .clip').forEach(e=>{e.querySelector('.num').textContent=ids.indexOf(e.dataset.id)+1})}
let modalClip=null;
function openModal(c){modalClip=c;ev('open',{clip:slim(c)});const b=$('mBody');b.innerHTML='';b.appendChild(mediaEl(c,true));
 $('mInfo').textContent=c.src+' · '+Math.round(c.dur)+' s · „'+c.term+'“';$('mLink').href=c.page||'#';$('modal').hidden=false;upd()}
// v2.17 – Bericht 20:38: „nach so 'nem gefinishten Video einen Knopf, um von neu anzufangen … nicht löschen, frische Instanz“.
// Leert Auswahl, Suchen, Song-Auswahl, Textzeilen und die Video-Ansicht. Videos, Songs, Song-Gedächtnis und Einstellungen bleiben.
function resetAll(){if(finding)findCancel();if(cur&&$('go').disabled)return;ev('click',{label:'Neues Video'});
 try{if(STEP==='text'&&typeof memSave==='function')memSave(true)}catch(e){}
 pools={};more={};pg={};pos={};allMode={};loading={};IDEAS={};$('terms').value='';$('typeIdeas').innerHTML='';drawRows();ownPool();$('ownMsg').textContent=ownHint();
 sel.clear();upd();closeModal();
 freeIn($('stage'));freeIn($('sqGrid'));$('sqGrid').innerHTML='';$('sqBox').hidden=true;$('stage').innerHTML='<div class="empty">Noch kein Video.</div>';$('vbox').innerHTML='';$('post').hidden=true;$('log').textContent='';$('barI').style.width='0';
 last=null;cur=null;curInfo=null;try{lookPrevClose()}catch(e){}
 if(typeof song!=='undefined'&&song)$('sClear').onclick();CAPS=[];WORDS=[];capsFor='';$('lyrics').value='';try{capsUI()}catch(e){}
 $('songLib').value='';goStep('format')}
$('newVid').onclick=resetAll;
function closeModal(){$('modal').hidden=true;freeIn($('mBody'));$('mBody').innerHTML='';modalClip=null}
$('mClose').onclick=closeModal;$('modal').onclick=e=>{if(e.target.id==='modal')closeModal()};
$('mSel').onclick=()=>{if(modalClip)toggle(modalClip)};document.addEventListener('keydown',e=>{if(e.key==='Escape')closeModal()});
async function buildSel(nv){if(TAB==='text'&&song&&regKey()!==capsFor)await memLoad();memSave(true);const o=opts();if(TAB==='text'&&!o.captions&&!confirm('Noch kein Text da. Trotzdem ohne Text bauen?'))return;o.selected=[...sel.values()];$('build').disabled=true;$('go').disabled=true;$('log').textContent='';$('barI').style.width='0';busyUI();
 const r=await api('/api/generate',o);if(r.error){$('log').textContent=r.error;$('build').disabled=false;$('go').disabled=false;return}lastMode='sel';lastNv=nv;jobGo(r.id)}
$('find').onclick=find;$('terms').addEventListener('keydown',e=>{if(e.key==='Enter'&&!e.shiftKey&&!e.isComposing){e.preventDefault();findNow()}});$('build').onclick=()=>buildSel(1);
// v2.17 – Bericht 20:38: „aus Versehen im falschen Tab gerendert … du siehst nicht mehr, ob Hochformat oder Querformat“
const fmtName=()=>TAB==='mini'?'Mini '+({'54':'5:4','45':'4:5','169':'16:9','239':'2,39:1','11':'1:1','916':'9:16'}[REC.fmt]||'frei'):TAB==='text'?'Video '+vfName():'Squash 16:9';
function buildLabel(){const n=sel.size;$('build').textContent='🎬 '+fmtName()+' bauen'+(n===1?' · 1 Clip':n>1?' · '+n+' Clips':'')}
let curInfo=null;
// v2.9 „Look-Bereich zu viel – man will rumprobieren, was zur Footage passt, vorher Text (weiß, flackern …) festlegen“:
// 1 · Text (Schnell-Stile, Sekunden), 2 · Look als bewegte Vorschau – antippen = groß im Player, nochmal/„Nehmen“ = rendern.
let lkPrevKey=null;
function lookPrevClose(){lkPrevKey=null;const o=$('lkPrev');if(o)o.remove();document.querySelectorAll('#looks .lk').forEach(b=>b.classList.remove('prev'))}
function lookPrev(l,btn){if(!curInfo)return;if(lkPrevKey===l.key){lookPrevClose();relook({look:l.key});return}
 lookPrevClose();lkPrevKey=l.key;btn.classList.add('prev');const sv=$('stage').querySelector('video');if(sv)sv.pause();
 const o=document.createElement('div');o.id='lkPrev';o.innerHTML='<video autoplay loop muted playsinline></video><div class="pbar"><b></b><button type="button" class="pri">✓ Nehmen</button><button type="button">✕</button></div>';
 const v=o.querySelector('video');v.src=l.vid||l.img;if(!l.vid)v.poster=l.img;o.querySelector('b').textContent='Vorschau: '+l.name+' (ohne Text, kleiner gerechnet)';
 const bs=o.querySelectorAll('.pbar button');bs[0].onclick=()=>{lookPrevClose();relook({look:l.key})};bs[1].onclick=lookPrevClose;$('stage').appendChild(o);ev('look_preview',{look:l.key})}

function txtUI(st){document.querySelectorAll('#txtChips button').forEach(b=>{const p=(PRESETS.find(x=>x[0]===b.dataset.n)||[])[1];
 b.classList.toggle('on',!!p&&!!st&&p.look===st.look)});
 if(st&&$('capY')){$('capY').value=Math.round((+st.yoff||0)*1000)/10;capYUI()}}
async function txtApply(n,b){const p=(PRESETS.find(x=>x[0]===n)||[])[1];if(!p||!last)return;lookPrevClose();capApply(p);capSave();
 document.querySelectorAll('#txtChips button').forEach(x=>x.disabled=true);$('txtMsg').textContent='Setzt Text „'+n+'“ …';
 const r=await api('/api/refinish',{file:last,capstyle:capStyle()});   // nur der Stil – der Text bleibt, wie er im Video ist
 document.querySelectorAll('#txtChips button').forEach(x=>x.disabled=false);
 if(r.error){$('txtMsg').textContent=r.error;return}$('txtMsg').textContent='Text: '+n;if(curInfo)curInfo.capstyle=capStyle();txtUI(capStyle());
 ev('recaption',{file:last,lines:r.lines,style:capStyle(),preset:n});const v=$('stage').querySelector('video');if(v){v.src='/v/'+encodeURIComponent(last)+'?t='+Date.now();v.play().catch(()=>{})}}
async function loadLooks(f){$('lookBox').hidden=true;$('cutBox').hidden=true;$('txtBox').hidden=true;$('histBox').hidden=true;lookPrevClose();curInfo=null;let r={};try{r=await api('/api/lookprev?file='+encodeURIComponent(f))}catch(e){}
 if(f!==last)return;const tc=$('txtChips');tc.innerHTML='';
 if(!r.looks||!r.looks.length){if(r.caps){curInfo=r;PRESETS3.filter(p=>r.mini||!/^film/.test(p[1].look)).map(p=>p[0]).forEach(n=>{const b=document.createElement('button');b.type='button';b.textContent=n;b.dataset.n=n;b.onclick=()=>txtApply(n,b);tc.appendChild(b)});$('txtBox').hidden=false;txtUI(r.capstyle)}return}
 curInfo=r;const g=$('looks');g.innerHTML='';
 PRESETS3.filter(p=>!/^film/.test(p[1].look)).map(p=>p[0]).forEach(n=>{const b=document.createElement('button');b.type='button';b.textContent=n;b.dataset.n=n;b.onclick=()=>txtApply(n,b);tc.appendChild(b)});
 $('txtBox').hidden=!r.caps;txtUI(r.capstyle);$('lookH').textContent=r.caps?'2 · Look':'Look';
 r.looks.forEach(l=>{const b=document.createElement('button');b.type='button';b.className='lk'+(l.key===r.look?' on':'');
  b.innerHTML=(l.vid?'<video muted loop autoplay playsinline preload="auto"></video>':'<img alt="">')+'<span></span>';
  const im=b.querySelector('video,img');if(l.vid){im.src=l.vid;im.poster=l.img}else im.src=l.img;im.style.aspectRatio=r.ratio;
  b.querySelector('span').textContent=l.name+(l.key===r.look?' ✓':'');b.onclick=()=>{if(l.key===r.look){lookPrevClose();return}lookPrev(l,b)};g.appendChild(b)});
 const hc=$('histChips');hc.innerHTML='';(r.hist||[]).forEach(h=>{const b=document.createElement('button');b.type='button';
  b.textContent=h.t+' · '+h.look+(r.mode==='eins'?'':' · '+h.cut);b.title=h.n+' Schnitte';b.onclick=()=>{lookPrevClose();relook({restore:h.id})};hc.appendChild(b)});
 $('histBox').hidden=!(r.hist||[]).length;
 $('lookBox').hidden=false;$('cutBox').hidden=r.mode==='eins';document.querySelectorAll('#cutBtns button').forEach(b=>b.classList.toggle('on',b.dataset.c===r.cut));if(r.lofi)finUI(r.lofi)}
async function relook(x){if(!last||!curInfo)return;if(x.look)$(curInfo.mode==='eins'?'lookEins':'lookMulti').value=x.look;if(x.cut)$('cut').value=x.cut;
 const r=await api('/api/relook',Object.assign({file:last},x));if(r.error){$('finMsg').textContent=r.error;return}
 $('log').textContent='';$('barI').style.width='0';busyUI(x.restore?'Holt die frühere Fassung zurück …':x.look?'Rendert mit neuem Look …':x.remix?'Mischt neu …':'Rendert mit neuem Schnitt …');jobGo(r.id);ev('relook_ui',x)}
document.querySelectorAll('#cutBtns button').forEach(b=>b.onclick=()=>{if(curInfo&&b.dataset.c!==curInfo.cut)relook({cut:b.dataset.c})});$('remix').onclick=()=>{if(curInfo)relook({remix:1})};$('clear').onclick=()=>{[...sel.values()].forEach(c=>ev('deselect',{clip:slim(c)}));sel.clear();upd()};
let curRating=null;
function rate(v){const c=$('rComment').value.trim();if(v!=='comment'&&v===curRating)return;if(v==='comment'&&!c)return;
 if(v!=='comment'){curRating=v;$('up').classList.toggle('on',v==='up');$('down').classList.toggle('on',v==='down')}
 ev('rating',{value:v,file:last,comment:c,mode:lastMode,selected:[...sel.keys()]});
 $('rMsg').textContent=v==='comment'?'✓ Kommentar gespeichert':'✓ Bewertung gespeichert';$('rComment').value=''}
$('up').onclick=()=>rate('up');$('down').onclick=()=>rate('down');$('rSend').onclick=()=>rate('comment');
$('go').onclick=()=>{lastMode='auto';go()};let lastNv=1;$('reveal').onclick=()=>api('/api/reveal',{file:last});


/* ---------- Finish (Lo-Fi) ---------- */
function setLofi(l){$('lofi').value=l;document.querySelectorAll('#lofiBtns button').forEach(b=>b.classList.toggle('on',b.dataset.l===l))}
function finUI(l){document.querySelectorAll('#finBtns button').forEach(b=>b.classList.toggle('on',b.dataset.l===l))}
document.querySelectorAll('#lofiBtns button').forEach(b=>b.onclick=()=>setLofi(b.dataset.l));
document.querySelectorAll('#finBtns button').forEach(b=>b.onclick=async()=>{if(!last||b.classList.contains('on'))return;const l=b.dataset.l;
 document.querySelectorAll('#finBtns button').forEach(x=>x.disabled=true);$('finMsg').textContent='Rechnet um … (ein paar Sekunden)';
 const r=await api('/api/refinish',{file:last,lofi:l});document.querySelectorAll('#finBtns button').forEach(x=>x.disabled=false);
 if(r.error){$('finMsg').textContent=r.error;return}finUI(r.lofi);setLofi(r.lofi);$('finMsg').textContent='✓ Umgestellt – gilt ab jetzt auch für neue Videos.';ev('finish',{file:last,lofi:r.lofi});
 const v=$('stage').querySelector('video');if(v){v.src='/v/'+encodeURIComponent(last)+'?t='+Date.now();v.play().catch(()=>{})}});

/* ---------- Song: laden, analysieren, Ausschnitt wählen ---------- */
let song=null,AC=null,srcNode=null,playT0=0,raf=0;
const fmt=t=>Math.floor(t/60)+':'+(t%60).toFixed(1).padStart(4,'0');
function ac(){if(!AC){const C=window.AudioContext||window.webkitAudioContext;AC=new C()}return AC}
function analyze(buf){const sr=buf.sampleRate,hop=512,n=Math.floor(buf.length/hop),A=buf.getChannelData(0),B=buf.numberOfChannels>1?buf.getChannelData(1):A;
 const low=new Float32Array(n),full=new Float32Array(n),k=Math.exp(-2*Math.PI*160/sr);let lp=0;
 for(let i=0;i<n;i++){let sl=0,sf=0;const o=i*hop;for(let j=0;j<hop;j++){const x=(A[o+j]+B[o+j])*.5;lp=k*lp+(1-k)*x;sl+=lp*lp;sf+=x*x}low[i]=Math.sqrt(sl/hop);full[i]=Math.sqrt(sf/hop)}
 const fps=sr/hop,on=new Float32Array(n);for(let i=1;i<n;i++)on[i]=Math.max(0,Math.log1p(low[i]*60)-Math.log1p(low[i-1]*60))*1.5+Math.max(0,Math.log1p(full[i]*60)-Math.log1p(full[i-1]*60));
 const P=new Float64Array(n+1);for(let i=0;i<n;i++)P[i+1]=P[i]+on[i];const o2=new Float32Array(n),W=8;for(let i=0;i<n;i++){const a=Math.max(0,i-W),b=Math.min(n,i+W+1);o2[i]=Math.max(0,on[i]-(P[b]-P[a])/(b-a))}
 const minL=Math.floor(60*fps/200),maxL=Math.ceil(60*fps/60),N=Math.min(n,Math.floor(fps*90)),st=Math.max(0,Math.floor(n/2-N/2)),sc=new Float32Array(maxL+2);let best=0,bl=Math.round(fps/2);
 for(let l=minL;l<=maxL;l++){let s=0;for(let i=st;i<st+N-l;i++)s+=o2[i]*o2[i+l];const bpm=60*fps/l;sc[l]=s*Math.exp(-.5*Math.pow(Math.log2(bpm/120),2));if(sc[l]>best){best=sc[l];bl=l}}
 let lag=bl;if(bl>minL&&bl<maxL){const y0=sc[bl-1],y1=sc[bl],y2=sc[bl+1],d=y0-2*y1+y2;if(d<0)lag=bl+.5*(y0-y2)/d}
 let bpm=60*fps/lag;while(bpm<70){bpm*=2;lag/=2}while(bpm>180){bpm/=2;lag*=2}
 let bp=0,bs=-1;for(let p=0;p<lag;p+=.5){let s=0;for(let x=p;x<n;x+=lag)s+=o2[Math.round(x)]||0;if(s>bs){bs=s;bp=p}}
 const beats=[];for(let x=bp;x<n;x+=lag)beats.push(x/fps);
 const kick=i=>{let m=0;for(let j=-2;j<=2;j++){const q=i+j;if(q>0&&q<n)m=Math.max(m,Math.log1p(low[q]*60)-Math.log1p(low[q-1]*60))}return m};
 const ph=[0,0,0,0];beats.forEach((b,i)=>{ph[i%4]+=kick(Math.round(b*fps))});const k0=ph.indexOf(Math.max(...ph));
 return{bpm,period:lag/fps,beats,bar0:beats[k0]||0,full,fps,dur:buf.duration}}
function snapBeat(t){const b=song.an.beats;let m=b[0]||0;for(const x of b)if(Math.abs(x-t)<Math.abs(m-t))m=x;return m}
function curBpm(){const v=parseFloat($('bpm').value);return v>0?v:song.an.bpm}
function phraseLen(len){const p=32*60/curBpm();return Math.max(p,Math.round(len/p)*p)}
function loudest(len){const an=song.an,w=Math.max(1,Math.floor(len*an.fps)),f=an.full;if(w>=f.length)return 0;let s=0;for(let i=0;i<w;i++)s+=f[i];let best=s,bi=0;for(let i=w;i<f.length;i++){s+=f[i]-f[i-w];if(s>best){best=s;bi=i-w+1}}return snapBeat(bi/an.fps)}
function findDrop(){const an=song.an,bar=4*60/curBpm(),e=t=>{const a=Math.floor(t*an.fps),b=Math.floor((t+bar*2)*an.fps);let s=0,c=0;for(let i=a;i<b&&i<an.full.length;i++){s+=an.full[i];c++}return c?s/c:0};
 let best=1.3,drop=0;const ts=[];if(useDowns())song.an.downs.forEach(t=>{if(t>=song.start+bar*2-0.01&&t<song.end-bar*2)ts.push(t)});else for(let t=song.start+bar*2;t<song.end-bar*2;t+=bar)ts.push(t);
 for(const t of ts){const r=e(t)/(e(t-bar*2)+1e-6);if(r>best){best=r;drop=t-song.start}}return drop}
function barLen(){return 4*60/curBpm()}
function useDowns(){return !!(song&&song.an.downs&&song.an.downs.length>1&&$('bpm').dataset.auto)}
function nearDown(t){const D=downsAll();let m=D[0];for(const x of D)if(Math.abs(x-t)<Math.abs(m-t))m=x;return m}
function downsAll(){const D=song.an.downs;return D[0]>0.05?[0].concat(D):D}   // v2.15: Songanfang geht immer
async function beatsAI(id,retry){const w=$('songWait');for(let k=0;k<600;k++){if(!song||song.id!==id)return;let r;
  try{r=await api('/api/beats?id='+encodeURIComponent(id)+(retry&&!k?'&retry=1':''))}catch(e){return}
  if(!song||song.id!==id)return;
  if(r.state==='done'){const an=song.an;an.beats=r.beats;an.downs=r.downbeats;an.ai=1;an.bpm=r.bpm;if(r.downbeats.length)an.bar0=r.downbeats[0];
   if($('bpm').dataset.auto)$('bpm').value=Math.round(r.bpm);
   w.textContent='Takt per KI erkannt: '+(Math.round(r.bpm*10)/10)+' BPM – der Ausschnitt rastet auf echte Taktanfänge ein.';setRegion(song.start,song.end);uBase('song');ev('beats_ai',{bpm:r.bpm,beats:r.beats.length});return}
  if(r.state==='error'||r.state==='unavailable'){w.textContent=(r.msg||'Takt-KI nicht verfügbar')+' – ich nutze die einfache Takt-Erkennung.';ev('beats_ai_fail',{msg:r.msg});return}
  if(r.msg)w.textContent=r.msg;await new Promise(z=>setTimeout(z,1500))}}
function snapBar(t,fine){if(fine)return snapBeat(t);if(useDowns())return nearDown(t);const b=barLen(),z=song.an.bar0||0;let v=z+Math.round((t-z)/b)*b;while(v<0)v+=b;return v}
function snapLen(len){const bar=barLen();return Math.max(bar,Math.round(len/bar)*bar)}
function setRegion(a,b,free){if(free){song.start=Math.max(0,a);song.end=Math.min(song.an.dur,b);info();draw();return}
 if(useDowns()){const D=downsAll(),d=song.an.dur;let i=D.indexOf(nearDown(Math.max(0,a)));if(i>=D.length-1)i=Math.max(0,D.length-2);
  const s0=D[i],want=Math.max(0.5,b-a);let j=i+1;while(j+1<D.length&&Math.abs(D[j+1]-s0-want)<Math.abs(D[j]-s0-want))j++;
  song.start=s0;song.end=Math.min(d,D[j]);const dr=findDrop();if(dr>0)$('drop').value=dr.toFixed(1);info();draw();return}
 const d=song.an.dur,bar=barLen();a=Math.max(0,Math.min(a,d-bar));song.start=snapBar(a);if(song.start>d-bar)song.start-=bar;let len=snapLen(Math.max(bar,b-a));
 while(song.start+len>d+0.05&&len>bar)len-=bar;song.end=Math.min(d,song.start+len);
 const dr=findDrop();if(dr>0)$('drop').value=dr.toFixed(1);info();draw()}
function info(){const len=song.end-song.start;$('songInfo').textContent=song.name+' · '+Math.round(curBpm())+' BPM'+($('bpm').dataset.auto?(song.an.ai?' (KI-Takt)':' (erkannt)'):'')+' · Ausschnitt '+fmt(song.start)+'–'+fmt(song.end)+' · '+len.toFixed(1)+' s · '+(useDowns()?song.an.downs.filter(x=>x>=song.start-0.01&&x<song.end-0.01).length:Math.round(len/barLen()))+' Takte'+($('drop').value?' · Drop bei '+$('drop').value+' s':'');
 $('length').disabled=true;$('length').title='Länge kommt aus dem Song-Ausschnitt'}
function draw(ph){const cv=$('wave'),W=cv.clientWidth,H=cv.clientHeight;if(!W)return;cv.width=W*devicePixelRatio;cv.height=H*devicePixelRatio;const c=cv.getContext('2d');c.scale(devicePixelRatio,devicePixelRatio);
 const an=song.an,d=an.dur,x=t=>t/d*W;c.fillStyle='rgba(255,214,10,.14)';c.fillRect(x(song.start),0,x(song.end)-x(song.start),H);
 const per=an.full.length/W;let mx=0;for(const v of an.full)if(v>mx)mx=v;
 for(let i=0;i<W;i++){let m=0;for(let j=Math.floor(i*per);j<Math.floor((i+1)*per);j++)m=Math.max(m,an.full[j]||0);const h=Math.max(1,m/mx*H*.9);const inR=i>=x(song.start)&&i<=x(song.end);c.fillStyle=inR?'#ffd60a':'#4a5070';c.fillRect(i,(H-h)/2,1,h)}
 const bar=barLen(),z=song.an.bar0||0;const line=(t,big)=>{c.fillStyle=big?'rgba(255,255,255,.45)':'rgba(255,255,255,.14)';c.fillRect(x(t),big?0:H*.78,1,big?H:H*.22)};
 if(useDowns())song.an.downs.forEach((t,i)=>line(t,i%4===0));else{let bi=Math.ceil(-z/bar);for(let t=z+bi*bar;t<d;t+=bar,bi++)line(t,bi%4===0)}
 c.fillStyle='#ffd60a';c.fillRect(x(song.start)-1,0,3,H);c.fillRect(x(song.end)-2,0,3,H);
 const dr=parseFloat($('drop').value);if(dr>0){c.fillStyle='#ff5a8f';c.fillRect(x(song.start+dr),0,2,H)}
 (song.lyr||[]).forEach(([a,b])=>{c.fillStyle='#4ade80';c.fillRect(x(a),2,Math.max(2,x(b)-x(a)-1),5)});
 if(song.lyr&&song.lyr.length){c.fillStyle='rgba(74,222,128,.9)';c.font='600 11px system-ui,sans-serif';c.textAlign='right';c.strokeStyle='rgba(11,12,18,.85)';c.lineWidth=3;c.strokeText('schon Text',W-6,22);c.fillText('schon Text',W-6,22);c.textAlign='left'}
 if(ph!=null){c.fillStyle='#fff';c.fillRect(x(ph),0,2,H)}}
async function loadSong(f){stopSong();const w=$('songWait');w.textContent='Lade Song hoch …';let j;
 try{const r=await fetch('/api/song',{method:'POST',headers:{'X-Filename':encodeURIComponent(f.name)},body:f});j=await r.json()}
 catch(e){w.textContent='Hochladen hat nicht geklappt. Läuft das Programm im Terminal noch?';return}
 if(j.error){w.textContent=j.error;return}
 await useSong(j,f.name);songLib()}
// v2.15 – „man sieht nicht, welcher Teil vom Song schon Text hat“: gespeicherte Zeilen als Balken über der Welle
async function songLyr(){if(!song)return;const id=song.id;try{const r=await api('/api/lyrics?id='+encodeURIComponent(id)+'&start=0&end='+song.an.dur);
 if(song&&song.id===id){song.lyr=(r.lines||[]).map(l=>[+l.s,+l.e]);draw()}}catch(e){}}
async function useSong(j,name){stopSong();const w=$('songWait');w.textContent='Song wird analysiert …';
 try{const ab=await (await fetch(j.preview)).arrayBuffer();const buf=await new Promise((res,rej)=>{const p=ac().decodeAudioData(ab,res,rej);if(p&&p.then)p.then(res,rej)});
  song={buf,an:analyze(buf),name,id:j.id,start:0,end:0};$('bpm').value=Math.round(song.an.bpm);$('bpm').dataset.auto='1';$('songUI').hidden=false;
  setRegion(0,Math.min(song.an.dur,20));w.textContent='Zieh in der Wellenform deinen Ausschnitt auf.';beatsAI(j.id);songLyr();
  ev('song',{name,bpm:Math.round(song.an.bpm),dur:Math.round(song.an.dur)})}
 catch(e){w.textContent='Analyse fehlgeschlagen ('+(e&&e.message||e)+'). Schick mir den Log.';ev('song_error',{name,err:String(e&&e.message||e)})}}
let LIB=[];async function songLib(){try{LIB=await api('/api/songs')}catch(e){LIB=[]}const s=$('songLib');s.length=1;LIB.forEach((x,i)=>{const o=document.createElement('option');o.value=i;o.textContent=x.name;s.appendChild(o)})}
const REC={fmt:'54',grade:'original',move:'rein'};try{Object.assign(REC,JSON.parse(localStorage.getItem('rec')||'{}'))}catch(e){}
/* ---- v2.29 Mini-Musikvideo: Aufnahme = nur das Bild. Song + Stelle + Text wie im Reel, der Server legt den Song drunter */
let RECLIB=[],RECF=null;async function recLib(){try{RECLIB=await api('/api/songs?mini=1')}catch(e){RECLIB=[]}const s=$('recLib');s.length=1;RECLIB.forEach((x,i)=>{const o=document.createElement('option');o.value=i;o.textContent=x.name;s.appendChild(o)})}
// v2.28: große Dateien (ProRes 4K = mehrere GB) – Fortschritt zeigen, danach wird umgewandelt (dauert je nach Länge ½–2 min)
function upXhr(url,f,hdr,onp){return new Promise((res,rej)=>{const x=new XMLHttpRequest();x.open('POST',url);x.setRequestHeader('X-RG-Token',TOKEN);
 Object.entries(hdr).forEach(([k,v])=>x.setRequestHeader(k,v));x.upload.onprogress=e=>{if(e.lengthComputable)onp(e.loaded/e.total)};x.upload.onload=()=>onp(1);
 x.onload=()=>{try{res(JSON.parse(x.responseText))}catch(e){rej(e)}};x.onerror=()=>rej(new Error('Netz'));x.send(f)})}
async function loadRec(f){const w=$('recWait'),mb=f.size/1e6,big=mb>400||/\.mov$/i.test(f.name);let j;
 const sz=mb>1000?(mb/1000).toFixed(1)+' GB':Math.round(mb)+' MB';$('recDrop').hidden=false;$('recStage').hidden=true;w.textContent='Lade „'+f.name+'“ ('+sz+') …';
 try{j=await upXhr('/api/song',f,{'X-Filename':encodeURIComponent(f.name),'X-Mini':'1'},p=>{w.textContent=p<1?'Lade „'+f.name+'“ ('+sz+') … '+Math.round(p*100)+' %':
   big?'Bereite vor: ProRes/4K wird in eine schnelle Arbeitskopie umgewandelt … kann 1–2 Minuten dauern':'Bereite vor …'})}
 catch(e){w.textContent='Hochladen hat nicht geklappt. Läuft das Programm noch?';return}
 if(j.error){w.textContent=j.error;return}useRec(j,f.name);recLib();return j}
// v2.47 – Schnittplatz als echte Timeline (Bericht 22.12.: „muss funktionieren wie bei Premiere: schneiden, Stelle rausnehmen, das Video läuft
// weiter, Teile nach vorne ziehen, wieder einfügen, länger/kürzer – und warum ist da ein ausgegrauter Bereich?“).
// Das GANZE Video liegt auf V1 (RECE = Stücke {a,b,fx} in Video-Zeit, immer lückenlos: Löschen → der Rest rückt nach und läuft weiter).
// V2 (RECV = {t,a,b,fx}, frei platziert) liegt über V1. RECX = Ablage: was du rausschneidest, bleibt greifbar. Fester Maßstab (Pixel je
// Sekunde) – vorher skalierte beim Ziehen alles mit, so wurde aus einem Griff am Rand plötzlich ein 2-Sekunden-Video.
let recAt=null,recSyncAt=null,recKey='',recDur=0,recProbe=null,recSeekT=0,recEdited=false;
let RECE=[],RECV=[],RECX=[],recSel=null,recT=0,recOutL=null,recTool='v',recClip=null,recStrip=null,recPps=0,recX0=0,recPhClick=false;
function recClear(){recAt=null;recSyncAt=null;recKey='';RECE=[];RECV=[];RECX=[];recSel=null;recT=0;recOutL=null;recPps=0;recX0=0;recEdited=false}
function useRec(j,name){RECF={id:j.id,name,prep:j.prep||''};recClear();RECC=null;recStrip=null;
 $('recDrop').hidden=true;$('recStage').hidden=false;
 const v=$('recVid');v.src='/song/'+encodeURIComponent(j.id);$('recVid2').src=v.src;$('recVid2').style.opacity=0;
 v.onloadedmetadata=()=>{RECF.dur=recDur=v.duration;$('recInfo').textContent=name+' · '+v.duration.toFixed(1)+' s'+(RECF.prep?' · umgewandelt':'');recSetup()};
 $('recInfo').textContent=name;$('recNew').hidden=false;try{localStorage.setItem('recLast',JSON.stringify(RECF))}catch(e){}
 api('/api/recstrip?id='+encodeURIComponent(j.id)).then(r=>{if(!r||!r.img||!RECF||RECF.id!==j.id)return;const im=new Image();
  im.onload=()=>{recStrip={im,n:r.n,cols:r.cols,dur:r.dur,w:im.naturalWidth/r.cols,h:im.naturalHeight/Math.ceil(r.n/r.cols)};recDraw()};im.src=r.img}).catch(()=>{});
 renderStepper();prevBox();ev('mini_rec',{name})}
const recL=()=>song?Math.max(0.5,song.end-song.start):8;
// v2.30 Zuschnitt: Rahmen im ganzen Bild (Anteile), Seitenverhältnis je Format, „Frei“ = selbst aufziehen
const FMT_AR={'54':1.25,'45':0.8,'169':16/9,'239':2.39,'11':1,'916':9/16};let RECC=null;
const recVA=()=>{const v=$('recVid');return v.videoWidth&&v.videoHeight?v.videoWidth/v.videoHeight:16/9};
function recArOut(){if(FMT_AR[REC.fmt])return FMT_AR[REC.fmt];return RECC?RECC.w*recVA()/RECC.h:recVA()}
function cropFit(){const r0=RECC&&RECC.r||0;if(RECC&&RECC.bw){const c=RECC;RECC={x:c.x+c.w/2-c.bw/2,y:c.y+c.h/2-c.bh/2,w:c.bw,h:c.bh}}const va=recVA(),ar=FMT_AR[REC.fmt]||(RECC?RECC.w*va/RECC.h:va),c=RECC||{x:0,y:0,w:1,h:1},cx=c.x+c.w/2,cy=c.y+c.h/2;
 let w=1,h=va/ar;if(h>1){h=1;w=ar/va}if(RECC&&!FMT_AR[REC.fmt]){w=Math.min(1,c.w);h=Math.min(1,c.h)}
 RECC={w,h,x:Math.max(0,Math.min(1-w,cx-w/2)),y:Math.max(0,Math.min(1-h,cy-h/2))};cropRot(r0)}
function recAvail(){const box=$('recBox'),st=$('recStage'),card=st.closest('.card');if(!matchMedia('(min-width:981px) and (min-height:600px)').matches||!card)return Math.min(innerHeight*0.4,420);
 const cs=getComputedStyle(card);let used=parseFloat(cs.paddingTop)+parseFloat(cs.paddingBottom)+(st.offsetHeight-box.offsetHeight);
 for(const ch of card.children){if(ch!==st&&!ch.hidden&&ch.offsetParent)used+=ch.offsetHeight+12}return Math.max(150,Math.min(640,card.clientHeight-used-6))}
function recLayout(){const box=$('recBox'),st=$('recStage');if(!st.clientWidth)return;const va=recVA(),maxH=recAvail();
 const w=Math.min(st.clientWidth,maxH*va);box.style.width=w+'px';box.style.height=(w/va)+'px';cropDraw();recTlDraw()}
function cropDraw(){const c=RECC,el=$('recCrop');if(!c)return;el.style.left=(c.x*100)+'%';el.style.top=(c.y*100)+'%';el.style.width=(c.w*100)+'%';el.style.height=(c.h*100)+'%';
 if(!recProbe)recVidTf(1);dialDraw()}
// v2.47 – Drehen wie in Apple Fotos: der Rahmen bleibt gerade, das Video dreht sich darunter (um die Rahmenmitte) und der Rahmen wird nur
// so weit kleiner, dass keine schwarzen Ecken reinkommen. bw/bh = deine Größe ohne Drehung – zurück auf 0° ist wieder alles wie vorher.
function recVidTf(z){const c=RECC;if(!c)return;['recVid','recVid2'].forEach(id=>{const v=$(id);v.style.transformOrigin=((c.x+c.w/2)*100)+'% '+((c.y+c.h/2)*100)+'%';
 v.style.transform=(c.r?'rotate('+(-c.r).toFixed(3)+'deg) ':'')+(z!==1?'scale('+z.toFixed(5)+')':'')})}
function cropKeep(c){const va=recVA(),r=Math.abs(c.r||0)*Math.PI/180;if(!r)return c;const co=Math.cos(r),si=Math.sin(r),W=c.w*va,H=c.h,ex=(W*co+H*si)/2,ey=(W*si+H*co)/2,k=Math.min(1,va/2/ex,0.5/ey),X=ex*k/va,Y=ey*k,
  cx=Math.max(X,Math.min(1-X,c.x+c.w/2)),cy=Math.max(Y,Math.min(1-Y,c.y+c.h/2)),w=c.w*k,h=c.h*k;return Object.assign({},c,{w,h,x:cx-w/2,y:cy-h/2})}
function cropRot(r){if(!RECC)return;r=Math.max(-45,Math.min(45,Math.round(r*10)/10))||0;const w=RECC.bw||RECC.w,h=RECC.bh||RECC.h,cx=RECC.x+RECC.w/2,cy=RECC.y+RECC.h/2;
 RECC=cropKeep({w,h,x:Math.max(0,Math.min(1-w,cx-w/2)),y:Math.max(0,Math.min(1-h,cy-h/2)),r,bw:w,bh:h});cropDraw()}
const dialTxt=r=>(r>0?'+':r<0?'−':'')+Math.abs(r).toFixed(1).replace('.',',').replace(',0','')+'°';
function dialDraw(){const cv=$('recDial');if(!cv||!cv.clientWidth)return;const W=cv.clientWidth,H=44,dpr=devicePixelRatio||1,PW=Math.round(W*dpr);if(cv.width!==PW){cv.width=PW;cv.height=H*dpr}const c=cv.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,H);
 const r=RECC&&RECC.r||0,m=W/2;c.textAlign='center';c.font='600 10px system-ui,sans-serif';
 for(let d=-45;d<=45;d++){const x=m+(d-r)*DIAL;if(x<4||x>W-4)continue;const big=d%5===0,al=Math.pow(1-Math.abs(x-m)/(W/2),0.7),on=r&&(d>0)===(r>0)&&Math.abs(d)<=Math.abs(r)&&d!==0||d===0;
  c.fillStyle=on?'rgba(255,214,10,'+al+')':'rgba(255,255,255,'+(big?0.9:0.4)*al+')';c.fillRect(x-0.75,big?22:26,1.5,big?16:9);if(big&&Math.abs(x-m)>13){c.fillStyle='rgba(154,161,192,'+al+')';c.fillText(d,x,14)}}
 c.fillStyle='#ffd60a';c.fillRect(m-1.25,17,2.5,25);c.font='700 12px system-ui,sans-serif';$('recDeg').textContent=dialTxt(r)}
const DIAL=11;
function dialDone(){uPush({k:'set',el:'Mini Neigung',v:dialTxt(RECC&&RECC.r||0),where:'Bild'});uSync('rec','Drehen');$('recBox').classList.remove('drag');prevBox();recCapStill();fxPrevSoon()}
{const cv=$('recDial');let d=null,wT=0;
 cv.onpointerdown=e=>{if(!RECC||e.button>0)return;recStop();$('recFxImg').hidden=true;d={x:e.clientX,r:RECC.r||0,mv:false};cv.setPointerCapture(e.pointerId);e.preventDefault()};
 cv.onpointermove=e=>{if(!d)return;const dx=e.clientX-d.x;if(!d.mv&&Math.abs(dx)<3)return;d.mv=true;$('recBox').classList.add('drag');const st=e.shiftKey?0.1:0.5;cropRot(Math.round((d.r-dx/DIAL)/st)*st)};
 cv.onpointerup=cv.onpointercancel=e=>{if(!d)return;const o=d;d=null;if(!o.mv&&e.type==='pointerup'){const r=cv.getBoundingClientRect();cropRot(Math.round(o.r+(e.clientX-r.left-r.width/2)/DIAL))}dialDone()};
 cv.ondblclick=()=>{cropRot(0);dialDone()};
 cv.addEventListener('wheel',e=>{if(!RECC)return;e.preventDefault();recStop();d=null;cv._a=(cv._a||0)+(Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY);const n=Math.trunc(cv._a/12);if(n){cv._a-=n*12;cropRot((RECC.r||0)+n*0.5);clearTimeout(wT);wT=setTimeout(dialDone,350)}},{passive:false});
 const stp=n=>()=>{if(!RECC)return;recStop();cropRot(Math.round(((RECC.r||0)+n)*2)/2);dialDone()};$('recRm').onclick=stp(-0.5);$('recRp').onclick=stp(0.5);$('recDeg').onclick=()=>{if(RECC){cropRot(0);dialDone()}}}
window.addEventListener('resize',()=>{if(STEP==='rec')recLayout()});
if(window.ResizeObserver)new ResizeObserver(()=>requestAnimationFrame(()=>{if(STEP==='rec'&&RECF)recLayout()})).observe($('recStage').closest('.card'));
// v2.41 – „dämlich, dass man das nicht von jeder Seite packen kann“: 4 Ecken + 4 Kanten. Festes Format: Ecke = Größe (gegenüber bleibt
// stehen), Kante = Größe um die Mitte der anderen Achse; Frei: jede Seite einzeln.
{let op=null;const box=$('recBox');
 box.onpointerdown=e=>{if(!RECC||e.button>0||e.target.id==='recGrid')return;const r=box.getBoundingClientRect(),px=(e.clientX-r.left)/r.width,py=(e.clientY-r.top)/r.height;
  const h=e.target.dataset&&e.target.dataset.h,inside=px>=RECC.x&&px<=RECC.x+RECC.w&&py>=RECC.y&&py<=RECC.y+RECC.h,mode=h||(inside?'move':'jump');
  if(mode==='jump'){RECC.x=Math.max(0,Math.min(1-RECC.w,px-RECC.w/2));RECC.y=Math.max(0,Math.min(1-RECC.h,py-RECC.h/2));RECC=cropKeep(RECC);cropDraw()}
  op={mode,r,px,py,c:Object.assign({},RECC)};box.classList.add('drag');box.setPointerCapture(e.pointerId);e.preventDefault()};
 box.onpointermove=e=>{if(!op)return;const px=Math.max(0,Math.min(1,(e.clientX-op.r.left)/op.r.width)),py=Math.max(0,Math.min(1,(e.clientY-op.r.top)/op.r.height)),c=op.c;
  if(op.mode==='move'||op.mode==='jump'){RECC=Object.assign({},c,{x:Math.max(0,Math.min(1-c.w,c.x+px-op.px)),y:Math.max(0,Math.min(1-c.h,c.y+py-op.py))});RECC=cropKeep(RECC);cropDraw();return}
  const va=recVA(),ar=FMT_AR[REC.fmt],m=op.mode,MIN=0.1;let x0=c.x,y0=c.y,x1=c.x+c.w,y1=c.y+c.h;
  if(m.includes('w'))x0=Math.min(px,x1-MIN);if(m.includes('e'))x1=Math.max(px,x0+MIN);if(m.includes('n'))y0=Math.min(py,y1-MIN);if(m.includes('s'))y1=Math.max(py,y0+MIN);
  if(ar){const k=va/ar;let w=x1-x0,hh=y1-y0;                    // h = w·va/ar (Anteile)
   if(m.length===2){if(w*k>hh)hh=w*k;else w=hh/k;const ax=m.includes('w')?c.x+c.w:c.x,ay=m.includes('n')?c.y+c.h:c.y;
    const lim=Math.min(m.includes('w')?ax:1-ax,(m.includes('n')?ay:1-ay)/k);w=Math.min(w,lim);hh=w*k;x0=m.includes('w')?ax-w:ax;y0=m.includes('n')?ay-hh:ay}
   else{const cx=c.x+c.w/2,cy=c.y+c.h/2;if(m==='n'||m==='s'){w=hh/k}else{hh=w*k}
    const ay=m==='n'?c.y+c.h:c.y,ax=m==='w'?c.x+c.w:c.x;
    if(m==='n'||m==='s'){w=Math.min(w,2*Math.min(cx,1-cx),(m==='n'?ay:1-ay)/k);hh=w*k;x0=cx-w/2;y0=m==='n'?ay-hh:ay}
    else{hh=Math.min(hh,2*Math.min(cy,1-cy),(m==='w'?ax:1-ax)*k);w=hh/k;y0=cy-hh/2;x0=m==='w'?ax-w:ax}}
   x1=x0+w;y1=y0+hh}
  RECC=cropKeep({x:Math.max(0,x0),y:Math.max(0,y0),w:Math.min(1,x1)-Math.max(0,x0),h:Math.min(1,y1)-Math.max(0,y0),r:c.r||0});RECC.bw=RECC.w;RECC.bh=RECC.h;cropDraw()};
 box.onpointerup=box.onpointercancel=()=>{box.classList.remove('drag');if(op){op=null;uPush({k:'set',el:'Mini Zuschnitt',v:REC.fmt+' '+['x','y','w','h'].map(k=>RECC[k].toFixed(2)).join(','),where:'Bild'});uSync('rec','Zuschnitt');prevBox();recCapStill();fxPrevSoon()}}}
// ---- Timeline-Rechnung
const recOwn=()=>ownSound(),recLen=x=>x.b-x.a,recRt=t=>Math.round(t*30)/30;
function recV1L(){return RECE.reduce((s,x)=>s+recLen(x),0)}
function recStarts(){const o=[];let acc=0;RECE.forEach(x=>{o.push(acc);acc+=recLen(x)});return o}
function recCap(){return recOwn()?recV1L():Math.min(recL(),recOutL||1e9)}      // länger kann das Video nicht werden (Song-Stelle bzw. gekürzt)
// Was am Ende zu sehen ist: V2 über V1, bis zur ersten Lücke oder bis der Song zu Ende ist
function recFlat(){const st=recStarts(),cap=recCap(),P=new Set([0]),out=[];st.forEach((t,i)=>{P.add(t);P.add(t+recLen(RECE[i]))});RECV.forEach(x=>{P.add(x.t);P.add(x.t+recLen(x))});
 const pts=[...P].sort((a,b)=>a-b);
 for(let k=0;k<pts.length-1;k++){const p=pts[k],q=Math.min(cap,pts[k+1]);if(p>=cap-1e-3)break;if(pts[k+1]-p<0.004)continue;const m=(p+pts[k+1])/2;
  let ln=2,i=RECV.findIndex(x=>m>=x.t&&m<x.t+recLen(x)),a;if(i>=0)a=RECV[i].a+p-RECV[i].t;else{ln=1;i=RECE.findIndex((x,j)=>m>=st[j]&&m<st[j]+recLen(x));if(i<0)break;a=RECE[i].a+p-st[i]}
  const L=out[out.length-1];if(L&&L.ln===ln&&L.i===i)L.t1=q;else out.push({t0:p,t1:q,a,ln,i})}
 return out}
function recTotal(){const f=recFlat();return f.length?f[f.length-1].t1:0.1}
function recMap(t,F){F=F||recFlat();if(!F.length)return{k:-1,ln:0,i:-1,s:0};let k=F.findIndex(x=>t<x.t1);if(k<0)k=F.length-1;const x=F[k];return{k,ln:x.ln,i:x.i,s:x.a+Math.max(0,Math.min(t,x.t1)-x.t0)}}
const recObj=s=>s&&((s.ln===1?RECE:RECV)[s.i]||null);
const recPos=s=>s.ln===1?recStarts()[s.i]:RECV[s.i].t;
const recInSync=(x,t0)=>!recOwn()&&recSyncAt!=null&&Math.abs((x.a-t0)-recSyncAt)<0.06;
function recDefault(){const d=recDur;RECV=[];RECX=[];recOutL=null;
 if(recOwn())RECE=[{a:song.start,b:Math.min(d,song.end)}];else{const a=recSyncAt!=null&&recSyncAt>0&&recSyncAt<d-1?recSyncAt:0;RECE=[{a,b:d}];if(a>0.5)RECX=[{a:0,b:a}]}
 recSel=null;recT=0;recEdited=false;recAt=RECE[0].a;recPps=0;recX0=0}
function recMsg(t){$('recMsg').textContent=t||''}
function recChanged(lab,v){recEdited=true;recAt=RECE.length?RECE[0].a:0;recT=Math.max(0,Math.min(recT,recTotal()));
 uPush({k:'set',el:'Mini '+lab,v:v||RECE.map(x=>fmt(x.a)+'–'+fmt(x.b)).join(' | ')+(RECV.length?' · V2 '+RECV.map(x=>fmt(x.a)+'–'+fmt(x.b)+' @'+fmt(x.t)).join(' | '):''),where:'Bild'});uSync('rec',lab);recDraw()}
const recPart=(x,a,b)=>Object.assign({a,b},x.fx?{fx:Object.assign({},x.fx)}:{});   // Teil eines Stücks behält seinen Effekt
// ---- Ansicht: Zeit ↔ Pixel
const RG=30,RY={r:[0,20],t:[21,15],v2:[39,36],v1:[78,52],s:[133,30]},RH=166;
const recW=()=>Math.max(200,$('recTl').clientWidth-RG);
function recMaxT(){return Math.max(recV1L(),recOwn()?0:recL(),...RECV.map(x=>x.t+recLen(x)))}
const recSpan=()=>Math.max(recMaxT(),recDur,recOwn()?0:recL())*1.03,recMinPps=()=>recW()/recSpan(),recTX=t=>RG+(t-recX0)*recPps,recXT=x=>recX0+(x-RG)/recPps;
function recFit(all){const v=recV1L(),L=recOwn()?v:recL(),span=all||v<=L*1.35?recMaxT()*1.03:L*1.35;recPps=recW()/span;recX0=0}
function recViewFix(){if(!recPps)recFit();if(recDn&&!recDn.drag)return;   // beim Rand-Ziehen bleibt der Maßstab stehen
 recPps=Math.max(recMinPps(),Math.min(600,recPps));recX0=Math.max(0,Math.min(recX0,recSpan()-recW()/recPps))}
function recZoom(k,at){if(at==null){at=recT;const x=recTX(at);if(x<RG||x>RG+recW())at=recX0+recW()/recPps/2}const x=recTX(at);recPps=Math.max(recMinPps(),Math.min(600,recPps*k));recX0=at-(x-RG)/recPps;recTlDraw()}
function recFollow(page){const w=recW()/recPps;if(recT<recX0)recX0=recT-(page?0:w*0.02);else if(recT>recX0+w)recX0=page?recT:recT-w*0.98;else return false;recTlDraw();return true}
// ---- Zeichnen
function recDraw(){recShelfDraw();recTlDraw();if(typeof fxUI==='function')fxUI()}
let recWP=null,recWK='';
function recPeaks(){if(!song||!song.buf)return null;if(recWK===song.id)return recWP;const d=song.buf.getChannelData(0),h=Math.floor(song.buf.sampleRate/200),n=Math.floor(d.length/h);recWP=new Float32Array(n);
 for(let i=0;i<n;i++){let m=0;for(let j=i*h,e=j+h;j<e;j+=3){const v=Math.abs(d[j]);if(v>m)m=v}recWP[i]=m}let mx=0.02;for(const v of recWP)if(v>mx)mx=v;for(let i=0;i<n;i++)recWP[i]/=mx;recWK=song.id;return recWP}
function rrect(c,x,y,w,h,r){r=Math.max(0,Math.min(r,w/2,h/2));c.beginPath();c.moveTo(x+r,y);c.arcTo(x+w,y,x+w,y+h,r);c.arcTo(x+w,y+h,x,y+h,r);c.arcTo(x,y+h,x,y,r);c.arcTo(x,y,x+w,y,r);c.closePath()}
function recThumb(c,s,x,y,w,h){const S=recStrip;if(!S)return;const k=Math.max(0,Math.min(S.n-1,Math.round(s/S.dur*S.n)));c.drawImage(S.im,(k%S.cols)*S.w,Math.floor(k/S.cols)*S.h,S.w,S.h,x,y,w,h)}
function recClipPaint(c,x,o,row,sel,W,o2){const y=RY[row][0],h=RY[row][1],w=recLen(o)*recPps,L=Math.max(RG-20,x),R=Math.min(W+20,x+w);if(R<=L||w<1)return;o2=o2||{};
 c.save();c.globalAlpha=o2.alpha||1;rrect(c,x+0.5,y,Math.max(1.5,w-1),h,5);c.fillStyle=row==='v2'?'#2b2350':'#1d2744';c.fill();c.save();c.clip();
 if(recStrip){const tw=Math.max(12,h*recStrip.w/recStrip.h);for(let k=Math.floor((L-x)/tw);x+k*tw<R;k++)recThumb(c,o.a+(k*tw+tw/2)/recPps,x+k*tw,y,tw+0.5,h)}
 const g=c.createLinearGradient(0,y+h-20,0,y+h);g.addColorStop(0,'rgba(0,0,0,0)');g.addColorStop(1,'rgba(0,0,0,.72)');c.fillStyle=g;c.fillRect(L,y+h-20,R-L,20);
 if(o.fx&&typeof FXN!=='undefined'){const q=c.createLinearGradient(x,0,x+Math.max(60,w),0);q.addColorStop(0,o.fx.h?'#ff3c6e':'#7b5cff');q.addColorStop(1,o.fx.h?'#ff7a3c':'#ff5ad1');c.fillStyle=q;c.fillRect(L,y,R-L,13)}
 c.fillStyle='#fff';c.textBaseline='alphabetic';const lx=Math.max(x,RG)+6;
 if(R-lx>26){c.font='700 10.5px system-ui,sans-serif';c.fillText(recLen(o).toFixed(1).replace('.',',')+' s'+(o2.sync?' · 🎯':''),lx,y+h-5);if(o.fx&&typeof FXN!=='undefined'){c.font='700 9px system-ui,sans-serif';c.fillText('✨ '+FXN[o.fx.m],lx,y+10)}}
 c.restore();rrect(c,x+1,y+0.5,Math.max(1,w-2),h-1,5);c.lineWidth=sel?2.5:1;c.strokeStyle=sel?'#ffd60a':row==='v2'?'#8f7bff':'rgba(140,160,220,.55)';c.stroke();
 if(sel&&w>22){c.fillStyle='#ffd60a';for(const ex of[x+1,x+w-7]){rrect(c,ex,y+h/2-12,6,24,3);c.fill()}c.fillStyle='rgba(0,0,0,.55)';c.fillRect(x+3.5,y+h/2-6,1,12);c.fillRect(x+w-4.5,y+h/2-6,1,12)}c.restore()}
let recDn=null;                                                                 // laufendes Ziehen
function recOff(j){const d=recDn;if(!d||d.m!=='l'||d.ln!==1||!d.moved)return 0;const g=RECE[d.i].a-d.a0;return j>=d.i?(d.i===0&&g<0?0:g):0}   // linken Rand ziehen: die Kante folgt der Maus, die Lücke schließt sich beim Loslassen
function recTlDraw(){const cv=$('recCv');if(!cv||!recDur||!RECE.length||!song)return;const W=$('recTl').clientWidth;if(!W)return;recViewFix();const dpr=devicePixelRatio||1,PW=Math.round(W*dpr),PH=Math.round(RH*dpr);
 if(cv.width!==PW||cv.height!==PH){cv.width=PW;cv.height=PH}const c=cv.getContext('2d');c.setTransform(dpr,0,0,dpr,0,0);c.clearRect(0,0,W,RH);
 const own=recOwn(),Tend=recTotal(),st=recStarts(),v1=recV1L(),x=recTX,d=recDn;
 for(const k of['v2','v1','s']){c.fillStyle='#0d1020';c.fillRect(RG,RY[k][0],W-RG,RY[k][1])}
 // Lineal + Takt
 const step=[0.1,0.2,0.5,1,2,5,10,30,60,120].find(s=>s*recPps>=64)||300,sub=step/5;c.font='600 10px system-ui,sans-serif';c.textBaseline='alphabetic';
 for(let k=Math.floor(recX0/sub);k*sub<=recXT(W);k++){const t=k*sub,X=x(t);if(X<RG-1)continue;const big=k%5===0;c.fillStyle=big?'rgba(255,255,255,.5)':'rgba(255,255,255,.18)';c.fillRect(X,big?11:15,1,big?9:5);
  if(big){c.fillStyle='#9aa1c0';c.fillText(step<1?fmt(t):Math.floor(t/60)+':'+String(Math.round(t%60)).padStart(2,'0'),X+3,10)}}
 if(!own&&song.an&&song.an.downs)for(const b of song.an.downs){const t=b-song.start;if(t<0||t>recL())continue;const X=x(t);if(X<RG||X>W)continue;c.fillStyle='rgba(255,214,10,.16)';c.fillRect(X,RY.v2[0],1,RY.s[0]+RY.s[1]-RY.v2[0])}
 c.save();c.beginPath();c.rect(RG,0,W-RG,RH);c.clip();
 // V1, V2
 RECE.forEach((o,i)=>recClipPaint(c,x(st[i]+recOff(i)),o,'v1',recSel&&recSel.ln===1&&recSel.i===i,W,{alpha:d&&d.drag&&!d.copy&&d.ln===1&&d.i===i?0.3:1,sync:recInSync(o,st[i])}));
 RECV.forEach((o,i)=>recClipPaint(c,x(o.t),o,'v2',recSel&&recSel.ln===2&&recSel.i===i,W,{alpha:d&&d.drag&&!d.copy&&d.ln===2&&d.i===i?0.3:1,sync:recInSync(o,o.t)}));
 // Ton
 const pk=recPeaks(),[sy,sh]=RY.s;const wave=(t0,s0,len)=>{const X0=Math.max(RG,x(t0)),X1=Math.min(W,x(t0+len));if(X1<=X0)return;rrect(c,x(t0)+0.5,sy,Math.max(2,len*recPps-1),sh,5);c.fillStyle='#12352b';c.fill();if(!pk)return;c.fillStyle='#4fd6a0';
  for(let X=Math.floor(X0);X<X1;X+=2){const a=Math.floor((s0+recXT(X)-t0)*200),b=Math.max(a+1,Math.floor((s0+recXT(X+2)-t0)*200));let m=0;for(let j=Math.max(0,a);j<b&&j<pk.length;j++)if(pk[j]>m)m=pk[j];const h=Math.max(1,m*(sh-5));c.fillRect(X,sy+(sh-h)/2,1.4,h)}};
 if(own)RECE.forEach((o,i)=>wave(st[i],o.a,recLen(o)));else wave(0,song.start,recL());
 // Text
 const so=+(($('capShift')||{}).value)||0;c.font='600 10px system-ui,sans-serif';
 for(const o of capsEdl(typeof CAPS!=='undefined'?CAPS:[])){const X=x(o.s+so),w=(o.e-o.s)*recPps;if(X>W||X+w<RG)continue;rrect(c,X+0.5,RY.t[0],Math.max(2,w-1),RY.t[1]-1,3);c.fillStyle='rgba(126,231,135,.24)';c.fill();if(w>16){c.save();c.clip();c.fillStyle='#c9f7cf';c.fillText(o.t,Math.max(RG,X)+4,RY.t[0]+11);c.restore()}}
 // Ende: alles dahinter ist da, kommt aber nicht ins Video – und da steht auch, warum
 const mt=recMaxT(),eX=x(Tend);if(mt>Tend+0.04){c.fillStyle='rgba(8,9,18,.45)';c.fillRect(eX,RY.t[0],Math.max(0,x(mt)-eX),RH-RY.t[0])}
 const say=(t,y)=>{c.font='600 11px system-ui,sans-serif';const w=c.measureText(t).width+16,X=Math.max(RG,eX)+8;if(X+w>W-2)return;rrect(c,X,y,w,20,6);c.fillStyle='rgba(0,0,0,.75)';c.fill();c.fillStyle='#ffd60a';c.fillText(t,X+8,y+14)};
 if(!own&&Tend>=recCap()-0.04&&v1>Tend+0.04)say(recOutL?'Hier hört dein Video auf':'Song zu Ende – Rest bleibt draußen',sy+5);
 else if(!own&&Tend<recCap()-0.04)say('Kein Bild mehr – Video hört hier auf',RY.v1[0]+16);
 c.fillStyle='#ffd60a';c.fillRect(eX-1,0,2,RH);rrect(c,eX-31,0,31,13,3);c.fill();c.fillStyle='#111';c.font='800 9px system-ui,sans-serif';c.fillText('ENDE',eX-28,10);
 if(!own){const X=x(recCap());c.fillStyle='#4fd6a0';rrect(c,X-7,sy+4,6,sh-8,3);c.fill()}
 // Ziehen: Geist + Einfüge-Strich / Platz auf V2, Raster-Linie
 if(d&&d.drag){const T=d.tgt;if(T&&T.ln===1){const X=x(T.t);c.fillStyle='#7ee787';c.fillRect(X-1.5,RY.v1[0]-5,3,RY.v1[1]+10);c.beginPath();c.moveTo(X-6,RY.v1[0]-8);c.lineTo(X+6,RY.v1[0]-8);c.lineTo(X,RY.v1[0]-1);c.fill()}
  else if(T&&T.ln===2)recClipPaint(c,x(T.t),d.obj,'v2',true,W,{alpha:0.85})}
 if(d&&d.snap!=null){c.fillStyle='#ffd60a';c.fillRect(x(d.snap)-0.5,RY.t[0],1.5,RH-RY.t[0])}
 c.restore();
 // Spurnamen
 c.fillStyle='#0b0d18';c.fillRect(0,0,RG-1,RH);c.fillStyle='#8088a8';c.font='700 11px system-ui,sans-serif';[['V2','v2'],['V1','v1'],['♪','s'],['T','t']].forEach(([n,k])=>c.fillText(n,7,RY[k][0]+RY[k][1]/2+4));
 recPhDraw();const mx=recSpan(),vw=recW()/recPps,b=$('recSbT');b.style.left=(recX0/mx*100)+'%';b.style.width=Math.min(100,vw/mx*100)+'%'}
function recPhDraw(){const X=recTX(recT),p=$('recTlPh');p.style.left=X+'px';p.hidden=X<RG-1||X>RG+recW()+1;$('recTime').textContent=fmt(recT)+' / '+fmt(recTotal())}
function recShelfDraw(){const s=$('recShelf'),was=s.hidden;s.hidden=!RECX.length;const box=$('recShelfB');box.innerHTML='';
 RECX.forEach((o,i)=>{const e=document.createElement('div');e.className='sx';e.dataset.i=i;e.title='Reinziehen – oder klicken = am Spielkopf einfügen';const c=document.createElement('canvas');c.width=128;c.height=72;if(recStrip){const r=recStrip.w/recStrip.h,k=Math.max(128/r,72);recThumb(c.getContext('2d'),o.a+0.1,64-k*r/2,36-k/2,k*r,k)}
  const b=document.createElement('b');b.textContent=recLen(o).toFixed(1).replace('.',',')+' s';e.append(c,b);e.onpointerdown=ev=>recShelfDown(ev,i);box.appendChild(e)});
 if(was!==s.hidden)requestAnimationFrame(recLayout)}
// ---- Vorschau
function recSeek(t){const v=$('recVid');clearTimeout(recSeekT);recSeekT=setTimeout(()=>{$('recVid2').style.opacity=0;try{v.currentTime=Math.max(0,Math.min(t,(recDur||t)-0.05))}catch(e){}},16)}
function recShowTl(t){fxPrevSoon();recT=Math.max(0,Math.min(recTotal(),t));recSeek(recMap(recT).s);$('recTag').textContent='';recFollow();recPhDraw();recCapStill()}
function recShowEdge(s,txt){recSeek(s);$('recTag').textContent=txt;$('recFxImg').hidden=true}
// ---- Schneiden (Klinge, S, ⌘K)
function recCutAt(ln,i,t){const x=(ln===1?RECE:RECV)[i],t0=recPos({ln,i}),s=x.a+recRt(t)-t0;if(s-x.a<0.066||x.b-s<0.066){recMsg('Zu nah am Rand zum Schneiden');return false}
 if(ln===1)RECE.splice(i,1,recPart(x,x.a,s),recPart(x,s,x.b));else RECV.splice(i,1,Object.assign(recPart(x,x.a,s),{t:x.t}),Object.assign(recPart(x,s,x.b),{t:x.t+s-x.a}));
 if(recSel&&recSel.ln===ln&&recSel.i>i)recSel.i++;recChanged('Geschnitten',fmt(t));recMsg('✂ '+fmt(t));return true}
function recAtT(t){const m=recMap(t),st=recStarts();if(recSel){const x=recObj(recSel),p=x?recPos(recSel):0;if(x&&t>p&&t<p+recLen(x))return recSel}
 return m.i>=0&&t<recTotal()-1e-3?{ln:m.ln,i:m.i}:(()=>{const i=RECE.findIndex((x,j)=>t>=st[j]&&t<st[j]+recLen(x));return i<0?null:{ln:1,i}})()}
function recSplit(){const h=recAtT(recT);if(h)recCutAt(h.ln,h.i,recT)}
// ---- Rausnehmen: V1 rückt nach, das Stück liegt danach in der Ablage
function recShelve(o){RECX.push(recPart(o,o.a,o.b));if(RECX.length>24)RECX.shift()}
function recTake(s,shelf){const x=recObj(s);if(!x)return null;if(s.ln===1){if(RECE.length===1){recMsg('Ein Stück muss auf V1 bleiben');return null}
  const t0=recPos(s),l=recLen(x);RECE.splice(s.i,1);if(recT>t0)recT=Math.max(t0,recT-l)}else RECV.splice(s.i,1);if(shelf)recShelve(x);return x}
function recDelete(){if(!recSel){recMsg('Erst ein Stück antippen');return}const x=recTake(recSel,true);if(!x)return;recSel=null;recChanged('Gelöscht',fmt(x.a)+'–'+fmt(x.b));recShowTl(recT);recMsg('🗑 '+recLen(x).toFixed(1).replace('.',',')+' s raus – liegt in der Ablage')}
// Q / W wie in Premiere: vom letzten Schnitt bis zum Spielkopf weg / vom Spielkopf bis zum nächsten Schnitt weg
function recRipple(left){const st=recStarts(),i=RECE.findIndex((x,j)=>recT>=st[j]-1e-3&&recT<st[j]+recLen(x)-1e-3);if(i<0)return;const x=RECE[i],s=x.a+recRt(recT)-st[i];
 if(left?s-x.a<0.03:x.b-s<0.03)return;if((left?x.b-s:s-x.a)<0.066){recSel={ln:1,i};recDelete();return}
 recShelve(left?recPart(x,x.a,s):recPart(x,s,x.b));if(left){x.a=s;recT=st[i]}else x.b=s;recChanged(left?'Links weg':'Rechts weg',fmt(s));recShowTl(recT)}
// ---- Einfügen
function recPutV1(o,k){RECE.splice(k,0,recPart(o,o.a,o.b));recSel={ln:1,i:k}}
function recPutAt(o,t){const st=recStarts();let k=RECE.length;for(let i=0;i<RECE.length;i++){const e=st[i]+recLen(RECE[i]);if(t<=st[i]+0.066){k=i;break}if(t<e-0.066){const x=RECE[i],s=x.a+t-st[i];RECE.splice(i,1,recPart(x,x.a,s),recPart(x,s,x.b));k=i+1;break}}recPutV1(o,k);return recStarts()[k]}
// V2: was drunterliegt, wird überschrieben (wie Premiere)
function recPutV2(o,t){const e=t+recLen(o),keep=[];for(const x of RECV){const p=x.t,q=x.t+recLen(x);if(q<=t+1e-3||p>=e-1e-3){keep.push(x);continue}
  if(p<t-0.05)keep.push(Object.assign(recPart(x,x.a,x.a+t-p),{t:p}));if(q>e+0.05)keep.push(Object.assign(recPart(x,x.a+e-p,x.b),{t:e}));if(p>=t-0.05&&q<=e+0.05)recShelve(x)}
 const n=Object.assign(recPart(o,o.a,o.b),{t});keep.push(n);RECV=keep.sort((a,b)=>a.t-b.t);recSel={ln:2,i:RECV.indexOf(n)}}
function recPaste(o,lab){const t=recPutAt(o,recRt(recT));recT=t;recChanged(lab,fmt(o.a)+'–'+fmt(o.b));recShowTl(t+0.001);recMsg('＋ '+recLen(o).toFixed(1).replace('.',',')+' s eingefügt')}
// ---- Einrasten: Spielkopf, Schnitte, Takt, Text (⌘ halten = frei)
function recSnaps(skip){const o=[0,recT],st=recStarts();if(!recOwn()){o.push(recL());if(song.an&&song.an.downs)song.an.downs.forEach(b=>{const t=b-song.start;if(t>0&&t<recL())o.push(t)})}
 if(!skip||skip.ln!==1||skip.move)st.forEach((t,i)=>o.push(t,t+recLen(RECE[i])));RECV.forEach((x,i)=>{if(!(skip&&skip.ln===2&&skip.i===i))o.push(x.t,x.t+recLen(x))});if(!recOwn()&&typeof CAPS!=='undefined')CAPS.forEach(c=>o.push(c.s));return o}
function recSnap(t,S,e){if(e&&(e.metaKey||e.ctrlKey))return null;let b=null;for(const s of S)if(Math.abs(s-t)*recPps<=7&&(b==null||Math.abs(s-t)<Math.abs(b-t)))b=s;return b}
function recGhost(on,x,y,txt){let g=$('recGhost');if(!g){g=document.createElement('div');g.id='recGhost';document.body.appendChild(g)}g.hidden=!on;if(!on)return;g.textContent=txt||g.textContent;g.style.left=(x+12)+'px';g.style.top=(y-14)+'px'}
// Wohin fällt das gezogene Stück? obere Hälfte = V2 (frei), sonst V1 (zwischen zwei Stücke), unter der Timeline = raus
function recTarget(e,d){const r=$('recCv').getBoundingClientRect(),y=e.clientY-r.top,X=e.clientX-r.left;d.snap=null;if(y<-40||X<-40||X>r.width+40)return null;if(y>RH+14)return d.shelf!=null?null:{ln:0};
 const t=recXT(Math.max(RG,X));
 if(y<RY.v1[0]-2){let a=Math.max(0,t-d.grab);const l=recLen(d.obj),S=recSnaps({ln:d.ln,i:d.i,move:1}),s0=recSnap(a,S,e),s1=recSnap(a+l,S,e);if(s0!=null&&(s1==null||Math.abs(s0-a)<=Math.abs(s1-a-l))){a=s0;d.snap=s0}else if(s1!=null&&s1-l>=0){a=s1-l;d.snap=s1}return{ln:2,t:a}}
 const st=recStarts();let k=0;while(k<RECE.length&&t>st[k]+recLen(RECE[k])/2)k++;return{ln:1,k,t:k<RECE.length?st[k]:recV1L()}}
let recScT=0;
function recDragMove(e){const d=recDn;d.ev=e;d.drag=true;d.copy=!!e.altKey&&d.shelf==null;d.tgt=recTarget(e,d);const out=d.tgt&&d.tgt.ln===0;recGhost(true,e.clientX,e.clientY,(out?'🗑 ':d.copy?'＋ ':'🎞 ')+recLen(d.obj).toFixed(1).replace('.',',')+' s');recTlDraw();
 if(!recScT)recScT=setInterval(()=>{const q=recDn;if(!q||!q.drag){clearInterval(recScT);recScT=0;return}const r=$('recCv').getBoundingClientRect(),X=q.ev.clientX-r.left,v=X<RG+30?-1:X>r.width-30?1:0;if(v&&q.ev.clientY>r.top-40&&q.ev.clientY<r.bottom+20){const o=recX0;recX0+=v*12/recPps;recViewFix();if(o!==recX0){q.tgt=recTarget(q.ev,q);recTlDraw()}}},30)}
function recDragEnd(d){recGhost(false);const T=d.tgt;if(!T){recTlDraw();return}const o=d.obj;
 if(T.ln===0){if(d.copy){recTlDraw();return}if(recTake({ln:d.ln,i:d.i},true)){recSel=null;recChanged('Rausgezogen',fmt(o.a)+'–'+fmt(o.b));recShowTl(recT)}else recTlDraw();return}
 if(d.shelf!=null)RECX.splice(d.shelf,1);
 let k=T.k;const same=d.shelf==null&&!d.copy;
 if(same){if(d.ln===1){if(T.ln===1&&(k===d.i||k===d.i+1)){recTlDraw();return}if(T.ln===2&&RECE.length===1){recMsg('Ein Stück muss auf V1 bleiben – erst schneiden');recTlDraw();return}RECE.splice(d.i,1);if(T.ln===1&&k>d.i)k--}else RECV.splice(d.i,1)}
 let t;if(T.ln===1){recPutV1(o,k);t=recStarts()[k]}else{recPutV2(o,T.t);t=T.t}
 recT=t;recChanged(d.shelf!=null?'Wieder rein':d.copy?'Kopiert':'Verschoben',fmt(o.a)+'–'+fmt(o.b)+' → '+(T.ln===1?'V1':'V2')+' '+fmt(t));recShowTl(t+0.001);recMsg('')}
// ---- Maus auf der Timeline
{const el=$('recTl');let last=null;
 const P=e=>{const r=$('recCv').getBoundingClientRect(),x=e.clientX-r.left;return{x,y:e.clientY-r.top,t:recXT(x)}};
 const inR=(p,k)=>p.y>=RY[k][0]-1&&p.y<=RY[k][0]+RY[k][1]+1;
 const clipAt=p=>{for(const[ln,k]of[[2,'v2'],[1,'v1']])if(inR(p,k)){const A=ln===1?RECE:RECV,st=recStarts();for(let i=0;i<A.length;i++){const t0=ln===1?st[i]:A[i].t,l=recLen(A[i]);if(p.t>=t0&&p.t<t0+l){const px=(p.t-t0)*recPps,w=l*recPps,tol=Math.min(9,w*0.25);return{ln,i,m:px<=tol?'l':w-px<=tol?'r':'body',t0}}}
   if(ln===1){const v=recV1L(),n=A.length-1;if(p.t>=v&&(p.t-v)*recPps<=6)return{ln:1,i:n,m:'r',t0:st[n]}}}return null};
 const hit=p=>{if(p.x<RG-2||p.y<=RY.t[0]+RY.t[1])return{m:'scrub'};const h=clipAt(p);if(recTool==='c')return h?Object.assign(h,{m:'cut'}):{m:'scrub'};
  if(!recPhClick&&!(h&&h.m!=='body')&&Math.abs(recTX(recT)-p.x)<=5)return{m:'scrub'};
  if(inR(p,'s')&&!recOwn()&&Math.abs(recTX(recCap())-p.x)<=9)return{m:'end'};return h||{m:'scrub',empty:true}};
 el.onpointerdown=e=>{if(!recDur||!RECE.length||e.button>0||e.target.closest('.sb'))return;recStop();if(document.activeElement&&document.activeElement.blur)document.activeElement.blur();const p=P(e),h=hit(p);e.preventDefault();
  if(h.m==='cut'){const s=recSnap(p.t,[recT],e);recCutAt(h.ln,h.i,s!=null?s:p.t);return}
  const now=performance.now(),dbl=last&&now-last.t<350&&Math.abs(e.clientX-last.x)<5&&Math.abs(e.clientY-last.y)<5;last={t:now,x:e.clientX,y:e.clientY};
  if(dbl&&h.i!=null){last=null;recCutAt(h.ln,h.i,p.t);return}
  el.setPointerCapture(e.pointerId);recDn=Object.assign({x0:e.clientX,y0:e.clientY,moved:false,p0:p},h);
  if(h.i!=null){recSel={ln:h.ln,i:h.i};const o=recObj(recSel);Object.assign(recDn,{obj:o,a0:o.a,b0:o.b,tt0:o.t,grab:p.t-h.t0});if(h.m==='body'){recPhClick=true;recShowTl(p.t)}recTlDraw();fxUI()}
  else{if(h.m==='scrub'){recPhClick=false;recShowTl(p.t)}if(h.empty&&recSel){recSel=null;recTlDraw();fxUI()}}};
 el.onpointermove=e=>{if(!recDur||!RECE.length)return;const p=P(e),d=recDn,rz=$('recRz');
  if(!d){const h=hit(p);el.style.cursor=h.m==='l'||h.m==='r'||h.m==='end'?'ew-resize':h.m==='body'?'grab':h.m==='cut'?'crosshair':p.y<=RY.r[1]?'pointer':h.empty?'default':'col-resize';
   const cut=h.m==='cut';rz.hidden=!cut;if(cut){const s=recSnap(p.t,[recT],e);rz.style.left=(s!=null?recTX(s):p.x)+'px'}return}
  if(!d.moved&&Math.abs(e.clientX-d.x0)<4&&Math.abs(e.clientY-d.y0)<4)return;d.moved=true;
  if(d.m==='scrub'){recShowTl(p.t);return}
  if(d.m==='body'){recDragMove(e);return}
  if(d.m==='end'){let t=Math.max(2,Math.min(recL(),p.t));const s=recSnap(t,recSnaps(),e);if(s!=null&&s>=2)t=s;d.snap=s;recOutL=t>=recL()-0.05?null:+t.toFixed(3);recT=Math.min(recT,recTotal());$('recTag').textContent='Länge '+recTotal().toFixed(1).replace('.',',')+' s';recTlDraw();return}
  // Rand ziehen = kürzer / länger
  const x=d.obj,dt=p.t-d.p0.t,S=recSnaps({ln:d.ln,i:d.i}),MIN=0.1;d.snap=null;
  if(d.m==='r'){let n=d.b0+dt;const pe=d.t0+n-x.a,s=recSnap(pe,S,e);if(s!=null&&s-d.t0>=MIN){n=x.a+s-d.t0;d.snap=s}let mx=recDur;if(d.ln===2){const nx=RECV[d.i+1];if(nx)mx=Math.min(mx,x.a+nx.t-x.t)}x.b=Math.max(x.a+MIN,Math.min(mx,n));recShowEdge(x.b-0.04,'Ende '+recLen(x).toFixed(1).replace('.',',')+' s')}
  else{let n=d.a0+dt;const ps=d.t0+n-d.a0,s=recSnap(ps,S,e);if(s!=null){n=d.a0+s-d.t0;d.snap=s}let mn=0;if(d.ln===2){const pv=RECV[d.i-1];mn=Math.max(0,d.a0-d.tt0,pv?d.a0-(d.tt0-pv.t-recLen(pv)):0)}x.a=Math.max(mn,Math.min(x.b-MIN,n));if(d.ln===2)x.t=d.tt0+x.a-d.a0;recShowEdge(x.a,'Anfang '+recLen(x).toFixed(1).replace('.',',')+' s')}
  recTlDraw()};
 el.onpointerup=el.onpointercancel=e=>{const d=recDn;if(!d)return;recDn=null;if(!d.moved)return;
  if(d.drag){if(e.type==='pointercancel'){recGhost(false);recTlDraw()}else recDragEnd(d);return}
  if(d.m==='end'){recChanged('Länge',recTotal().toFixed(1)+' s');setTimeout(()=>{$('recTag').textContent=''},700)}
  else if(d.m==='l'||d.m==='r'){const x=d.obj;if(d.ln===1&&d.m==='l'&&recT>d.t0+recLen(x))recT=Math.max(0,recT-(x.a-d.a0));recChanged(d.m==='l'?'Anfang gezogen':'Ende gezogen',fmt(x.a)+'–'+fmt(x.b));$('recTag').textContent='';recShowTl(recT)}};
 el.onpointerleave=()=>{$('recRz').hidden=true};
 // Ablage: Stück reinziehen oder antippen
 window.recShelfDown=(e,i)=>{if(e.button>0)return;e.preventDefault();recStop();const o=RECX[i],x0=e.clientX,y0=e.clientY;recDn={m:'body',shelf:i,obj:o,grab:0,x0,y0,moved:false};
  const mv=q=>{if(!recDn)return;if(!recDn.moved&&Math.abs(q.clientX-x0)<4&&Math.abs(q.clientY-y0)<4)return;recDn.moved=true;recDragMove(q)};
  const up=()=>{window.removeEventListener('pointermove',mv);window.removeEventListener('pointerup',up);const d=recDn;recDn=null;if(!d)return;if(d.moved)recDragEnd(d);else{RECX.splice(i,1);recPaste(o,'Wieder rein')}};
  window.addEventListener('pointermove',mv);window.addEventListener('pointerup',up)}}
// Balken unten: schieben = scrollen, Enden ziehen = zoomen (wie Premiere)
{const sb=$('recSb'),th=$('recSbT');let d=null;sb.onpointerdown=e=>{if(!recDur)return;const r=sb.getBoundingClientRect(),mx=recSpan(),t=(e.clientX-r.left)/r.width*mx,vw=recW()/recPps,b=th.getBoundingClientRect();
  let m=e.clientX<b.left||e.clientX>b.right?'jump':e.clientX-b.left<9?'l':b.right-e.clientX<9?'r':'move';if(m==='jump'){recX0=t-vw/2;recTlDraw();m='move'}d={m,x:e.clientX,x0:recX0,x1:recX0+vw,k:mx/r.width};sb.setPointerCapture(e.pointerId);e.preventDefault()};
 sb.onpointermove=e=>{if(!d)return;const dt=(e.clientX-d.x)*d.k;if(d.m==='move')recX0=d.x0+dt;else{let a=d.x0,b=d.x1;if(d.m==='l')a=Math.max(0,Math.min(b-0.5,a+dt));else b=Math.max(a+0.5,b+dt);recPps=recW()/(b-a);recX0=a}recTlDraw()};sb.onpointerup=sb.onpointercancel=()=>{d=null}}
// Mausrad/Trackpad spult (v2.42), mit ⌘/⌥ oder zwei Fingern auseinander = Zoom an der Maus
$('recTl').addEventListener('wheel',e=>{if(!recDur||!RECE.length)return;e.preventDefault();const X=e.clientX-$('recCv').getBoundingClientRect().left;if(e.ctrlKey||e.metaKey||e.altKey){recZoom(Math.exp(-e.deltaY*(e.ctrlKey&&Math.abs(e.deltaY)<40?0.01:0.0025)),recXT(Math.max(RG,X)));return}
 recStop();recPhClick=false;recShowTl(recT+(Math.abs(e.deltaX)>Math.abs(e.deltaY)?e.deltaX:e.deltaY)*(e.shiftKey?3:0.6)/recPps)},{passive:false});
{let k=1;$('recTl').addEventListener('gesturestart',e=>{e.preventDefault();k=1});$('recTl').addEventListener('gesturechange',e=>{e.preventDefault();const X=e.clientX-$('recCv').getBoundingClientRect().left;recZoom(e.scale/k,recXT(Math.max(RG,X)));k=e.scale})}
function recToolSet(t){recTool=t;$('recToolV').classList.toggle('on',t==='v');$('recToolC').classList.toggle('on',t==='c');$('recRz').hidden=true}
$('recToolV').onclick=()=>recToolSet('v');$('recToolC').onclick=()=>recToolSet('c');
$('recSplit').onclick=()=>recSplit();$('recDel').onclick=()=>recDelete();$('recZi').onclick=()=>recZoom(1.6);$('recZo').onclick=()=>recZoom(1/1.6);
$('recZf').onclick=()=>recZfit();function recZfit(){const p=recPps;recFit(true);if(Math.abs(p-recPps)<0.01*p)recFit(false);recTlDraw()}
$('recKeys').onclick=()=>{$('recKeyBox').hidden=!$('recKeyBox').hidden};document.addEventListener('pointerdown',e=>{if(!e.target.closest('#recKeyBox,#recKeys'))$('recKeyBox').hidden=true});
$('recReset').onclick=()=>{recStop();recDefault();uPush({k:'set',el:'Mini Timeline',v:'neu',where:'Bild'});uSync('rec','Timeline neu');recMsg('');recDraw();recShowTl(0)};
document.addEventListener('keydown',e=>{if(STEP!=='rec'||TAB!=='mini'||!RECF||!RECE.length||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)&&document.activeElement.type!=='range')return;const k=e.key.toLowerCase(),done=()=>e.preventDefault();
 if(e.metaKey||e.ctrlKey){if(e.shiftKey||e.altKey)return;if(k==='k'){done();recStop();recSplit()}
  else if((k==='c'||k==='x')&&recSel){done();const o=recObj(recSel);recClip=recPart(o,o.a,o.b);if(k==='x'){recStop();if(recTake(recSel,false)){recSel=null;recChanged('Ausgeschnitten',fmt(o.a)+'–'+fmt(o.b));recShowTl(recT);recMsg('Ausgeschnitten – ⌘V fügt am Spielkopf ein')}}else recMsg('Kopiert – ⌘V fügt am Spielkopf ein')}
  else if(k==='v'&&recClip){done();recStop();recPaste(recClip,'Eingefügt')}return}
 if(e.altKey)return;const go=t=>{done();recStop();recPhClick=false;recShowTl(t)};
 if(k==='delete'||k==='backspace'){done();recStop();recDelete()}
 else if(k==='s'){done();recStop();recSplit()}else if(k==='c')recToolSet('c');else if(k==='v')recToolSet('v');
 else if(k==='q'||k==='w'){done();recStop();recRipple(k==='q')}
 else if(k==='+'||k==='=')recZoom(1.6);else if(k==='-')recZoom(1/1.6);else if(k==='0'||k==='\\')recZfit();
 else if(k==='arrowleft'||k==='arrowright')go(recT+(k==='arrowleft'?-1:1)*(e.shiftKey?1:1/30));
 else if(k==='arrowup'||k==='arrowdown'){const S=recFlat().map(x=>x.t0).concat(recTotal());go(k==='arrowup'?Math.max(0,...S.filter(t=>t<recT-0.02)):Math.min(recTotal(),...S.filter(t=>t>recT+0.02)))}
 else if(k==='home')go(0);else if(k==='end')go(recTotal());
 else if(k==='escape'){recSel=null;recToolSet('v');recDraw()}});
async function recSetup(){if(TAB!=='mini'||!RECF){$('recDrop').hidden=!!RECF;$('recStage').hidden=!RECF;return}
 if(!recDur)return;recLayout();if(!RECC)cropFit();
 if(!song){recMsg('Erst im Schritt „Song“ die Stelle im Song wählen.');return}
 const k=[RECF.id,song.id,song.start.toFixed(2),song.end.toFixed(2)].join('|');
 // andere Song-Stelle: dein Schnitt bleibt (nur die Länge ändert sich) – neu anfangen nur bei anderem Video oder Ton aus dem Video
 if(k!==recKey||!RECE.length){const keep=RECE.length&&recEdited&&!recOwn()&&recKey.split('|')[1]!==RECF.id;recKey=k;recMsg('');if(keep){recOutL=null;recPps=0;recSyncAt=null}else{recSyncAt=recOwn()?song.start:null;recDefault()}if(!recOwn())recFindSync()}
 recLayout();recDraw();recShowTl(recT);uEnter()}
// Lippensync läuft still im Hintergrund: passt der Song ins Video, steht das erste Stück gleich an der passenden Stelle (🎯)
async function recFindSync(){const k=recKey;let r={};try{r=await api('/api/minisync',{rec:RECF.id,song:{id:song.id,start:song.start,end:song.end}})}catch(e){}if(k!==recKey)return;
 if(r&&r.at!=null){recSyncAt=r.at;if(!recEdited){recDefault();uBase('rec')}recDraw();if(!recProbe)recShowTl(recT);recMsg('🎯 Lippensynchron');ev('mini_sync',{at:r.at})}}
// Probe: Bild + Text drüber, Ton = Song-Stelle (oder der Ton der Stücke)
function recCapPaint(c,dt,st){const im=$('recCap');if(!c){im.hidden=true;return}if(st.pair)c=pairGroups(st).map.get(c)||c;
 const body={t:c.t,style:st,pw:Math.round($('recCrop').clientWidth*2),dur:+Math.max(0.2,c.e-c.s).toFixed(2),ws:capWs(c),ar:+recArOut().toFixed(4)};if(c.r2!=null)body.r2=+(c.r2-c.s).toFixed(2);
 const key=JSON.stringify(body),r=CPV.get(key);
 const paint=r=>{if(!r||!r.steps||!r.steps.length){im.hidden=true;return}const s=capStep(r,dt-c.s);if(!s)return;
  if(im.dataset.src!==s.img){im.src=s.img;im.dataset.src=s.img}im.hidden=false;im.style.left=(s.x*100)+'%';im.style.top=(s.y*100)+'%';im.style.width=(s.w*100)+'%'};
 if(r&&r!=='…'){paint(r);return}if(r==='…')return;CPV.set(key,'…');api('/api/capprev',body).then(x=>{if(!x||x.error){CPV.delete(key);return}cpvPut(key,capPre(x,()=>{if(!recProbe)recCapStill()}))}).catch(()=>CPV.delete(key))}
// Text an der Timeline-Stelle t (mit eigenem Ton: der Text gehört zur Video-Zeit, Stücke ohne Text zeigen nichts)
function recCapAt(t){const sh=+$('capShift').value||0,cs=capsEdl(CAPS);return cs.find(c=>t>=c.s+sh&&t<c.e+sh)||null}
// Probe. v2.47: zwei Video-Ebenen – die nächste Stelle steht schon bereit und wird am Schnitt umgeschaltet (vorher Ruckler: gleiche Ebene musste springen);
// ein Schnitt, hinter dem es nahtlos weitergeht, springt gar nicht
function recStop(){if(!recProbe)return;const p=recProbe;recProbe=null;(p.srcs||[]).forEach(s=>{try{s.stop()}catch(e){}});cancelAnimationFrame(p.raf);const A=$('recVid'),B=$('recVid2');A.pause();B.pause();recVidTf(1);
 if(p.cur===B){const s=B.currentTime;A.addEventListener('seeked',()=>{if(!recProbe)B.style.opacity=0},{once:true});try{A.currentTime=s}catch(e){}}else B.style.opacity=0;$('recPlay').innerHTML=IC_PLAY;recPhDraw();recCapStill()}
const IC_PLAY='<svg class="recSvg" width="14" height="16" viewBox="0 0 14 16"><path d="M1.5 1.2v13.6L13.3 8z" fill="currentColor"/></svg>',IC_STOP='<svg class="recSvg" width="14" height="14" viewBox="0 0 14 14"><rect x="1" y="1" width="12" height="12" rx="2" fill="currentColor"/></svg>';
$('recPlay').onclick=async()=>{if(recProbe){recStop();return}if(!song||!recDur||!RECE.length)return;stopSong();try{capSrc&&capSrc.stop()}catch(e){}clearTimeout(recSeekT);
 const A=ac();A.resume();const own=recOwn(),F=recFlat(),T=recTotal(),p0=recT>=T-0.05?0:recT,st=capStyle(),srcs=[];let v=$('recVid'),w=$('recVid2');w.style.opacity=0;recPhClick=false;
 const seam=k=>k>0&&Math.abs(F[k].a-(F[k-1].a+F[k-1].t1-F[k-1].t0))<0.05,ready=k=>{for(let j=k+1;j<F.length;j++)if(!seam(j)){try{w.currentTime=Math.min(F[j].a,recDur-0.05)}catch(e){}return j}return -1};
 const m=recMap(p0,F);if(Math.abs(v.currentTime-m.s)>0.04)v.currentTime=Math.min(m.s,recDur-0.05);
 const me=recProbe={srcs,raf:0,cur:v};$('recPlay').innerHTML=IC_STOP;await Promise.race([v.play().catch(()=>{}),new Promise(r=>setTimeout(r,600))]);if(recProbe!==me)return;
 const lat=Math.min(0.5,(A.outputLatency||0)+(A.baseLatency||0)),tA=A.currentTime+0.02;
 const mk=(when,off,dur)=>{const s=A.createBufferSource();s.buffer=song.buf;s.connect(A.destination);s.start(when,Math.max(0,off),Math.max(0.01,dur));srcs.push(s)};
 if(own){const sts=recStarts();RECE.forEach((x,i)=>{const b0=sts[i],b1=b0+recLen(x);if(b1<=p0)return;const sk=Math.max(0,p0-b0);mk(tA+Math.max(0,b0-p0),x.a+sk,recLen(x)-sk)})}
 else mk(tA,song.start+p0,T-p0);
 let k0=m.k,nx=ready(m.k),fixT=performance.now();$('recTag').textContent='';$('recFxImg').hidden=true;recFollow(1);ev('mini_probe',{t:p0,n:F.length});
 const tick=()=>{if(!recProbe)return;const t=p0+Math.max(0,A.currentTime-tA-lat);if(t>=T){recT=0;recStop();recShowTl(0);return}
  const mm=recMap(t,F),now=performance.now();
  if(mm.k!==k0){let hard=false;for(let j=k0+1;j<=mm.k;j++)if(!seam(j))hard=true;if(hard){if(nx===mm.k&&w.readyState>=2){w.play().catch(()=>{});w.style.opacity=1;v.style.opacity=v===$('recVid')?1:0;v.pause();[v,w]=[w,v];if(v===$('recVid'))w.style.opacity=0;recProbe.cur=v}else v.currentTime=mm.s;fixT=now;nx=ready(mm.k)}k0=mm.k}
  else if(Math.abs(v.currentTime-mm.s)>0.2&&now-fixT>600&&mm.s<recDur-0.1){v.currentTime=mm.s;fixT=now}
  const zA=({rein:1,raus:-1}[REC.move]||0)*Math.min(0.10,Math.max(0.06,0.0042*T)),zu=Math.min(1,t/T),ze=0.6*zu+0.4*(0.5-0.5*Math.cos(Math.PI*zu)),z=zA>0?1+zA*ze:zA<0?1-zA*(1-ze):1;
  recVidTf(z);
  recT=t;if(!recFollow(1))recPhDraw();const sh=+$('capShift').value||0;recCapPaint(recCapAt(t),t-sh,st);recProbe.raf=requestAnimationFrame(tick)};tick()};
function recSegs(){[['recFmt','fmt'],['recGrade','grade'],['recMove','move']].forEach(([id,k])=>document.querySelectorAll('#'+id+' button').forEach(b=>{b.classList.toggle('on',b.dataset.v===REC[k]);
 b.onclick=()=>{REC[k]=b.dataset.v;try{localStorage.setItem('rec',JSON.stringify(REC))}catch(e){}uPush({k:'set',el:'Mini '+k,v:b.dataset.v,where:'Bild'});recSegs();if(k==='fmt'&&RECC)cropFit();renderStepper();prevBox();recSetup();uSync('rec')}}))}
$('recGrid').onclick=e=>{e.stopPropagation();const b=$('recBox').classList.toggle('nogrid');$('recGrid').classList.toggle('on',!b);try{localStorage.setItem('recGrid',b?'0':'1')}catch(x){}};
try{if(localStorage.getItem('recGrid')==='0')$('recBox').classList.add('nogrid')}catch(e){}$('recGrid').classList.toggle('on',!$('recBox').classList.contains('nogrid'));
$('fRec').onchange=e=>{const f=e.target.files[0];if(f)loadRec(f)};$('fRec2').onchange=e=>{const f=e.target.files[0];if(f)loadRec(f)};
$('recLib').onchange=e=>{const x=RECLIB[+e.target.value];if(x)useRec(x,x.name)};recLib();recSegs();
// v2.38 – „immer läuft direkt das letzte Video, das erschreckt mich“: nicht mehr von selbst laden – Knopf „Letztes Video“ statt dessen
function recLastUI(){let r=null;try{r=JSON.parse(localStorage.getItem('recLast')||'null')}catch(e){}const b=$('recLastB');
 const ok=r&&r.id&&RECLIB.some(x=>x.id===r.id);b.hidden=!ok;if(ok){b.textContent='↺ Letztes Video: '+(r.name||'').replace(/\.[a-z0-9]+$/i,'').slice(0,40);b.onclick=()=>useRec(r,r.name)}}
setTimeout(recLastUI,900);
// v2.38 – „Bildschirmaufnahme mit Facecam, schon fertig, Ton ist dabei – nur noch Text drüber“: Ton aus dem Video = Song
let OWNSND=false;const ownSound=()=>OWNSND&&song&&RECF&&song.id===RECF.id;
async function recAsSong(j,name){const w=$('songWait');w.textContent='Hole den Ton aus „'+name+'“ …';
 let r={};try{r=await api('/api/recaudio',{id:j.id})}catch(e){r={error:String(e)}}
 if(!r||r.error){w.textContent=(r&&r.error)||'Ging nicht.';return}
 if(!RECF||RECF.id!==j.id)useRec(j,name);OWNSND=true;await useSong({id:r.id,preview:r.preview},name);ev('own_sound',{name});
 w.textContent='Ton aus deinem Video – zieh den Ausschnitt auf. Bild und Ton bleiben synchron.'}
$('ownSndB').onclick=()=>{if(RECF){recAsSong(RECF,RECF.name);return}let r=null;try{r=JSON.parse(localStorage.getItem('recLast')||'null')}catch(e){}
 if(r&&r.id&&RECLIB.some(x=>x.id===r.id)){recAsSong(r,r.name);return}$('fRecA').click()};
$('fRecA').onchange=async e=>{const f=e.target.files[0];if(!f)return;const j=await loadRec(f);if(j&&j.id)recAsSong(j,f.name)};
// Mit Ton aus dem Video gehört der Text zur Video-Zeit: jede Zeile wandert dorthin, wo ihre Stelle in der Timeline liegt
// (erste Stelle, falls doppelt); Zeilen in rausgenommenen Stellen fallen weg. Mit Song bleibt der Text, wie er ist.
function capsEdl(cs){if(!recOwn()||!RECE.length||!song)return cs;const st=recStarts();
 const map=x=>{const a=song.start+x;for(let i=0;i<RECE.length;i++){const b=RECE[i];if(a>=b.a-1e-3&&a<=b.b+1e-3)return st[i]+(a-b.a)}return null};
 const out=[];for(const o of cs){const mid=(o.s+o.e)/2,m=map(mid);if(m==null)continue;const d=m-mid,f=x=>+(x+d).toFixed(2);
  out.push(Object.assign({},o,{s:Math.max(0,f(o.s)),e:f(o.e)},o.w?{w:o.w.map(x=>typeof x==='number'?f(x):Object.assign({},x,{s:f(+x.s)},x.e!=null?{e:f(+x.e)}:{}))}:{},o.r2!=null?{r2:f(o.r2)}:{}))}
 return out.sort((a,b)=>a.s-b.s)}
async function miniGo(){if(!RECF){goStep('rec');return}if(!song){goStep('song');return}recStop();if(regKey()!==capsFor)await memLoad();memSave(true);if(!RECE.length)recDefault();
 const F=recFlat(),T=recTotal(),own=recOwn();if(T<2){goStep('rec');recMsg('Zu kurz – mindestens 2 Sekunden');return}
 const c=capsEdl(capsOut()).filter(x=>x.s<T-0.1).map(x=>x.e>T?Object.assign({},x,{e:+T.toFixed(2)}):x);if(!c.length&&!confirm('Noch kein Text da. Trotzdem ohne Untertitel machen?'))return;
 $('log').textContent='';$('barI').style.width='0';busyUI('Baut dein Mini-Video …');const sync=!own&&F.every(x=>recInSync(x,x.t0)),r3=x=>+x.toFixed(3);
 const r=await api('/api/mini',{rec:RECF.id,song:{id:song.id,start:song.start,end:own?song.end:r3(song.start+T),name:song.name},captions:c,capstyle:capStyle(),fmt:REC.fmt,grade:REC.grade,move:REC.move,
  at:F[0].a,sync:sync||own,crop:RECC,edl:F.map(x=>[r3(x.a),r3(x.a+x.t1-x.t0),recObj(x).fx||null]),aud:own?RECE.map(x=>[r3(x.a),r3(x.b)]):null});
 if(r.error){$('log').innerHTML='<span class="err"></span>';$('log').firstChild.textContent=r.error;return}
 ev('mini_go',{fmt:REC.fmt,n:F.length,v2:RECV.length,L:+T.toFixed(1),sync,lines:c.length,style:capStyle().look,fx:F.map(x=>(recObj(x).fx||{}).m).filter(Boolean).join(',')});jobGo(r.id)}
// v2.42 – Effekte gehören zu den Stücken der Timeline (Bericht 18.12. 23:03: „mehrere Stellen mit Effekt bepacken ging nicht“):
// Stück antippen → Effekt wählen = nur dieses Stück; nichts ausgewählt = alle Stücke. Eine Stelle mitten im Stück: Doppelklick teilt.
// Je Effekt Farbe + weicher/harter Übergang. RECE[i].fx = {m, c, h}.
const FXN={leuchten:'Leuchten',partikel:'Glitzer',waerme:'Wärmebild',echo:'Nachzieher',strahlen:'Strahlen'};
const FXC={leuchten:[['blau','#5a9eff'],['weiss','#ffebc7'],['rot','#ff4033'],['lila','#b861ff'],['gruen','#59ff8c']],
 partikel:[['blau','#4080ff'],['cyan','#33f2ff'],['pink','#ff52cc'],['gold','#ffbf40']],
 waerme:[['regenbogen','linear-gradient(90deg,#30123b,#1ae4b6,#faba39,#7a0403)'],['glut','linear-gradient(90deg,#1a0010,#d92650,#ff8010,#fff2a0)'],['nacht','#2cff50']],
 echo:[['szene','conic-gradient(#c9785a 0 33%,#e8d9c0 0 66%,#5f9c9b 0)'],['bunt','linear-gradient(90deg,#33f2ff,#3f6cff,#d940f2,#ff5a40)'],['blau','#408cff'],['rot','#ff4033'],['weiss','#fff2e0'],['gruen','#4dff80']],
 strahlen:[['lila','#ad5cff'],['blau','#5299ff'],['gold','#ffbd4d'],['rot','#ff4733'],['weiss','#fff2e0']]};
const FXCN={blau:'Blau',weiss:'Warmweiß',rot:'Rot',lila:'Lila',gruen:'Grün',cyan:'Cyan',pink:'Pink',gold:'Gold',regenbogen:'Regenbogen',glut:'Glut',nacht:'Nachtsicht',bunt:'Bunt',szene:'Farben aus deinem Video'};
function recFx(){if(!RECE.length)return null;const x=recObj(recSel||recMap(recT));return x&&x.fx||null}
function fxTargets(){const x=recObj(recSel);return x?[x]:RECE.concat(RECV)}
function fxUI(){const f=recFx(),m=f?f.m:'aus',N=RECE.length+RECV.length;document.querySelectorAll('#recFxSeg button').forEach(b=>b.classList.toggle('on',b.dataset.v===m));
 $('recFxFor').textContent=recSel?'· dieses Stück':N>1?'· alle Stücke':'';
 const cb=$('recFxCol');cb.hidden=!f;cb.innerHTML='';if(f)(FXC[f.m]||[]).forEach(([k,c])=>{const b=document.createElement('button');b.type='button';b.title=FXCN[k]||k;b.className='fxc'+((f.c||FXC[f.m][0][0])===k?' on':'');
  b.style.background=c;if(k==='aus')b.textContent='∅';b.onclick=()=>fxSet({c:k});cb.appendChild(b)});
 const hb=$('recFxHard');hb.hidden=!f;if(f)hb.querySelectorAll('button').forEach(b=>b.classList.toggle('on',(b.dataset.v==='hart')===!!f.h));
 $('recFxAll').hidden=!f||!recSel||N<2;if(f&&!$('recFxImg').hidden)return;if(!f)$('recFxImg').hidden=true}
function fxSet(ch){const T=fxTargets(),base=recFx()||{m:'leuchten'};T.forEach(x=>{if(ch.m==='aus'){delete x.fx;return}x.fx=Object.assign({},x.fx||base,ch);if(ch.m&&x.fx.m!==base.m)delete x.fx.c;if(ch.m)x.fx.m=ch.m});
 const lab=ch.m==='aus'?'Effekt aus':ch.m?'Effekt '+FXN[ch.m]:ch.c?'Effekt-Farbe':'Effekt-Übergang';
 uPush({k:'set',el:'Mini '+lab,v:(ch.m||ch.c||(ch.h?'hart':'weich'))+' → '+(recSel?'Stück '+(recSel.ln===2?'V2.':'')+(recSel.i+1):'alle'),where:'Bild'});uSync('rec',lab);recTlDraw();fxUI();fxPrev()}
let fxSeq=0,fxT=0;
async function fxPrev(){const im=$('recFxImg');clearTimeout(fxT);const f=recFx();if(!f||!RECF||recProbe){im.hidden=true;return}const n=++fxSeq;
 const mm=recMap(recT),x=recObj(recSel),t=x&&(mm.ln!==recSel.ln||mm.i!==recSel.i)?x.a+0.3*recLen(x):mm.s;
 $('recMsg').textContent='✨ Rechne die Vorschau … (beim ersten Mal lädt die Erkennung, 15 MB)';let r={};
 try{r=await api('/api/fxprev',{rec:RECF.id,t:+t.toFixed(3),mode:f.m,col:f.c||null,crop:RECC})}catch(e){r={error:String(e)}}if(n!==fxSeq||recProbe||recFx()!==f&&!recFx())return;
 if(r.error){$('recMsg').textContent=r.error;im.hidden=true;return}im.src=r.img;im.hidden=false;
 $('recMsg').textContent='✨ '+FXN[f.m]+' – Vorschau für dieses Bild'}
const fxPrevSoon=()=>{clearTimeout(fxT);$('recFxImg').hidden=true;if(recFx())fxT=setTimeout(fxPrev,450)};
document.querySelectorAll('#recFxSeg button').forEach(b=>b.onclick=()=>fxSet({m:b.dataset.v}));
document.querySelectorAll('#recFxHard button').forEach(b=>b.onclick=()=>fxSet({h:b.dataset.v==='hart'}));
$('recFxAll').onclick=()=>{const f=recFx();if(!f)return;RECE.concat(RECV).forEach(x=>{x.fx=Object.assign({},f)});uPush({k:'set',el:'Mini Effekt auf alle',v:f.m,where:'Bild'});uSync('rec','Effekt auf alle');recTlDraw();fxUI()};
fxUI();

window.addEventListener('dragover',e=>{e.preventDefault();if(($('sheet').hidden||$('sheetStats').hidden)&&[...(e.dataTransfer&&e.dataTransfer.items||[])].some(i=>i.kind==='file'&&/^video\//.test(i.type)))document.body.classList.add('dropping')});
window.addEventListener('dragleave',e=>{if(!e.relatedTarget)document.body.classList.remove('dropping')});
window.addEventListener('drop',e=>{e.preventDefault();document.body.classList.remove('dropping');if(!$('sheet').hidden&&!$('sheetStats').hidden)return;
 const vs=[...(e.dataTransfer&&e.dataTransfer.files||[])].filter(isVid);if(vs.length&&TAB==='mini'){goStep('rec');loadRec(vs[0]);return}if(vs.length){ownAdd(vs);return}
 const f=[...(e.dataTransfer&&e.dataTransfer.files||[])].find(f=>/^audio\//.test(f.type)||/\.(wav|mp3|m4a|aac|flac|aif|aiff|ogg)$/i.test(f.name));if(f)loadSong(f)});
$('songLib').onchange=e=>{const x=LIB[+e.target.value];if(x){$('fSong').value='';useSong(x,x.name)}};songLib();ownLoad();$('ownMsg').textContent=ownHint();
function stopSong(){try{srcNode&&srcNode.stop()}catch(e){}srcNode=null;cancelAnimationFrame(raf);if($('sPlay'))$('sPlay').textContent='▶ Ausschnitt anhören';if(song)draw()}
function playSong(){if(srcNode){stopSong();return}const a=ac();a.resume();srcNode=a.createBufferSource();srcNode.buffer=song.buf;srcNode.connect(a.destination);
 srcNode.start(0,song.start,song.end-song.start);playT0=a.currentTime;srcNode.onended=()=>{srcNode=null;stopSong()};$('sPlay').textContent='■ Stopp';
 const tick=()=>{if(!srcNode)return;draw(song.start+(a.currentTime-playT0));raf=requestAnimationFrame(tick)};tick()}
$('fSong').onchange=e=>{const f=e.target.files[0];if(f)loadSong(f)};
$('sPlay').onclick=playSong;

$('sClear').onclick=()=>{stopSong();song=null;$('songUI').hidden=true;$('fSong').value='';$('length').disabled=false;$('length').title='';delete $('bpm').dataset.auto};
$('bpm').addEventListener('change',()=>{delete $('bpm').dataset.auto;if(song)setRegion(song.start,song.end)});$('drop').addEventListener('input',()=>{if(song){info();draw()}});$('drop').addEventListener('change',()=>{if(song)uSync('song','Drop')});
(()=>{let drag=null,dragFree=false;const cv=$('wave');const tAt=e=>{const r=cv.getBoundingClientRect();return Math.max(0,Math.min(1,(e.clientX-r.left)/r.width))*song.an.dur};
 cv.addEventListener('mousedown',e=>{if(!song)return;stopSong();const t=tAt(e),px=song.an.dur/cv.clientWidth*8;
  drag=Math.abs(t-song.start)<px?'s':Math.abs(t-song.end)<px?'e':(t>song.start&&t<song.end)?{m:t-song.start,len:song.end-song.start}:{a:t}});
 cv.addEventListener('mousemove',e=>{if(drag||!song)return;const t=tAt(e),px=song.an.dur/cv.clientWidth*8;
  cv.style.cursor=(Math.abs(t-song.start)<px||Math.abs(t-song.end)<px)?'ew-resize':(t>song.start&&t<song.end)?'grab':'crosshair'});
 window.addEventListener('mousemove',e=>{if(!drag||!song)return;const t=tAt(e);
  const bar=barLen(),d=song.an.dur;
  const f=e.shiftKey;dragFree=f;
  if(drag==='s'){const st=snapBar(Math.min(t,song.end-bar),f);song.start=Math.max(0,song.end-snapLen(song.end-st))}
  else if(drag==='e'){song.end=Math.min(d,song.start+snapLen(Math.max(t,song.start+bar)-song.start))}
  else if(drag.m!==undefined){const st=snapBar(Math.max(0,Math.min(t-drag.m,d-drag.len)),f);song.start=st;song.end=Math.min(d,st+drag.len)}
  else{const a=Math.min(drag.a,t);song.start=snapBar(a,f);song.end=Math.min(d,song.start+snapLen(Math.abs(t-drag.a)))}info();draw()});
 window.addEventListener('mouseup',()=>{if(!drag||!song)return;const fr=dragFree;dragFree=false;drag=null;setRegion(song.start,song.end,fr);uSync('song','Ausschnitt');$('songWait').textContent='';ev('song_region',{start:+song.start.toFixed(2),end:+song.end.toFixed(2)})});
 window.addEventListener('resize',()=>song&&draw());
 document.addEventListener('keydown',e=>{if(e.code!=='Space'||/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName))return;e.preventDefault();if(e.repeat)return;spaceKey()})})();
// v2.8: Leertaste spielt nur, was im aktuellen Schritt zu sehen ist (vorher immer den Song-Ausschnitt)
function toggleVid(v){if(!v)return false;if(v.paused)v.play().catch(()=>{});else v.pause();return true}
function spaceKey(){
 if(!$('modal').hidden){toggleVid($('mBody').querySelector('video'));return}
 if(STEP==='text'){if(srcNode)stopSong();if(song)$('capPlay').click();return}
 if(STEP==='result'){const lp=$('lkPrev');toggleVid((lp&&lp.querySelector('video'))||$('stage').querySelector('video'));return}
 if(STEP==='clips')return;
 if(STEP==='rec'&&TAB==='mini'&&RECF){$('recPlay').click();return}
 if(song)playSong()}

/* ---------- Abteile: Squash / Reel + Text ---------- */
const FONTS=__FONTS__;let TAB='squash',CAPS=[],WORDS=[],capsFor='',capFont='anton';
function setTab(t){const was=TAB;TAB=t;try{localStorage.setItem('tab',t)}catch(e){}document.querySelectorAll('#tabs button').forEach(b=>b.classList.toggle('on',b.dataset.t===t));
 if((was==='mini')!==(t==='mini')&&typeof capLoad==='function')capLoad();
 $('textCard').hidden=t!=='text'&&t!=='mini';if($('ownSnd'))$('ownSnd').hidden=t!=='mini';$('recap').hidden=t!=='text'||!last;document.body.dataset.tab=t;renderStepper();if(typeof buildLabel==='function')buildLabel()}
/* ---------- Schritte ---------- */
const STEPS=[['format','Format'],['rec','Aufnahme'],['song','Song'],['text','Text'],['clips','Clips'],['result','Video']];let STEP='format';
// v2.27: Mini-Musikvideo = Format → Aufnahme → Text → Video (kein Song, keine Stock-Clips)
// v2.30 – „die Stelle von mir selbst will ich wählen“: Song + Text zuerst, dann im Video die Stelle (Fenster = Länge der Song-Stelle)
const MINI_STEPS=[['format','Format'],['song','Song'],['text','Text'],['rec','Bild'],['result','Video']];
function steps(){return TAB==='mini'?MINI_STEPS:STEPS.filter(x=>x[0]!=='rec'&&(x[0]!=='text'||TAB==='text'))}
function goStep(k){if(!steps().some(x=>x[0]===k))k=steps()[1][0];if(STEP==='result'&&k!=='result'&&jobRun)jobCancel();if(STEP==='rec'&&k!=='rec'&&typeof recStop==='function')recStop();if(STEP==='text'&&k!=='text'&&typeof memSave==='function')memSave(true);STEP=k;if(k==='text'&&typeof memLoad==='function')setTimeout(()=>memLoad(),50);document.querySelectorAll('.pane').forEach(p=>p.hidden=p.id!=='p-'+k);renderStepper();window.scrollTo(0,0);
 if(k==='song'&&typeof song!=='undefined'&&song)setTimeout(()=>{try{draw()}catch(e){}},30);
 if(k==='text')setTimeout(()=>{try{tlDraw();prevShow(null)}catch(e){}},60);if(k==='rec'&&TAB==='mini')setTimeout(()=>recSetup(),40);if(k==='text'&&TAB==='mini')setTimeout(()=>{try{prevBox();prevShow(CAPS[0]||{t:'So sieht dein Text aus',s:0,e:2})}catch(e){}},120);if(k==='clips'&&typeof ownLoad==='function')ownLoad(true);if(k==='clips'&&typeof showRow==='function'&&Object.keys(pools).length){const n=perPage();if(n!==PER){PER=n;$('rows').style.setProperty('--per',PER);Object.keys(pools).forEach(t=>{pos[t]=Math.floor(pos[t]/PER)*PER;showRow(t)})}}}
function renderStepper(){const st=steps(),i=st.findIndex(x=>x[0]===STEP),nav=$('stepper');nav.innerHTML='';
 st.forEach(([k,l],j)=>{const b=document.createElement('button');b.type='button';b.className='st'+(j===i?' on':j<i?' done':'');b.innerHTML='<i>'+(j<i?'✓':j+1)+'</i>';b.append(k==='format'&&STEP!=='format'?fmtName():l);if(k==='format')b.title='Format wechseln';
  b.disabled=k==='result'&&!last&&!cur;b.onclick=()=>goStep(k);nav.appendChild(b)});
 const nx=st[i+1];$('navBack').style.visibility=i>0?'visible':'hidden';
 const showNext=nx&&STEP!=='format'&&!(STEP==='rec'&&!(RECF&&song));$('navNext').hidden=!showNext;$('navNext').disabled=false;if(nx)$('navNext').textContent=TAB==='mini'&&STEP==='rec'?'🎬 Video machen':'Weiter: '+nx[1]+' →';
 if(STEP==='clips')navBuild();
 if(window.UNDO&&UNDO.text)uEnter();
 $('navHint').textContent={format:'',rec:'',song:'',text:'',clips:'',result:''}[STEP]||''}
$('navBack').onclick=()=>{const st=steps(),i=st.findIndex(x=>x[0]===STEP);if(i>0)goStep(st[i-1][0])};
// v2.33 – ein Hauptknopf je Schritt, immer unten rechts: in „Clips“ baut er das Video (vorher zwei gelbe Knöpfe: „bauen“ + „Weiter“)
function navBuild(){if(STEP!=='clips')return;const b=$('build'),n=$('navNext');n.hidden=false;n.textContent=b.textContent;n.disabled=b.disabled}
new MutationObserver(navBuild).observe($('build'),{attributes:true,childList:true,characterData:true,subtree:true});
// Text: „Erkennen“ ist nur der Hauptknopf (gelb), solange es noch keine Zeilen gibt – sonst wäre es ein zweiter gelber Knopf neben „Weiter“
new MutationObserver(()=>{const has=!!$('caps').children.length;$('txGo').classList.toggle('pri',!has);$('txGo').classList.toggle('pri2',has)}).observe($('caps'),{childList:true});
$('navNext').onclick=()=>{if(STEP==='clips'){if(!$('build').disabled)$('build').click();return}if(TAB==='mini'&&STEP==='rec'){miniGo();return}const st=steps(),i=st.findIndex(x=>x[0]===STEP);if(i<st.length-1)goStep(st[i+1][0])};
function openSheet(w){$('sheet').hidden=false;$('sheetRecent').hidden=w!=='recent';$('sheetSettings').hidden=w!=='settings';$('sheetLearn').hidden=w!=='learn';$('sheetStats').hidden=w!=='stats';
 $('sheetTitle').textContent=w==='recent'?'🕘 Deine letzten Videos':w==='learn'?'🧠 Was ich über dich gelernt habe':w==='stats'?'📊 Statistik':'⚙️ Einstellungen';$('sheet').querySelector('.sbox').classList.toggle('wide',w==='stats');if(w==='recent')recent();else if(w==='learn')learn();else if(w==='stats')statsLoad();else appInfo()}
/* ---------- Statistik (v2.11): Screenshots → Zahlen → Video, Kurve über den Schnitten ---------- */
const STAT_F=[['views','Aufrufe'],['likes','Likes'],['comments','Kommentare'],['shares','Geteilt'],['saves','Gespeichert']];
const PLAT_N={instagram:'Instagram',tiktok:'TikTok',youtube:'YouTube'},PLAT_C={instagram:'#e23ad8',tiktok:'#1677e8',youtube:'#ff3b30'};
const KEY_N={views:'Aufrufe',reach:'Betrachter',likes:'Likes',comments:'Kommentare',shares:'Geteilt',saves:'Gespeichert',reposts:'Reposts',follows:'Follower',
 avg_watch:'Ø Wiedergabe',total_watch:'Abspielzeit',completion:'ganz angesehen',avg_pct:'Ø angesehen',skip_rate:'übersprungen',share_rate:'Geteilt-Rate',
 like_rate:'Like-Rate',save_rate:'Gespeichert-Rate',repost_rate:'Repost-Rate',comment_rate:'Kommentar-Rate',views7d:'Aufrufe 7 Tage',drop_at:'meiste weg bei',
 src_reels:'Reels-Tab',src_explore:'Explore',src_profile:'Profil',src_feed:'Feed',src_stories:'Stories',src_fyp:'Für dich',src_other:'Andere',src_search:'Suche',src_follow:'Gefolgt',src_dm:'Nachrichten',src_sound:'Sound'};
const KEY_ORDER=['views','reach','skip_rate','avg_watch','avg_pct','completion','likes','like_rate','comments','comment_rate','shares','share_rate','saves','save_rate','reposts','repost_rate','follows','drop_at','views7d','total_watch'];
const de=(v,d)=>Number(v).toLocaleString('de-DE',{maximumFractionDigits:d==null?1:d});
function fmtKey(k,v){if(v==null)return'';if(/_rate$|^completion$|^avg_pct$|^src_/.test(k))return de(v)+' %';if(k==='avg_watch'||k==='drop_at')return de(v)+' s';
 if(k==='total_watch')return v>=3600?de(v/3600)+' h':v>=60?Math.round(v/60)+' min':de(v)+' s';return de(v,0)}
function chips(m,plat,max){const el=document.createElement('div');el.className='ch';KEY_ORDER.filter(k=>m[k]!=null).slice(0,max||9).forEach(k=>{const c=document.createElement('span');
 c.className='chip '+(plat==='instagram'?'ig':plat==='tiktok'?'tt':'');c.textContent=(k==='views'||k==='reach'||k==='follows'?fmtKey(k,m[k])+' '+KEY_N[k]:KEY_N[k]+' '+fmtKey(k,m[k]));el.appendChild(c)});return el}
let STATS=null,REVIEW=null;
function statsDraw(r){STATS=r;$('statsMd').innerHTML=r.md?mdHtml(r.md):'';if(r.inbox)$('shotInboxName').textContent=r.inbox.replace('/',' › ');$('shotInbox').hidden=!r.inbox;
 const L=$('statsList');L.innerHTML='';
 if(!r.videos.length){L.innerHTML='<p class="hint">Noch kein Video gesendet. Sobald du eins mit ☁️ sendest, taucht es hier auf – dann Screenshots der Insights reinziehen.</p>';return}
 r.videos.forEach(v=>L.appendChild(vCard(v)))}
function vCard(v){const d=document.createElement('div');d.className='vcard';
 const im=document.createElement(v.thumb?'img':'div');if(v.thumb){im.src=v.thumb;im.loading='lazy'}else im.className='noimg';d.appendChild(im);
 const b=document.createElement('div');const nm=document.createElement('div');nm.className='nm';nm.textContent=v.file;nm.title=v.file;
 const sub=document.createElement('div');sub.className='sub';sub.textContent=(v.label||'')+(v.sent?' · gesendet '+String(v.sent).slice(8,10)+'.'+String(v.sent).slice(5,7)+'.':'')+(v.dur?' · '+de(v.dur)+' s':'')+(v.fp?'':' · ohne Fingerabdruck');
 b.append(nm,sub);
 if(v.score!=null){const s=document.createElement('span');s.className='badge';s.textContent=(v.score>=0.3?'🔥 ':v.score<=-0.3?'🧊 ':'')+'Leistung '+(v.score>0?'+':'')+de(v.score)+' gegen deinen Schnitt';b.appendChild(s)}
 const plats=Object.entries(v.plats||{});
 plats.forEach(([p,x])=>{const row=document.createElement('div');row.className='pl';const t=document.createElement('span');t.className='chip '+(p==='instagram'?'ig':'tt');
  t.textContent=PLAT_N[p]+(x.t?' · '+String(x.t).slice(8,10)+'.'+String(x.t).slice(5,7)+'. '+String(x.t).slice(11,16):'');row.appendChild(t);
  const c=chips(x.m,p,7);c.style.margin='0';row.appendChild(c);b.appendChild(row)});
 const curves=plats.filter(([p,x])=>x.ret&&x.ret.length);
 if(curves.length&&v.dur)b.appendChild(retChart(v,curves));
 curves.forEach(([p,x])=>{const st=x.story;if(!st)return;const e=document.createElement('div');e.className='story';const h=st.hold||{};
  const pc=x=>x==null?'–':de(x,0);
  e.innerHTML='<b style="color:'+PLAT_C[p]+'">'+PLAT_N[p]+'</b>: nach 1 s noch <b>'+pc(h['1'])+' %</b>, nach 3 s <b>'+pc(h['3'])+' %</b>. Größter Absprung: −'+de(st.drop.pct,0)+' % ab '+de(st.drop.at)+' s'+(st.drop.what&&st.drop.what.length?' – '+st.drop.what.map(w=>w.replace(/</g,'&lt;')).join(', '):'');b.appendChild(e)});
 Object.keys(PLAT_N).forEach(p=>{const hs=(v.hist||[]).filter(h=>h.plat===p);if(hs.length<2)return;const e=document.createElement('div');e.className='story';
  e.textContent='Aufrufe '+PLAT_N[p]+': '+hs.map(h=>de(h.views,0)+' ('+String(h.t).slice(8,10)+'.'+String(h.t).slice(5,7)+'.)').join(' → ');b.appendChild(e)});
 const det=document.createElement('details');const sm=document.createElement('summary');sm.textContent='✏️ Zahlen von Hand';det.appendChild(sm);det.appendChild(manualBox(v));b.appendChild(det);
 d.appendChild(b);return d}
function retChart(v,curves){const W=600,H=150,L=34,R=8,T=10,B=24,ns='http://www.w3.org/2000/svg';const sv=document.createElementNS(ns,'svg');sv.setAttribute('viewBox','0 0 '+W+' '+H);sv.setAttribute('class','rc');
 const X=t=>L+(W-L-R)*t/v.dur,Y=p=>T+(H-T-B)*(1-p/100);const el=(n,a)=>{const e=document.createElementNS(ns,n);for(const k in a)e.setAttribute(k,a[k]);sv.appendChild(e);return e};
 if(v.hook&&v.hook[1]>v.hook[0]){el('rect',{x:X(v.hook[0]),y:T,width:X(v.hook[1])-X(v.hook[0]),height:H-T-B,fill:'#ffd60a14'});el('text',{x:X(v.hook[0])+3,y:T+11}).textContent='Hook'}
 (v.caps||[]).forEach(c=>{const r=el('rect',{x:X(c.s),y:H-B+4,width:Math.max(2,X(c.e)-X(c.s)),height:5,rx:2,fill:'#8b7bff88'});const ti=document.createElementNS(ns,'title');ti.textContent=c.t;r.appendChild(ti)});
 [0,50,100].forEach(p=>{el('line',{x1:L,x2:W-R,y1:Y(p),y2:Y(p),stroke:'#ffffff14'});el('text',{x:L-4,y:Y(p)+4,'text-anchor':'end'}).textContent=p+'%'});
 (v.cuts||[]).forEach(c=>el('line',{x1:X(c),x2:X(c),y1:T,y2:H-B,stroke:'#ffffff30','stroke-dasharray':'2 3'}));
 for(let s=0;s<=v.dur;s+=v.dur>30?10:5)el('text',{x:X(s),y:H-4,'text-anchor':'middle'}).textContent=s+' s';
 curves.forEach(([p,x])=>{el('polyline',{points:x.ret.map(([f,q])=>X(f*v.dur)+','+Y(q)).join(' '),fill:'none',stroke:PLAT_C[p],'stroke-width':2.2,'stroke-linejoin':'round'});
  const st=x.story;if(st&&st.drop&&st.drop.pct>=5){const a=st.drop.at,w=Math.min(1,v.dur-a);el('rect',{x:X(a),y:T,width:X(a+w)-X(a),height:H-T-B,fill:'#ff3b3022'});
   el('text',{x:X(a+w)+4,y:T+24,style:'fill:#ff8a80'}).textContent='−'+de(st.drop.pct,0)+' %'}});
 return sv}
function manualBox(v){const box=document.createElement('div');box.className='stat';const g=document.createElement('div');g.className='g';const ins={};
 STAT_F.forEach(([k,lab])=>{const w=document.createElement('div');const l=document.createElement('label');l.textContent=lab;const i=document.createElement('input');i.type='text';i.inputMode='numeric';i.placeholder='–';
  i.value=v[k]!=null?Number(v[k]).toLocaleString('de-DE'):'';ins[k]=i;w.append(l,i);g.appendChild(w)});
 const pw=document.createElement('div');const pl=document.createElement('label');pl.textContent='Plattform';const ps=document.createElement('select');
 [['instagram','Instagram'],['tiktok','TikTok'],['youtube','YouTube']].forEach(([k,n])=>{const o=document.createElement('option');o.value=k;o.textContent=n;ps.appendChild(o)});ps.value=v.platform||localStorage.getItem('statplat')||'instagram';pw.append(pl,ps);g.appendChild(pw);
 const ft=document.createElement('div');ft.className='ft';const b=document.createElement('button');b.type='button';b.textContent='Speichern';const sc=document.createElement('span');sc.className='sc';
 b.onclick=async()=>{const body={file:v.file,platform:ps.value};STAT_F.forEach(([k])=>body[k]=ins[k].value);localStorage.setItem('statplat',ps.value);b.disabled=true;b.textContent='…';
  const r2=await api('/api/stats',body);b.disabled=false;b.textContent='Speichern';if(r2.error){sc.textContent=r2.error;return}uPush({k:'set',el:'Zahlen',v:v.file,where:'Zahlen'});statsDraw(r2)};
 ft.append(b,sc);box.append(g,ft);return box}
async function statsLoad(){$('statsList').innerHTML='<p class="hint">Lade …</p>';try{statsDraw(await api('/api/stats'))}catch(e){$('statsList').textContent='Ging nicht.'}}
async function shotUpload(files){files=[...files].filter(f=>/^image\//.test(f.type)||/\.(png|jpe?g|heic|webp)$/i.test(f.name));if(!files.length)return;
 const R=$('shotReview');R.hidden=false;R.innerHTML='<h3>Lese '+files.length+' Screenshot'+(files.length>1?'s':'')+' …</h3><p class="hint" id="shotProg"></p>';const ids=[],errs=[];
 for(let i=0;i<files.length;i++){const f=files[i];$('shotProg').textContent=(i+1)+' / '+files.length+': '+f.name;
  try{const r=await fetch('/api/shot',{method:'POST',headers:{'X-Filename':encodeURIComponent(f.name||'eingefuegt.png'),'X-Mtime':String(f.lastModified||Date.now())},body:f});const j=await r.json();
   if(j.id)ids.push(j.id);if(j.error)errs.push((f.name||'Bild')+': '+j.error)}catch(e){errs.push((f.name||'Bild')+': '+e)}}
 ev('shots_upload',{n:files.length,ok:ids.length,errs:errs.length});await shotReview(ids,errs)}
async function shotReview(ids,errs){const R=$('shotReview');if(!ids.length){R.innerHTML='<h3>Nichts erkannt</h3>'+(errs||[]).map(e=>'<p class="hint warn">'+e.replace(/</g,'&lt;')+'</p>').join('');return}
 R.innerHTML='<h3>Ordne zu …</h3>';const r=await api('/api/shots/review',{ids});if(r.error){R.innerHTML='<h3>'+r.error+'</h3>';return}REVIEW=r.items;drawReview(errs)}
function drawReview(errs){const R=$('shotReview');R.innerHTML='';const h=document.createElement('h3');const nq=REVIEW.filter(x=>!x.sure).length;
 h.textContent='Erkannt: '+REVIEW.length+' Eintr'+(REVIEW.length===1?'ag':'äge')+(nq?' – '+nq+' bitte kurz prüfen':' – alles klar zugeordnet');R.appendChild(h);
 (errs||[]).forEach(e=>{const p=document.createElement('p');p.className='hint warn';p.textContent=e;R.appendChild(p)});
 const vids=(STATS&&STATS.videos)||[];
 REVIEW.forEach(it=>{const row=document.createElement('div');row.className='rv';const im=document.createElement('img');im.src=it.thumb||('/shot/'+it.shots[0]+'.jpg');row.appendChild(im);
  const mid=document.createElement('div');const k=document.createElement('div');k.className='k';k.textContent=(PLAT_N[it.plat]||'?')+' · '+(it.kind==='list'?'Liste'+(it.title?' „'+it.title+'“':''):'Detailansicht'+(it.shots.length>1?' ('+it.shots.length+' Bilder)':''))+(it.ret?' · mit Kurve':'');
  mid.append(k,chips(it.m,it.plat,8));row.appendChild(mid);
  const right=document.createElement('div');const sel=document.createElement('select');const add=(v,t)=>{const o=document.createElement('option');o.value=v;o.textContent=t;sel.appendChild(o)};
  add('','— nicht speichern —');const seen=new Set();(it.cands||[]).forEach(c=>{seen.add(c.file);add(c.file,c.file.replace(/\.mp4$/,'')+'  ('+c.why+')')});
  vids.filter(x=>!seen.has(x.file)).forEach(x=>add(x.file,x.file.replace(/\.mp4$/,'')));sel.value=it.pick||'';
  const ok=document.createElement('div');const upd=()=>{it.file=sel.value;ok.className='ok '+(sel.value?(it.sure&&sel.value===it.pick?'y':'q'):'');ok.textContent=!sel.value?'wird nicht gespeichert':it.sure&&sel.value===it.pick?'✓ sicher erkannt':sel.value===it.pick?'? wahrscheinlich – kurz prüfen':'von dir gewählt'};
  sel.onchange=()=>{upd();uPush({k:'set',el:'Zuordnung',v:sel.value,where:'Statistik'})};upd();right.append(sel,ok);row.appendChild(right);R.appendChild(row)});
 const ft=document.createElement('div');ft.className='rvft';const sv=document.createElement('button');sv.type='button';sv.className='pri';const no=document.createElement('button');no.type='button';no.textContent='Verwerfen';
 const n=()=>REVIEW.filter(x=>x.file).length;sv.textContent='✓ Speichern';sv.onclick=async()=>{const items=REVIEW.filter(x=>x.file).map(x=>({file:x.file,plat:x.plat,m:x.m,ret:x.ret,t:x.t,shots:x.shots}));
  if(!items.length){R.hidden=true;return}sv.disabled=true;sv.textContent='Speichere …';const r=await api('/api/shots/save',{items});
  ev('shots_save',{n:items.length,auto:REVIEW.filter(x=>x.file&&x.sure&&x.file===x.pick).length,changed:REVIEW.filter(x=>x.file&&x.file!==x.pick).length});
  R.innerHTML='<h3>✓ '+(r.saved||0)+' gespeichert</h3><p class="hint">Auswertung aktualisiert.</p>';REVIEW=null;if(!r.error)statsDraw(r)};
 no.onclick=()=>{R.hidden=true;REVIEW=null};ft.append(sv,no);R.appendChild(ft)}
$('shotPick').onclick=()=>$('shotFile').click();$('shotFile').onchange=e=>{shotUpload(e.target.files);e.target.value=''};
$('shotInbox').onclick=async()=>{const R=$('shotReview');R.hidden=false;R.innerHTML='<h3>Schaue im iCloud-Ordner nach …</h3>';const r=await api('/api/shots/inbox',{});
 if(r.error){R.innerHTML='<h3>'+r.error+'</h3>';return}if(!r.ids.length){R.innerHTML='<h3>Keine neuen Screenshots im Ordner</h3><p class="hint">Leg sie vom iPhone in iCloud Drive › '+($('shotInboxName').textContent||'clip transfer › Zahlen')+'.</p>';return}
 ev('shots_inbox',{n:r.ids.length});await shotReview(r.ids,[])};
{const dz=$('sheetStats');['dragenter','dragover'].forEach(t=>dz.addEventListener(t,e=>{e.preventDefault();$('shotDrop').classList.add('over')}));
 ['dragleave','drop'].forEach(t=>dz.addEventListener(t,e=>{if(t==='dragleave'&&dz.contains(e.relatedTarget))return;$('shotDrop').classList.remove('over')}));
 dz.addEventListener('drop',e=>{e.preventDefault();shotUpload(e.dataTransfer.files)});
 document.addEventListener('paste',e=>{if($('sheet').hidden||$('sheetStats').hidden)return;const fs=[...(e.clipboardData||{}).items||[]].filter(i=>i.kind==='file').map(i=>i.getAsFile()).filter(Boolean);if(fs.length){e.preventDefault();shotUpload(fs)}})}
function mdHtml(t){const esc=x=>x.replace(/&/g,'&amp;').replace(/</g,'&lt;');return t.split('\n').map(l=>{l=esc(l).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/`(.+?)`/g,'<code>$1</code>').replace(/^_(.+)_$/,'<i>$1</i>');
 return l.startsWith('# ')?'':l.startsWith('## ')?'<h3>'+l.slice(3)+'</h3>':l.startsWith('- ')?'<div class="li">'+l.slice(2)+'</div>':l?'<p class="hint">'+l+'</p>':''}).join('')}
async function learn(){$('learnBody').innerHTML='<p class="hint">Werte aus …</p>';try{const r=await api('/api/insights');$('learnBody').innerHTML=mdHtml(r.md||'')}catch(e){$('learnBody').textContent='Auswertung ging nicht.'}}
$('btnLearn').onclick=()=>openSheet('learn');$('btnStats').onclick=()=>openSheet('stats');$('lRefresh').onclick=learn;
$('lReport').onclick=async()=>{uFlush();$('lMsg').textContent='Schreibe Bericht …';const r=await api('/api/report',{});$('lMsg').textContent=r.error||('Gespeichert – liegt markiert im Finder.')};
// ---- Lern-Log: jeder Klick, jede Einstellung, was du dir wie lange ansiehst (bleibt lokal)
const SID=Math.random().toString(36).slice(2,10);let UQ=[],uTab0=Date.now();
function uLabel(el){const tag=el.tagName,inp=tag==='INPUT'||tag==='TEXTAREA',box=!inp&&tag!=='BUTTON'&&tag!=='SELECT'&&el.children.length>2;
 // Eingabefelder nie mit Inhalt loggen (Schlüssel!), Container nur mit Namen statt mit ihrem ganzen Text
 const t=(el.getAttribute('aria-label')||el.title||(inp?el.placeholder||'':box?'':el.textContent||el.value)||'').replace(/\s+/g,' ').trim().slice(0,50);
 return el.id?(t&&t!==el.id?el.id+': '+t:el.id):(t||tag.toLowerCase())}
function uWhere(el){const c=el.closest('.card,.sbox,.mbox,section');const h=c&&c.querySelector('h2,h3,b');return h?h.textContent.trim().slice(0,30):''}
function uPush(e){try{const d=e.k==='set'&&({'Text erkennen':'text','Bild':'rec'})[e.where];if(d&&window.UNDO&&UNDO[d])UNDO[d].lab=String(e.el).replace(/^Mini /,'').replace(/^(fmt|grade|move)$/,m=>({fmt:'Format',grade:'Farbe',move:'Bewegung'})[m]).replace(/^Textzeile (\d+)$/,'Text in Zeile $1')}catch(x){}e.ts=Date.now();e.tab=(typeof TAB!=='undefined')?TAB:'';UQ.push(e);if(UQ.length>=40)uFlush()}
function uFlush(){if(!UQ.length)return;const items=UQ;UQ=[];fetch('/api/event',{method:'POST',keepalive:true,headers:{'Content-Type':'application/json'},body:JSON.stringify({type:'ui',sid:SID,items})}).catch(()=>{})}
setInterval(uFlush,8000);window.addEventListener('pagehide',uFlush);
document.addEventListener('visibilitychange',()=>{uPush({k:document.hidden?'hide':'show'});if(document.hidden)uFlush()});
document.addEventListener('click',e=>{const el=e.target.closest&&e.target.closest('button,a,label,summary,select,input,textarea,video,canvas,img,[id]');if(!el||el.id==='sheet')return;uPush({k:'click',el:uLabel(el),where:uWhere(el)})},true);
document.addEventListener('change',e=>{const el=e.target;if(!el||!(el.id||el.name))return;let v=el.type==='checkbox'||el.type==='radio'?el.checked:el.value;
 if(/^k(Pix|Pex)$/.test(el.id)||el.type==='password')v=v?'***':'';if(typeof v==='string')v=v.slice(0,300);uPush({k:'set',el:el.id||el.name,v,where:uWhere(el)})},true);
const vName=v=>decodeURIComponent((v.currentSrc||v.src||'').split('?')[0].split('/').pop()||'video').slice(0,80);
['play','pause','ended','seeked'].forEach(t=>document.addEventListener(t,e=>{const v=e.target;if(v&&v.tagName==='VIDEO'&&!(vName(v).startsWith('lp_')&&!v.closest('#lkPrev'))&&!(t==='pause'&&v.ended)&&!(v.loop&&(t==='seeked'||t==='ended')&&(v.currentTime||0)<0.3))uPush({k:t,v:vName(v),at:+(v.currentTime||0).toFixed(1)})},true));
window.addEventListener('error',e=>/ResizeObserver loop/.test(e.message||'')||uPush({k:'jserr',msg:String(e.message||e).slice(0,200)}));
window.addEventListener('unhandledrejection',e=>uPush({k:'jserr',msg:'Promise: '+String(e.reason&&e.reason.message||e.reason).slice(0,200)}));
function closeSheet(){$('sheet').hidden=true}
const GB=n=>(n/1e9).toFixed(n<1e9?2:1).replace('.',',')+' GB';
async function storeInfo(msg){let r={};try{r=await api('/api/storage')}catch(e){return}
 $('storeInfo').textContent=(msg?msg+' ':'')+'Videos '+GB(r.videos)+' ('+r.videos_n+') · Clips '+GB(r.clips)+' · Zwischendateien '+GB(r.tmp)+(r.own_n?' · Eigene Clips '+GB(r.own)+' ('+r.own_n+', bleiben)':'')+'. Nicht gesendete Videos kommen nach '+r.keep_days+' Tagen automatisch in den Papierkorb, unbenutzte Clips nach '+r.clip_days+' Tagen weg.'}
$('cleanNow').onclick=async()=>{$('cleanNow').disabled=true;const r=await api('/api/cleanup',{});$('cleanNow').disabled=false;
 if(r.error){$('storeInfo').textContent=r.error;return}storeInfo(r.freed?'✓ '+GB(r.freed)+' frei ('+r.videos+' Videos im Papierkorb).':'✓ Nichts Altes gefunden.');recent()};
$('openHome').onclick=()=>api('/api/reveal',{file:''}).catch(()=>{});
// v2.25: Stimm-Trennung – Test misst an deinen korrigierten Zeilen, ob sie dir Korrekturen spart
function sepText(r){const t=r.test;let s=(r.active?'Gerade AN':'Gerade AUS')+(r.mode==='auto'?' (automatisch)':'')+'. ';
 if(t)s+='Letzter Test ('+t.date+', '+t.n+' Ausschnitte, '+t.words+' Wörter): ohne Trennung '+t.err_off+' Wörter falsch, mit '+t.err_on+
  ' · Wartezeit '+t.t_off+' s → '+t.t_on+' s'+(t.dt_off!=null&&t.dt_on!=null?' · Zeilenanfang daneben Ø '+t.dt_off+' s → '+t.dt_on+' s':'')+'. '+(t.on?'→ lohnt sich, bleibt an.':'→ bringt bei dir zu wenig, bleibt aus.');
 else s+='Noch nicht getestet – passiert von selbst.';
 if(r.tune&&r.tune.state==='running')s+=' · Läuft gerade im Hintergrund: '+(r.tune.msg||'…');if(r.fail)s+=' · Test ging zuletzt nicht: '+r.fail;return s}
async function sepInfo(){let r;try{r=await api('/api/sep',{})}catch(e){return}$('sepMode').value=r.mode;$('sepInfo').textContent=sepText(r)}
$('sepMode').onchange=async e=>{const r=await api('/api/sep',{mode:e.target.value});$('sepInfo').textContent=sepText(r);ev('click',{label:'Stimme trennen',v:e.target.value})};
$('sepTest').onclick=async()=>{const b=$('sepTest');b.disabled=true;$('sepMsg').textContent='Startet … (dauert ein paar Minuten)';
 const r=await api('/api/septest',{});if(r.error){$('sepMsg').textContent=r.error;b.disabled=false;return}ev('click',{label:'Stimm-Test'});
 const tp=async()=>{const st=await api('/api/status?id='+r.id);$('sepMsg').textContent=(st.log||[]).slice(-1)[0]||'…';
  if(st.state==='running')return setTimeout(tp,1500);b.disabled=false;if(st.state==='error')$('sepMsg').textContent='⚠ '+st.error;sepInfo()};tp()};
async function appInfo(){storeInfo();sepInfo();let r={};try{r=await api('/api/appinfo')}catch(e){return}
 $('appInfo').textContent=r.installed?('Installiert: '+r.path+(r.running_as_app?' · läuft gerade als App':'')+(r.app_version&&r.app_version!==r.version?' · App-Version '+r.app_version:'')):'Noch nicht installiert.';
 $('appInstall').textContent=r.installed?'🖥 App neu installieren / aktualisieren':'🖥 Als Mac-App installieren';
 $('changelog').innerHTML='';(r.changelog||[]).forEach(([v,items])=>{const b=document.createElement('b');b.textContent='v'+v;const ul=document.createElement('ul');items.forEach(t=>{const li=document.createElement('li');li.textContent=t;ul.appendChild(li)});$('changelog').append(b,ul)})}
$('appInstall').onclick=async()=>{$('appInstall').disabled=true;$('appInfo').textContent='Installiere …';const r=await api('/api/install',{});$('appInstall').disabled=false;
 if(r.error){$('appInfo').textContent=r.error;return}$('appInfo').textContent='✓ Installiert: '+r.path+'. Ab jetzt einfach „Reelation“ in Programme / Spotlight öffnen.';ev('app_install',{path:r.path})};
$('appQuit').onclick=async()=>{if(!confirm('Reelation beenden?'))return;try{await api('/api/quit',{})}catch(e){}document.body.innerHTML='<div style="padding:80px;text-align:center;font:20px -apple-system,sans-serif;color:#9aa1bd">Reelation ist beendet. Du kannst das Fenster schließen.</div>'};
let UPD={};
function updUI(r){if(r)UPD=r;const ready=UPD.state==='ready'&&UPD.version;$('updBtn').hidden=!ready;$('updGo').hidden=!ready;
 if(ready)$('updBtn').textContent='⬆ Update '+UPD.version;
 const when=UPD.checked?' · zuletzt geschaut '+new Date(UPD.checked*1000).toLocaleTimeString('de-DE',{hour:'2-digit',minute:'2-digit'}):'';
 $('updInfo').textContent=ready?('Version '+UPD.version+' ist bereit.')
  :UPD.state==='checking'?'Schaue auf GitHub nach …':UPD.state==='current'?('Du hast die neueste Version (v'+(UPD.current||'__VERSION__')+')'+when+'.')
  :UPD.state==='error'?('Konnte gerade nicht nachschauen ('+UPD.error+'). Ich probier es beim nächsten Start wieder.')
  :(UPD.auto===false?'Im Terminal keine Auto-Updates.':'Kommen automatisch.');
 const ul=$('updNews');ul.innerHTML='';(ready?UPD.news||[]:[]).forEach(t=>{const li=document.createElement('li');li.textContent=t;ul.appendChild(li)})}
async function updLoad(){try{updUI(await api('/api/update'))}catch(e){}}
$('updBtn').onclick=()=>{openSheet('settings');updLoad()};
$('updCheck').onclick=async()=>{$('updCheck').disabled=true;updUI({state:'checking'});try{updUI(await api('/api/update_check',{}))}catch(e){}$('updCheck').disabled=false};
$('updGo').onclick=async()=>{const r=await api('/api/restart',{});if(r.error){alert(r.error);return}ev('update_restart',{to:UPD.version});
 document.body.innerHTML='<div style="padding:80px;text-align:center;font:20px -apple-system,sans-serif;color:#9aa1bd">Starte neu mit Version '+UPD.version+' …</div>';
 const want=UPD.version;let n=0;const t=setInterval(async()=>{n++;try{const p=await(await fetch('/api/ping')).json();if(p.version===want){clearInterval(t);location.reload()}}catch(e){}if(n>90)clearInterval(t)},1000)};
function ping(){fetch('/api/ping').then(r=>r.json()).then(d=>{if((d.update||'')!==(UPD.state==='ready'?UPD.version:''))updLoad()}).catch(()=>{})}
setInterval(ping,20000);setTimeout(ping,8000);updLoad();
$('btnRecent').onclick=()=>openSheet('recent');$('btnSettings').onclick=()=>openSheet('settings');$('sheetClose').onclick=closeSheet;$('sheet').onclick=e=>{if(e.target.id==='sheet')closeSheet()};
// v2.38 – Größen für „Video + Text“ (wie bei CharlieScreen): Chip in der Kachel wählt die Größe und startet
const VFMTS=[['reel','9:16',9/16,'Reel'],['p45','4:5',0.8,'Feed'],['square','1:1',1,'Quadrat'],['l54','5:4',1.25,'Quer'],['landscape','16:9',16/9,'Breit'],['l43','4:3',4/3,'Retro'],['w219','21:9',21/9,'Kino']];
let VFMT='reel';try{const v=localStorage.getItem('vfmt');if(VFMTS.some(x=>x[0]===v))VFMT=v}catch(e){}
const vfAr=()=>(VFMTS.find(x=>x[0]===VFMT)||VFMTS[0])[2],vfName=()=>(VFMTS.find(x=>x[0]===VFMT)||VFMTS[0])[1];
function vfIcon(k){const x=VFMTS.find(v=>v[0]===k)||VFMTS[0],ar=x[2],ic=$('vfIcon'),cap=$('vfCap');if(!ic)return;
 const M=112,w=ar>=1?M:Math.round(M*ar),h=ar>=1?Math.round(M/ar):M;ic.style.setProperty('--w',w+'px');ic.style.setProperty('--h',h+'px');if(cap)cap.textContent=x[3]+' · '+x[1]}
function vfUI(){const box=$('vfmts');if(!box)return;box.innerHTML='';VFMTS.forEach(([k,l,ar,n])=>{const c=document.createElement('span');c.className='vf'+(k===VFMT?' on':'');c.dataset.f=k;c.title=n+' '+l;
  const M=26,w=ar>=1?M:Math.round(M*ar),h=ar>=1?Math.round(M/ar):M;c.innerHTML='<span class="bx"><i style="width:'+w+'px;height:'+h+'px"></i></span><b>'+n+'</b><small>'+l+'</small>';
  c.onmouseenter=()=>vfIcon(k);c.onmouseleave=()=>vfIcon(VFMT);box.appendChild(c)});vfIcon(VFMT)}
vfUI();
document.querySelectorAll('#tabs button').forEach(b=>b.onclick=e=>{const vc=e.target&&e.target.closest&&e.target.closest('.vf'),f=vc&&vc.dataset.f;
 if(f){VFMT=f;try{localStorage.setItem('vfmt',f)}catch(x){}vfUI();uPush({k:'set',el:'Format',v:f,where:'Start'})}
 setTab(b.dataset.t);ev('tab',{tab:b.dataset.t,fmt:b.dataset.t==='text'?VFMT:undefined});goStep('song')});
(()=>{const st=document.createElement('style');st.textContent=Object.keys(FONTS).map(k=>"@font-face{font-family:'rg-"+k+"';src:url('/font/"+k+"')}").join('');document.head.appendChild(st);
 Object.entries(FONTS).forEach(([k,v])=>{const b=document.createElement('button');b.type='button';b.dataset.f=k;b.style.fontFamily="'rg-"+k+"',Impact,sans-serif";
  b.innerHTML='<span style="display:inline-block;transform:scaleY('+Math.min(1.4,v[2])+');font-size:'+Math.round(22*v[4])+'px;font-weight:'+(v[3]||400)+'">MOVE OUT</span><small></small>';b.querySelector('small').textContent=v[0];b.onclick=()=>{capFont=k;fontsUI();capSave();prevShow(CAPS[0])};$('fonts').appendChild(b)});fontsUI()})();
function fontsUI(){document.querySelectorAll('#fonts button').forEach(b=>b.classList.toggle('on',b.dataset.f===capFont))}
let capAcc='rot';
function capStyle(){return{acc:capAcc,font:capFont,color:$('capColor').value,custom:$('capCustom').value,look:$('capLook').value,anim:$('capAnim').value,size:(+$('capSize').value)/100,pos:$('capPos').value,contrast:$('capContrast').value,upper:$('capUpper').checked,shift:+$('capShift').value,pair:$('capPair').checked,yoff:+(+$('capY').value/100).toFixed(3)}}
function capsClean(){return CAPS.filter(c=>c.t.trim()&&c.e>c.s).map(c=>{const o={t:c.t.trim().replace(/\s*\/\s*/g,' / '),s:+(+c.s).toFixed(2),e:+(+c.e).toFixed(2)},ws=capWs(c);if(ws)o.w=ws;return o})}
// v2.30 – „ich cutte die Sätze da, wo ich sie sage – im Zweizeiligen muss er dann 1, 2 zusammenfügen“: je zwei deiner Zeilen
// werden EINE Einblendung (eine Zeile pro Reihe), die zweite kommt dazu, wenn du sie rappst (r2). Gespeichert wird nie gepaart.
function pairGroups(st){const L=CAPS.filter(c=>c.t.trim()&&c.e>c.s),map=new Map(),list=[];
 for(let i=0;i<L.length;i++){const a=L[i],b=L[i+1];
  if(st&&st.pair&&b&&!/\//.test(a.t)&&!/\//.test(b.t)&&b.s-a.e<=0.8&&b.e-a.s<=8){const o={t:a.t.trim()+' / '+b.t.trim(),s:a.s,e:b.e,r2:b.s,pair:1};
   if(capWs(a)&&capWs(b))o.w=a.w.concat(b.w);map.set(a,o);map.set(b,o);list.push(o);i++}else{map.set(a,a);list.push(a)}}
 return{map,list}}
function capsOut(st){st=st||capStyle();if(!st.pair)return capsClean();return pairGroups(st).list.map(c=>{const o={t:c.t.trim().replace(/\s*\/\s*/g,' / '),s:+(+c.s).toFixed(2),e:+(+c.e).toFixed(2)},ws=capWs(c);
 if(ws)o.w=ws;if(c.r2!=null)o.r2=+(+c.r2).toFixed(2);return o})}
/* ---- Zeilen bilden: wie ein Mensch – an Pausen und Satzzeichen, nie nach „der/von/und …“, und so, wie DU sonst trennst */
const FW=new Set(__FUNCWORDS__);let LEARN={bond:{},avg:0,n:0};
const nw=w=>String(w).toLowerCase().replace(/’/g,"'").replace(/[^\p{L}\p{N}']+/gu,'');
function wpcN(){return +$('wpc').value||3}
function group(ws,n){const out=[],phr=[];const two=n>=6,tgt=two?Math.max(4,Math.min(7,LEARN.n>=8&&LEARN.avg>2?LEARN.avg+1:5)):n,maxc=two?38:(n<=2?16:26),maxw=two?9:n+2;
 ws.forEach((w,i)=>{const p=ws[i-1];if(!p||w.s-p.e>0.35||/[.,!?;:]$/.test(p.w)||p.br)phr.push([]);phr[phr.length-1].push(w)});
 const cost=(ph,i,j)=>{const k=j-i;let ch=-1;for(let q=i;q<j;q++)ch+=ph[q].w.length+1;
  let c=(k>tgt?0.9:0.35)*(k-tgt)*(k-tgt);if(ch>maxc)c+=(ch-maxc)*0.7;
  if(j<ph.length){const a=nw(ph[j-1].w),b=nw(ph[j].w),bd=LEARN.bond[a+'|'+b]||0;
   if(FW.has(a))c+=3;if(bd>0)c+=2.5*Math.min(3,bd);else if(bd<0)c-=1.5*Math.min(3,-bd);
   c-=Math.min(0.3,Math.max(0,ph[j].s-ph[j-1].e))*8;if(/[,;:!?.]$/.test(ph[j-1].w))c-=2}
  if(k===1&&tgt>1&&ph.length>1)c+=nw(ph[i].w).length<6?1.2:0.4;return c};
 for(const ph of phr){const m=ph.length,best=[0],from=[0];
  for(let j=1;j<=m;j++){best[j]=1e9;for(let i=Math.max(0,j-maxw);i<j;i++){const v=best[i]+cost(ph,i,j);if(v<best[j]){best[j]=v;from[j]=i}}}
  const cuts=[];for(let j=m;j>0;j=from[j])cuts.unshift([from[j],j]);
  cuts.forEach(([i,j])=>{const part=ph.slice(i,j);out.push({t:part.map(w=>w.w).join(' '),s:part[0].s,e:part[part.length-1].e,w:part.map(w=>({w:w.w,s:w.s,e:w.e}))})})}
 // v2.34 – gemessen an deinen Zeitleisten-Korrekturen: 38 von 43 Zeilenenden hast du LÄNGER gezogen, im Mittel +0,43 s (der Text war
 // weg, bevor das letzte Wort ausgeklungen ist). Jetzt bleibt jede Zeile bis 0,45 s nach dem letzten Wort stehen – höchstens bis kurz
 // vor der nächsten Zeile. Kürzere Pausen werden damit automatisch überbrückt (kein Aufblitzen zwischen zwei Zeilen).
 out.forEach((c,i)=>{const nx=out[i+1],lim=nx?nx.s-0.03:c.e+0.6;let e=Math.min(c.e+0.45,lim);if(e-c.s<0.35)e=Math.min(c.s+0.35,Math.max(lim,c.s+0.2));c.e=+e.toFixed(2);c.s=+c.s.toFixed(2);c.t=c.t.replace(/[.,!?;:]+$/,'')});
 return out}
function splitTwo(ws){let best=1e9,bi=1;const tot=ws.join(' ').length;for(let i=1;i<ws.length;i++){const l=ws.slice(0,i).join(' ').length;let c=Math.abs(2*l-tot)/Math.max(1,tot)*4;
 if(FW.has(nw(ws[i-1])))c+=3;if(/[,;:.!?]$/.test(ws[i-1]))c-=1.5;if(c<best){best=c;bi=i}}return[ws.slice(0,bi).join(' '),ws.slice(bi).join(' ')]}
function capLines(t){const f=t.split('/').map(x=>x.trim()).filter(Boolean);if(f.length>1)return f.slice(0,3);const ws=f.join(' ').split(/\s+/).filter(Boolean),j=ws.join(' ');
 return ws.length>=3&&j.length>15?splitTwo(ws):[j]}
/* ---- Song-Gedächtnis: jeder Teil nur einmal, mit der Zeit kennt er den ganzen Songtext */
let MEM=null,CAPS_EDITED=false,memDirty=false,memTimer=0,memLogged='',memBusy=false;
const regKey=()=>song?song.id+'|'+song.start.toFixed(2)+'|'+song.end.toFixed(2):'';
async function memSave(log,key){key=key||capsFor;if(!key||!song)return;const [id,st,en]=key.split('|');clearTimeout(memTimer);
 if(!memDirty&&!(log&&memLogged!==key&&CAPS.length))return;memDirty=false;if(log)memLogged=key;
 try{await api('/api/lyrics',{song:{id,start:+st,end:+en},lines:capsClean(),pasted:$('lyrics').value,edited:CAPS_EDITED,log:!!log});songLyr()}catch(e){}}
function memSoon(edited){try{uSync('text')}catch(e){}if(edited)CAPS_EDITED=true;memDirty=true;clearTimeout(memTimer);memTimer=setTimeout(()=>memSave(false),1500)}
async function memLoad(force){if(!song||memBusy)return;const k=regKey();if(!force&&k===capsFor)return;memBusy=true;
 try{if(capsFor&&capsFor!==k&&(memDirty||CAPS.length))await memSave(true,capsFor);
  const r=await api('/api/lyrics?id='+encodeURIComponent(song.id)+'&start='+song.start+'&end='+song.end);if(regKey()!==k)return;
  MEM=r;LEARN=r.learn||LEARN;if(r.pasted&&!$('lyrics').value.trim())$('lyrics').value=r.pasted;
  capsFor=k;WORDS=[];VOICE=[];CAPS=(r.lines||[]).map(l=>({t:l.t,s:l.s,e:l.e}));CAPS_EDITED=false;memDirty=false;capsUI();uBase('text');
  let m='';$('txGo').textContent='🎤 Text aus dem Ausschnitt erkennen';$('txMsg').classList.remove('warn');
  if(r.frac>=0.9){m='📚 Diesen Teil kennt er schon – '+CAPS.length+' Zeilen aus deinem Song-Gedächtnis. Nur noch drüberlesen.';$('txGo').textContent='🎤 Trotzdem neu erkennen'}
  else if(r.frac>0)m='📚 '+Math.round(r.frac*100)+' % schon da – Erkennen ergänzt den Rest.';
  else if(r.total_lines)m='📚 Von „'+r.name+'“ sind schon '+r.total_lines+' Zeilen gespeichert (andere Stellen). Dieser Teil ist neu.';
  if(r.dur_mismatch)m+=' ⚠️ Songdatei anders lang – Zeiten prüfen.';
  $('txMsg').textContent=m;if(r.frac>0)ev('lyrics_mem',{frac:r.frac,lines:CAPS.length})}
 catch(e){}finally{memBusy=false}}
// v2.35 – Bericht 15.12. 18:54: „es gibt keine Schritt-zurück-Taste – ⌘Z macht nichts. Welche App hat kein Zurück?“
// Rückgängig/Wiederholen je Schritt (Text, Song-Ausschnitt, Clip-Auswahl, Bild): ⌘Z / ⇧⌘Z (Strg+Z / Strg+Y) und ↶ ↷ oben.
// Prinzip: je Bereich der zuletzt bestätigte Stand (last). Jede Änderung meldet sich per uSync → der alte Stand kommt auf den Stapel.
// Getippt, aber noch nicht bestätigt (Feld hat noch den Fokus) → ⌘Z holt den Stand vor dem Tippen. Anderer Song/Ausschnitt (key) = neuer Verlauf.
var UNDO={},UCL=new Map();
const UDOM={
 text:{key:()=>capsFor||'',snap:()=>JSON.stringify(CAPS.map(c=>c.w?{t:c.t,s:c.s,e:c.e,w:c.w}:{t:c.t,s:c.s,e:c.e})),
  load:s=>{const fi=[...$('caps').querySelectorAll('input[type=text]')].indexOf(document.activeElement);CAPS=JSON.parse(s);CAPS_EDITED=true;capsUI();
   memDirty=true;clearTimeout(memTimer);memTimer=setTimeout(()=>memSave(false),1500);
   const ins=$('caps').querySelectorAll('input[type=text]'),el=ins[Math.min(fi,ins.length-1)];if(fi>=0&&el){el.focus({preventScroll:true});el.setSelectionRange(el.value.length,el.value.length);capFollow(Math.min(fi,ins.length-1))}}},
 song:{key:()=>song?song.id:'',snap:()=>song?JSON.stringify([+song.start.toFixed(3),+song.end.toFixed(3),$('drop').value]):null,
  load:s=>{const o=JSON.parse(s);stopSong();song.start=o[0];song.end=o[1];$('drop').value=o[2];info();draw()}},
 clips:{key:()=>TAB,snap:()=>{const a=[...sel.values()];a.forEach(c=>UCL.set(c.id,c));return JSON.stringify(a.map(c=>c.id+(c.from0?'^':'')))},
  load:s=>{sel.clear();JSON.parse(s).forEach(k=>{const f0=k.endsWith('^'),id=f0?k.slice(0,-1):k,c=UCL.get(id);if(c){c.from0=f0;sel.set(id,c)}});upd();renderTray(true)}},
 rec:{key:()=>RECF&&song?RECF.id+'|'+song.id+'|'+song.start.toFixed(2)+'|'+song.end.toFixed(2):'',
  snap:()=>RECF&&song&&RECC&&RECE.length?JSON.stringify({E:RECE,V:RECV,X:RECX,o:recOutL,c:RECC,y:recSyncAt,f:REC.fmt,m:REC.move,g:REC.grade}):null,
  load:s=>{const o=JSON.parse(s);recStop();RECE=o.E;RECV=o.V;RECX=o.X;recOutL=o.o;recSel=null;RECC=o.c;recSyncAt=o.y;REC.fmt=o.f;REC.move=o.m;REC.grade=o.g;
   recAt=RECE.length?RECE[0].a:0;recEdited=true;try{localStorage.setItem('rec',JSON.stringify(REC))}catch(e){}
   recSegs();cropDraw();recT=Math.min(recT,recTotal());recDraw();prevBox();renderStepper();recMsg('');recShowTl(recT)}}};
Object.keys(UDOM).forEach(d=>UNDO[d]={u:[],r:[],last:null,lx:null,key:null,lab:''});
const uDom=()=>({text:'text',song:'song',clips:'clips',rec:'rec'})[STEP]||null;
function uFresh(d){const D=UNDO[d],k=UDOM[d].key();if(D.key!==k){D.key=k;D.u=[];D.r=[];D.last=null;D.lab=''}return D}
function uSync(d,lab){const U=UDOM[d],D=uFresh(d),s=U.snap();if(s==null)return;
 if(D.last==null||s===D.last){if(D.last==null||U.extra)D.lx=U.extra?U.extra():null;D.last=s;D.lab='';uBtns();return}
 D.u.push({s:D.last,x:D.lx,lab:lab||D.lab||'Änderung'});if(D.u.length>150)D.u.shift();D.r=[];D.last=s;D.lx=U.extra?U.extra():null;D.lab='';uBtns()}
function uBase(d){try{const U=UDOM[d],D=uFresh(d);D.last=U.snap();D.lx=U.extra?U.extra():null;D.lab='';uBtns()}catch(e){}}
function uEnter(){try{const d=uDom();if(d){const D=uFresh(d);if(D.last==null)uBase(d);else uSync(d)}uBtns()}catch(e){}}
function uToast(t){let el=$('uToast');if(!el){el=document.createElement('div');el.id='uToast';el.setAttribute('role','status');document.body.appendChild(el)}
 el.textContent=t;el.classList.add('on');clearTimeout(el._t);el._t=setTimeout(()=>el.classList.remove('on'),1600)}
function uDo(redo){const d=uDom();if(!d)return;const U=UDOM[d],D=uFresh(d),cur=U.snap();if(cur==null)return;
 if(!redo&&D.last!=null&&cur!==D.last){D.r.push({s:cur,x:U.extra?U.extra():null,lab:D.lab||'Tippen'});const lab=D.lab||'Tippen';D.lab='';U.load(D.last,D.lx);uToast('↶ Rückgängig: '+lab);uPush({k:'set',el:'Rückgängig',v:lab,where:d});uBtns();return}
 const A=redo?D.r:D.u,B=redo?D.u:D.r;if(!A.length){uToast(redo?'Nichts zum Wiederholen':'Nichts mehr rückgängig zu machen');return}
 const e=A.pop();B.push({s:cur,x:U.extra?U.extra():null,lab:e.lab});D.last=e.s;D.lx=e.x;D.lab='';U.load(e.s,e.x);
 if(d==='rec')D.key=U.key();uToast((redo?'↷ Wiederholt: ':'↶ Rückgängig: ')+e.lab);uPush({k:'set',el:redo?'Wiederholen':'Rückgängig',v:e.lab,where:d});uBtns()}
function uBtns(){const d=uDom(),ub=$('undoB'),rb=$('redoB');if(!ub)return;if(!d){ub.disabled=rb.disabled=true;return}
 const D=UNDO[d],k=UDOM[d].key();if(D.key!==k){ub.disabled=rb.disabled=true;return}let s=null;try{s=UDOM[d].snap()}catch(e){}
 ub.disabled=!(D.u.length||(D.last!=null&&s!=null&&s!==D.last));rb.disabled=!D.r.length}
$('undoB').onclick=()=>uDo(false);$('redoB').onclick=()=>uDo(true);
['undoB','redoB'].forEach(id=>$(id).addEventListener('mousedown',e=>e.preventDefault()));   // Fokus bleibt im Textfeld
document.addEventListener('keydown',e=>{if(!(e.metaKey||e.ctrlKey)||e.altKey)return;const k=(e.key||'').toLowerCase();
 const redo=(k==='z'&&e.shiftKey)||(k==='y'&&e.ctrlKey&&!e.metaKey);if(k!=='z'&&!redo)return;
 const a=document.activeElement;if(a&&/^(INPUT|TEXTAREA)$/.test(a.tagName)&&!a.closest('#caps')&&!/^(range|checkbox|radio|button)$/.test(a.type))return;  // andere Felder: eigenes Rückgängig des Felds
 if(!$('sheet').hidden||($('modal')&&!$('modal').hidden)||!uDom())return;e.preventDefault();e.stopPropagation();uDo(redo)},true);
// v2.37 – „Autocorrection muss unbedingt off sein, der ändert mir Slang-Wörter“: macOS-Autokorrektur, Großschreibung, Rechtschreib-
// prüfung und „intelligente“ Anführungszeichen aus – in allen Textfeldern, in die du Songtext schreibst.
function noFix(el){if(!el)return el;el.setAttribute('autocorrect','off');el.setAttribute('autocapitalize','off');el.setAttribute('autocomplete','off');el.spellcheck=false;el.setAttribute('spellcheck','false');return el}
['lyrics','terms'].forEach(id=>noFix($(id)));
// v2.37 – „wenn ich während des Laufens eingreife, muss dieses Runterlaufen stoppen, erst wenn ich neu starte, wieder weiter“
let capFollowOff=false;
['wheel','pointerdown','keydown','touchstart'].forEach(k=>$('caps').addEventListener(k,()=>{if(capSrc)capFollowOff=true},{passive:true}));
// v2.38 – „ich unterbreche, und an der Stelle, wo ich schreibe, soll es stehen bleiben“: Tippen oder Klicken in eine Zeile hält an
['keydown','pointerdown'].forEach(k=>$('caps').addEventListener(k,e=>{if(capSrc&&e.target&&e.target.tagName==='INPUT'&&e.key!=='Escape'){try{capSrc.stop()}catch(x){}}},true));
function capsUI(){const box=$('caps');box.innerHTML='';tlSel=-1;capNowI=-1;capFolI=-1;
 if(!CAPS.length){box.innerHTML='<p class="hint">Noch kein Text.</p>';tlDraw();return}
 const focusRow=(i,pos)=>{const el=$('caps').querySelectorAll('input[type=text]')[i];if(el){el.focus({preventScroll:true});capFollow(i,1);if(pos!=null)el.setSelectionRange(pos,pos)}};
 CAPS.forEach((c,i)=>{const r=document.createElement('div');r.className='cap';r.dataset.i=i;
  const pl=document.createElement('button');pl.textContent='▶';pl.title='Ab dieser Zeile abspielen (läuft bis zum Ende durch)';pl.setAttribute('aria-label','Zeile '+(i+1)+' anhören');pl.onclick=()=>playCaps(c.s);
  const s=document.createElement('input');s.type='number';s.step='0.05';s.value=c.s;s.title='Start (s)';s.onchange=()=>{UNDO.text.lab='Zeit';c.s=+s.value;prevShow();tlDraw();memSoon(true)};
  const e=document.createElement('input');e.type='number';e.step='0.05';e.value=c.e;e.title='Ende (s)';e.onchange=()=>{UNDO.text.lab='Zeit';c.e=+e.value;tlDraw();memSoon(true)};
  const t=document.createElement('input');t.type='text';noFix(t);t.value=c.t;t.setAttribute('aria-label','Textzeile '+(i+1));let before=c.t;
  t.oninput=()=>{if(Date.now()-(t._ut||0)>1200)uSync('text','Text in Zeile '+(i+1));t._ut=Date.now();c.t=t.value;UNDO.text.lab='Text in Zeile '+(i+1);uBtns();if(c.w&&c.t.replace(/\//g,' ').split(/\s+/).filter(Boolean).length!==c.w.length)delete c.w;prevShow(c)};t.onfocus=()=>{before=c.t;prevShow(c)};
  t.onchange=()=>{if(c.t!==before){uPush({k:'set',el:'Textzeile '+(i+1),v:before+' → '+c.t,where:'Text erkennen'});before=c.t;memSoon(true)}};
  t.onkeydown=ev2=>{if(ev2.key==='Backspace'&&i>0&&t.selectionStart===0&&t.selectionEnd===0){ev2.preventDefault();uSync('text','Text in Zeile '+(i+1));const p=CAPS[i-1],pl=p.t.length;
    uPush({k:'set',el:'Zeilen verbunden',v:p.t+' + '+c.t,where:'Text erkennen'});
    p.t=(p.t+' '+c.t).trim();p.w=p.w&&c.w?p.w.concat(c.w):undefined;p.e=c.e;CAPS.splice(i,1);capsUI();focusRow(i-1,pl);memSoon(true);return}
   if(ev2.key!=='Enter')return;ev2.preventDefault();const pos=t.selectionStart;
   const a=c.t.slice(0,pos).trim(),b=c.t.slice(pos).trim();if(!a||!b)return;uSync('text','Text in Zeile '+(i+1));
   const na=a.replace(/\//g,' ').split(/\s+/).filter(Boolean).length;let mid,wa,wb;
   if(c.w&&na<c.w.length){mid=c.w[na].s;wa=c.w.slice(0,na);wb=c.w.slice(na)}else mid=c.s+(c.e-c.s)*a.length/(a.length+b.length);
   mid=+mid.toFixed(2);uPush({k:'set',el:'Zeile geteilt',v:a+' | '+b,where:'Text erkennen'});
   CAPS.splice(i+1,0,{t:b,s:mid,e:c.e,w:wb});c.t=a;c.w=wa;c.e=+Math.max(c.s+0.1,mid-0.02).toFixed(2);capsUI();focusRow(i+1,0);memSoon(true)};
  const x=document.createElement('button');x.textContent='×';x.title='Zeile löschen';x.setAttribute('aria-label','Zeile '+(i+1)+' löschen');x.onclick=()=>{uPush({k:'set',el:'Zeile gelöscht',v:c.t,where:'Text erkennen'});CAPS.splice(i,1);capsUI();memSoon(true)};
  const tm=document.createElement('div');tm.className='tm';tm.append(s,e);r.append(pl,t,x,tm);box.appendChild(r)});tlDraw()}
const CAP_SOLID={weiss:'#f4f4f0',creme:'#f3e6cc',schwarz:'#111111'},CAP_PAL={neon:['#ff00d4','#00f0ff','#39ff14','#ffe600','#ff2a2a','#8a2bff','#ff7a00'],pastell:['#ffd1dc','#c1f0dc','#fdfd96','#d9c2f0','#aed8ef','#ffdac1']};
function capColor(i,t){const m=$('capColor').value;if(m==='auto')return CAP_SOLID.weiss;if(CAP_SOLID[m])return CAP_SOLID[m];if(m==='eigen')return $('capCustom').value;
 if(m==='flash'){const k=Math.floor((t!=null?t:performance.now()/1000)/0.34)+i*3,neo=['neon','glow'].includes($('capLook').value);return'hsl('+Math.round((330+k*137.5)%360)+',100%,'+(neo?56:68)+'%)'}
 if(CAP_PAL[m])return CAP_PAL[m][(i*2)%CAP_PAL[m].length];return['#c8fff4','#4b4bff','#ff3b1f','#ff3cf0','#b8ff1a','#c9a8ff','#e01b1b','#3fe0ff'][(i*5+2)%8]}
function prevShow(c){const sp=$('capPrevT');if(!c){sp.textContent='';cpvKey='';capPrevImg().hidden=true;return}const i=CAPS.indexOf(c),st=capStyle(),v=FONTS[st.font]||[0,0,1];capMark(i);
 if(NEW3[st.look])return prevShow3(sp,c,i,st);capPrevImg().hidden=true;sp.style.width='';sp.style.left='';sp.style.right='';
 let t=st.upper?c.t.toUpperCase():c.t;sp.style.whiteSpace='pre-line';sp.textContent=capLines(t).join('\n');sp.style.fontFamily="'rg-"+st.font+"',Impact,sans-serif";sp.style.fontWeight=v[3]||400;const col=capColor(i,capSrc?capNow:null),dark=$('capColor').value==='schwarz';
 const pw=$('capPrev').clientWidth||112;let fs=pw*0.1*st.size*(v[4]||1)*(st.look==='spaced'?0.7:1);sp.style.fontSize=fs+'px';
 if(st.look!=='spaced'){sp.style.letterSpacing='0';const w=sp.getBoundingClientRect().width,want=pw*0.5*Math.min(1,st.size),mx=pw*(st.look==='vhs'||st.look==='glow'?0.94:0.86);if(w>0&&w<want*0.98){fs*=Math.min(1.3,want/w,mx/w*0.98);sp.style.fontSize=fs+'px'}}sp.style.top={mitte:'47%',unten:'72%',oben:'25%'}[st.pos];
 sp.style.transform='translateY(-50%) scaleY('+v[2]+')';if(st.look==='raster'){const B=2*Math.max(2,Math.round(fs/38));$('rgPixC').setAttribute('width',B);$('rgPixC').setAttribute('height',B);$('rgPixM').setAttribute('radius',B/2-1)}
 sp.style.filter=st.look==='vhs'?'blur(.5px)':st.look==='raster'?'url(#rgPix)':'none';sp.style.letterSpacing=st.look==='spaced'?'.2em':'0';
 const neo=st.look==='neon',core=neo?'color-mix(in srgb,'+col+' 22%,white)':col;
 sp.style.opacity=(st.anim==='flacker'&&capSrc&&c)?(flickOn(capNow-c.s,i)?1:0.06):1;
 sp.style.color=st.look==='outline'?'transparent':core;sp.style.webkitTextStroke=st.look==='outline'?Math.max(1,fs/22)+'px '+col:'0';
 sp.style.textShadow=neo?[.03,.1,.25,.6].map(r=>'0 0 '+(fs*r).toFixed(1)+'px '+col).join(','):st.look==='vhs'?(o=>'-'+o+'px 0 rgba(255,30,50,.75),'+o+'px 0 rgba(30,110,255,.75),'+[[1.6,.22],[3.2,.13],[5.5,.07]].map(q=>(o*q[0]).toFixed(1)+'px 0 color-mix(in srgb,'+col+' '+Math.round(q[1]*100)+'%,transparent)').join(','))(Math.max(1,pw*0.0065).toFixed(1)):st.look==='glow'?'0 0 '+fs*0.15+'px '+col+',0 0 '+fs*0.5+'px '+col:st.look==='outline'?'none':st.look==='raster'?'0 0 '+(fs*0.12).toFixed(1)+'px '+col:dark?'0 2px 4px rgba(255,255,255,.4)':'0 2px 4px rgba(0,0,0,.6)';
 if(st.contrast!=='aus'&&st.look!=='glow'&&!neo){const hc=dark?'255,255,255':'0,0,0',a=st.contrast==='stark'?.85:.55;sp.style.textShadow+=(sp.style.textShadow&&sp.style.textShadow!=='none'?',':'')+'0 0 '+(fs*.12).toFixed(1)+'px rgba('+hc+','+a+'),0 0 '+(fs*.3).toFixed(1)+'px rgba('+hc+','+(a*.6).toFixed(2)+')';if(st.look==='outline')sp.style.textShadow=sp.style.textShadow.replace(/^none,/,'')}
}
// v2.43 – Bericht 19.12.: „das Mitlaufen beim Text funktioniert einfach nicht … der Brick wird angezeigt, aber unten der Rahmen dazu nicht“.
// Ursache: prevShow3 kehrte bei schon geladenem Vorschaubild (seit v2.40 fast immer) VOR der Markierung zurück, und capFollow startete
// das weiche Scrollen in jedem Bild neu (WebKit kam so nie an). Jetzt: Markierung immer zuerst, Scrollen nur beim Zeilenwechsel.
let capNowI=-1,capFolI=-1;
function capMark(i){if(i===capNowI&&document.querySelector('#caps .cap.now'))return;capNowI=i;document.querySelectorAll('#caps .cap').forEach(r=>r.classList.toggle('now',+r.dataset.i===i))}
// Flackern wie burn_captions/flicker_offs: zweimal aus beim Einschalten, danach ab und zu ein Aussetzer
function flickOn(dt,i){if(dt<0)return true;if(dt<0.3)return !((dt>=0.067&&dt<0.133)||(dt>=0.2&&dt<0.27));if(dt<1)return true;
 const k=Math.floor((dt-1)/1.4),h=Math.abs(Math.sin((k+1)*12.9898+i*78.233)*43758.5453)%1,at=1+k*1.4+h*0.9;return h<0.35||!(dt>=at&&dt<at+0.05)}
// v2.26: Text-Profile (wie CAP_PROF). Die Vorschau kommt als Bild vom Server – derselbe Code wie beim Einbrennen,
// damit sie nie anders aussieht als das Video (vorher eine CSS-Nachbildung → Bericht 11.12.: „solche Textfehler darf es nicht geben“).
const NEW3={film:{font:'arimosub'},filmgelb:{font:'garamondi'},filmclean:{font:'manrope'},filmbox:{font:'arimosub'},filmmono:{font:'courier'},soft:{font:'arimo'},marker:{font:'marker'},copy:{font:'anton'},crt:{font:'shoulders'},plakat:{font:'archivoc'},sticker:{font:'bagel'},gotik:{font:'grenze'},mix:{font:'archivoc'},digital:{font:'doto'},fill:{font:'arimosub'},streu:{font:'archivon'}};
const CPV=new Map();let cpvKey='';
// v2.32 – kein Flackern in der Vorschau: alle Stufen-Bilder vorab dekodieren, gezeigt wird nur, was fertig ist (sonst bleibt das letzte stehen)
function capPre(x,cb){if(!x||!x.steps)return x;Promise.all(x.steps.map(s=>{const im=new Image();im.src=s.img;s.ok=false;s.el=im;
 const d=im.decode?im.decode():new Promise(r=>{im.onload=im.onerror=r});return d.then(()=>{s.ok=true},()=>{s.ok=true})})).then(()=>{if(cb)cb()});return x}
function capStep(r,d){let s=null;for(const x of r.steps){if(x.at<=d||!s){if(x.ok||!s)s=x}else break}return s&&s.ok?s:null}
function capPrevImg(){let im=$('capPrevI');if(!im){im=document.createElement('img');im.id='capPrevI';im.alt='';im.hidden=true;$('capPrev').appendChild(im)}return im}
function capWs(c){const n=c.t.replace(/\//g,' ').split(/\s+/).filter(Boolean).length;return c.w&&c.w.length===n?c.w.map(x=>+(+x.s).toFixed(2)):null}
// v2.30 – „während der Text läuft, sollen unten die Zeilen mitgehen“: aktuelle Zeile bleibt im Blick – nur die Zeilen-Liste rollt,
// die Seite springt nicht (vorher: Liste ohne eigene Höhe, focus() rollte die ganze Seite)
function capFollow(i,force){if(capSrc&&capFollowOff&&!force)return;if(!force&&i===capFolI)return;const box=$('caps'),r=box&&box.querySelector('.cap[data-i="'+i+'"]');if(!r)return;capFolI=i;if(box.scrollHeight<=box.clientHeight+4)return;
 const top=r.offsetTop,want=Math.max(0,Math.min(box.scrollHeight-box.clientHeight,top-box.clientHeight*0.4+r.offsetHeight/2)),out=top<box.scrollTop+8||top+r.offsetHeight>box.scrollTop+box.clientHeight-8;
 if(out||capSrc&&Math.abs(box.scrollTop-want)>r.offsetHeight)box.scrollTo({top:want,behavior:capSrc?'smooth':'auto'})}
function capPrevPaint(r,c,i,st){const im=capPrevImg();if(!r||!r.steps||!r.steps.length){im.hidden=true;return}
 const dt=capSrc?capNow-(c.s+(+$('capShift').value||0)):1e9,s=capStep(r,dt);if(!s)return;
 if(im.dataset.src!==s.img){im.src=s.img;im.dataset.src=s.img}im.dataset.key=cpvKey;im.hidden=false;
 im.style.left=(s.x*100)+'%';im.style.top=(s.y*100)+'%';im.style.width=(s.w*100)+'%';
 im.style.opacity=(st.anim==='flacker'&&capSrc)?(flickOn(capNow-c.s,i)?1:0.06):1}
function prevAr(){return TAB==='mini'?recArOut():TAB==='text'?vfAr():0.5625}
function prevBox(){const cp=$('capPrev'),m=TAB==='mini'||(TAB==='text'&&typeof VFMT!=='undefined'&&VFMT!=='reel'),ar=TAB==='mini'?recArOut():m?vfAr():0;cp.style.aspectRatio=m?String(ar):'';cp.style.width=m&&ar>=1?'100%':'';cp.style.height=m&&ar>=1?'auto':'';
 cp.style.background=TAB==='mini'&&RECF?'#000 url("/song/'+encodeURIComponent(RECF.id)+'.thumb.jpg") center/cover no-repeat':''}
function capBody(c,st,pairs){const pw=Math.round(($('capPrev').clientWidth||176)*2);if(st.pair)c=(pairs||pairGroups(st)).map.get(c)||c;
 const body={t:c.t,style:st,pw,dur:+Math.max(0.2,c.e-c.s).toFixed(2),ws:capWs(c),ar:prevAr()};if(c.r2!=null)body.r2=+(c.r2-c.s).toFixed(2);return [c,body]}
function cpvPut(key,x,cb){while(CPV.size>400)CPV.delete(CPV.keys().next().value);CPV.set(key,capPre(x,cb))}
// v2.40 – Bericht 17.12.: „Text hängt beim Abspielen, läuft nur hin und wieder mit“: jede Zeile holte ihr Bild erst, wenn sie dran war
// (0,2–1 s Rechnen + Laden) → die Vorschau kam zu spät oder gar nicht. Jetzt werden die Bilder ab der aktuellen Zeile vorab geholt (2 parallel).
let cpqGen=0,cpqT=0;
function capPrefetch(from){const st=capStyle();if(!NEW3[st.look]||!CAPS.length)return;const gen=++cpqGen,pairs=st.pair?pairGroups(st):null,q=[],seen=new Set();
 const i0=Math.max(0,Math.min(CAPS.length-1,from||0));for(let k=0;k<CAPS.length;k++){const c=CAPS[(i0+k)%CAPS.length];if(!c||!(c.e>c.s)||!c.t.trim())continue;const [,b]=capBody(c,st,pairs),key=JSON.stringify(b);if(!seen.has(key)&&!CPV.has(key)){seen.add(key);q.push([key,b])}}
 const next=()=>{if(gen!==cpqGen)return;const it=q.shift();if(!it)return;const [key,b]=it;if(CPV.has(key)){next();return}CPV.set(key,'…');
  api('/api/capprev',b).then(x=>{if(!x||x.error)CPV.delete(key);else cpvPut(key,x)}).catch(()=>CPV.delete(key)).finally(next)};next();next()}
function capPrefetchSoon(i){clearTimeout(cpqT);cpqT=setTimeout(()=>capPrefetch(i),500)}
function prevShow3(sp,c,i,st){sp.textContent='';prevBox();capFollow(i);capMark(i);
 const cb_=capBody(c,st);c=cb_[0];const body=cb_[1],key=JSON.stringify(body);if(cpvKey!==key&&!capSrc)capPrefetchSoon(i);cpvKey=key;
 const r=CPV.get(key);if(r&&r!=='…'){capPrevPaint(r,c,i,st);return}const im0=capPrevImg();if(im0.dataset.key!==key)im0.hidden=true;if(r==='…')return;
 CPV.set(key,'…');api('/api/capprev',body).then(x=>{if(!x||x.error){CPV.delete(key);return}cpvPut(key,x,()=>{if(cpvKey===key)capPrevPaint(x,c,i,st)})}).catch(()=>CPV.delete(key))}
const PRESETS3=[['Untertitel',{font:'arimosub',color:'auto',look:'film',upper:false,anim:'aus',pos:'untertitel'},'Living well.'],
 ['Kursiv gelb',{font:'garamondi',color:'auto',look:'filmgelb',upper:false,anim:'aus',pos:'untertitel'},'the light fades'],
 ['Clean',{font:'manrope',color:'auto',look:'filmclean',upper:false,anim:'aus',pos:'untertitel',pair:true},'His worry was / about tomorrow'],
 ['Kasten',{font:'arimosub',color:'auto',look:'filmbox',upper:false,anim:'aus',pos:'untertitel'},'auf dem Heimweg'],
 ['Schreibmaschine',{font:'courier',color:'auto',look:'filmmono',upper:false,anim:'aus',pos:'untertitel'},'die Muster'],['Vollschreiben',{font:'arimosub',color:'auto',look:'fill',upper:false,anim:'wort'},'und manchmal frag ich mich'],['Collage',{font:'archivon',color:'auto',look:'streu',upper:false,anim:'wort'},'sie sagt jaja'],['Blocksatz',{font:'arimo',color:'auto',look:'soft',upper:false,anim:'wort'},'i need it'],['Plakat',{font:'archivoc',color:'auto',look:'plakat',upper:true,anim:'wort'},'Lucky / Lucky'],['Mix',{font:'archivoc',color:'auto',look:'mix',upper:true,anim:'pop'},'Girls / cry'],['Digital',{font:'doto',color:'auto',look:'digital',upper:true,anim:'tippen'},'2:41 PM'],['Kopierer',{font:'anton',color:'auto',look:'copy',upper:true,anim:'aus'},'Star'],['Gotik',{font:'grenze',color:'auto',look:'gotik',upper:false,anim:'aus'},'Sticky'],['Marker',{font:'marker',color:'auto',look:'marker',upper:false,anim:'pop'},'Lila'],['Röhre',{font:'shoulders',color:'auto',look:'crt',upper:true,anim:'flacker'},'Superstar']];   // v2.38: Sticker raus (Nutzer: „wack“) – alte Videos rendern weiter
const PRESETS_OLD=[['Clean Weiß',{font:'inter',color:'weiss',look:'clean',upper:false,anim:'aus'}],['Clean gesperrt',{font:'inter',color:'weiss',look:'spaced',upper:true,anim:'aus'}],
 ['⚡ Flash',{font:'anton',color:'flash',look:'clean',upper:true,anim:'aus'}],['Neon-Röhre',{font:'bebas',color:'neon',look:'neon',upper:true,anim:'aus'}],
 ['⚡ Neon flackernd',{font:'bebas',color:'neon',look:'neon',upper:true,anim:'flacker'}],['Neon Flash',{font:'anton',color:'flash',look:'neon',upper:true,anim:'flacker'}],
 ['Editorial',{font:'serif',color:'creme',look:'clean',upper:false,anim:'aus'}],
 ['VHS bunt',{font:'anton',color:'bunt',look:'vhs',upper:true,anim:'aus'}],['Schreibmaschine',{font:'mono',color:'weiss',look:'spaced',upper:false,anim:'aus'}],['Kontur',{font:'archivo',color:'weiss',look:'outline',upper:true,anim:'aus'}],
 ['Raster',{font:'archivo',color:'weiss',look:'raster',upper:true,anim:'aus'}]];
const PRESETS=PRESETS3;
const capKey=()=>TAB==='mini'?'capstyle_mini':'capstyle';
// v2.33 Höhe: drei Regler (Text, Bild, Ergebnis) zeigen denselben Wert; Text/Bild ändern den Stil sofort, Ergebnis rendert neu
function capYUI(){const v=+$('capY').value;document.querySelectorAll('.capYr').forEach(r=>{if(r.id!=='capY')r.value=v});
 document.querySelectorAll('.capYV').forEach(b=>b.textContent=v===0?'±0':(v<0?'▲ ':'▼ ')+Math.abs(v).toFixed(1).replace('.0','')+' %')}
let capYT=0;
document.querySelectorAll('.capYr').forEach(r=>{
 r.addEventListener('input',()=>{$('capY').value=r.value;capYUI();clearTimeout(capYT);capYT=setTimeout(()=>{capSave();if(r.id==='recCapY'){if(!recProbe)recCapStill()}else if(r.id==='capY')prevShow(CAPS[tlSel]||CAPS[0])},60)});
 r.addEventListener('change',()=>{uPush({k:'set',el:'Text-Höhe',v:r.value,where:r.id});if(r.id==='resCapY')resCapY()});
 r.addEventListener('dblclick',()=>{r.value=0;r.dispatchEvent(new Event('input'));r.dispatchEvent(new Event('change'))})});
async function resCapY(){if(!last)return;$('txtMsg').textContent='Setzt den Text neu …';$('resCapY').disabled=true;
 const r=await api('/api/refinish',{file:last,capstyle:capStyle()});$('resCapY').disabled=false;
 if(r.error){$('txtMsg').textContent=r.error;return}$('txtMsg').textContent='✓ Höhe übernommen.';if(curInfo)curInfo.capstyle=capStyle();
 const v=$('stage').querySelector('video');if(v){const t=v.currentTime;v.src='/v/'+encodeURIComponent(last)+'?t='+Date.now();v.addEventListener('loadedmetadata',()=>{try{v.currentTime=t}catch(e){}},{once:true});v.play().catch(()=>{})}}
// Bild-Schritt: beim Ziehen der Höhe die erste Zeile im Rahmen zeigen (auch ohne Probe)
function recCapStill(){if(recProbe||!RECC)return;const st=capStyle(),c=recCapAt(recT)||capsEdl(CAPS).find(x=>x.e>x.s);if(!c){$('recCap').hidden=true;return}recCapPaint(c,c.e-0.01,st)}
function capSave(){try{localStorage.setItem(capKey(),JSON.stringify(capStyle()))}catch(e){}presetUI()}
// v2.27: Mini-Video hat einen eigenen Stil (Standard: Untertitel unten), Reel behält seinen
function capLoad(){let p=null;try{p=JSON.parse(localStorage.getItem(capKey())||'null')}catch(e){}if(!p&&TAB==='mini')p=Object.assign({size:1},PRESETS3.find(x=>x[1].look==='film')[1]);
 if(TAB!=='mini'&&(!p||/^film/.test(p.look)))p=Object.assign({size:1,pos:'mitte'},PRESETS3.find(x=>!/^film/.test(x[1].look))[1]);if(p)capApply(p);
 document.querySelectorAll('#presets button').forEach((b,i)=>b.hidden=/^film/.test(PRESETS[i][1].look)&&TAB!=='mini');const ps=$('presets').querySelector('.psep');if(ps)ps.hidden=TAB!=='mini';presetUI();prevBox()}
function presetUI(){const st=capStyle();document.querySelectorAll('#presets button').forEach((b,i)=>b.classList.toggle('on',PRESETS[i][1].look===st.look));
 document.querySelectorAll('#capColSeg button').forEach(b=>b.classList.toggle('on',b.dataset.v===st.color));
 $('capAccBox').hidden=st.look!=='mix';document.querySelectorAll('#capAccSeg button').forEach(b=>b.classList.toggle('on',b.dataset.v===st.acc));
 document.querySelectorAll('#capAnimSeg button').forEach(b=>b.classList.toggle('on',b.dataset.v===st.anim))}
function capApply(p){if(p.look&&!NEW3[p.look])return;if(p.look&&!/^film/.test(p.look)&&!p.pos&&$('capPos').value==='untertitel')p=Object.assign({},p,{pos:'mitte'});if(p.font&&FONTS[p.font])capFont=p.font;['color','look','pos','contrast','anim'].forEach(k=>{const el=$('cap'+k[0].toUpperCase()+k.slice(1));if(p[k]&&[...el.options].some(o=>o.value===p[k]))el.value=p[k]});
 if(p.acc)capAcc=p.acc;if(p.pair!=null)$('capPair').checked=!!p.pair;if(p.yoff!=null){$('capY').value=Math.round(p.yoff*1000)/10;capYUI()}if(p.custom)$('capCustom').value=p.custom;if(p.size)$('capSize').value=Math.round(p.size*100);if(p.upper!=null)$('capUpper').checked=!!p.upper;$('capCustom').hidden=$('capColor').value!=='eigen';$('capSizeV').textContent=$('capSize').value;fontsUI()}
PRESETS.forEach(([n,p,demo],i)=>{if(i&&/^film/.test(PRESETS[i-1][1].look)&&!/^film/.test(p.look)){const d=document.createElement('div');d.className='psep';d.textContent='Text-Stile';d.hidden=true;$('presets').appendChild(d)}const b=document.createElement('button');b.type='button';
 b.innerHTML='<span class="st3"><img alt=""></span><small></small>';b.querySelector('small').textContent=n;
 api('/api/capprev',{t:demo,style:Object.assign({},p,{size:/^film/.test(p.look)?2.3:p.look==='fill'?1.2:1,pos:'mitte',anim:'aus',contrast:'aus'},p.look==='streu'?{color:'eigen',custom:'#e0303a'}:{}),pw:220,dur:2}).then(r=>{const q=r&&r.steps;if(!q||!q[0])return;const im=b.querySelector('img'),pg=p.look==='fill'||p.look==='streu';im.src=q[pg?q.length-1:0].img;if(p.look==='fill')im.classList.add('fillT')}).catch(()=>{});
 b.onclick=()=>{capApply(Object.assign({pair:false,size:1},p,{color:$('capColor').value}));capSave();uPush({k:'set',el:'Text-Stil',v:n,where:'Schrift'});prevShow(CAPS[0])};$('presets').appendChild(b)});
document.querySelectorAll('#capAnimSeg button').forEach(b=>b.onclick=()=>{$('capAnim').value=b.dataset.v;capSave();uPush({k:'set',el:'Text-Anzeige',v:b.dataset.v,where:'Schrift'});prevShow(CAPS[0]);if(CAPS[0]&&b.dataset.v!=='aus'&&song&&!capSrc)playCaps(CAPS[0].s,CAPS[0].e)});
try{$('capMore').open=localStorage.getItem('capMore')==='1'}catch(e){}$('capMore').addEventListener('toggle',()=>{try{localStorage.setItem('capMore',$('capMore').open?'1':'0')}catch(e){}});
document.querySelectorAll('#capAccSeg button').forEach(b=>b.onclick=()=>{capAcc=b.dataset.v;capSave();uPush({k:'set',el:'Mix-Farbe',v:capAcc,where:'Schrift'});prevShow(CAPS[0])});
document.querySelectorAll('#capColSeg button').forEach(b=>b.onclick=()=>{$('capColor').value=b.dataset.v;capSave();uPush({k:'set',el:'Text-Farbe',v:b.dataset.v,where:'Schrift'});prevShow(CAPS[0])});
capApply(PRESETS[0][1]);capLoad();
['capColor','capLook','capAnim','capSize','capPos','capContrast','capUpper','capCustom','capShift','capPair'].forEach(id=>$(id).addEventListener('input',()=>{capSave();$('capCustom').hidden=$('capColor').value!=='eigen';$('capSizeV').textContent=$('capSize').value;
 const v=+$('capShift').value;$('capShiftV').textContent=(v>0?'+':v<0?'−':'')+Math.abs(v).toFixed(2)+' s';prevShow(CAPS[0])}));
let capSrc=null,capRaf=0;
function playCaps(a,b,rate){if(!song)return;capFollowOff=false;capFolI=-1;stopSong();try{capSrc&&capSrc.stop()}catch(e){}cancelAnimationFrame(capRaf);const A=ac();A.resume();capSrc=A.createBufferSource();capSrc.buffer=song.buf;capSrc.connect(A.destination);
 rate=rate||1;capSrc.playbackRate.value=rate;capPrefetch(Math.max(0,CAPS.findIndex(c=>c.e>(a||0))));const D=song.end-song.start,to=b!=null?Math.min(b,D):D;capSrc.start(0,song.start+(a||0));const t0=A.currentTime;const me=capSrc;$('capPlay').textContent='■ Stopp';
 capSrc.onended=()=>{if(capSrc===me){capSrc=null;$('capPlay').textContent='▶ Mit Text anhören';prevShow(null);tlDraw();if(HOLD)holdEnded()}};
 // v2.22: was du hörst, kommt um die Ausgabe-Verzögerung später (Bluetooth bis 0,3 s) – Text so lange zurückhalten
 const lat=Math.min(0.5,(A.outputLatency||0)+(A.baseLatency||0));
 const tick=()=>{if(capSrc!==me)return;const t=(a||0)+Math.max(0,A.currentTime-t0-lat)*rate,sh=+$('capShift').value;capNow=t;
  if(t>=to){try{me.stop()}catch(e){}return}
  prevShow(HOLD?(HOLD.down?CAPS[HOLD.k]:null):(CAPS.find(c=>t>=c.s+sh&&t<c.e+sh)||null));draw(song.start+t);tlDraw(t);capRaf=requestAnimationFrame(tick)};tick()}
let capNow=0;
// ---- Zeitleiste (v1.8): Einblendungen als Blöcke über der Wellenform, direkt verschieb- und dehnbar
let VOICE=[],TLW=null,tlDrag=null,tlSel=-1;
function tlPeaks(W){if(!song||!song.buf)return null;const key=song.start+'|'+song.end+'|'+W;if(TLW&&TLW.key===key)return TLW;
 const d=song.buf.getChannelData(0),sr=song.buf.sampleRate,a=Math.floor(song.start*sr),b=Math.floor(song.end*sr),step=Math.max(1,Math.floor((b-a)/W)),pk=new Float32Array(W);let mx=0.001;
 for(let x=0;x<W;x++){let m=0;const s0=a+x*step;for(let i=s0;i<s0+step&&i<d.length;i+=3){const v=Math.abs(d[i]);if(v>m)m=v}pk[x]=m;if(m>mx)mx=m}
 for(let x=0;x<W;x++)pk[x]/=mx;TLW={key,pk};return TLW}
function tlDraw(t){const cv=$('tlc');if(!cv||!cv.offsetParent||!song)return;const dpr=devicePixelRatio||1,W=cv.clientWidth,H=cv.clientHeight;
 if(cv.width!==Math.round(W*dpr)||cv.height!==Math.round(H*dpr)){cv.width=Math.round(W*dpr);cv.height=Math.round(H*dpr)}
 const g=cv.getContext('2d');g.setTransform(dpr,0,0,dpr,0,0);g.clearRect(0,0,W,H);const D=song.end-song.start;if(D<=0)return;const X=s=>s/D*W,sh=+$('capShift').value;
 const P=tlPeaks(Math.max(1,Math.round(W)));if(P){g.fillStyle='rgba(154,161,189,.30)';for(let x=0;x<P.pk.length;x++){const h=Math.max(1,P.pk[x]*44);g.fillRect(x,26-h/2,1,h)}}
 g.fillStyle='rgba(63,211,106,.55)';VOICE.forEach(([a,b])=>g.fillRect(X(a),54,Math.max(1,X(b)-X(a)),4));
 g.fillStyle='rgba(255,255,255,.35)';g.font='11px -apple-system,sans-serif';for(let s=0;s<=D;s+=D>40?10:D>15?5:2){g.fillRect(X(s),0,1,5);if(s>0)g.fillText(s+'s',X(s)+3,11)}
 CAPS.forEach((c,i)=>{const x0=X(c.s+sh),x1=X(c.e+sh),y=66,h=H-y-8,on=i===tlSel||(t!=null&&t>=c.s+sh&&t<c.e+sh);
  g.fillStyle=on?'rgba(255,214,10,.9)':'rgba(139,123,255,.30)';g.beginPath();g.roundRect?g.roundRect(x0,y,Math.max(2,x1-x0),h,5):g.rect(x0,y,Math.max(2,x1-x0),h);g.fill();
  g.fillStyle=capColor(i);g.fillRect(x0,y,2,h);
  if(x1-x0>18){g.save();g.beginPath();g.rect(x0+5,y,x1-x0-8,h);g.clip();g.fillStyle=on?'#14121f':'#f3f4fa';g.font='600 12px -apple-system,sans-serif';g.fillText(c.t.replace(/\s*\/\s*/g,' '),x0+6,y+h/2+4);g.restore()}});
 for(let i=0;i+1<CAPS.length;i++){const a=CAPS[i],b=CAPS[i+1];if(b.s-a.e>TL_JOIN||i===tlSel||i+1===tlSel)continue;const xb=X((a.e+b.s)/2+sh),y=66,h=H-y-8;
  g.fillStyle='rgba(255,255,255,.85)';g.beginPath();g.roundRect?g.roundRect(xb-3,y+h*0.22,6,h*0.56,3):g.rect(xb-3,y+h*0.22,6,h*0.56);g.fill()}   // v2.38: breiter Griff = beide
 if(t!=null){g.fillStyle='#ffd60a';g.fillRect(X(t),0,2,H)}}
// v2.32 – „ich nehme aus Versehen immer das Falsche, die dahinter“: an einer gemeinsamen Grenze gewann immer die linke Kante des
// NÄCHSTEN Blocks. Jetzt zählt zuerst, in welchem Block du tippst (Ränder = innere 25 %, max. 8 px); nur neben allen Blöcken die nächste Kante.
// v2.38 – „ich klicke oft den falschen an – wenn sie direkt aneinander sind, sollen immer beide schieben, außer ich wähle vorher einen
// extra aus; und den Strich in der Mitte breiter“: gemeinsame Grenze (Lücke ≤ 0,08 s) = EIN Griff (m:'b'), ±10 px. Ist einer der beiden
// Blöcke schon ausgewählt (tlSel), gilt nur noch sein eigener Rand. Ränder innen 6–14 px statt 3–8 px.
const TL_JOIN=0.08;
function tlHit(x,y){const cv=$('tlc'),W=cv.clientWidth,D=song.end-song.start,sh=+$('capShift').value;if(y!=null&&y<60)return null;   // obere Hälfte = Welle
 for(let i=0;i+1<CAPS.length;i++){const a=CAPS[i],b=CAPS[i+1];if(b.s-a.e>TL_JOIN)continue;const xb=((a.e+b.s)/2+sh)/D*W;
  if(Math.abs(x-xb)<=10&&tlSel!==i&&tlSel!==i+1)return{i,j:i+1,m:'b'}}
 if(tlSel>=0&&CAPS[tlSel]){const c=CAPS[tlSel],x0=(c.s+sh)/D*W,x1=(c.e+sh)/D*W;   // ausgewählter Block: seine Kanten haben Vorrang
  if(Math.abs(x-x0)<=10)return{i:tlSel,m:'l'};if(Math.abs(x-x1)<=10)return{i:tlSel,m:'r'}}
 let near=null,nd=10;
 for(let i=0;i<CAPS.length;i++){const c=CAPS[i],x0=(c.s+sh)/D*W,x1=(c.e+sh)/D*W,ed=Math.min(14,Math.max(6,(x1-x0)*0.3));
  if(x>=x0&&x<=x1)return{i,m:x-x0<=ed?'l':x1-x<=ed?'r':'m'};
  if(Math.abs(x-x0)<nd){nd=Math.abs(x-x0);near={i,m:'l'}}if(Math.abs(x-x1)<nd){nd=Math.abs(x-x1);near={i,m:'r'}}}
 return near}
// v2.22 – „das Schieben wäre geiler, wenn die Dinger aufeinander reagieren: was man zieht, schiebt das andere weg, das wird
// in die Richtung kleiner“. Nachbarn werden erst kleiner (bis TL_MIN), dann mitgeschoben – immer vom Stand beim Anfassen aus
// gerechnet, d. h. zieht man zurück, gehen die Nachbarn wieder in ihre alte Form.
const TL_MIN=0.25,TL_GAP=0.02;
// v2.32 – Wortzeiten gingen beim Ziehen verloren (danach „Wort für Wort“/„Tippen“ nur geschätzt → versetzt). Jetzt wandern sie mit:
// verschieben = alle Wörter mit, Anfang/Ende ziehen = Wörter im Verhältnis gestreckt/gestaucht (immer vom Stand beim Anfassen)
function tlWords(d,j){const q=CAPS[j],w0=d.sw&&d.sw[j],S=d.snap[j];if(!w0){return}const os=S[0],oe=S[1],ns=q.s,ne=q.e,k=(ne-ns)/Math.max(0.01,oe-os),f=x=>+(ns+(x-os)*k).toFixed(3);
 q.w=w0.map(x=>Object.assign({},x,{s:f(+x.s),e:f(+(x.e!=null?x.e:x.s))}))}
// v2.38: gemeinsame Grenze ziehen – der eine wird länger, der andere kürzer, die Lücke dazwischen bleibt
function tlJoin(d,dt){const S=d.snap,a=CAPS[d.i],b=CAPS[d.j],g=Math.max(0,S[d.j][0]-S[d.i][1]);
 let nb=(S[d.i][1]+S[d.j][0])/2+dt;nb=Math.max(S[d.i][0]+0.15+g/2,Math.min(S[d.j][1]-0.15-g/2,nb));
 a.e=+(nb-g/2).toFixed(2);b.s=+(nb+g/2).toFixed(2);tlWords(d,d.i);tlWords(d,d.j)}
function tlPush(d,dt,D){const i=d.i,S=d.snap,n=CAPS.length,c=CAPS[i],len=S[i][1]-S[i][0],r=x=>+x.toFixed(2);
 const roomL=i*(TL_MIN+TL_GAP),roomR=(n-1-i)*(TL_MIN+TL_GAP);let ns=S[i][0],ne=S[i][1];
 if(d.m==='l')ns=Math.min(Math.max(roomL,S[i][0]+dt),ne-0.15);
 else if(d.m==='r')ne=Math.max(Math.min(D-roomR,S[i][1]+dt),ns+0.15);
 else{ns=Math.min(Math.max(roomL,S[i][0]+dt),D-roomR-len);ne=ns+len}
 c.s=r(ns);c.e=r(ne);tlWords(d,i);
 let b=ne+TL_GAP;for(let j=i+1;j<n;j++){const q=CAPS[j],s0=Math.max(S[j][0],b),e0=Math.max(S[j][1],s0+TL_MIN);   // rechts: kleiner, dann schieben
  q.s=r(s0);q.e=r(e0);tlWords(d,j);b=e0+TL_GAP}
 b=ns-TL_GAP;for(let j=i-1;j>=0;j--){const q=CAPS[j],e0=Math.min(S[j][1],b),s0=Math.min(S[j][0],e0-TL_MIN);        // links genauso
  q.e=r(e0);q.s=r(s0);tlWords(d,j);b=s0-TL_GAP}}
(()=>{const cv=$('tlc');if(!cv)return;const tx=e=>e.clientX-cv.getBoundingClientRect().left,ty=e=>e.clientY-cv.getBoundingClientRect().top;
 cv.addEventListener('pointerdown',e=>{if(!song||HOLD)return;const x=tx(e),h=tlHit(x,ty(e)),W=cv.clientWidth,D=song.end-song.start;
  if(!h){tlSel=-1;playCaps(Math.max(0,x/W*D));return}const c=CAPS[h.i];tlSel=h.m==='b'?-1:h.i;prevShow(c);tlDrag={i:h.i,j:h.j,m:h.m,x0:x,s:c.s,e:c.e,moved:false,snap:CAPS.map(q=>[q.s,q.e]),sw:CAPS.map(q=>q.w?q.w.map(x=>Object.assign({},x)):null)};cv.setPointerCapture(e.pointerId);tlDraw(capSrc?capNow:null)});
 cv.addEventListener('pointermove',e=>{const x=tx(e);if(!tlDrag){const h=song&&tlHit(x,ty(e));cv.style.cursor=h?(h.m==='m'?'grab':'ew-resize'):'pointer';return}
  const W=cv.clientWidth,D=song.end-song.start,dt=(x-tlDrag.x0)/W*D;
  if(Math.abs(x-tlDrag.x0)>2)tlDrag.moved=true;if(tlDrag.m==='b')tlJoin(tlDrag,dt);else tlPush(tlDrag,dt,D);tlDraw(capSrc?capNow:null)});
 const up=e=>{if(!tlDrag)return;const d=tlDrag,c=CAPS[d.i];tlDrag=null;
  if(!d.moved&&e&&e.type==='pointerup'){const D=song.end-song.start;playCaps(Math.max(0,Math.min(D-0.05,tx(e)/cv.clientWidth*D)));return}   // nur geklickt → ab da abspielen
  if(d.moved){uPush({k:'set',el:'Zeitleiste '+({l:'Anfang',r:'Ende',m:'verschoben',b:'Grenze'})[d.m],v:c.t+' '+d.s+'–'+d.e+' → '+c.s+'–'+c.e,where:'Text erkennen'});capsUI();memSoon(true)}};
 cv.addEventListener('pointerup',up);cv.addEventListener('pointercancel',up);
 cv.addEventListener('dblclick',()=>{if(tlSel>=0&&CAPS[tlSel])playCaps(CAPS[tlSel].s,CAPS[tlSel].e)});
 window.addEventListener('resize',()=>tlDraw())})();
// v2.34 – „Live einsprechen hab ich nie genutzt, nie richtig gecheckt“ (Log: 2× geöffnet, 0× gestartet) → entfernt
let HOLD=null;function holdEnded(){}
$('capPlay').onclick=()=>{if(capSrc){try{capSrc.stop()}catch(e){}return}playCaps(0)};
$('capAdd').onclick=()=>{uSync('text');UNDO.text.lab='Neue Zeile';const l=CAPS[CAPS.length-1],s=l?+(l.e+0.05).toFixed(2):0;CAPS.push({t:'',s,e:+(s+1).toFixed(2)});capsUI();memSoon(true);const ins=$('caps').querySelectorAll('input[type=text]');ins[ins.length-1].focus()};
$('wpc').onchange=()=>{try{localStorage.setItem('wpc',$('wpc').value)}catch(e){}const src=WORDS.length?WORDS:CAPS.some(c=>c.w)?CAPS.flatMap(c=>c.w||[]):null;if(!src)return;
 if(CAPS_EDITED&&!confirm('Zeilen neu aufteilen? (⌘Z holt deine Zeilen zurück)'))return;uSync('text');UNDO.text.lab='Neu aufgeteilt';CAPS=group(src,wpcN());capsUI();memSoon(false)};
try{const w=localStorage.getItem('wpc');if(w&&[...$('wpc').options].some(o=>o.value===w))$('wpc').value=w}catch(e){}
$('txGo').onclick=async()=>{if(!song){$('txMsg').textContent='Erst oben einen Song laden und den Ausschnitt wählen.';return}
 if(regKey()!==capsFor)await memLoad();
 const full=MEM&&MEM.frac>=0.9;if(full&&!confirm('Schon fertig. Neu erkennen und deine Zeilen ersetzen?'))return;
 if(!full&&CAPS_EDITED&&!(MEM&&MEM.frac>0)&&!confirm('Neu erkennen? Die jetzigen Zeilen werden ersetzt.'))return;
 $('txGo').disabled=true;$('txMsg').textContent='Starte …';const key=regKey();
 const r=await api('/api/transcribe',{song:{id:song.id,start:song.start,end:song.end},lang:$('lang').value,quality:$('quality').value,lyrics:$('lyrics').value});
 if(r.error){$('txMsg').textContent=r.error;$('txGo').disabled=false;return}
 const tp=async()=>{const st=await api('/api/status?id='+r.id);$('txMsg').textContent=(st.log||[]).slice(-1)[0]||'…';
  if(st.state==='running'){setTimeout(tp,800);return}$('txGo').disabled=false;
  if(st.state==='error'){$('txMsg').innerHTML='<span class="err"></span>';$('txMsg').firstChild.textContent=st.error;return}
  if(regKey()!==key){$('txMsg').textContent='Ausschnitt wurde inzwischen geändert – bitte nochmal erkennen.';return}
  uSync('text');WORDS=st.result.words||[];VOICE=st.result.voice||[];const fresh=group(WORDS,wpcN());const cov=(!full&&MEM&&MEM.covered)||[];
  const inCov=c=>cov.some(([a,b])=>(c.s+c.e)/2>=a&&(c.s+c.e)/2<=b);let kept=0;
  if(cov.length){const old=CAPS.filter(inCov);kept=old.length;CAPS=old.concat(fresh.filter(c=>!inCov(c))).sort((a,b)=>a.s-b.s)}else{CAPS=fresh;CAPS_EDITED=false}
  capsFor=key;capsUI();UNDO.text.lab='Text erkannt';memSoon(false);$('txGo').textContent='🎤 Text aus dem Ausschnitt erkennen';
  $('txMsg').textContent=WORDS.length?WORDS.length+' Wörter erkannt'+(kept?' · '+kept+' Zeilen aus dem Gedächtnis behalten':'')+'.':'Kein Gesang erkannt.';
  ev('transcribed',{words:WORDS.length,lines:CAPS.length,kept})};tp()};
let regSeen='',regAt=0;
setInterval(()=>{if((TAB!=='text'&&TAB!=='mini')||STEP!=='text'||!song)return;const k=regKey();if(k!==regSeen){regSeen=k;regAt=Date.now();return}
 if(k!==capsFor&&Date.now()-regAt>1200)memLoad()},500);
$('lyrics').addEventListener('change',()=>memSoon(false));
$('recap').onclick=async()=>{if(!last)return;memSave(true);const c=capsOut();$('recap').disabled=true;$('recap').textContent='Setzt Text … (ein paar Sekunden)';
 const r=await api('/api/refinish',{file:last,captions:c,capstyle:capStyle()});$('recap').disabled=false;$('recap').textContent='✏️ Text-Änderungen übernehmen';
 if(r.error){$('log').textContent=r.error;return}ev('recaption',{file:last,lines:c.length,style:capStyle()});const v=$('stage').querySelector('video');if(v){v.src='/v/'+encodeURIComponent(last)+'?t='+Date.now();v.play().catch(()=>{})}};
capsUI();
try{setTab(localStorage.getItem('tab')==='text'?'text':'squash')}catch(e){setTab('squash')}goStep('format');
init();
</script></body></html>"""


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def send_jpeg(self, b):
        self.send_response(200)
        self.send_header("Content-Type", "image/jpeg")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Cache-Control", "max-age=3600")
        self.end_headers()
        self.wfile.write(b)

    def send_json(self, obj, code=200):
        b = json.dumps(obj, ensure_ascii=False).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def guard(self, token):
        """Nur Anfragen von dieser Seite selbst: Host muss localhost sein (gegen DNS-Rebinding),
        Befehle brauchen das geheime Token aus der Seite (gegen fremde Webseiten im selben Browser)."""
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0].strip("[]").lower()
        if host not in ("localhost", "127.0.0.1", "::1"):
            self.send_error(403)
            return False
        if token and self.headers.get("X-RG-Token") != TOKEN:
            self.send_json({"error": "Sicherheitsprüfung fehlgeschlagen – bitte die Seite neu laden (⌘R)."}, 403)
            return False
        return True

    def body(self):
        n = int(self.headers.get("Content-Length") or 0)
        try:
            return json.loads(self.rfile.read(n).decode("utf-8") or "{}")
        except Exception:
            return {}

    def do_GET(self):
        u = urllib.parse.urlparse(self.path)
        if not self.guard(u.path in ("/api/config", "/api/insights", "/api/lyrics", "/api/stats")):
            return
        if u.path == "/":
            b = PAGE.replace("__TOKEN__", TOKEN).replace("__VERSION__", VERSION).replace("__FORMATS__", json.dumps(FORMATS, ensure_ascii=False)).replace(
                "__FONTS__", json.dumps({k: [v[0], "", v[2], v[3], v[4]] for k, v in FONTS.items()})).replace(
                "__FUNCWORDS__", json.dumps(sorted(FUNC_WORDS))).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b)))
            self.end_headers()
            self.wfile.write(b)
        elif u.path == "/api/config":
            self.send_json(load_json(CFG, {}))
        elif u.path == "/api/status":
            j = JOBS.get(urllib.parse.parse_qs(u.query).get("id", [""])[0])
            if not j:
                return self.send_json({"state": "error", "error": "Unbekannter Auftrag", "log": [], "progress": 0})
            self.send_json({"state": j.state, "progress": round(j.progress, 1), "log": j.log[-40:],
                            "file": j.file, "files": j.files, "error": j.error, "result": j.result})
        elif u.path == "/api/beats":
            q = urllib.parse.parse_qs(u.query)
            self.send_json(beat_status((q.get("id") or [""])[0], bool(q.get("retry"))))
        elif u.path == "/api/stats":
            if not FP_BACKFILL["started"]:
                FP_BACKFILL["started"] = True
                threading.Thread(target=fp_backfill, daemon=True).start()
            self.send_json(stats_view())
        elif u.path.startswith("/stat/thumb/"):
            f = os.path.join(stat_dir("thumbs"), os.path.basename(urllib.parse.unquote(u.path[12:])))
            self.send_jpeg(open(f, "rb").read()) if f.endswith(".jpg") and os.path.isfile(f) else self.send_error(404)
        elif u.path.startswith("/shot/"):
            sid = re.sub(r"[^0-9a-f]", "", os.path.basename(u.path[6:]).split(".")[0])[:16]
            sh = load_json(os.path.join(stat_dir("shots"), sid + ".json"), None) if sid else None
            if not sh or not os.path.isfile(sh.get("path") or ""):
                return self.send_error(404)
            try:
                b = shot_crop(sh["path"], urllib.parse.parse_qs(u.query).get("b", [""])[0])
            except Exception:
                return self.send_error(404)
            self.send_jpeg(b)
        elif u.path == "/api/insights":
            try:
                self.send_json(build_insights())
            except Exception as e:
                logline("AUSWERTUNG FEHLER: %r" % e)
                self.send_json({"md": "Auswertung fehlgeschlagen: %s" % e, "conclusions": []})
        elif u.path == "/api/lyrics":
            q = urllib.parse.parse_qs(u.query)
            sid = os.path.basename((q.get("id") or [""])[0])
            try:
                a, e = float((q.get("start") or [0])[0]), float((q.get("end") or [0])[0])
            except ValueError:
                a, e = 0.0, 0.0
            r = lyrics_region(sid, a, e) if sid and e > a else {"lines": [], "covered": [], "frac": 0, "text": ""}
            r["learn"] = lyrics_bonds()
            self.send_json(r)
        elif u.path == "/api/related":
            q = (urllib.parse.parse_qs(u.query).get("q") or [""])[0].strip()[:60]
            self.send_json(related_terms(q, [], 6) if len(q) >= 3 else [])
        elif u.path == "/api/songs":
            out = []
            want_mini = "1" in urllib.parse.parse_qs(u.query).get("mini", [])
            for f in os.listdir(SONGS):
                if want_mini and f.endswith(".json") and not f.endswith(".beats.json") and os.path.isfile(os.path.join(SONGS, f[:-5])):
                    meta = load_json(os.path.join(SONGS, f), {})     # v2.29: Aufnahmen haben keine Vorschau-Welle mehr
                    if meta.get("mini"):
                        out.append((os.path.getmtime(os.path.join(SONGS, f[:-5])), {"id": f[:-5], "name": meta.get("name") or f[:-5],
                                                                                    "prep": meta.get("prep") or ""}))
                    continue
                if not f.endswith(".preview.wav"):
                    continue
                sid = f[:-len(".preview.wav")]
                if not os.path.isfile(os.path.join(SONGS, sid)):
                    continue
                meta = load_json(os.path.join(SONGS, sid + ".json"), {})
                if bool(meta.get("mini")) != ("1" in urllib.parse.parse_qs(u.query).get("mini", [])):
                    continue                             # v2.27: Aufnahmen (Mini-Video) und Songs getrennt
                name = meta.get("name") or re.sub(r"^\d{8}-\d{6}_", "", sid)
                out.append((os.path.getmtime(os.path.join(SONGS, f)), {"id": sid, "name": name,
                            "preview": "/song/" + urllib.parse.quote(f)}))
            seen, res = set(), []
            for _, d in sorted(out, key=lambda x: -x[0]):
                if d["name"] not in seen:
                    seen.add(d["name"])
                    res.append(d)
            self.send_json(res)
        elif u.path == "/api/recstrip":                  # v2.30: Filmstreifen der Aufnahme (zum Stelle-Wählen)
            sid = os.path.basename(urllib.parse.parse_qs(u.query).get("id", [""])[0])
            rec = os.path.join(SONGS, sid)
            pr = media_probe(rec) if os.path.isfile(rec) else None
            if not pr:
                return self.send_json({"error": "Video nicht gefunden."})
            dur = pr[2]
            n, cols = int(max(12, min(240, round(dur * 2)))), 12   # v2.47: dichter (bis 2 Bilder/s), als Kachelbogen
            out = rec + ".strip2.jpg"
            if not os.path.isfile(out):
                try:
                    run_ff(["-i", rec, "-vf", "fps=%.5f,scale=-2:96,tile=%dx%d" % (n / max(0.5, dur), cols, -(-n // cols)), "-frames:v", "1", "-q:v", "5", out])
                except Exception as e:
                    logline("Filmstreifen: %s" % str(e)[-200:])
            self.send_json({"img": "/song/" + urllib.parse.quote(sid + ".strip2.jpg") if os.path.isfile(out) else "", "n": n, "cols": cols, "dur": dur})
        elif u.path == "/api/own":
            d = own_inbox()
            self.send_json({"clips": [own_clip(e) for e in own_list()], "busy": sorted(OWN_BUSY),
                            "folder": d.replace(os.path.expanduser("~"), "~", 1)})
        elif u.path.startswith("/own/"):
            path = os.path.join(OWN, os.path.basename(urllib.parse.unquote(u.path[5:])))
            if not os.path.isfile(path):
                return self.send_error(404)
            self.serve_file(path)
        elif u.path == "/api/videos":
            # v2.19: auch gesendete (iCloud) – mit „sent“, neueste zuerst
            here = [(os.path.getmtime(os.path.join(OUT, f)), f, False) for f in os.listdir(OUT) if f.endswith(".mp4")]
            names, sent = {f for _, f, _ in here}, []
            for t, f in sent_videos():                   # gestaucht/nochmal gesendet: nur das neueste je Video
                if f not in names and rec_name(f) not in names:
                    names |= {f, rec_name(f)}
                    sent.append((t, f, True))
            self.send_json([{"f": f, "sent": s_} for _, f, s_ in sorted(here + sent, reverse=True)[:24]])
        elif u.path.startswith("/song/"):
            path = os.path.join(SONGS, os.path.basename(urllib.parse.unquote(u.path[6:])))
            if path.endswith(".thumb.jpg") and not os.path.isfile(path) and os.path.isfile(path[:-10]):
                try:                                     # Standbild für ältere Aufnahmen nachholen
                    pr_ = media_probe(path[:-10])
                    run_ff(["-ss", "%.2f" % ((pr_[2] if pr_ else 2) * 0.4), "-i", path[:-10], "-frames:v", "1", "-vf", "scale=720:-2",
                            "-q:v", "4", path])
                except Exception:
                    pass
            if not os.path.isfile(path):
                self.send_error(404)
                return
            self.serve_file(path)
        elif u.path == "/api/ping":
            global LAST_PING
            LAST_PING = time.time()
            self.send_json({"ok": True, "version": VERSION, "update": UPDATE["version"] if UPDATE["state"] == "ready" else ""})
        elif u.path == "/api/update":
            self.send_json(dict(UPDATE, current=VERSION, auto=RUN_AS_APP))
        elif u.path == "/api/storage":
            self.send_json(storage_info())
        elif u.path == "/api/appinfo":
            app = installed_app()
            self.send_json({"version": VERSION, "installed": bool(app), "path": app or "", "running_as_app": RUN_AS_APP,
                            "app_version": file_version(os.path.join(APP_DIR, "reelgen.py")) if app else "", "changelog": CHANGELOG})
        elif u.path == "/api/lookprev":
            f = os.path.basename(urllib.parse.parse_qs(u.query).get("file", [""])[0])
            try:
                r = look_previews(f if os.path.isfile(recipe_path(f)) else rec_name(f))
            except Exception as e:
                logline("Look-Vorschau Fehler: %r" % e)
                r = None
            if not r:                                    # v2.27: Mini-Video – kein Rezept, aber Text-Stil lässt sich wechseln
                m = load_json(base_paths(f)[1], {})
                r = {"looks": [], "caps": bool(clean_caps(m.get("captions"))), "capstyle": m.get("capstyle") or {},
                     "mini": m.get("mini")}
            self.send_json(r)
        elif u.path.startswith("/lp/"):
            f = os.path.join(TMP, os.path.basename(u.path[4:]))
            if f.endswith(".mp4") and os.path.basename(f).startswith("lp_") and os.path.isfile(f):
                self.serve_file(f)
            elif f.endswith(".jpg") and os.path.isfile(f):
                b = open(f, "rb").read()
                self.send_response(200)
                self.send_header("Content-Type", "image/jpeg")
                self.send_header("Content-Length", str(len(b)))
                self.end_headers()
                self.wfile.write(b)
            else:
                self.send_error(404)
        elif u.path == "/api/finish_info":
            f = os.path.basename(urllib.parse.parse_qs(u.query).get("file", [""])[0])
            m = load_json(base_paths(os.path.join(OUT, f))[1], {})
            self.send_json({"lofi": m.get("lofi") or "aus", "lines": len(m.get("captions") or [])})
        elif u.path.startswith("/font/"):
            key = os.path.basename(u.path[6:])
            try:
                self.serve_file(font_path(key if key in FONTS else "anton"))
            except Exception:
                self.send_error(404)
        elif u.path.startswith("/v/"):
            path = video_path(urllib.parse.unquote(u.path[3:]))
            if not path:
                self.send_error(404)
                return
            self.serve_file(path)
        else:
            self.send_error(404)

    def serve_file(self, path):
        size = os.path.getsize(path)
        rng = self.headers.get("Range")
        start, end = 0, size - 1
        m = re.match(r"bytes=(\d*)-(\d*)", rng or "")
        if m:
            if m.group(1):
                start = int(m.group(1))
                if m.group(2):
                    end = min(int(m.group(2)), size - 1)
            elif m.group(2):
                start = max(0, size - int(m.group(2)))
            self.send_response(206)
            self.send_header("Content-Range", "bytes %d-%d/%d" % (start, end, size))
        else:
            self.send_response(200)
        self.send_header("Content-Type", "audio/wav" if path.endswith(".wav") else "font/ttf" if path.endswith((".ttf", ".otf")) else "video/mp4")
        self.send_header("Accept-Ranges", "bytes")
        self.send_header("Content-Length", str(end - start + 1))
        self.end_headers()
        try:
            with open(path, "rb") as f:
                f.seek(start)
                left = end - start + 1
                while left > 0:
                    chunk = f.read(min(1 << 16, left))
                    if not chunk:
                        break
                    self.wfile.write(chunk)
                    left -= len(chunk)
        except (BrokenPipeError, ConnectionResetError):
            pass

    def do_POST(self):
        u = urllib.parse.urlparse(self.path)
        if not self.guard(True):
            return
        if u.path == "/api/shot":
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 40 * 1024 * 1024:
                return self.send_json({"error": "Bild zu groß oder leer."})
            raw = os.path.basename(urllib.parse.unquote(self.headers.get("X-Filename") or "screenshot.png"))
            ext = os.path.splitext(raw)[1].lower()
            if ext not in SHOT_IMG:
                return self.send_json({"error": "%s ist kein Bild (PNG/JPG/HEIC)." % raw})
            tmp = os.path.join(stat_dir("tmp"), "up_%s%s" % (uuid.uuid4().hex[:8], ext))
            with open(tmp, "wb") as f:
                left = n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            try:
                mt = float(self.headers.get("X-Mtime") or 0) / 1000.0 or None
                with _SHOT_LOCK:
                    res = shot_ingest(tmp, mt, raw)
            except UserError as e:
                return self.send_json({"error": str(e)})
            except Exception as e:
                logline("SCREENSHOT FEHLER %s: %r" % (raw, e))
                return self.send_json({"error": "Konnte %s nicht lesen: %s" % (raw, e)})
            finally:
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            return self.send_json({"id": res["id"], "plat": res.get("plat"), "kind": res.get("kind"), "n": len(res.get("items") or []),
                                   "error": res.get("error")})
        if u.path == "/api/shots/inbox":
            try:
                with _SHOT_LOCK:
                    ids = inbox_scan()
            except UserError as e:
                return self.send_json({"error": str(e)})
            return self.send_json({"ids": ids})
        if u.path == "/api/shots/review":
            b = self.body()
            ids = [re.sub(r"[^0-9a-f]", "", str(x))[:16] for x in (b.get("ids") or [])][:200]
            try:
                return self.send_json({"items": shot_review(ids)})
            except Exception as e:
                logline("SCREENSHOT-ZUORDNUNG FEHLER: %r" % e)
                return self.send_json({"error": "Zuordnen ging nicht: %s" % e})
        if u.path == "/api/shots/save":
            b = self.body()
            n_ = 0
            for it in b.get("items") or []:
                name = os.path.basename(str(it.get("file") or ""))
                if not name.endswith(".mp4") or it.get("plat") not in SHOT_PLATS:
                    continue
                m = {}
                for k, v_ in (it.get("m") or {}).items():
                    if k in STAT_NAMES and isinstance(v_, (int, float)) and math.isfinite(v_):
                        m[k] = v_
                ret = it.get("ret") if isinstance(it.get("ret"), list) else None
                snap_save(name, {"plat": it["plat"], "t": float(it.get("t") or time.time()), "m": m, "ret": ret,
                                 "shots": [str(x)[:16] for x in it.get("shots") or []]})
                n_ += 1
            sc = stats_apply()
            logline("STATISTIK: %d Einträge aus Screenshots gespeichert%s" % (n_, (" · Leistung " + ", ".join("%s %+.1f" % kv for kv in sc.items())) if sc else ""))
            return self.send_json(dict(stats_view(), saved=n_))
        if u.path == "/api/own":                        # v2.20: eigenes Video hochladen
            n = int(self.headers.get("Content-Length") or 0)
            if n <= 0 or n > 6 * 1024 ** 3:
                return self.send_json({"error": "Datei zu groß oder leer."})
            raw = os.path.basename(urllib.parse.unquote(self.headers.get("X-Filename") or "clip.mp4"))
            d = own_inbox()                              # v2.21: Original landet im Ordner Reel-Clips (versteckt, bis fertig)
            tmp = os.path.join(d, ".upload_%s%s" % (uuid.uuid4().hex[:8], os.path.splitext(raw)[1].lower()[:6] or ".mp4"))
            with open(tmp, "wb") as f:
                left = n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            if os.path.getsize(tmp) < n:
                os.remove(tmp)
                return self.send_json({"error": "Upload abgebrochen – probier es nochmal."})
            digest = file_sha1(tmp)
            old = next((x for x in own_list() if x.get("sha1") == digest), None)
            if old:
                os.remove(tmp)
                return self.send_json({"clip": own_clip(old), "dup": True})
            nm = own_unique(d, raw)
            OWN_BUSY.add(nm)
            try:
                os.replace(tmp, os.path.join(d, nm))
                e, dup = own_import(os.path.join(d, nm), raw, src_file=nm)
            except UserError as e_:
                os.remove(os.path.join(d, nm))
                return self.send_json({"error": str(e_)})
            except Exception as e_:
                logline("EIGENER CLIP FEHLER %s: %s" % (raw, str(e_)[-300:]))
                try:
                    os.remove(os.path.join(d, nm))
                except OSError:
                    pass
                return self.send_json({"error": "„%s“ ließ sich nicht vorbereiten." % raw})
            finally:
                OWN_BUSY.discard(nm)
            record_event({"type": "own_add", "id": e["id"], "dur": e["dur"], "term": e["term"], "dup": dup})
            return self.send_json({"clip": own_clip(e), "dup": dup})
        if u.path == "/api/song":
            n = int(self.headers.get("Content-Length") or 0)
            mini = self.headers.get("X-Mini") == "1"
            if n <= 0 or n > (40 * 1024 ** 3 if mini else 600 * 1024 ** 2):   # v2.28: Aufnahmen (ProRes 4K) bis 40 GB
                logline("UPLOAD abgelehnt: %s, %.0f MB" % (urllib.parse.unquote(self.headers.get("X-Filename") or "?"), n / 1e6))
                return self.send_json({"error": "Datei zu groß oder leer (%.1f GB)." % (n / 1e9)})
            raw = urllib.parse.unquote(self.headers.get("X-Filename") or "song.mp3")
            ext = os.path.splitext(raw)[1].lower()[:6] or ".mp3"
            sid = "%s_%s%s" % (time.strftime("%Y%m%d-%H%M%S"), slug(os.path.splitext(raw)[0]), ext)
            with open(os.path.join(SONGS, sid), "wb") as f:
                left = n
                while left > 0:
                    chunk = self.rfile.read(min(1 << 20, left))
                    if not chunk:
                        break
                    f.write(chunk)
                    left -= len(chunk)
            src = os.path.join(SONGS, sid)
            if os.path.getsize(src) < n:
                logline("SONG FEHLER: Upload abgebrochen (%s)" % raw)
                return self.send_json({"error": "Upload abgebrochen – probier es nochmal."})
            # Gleiche Datei schon mal hochgeladen? Dann den alten Song nehmen (Takt, Text bleiben erhalten)
            digest = file_sha1(src)
            for m in sorted(os.listdir(SONGS), reverse=True):
                if not m.endswith(".json") or m.endswith(".beats.json"):
                    continue
                old_sid, meta = m[:-5], load_json(os.path.join(SONGS, m), {})
                op = os.path.join(SONGS, old_sid)
                if old_sid == sid or not os.path.isfile(op) or bool(meta.get("mini")) != mini \
                        or not (os.path.isfile(op + ".preview.wav") or meta.get("mini")):
                    continue
                if not meta.get("sha1") and os.path.getsize(op) == os.path.getsize(src):
                    meta["sha1"] = file_sha1(op)          # ältere Uploads ohne Prüfsumme nachtragen
                    save_json(os.path.join(SONGS, m), meta)
                if meta.get("sha1") == digest:
                    os.remove(src)
                    logline("SONG geladen: %s (schon bekannt – nehme die gespeicherte Analyse)" % raw)
                    return self.send_json({"id": old_sid, "name": raw, "preview": "/song/" + urllib.parse.quote(old_sid + ".preview.wav")})
            prep = ""
            if mini:                                     # v2.28: ProRes/HDR/4K → Arbeitskopie (H.264, SDR, 1440 px kurze Seite)
                nsid = os.path.splitext(sid)[0] + ".mp4"
                try:
                    out, prep = rec_prepare(src, os.path.join(SONGS, nsid + ".tmp.mp4"))
                    if out != src:
                        os.replace(out, os.path.join(SONGS, nsid))
                        if nsid != sid:
                            os.remove(src)
                        sid, src = nsid, os.path.join(SONGS, nsid)
                except Exception as e:
                    logline("AUFNAHME FEHLER %s: %s" % (raw, str(e)[-400:]))
                    for f_ in (src, os.path.join(SONGS, nsid + ".tmp.mp4")):
                        try:
                            os.remove(f_)
                        except OSError:
                            pass
                    return self.send_json({"error": str(e) if isinstance(e, UserError) else
                                           "„%s“ ließ sich nicht umwandeln. Schick mir den Bericht." % raw})
            # Vorschau-Kopie, die jeder Browser lesen kann (das Original bleibt für den Ton im Video)
            proxy = sid + ".preview.wav"
            if mini:                                     # v2.29: Aufnahme = nur Bild (Ton nur zum Synchronisieren) → Standbild statt Welle
                pr_ = media_probe(src)
                try:
                    run_ff(["-ss", "%.2f" % ((pr_[2] if pr_ else 2) * 0.4), "-i", src, "-frames:v", "1", "-vf", "scale=720:-2", "-q:v", "4",
                            os.path.join(SONGS, sid + ".thumb.jpg")])
                except Exception as e:
                    logline("AUFNAHME Standbild: %s" % str(e)[-200:])
                save_json(src + ".json", {"name": raw, "sha1": digest, "mini": True, "prep": prep})
                logline("AUFNAHME geladen: %s%s" % (raw, " · " + prep if prep else ""))
                return self.send_json({"id": sid, "name": raw, "prep": prep})
            try:
                run_ff(["-i", src, "-vn", "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le",
                        os.path.join(SONGS, proxy)])
            except Exception as e:
                logline("SONG FEHLER: ffmpeg kann %s nicht lesen: %s" % (raw, str(e)[-300:]))
                try:
                    os.remove(src)
                except OSError:
                    pass
                return self.send_json({"error": "In dem Video finde ich keinen Ton." if mini else
                                       "Diese Datei kann ich nicht als Audio lesen. Ist es wirklich eine Audiodatei?"})
            save_json(src + ".json", {"name": raw, "sha1": digest, "mini": mini, "prep": prep})
            logline("%s geladen: %s%s" % ("AUFNAHME" if mini else "SONG", raw, " · " + prep if prep else ""))
            return self.send_json({"id": sid, "name": raw, "preview": "/song/" + urllib.parse.quote(proxy), "prep": prep})
        b = self.body()
        if u.path == "/api/fxprev":                       # v2.41: Effekt-Vorschau (ein Bild an der Stelle, mit deinem Zuschnitt)
            sid = os.path.basename(str(b.get("rec") or ""))
            rec = os.path.join(SONGS, sid)
            mode = b.get("mode")
            pr = media_probe(rec) if os.path.isfile(rec) else None
            if not pr or mode not in FX_MODES:
                return self.send_json({"error": "Video nicht gefunden."})
            sw, sh, dur, _, rot = pr
            if rot in (90, 270):
                sw, sh = sh, sw
            try:
                t = max(0.0, min(dur - 0.05, float(b.get("t") or 0)))
                c_ = b.get("crop") or {}
                x_, y_, w_, h_ = [max(0.0, min(1.0, float(c_.get(k, d)))) for k, d in (("x", 0), ("y", 0), ("w", 1), ("h", 1))]
            except (TypeError, ValueError, AttributeError):
                return self.send_json({"error": "Falsche Angaben."})
            cw, ch = max(16, int(min(w_, 1 - x_) * sw)) // 2 * 2, max(16, int(min(h_, 1 - y_) * sh)) // 2 * 2
            k_ = min(1.0, 720.0 / max(cw, ch))
            ow, oh = max(16, int(cw * k_)) // 2 * 2, max(16, int(ch * k_)) // 2 * 2
            np_ = lazy_import("numpy", ["numpy"])

            try:
                rot_ = max(-45.0, min(45.0, float(c_.get("r") or 0)))
            except (TypeError, ValueError):
                rot_ = 0.0

            back = min(t, 6 * FX_EGAP / 30.0) if mode == "echo" else 0.0      # Nachzieher braucht die Bilder davor
            r_ = subprocess.run([FFMPEG, "-v", "error", "-ss", "%.3f" % (t - back), "-i", rec, "-frames:v", str(1 + int(back * 30 / FX_EGAP + 0.01)), "-vf",
                                 ("fps=%.4f," % (30.0 / FX_EGAP) if back else "") + "%s,scale=%d:%d" % (crop_chain(cw, ch, int(x_ * sw), int(y_ * sh), rot_), ow, oh),
                                 "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True, timeout=60)
            fsz_ = ow * oh * 3
            frs = [np_.frombuffer(r_.stdout[q:q + fsz_], np_.uint8).reshape(oh, ow, 3) for q in range(0, len(r_.stdout) - fsz_ + 1, fsz_)]
            if not frs:
                return self.send_json({"error": "Kein Bild an der Stelle."})
            try:
                jpg = fx_preview(frs, mode, b.get("col"))
            except UserError as e:
                return self.send_json({"error": str(e)})
            except Exception as e:  # noqa
                logline("Effekt-Vorschau: %r" % e)
                return self.send_json({"error": "Effekt-Vorschau ging nicht: %s" % e})
            return self.send_json({"img": "data:image/jpeg;base64," + base64.b64encode(jpg).decode()})
        if u.path == "/api/recaudio":                   # v2.38: Ton der eigenen Aufnahme als Song (Bildschirmaufnahme + Facecam)
            sid = os.path.basename(str(b.get("id") or ""))
            src = os.path.join(SONGS, sid)
            if not sid or not os.path.isfile(src):
                return self.send_json({"error": "Video nicht gefunden."})
            prev = src + ".preview.wav"
            if not os.path.isfile(prev):
                try:
                    run_ff(["-i", src, "-vn", "-ac", "1", "-ar", "22050", "-c:a", "pcm_s16le", prev])
                except Exception as e:
                    logline("TON AUS VIDEO fehlgeschlagen %s: %s" % (sid, str(e)[-200:]))
                    return self.send_json({"error": "In dem Video finde ich keinen Ton."})
            meta = load_json(src + ".json", {})
            logline("TON AUS VIDEO: %s" % (meta.get("name") or sid))
            return self.send_json({"id": sid, "name": meta.get("name") or sid, "preview": "/song/" + urllib.parse.quote(sid + ".preview.wav")})
        if u.path == "/api/squash":
            name = os.path.basename(str(b.get("file") or ""))
            src = video_path(name)          # v2.19: geht auch mit einem schon gesendeten Video
            if not src:
                return self.send_json({"error": "Video nicht gefunden."})
            h = max(120, min(1080, int(float(b.get("h") or 408)))) // 2 * 2
            w = max(240, min(1920, int(float(b.get("w") or 1920)))) // 2 * 2
            out = re.sub(r"(_squash[\dx]+)?\.mp4$", "", name) + ("_squash%d.mp4" % h if w == 1920 else "_squash%dx%d.mp4" % (w, h))
            dest = OUT
            try:
                run_ff(["-i", src, "-vf", "scale=%d:%d,setsar=1" % (w, h), "-c:v", "libx264", "-preset", "veryfast",
                        "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "copy", "-movflags", "+faststart",
                        os.path.join(dest, out)])
                copy_sources(src, out)
            except Exception as e:
                logline("SQUASH FEHLER: %s" % str(e)[-300:])
                return self.send_json({"error": "Stauchen hat nicht geklappt."})
            record_event({"type": "squash", "video": name, "h": h, "w": w})
            logline("SQUASH: %s → %d×%d" % (name, w, h))
            return self.send_json({"file": out})
        if u.path == "/api/export":
            name = os.path.basename(str(b.get("file") or ""))
            src = os.path.join(OUT, name)
            if not name.endswith(".mp4") or not os.path.isfile(src):
                if video_path(name):
                    return self.send_json({"error": "Liegt schon in deiner Cloud."})
                return self.send_json({"error": "Video nicht gefunden."})
            dest = export_dir()
            if dest == OUT:
                return self.send_json({"error": "Ordner „clip transfer“ nicht erreichbar."})
            sname, k = name, 2       # v2.19: nochmal gesendet → das alte in der Cloud bleibt, das neue heißt …_v2.mp4
            while os.path.exists(os.path.join(dest, sname)):
                sname, k = name[:-4] + "_v%d.mp4" % k, k + 1
            copy_sources(src, sname)
            shutil.move(src, os.path.join(dest, sname))
            name = sname

            def _fp(n=name, p_=os.path.join(dest, name)):   # v2.11: Fingerabdruck für die Statistik (im Hintergrund)
                try:
                    fp_make(n, p_, force=True)
                except Exception as e:
                    logline("Fingerabdruck %s: %r" % (n, e))
            threading.Thread(target=_fp, daemon=True).start()
            rec = load_json(recipe_path(rec_name(name)), {})
            drop_base(src, keep_meta=True)
            remember_look(rec.get("look"), (rec.get("o") or {}).get("mode"))
            record_event({"type": "export", "video": name})
            logline("GESENDET: %s → %s (vom Mac entfernt)" % (name, dest))
            return self.send_json({"file": name, "dir": os.path.basename(dest)})
        if u.path == "/api/own_term":
            cid, t = str(b.get("id") or ""), re.sub(r"\s+", " ", str(b.get("term") or "")).strip()[:60]
            with OWN_LOCK:
                lst = own_list()
                for x in lst:
                    if x["id"] == cid and t:
                        x["term"], x["guess"] = t, False
                own_save(lst)
            e = next((x for x in lst if x["id"] == cid), None)
            return self.send_json({"clip": own_clip(e)} if e else {"error": "Clip nicht gefunden."})
        if u.path == "/api/own_del":
            return self.send_json({"ok": own_remove(str(b.get("id") or ""))})
        if u.path == "/api/own_rescan":                  # v2.43: „Knopf, um die Clips selber zu reloaden“
            OWN_SKIP.clear()                             # fehlgeschlagene nochmal versuchen
            OWN_WAKE.set()
            d = own_inbox()
            try:
                waiting = sorted(f for f in os.listdir(d) if not f.startswith(".")
                                 and f.lower().endswith((".crdownload", ".download", ".part")))
            except OSError:
                waiting = []
            for _ in range(15):                          # kurz warten, bis der Abgleich die neuen Dateien gesehen hat
                time.sleep(0.1)
                if not OWN_WAKE.is_set():
                    break
            time.sleep(0.2)
            logline("EIGENE CLIPS: neu laden (%d bisher%s)" % (len(own_list()), ", lädt noch: %s" % ", ".join(waiting[:3]) if waiting else ""))
            return self.send_json({"clips": [own_clip(e) for e in own_list()], "busy": sorted(OWN_BUSY), "loading": waiting,
                                   "folder": d.replace(os.path.expanduser("~"), "~", 1)})
        if u.path == "/api/own_del_all":                 # v2.28: „alle auf einmal löschen“
            ids = [e["id"] for e in own_list()]
            n = sum(1 for i in ids if own_remove(i))
            logline("EIGENE CLIPS: alle %d in den Papierkorb" % n)
            return self.send_json({"ok": True, "n": n})
        if u.path == "/api/config":
            c = load_json(CFG, {})
            for k in ("pixabay", "pexels"):
                if k in b:
                    c[k] = str(b[k]).strip()
            save_json(CFG, c)
            self.send_json({"ok": True})
        elif u.path == "/api/cancel":                     # v2.42: Bauen abbrechen (Zurück während es läuft)
            j = JOBS.get(str(b.get("id") or ""))
            if j and j.state == "running":
                j.cancel = True
                logline("ABGEBROCHEN: Job %s" % j.id)
            self.send_json({"ok": True})
        elif u.path == "/api/generate":
            job_wait()
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft schon ein Video. Kurz warten."})
            c = load_json(CFG, {})
            c["last"] = {k: v for k, v in b.items() if k not in ("captions", "selected", "lyrics")}
            save_json(CFG, c)
            j = Job(b)
            JOBS[j.id] = j
            record_event({"type": "generate", "opts": c["last"], "n_selected": len(b.get("selected") or []),
                          "selected": [{"id": x.get("id"), "src": src_key(x), "term": x.get("term"), "dur": x.get("dur")}
                                       for x in (b.get("selected") or []) if isinstance(x, dict)][:30],
                          "captions": len(b.get("captions") or [])})
            print("\nNeues Video: %s" % b.get("terms", "").replace("\n", " "))
            threading.Thread(target=run_job, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/search":
            j = Job(b)
            try:
                cfg = load_json(CFG, {})
                W, H = FORMATS.get(b.get("format"), FORMATS["wide"])[:2]
                terms = [t.strip() for t in re.split(r"[,\n;]+", b.get("terms", "")) if t.strip()][:12]
                if not terms:
                    raise UserError("Bitte mindestens einen Suchbegriff eingeben.")
                pools = search_all(j, terms, b, cfg, W, H)
                if clip_ready():                         # v2.4: die ersten Treffer VOR dem Anzeigen prüfen (~2–4 s)
                    try:
                        clip_score_thumbs([c for cs in pools.values() for c in sorted(cs, key=lambda x: x.get("rk", 99))[:32]], limit=32 * len(pools))
                    except Exception as e:
                        logline("CLIP Vorschau: %r" % e)
                out = {t: slim_clips(cs) for t, cs in pools.items()}
                ideas = {t: related_terms(t, cs) for t, cs in pools.items()}
                logline("SUCHE: %s → %s" % (", ".join(terms), ", ".join("%s: %d%s" % (t, len(v), "+" if j.more.get(t) else "")
                                                                       for t, v in out.items())))
                self.send_json({"pools": out, "more": j.more, "log": j.log, "ideas": ideas})
                if clip_ready():
                    threading.Thread(target=clip_score_thumbs, args=([c for cs in pools.values() for c in cs],), daemon=True).start()
            except UserError as e:
                self.send_json({"error": str(e)})
            except Exception as e:
                logline("Suche-Fehler: %r" % e)
                self.send_json({"error": "Fehler bei der Suche: %s" % e})
        elif u.path == "/api/more":
            # nächste Seite Treffer zu einem Begriff (Clip-Auswahl blättert über das Ende hinaus)
            j = Job(b)
            try:
                cfg = load_json(CFG, {})
                W, H = FORMATS.get(b.get("format"), FORMATS["wide"])[:2]
                t = str(b.get("term") or "").strip()[:100]
                page = max(2, min(20, int(b.get("page") or 2)))
                cs, more = search_term(j, t, b, cfg, W, H, page)
                if clip_ready():
                    try:
                        clip_score_thumbs(sorted(cs, key=lambda x: x.get("rk", 99))[:24], limit=24)
                    except Exception as e:
                        logline("CLIP Vorschau: %r" % e)
                out = slim_clips(cs)
                logline("SUCHE weiter: „%s“ Seite %d → %d Clips%s" % (t, page, len(out), " (es gibt noch mehr)" if more else ""))
                self.send_json({"clips": out, "more": more})
                if clip_ready():
                    threading.Thread(target=clip_score_thumbs, args=(cs,), daemon=True).start()
            except UserError as e:
                self.send_json({"error": str(e)})
            except Exception as e:
                logline("Suche-Fehler: %r" % e)
                self.send_json({"error": "Fehler bei der Suche: %s" % e})
        elif u.path == "/api/install":
            try:
                path = install_app()
                logline("APP INSTALLIERT: %s (v%s)" % (path, VERSION))
                self.send_json({"path": path})
            except Exception as e:
                logline("APP-INSTALLATION FEHLER: %r" % e)
                self.send_json({"error": "Installation hat nicht geklappt: %s" % e})
        elif u.path == "/api/update_check":
            self.send_json(dict(fetch_update(), current=VERSION, auto=RUN_AS_APP))
        elif u.path == "/api/restart":
            if UPDATE["state"] != "ready":
                return self.send_json({"error": "Es liegt kein Update bereit."})
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade noch etwas – danach neu starten."})
            self.send_json({"ok": True})
            threading.Timer(0.5, restart_now).start()
        elif u.path == "/api/cleanup":
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade etwas – danach nochmal."})
            r = cleanup_files()
            self.send_json(dict(r, **storage_info()))
        elif u.path == "/api/quit":
            logline("BEENDET über den Knopf")
            self.send_json({"ok": True})
            threading.Timer(0.4, lambda: os._exit(0)).start()
        elif u.path == "/api/relook":
            job_wait()
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            name = os.path.basename(str(b.get("file") or ""))
            if not os.path.isfile(recipe_path(name)):    # v2.19: gesendete gestauchte Fassung → Rezept des Originals
                name = rec_name(name)
            j = Job({"_relook": name, "look": b.get("look"), "cut": b.get("cut"), "remix": bool(b.get("remix")),
                     "restore": str(b.get("restore") or "")[:16]})
            JOBS[j.id] = j
            old = load_json(recipe_path(name), {}) if name.endswith(".mp4") else {}
            if b.get("look"):
                remember_look(b.get("look"), (old.get("o") or {}).get("mode"))
            record_event({"type": "relook", "video": name, "look": b.get("look"), "cut": b.get("cut"), "remix": bool(b.get("remix")),
                          "restore": b.get("restore") or None,
                          "from_look": old.get("look"), "from_cut": old.get("cut")})
            threading.Thread(target=run_job, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/lyrics":
            song = b.get("song") or {}
            sid = os.path.basename(str(song.get("id") or ""))
            if not os.path.isfile(os.path.join(SONGS, sid)):
                return self.send_json({"error": "Song nicht gefunden."})
            try:
                key, n, tot = lyrics_store(sid, song.get("start") or 0, song.get("end") or 0, b.get("lines") or [],
                                           b.get("pasted"), bool(b.get("edited")))
            except (TypeError, ValueError) as e:
                return self.send_json({"error": "Konnte Text nicht speichern: %s" % e})
            if b.get("log"):
                logline("TEXT GESPEICHERT (%s, %.1f–%.1f s, %d Zeilen, %s): %s" % (
                    key, float(song.get("start") or 0), float(song.get("end") or 0), n,
                    "von dir bearbeitet" if b.get("edited") else "unbearbeitet",
                    " | ".join(str(l.get("t")) for l in (b.get("lines") or []))[:900]))
            self.send_json({"ok": True, "key": key, "lines": n, "total": tot})
        elif u.path == "/api/minisync":                  # v2.30: passt die Song-Stelle lippensynchron irgendwo ins Video?
            rec = os.path.join(SONGS, os.path.basename(str(b.get("rec") or "")))
            sg = b.get("song") or {}
            sp = os.path.join(SONGS, os.path.basename(str(sg.get("id") or "")))
            if not (os.path.isfile(rec) and os.path.isfile(sp)):
                return self.send_json({"error": "Video oder Song fehlt."})
            s0, s1 = float(sg.get("start") or 0), float(sg.get("end") or 0)
            runs = mini_runs(rec, sp)
            hit = next(((s0 - off) for a, b, off in runs if a - 0.1 <= s0 - off and s1 - off <= b + 0.1), None)
            self.send_json({"at": round(hit, 3) if hit is not None else None, "runs": runs})
        elif u.path == "/api/mini":                      # v2.27: Mini-Musikvideo aus deiner Aufnahme
            job_wait()
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            j = Job(b)
            JOBS[j.id] = j
            threading.Thread(target=run_mini, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/capprev":                   # v2.26: Text-Vorschau aus demselben Code wie das Video
            try:
                ws = [float(x) for x in (b.get("ws") or [])][:40] or None
                self.send_json(cap_preview(str(b.get("t") or "")[:240], b.get("style") or {}, float(b.get("pw") or 352),
                                           max(0.2, min(30.0, float(b.get("dur") or 2.0))), ws, float(b.get("ar") or 0.5625),
                                           float(b["r2"]) if b.get("r2") is not None else None))
            except Exception as e:
                logline("Text-Vorschau: %r" % e)
                self.send_json({"error": "Vorschau ging nicht: %s" % e})
        elif u.path == "/api/septest":                   # v2.25: bringt die Stimm-Trennung bei dir was?
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            j = Job({"_septest": True})
            JOBS[j.id] = j
            logline("=== STIMM-TEST ===")
            threading.Thread(target=run_sep_test, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path == "/api/sep":
            c = load_json(CFG, {})
            if b.get("mode") in ("auto", "an", "aus"):
                c["sep"] = b["mode"]
                save_json(CFG, c)
            self.send_json({"mode": c.get("sep") or "auto", "test": c.get("sep_test"), "active": sep_wanted(), "tune": TUNE,
                            "fail": (c.get("tune_fail") or {}).get("why") if (c.get("tune_fail") or {}).get("until", 0) > time.time() else None})
        elif u.path == "/api/transcribe":
            if any(j.state == "running" for j in JOBS.values()):
                return self.send_json({"error": "Es läuft gerade schon etwas. Kurz warten."})
            j = Job(b)
            JOBS[j.id] = j
            logline("=== TEXT ERKENNEN === %s" % json.dumps({k: b.get(k) for k in ("song", "lang", "quality")}, ensure_ascii=False)
                    + (" | mit Songtext (%d Zeichen)" % len(b.get("lyrics") or "") if b.get("lyrics") else ""))
            threading.Thread(target=run_transcribe, args=(j,), daemon=True).start()
            self.send_json({"id": j.id})
        elif u.path in ("/api/refinish", "/api/recaption"):
            name = os.path.basename(str(b.get("file") or ""))
            path = os.path.join(OUT, name)
            if not os.path.isfile(path):
                if video_path(name):
                    return self.send_json({"error": "Schon gesendet – wähl erst einen Look oder 🎲 Neu mischen, dann geht auch der Text wieder."})
                return self.send_json({"error": "Video nicht gefunden."})
            try:
                r = finish_video(path, b.get("captions"), b.get("capstyle"), b.get("lofi"))
            except UserError as e:
                return self.send_json({"error": str(e)})
            except Exception as e:
                logline("SCHLIFF FEHLER: %s" % str(e)[-400:])
                return self.send_json({"error": "Konnte das nicht anwenden."})
            logline("NACHBEARBEITET: %s → %s" % (name, json.dumps({"text": r["lines"], "lofi": r["lofi"], "stil": b.get("capstyle")}, ensure_ascii=False)))
            return self.send_json({"file": name, "lines": r["lines"], "lofi": r["lofi"]})
        elif u.path == "/api/event":
            record_event(b)
            self.send_json({"ok": True})
        elif u.path == "/api/stats":
            name = os.path.basename(str(b.get("file") or ""))
            if not name.endswith(".mp4"):
                return self.send_json({"error": "Welches Video?"})
            with _SLOCK:
                st = stats_load()
                v = st["videos"].setdefault(name, {})
                for k in STAT_KEYS:
                    if k in b:
                        n_ = parse_count(b[k])
                        if n_ is not None:
                            v[k] = n_
                if b.get("platform") in ("instagram", "tiktok", "youtube"):
                    v["platform"] = b["platform"]
                v["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
                save_json(STATS, st)
            sc = stats_apply()
            logline("ZAHLEN: %s → %s (Leistung %+.1f)" % (name, json.dumps({k: v.get(k) for k in STAT_KEYS + ("platform",)}, ensure_ascii=False),
                                                          sc.get(name, 0.0)))
            self.send_json(stats_view())
        elif u.path == "/api/report":
            try:
                path = write_claude_report()
            except Exception as e:
                logline("BERICHT FEHLER: %r" % e)
                return self.send_json({"error": "Bericht ging nicht: %s" % e})
            if sys.platform == "darwin":
                subprocess.run(["open", "-R", path])
            self.send_json({"path": path})
        elif u.path == "/api/reveal":
            path = os.path.join(OUT, os.path.basename(b.get("file") or ""))
            if b.get("own") and sys.platform == "darwin":            # v2.21: Ordner Reel-Clips im Finder
                subprocess.run(["open", own_inbox()])
            elif not b.get("file") and sys.platform == "darwin":       # v2.18: „Ordner zeigen“ in den Einstellungen
                subprocess.run(["open", HOME])
            elif os.path.isfile(path) and sys.platform == "darwin":
                subprocess.run(["open", "-R", path])
            elif os.path.isfile(path):
                subprocess.run(["explorer", "/select,", path] if os.name == "nt" else ["xdg-open", OUT])
            self.send_json({"ok": True})
        else:
            self.send_error(404)


APP_DIR = os.path.join(HOME, "app")
APP_NAME = "Reelation.app"
OLD_APP_NAMES = ("Reel-Generator.app",)        # v2.22: umbenannt – die alte App wird beim Update umbenannt (Dock-Eintrag bleibt)
RUN_AS_APP = "--app" in sys.argv
TOKEN = ""
LAST_PING = time.time()
ICON_PNG = "iVBORw0KGgoAAAANSUhEUgAAAgAAAAIACAYAAAD0eNT6AAApz0lEQVR42u3du69ky3Uf4FojhQqUCKAA0YEBAqQsMfNDJOVLOrDje+mHpNT/lwMHkvwQ5dQybFniQ35kpGwIZmCAFEACTBwo5SwHpx9Ve9d+dfc5p7v39wGDmTtz5tx7e3fX+u1VtatKAQAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAACA+xVegn359c/9XnoVgCn/+6e/ry4IACjwAAKCAMDd+Tuf+13FHnh3/+unf6CWCAAo+IBAIBAIACj4gEAgEAgAKPqAMOBVEABQ9AFhAAFA4QcQBBAAFH0AYQABQOEHEAQQABR+AEEAAUDhBxAEEAAUfgBBAAFA4QcQBBAAFH4AQUAA8BJcWvh/R+EHuJsg8Ifq2UYfvASKP4BxWQcAbzAA3QABAIUfQBAopgAUfwCM3wKANw8AxvFiCsAbBoBiSkAHQPEHwPguAHhzAGCcL6YAvCEAKKYEdAAUfwCM/wKAiw+AOiAAuOgAqAfFGoDL/cbn/oXiD0DjL3/6b0IHQPEHQH3QAXBhAdAN0AFQ/AFQNwQAFxEA9UMAcPEAUEcEABcNAPVEAAAABABpDQB1RQBwkQBQXwQAxR8AdUYAUPwBUG8EAMUfAHWn7HUr4N/43D9X/AEo77Nl8L8NHQAAQABw9w9AefqpgMetQx+86ACwv3r0wYsNAPurS9YAAECxBkDKAoAd1KcPXlwA2F+d+uBFBYD91StrAACgWAMgTQHADuqWDgAA7NDd72H8m5/7Z+7+AXhIP/jpvwsdAMUfgJ255zpmCgAAikWAUhMA7KCe6QAAgA6AtAQAe6hrOgAAoAMgJQHAHuqbDgAAFBsBvW86+lV3/wA8tx/85D42B9IBAIBiDYC7fwDYQb3TAQCAYg3AO6Whf+ruH4Cyr7UA/z50AACAfQUAd/8AlF2uBXjf+qcDAAA6AACAAFC0/wHgGevgL3r54fa+98Pf9yLc2Fe+8HteBChP8Bigu38UfYQBKO/2SKAOACj6D/26CwNQLAIExd91AMr9TgFo/6PgUEwNQHnPaQAdAFD8XR8opgAAxcV1gmIK4Oa+/Kvf1P7n4Xz3h3/gRXgwX/3C73oReDjf/8kfhQ4AKP64biAAgCKC6wcCAADwKAHA/D/uHnEd4T7qpA4AKBquJ+gAAAB74CwAKB5Fc/cOxT4Axfw/Co7C77pAefb9AHQAwB3/Q722OgJQrAEAAAQAKO/ZZnb3f/9dFt0DEAAAoHgKoLz2AsDPshRrAHnmu9Lf8SK88ev93R/+4YV/21hEeYANgT7L7//kW6EDAAAIAACAAAAACAAAgAAAAAgAAIAAAAACQHm1PQAAgHuqnzoAAKADAAAIAABAcRbABcJrzA54n7tWIAAUB2+wR97nrhUUUwAAgAAAAAgAAIAAAAAIAACAAAAACAAAgAAAAAgAAIAAAAAIAABAcRYAeJ+7VqADAAAIAACAAAAACAAAgAAAAAgAAIAAAAAIAACAAAAACAAAgAAAAAgAAEB5jMOAwsEb7ID3uWsFOgAAgAAAAAgAAIAAAAAIAACAAAAACAAAgAAAAAgAAIAAAAAIAACAAAAAxWFAr8vBG+yB97lrBToAAIAAAAAIAABAef41AOFFZge8z10r0AEAAHQAKFZCez1xrYrWCAIABjXg8ccQgUEA4GmLvEjhtXKt3Ntf9koKBwIA7z5UKUxAvnl4SIFAAOC1P6YKPPCeo1IIBAIAr1v0U0fD/xs7ulbx8K9mrP5bwoAAYAB65SFKgQIh5e1CyPp7fmHgaQNAKDwXFf1Q5MtjLbLy2rtWexqz4pWihTCgA7Cjwp/3cofgCSDwFN9V/7K46G8vhwGDjQDwRJ/GN13q91prb9xEeT1cq328PvG6oWA5DAgCAsDuCn++zoc1jYqqimtFKSXjDQJCXhQGBAEBYIeFf2PRj8OPnPsWBjvgmvEmlqcR8rZhQBAQAB7+g3SzB/ym3u/5epMK0XytELH8enqNXKtyhwse4wbP8+f2cLBYo2+xCiCFAAHg/or/1YX/BgW/16XL2/cigCcJOzkIDus6/XmDQJBXBAEhQAB4qLv+lYU/1xX8tYVeQQeuCQ65KhjMBIK4TRAIUwICwOPd9S8U/lh/p9++3fOGhV5M8Nq5VsXxQBs7CrFwh374k1x7837pCgDdAAHgUYp/TiyiWfz++XqLC312HKXuWu1kGMubvVg5GpOi87cHc/65pqLnhd0AF1gAuIvin/Pv3Jk2/2X39bnxc+xOyF2layUETQwQeelO/3UgmAsDMZ72jFssAxQCBIB3Lf65HFkXC39eNpDFLQc7A6XXyrXaR9tjbiyJFcEgVoeBWJoe2BgEhAAB4L6L/8rCH6sGp5z53KWBD7jxPsG9MSdmAkEsrnLOq4KAEPBAASD3/YhfDjfrmS78q0JFbP2vSXdHb+Kjl8C1eqJFEEsFPWcCwfzfzbVBoDstECsXR3tCQAfgXaJMTtz1T7f682ZFf9ufxdoGm8/O8pAagpNrda+DVnQLcCyOHLFhj/96vFoXBo7/HZNTAxmdO6VctYugIUsAuGm5v6j459zMfm6428+NBT+nP6qRFkbDrm72c/GzHt1n93PmtiHXTRkcw0Au73DWDwK9bsAlIUAsEADeIjAsFv+1hX9L0e98wDfd5aRHq67+/9cBcK0ecS1jzL4+w2CQk4U/58NA1HP8y0HgFiEAAeCN7v6z/cLccte/pvDP/966gp/Ln3vrAa4YRr1WrtU972cQZfFpo1z4F0QuBIIVYWBlEGi7AYMpgZUhQBdAAHib4p/T8/Q5uw9/biz8a4t+f/1AbN4YSFHTAXCtnrFbEJMZIcbdypz4m3UgWAwDS0FgHAKiu0hwuC5ACBAA3vvOf6Hln7OFf77Qj/bWiuUuwmKhj7yye29hoEWArtUjLPhbCj25NDSNgkH2A8EgDLTjXswEgRgsFozuIsHJKYGiEyAAvMv0Wq91tma+f+6uP/t3+7H0fSb2EJiay5sZFMKWwoqKa/WYA1OUTSfrtfcgMRoTskxP5Z8nUupA0H6PKKVkRueUs06HIOa7AbcPAQgAF893dx71W1v8F+/65wr/QtGPnNjlM6enAWLLjGForQoArtU9zPtnrNzrIFZuuT/eiiw6wSB7Q1lMh4Hja90PAnPdgJUhoFy6MFAkEAAuav33VvsvFf/1d/39uf0ctPdnin70juTIibUAW7sAWv/TRcVr4FrdyTqGLJPrhpae95+6qT6X7jgFhtkwMGjpn0LXaa3AUjegP2UwCgEZq58OMBUgALzCo36XFv9O4R99sCcKf/TXBUS32Pe6Br0FgnlBOz89BXjwIewE6Fq9521LrNujpzfqRPaXM/WKbuapyJ86BL0wMBEESmSJZo3ARBCYnBK4LgQgAFy38O8Viv+Wwr9U9E8fzfrPo1PkZ35vU1F3yuDLy/DBFIBr9bbP/sWqU/vGW+yfh4xqA54YrmmO8ThXFfvoTcXXYWAuCEQ2iwXbDsCtQoAFgXcRAO7/mdvccPp0f8V/dv8/l4r/1Fx/jotzjKcHYvb3c9BVKN1HB2NppzAhesNdpQDgWr3TWqXY1rwcfcgz2wcIOhv+ZLVQr93LP0/TAnkcgzIOv3753lFKyc78fkQurA2YDwGlCQFl06JAQ5sOwIY71d7zsHnFnX99hz8u/suFv/31OAyMg0UM1wZEJ6hNdQB8WpaLig6Aa3XPs5Yx7hrkseDGeajK05gS7Vq8jM7zAzm6AS+H4h/V75cSJQ4dgDzN71chYLQfwCWdgGxbHZumAvbbBTAFcEXrP5c6BTPFP6K3mC9X3Nmf/+44AJyLfkxNAUT/AK/ewsAQnRUV1+qxB7MYPqkc1bRA+yhzDoJARP3rw9169MJAGXQE5oNADp5kiEORz4tCwPAo9UunAnQAWNX6X/Hs/qbiP3/X373Lb37uFP3h73dCwHh6IKcXC15Y+Pf0AfsFAcC1urdt/7N0d9o/37jH6LH6l2J92IOvnlrPOISAThiI3uZA1ar/w8K/PBTyOPyLzjnisOrgohDQmRrIWD0VIAC455/5cOXkF+TsfNylxT/7d/rVz81dfB0QRmGgXSB4DAGbAsDkeQGK3fiu0lMArlW535MO6ho9HNbqf846CByHopcinscaXIeBZmLxNKlwmqHP05a+g25AHn63mRLYEgLm9ggoq6YCZrcZFgAYB9qFef/VxX+wBmD2rr9f5Huh4FT0q45BVJ2CUQDYOjVw0e6BO7mr/AWhyLW6h85AjjYJyskgkE0XYBgAjmv2jvsEHQt31sU/qrqc9Q7+nRpedwMOiwRfpgTq5/7LyhCwYj2AgUkAuLy1lgtfEN0V/evn/AfFfxgCBkX8pcAPCn+v0M/9fv3fEu0+AtHdKCUv2jxlj5viCACu1ZuMV7l+VMvOnv053MF8ePef1Wl8eQ4Ax2CQee74Z5zn9HO0h0+MzkbP6gmBl0WGxymBYwiodiiYDQG9u/aYHoJXdwEEAEv+Vi38W9P6X9H2PxXzHLf0j+38GLf64/Tn1e9NBYD6a5t1A3XgiPaJgTKxJ8CFj0+FeWVcq7eb+z89yje+9W/6kxml5MdTCz+zDRlZFf0y/HUTCF5a/E0QGK4VzGjPGWhu5IedgKnpgDIzFTA8OGj9gsA9x4FfVPwv+fIYFfQytdHPJcV/dNffafUPCn/9e+fvMVgTMFwfcPr54+jOPXo7BYYFfzoArtVDjGR1e3/Y+i/nO/1TUDjsBdAU/6kgkC/hIY9/5zTxX60DaJ4SPB/sm+WwE+BhIeFxLcFUCCiDzsD8VEDcIEHtKwT8ovb/zIqZxbv/Fa3/heLfm+c/Fv16vn9Y8P/sWz8wkr+Cv7nw7/2Hf/V/vHiu1a598tlvnqYGmiLe3DO1IeC0e+BECDgvH1wzFbDUBTANIADculkQvd39crzDX7RhoF/8hy3+8x39hyjlz//4+64JcJfqm5J/+OmXy8fqCYAcTgHU6wHqEFDqpwNKZ8fAwc/dpwJ2vzO5AHD5OyFXrvzP2e/ZLISLbB/1izJ67C8Gd//1Xf+3FX7ggRxvVn770y+fH3zKdgq1DgEl41DLs3pEsNosKKYWQPafFJh+ImDN/f5+egIf3NxP/GGumOmOMhMIOgHhtNp+0AFQ/IEn9O0//n47hTkY45oFz93j0NeMqytWJOX8oL/XJsGHtym1j/Lj48vP0f5zDv/89PPEj/rvR5Y4/ZylxMeXefzD10X3x8cSkYo/8CQh4DyuDX8cx8Z6fKzHzfG4vDB+T43bkevG77v7oQNQ7vhUztltfWN00M8h4Z7m+ofJ+Hjnb5Ef8Cwh4AfdcS6OT0LFeMvzMnmWyZouAALANQ2L2T3/p38vuqEgq21564V+7Yfg+Dif4g88bwiYHv/KaCpg+FTV2gZ+Z/x+/RtqAeDZdgLobrU5cfcfMTzqtzR3/adn8+uFhoM5McUfeO4Q0K4BqO/wo97gbDCOdsfZyT1XbjHWCwBPV/Zzzer/q98u1R1/c/jOsdVVBnNgij+wrxDQGwfbc1HOY2isGHPLpqnbvPiIOAHgmbf+nX0zzEwLROc44OGJfMd2V7N7n+IP7LkTMB4bu0GgLt6x0O6fu+lbXdtTACg7PvVveeOf4R1/Z6+AOgSc2v71vNfLJj8Ae/Kh7gCUugPQ6wKUzlqAXJiendnhFQHgtl2E7B+5O9q/PwfPv5by5+7+gbK3zYJ+0B5hPnhCYNgFiGEXwIy+APCKp2ovPGoyXPy3fPcf1S6BoyN5AcoOn6aupgGGT1LNdgFWPRI4t/ZLSBAAbvl+GK78Hzz2d0y5pYwP/QHYXQCo7/hLNuNkjB4LLIMnAt5pnBcAnnT734tbS8N0mqO7+2NHq1nwEqX82bf+0rsQKPs8QOgvx8eal/HYWT8RsHVvlu6f2xZYB2D5QPtceIu07f/oLEiJ0w5W560o69X/ALoAVUu/2R54PAUQa6YBlsZxc68CwKYTApfeMFGaaYB6CqBUc1tRLxL0JgR2HwDqJ6OqoXYwBRCDcXb9Me3mA8p7HQcc7/4Cr2gJZfuGydFjJtM/R+fXp8dayjnFfqged3l59C/LB5NRwO7vQj+WElE+RrzU+3i5M/2Yc49pR5k+unf6Wb/miOCZRwJjJ0cD6wBcExwmpw2yWdl6bPU3G19oQwGcu6Yz42V/DcCWu303WzsMALlxA6AbPQUwMc/VdAciTQEA6v9p7/9sxsm5xwZvUhrCYwM6AKvn/+d2B8z2gJ/T1Ee9UKWa87cIEKC50y+DcbJdYN0ZXyOvG7fZewDIV1nfcFrUMmhnnTcBOu8CCLD3DkDUQaCMpwHmFk1fv84sLQJk7dvgghOp6uJ//K0PrzsF8Ctf+5Wbfa+ffednT3etp1+fL2z+Xv/3Rz/c0etzP++fX/rRL3t9niUAfMhSfh6nG6PMw7iZsbF/P9/bT08B6gBcH/46CwCjf0BFVAtcmp0BLUwBOD/mVz/214ybnYPXOuPvReNpCgDqfG7dIGg4/997k2b/PVra/a8BLAKcfsQ/Bmuq2gWBecEGb8VugHsKALnqDTJ1pO+Gf0O9CVAMWv/1PNZkugXY5xqAEsP1U9UU6nBsvWKcjuHx7DsOAaYAbj7fP9zIOps3XpT2OGAAJwJWG6U1U605PbZeO1YjAFwaCGLlm2z0Zu4mWYCdbwQ02P63rFrO1xuPFXwB4Kb3+3nRd4goo9X/zT4A3qjA7ut/uw9AKe0UaW8h4DUjulFXALjtyYExTqDRS7kxeBRQBwCwBqA9LK3T6o9eBzac8Ffufx+A98xbW/aHnvt17zCgeh4/q90As1qdetzacvCjOhoYoNhttVvAz3sClBIZJcvHEiVetgc4/LWc3C/g1nu96wCYFCjzi/d6j6ZENccVnRYXwO6fAijtODkaH2PF2DsxZiMAbH9TxLU7Bmb7uEmcz70GYLCl7/BOaTiOXjKihx2BBIC3uOajRwBn9guwERBAZ94/pwt4vMJcf+oACAFXfYNczALjgyt0AQDaTXrWj6VrOwOKvwCwuAvgdXsATH/viPEbtTkbAGDvZwFE71n+bI5Q3zZjm5t2cBUA5M9XzxqxOEUAsOPHqqOzb8qTPZsmAOwxLnQKv/oPqP/TY6SyLgA83b5BABg3BQDvZACMmwLAs79JvacBbjQ+GlAFAOEWwHhIua+zAO56s5uc2axn7p15XKVa/7zxR7EREEAzHk6Ol1O1pBrDcypI5PCR7xgP7bHPYLLjw4By5usmDv/p/l7vn7f8ACieqrqob5AbD/1xMFAxBfC8+w0AGB8RAO7pXZ2xcGQlAKexUhoQAJ5ko0vvZYBNJ6y4YRIAHryXlY6nBrio/5/OThMAnmouKw/pNqOkKQFg72PlYSzMmYFT/RcAyn08hxpXH3gJQJk9MP01R3KjsACw8e0QN1/SKtUCuqXlFQbKVxrTBQDvzma16vBNlHWSjf4p1RkSAECztUrv7n8wjmaniM9NpRpjBYDrA2Asv78O+/p0i/5g35+cWhwIsMt1AJ2xNCfCwGAsvXqADwFA9d/yZQsLVXrFPTuFXwYANADGQSDL9BMBueVu/wY3eQKAkHBxZ2nqMcCUAABmx8O1ndJU3IuzADb/u5fOACirzwA4HzFx+OfMEtFm2cz2za7+A+r/YFzM8Zjc/t5xrUBesd+/MwF0AG7VHZhYhJLVZkBN+0oHAGDUAainUevxc3oRtrt8AeDNmwhrHzHprFBtkq43LWAjoMmbotOTVhc+1ucmSwB4z+5Ab4HLsc3lvQm4x2qnR6cXSrthEgDueeeqPG5r2XnEJc9dgdOjghIAIAEMnvePZgqgHUdj8AigUCAA3PwBj1huIy0cUjF+A5/f1PUPgN3vATAaF2NmLF05Dud1lSAEgD2HgKm/HDO5IMbdgax/Hu8LAODo394C6hiFgd44OzlNcMWgHzoAkkH7BdH5k/ZJgJyaIsh+0i0WAQK7TwDR7Yz2i/9gO/XhOLxi3LasoLzlPgCPlAXi8ER/5x0Xvbn/HP/28Wvz8L2i/asvK//z8KZ/vR7Az77zMxf0gtfnb/7W//PiPMj759Jr9Us/+mWfrzubAjgW9OGTUTn486nhecsTAGHdgA7ATeNfc/dfnW1dr/gfvMnTFABAtU16jDoC7fkp0Wy3drsOaggAXLAfQGcjwZzYD+BU9JtWlyQK2AegGRebYh/dXQM3j83sMQDEK32/qR2oYj4Q5PhND+ApgOiPk4ur+WP7vL8OgQ7A3DqAxcLe2wOgtG/gPB4NXC9qOXYCMiaOuwTY4xqAchobjyursjpivZ4OqMfbXBifh782/1/edhFg3EUvJuf/bHQuxNJhQOOfI7OUyNP/73nLn8Pb+Rhl41D5nUUBMD5HPUspGU2JP1aS4zLtOASDdfUl+lEh1tzzP/dArQOwJRGuWgcQgzZ/nFpceVrgErYCBqhW+r90RuO0BiCrrsDkwWtXz/+HNQBsea8Mpwhiclvg0ZusKvzHNzuAfQBi/MhfGa8LyMV5/7A7sABwQdaLsrzwL+dSbAwWr8ToEKCsHl/JLOVjlvKNb37JuxDYpW9880vlY/WYdDaPBfbH0+O6gKWzBWYH9lXtfwFg5wsBL5kGqFpW2T7bevxxPhXQkwCATYCau/+qO9oc/pPR7Qqsbf9bACgAXJ/5FqcBeqk1ms0ucrjZBcCODwJq5v4Hrf5cXOV/aftfIBAAtj7/v2oaIJqtKzPPK1tHe1+XKF//zDQAsC9f/+xLp0f8cjA+lsFOgCXPR6hf3f6nOAvg2mWrMXhMJMfdqSj1oyr13v/RROD0RgV2uwNgDJ6YGt/952SrP+z+pwNwo1ZPrJwviukjKpvFgMMuwHA6oOoGfPLpr3s3Arvwyae/3l34VwabAI3G0cm7+/n2f1x0THAIAM8WAuLqix1l8iSf7G+BdN7ZKtrpgCYBl/KJqQDg2Yv/Z19qxr3zwr92W+Cc2u1vauzNjeN4WdoASAfACQGzf6u/GLBeC5CdYy7Hra/DG/9jCAHAcxf/j9EciFaPh+2x6dXK/+7df6wYmy0JFAAufBfEqj2mZ7oA3amAwZMB9fzX4Z+FAOA57/z7414p48f+6nFz3Tx/3LD9LwCw9AbLiTSa40cA+1MBg8cDP56TsBAAPF3xP3Q6m8f9Bh2AXuu/ecJq8cksVf6OAkA+0I/xf29M/j+Uxe+T1QEXeTgMKKvzLbPaIjAPX58fzz+EAOA52v7V2HYcHY9jX1ZjZjNOHp+SKqvH3HXj9yPWJR2AO9gWuLMP9dRzpzNTAacOQIn2EIwcrA/4WMonnwoBwKOu9j8U/8H4Vh+K1oyDq1r/MTH+Xr7Hb9gHYC9lPzd/TZwOodzy74hDzo3mIMvIOJxlefjnOO4P8DJTlYc/q7/HJ59+qURk+a/f+isjClDuf5OfL46Kfu9E1GPxbzZJ6+4CuH1zn7h4cWAIAKwNCW2xLsOjgeMQAjJLiagiwUsYGIaA4TZCp+BQonzy6RdLRCkRpfzpHwkDQLmjg32+2Oxwer7Tr0JAOXc76+KfzXqpwTqqXPMElrl/AeBm/YDjXfrKLsApC3TCQB7fz1UIyEPR74SAKHFuAAy3FYzz6oKvf/MQBkqeQkHEy69LvHx04rg3xuH3o94v4/D19b5G9eaGp7mzWDcr8iwfvX/9ny77e5/9y79tNHGtyltvSDq/NXlpFivn8Fjdaog7rr6vf394UM9wwd6w2PcKft3ebw9A6xT/7BX/7Vuyd+/+Y82z/wKAaYCrugATUwGZg5v7FSFgcPd/7ga8ZJNjIDjOKLwU/3gJAMcscgoI1e9XgeD0MRkU/1LnmakPytbzk57cz3/u7sO1eqUif8EXZ2fb3eEfjkNAXZBLU+BLtUVv8wx/52yTMvHndZGfK/7r9/V/jbv/EACEgP6XjbsAS1MBbQjIOBTcuhNQojvvPzxJ4JQd6qmELC+hIV5CxLnol1NXIKtCPvq5er8fuwFt4Y81AbrzsuUOi4rC6lq9RSCI1WEgp47fHYaCYSeg+rpR0a8LfF38m19Hs+dJ84jfcGO0bNv+badirs0/Xfz7d/+KvwCwdRrg2ALPjQk85kLA4W127ARUCwMzo8Tp5/rDOlwTcO4CNL/Olzv7jDj9XowK/2HBYe8EzU4rP+KSj03ssKjYUsO1us8OwfDI8ZyaFqjPK6l+71TQm3NNohMI6q+buOufLf5lufhvvbeItVv/FlMArFtZutgFyKl3Vt0JyOkQcNpFIGaPI2w6AllOoeHlzv8QBnrF/jBtMNnqn+m2aXRPFJWPXhnX6s5CQS6FgWg7AvWBO4NQMFXEu4W/GwDa6YV+8Y/5/fyzbL/7RwBYuvff2gW4fCqgDQFl0NIvxzv/06/zUNCHTwkMgsCo+B/+jVkV+8OixjikgOj8L65d1Bc+YyMfBQDX6i6O2F2/aHC40G64JuBczNsCPQoDw8JfdxiGd/1N6Ogt+Jsq7te0/tfc/YcAwK0WDVbVeCYENE8HlGMH4Fikx92A06+P8wjZPhkQ1fRA1g8zVHf8xzUB589gjj86S6v61TodANfq4eYE+gEgm8fscvjn2Z8yyGZjs3Fhn7/rr/7u2uK/6aQ/g5UAcOsyv6kLMNcJKKOnA06l+1DYu92AOgjEMOk3SeBlUeDxwxsvXYbjB635u4fFg80HsdcR6I0wPleDu0qvgWt1L8U/NkwNRFPMp0JAfac/WkeQ9WE+nWLfueufLv6x4nn/6xf+Gb4EgA1395dMBZTzyv6I4SrBeoOA02ZBpymBwy348SmB0g0Cve8zCAPlHPCj/nBXCxFz2NrPmcdvT48kvvoW1Y839uoAuFZ3lQPmP6eZE8/ujNYERH/xYE49YtgW/vMY0yn8o01+Or/Oa4r/2uscAsDrldh8mJ7ZchzI0T99aAryRB8uh7fUg4dds4xuu6PZOyDbufecedigtF29mP3naK5PZv/zELn1auYOi4rC6lq9+ykmy5/EnHm0MPudgslFhVUzMHNwG5TVE0enQ33iPIrksEtaxr/Ouc5qexMWG5/vQgdg4g21fipgcfHgcE1A80D9dDegbr1F1UE4npoVVYegnD5U4ycHZp8mOJ66FZ2lMJ0djdeEpz1/xDINK67Ve073x+os3g8FMTNVEJ1dB2P0REHbUaz3GIiZAWXqrn/5zr/T77yg9R8CABvDwigEzO0EWCYeEZxYG5DtJHwTBE7TAede/rF+N2EgzkcMjwPB4KOT489ezI4Y2d0ZaO8zAh8FANfqztcATH2Ue8UwJ+YBc/b3hp2EmAkaE8V9Q/HvLV5W1AWAV+4CXBsCysSiwE43YBgETmsEStUVGG/uU//e+L+k0+cfLPzL2WHDGgBrAFyrR58yyNnkHpPrBMZrCHpbDMdsh2F+C9+1J/htL/7u/gWAGz3utzUElP7iwLLQDZgJAueuQC8MlHa3v2r6oPsxyOEmW+mDYgrAtXr2QJBLI15MbiC0WPQXC/+ld/23uvP3eRUArooDW0LApd2ATqt+ZRhoP7Q5u69/lmHPz4dDUXGtdtcZ6AaCmGwfrCv6l/zz7Yu/Ky4A3H5BYOcrtoWAqW7AVDFeFwZG6/UHC/3GBX+hSebT447CtXrYdQF5zWuSZfkgorygqOcNin+5tPj7rAoAtwwBkePHYsrwmf2ZKYES7S17LHzdVBhoumrR/RBH7/tFufjM8b0//rdmC1Zcq7sNMXnBiYMXtOyvKfxxXgJ9gzt/xV8AeK1OQIw3yhtvFjT3XeeCwIow0FvdEys+3Dm7Ftid1aqB1MDiWt1/YLgo+1x4t77tCYWYvedX/AWAh3tEcPg2XtcNGASBZq+MNWFgKhAsVvvFp/u5wTntuFZ3f35AXBjyoz8M5WWFPy843hcB4J26AHNbBp/3xJruBkwEgSwbw8DUhyMXkrm2/qsfzI5r9VDTBbH9a4ZFP7d/727Lf2Pxd/cvALzTg4L9h+pjsRswFwS2hIGZv3/R6OiDY/rDtfL/v9AyXFX01xX+Mru7X7i6AsBbf1ByVYles1/wtiCwMgyMttWOK259fHwUFdeKhZXBMZjXz8tf78nCv7H4h2t9jwHgWfpteeG2Qf0t9mL0vfK61zHLeNl+XPtov76218q12mfoyf5BY921Rbn6Bqpf+HNl4c8Lir/PpQ7AK00ArJ8SWBMEYiEIxIZBrPMhzVz32Qjp2V2la7W7/BMziwHztq/rre743fkLAA8SAjpBYHIxflRfmRve9rl9sc72TcKNqfCwjYy4cVMkNnxllMW9RuOS72swEgAeJgR0FgnOTA0sdwXWvOnzbe6S0rPluFY6JvOP88Xit1b8BYAHDQGlXLLt5vQxfIPd+1d2BrZ8IMyPAbcrnNHZcCjKbacaQxtSALjHJwQuW3YSG4LALQKBD4x5ZdeK8moFf/YVvnKNkbt+AeDJugEzQaBsCwS3CQUA64v9+oJ/68Kv+AsAd7xF0HVBoFwRCNa14oQEoHfOXm48vPfWBd8hvwLAU0wJXB4EZjYFivXT+LHyQ5+apjcdQHGtyp0/JBC3+rzfuOgr/AKAILD2jR95k9X5PlJgpcNl3yje6L/ZKCUAPFEQuM06/IXH/8JjfMAt6mm803+Gwi8APGEQuH0Y2PKhSZ8xC8tdK97lhQkXah8BINxarr7dDjfkhk5cqyc9IyEuXfOEDsDzDkF5k41+AR4zaIlkAoCPyQWnXQkGwCN2VBR9AYCr7/vD2j7gATYJRgDglQPBLT92wgMo4gq+AMDdf4zTR9jCMlwrryQCgA+j+3tAQUcAwIfd64lrBZUPXgIA0AEQtsH73LUCHQAAQAAAAAQAAKBYA1A8bkZxkAquFegAAAACAAAgAAAAAgAAIAAAAAIAACAAAAACAAAgAAAAAgAAIAAAgADgJQCA4jCgWwsHb7AD3ueuFegAAAACAAAgAAAAAgAAIAAAAAIAACAAAAACAAAgAAAAAgAAIAAAAAIAABSHAb0uB2+wB97nrhXoAAAAAgAAIAAAAAIAACAAAAACAAAgAAAAAgAAIAAAAAIAACAAAADlzc4CCK8xO+B97lqBAFAcvEFxwAyuFRRTAACAAAAACAAAwPMFgL/4629bcwMAd1Y/dQAAQAcAABAAAAABAAAQAAAAAQAAEAAAgLLjswBenmX8rV/7mg24eVp/8lf/ufzjL/4jL8Sbvd7/pTgLgPLUewB8J3QAAAABAF7TNXfx192V8havsy4NCAAAUKwBAG56d+pO897m/YGhNz2ox0JA9lZsBAHXAsodLgDUAQB3rUCxBgAAEACgeBoA1xMEgPIw8xqgaOA6Usz/6wAAAAIAuHt0/UAA8BKAIuK6QbEPwFv4yq991X4APJz/+Fd/6kV4EP/ki9/wIvBwvvfX3w0dAFBUcJ1AAADFBdcHyuNPAZRiGoBiSgCFH8r7tP91AEDRcR2gOA0QuKL46Ago+lBMARTTABTTAyj6UO6y/a8DAIoVUDwFsJvUAwB7vvu3CBAAdAAAAAGgmAYAgGetfzoAAFA8Blje75HAr3gkEICd3P1/L6wBAAD2GwDuIQ0BwF7qnQ4AABRrAN7dVz5vLQAAT3r3/+P76XbrAABAsQZAOgKAHdQ3HQAA0AGQkgBgD3VNBwAAdACkJQDYQz3TAQAAHQCpCQD2UMceosB+9fO/ZXMgAB7Kd3/8F6EDAAAIAM+WogDg0eqWDgAA6ABIUwCwh3r1wYsKAPurUx+8uACwv/pkDQAAFGsApCwA2EFd+uDFBoD91aMPXnQA2F8dsgYAAIo1ANIXAOyg/jxN8fzq5/+BA4MAeKPi/99CB8DFAEDxFwBcFAAUfwHAxQFAfREAXCQA1BUBAAAQAKQ1ANQTAcBFA0AdEQBcPADUDwHARQRA3Si73wmw2DEQAIVfB8DFBUB90AEY+drn/75OAACllFK+8+P/Hh4DdLEBUA8EABcdAHVAAHDxATD+F2sAinUBACj8OgDeFAAY5wUAbw4AjO/FFEAxJQCAwq8D4E0DgHFcAPDmAcD4XUwBFFMCACj8AoAgAIDCX0wBeJMBYFzWAXifbsDf0w0AeLfC/z/UMQFAEABQ+BEABAEAhR8BQBAAUPgRAAQBAIVfAEAQAFD4BQAEAQCFXwBAGABQ9AUABAEAhV8AQBgAUPQFAIQBAEVfAEAgABR8BAAEAkDBRwDg9n77839XKABezbd//D/VDQEAAQFQ4AEAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAABe3f8H6gIi1kFthuEAAAAASUVORK5CYII="


def vtuple(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except ValueError:
        return (0,)


def file_version(path):
    try:
        with open(path, encoding="utf-8") as f:
            head = f.read(6000)
        m = re.search(r'^VERSION = "([\d.]+)"', head, re.M)
        return m.group(1) if m else ""
    except OSError:
        return ""


def installed_app():
    for name in (APP_NAME,) + OLD_APP_NAMES:
        for base in ("/Applications", os.path.expanduser("~/Applications")):
            p = os.path.join(base, name)
            if os.path.isdir(p):
                return p
    return None


APP_LAUNCHER = r"""#!/bin/bash
# Reelation: startet ohne Terminal. Sucht ein Python ab 3.10, nimmt die neueste Programmversion
# (~/ReelGenerator/app/reelgen.py oder die in der App eingebaute) und öffnet die Oberfläche im Browser.
RES="$(cd "$(dirname "$0")/../Resources" && pwd)"
RG="$HOME/ReelGenerator"
mkdir -p "$RG"
export PATH="/opt/homebrew/bin:/usr/local/bin:$PATH:/usr/bin:/bin"
export LANG="de_DE.UTF-8"
SCRIPT="$RG/app/reelgen.py"
[ -f "$SCRIPT" ] || SCRIPT="$RES/reelgen.py"
PY=""
for c in __PREFERRED__ /Library/Frameworks/Python.framework/Versions/3.15/bin/python3 /Library/Frameworks/Python.framework/Versions/3.14/bin/python3 \
         /Library/Frameworks/Python.framework/Versions/3.13/bin/python3 /Library/Frameworks/Python.framework/Versions/3.12/bin/python3 \
         /Library/Frameworks/Python.framework/Versions/3.11/bin/python3 /Library/Frameworks/Python.framework/Versions/3.10/bin/python3 \
         /opt/homebrew/bin/python3 /usr/local/bin/python3; do
  if [ -x "$c" ] && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' >/dev/null 2>&1; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then
  osascript -e 'display dialog "Für Reelation brauchst du Python 3 (ab Version 3.10). Ich öffne die Download-Seite – nach der Installation die App einfach nochmal starten." buttons {"OK"} default button 1 with title "Reelation"' >/dev/null 2>&1
  open "https://www.python.org/downloads/macos/"
  exit 1
fi
cd "$RG"
exec "$PY" "$SCRIPT" --app --bundle "$RES" >> "$RG/app.log" 2>&1
"""


def icns_bytes(png):
    """Mac-Icon (.icns) ohne Zusatzprogramme: ein 512-px-PNG im Eintrag „ic09“."""
    entry = b"ic09" + struct.pack(">I", len(png) + 8) + png
    return b"icns" + struct.pack(">I", len(entry) + 8) + entry


def write_app_bundle(app, preferred_python=""):
    """Schreibt das komplette .app-Paket. Läuft überall (auch zum Vorab-Bauen auf Linux)."""
    import base64
    mac, res = os.path.join(app, "Contents", "MacOS"), os.path.join(app, "Contents", "Resources")
    os.makedirs(mac, exist_ok=True)
    os.makedirs(res, exist_ok=True)
    pref = ('"%s"' % preferred_python) if preferred_python and '"' not in preferred_python else ""
    launcher = os.path.join(mac, "reelgen")
    with open(launcher, "w", encoding="utf-8", newline="\n") as f:
        f.write(APP_LAUNCHER.replace("__PREFERRED__", pref))
    os.chmod(launcher, 0o755)
    shutil.copyfile(os.path.abspath(__file__), os.path.join(res, "reelgen.py"))
    with open(os.path.join(res, "icon.icns"), "wb") as f:
        f.write(icns_bytes(base64.b64decode(ICON_PNG)))
    plist = ('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" '
             '"http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n<plist version="1.0"><dict>'
             '<key>CFBundleName</key><string>Reelation</string>'
             '<key>CFBundleDisplayName</key><string>Reelation</string>'
             '<key>CFBundleIdentifier</key><string>de.macbookmike.reelgenerator</string>'
             '<key>CFBundleExecutable</key><string>reelgen</string>'
             '<key>CFBundleIconFile</key><string>icon</string>'
             '<key>CFBundlePackageType</key><string>APPL</string>'
             '<key>CFBundleShortVersionString</key><string>%s</string>'
             '<key>CFBundleVersion</key><string>%s</string>'
             '<key>LSMinimumSystemVersion</key><string>11.0</string>'
             '<key>LSUIElement</key><true/>'
             '<key>NSHighResolutionCapable</key><true/></dict></plist>\n' % (VERSION, VERSION))
    with open(os.path.join(app, "Contents", "Info.plist"), "w", encoding="utf-8") as f:
        f.write(plist)
    return app


def bundle_version(app):
    try:
        with open(os.path.join(app, "Contents", "Info.plist"), encoding="utf-8") as f:
            m = re.search(r"CFBundleShortVersionString</key><string>([\d.]+)<", f.read())
        return m.group(1) if m else ""
    except OSError:
        return ""


def install_app():
    """Baut eine echte Mac-App (Programme → Reelation). Sie startet den Generator ohne Terminal
    und öffnet ihn im Browser. Das Programm selbst liegt in ~/ReelGenerator/app/reelgen.py."""
    if sys.platform != "darwin":
        raise UserError("Die App-Installation geht nur auf dem Mac.")
    os.makedirs(APP_DIR, exist_ok=True)
    me, dst = os.path.abspath(__file__), os.path.join(APP_DIR, "reelgen.py")
    if me != dst:
        shutil.copyfile(me, dst)
    app = installed_app()
    if not app:
        for base in ("/Applications", os.path.expanduser("~/Applications")):
            try:
                os.makedirs(base, exist_ok=True)
                t = os.path.join(base, ".rg_test")
                open(t, "w").close()
                os.remove(t)
                app = os.path.join(base, APP_NAME)
                break
            except OSError:
                continue
    if not app:
        raise UserError("Kein Ordner „Programme“ beschreibbar.")
    write_app_bundle(app, sys.executable)
    subprocess.run(["touch", app], capture_output=True)
    return app


def bundle_arg():
    if "--bundle" in sys.argv:
        i = sys.argv.index("--bundle")
        if i + 1 < len(sys.argv):
            return sys.argv[i + 1]
    return ""


def self_update():
    """Neueste Version gewinnt: eine reelgen*.py in „Downloads“ oder ~/ReelGenerator/pys,
    oder die in der App eingebaute (nach dem Ersetzen der App). Die eigene Kopie wird mitgezogen."""
    me, dst = os.path.abspath(__file__), os.path.join(APP_DIR, "reelgen.py")
    best, bestv = None, VERSION
    dirs = [os.path.expanduser("~/Downloads"), os.path.join(HOME, "pys")] + ([bundle_arg()] if bundle_arg() else [])
    for d in dirs:
        try:
            names = os.listdir(d)
        except OSError:
            continue
        for n in names:
            if n.startswith("reelgen") and n.endswith(".py"):
                v = file_version(os.path.join(d, n))
                if v and vtuple(v) > vtuple(bestv):
                    best, bestv = os.path.join(d, n), v
    os.makedirs(APP_DIR, exist_ok=True)
    if best:
        shutil.copyfile(best, dst)
        logline("UPDATE: v%s → v%s (%s)" % (VERSION, bestv, best))
        os.execv(sys.executable, [sys.executable, dst] + sys.argv[1:])
    if me != dst and vtuple(VERSION) > vtuple(file_version(dst) or "0"):
        shutil.copyfile(me, dst)                     # Start aus der App heraus: Arbeitskopie aktuell halten
    app = installed_app()
    if app and os.path.basename(app) != APP_NAME:   # v2.22: „Reel-Generator.app“ → „Reelation.app“ (umbenennen, nicht neu
        new = os.path.join(os.path.dirname(app), APP_NAME)   # anlegen: so bleibt ein Dock-Eintrag gültig)
        if not os.path.exists(new):
            try:
                os.rename(app, new)
                logline("App umbenannt: %s → %s" % (os.path.basename(app), APP_NAME))
                app = new
                write_app_bundle(app, sys.executable)
                subprocess.run(["touch", app], capture_output=True)
            except OSError as e:
                logline("App nicht umbenennbar: %r" % e)
    if app and vtuple(VERSION) > vtuple(bundle_version(app) or "0"):
        try:                                         # alte App-Hülle (z. B. v1.5) auf den neuen Starter bringen
            write_app_bundle(app, sys.executable)
            logline("App-Hülle auf v%s aktualisiert" % VERSION)
        except OSError as e:
            logline("App-Hülle nicht aktualisierbar: %r" % e)


# v2.5: Updates kommen von selbst – die App schaut auf GitHub (Branch main) nach einer neueren VERSION, lädt sie nach
# ~/ReelGenerator/pys/ und self_update() nimmt sie beim nächsten Start. „Jetzt neu starten“ geht auch sofort.
UPDATE_URL = os.environ.get("REELGEN_UPDATE_URL") or "https://raw.githubusercontent.com/ketose-cloud/Reelation/main/src/reelgen.py"
UPDATE = {"state": "idle", "version": "", "news": [], "checked": 0, "error": ""}
UPDATE_LOCK = threading.Lock()


def changelog_of(src, ver):
    """Die Neuerungen einer Version aus ihrem eigenen CHANGELOG lesen – nur als Daten (ast.literal_eval), nichts ausführen."""
    try:
        for node in ast.parse(src).body:
            if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "CHANGELOG" for t in node.targets):
                for v, items in ast.literal_eval(node.value):
                    if v == ver:
                        return [str(x) for x in items][:8]
    except Exception:
        pass
    return []


def fetch_update():
    """Neue Version von GitHub holen und prüfen (Versionszeile, vollständig, kompiliert). Startet nichts selbst."""
    if os.environ.get("REELGEN_NO_UPDATE") == "1" or not UPDATE_LOCK.acquire(blocking=False):
        return dict(UPDATE)
    try:
        UPDATE.update(state="checking", error="")
        hdr = {"User-Agent": user_agent(), "Cache-Control": "no-cache"}
        req = urllib.request.Request(UPDATE_URL, headers=dict(hdr, Range="bytes=0-8191"))
        with urllib.request.urlopen(req, timeout=15, context=SSLCTX) as r:
            head = r.read(8192).decode("utf-8", "replace")
        m = re.search(r'^VERSION = "([\d.]+)"', head, re.M)
        if not m:
            raise ValueError("auf GitHub keine Versionszeile gefunden")
        v = m.group(1)
        UPDATE.update(checked=time.time(), remote=v)
        if vtuple(v) <= vtuple(VERSION):
            UPDATE.update(state="current", version="", news=[])
            return dict(UPDATE)
        dst = os.path.join(HOME, "pys", "reelgen-%s.py" % v)
        if os.path.isfile(dst) and file_version(dst) == v:
            with open(dst, encoding="utf-8") as f:
                src = f.read()
        else:
            with urllib.request.urlopen(urllib.request.Request(UPDATE_URL, headers=hdr), timeout=90, context=SSLCTX) as r:
                src = r.read(30 << 20).decode("utf-8")
            m2 = re.search(r'^VERSION = "([\d.]+)"', src[:8192], re.M)
            if not m2 or m2.group(1) != v or "\ndef main():" not in src or 'if __name__ == "__main__":' not in src:
                raise ValueError("Download unvollständig – probier ich später nochmal")
            compile(src, "reelgen-%s.py" % v, "exec")     # kaputte Datei nie übernehmen
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            with open(dst + ".part", "w", encoding="utf-8") as f:
                f.write(src)
            os.replace(dst + ".part", dst)
            logline("UPDATE geladen: v%s → v%s (GitHub) – aktiv nach dem Neustart" % (VERSION, v))
        UPDATE.update(state="ready", version=v, news=changelog_of(src, v))
    except Exception as e:
        UPDATE.update(state="error", error=str(e)[:200], checked=time.time())
        logline("Update-Prüfung (GitHub): %s" % str(e)[:200])
    finally:
        UPDATE_LOCK.release()
    return dict(UPDATE)


def update_loop():
    time.sleep(5)
    while True:
        fetch_update()
        time.sleep(6 * 3600)


def restart_now():
    """Neue Version sofort starten: gleicher Weg wie beim App-Start (self_update kopiert + startet neu)."""
    logline("NEUSTART für das Update auf v%s" % UPDATE.get("version"))
    os.environ.pop("REELGEN_REEXEC", None)              # die neue Version darf fehlende Pakete nachinstallieren
    sys.stdout.flush()
    if RUN_AS_APP:
        self_update()                                    # findet pys/reelgen-x.y.py und ersetzt diesen Prozess
    f = os.path.join(HOME, "pys", "reelgen-%s.py" % UPDATE.get("version"))
    if os.path.isfile(f):
        os.execv(sys.executable, [sys.executable, f] + sys.argv[1:])


def idle_watch():
    """Als App: beendet sich von selbst, wenn 15 Minuten kein Browserfenster mehr offen ist."""
    while True:
        time.sleep(60)
        if time.time() - LAST_PING > 900 and not any(j.state == "running" for j in JOBS.values()):
            logline("Beendet (kein Fenster mehr offen)")
            os._exit(0)


def load_token():
    """Geheimes Token für die Oberfläche (bleibt gleich, damit offene Tabs nach einem Neustart weiter gehen)."""
    global TOKEN
    p = os.path.join(HOME, ".token")
    try:
        TOKEN = open(p, encoding="utf-8").read().strip()
    except OSError:
        TOKEN = ""
    if len(TOKEN) < 24:
        TOKEN = uuid.uuid4().hex + uuid.uuid4().hex
        with open(p, "w", encoding="utf-8") as f:
            f.write(TOKEN)
        try:
            os.chmod(p, 0o600)
        except OSError:
            pass


# ---------------------------------------------------------------- Eigenes Fenster (v1.9)
# Statt eines Browser-Tabs: ein richtiges Mac-Fenster (pywebview = WebKit wie Safari, aber ohne Tabs/Adressleiste).
# Fehlt pywebview, wird es im Hintergrund nachinstalliert; bis dahin öffnet sich Chrome/Edge/Brave im App-Modus
# (auch ohne Tabs), notfalls der normale Browser. In config.json: "window": "browser" = immer Browser.
CHROMIUMS = ["Google Chrome", "Microsoft Edge", "Brave Browser", "Chromium", "Vivaldi"]


def want_window():
    return sys.platform == "darwin" and load_json(CFG, {}).get("window", "app") != "browser" \
        and os.environ.get("REELGEN_BROWSER") != "1"


def webview_ready():
    try:
        __import__("webview")
        return True
    except Exception:
        return False


def install_webview_bg():
    def run():
        logline("Fenster-Modus: installiere pywebview im Hintergrund …")
        ok = pip_install(["pywebview"], ["--use-pep517"])
        logline("Fenster-Modus: pywebview %s – ab dem nächsten Start eigenes Fenster" % ("installiert" if ok else "NICHT installiert"))
    threading.Thread(target=run, daemon=True).start()


def open_browser_window(url):
    """Chromium-Browser im App-Modus (eigenes Fenster ohne Tabs), sonst normaler Browser."""
    if sys.platform == "darwin" and want_window():
        for name in CHROMIUMS:
            for base in ("/Applications", os.path.expanduser("~/Applications")):
                if os.path.isdir(os.path.join(base, name + ".app")):
                    try:
                        subprocess.Popen(["open", "-na", os.path.join(base, name + ".app"), "--args", "--app=" + url,
                                          "--window-size=1440,920"])
                        return
                    except OSError:
                        pass
    webbrowser.open(url)


def run_window(url, own_server):
    """Eigenes Fenster (läuft im Haupt-Thread). Fenster zu = Programm aus. False, wenn es nicht geht."""
    try:
        import webview
    except Exception:
        return False
    try:
        webview.settings["OPEN_EXTERNAL_LINKS_IN_BROWSER"] = True
    except Exception:
        pass
    try:
        win = webview.create_window("Reelation", url, width=1440, height=920, min_size=(1000, 680),
                                    background_color="#0b0d14", text_select=True)
        if own_server:
            # v2.0: Fenster zu = Prozess sofort weg. Vorher lief Python fensterlos weiter (Cocoa beendet die App nicht
            # mit dem letzten Fenster) → macOS hat beim nächsten Öffnen nur den unsichtbaren Prozess aktiviert.
            def closing():
                if any(j.state == "running" for j in JOBS.values()) and not ask_quit():
                    return False                          # weiter rendern, Fenster bleibt offen
            def closed():
                logline("BEENDET (Fenster geschlossen)")
                os._exit(0)
            win.events.closing += closing
            win.events.closed += closed
        store = os.path.join(HOME, "fenster")
        os.makedirs(store, exist_ok=True)
        def icon():
            try:                                          # Dock-Symbol: unser Icon statt der Python-Rakete
                from AppKit import NSApplication, NSImage
                ic = os.path.join(bundle_arg() or "", "icon.icns")
                from PyObjCTools import AppHelper
                if os.path.isfile(ic):
                    AppHelper.callAfter(lambda: NSApplication.sharedApplication().setApplicationIconImage_(
                        NSImage.alloc().initWithContentsOfFile_(ic)))
                def front():                              # normales Programm mit Dock + Menü, Fenster nach vorn
                    app = NSApplication.sharedApplication()
                    app.setActivationPolicy_(0)
                    app.activateIgnoringOtherApps_(True)
                AppHelper.callAfter(front)
            except Exception:
                pass
        webview.start(icon, private_mode=False, storage_path=store)
    except Exception as e:
        logline("Eigenes Fenster ging nicht (%r) → Browser" % e)
        return False
    if own_server:
        if any(j.state == "running" for j in JOBS.values()):
            logline("Fenster zu – warte, bis der laufende Job fertig ist")
            while any(j.state == "running" for j in JOBS.values()):
                time.sleep(2)
        logline("BEENDET (Fenster geschlossen)")
        os._exit(0)
    return True


def ask_quit():
    """Mac-Dialog beim Schließen, wenn noch gerendert wird. True = trotzdem beenden."""
    try:
        r = subprocess.run(["osascript", "-e", 'display dialog "Es wird gerade noch gerendert. Wenn du jetzt schließt, '
                            'ist das Video weg." buttons {"Weiter rendern", "Beenden"} default button 1 '
                            'with title "Reelation"'], capture_output=True, text=True, timeout=300)
        return "Beenden" in r.stdout
    except Exception:
        return True


def show_ui(url, own_server=True):
    """Oberfläche öffnen: eigenes Fenster, sonst Browser. Blockiert im Fenster-Modus bis zum Schließen."""
    if want_window():
        if webview_ready():
            if run_window(url, own_server):
                return
        else:
            install_webview_bg()
    threading.Timer(0.8 if own_server else 0, lambda: open_browser_window(url)).start()


def stop_old_server():
    """Läuft noch eine ältere Version (z. B. offener Tab von gestern)? Dann sauber beenden, damit die neue starten kann.
    Gibt die Version des laufenden Servers zurück (oder "")."""
    try:
        with urllib.request.urlopen("http://127.0.0.1:%d/api/ping" % PORT, timeout=3) as r:
            v = json.loads(r.read().decode() or "{}").get("version", "")
    except Exception:
        return ""
    if v and vtuple(v) < vtuple(VERSION):
        try:
            tok = open(os.path.join(HOME, ".token"), encoding="utf-8").read().strip()
            req = urllib.request.Request("http://127.0.0.1:%d/api/quit" % PORT, data=b"{}", method="POST",
                                         headers={"X-RG-Token": tok, "Content-Type": "application/json", "Host": "localhost"})
            urllib.request.urlopen(req, timeout=3).read()
            logline("Alte Version v%s lief noch – beendet, starte v%s" % (v, VERSION))
        except Exception as e:
            logline("Alte Version v%s ließ sich nicht beenden: %r" % (v, e))
    return v


def main():
    if "--build-app" in sys.argv:
        i = sys.argv.index("--build-app")
        out = sys.argv[i + 1] if i + 1 < len(sys.argv) else "."
        print("App gebaut: %s" % write_app_bundle(os.path.join(out, APP_NAME)))
        return
    if "--install" in sys.argv:
        for d in (HOME, TMP):
            os.makedirs(d, exist_ok=True)
        print("Installiert: %s\nAb jetzt startest du Reelation aus „Programme“." % install_app())
        subprocess.run(["open", installed_app()])
        return
    if RUN_AS_APP:
        try:
            self_update()
        except Exception as e:
            logline("Update-Prüfung fehlgeschlagen: %r" % e)
    else:
        # Neuere Version aus dem Terminal gestartet → installierte App gleich mit aktualisieren
        try:
            appf = os.path.join(APP_DIR, "reelgen.py")
            if installed_app() and os.path.isfile(appf) and vtuple(VERSION) > vtuple(file_version(appf)):
                install_app()
                logline("App auf v%s aktualisiert" % VERSION)
        except Exception as e:
            logline("App-Aktualisierung fehlgeschlagen: %r" % e)
    ensure_deps()
    for d in (HOME, CLIPS, OUT, TMP, SONGS):
        os.makedirs(d, exist_ok=True)
    load_token()
    url = "http://localhost:%d" % PORT
    srv = None
    for attempt in range(6):
        try:
            srv = ThreadingHTTPServer(("127.0.0.1", PORT), H)
            break
        except OSError:
            if attempt == 0:
                v = stop_old_server()
                if v and vtuple(v) >= vtuple(VERSION):
                    break                                  # gleiche/neuere Version läuft schon → nur Fenster öffnen
            time.sleep(0.7)
    if srv is None:
        print("Reelation läuft schon. Öffne %s" % url)
        logline("Läuft schon – öffne nur das Fenster")
        show_ui(url, own_server=False)
        return
    logline("START v%s%s" % (VERSION, " (App)" if RUN_AS_APP else ""))
    print("\n  Reelation v%s läuft: %s\n  Videos: %s\n  Beenden: Ctrl+C\n" % (VERSION, url, OUT))
    if RUN_AS_APP:      # Sicherheitsnetz: ohne offenes Fenster (kein /api/ping) nach 15 min von selbst beenden
        threading.Thread(target=idle_watch, daemon=True).start()
    if RUN_AS_APP or os.environ.get("REELGEN_UPDATE_URL"):
        threading.Thread(target=update_loop, daemon=True).start()   # Updates von GitHub (im Terminal nur zum Testen)
    if os.environ.get("REELGEN_NO_CLIP") != "1":
        clip_start(logline)                               # Bild-KI im Hintergrund (nur mit PyTorch)
    threading.Timer(8.0, lambda: cleanup_files()).start()   # v2.18: alte, nicht gesendete Videos + Zwischendateien weg
    threading.Timer(12.0, fonts_prefetch).start()        # v2.26: Schriften der Profile schon mal laden (sonst wartet die erste Vorschau)
    threading.Thread(target=own_watch, daemon=True).start()  # v2.21: Ordner Reel-Clips beobachten
    threading.Thread(target=tune_loop, daemon=True).start()  # v2.34: Erkennung testet sich selbst an deinen Korrekturen
    if want_window() and webview_ready():
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        show_ui(url)                                      # blockiert, bis das Fenster zu ist
        if not RUN_AS_APP:
            return
    else:
        show_ui(url)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")


def crash_dialog(e):
    """Als App gibt es kein Terminal: Fehler beim Start als Mac-Dialog zeigen statt still nichts zu tun."""
    msg = ("Reelation konnte nicht starten:\n%s\n\nDetails stehen in ~/ReelGenerator/app.log – "
           "schick die Datei gern an Claude." % str(e)[:300]).replace('"', "'").replace("\\", "/")
    try:
        subprocess.run(["osascript", "-e", 'display dialog "%s" buttons {"OK"} default button 1 with title "Reelation"' % msg],
                       timeout=120)
    except Exception:
        pass


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        try:
            logline("STARTFEHLER: %r" % e)
        except Exception:
            pass
        if RUN_AS_APP and sys.platform == "darwin":
            crash_dialog(e)
        raise
