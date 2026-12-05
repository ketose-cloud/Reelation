# CLAUDE.md – Projektgedächtnis für Claude Code

> Diese Datei liest Claude Code bei jedem Start automatisch. Halte sie aktuell –
> sie ist das „Langzeitgedächtnis“ des Projekts. Platzhalter in `<...>` ersetzen.

## Projekt
- **Name:** <PROJEKTNAME>
- **Zweck (1–2 Sätze):** <Was macht das Programm, für wen?>
- **Herkunft:** Ursprünglich in einem normalen Claude-Chat gebaut, dann nach Claude Code
  migriert. Der Stand aus dem Chat ist der erste Commit (`chore: import from chat`).
  Details zur Übergabe: `docs/UEBERGABE.md`.

## Tech-Stack
- Sprache/Framework: <z. B. C++/JUCE, Python 3.12, TypeScript/React, reines HTML/JS>
- Build-Tool: <z. B. CMake, npm, pip/uv, keins>
- Zielplattform(en): <macOS / Windows / Web / VST3 / AU …>

## Befehle
```bash
# Abhängigkeiten installieren
<z. B. npm install | pip install -r requirements.txt | cmake -B build>
# Bauen
<z. B. npm run build | cmake --build build --config Release>
# Starten / Testen
<z. B. npm run dev | python main.py | ctest --test-dir build>
```

## Struktur
```
src/        Quellcode
docs/       Übergabe-Notizen, Entscheidungen, Roadmap
scripts/    Hilfsskripte (Repo-Setup usw.)
```

## Arbeitsregeln für Claude
1. **Erst lesen, dann ändern.** Vor größeren Änderungen kurz den Plan nennen.
2. **Kleine, nachvollziehbare Commits** im Format *Conventional Commits*:
   `feat:`, `fix:`, `refactor:`, `docs:`, `chore:`, `test:`.
3. **Nie direkt auf `main` experimentieren** – Features auf Branches
   (`feat/<kurzname>`), dann Pull Request.
4. **Keine Secrets committen** (`.env`, Keys, Zertifikate). Beispielwerte gehören in `.env.example`.
5. Nach jeder Änderung: bauen/testen, bevor committet wird.
6. Bekannte offene Punkte stehen in `docs/ROADMAP.md` – dort abhaken und ergänzen.
7. Antworte auf Deutsch.

## Bekannte Eigenheiten / Entscheidungen aus dem Chat
- <Wichtige Design-Entscheidungen, Workarounds, bewusst gewählte Libraries …>
