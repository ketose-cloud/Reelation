# Reelation – Reel-Generator

Holt zu deinen Suchbegriffen freie Clips (Pixabay, Pexels, Internet Archive, Wikimedia),
schneidet sie im Takt deines Songs, legt einen Look drüber (VHS, Traum, Film, Nacht …),
blendet auf Wunsch den erkannten Songtext ein und speichert ein fertiges MP4.

## Installation
```bash
git clone https://github.com/ketose-cloud/Reelation.git
cd Reelation
python3 -m pip install --user -r requirements.txt   # optional, fehlende Pakete werden sonst automatisch installiert
```
Voraussetzung: Python 3.10+ (getestet mit 3.13). `ffmpeg` im PATH ist empfohlen
(`brew install ffmpeg`), sonst wird es über `imageio-ffmpeg` geholt.

## Benutzung
```bash
python3 src/reelgen.py            # öffnet http://localhost:8765
python3 src/reelgen.py --install  # installiert die Mac-App „Reel-Generator“ in /Applications
```
Den Pixabay-Schlüssel (kostenlos auf pixabay.com/api/docs) trägst du in der Oberfläche unter
„Schlüssel“ ein. Videos landen in `~/ReelGenerator/videos`.

## Fertige Mac-App (ohne Terminal)
- **Updates kommen von selbst (ab 2.5):** Die App schaut bei jedem Start auf GitHub (`main`) nach einer neueren
  Version und lädt sie im Hintergrund. Oben erscheint „⬆ Update“ → „Jetzt neu starten“, sonst ist sie beim nächsten
  Öffnen aktiv. Dafür muss dieses Repo **öffentlich** sein. Notweg wie früher: `reelgen-x.y.py` in „Downloads“ legen
  und die App neu starten.
- **Neu installieren:** `Reel-Generator-2.5-mac.zip` entpacken, `Reel-Generator.app` nach „Programme“ ziehen.
  Die App ist nicht von Apple signiert: beim ersten Öffnen *Systemeinstellungen → Datenschutz & Sicherheit →
  „Dennoch öffnen“*. Voraussetzung: Python ab 3.10 von python.org (die App sagt Bescheid, falls es fehlt).
- Die App öffnet ein **eigenes Fenster** (pywebview, wird beim ersten Start im Hintergrund installiert).
  Lieber Browser? In `~/ReelGenerator/config.json` `"window": "browser"` eintragen.
- Bauen: `python3 src/reelgen.py --build-app dist`

## Entwicklung
Dieses Projekt wird mit **Claude Code** weiterentwickelt. Projektregeln und Befehle
stehen in [`CLAUDE.md`](CLAUDE.md), offene Punkte in [`docs/ROADMAP.md`](docs/ROADMAP.md).

## Lizenz
Proprietär (privates Projekt). Die genutzten Clips haben eigene Lizenzen – siehe die
`_quellen.txt` neben jedem Video.
