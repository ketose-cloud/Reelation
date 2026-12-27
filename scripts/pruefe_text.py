#!/usr/bin/env python3
"""Prüft vor jedem Ausliefern, dass der Text wirklich im fertigen Video steht.

Brennt jeden Text-Stil mit jeder Anzeige in mehreren Formaten in ein graues Video und zählt im Ergebnis die Schrift-Pixel, Bild für Bild.
Anlass: v2.66 bis v2.84 ließen bei „Kopierer“ + „Tippen“ den ganzen Text weg, das Log meldete trotzdem „16 Textzeilen eingeblendet“.

    python3 scripts/pruefe_text.py                    alles (einige Minuten)
    python3 scripts/pruefe_text.py --look copy,film   nur diese Stile
    python3 scripts/pruefe_text.py --datei alt.py     eine andere Programm-Datei prüfen
"""
import argparse
import importlib.util
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ap = argparse.ArgumentParser()
ap.add_argument("--datei", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src", "reelgen.py"))
ap.add_argument("--look", default="")
ap.add_argument("--anim", default="")
ap.add_argument("--fmt", default="1080x1920,1350x1080,1920x1080")
ap.add_argument("--home", default=os.path.join(tempfile.gettempdir(), "rg-pruefe-text"), help="Test-Ordner (Schriften bleiben dort liegen)")
arg = ap.parse_args()
os.environ["HOME"] = arg.home                             # nie die echten Daten anfassen
os.makedirs(arg.home, exist_ok=True)
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("reelgen_pruefung", arg.datei)
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
import numpy as np  # noqa: E402

rg.FFMPEG = rg.FFMPEG or "ffmpeg"
for d in (rg.TMP, rg.OUT):
    os.makedirs(d, exist_ok=True)
FPS, DAUER = 30, 4.6
# verschieden breite Zeilen (der Fehler hing an der Breite), eine ganz kurze, zwei zusammen – jeweils mit Wortzeiten; Texte aus Gabriels Bericht vom 27.12.
ZEILEN = [("Frei wie die Vögel", 0.1, 0.9, [0.1, 0.25, 0.4, 0.5], None), ("Frei wie der Wind", 0.9, 1.6, [0.9, 1.0, 1.15, 1.3], None),
          ("ja", 1.6, 2.0, [1.6], None), ("Saint Laurent an meine Sack", 2.0, 3.0, [2.0, 2.2, 2.4, 2.5, 2.7], None),
          ("Macht das immer noch", 3.0, 3.7, None, None), ("Frei wie / der Wind", 3.7, 4.5, [3.7, 3.85, 4.1, 4.25], 4.1)]


def quelle(W, H, ordner):
    p = os.path.join(ordner, "grau_%dx%d.mp4" % (W, H))
    subprocess.run([rg.FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=0x6e6e6e:s=%dx%d:r=%d:d=%s" % (W, H, FPS, DAUER),
                    "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p", p], check=True)
    return p


def tinte(p, W, H):
    """Anteil Schrift je Bild (Abweichung vom Grau)."""
    w, h = W // 4, H // 4
    r = subprocess.run([rg.FFMPEG, "-v", "error", "-i", p, "-vf", "scale=%d:%d:flags=area,format=gray" % (w, h), "-f", "rawvideo", "-"],
                       stdout=subprocess.PIPE, check=True)
    a = np.frombuffer(r.stdout, np.uint8).reshape(-1, h, w).astype(np.int16)
    grund = int(np.median(a[0]))
    return (np.abs(a - grund) > 25).mean(axis=(1, 2)) * 1000


def brennen(src, W, H, look, anim, ordner):
    dst = os.path.join(ordner, "%s_%s_%dx%d.mp4" % (look, anim, W, H))
    st = {"look": look, "anim": anim, "color": "auto", "size": 1, "contrast": "auto", "upper": True,
          "pos": "untertitel" if look.startswith("film") else "mitte"}
    info = rg.burn_captions(src, dst, ZEILEN, st, W, H, 1)
    if info.get("einfach") or info.get("ersatz") or info.get("fehlt"):       # das Sicherheitsnetz der App darf den Fehler hier nicht verdecken
        raise RuntimeError("Sicherheitsnetz hat angeschlagen: %r" % info)
    return tinte(dst, W, H), dst


def pruefen(job):
    src, W, H, look, anims, ordner = job
    aus, soll = [], None
    for anim in ["aus"] + [a for a in anims if a != "aus"]:
        wo = "%-9s %-8s %dx%d" % (look, anim, W, H)
        try:
            t, dst = brennen(src, W, H, look, anim, ordner)
        except Exception as e:  # noqa
            aus.append("%s  Absturz: %r" % (wo, e))
            continue
        os.remove(dst)
        if abs(len(t) - DAUER * FPS) > 1:
            aus.append("%s  Länge falsch: %d Bilder" % (wo, len(t)))
        # Schrift am Ende jeder Zeile (dort steht sie ganz da) – bei „aus“ muss überhaupt welche da sein, sonst etwa so viel wie bei „aus“
        ende = [float(np.max(t[max(0, int(z[2] * FPS) - 4):int(z[2] * FPS) - 1], initial=0)) for z in ZEILEN]
        if anim == "aus":
            soll = ende
        for z, ist, s in zip(ZEILEN, ende, soll or ende):
            if ist < 0.04 or ist < 0.6 * s:              # 0,04 = ein „ja“ im feinsten Untertitel hat rund 0,1; ohne Text ist es 0
                aus.append("%s  „%s“ fehlt: %.1f statt %.1f Promille Schrift" % (wo, z[0], ist, s))
    return aus


def main():
    looks = [x for x in arg.look.split(",") if x] or list(rg.CAP_PROF)
    anims = [x for x in arg.anim.split(",") if x] or list(rg.CAP_ANIMS)
    fmts = [tuple(int(x) for x in f.split("x")) for f in arg.fmt.split(",")]
    for k in looks:                                       # Schriften vorab, sonst laden mehrere dieselbe Datei
        for s in ("font", "font2"):
            if rg.CAP_PROF[k].get(s):
                rg.font_path(rg.CAP_PROF[k][s])
    with tempfile.TemporaryDirectory() as ordner:
        jobs = [(quelle(W, H, ordner), W, H, k, anims, ordner) for W, H in fmts for k in looks]
        with ThreadPoolExecutor(max(2, os.cpu_count() or 2)) as ex:
            fehler = [z for r in ex.map(pruefen, jobs) for z in r]
    print("v%s: %d Kombinationen geprüft, %d Fehler" % (rg.VERSION, len(jobs) * len(set(anims) | {"aus"}), len(fehler)))
    print("\n".join(fehler))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
