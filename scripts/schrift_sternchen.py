#!/usr/bin/env python3
"""Baut schriften/ReelationGotisch.ttf für den Text-Stil „Sternchen“: gotische Pixel-Schrift und dazu kleine Symbole als eigene Zeichen (v2.92).

Vorlage war Gabriels Bild vom 28.12. („normalize glazing / real / fucking talent“). v2.90 baute es nahe am Bild nach (EB Garamond, Sterne fest in den
Buchstaben, Datei ReelationSternchen.ttf). Sein Wunsch danach: nicht 1:1, gotischer, mehr Symbole als Sternchen, und nur die Symbole flackern leicht.
Buchstaben: New Rocker (OFL), etwas schmaler, auf ein grobes Raster gesetzt. Symbole liegen ab U+E000 im selben Raster, Mitte auf dem Nullpunkt:
gerade Nummer = Symbol, ungerade = sein Hof (gefüllt, ein Pixel größer; dort weicht der Buchstabe zurück). Wo sie sitzen, rechnet 63_satz.py aus.

    pip install fonttools pillow numpy
    python3 scripts/schrift_sternchen.py NewRocker-Regular.ttf
"""
import os
import sys

import numpy as np
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen
from PIL import Image, ImageDraw, ImageFont

ZIEL = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "schriften", "ReelationGotisch.ttf")
RASTER = 42              # Pixel je Geviert
SCHMAL = 0.82            # Breite gegenüber New Rocker
P = 24                   # Einheiten je Pixel
UPM = RASTER * P
FASE = 0.3               # Ecken der Pixel leicht abgeschrägt (Anteil eines Pixels)
RAND, GRUND = 20, 60     # Platz um den Buchstaben, Zeile der Grundlinie im Raster

# Reihenfolge = Nummer in der Schrift, muss zu ZIER in 62_schriften.py passen
SYMBOLE = [
    ("stern", [".....#.....",
               ".....#.....",
               "....###....",
               "...##.##...",
               "####...####",
               "...##.##...",
               "....###....",
               ".....#.....",
               ".....#....."]),
    ("funke", ["...#...",
               "...#...",
               "..###..",
               "#######",
               "..###..",
               "...#...",
               "...#..."]),
    ("kreuz", ["....#....",
               "...###...",
               "....#....",
               ".#..#..#.",
               "#########",
               ".#..#..#.",
               "....#....",
               "....#....",
               "....#....",
               "...###...",
               "....#...."]),
    ("mond", ["...###..",
              ".###....",
              "###.....",
              "###.....",
              "###.....",
              "####...#",
              ".#######",
              "..#####."]),
    ("herz", [".###.###.",
              "##.###.##",
              "#...#...#",
              "#.......#",
              "##.....##",
              ".##...##.",
              "..##.##..",
              "...###...",
              "....#...."]),
    ("fledermaus", ["#....#.#....#",
                    "##...###...##",
                    "#############",
                    "#############",
                    ".##.#####.##.",
                    ".#...###...#.",
                    "......#......"]),
    ("falter", ["##.......##",
                "####.#.####",
                "#.##.#.##.#",
                "##.#####.##",
                ".####.####.",
                "..#######..",
                ".##.#.#.##.",
                ".####.####.",
                "..##...##.."]),
    ("raute", ["..#..",
               ".###.",
               "##.##",
               ".###.",
               "..#.."]),
]
ZEICHEN = [chr(c) for c in list(range(0x20, 0x7f)) + list(range(0xa0, 0x180)) if c != 0xad] + list("ȘșȚțẞ–—‘’‚“”„†•…‹›€™−")


def symbol(form):
    """Symbol und sein Hof als Pixelbilder, Mitte bei (RAND, GRUND)."""
    h, w = len(form), len(form[0])
    bild = np.zeros((90, 2 * RAND + w), bool)
    bild[GRUND - h // 2 - 1:GRUND - h // 2 - 1 + h, RAND - w // 2:RAND - w // 2 + w] = [[z == "#" for z in zeile] for zeile in form]
    hof = np.logical_or.reduce([np.roll(bild, (y, x), (0, 1)) for y, x in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0))])
    aussen = np.zeros_like(hof)                          # was von außen erreichbar ist, gehört nicht zum Hof
    aussen[0] = True
    while True:
        n = np.logical_or.reduce([np.roll(aussen, (y, x), (0, 1)) for y, x in ((0, 0), (0, 1), (0, -1), (1, 0), (-1, 0))]) & ~hof
        n[0] = True
        if (n == aussen).all():
            return bild, ~aussen
        aussen = n


def pixel(font, z):
    """Buchstabe grob gerastert, Grundlinie bei GRUND, Nullpunkt bei x = RAND. Achtfach gerechnet und je Kästchen gemittelt."""
    f = 8
    breit = int(font.getlength(z) / f) + 2 * RAND + 8
    im = Image.new("L", (breit * f, 90 * f), 0)
    ImageDraw.Draw(im).text((RAND * f, GRUND * f), z, font=font, fill=255, anchor="ls")
    im = im.resize((int(breit * SCHMAL) * f, 90 * f), Image.LANCZOS)      # erst schmaler, dann rastern
    a = np.asarray(im.resize((im.width // f, 90), Image.BOX))
    bild = np.zeros((90, a.shape[1] + 2 * RAND), bool)
    dx = RAND - int(round(RAND * SCHMAL))
    bild[:, dx:dx + a.shape[1]] = a > 110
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
    glyphen, breiten, karte = {".notdef": TTGlyphPen(None).glyph()}, {".notdef": 300}, {}
    leer = font.getmask("\U0010ffff").getbbox()
    for z in ZEICHEN:
        if z not in "\u00a0 " and font.getmask(z).getbbox() == leer and font.getlength(z) == font.getlength("\U0010ffff"):
            continue                                     # kennt New Rocker nicht
        bild = pixel(font, z)
        n = "u%04X" % ord(z)
        glyphen[n], karte[ord(z)] = glyphe(bild), n
        breiten[n] = max(3, int(round(font.getlength(z) / 8 * SCHMAL))) * P
    for k, (_, form) in enumerate(SYMBOLE):
        for j, bild in enumerate(symbol(form)):
            n = "u%04X" % (0xE000 + 2 * k + j)
            glyphen[n], karte[0xE000 + 2 * k + j], breiten[n] = glyphe(bild), n, 0
    fb = FontBuilder(UPM, isTTF=True)
    fb.setupGlyphOrder(list(glyphen))
    fb.setupCharacterMap(karte)
    fb.setupGlyf(glyphen)
    fb.setupHorizontalMetrics({n: (b, getattr(glyphen[n], "xMin", 0) or 0) for n, b in breiten.items()})
    fb.setupHorizontalHeader(ascent=1000, descent=-300)
    fb.setupNameTable({"familyName": "Reelation Gotisch", "styleName": "Regular", "version": "Version 1.0",
                       "copyright": "Based on New Rocker, Copyright (c) 2011, Pablo Impallari, Brenda Gallo, Rodrigo Fuenzalida",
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
