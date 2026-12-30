#!/usr/bin/env python3
"""Baut die kleinen Beispielbilder für den Reiter „Effekte“ (beispiele/*.webp).

Seit v3.11 zeigen die Kacheln immer dieselben Beispiele, statt an jeder angetippten Stelle neu gerechnet zu werden. Gerechnet wird hier mit genau dem
Code, der auch das fertige Video macht. Nach jeder Änderung am Aussehen eines Effekts und für jeden neuen Effekt:

    python3 scripts/bauen.py
    python3 scripts/effekt_beispiele.py                    alle (einige Minuten)
    python3 scripts/effekt_beispiele.py --nur mosh,riss    nur diese
    python3 scripts/effekt_beispiele.py --blatt x.png      dazu ein Übersichtsbild zum Anschauen

Danach BEISPIEL_VER in src/teile/58_punkte.py hochzählen und nochmal bauen, sonst behalten installierte Apps ihre alten Bilder.
Name der Datei = Effekt (`leuchten`) bzw. Akzent (`punch`), wie pkWas() in 23_punkte.js. Clips: siehe beispiele/QUELLEN.txt."""
import argparse
import importlib.util
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
ap = argparse.ArgumentParser()
ap.add_argument("--nur", default="")
ap.add_argument("--blatt", default="")
ap.add_argument("--ziel", default=os.path.join(HIER, "..", "beispiele"))
ap.add_argument("--home", default=os.path.join(tempfile.gettempdir(), "rg-beispiele"), help="Test-Ordner (Clips und Modell bleiben dort liegen)")
arg = ap.parse_args()
os.environ["HOME"] = arg.home                             # nie die echten Daten anfassen
os.makedirs(arg.home, exist_ok=True)
sys.argv = sys.argv[:1]
spec = importlib.util.spec_from_file_location("reelgen_beispiele", os.path.join(HIER, "..", "src", "reelgen.py"))
rg = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rg)
import numpy as np  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

rg.FFMPEG = rg.FFMPEG or "ffmpeg"
os.makedirs(rg.TMP, exist_ok=True)
os.makedirs(arg.ziel, exist_ok=True)
W, H, w, h, KW, KH = 1080, 1350, 540, 676, 216, 270       # fertiges Video, kleine Fassung (wie punkt_mass()), Kachel
VON = "https://raw.githubusercontent.com/intel-iot-devkit/sample-videos/master/"
# (Datei, ab Sekunde, Bilder, Filter): erst die Frau vor der Wand, dann die Frau im Auto – verschiedene Farben, beide in Bewegung
CLIPS = [("head-pose-face-detection-female.mp4", 5.55, 45, "crop=345:432:210:0,eq=contrast=1.12:saturation=1.25"),
         ("driver-action-recognition.mp4", 410.6, 80, "crop=640:800:360:140,eq=gamma=1.25:saturation=1.1"),
         ("head-pose-face-detection-female.mp4", 10.9, 80, "crop=345:432:165:0,eq=contrast=1.12:saturation=1.25")]
SCHNITT, C3, N = CLIPS[0][2], CLIPS[0][2] + CLIPS[1][2], sum(c[2] for c in CLIPS)
WAND = ("riss", "punkte", "zeichen")                       # zeigen sich vor der Wand besser als im Auto, ebenso alles, was eine Person ausschneidet
TAKT, TEXT = [k * 15 for k in range(20)], "NACHTS DURCH DIE STADT BIS DIE SONNE KOMMT"


def film():
    ziel, ein, fc = os.path.join(arg.home, "klar_%d.mp4" % os.getpid()), [], []
    for i, (name, ab, n, vf) in enumerate(CLIPS):
        p = os.path.join(arg.home, name)
        if not os.path.isfile(p):
            print("lädt", name, flush=True)
            urllib.request.urlretrieve(VON + name, p + ".part")
            os.replace(p + ".part", p)
        ein += ["-ss", str(ab), "-t", "%.2f" % (n / 30 + 1), "-i", p]
        fc.append("[%d:v]fps=30,%s,scale=%d:%d:flags=lanczos:out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1,trim=end_frame=%d,setpts=N/30/TB[v%d]" % (i, vf, w, h, n, i))
    subprocess.run([rg.FFMPEG, "-y", "-v", "error"] + ein + ["-filter_complex", ";".join(fc) + ";" + "".join("[v%d]" % i for i in range(len(CLIPS))) + "concat=n=%d[v]" % len(CLIPS), "-map", "[v]", "-an", "-c:v", "libx264", "-crf", "14", "-g", "15",
                    "-pix_fmt", "yuv420p", "-r", "30", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", ziel], check=True)
    return ziel


def art(a):
    """→ (Ereignis für mosh_video, erstes gezeigtes Bild, letztes)."""
    ab = SCHNITT - 20
    if a == "mosh":                                       # wie punkt_rezept()/mix_stellen(): fängt 15 Bilder vor dem Schnitt an
        return (SCHNITT - 15, SCHNITT + 42, "fluss", [SCHNITT]), ab, SCHNITT + 46
    if a in rg.AKZ_NAMEN:
        lang = int(rg.math.ceil(rg.AKZ_LANG[a] * 30)) + 1
        f = SCHNITT - rg.akz_vor(a)
        return (f, SCHNITT + lang, ("akzente", a), [SCHNITT]), ab, SCHNITT + 30
    x, y = (C3, N) if a in rg.WIRK_PERSON or a in WAND else (SCHNITT, C3)
    return (x + 10, y - 2, rg.wirk_wahl({"a": a, "c": None}), []), x, y - 2      # erst kurz ohne, damit man sieht, was der Effekt macht


def bilder(p):
    r = subprocess.run([rg.FFMPEG, "-v", "error", "-i", p, "-vf", "scale=%d:%d:flags=area" % (KW, KH), "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], stdout=subprocess.PIPE, check=True).stdout
    return np.frombuffer(r, np.uint8).reshape(-1, KH, KW, 3)


def eine(a):
    ev, von, bis = art(a)
    if not isinstance(ev[2], str) and not ev[2]:
        raise SystemExit("%s: diesen Effekt kennt wirk_wahl() nicht" % a)
    voll = os.path.join(arg.home, "b_%s.mp4" % a)
    if rg.mosh_video(KLAR, voll, [ev], takt=TAKT, text=TEXT, nur=(von, bis), echt=(W, H)) != bis - von:
        raise SystemExit("%s: Bilder fehlen" % a)
    B = [Image.fromarray(b) for b in bilder(voll)[::2]]
    ziel = os.path.join(arg.ziel, a + ".webp")
    B[0].save(ziel, "WEBP", save_all=True, append_images=B[1:], duration=67, loop=0, quality=55, method=6)
    print("%-10s %3d Bilder %4d KB" % (a, len(B), os.path.getsize(ziel) // 1024), flush=True)
    return a, B


js = open(os.path.join(HIER, "..", "src", "seite", "skript", "23_punkte.js"), encoding="utf-8").read()
liste = lambda name: re.findall(r"'(\w+)'", re.search(name + r"=\[(.*?)\]", js).group(1))
arten_schnitt, arten_szene = liste("PK_SCHNITT"), liste("PK_PERSON") + liste("PK_CLIP")
alle = list(dict.fromkeys(arten_schnitt + arten_szene))
nur = [a for a in arg.nur.split(",") if a] or alle
if set(nur) - set(alle):
    raise SystemExit("Unbekannt: %s" % ", ".join(set(nur) - set(alle)))
KLAR = film()
with ThreadPoolExecutor(2) as ex:
    R = list(ex.map(eine, nur))
os.remove(KLAR)
if arg.blatt:
    m = Image.new("RGB", (8 * (KW // 2 + 2) + 80, len(R) * (KH // 2 + 2)))
    for j, (a, B) in enumerate(R):
        ImageDraw.Draw(m).text((4, j * (KH // 2 + 2) + 50), a, fill="white")
        for i in range(8):
            m.paste(B[int(i * (len(B) - 1) / 7)].resize((KW // 2, KH // 2)), (80 + i * (KW // 2 + 2), j * (KH // 2 + 2)))
    m.save(arg.blatt)
