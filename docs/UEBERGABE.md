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
