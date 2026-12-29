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
    "cormoranti": ("Cormorant Garamond Italic", "ofl/cormorantgaramond/CormorantGaramond-Italic[wght].ttf", 1.0, 600, 1.0),   # v2.73: feine Kursive
    "garamondi": ("EB Garamond Italic", "ofl/ebgaramond/EBGaramond-Italic[wght].ttf", 1.0, 500, 1.0),
    "arimob":  ("Arimo Bold", "ofl/arimo/Arimo[wght].ttf", 1.0, 660, 1.0),              # v2.54 Kassette
    "manrope": ("Manrope", "ofl/manrope/Manrope[wght].ttf", 1.0, 500, 1.0),
    "courier": ("Courier Prime", "ofl/courierprime/CourierPrime-Bold.ttf", 1.0, 0, 1.0),
    "doto":    ("Doto", "ofl/doto/Doto[ROND,wght].ttf", 1.0, {"Weight": 900, "Roundness": 100}, 1.0),   # Punktmatrix
    # v2.44 Collage (TikTok-Beispiele 19.12.): schmale Grotesk, gestreckt + eine breite für gedehnte Wörter („waaaater.“)
    "archivon": ("Archivo Narrow", "ofl/archivo/Archivo[wdth,wght].ttf", 1.0, {"Weight": 560, "Width": 62}, 1.0),
    "jbmono":  ("JetBrains Mono", "ofl/jetbrainsmono/JetBrainsMono[wght].ttf", 1.0, 0, 1.0),               # v2.68 Beschriftung im Tech-Video
    "geist":   ("Geist", "ofl/geist/Geist[wght].ttf", 1.0, 500, 1.0),                                      # v2.72 Tech-Video
    "geistmono": ("Geist Mono", "ofl/geistmono/GeistMono[wght].ttf", 1.0, 400, 1.0),
    # v2.67 Untereinander (Beispielbild 25.12. „the time will pass …“): die Schrift aus dem TikTok-Editor selbst
    "tiktok":  ("TikTok Sans", "ofl/tiktoksans/TikTokSans[opsz,slnt,wdth,wght].ttf", 1.0, {"Weight": 600, "Width": 100, "Optical size": 36}, 1.0),
    # v2.93 Sternchen, gotisch: eigene Pixel-Schrift samt Symbolen (ab U+E000), gebaut mit scripts/schrift_sternchen.py, liegt in diesem Repo
    "stern":   ("Reelation Gotisch", "schriften/ReelationGotisch.ttf", 1.0, 0, 1.0),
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
             "crt", "plakat", "sticker", "gotik", "mix", "digital", "fill", "streu", "turm", "stern", "film", "filmgelb", "filmfein", "filmclean", "filmbox", "filmmono", "filmvhs")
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
    "filmfein": {"font": "cormoranti", "case": "keep", "per": (12, 66), "maxw": 0.9, "cap": 0.056, "gap": 0.12, "minref": True, "align": "center", "fx": "sub", "maxl": 2},
    "filmgelb": {"font": "garamondi", "case": "keep", "per": (12, 66), "maxw": 0.9, "cap": 0.047, "gap": 0.16, "minref": True, "align": "center", "fx": "sub", "maxl": 2},
    "filmclean": {"font": "manrope", "case": "keep", "per": (6, 34), "maxw": 0.8, "cap": 0.04, "gap": 0.22, "minref": True, "align": "left", "fx": "sub", "maxl": 2},
    # v2.28 – „alle sehen gleich aus“: zwei klar andere dazu – Kasten (wie YouTube/Doku) und Schreibmaschine
    "filmbox": {"font": "arimosub", "case": "keep", "per": (8, 42), "maxw": 0.84, "cap": 0.04, "gap": 0.42, "minref": True, "align": "center", "fx": "box", "maxl": 2, "pad": 1.05},
    "filmmono": {"font": "courier", "case": "keep", "per": (7, 38), "maxw": 0.84, "cap": 0.042, "gap": 0.24, "minref": True, "align": "center", "fx": "sub", "maxl": 2},
    # v2.54 – Beispielbild 25.12. („Maybe I should take a week …“, Magenta von einer ausgeleierten Kassette): „hätte ich sehr, sehr gerne als Untertitel“
    "filmvhs": {"font": "arimob", "case": "keep", "per": (10, 43), "maxw": 0.9, "cap": 0.052, "gap": 0.3, "minref": True, "align": "center", "fx": "tape", "maxl": 2, "pad": 1.1},
    "digital": {"font": "doto", "case": "upper", "per": (3, 12), "maxw": 0.72, "cap": 0.11, "gap": 0.3, "align": "center", "fx": "led"},
    # v2.67 Untereinander: ein Wort je Zeile als schmale Säule, klein geschrieben, blassgelb und flach (cap = Größe nach der kurzen Bildseite)
    "turm":    {"font": "tiktok", "case": "lower", "per": (1, 16), "maxw": 0.8, "cap": 0.0795, "gap": 0.27, "align": "center", "fx": "flach", "solo": True},
    # v2.90/v2.93 Sternchen: gotische Pixel-Schrift, an den Spitzen kleine Symbole, die flackern (zier), kurze Reihen (v3.4 dicht untereinander, vorher 0,42)
    "stern":   {"font": "stern", "case": "lower", "per": (3, 14), "maxw": 0.76, "cap": 0.165, "gap": 0.12, "align": "center", "fx": "stern", "hoch": 0.75, "zier": True},
    # v2.38 Vollschreiben: eigener Satz in burn_fill/fill_image – der Eintrag hier nur, damit Vorschau/Prüfungen den Stil kennen
    "fill":    {"font": "arimosub", "case": "keep", "per": (3, 16), "maxw": 0.93, "cap": 0.2, "gap": 0.13, "align": "justify", "fx": "soft"},
    "streu":   {"font": "archivon", "font2": "archivow", "case": "keep", "per": (3, 16), "maxw": 0.9, "cap": 0.2, "gap": 0.13,
                "align": "center", "fx": "soft"},   # v2.44 Collage: eigener Weg (burn_streu), Eintrag nur für Vorschau/Schriften
}
CAP_NEW = {k: v["font"] for k, v in CAP_PROF.items()}
CAP_BOIL = {"copy": (3, 0.125), "gotik": (3, 0.2), "filmvhs": (6, 0.1)}   # v2.38: (Varianten, Sekunden je Bild) – lebendige Kopie / flimmernde Abnutzung
CAP_FLIMMER = {"stern": (12, 0.1)}                 # v2.93: (Bilder, Sekunden je Bild) – nur die Symbole flackern, auch während die Wörter noch kommen
ZIER = ("stern", "funke", "kreuz", "mond", "herz", "fledermaus", "falter", "raute")      # Nummer in der Schrift, siehe scripts/schrift_sternchen.py
ZIER_RASTER = 42                                  # so groß gesetzt ist ein Pixel der Schrift genau ein Bildpunkt
CAP_AUTO = ("#f4f4f0", "#111111")                 # v2.15 Farbe „Auto“: Weiß oder Schwarz je Zeile
CAP_AUTO_LOOK = {"crt": ("#6cf3ff", "#111111"), "sticker": ("#f4f4f0",), "film": ("#f4f4f0",),
                 "filmgelb": ("#f5d142",), "filmfein": ("#fbf8f1",), "filmclean": ("#f4f4f0",), "filmbox": ("#f4f4f0",), "filmmono": ("#f1e8d6",), "filmvhs": ("#bb20a0",), "turm": ("#fdf7b8",), "stern": ("#f4f4f0",)}   # Röhre leuchtet cyan, Sticker ist immer lesbar
CAP_ACCENT = "#ff2a3a"                            # Mix: rote Schreibschrift (wie „Destiny“, „Girls Don't Cry“)
# v2.37 – „Mix ist kacke, dass es immer die gleiche Farbe ist – so 4 Farben wählen“: Farbe der Schreibschrift (style.acc), „wechsel“ = je Zeile eine
CAP_ACCENTS = {"rot": "#ff2a3a", "pink": "#ff3cf0", "gelb": "#ffd400", "cyan": "#3fe0ff"}
CAP_ANIMS = ("aus", "flacker", "wort", "mit", "tippen", "pop")


_FONT_LOCKS = {}


def font_path(key):
    """Pfad der Schriftdatei, beim ersten Mal wird sie geladen. v2.93: je Datei nur einer – sonst liest ein zweiter Auftrag die halbe Datei."""
    with _FONT_LOCKS.setdefault(FONTS.get(key, FONTS["anton"])[1], threading.Lock()):
        return _font_laden(key)


def _font_laden(key):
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
    basen = ("https://raw.githubusercontent.com/google/fonts/main/", "https://github.com/google/fonts/raw/main/")
    if rel.startswith("schriften/"):                     # eigene Schrift: aus dem Repo der App, beim Entwickeln gleich vom Ordner daneben
        basen = ("https://raw.githubusercontent.com/ketose-cloud/Reelation/main/", "https://github.com/ketose-cloud/Reelation/raw/main/")
        lokal = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), rel)
        if os.path.isfile(lokal):
            shutil.copyfile(lokal, dst)
            return dst
    for base in basen:
        try:
            return download(base + urllib.parse.quote(rel), dst)
        except Exception as e:
            logline("Schrift %s nicht ladbar über %s: %r" % (name, base, e))
    for f in FONT_FALLBACK:
        if os.path.isfile(f):
            return f
    raise UserError("Schrift „%s“ konnte nicht geladen werden (Internet?)." % name)
