#!/usr/bin/env python3
"""Baut schriften/ReelationSternchen.ttf: eine Pixel-Serifenschrift mit kleinen Sternchen an den Buchstaben (v2.90).

Vorlage ist Gabriels Bild vom 28.12. („normalize glazing / real / fucking talent“). Die Schrift darauf war nirgends zu finden, deshalb eine eigene:
EB Garamond (OFL) schmal und fett auf ein grobes Raster gesetzt, dazu je Buchstabe feste Sterne mit offener Mitte. Wo und wie groß sie sitzen, ist
für die Buchstaben aus dem Bild dort abgemessen, für die übrigen passend ergänzt. Die App lädt die fertige Datei aus diesem Repo (FONTS „stern“).

    pip install fonttools pillow numpy
    python3 scripts/schrift_sternchen.py EBGaramond[wght].ttf
"""
import os
import sys
import unicodedata

import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image, ImageDraw, ImageFont

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "schriften", "ReelationSternchen.ttf")
RASTER = 45              # Pixel je Geviert – die kleinen Buchstaben sind 18 Pixel hoch
SCHMAL = 0.63            # Breite gegenüber EB Garamond
STAUCH = 0.8             # Oberlängen der kleinen Buchstaben kürzer, im Bild ragt das „l“ nur wenig hinaus
P = 22                   # Einheiten je Pixel
UPM = RASTER * P
FASE = 0.3               # Ecken der Pixel leicht abgeschrägt (Anteil eines Pixels), im Bild sind sie auch nicht ganz hart
RAND, GRUND = 20, 60     # Platz um den Buchstaben, Zeile der Grundlinie im Raster

# „#“ = Schrift, „o“ = ausgestanzt (offene Mitte), „.“ = unverändert
STERNE = {
    "gross": [".....#......",
              "....###.....",
              "...##o##....",
              "####ooo###..",
              "###ooooo####",
              "..##ooo##...",
              "...##o##....",
              "....###.....",
              ".....#......"],
    "mittel": ["....#.....",
               "...###....",
               "###oo###..",
               "##oooo####",
               "..#oo##...",
               "...###....",
               "....#....."],
    "klein": ["....#....",
              "...###...",
              "###oo####",
              "..####...",
              "....#...."],
    "punkt": ["..#..",
              ".###.",
              "#####",
              ".###.",
              "..#.."],
}
# Buchstabe → [(Stern, x ab linker Kante, y über der Grundlinie)] = Mitte des Sterns, gemessen bei 20 Pixel hohen Buchstaben
ORTE = {
    # aus dem Bild abgemessen
    "n": [("gross", 6, 27), ("mittel", 9, 8)], "o": [("klein", 5, 21)], "r": [("mittel", 5, 6)], "m": [("mittel", 5, 6)],
    "a": [("mittel", 3, 14)], "l": [("klein", 7, 22)], "i": [("gross", 4, -3)], "z": [("gross", 8, 22)], "e": [("gross", 8, 21)],
    "g": [("gross", 10, 22)], "f": [("mittel", 3, 5)], "u": [("gross", 4, 11)], "c": [("klein", 6, 23)], "k": [("mittel", 4, 9)], "t": [("klein", 4, 23)],
    # ergänzt
    "b": [("gross", 10, 24)], "d": [("klein", 6, 23), ("mittel", 3, 6)], "h": [("klein", 8, 24), ("mittel", 9, 7)], "j": [("klein", 4, 9)],
    "p": [("mittel", 4, 4), ("klein", 11, 22)], "q": [("gross", 7, 22)], "s": [("mittel", 9, 20)], "v": [("gross", 8, -1)],
    "w": [("mittel", 6, 1), ("klein", 17, 21)], "x": [("mittel", 7, 10)], "y": [("mittel", 12, 20)], "ß": [("mittel", 4, 7)],
    "A": [("gross", 9, 31)], "B": [("mittel", 5, 8)], "C": [("gross", 13, 30)], "D": [("mittel", 5, 9)], "E": [("gross", 14, 31)], "F": [("mittel", 5, 8)],
    "G": [("gross", 11, 31)], "H": [("mittel", 5, 9), ("klein", 19, 31)], "I": [("gross", 5, -2)], "J": [("klein", 6, 31)], "K": [("mittel", 5, 9)],
    "L": [("gross", 6, 31)], "M": [("mittel", 5, 8), ("klein", 21, 31)], "N": [("gross", 6, 31)], "O": [("gross", 9, 31)], "P": [("mittel", 5, 7)],
    "Q": [("gross", 9, 31)], "R": [("gross", 9, 31), ("mittel", 5, 7)], "S": [("mittel", 11, 28)], "T": [("gross", 10, -1)], "U": [("gross", 5, 17)],
    "V": [("gross", 12, 0)], "W": [("mittel", 9, 1), ("klein", 23, 31)], "X": [("mittel", 11, 15)], "Y": [("mittel", 11, 6)], "Z": [("gross", 9, 31)],
}
ZEICHEN = [chr(c) for c in list(range(0x20, 0x7f)) + list(range(0xa0, 0x180)) if c != 0xad] + list("ȘșȚțẞ–—‘’‚“”„†•…‹›€™−")


def stern(bild, art, x, y):
    """Setzt einen Stern in das Pixelbild (True = Schrift), Mitte bei (x, y)."""
    form = STERNE[art]
    h, w = len(form), len(form[0])
    for j, zeile in enumerate(form):
        for i, z in enumerate(zeile):
            if z != ".":
                bild[GRUND - 1 - y - h // 2 + j, x - w // 2 + i] = z == "#"


def pixel(font, z):
    """Buchstabe grob gerastert, Grundlinie bei GRUND, Nullpunkt bei x = RAND. Achtfach gerechnet und je Kästchen gemittelt."""
    f = 8
    breit = int(font.getlength(z) / f) + 2 * RAND + 8
    im = Image.new("L", (breit * f, 90 * f), 0)
    ImageDraw.Draw(im).text((RAND * f, GRUND * f), z, font=font, fill=255, anchor="ls")
    im = im.resize((int(breit * SCHMAL) * f, 90 * f), Image.LANCZOS)      # erst schmaler, dann rastern
    if z.islower():                                      # alles über der Höhe des „x“ zusammenschieben
        xh = -font.getbbox("x", anchor="ls")[1]
        g, o = GRUND * f - xh, int(round((GRUND * f - xh) * STAUCH))
        kopf = im.crop((0, 0, im.width, g)).resize((im.width, o), Image.LANCZOS)
        im.paste(0, (0, 0, im.width, g))
        im.paste(kopf, (0, g - o))
    a = np.asarray(im.resize((im.width // f, 90), Image.BOX))
    bild = np.zeros((90, a.shape[1] + 2 * RAND), bool)
    dx = RAND - int(round(RAND * SCHMAL))
    bild[:, dx:dx + a.shape[1]] = a > 105
    b = np.pad(bild, 1)
    allein = sum(np.roll(b, (y, x), (0, 1)).astype(int) for y in (-1, 0, 1) for x in (-1, 0, 1))[1:-1, 1:-1] == 1
    bild[allein] = False                                 # einzelne Krümel
    return bild


def umrisse(bild):
    """Geschlossene Linien um die Pixel, innen und außen gegenläufig."""
    h, w = bild.shape
    b = np.pad(bild, 1)
    kanten = {}
    for y, x in zip(*np.nonzero(bild)):
        for nachbar, von, nach in ((b[y, x + 1], (x, y), (x + 1, y)), (b[y + 1, x + 2], (x + 1, y), (x + 1, y + 1)),
                                   (b[y + 2, x + 1], (x + 1, y + 1), (x, y + 1)), (b[y + 1, x], (x, y + 1), (x, y))):
            if not nachbar:
                kanten.setdefault(von, []).append(nach)
    out = []
    while kanten:
        start = p = next(iter(kanten))
        weg, richt = [], None
        while True:
            ziele = kanten[p]
            q = ziele[0]
            if len(ziele) > 1 and richt:                 # zwei Pixel berühren sich nur an der Ecke: verbinden
                q = next((z for z in ziele if (z[0] - p[0], z[1] - p[1]) == (richt[1], -richt[0])), q)
            ziele.remove(q)
            if not ziele:
                del kanten[p]
            neu = (q[0] - p[0], q[1] - p[1])
            if neu != richt:
                weg.append(p)
            p, richt = q, neu
            if p == start:
                break
        out.append(weg)
    return out


def glyphe(bild):
    pen = TTGlyphPen(None)
    for weg in umrisse(bild):
        pts = []
        for k, (x, y) in enumerate(weg):
            for nx, ny in (weg[k - 1], weg[(k + 1) % len(weg)]):
                n = abs(nx - x) + abs(ny - y)
                pts.append((round((x + (nx - x) / n * FASE - RAND) * P), round((GRUND - y - (ny - y) / n * FASE) * P)))
        pen.moveTo(pts[0])
        for q in pts[1:]:
            pen.lineTo(q)
        pen.closePath()
    return pen.glyph()


def bauen(quelle):
    font = ImageFont.truetype(quelle, RASTER * 8)
    font.set_variation_by_axes([720])
    glyphen, breiten, karte = {".notdef": TTGlyphPen(None).glyph()}, {".notdef": 300}, {}
    leer = font.getmask("\U0010ffff").getbbox()
    for z in ZEICHEN:
        if z not in "\u00a0 " and font.getmask(z).getbbox() == leer and font.getlength(z) == font.getlength("\U0010ffff"):
            continue                                     # kennt EB Garamond nicht
        teile = unicodedata.normalize("NFD", z)
        umlaut = z in "äöüÄÖÜ"
        bild = pixel(font, teile[0] if umlaut else z)
        sp = np.nonzero(bild.any(axis=0))[0]
        links = int(sp.min()) if len(sp) else RAND
        if umlaut:                                       # die Punkte selbst sind Sternchen, sonst nichts – muss man als ä lesen
            m, y = (links + int(sp.max())) // 2, 31 if z.isupper() else 22
            stern(bild, "punkt", m - 3, y)
            stern(bild, "punkt", m + 4, y)
        elif len(teile) == 1 or z in "çşÇŞ":
            for art, x, y in ORTE.get(teile[0], ()):
                stern(bild, art, links + round(x * RASTER / 50), round((y + (1 if y > 18 else 0)) * RASTER / 50))
        n = "u%04X" % ord(z)
        glyphen[n], karte[ord(z)] = glyphe(bild), n
        breiten[n] = max(3, int(round(font.getlength(z) / 8 * SCHMAL))) * P
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(list(glyphen))
    fb.setupCharacterMap(karte)
    fb.setupGlyf(glyphen)
    fb.setupHorizontalMetrics({n: (b, getattr(glyphen[n], "xMin", 0) or 0) for n, b in breiten.items()})
    fb.setupHorizontalHeader(ascent=1000, descent=-300)
    fb.setupNameTable({"familyName": "Reelation Sternchen", "styleName": "Regular", "version": "Version 1.0",
                       "copyright": "Based on EB Garamond, Copyright 2017 The EB Garamond Project Authors (https://github.com/octaviopardo/EBGaramond12)",
                       "licenseDescription": "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
                       "licenseInfoURL": "https://openfontlicense.org"})
    fb.setupOS2(sTypoAscender=1000, sTypoDescender=-300, usWinAscent=1050, usWinDescent=400)
    fb.setupPost()
    fb.font["head"].created = fb.font["head"].modified = 3850000000      # gleiche Eingabe = gleiche Datei
    fb.font.recalcTimestamp = False
    fb.save(ZIEL)
    print("%s: %d Zeichen, %d KB" % (os.path.normpath(ZIEL), len(karte), os.path.getsize(ZIEL) // 1024))


if __name__ == "__main__":
    bauen(sys.argv[1])
