# Anleitung: Chat-Projekt → GitHub → Claude Code

**Ziel:** Das im normalen Chat gebaute Programm landet sauber versioniert in einem
GitHub-Repo, und Claude Code kann ab sofort darin weiterarbeiten.

## 1. Code aus dem alten Chat holen
Prompt aus `docs/UEBERGABE.md` (Schritt 1) in den alten Chat kopieren.
Ergebnis prüfen: Ist jede Datei wirklich vollständig?

## 2. Dieses Kit als Projektordner nutzen
- Ordner entpacken und in den Programmnamen umbenennen.
- Code in `src/` (oder gemäß Dateibaum) ablegen.
- Platzhalter `<...>` in `CLAUDE.md` und `README.md` ausfüllen
  (oder in Schritt 4 von Claude Code ausfüllen lassen).

## 3. Repo anlegen und pushen – zwei Wege
**A) Selbst, im Terminal (Mac):**
```bash
cd <Projektordner>
chmod +x scripts/setup_repo.sh
./scripts/setup_repo.sh <RepoName>        # privat (Standard)
```
**B) Von Claude erledigen lassen:** Ordner über „Add folder“ in der Claude-Desktop-App
freigeben und sagen „leg das Repo an und pushe“ – dein GitHub-Account
(ketose-cloud) ist bereits verbunden.

## 4. Claude Code starten
- **Lokal:** `cd <Projektordner> && claude`
- **Im Web (claude.ai/code):** Repo `ketose-cloud/<RepoName>` auswählen.
Dann den Prompt aus `docs/UEBERGABE.md`, Schritt 3 verwenden.

## 5. Ab jetzt: Arbeitsablauf
1. Neues Feature → `git switch -c feat/<name>`
2. Claude bauen lassen, testen
3. Commit (Conventional Commits) → Push → Pull Request → mergen
4. Nach jeder Session: `CLAUDE.md` / `docs/ROADMAP.md` aktualisieren lassen
   („Aktualisiere CLAUDE.md mit dem, was wir heute gelernt haben“).

## Was im Kit steckt
| Datei | Zweck |
|---|---|
| `CLAUDE.md` | Projektgedächtnis, wird von Claude Code automatisch gelesen |
| `.claude/settings.json` | Rechte: Git-Basics erlaubt, Push fragt nach, Force-Push & `.env` gesperrt |
| `.gitignore` / `.gitattributes` | Secrets, Builds, Plugin-Binaries (VST3/AU), OS-Müll raus; einheitliche Zeilenenden |
| `docs/UEBERGABE.md` | Export-Prompt für den alten Chat + erster Prompt für Claude Code |
| `docs/ROADMAP.md` | Offene Punkte, Bugs, Features |
| `scripts/setup_repo.sh` | Git init + privates GitHub-Repo + erster Push in einem Schritt |
