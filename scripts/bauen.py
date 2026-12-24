#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Setzt src/teile/*.py und src/seite/ zu src/reelgen.py zusammen – der einen Datei, die sich jede App von GitHub holt.

  python3 scripts/bauen.py           zusammensetzen und prüfen
  python3 scripts/bauen.py --check   nur prüfen, ob src/reelgen.py zu den Teilen passt (ändert nichts)

Geändert wird immer in src/teile und src/seite, nie in src/reelgen.py. Alle Teile teilen sich einen Namensraum
(kein import untereinander nötig); die Nummer im Dateinamen ist die Reihenfolge."""
import ast, collections, glob, os, shutil, subprocess, sys, tempfile

SRC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src")
ZIEL = os.path.join(SRC, "reelgen.py")
HINWEIS = "# Automatisch zusammengesetzt aus src/teile und src/seite (scripts/bauen.py) – nicht hier ändern.\n"


def lesen(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def dateien(*muster):
    ps = sorted(glob.glob(os.path.join(SRC, *muster)))
    if not ps:
        sys.exit("Nichts gefunden: " + "/".join(muster))
    return ps


def seite():
    h = lesen(os.path.join(SRC, "seite", "index.html"))
    for marke, muster in (("@@STIL@@", ("seite", "stil", "*.css")), ("@@SKRIPT@@", ("seite", "skript", "*.js"))):
        if h.count(marke) != 1:
            sys.exit("%s muss genau einmal in index.html stehen" % marke)
        h = h.replace(marke, "".join(lesen(p) for p in dateien(*muster)).rstrip("\n"))
    if '"""' in h:
        sys.exit('In der Oberfläche darf kein """ stehen')
    return h.rstrip("\n")


def zusammen():
    teile = []
    for p in dateien("teile", "*.py"):
        t = lesen(p).strip("\n")
        if os.path.basename(p) == "90_seite.py":
            t = t.replace("@@SEITE@@", seite())
        teile.append(t)
    zeilen = "\n\n\n".join(teile) + "\n"
    kopf, rest = zeilen.split("# -*- coding: utf-8 -*-\n", 1)
    return kopf + "# -*- coding: utf-8 -*-\n" + HINWEIS + rest


def pruefen(code):
    """Fehler, die beim Zusammensetzen passieren können: doppelte Namen, kaputte Skriptteile, Unbekanntes (pyflakes)."""
    fehler = []
    baum = ast.parse(code)
    n = collections.Counter(x.name for x in baum.body if isinstance(x, (ast.FunctionDef, ast.ClassDef)))
    fehler += ["doppelt: " + k for k, v in n.items() if v > 1]
    if b'VERSION = "' not in code.encode("utf-8")[:8000]:
        fehler.append("VERSION steht nicht in den ersten 8 KB – die App findet das Update sonst nicht")
    if shutil.which("node"):
        for p in dateien("seite", "skript", "*.js"):
            r = subprocess.run(["node", "--check", p], capture_output=True, text=True)
            if r.returncode:
                fehler.append(os.path.basename(p) + ": " + r.stderr.strip()[:400])
    with tempfile.TemporaryDirectory() as d:
        p = os.path.join(d, "reelgen.py")
        with open(p, "w", encoding="utf-8") as f:
            f.write(code)
        r = subprocess.run([sys.executable, "-m", "pyflakes", p], capture_output=True, text=True)
        if "No module named pyflakes" in r.stderr:
            print("Hinweis: pyflakes fehlt (pip install pyflakes)")
        elif r.returncode:
            fehler.append((r.stdout + r.stderr).replace(p, "reelgen.py").strip())
    return fehler


def main():
    code = zusammen()
    fehler = pruefen(code)
    if fehler:
        sys.exit("NICHT gebaut:\n" + "\n".join(fehler))
    if "--check" in sys.argv:
        if lesen(ZIEL) != code:
            sys.exit("src/reelgen.py passt nicht zu den Teilen → python3 scripts/bauen.py")
        print("Passt.")
        return
    with open(ZIEL + ".tmp", "w", encoding="utf-8") as f:
        f.write(code)
    os.replace(ZIEL + ".tmp", ZIEL)
    print("src/reelgen.py gebaut (%d Zeilen)" % code.count("\n"))


if __name__ == "__main__":
    main()
