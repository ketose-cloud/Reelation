# Übergabe: Chat → Claude Code

## Schritt 1 – Diesen Prompt in den ALTEN Chat kopieren

Damit der alte Chat dir den **finalen, vollständigen** Stand ausgibt (Chats zeigen oft
nur Ausschnitte oder „// rest unverändert“ – das ist die häufigste Fehlerquelle):

```
Wir ziehen dieses Projekt jetzt nach Claude Code / GitHub um.
Bitte gib mir den AKTUELLEN, FINALEN Stand – nichts weglassen:

1. Einen Dateibaum aller Projektdateien.
2. JEDE Datei vollständig, ungekürzt, jeweils mit Dateipfad als Überschrift.
   Keine Platzhalter wie "...", "rest bleibt gleich" oder "wie vorher".
   (Wenn du Dateien erstellen kannst: packe alles als ZIP zum Download.)
3. Tech-Stack, Abhängigkeiten mit Versionen und die exakten Befehle zum
   Installieren, Bauen und Starten.
4. Eine Liste aller wichtigen Design-Entscheidungen und Workarounds, die wir
   im Verlauf getroffen haben, inkl. Begründung.
5. Bekannte Bugs, offene Punkte und geplante nächste Schritte.
6. Alles, was Konfiguration/Secrets braucht (nur Namen der Variablen, keine Werte).
```

## Schritt 2 – Ergebnis einsortieren
- Code-Dateien → in `src/` (bzw. die Struktur aus dem Dateibaum übernehmen)
- Punkt 3 + 4 → in `CLAUDE.md` (Tech-Stack, Befehle, Entscheidungen)
- Punkt 5 → in `docs/ROADMAP.md`
- Punkt 6 → als `.env.example` (nur Variablennamen!)

## Schritt 3 – Erster Prompt in Claude Code
```
Lies CLAUDE.md und docs/UEBERGABE.md. Das Projekt wurde aus einem normalen Chat
übernommen. Prüfe:
1. Sind alle Dateien vollständig (keine "..."-Platzhalter, fehlende Imports,
   referenzierte aber nicht vorhandene Dateien)?
2. Baut/startet das Projekt? Wenn nicht: Fehler auflisten, noch nichts ändern.
3. Ergänze die Platzhalter in CLAUDE.md mit dem, was du im Code findest.
Dann gib mir einen kurzen Bericht und einen Vorschlag für die ersten Commits.
```

---

## Stand der Übernahme (2026-12-05)

**Quelle:** `ReelGenerator.zip` (Google Drive, 264 MB) = kompletter Ordner `~/ReelGenerator` vom Mac.

**Übernommen**
| Aus dem ZIP | Ins Repo | Hinweis |
|---|---|---|
| `pys/reelgen1.41.py` | `src/reelgen.py` (Commit „import from chat (v1.41)“) | Vorgängerversion, damit die Historie einen echten Diff zeigt |
| `app/reelgen.py` (= `pys/reelgen-1.5.py`, identisch) | `src/reelgen.py` (Commit „v1.5“) | aktueller Stand, 2811 Zeilen, vollständig |

**Bewusst NICHT übernommen** (Laufzeitdaten des Nutzers, gehören nicht ins Repo)
- `config.json` – **enthält den echten Pixabay-Schlüssel** → nie committen; Vorlage: `config.example.json`
- `prefs.json`, `events.jsonl`, `used.json`, `log.txt`, `app.log`, `search_cache.json` – gelernte Vorlieben / Logs
- `tmp/` (Rezepte, Basis-Videos 120+ MB, Look-Vorschauen, Icon-Set), `clips/`, `videos/`, `songs/` (leer)
- `fonts/*.ttf` – werden vom Programm selbst aus dem Google-Fonts-Repo geladen
- `.DS_Store`, `__MACOSX/`

**Prüfung beim Import**
- Keine „…“-Platzhalter, keine fehlenden Funktionen; `py_compile` ok; pyflakes: nur Kleinkram (siehe ROADMAP).
- Im Linux-Container gestartet: `/`, `/api/ping`, Suche, kompletter Build (Internet Archive, 1080×1080, 6 s,
  VHS + Lo-Fi), Look-Vorschauen (7 Looks) und Neu-Rendern (Film/hart) funktionieren.
- Nicht getestet: Pixabay/Pexels (kein Schlüssel im Container), Spracherkennung, Mac-App, Export.
- Wikimedia lieferte HTTP 429 (siehe ROADMAP).
