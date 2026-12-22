# Slate Screenwriter

A free screenwriting app for Windows, Mac and Linux. Write in industry format, export to PDF, Final Draft (.fdx) and Fountain, and keep your scripts on your own computer.

## Download

Get the latest version from the **Releases** page:

- **Mac:** [Slate-Screenwriter-Mac.dmg](https://github.com/fiorep712-pixel/slate-screenwriter/releases/latest/download/Slate-Screenwriter-Mac.dmg)
- **Windows:** [Slate-Screenwriter-Windows-Setup.exe](https://github.com/fiorep712-pixel/slate-screenwriter/releases/latest/download/Slate-Screenwriter-Windows-Setup.exe)
- **Linux:** [Slate-Screenwriter-Linux.AppImage](https://github.com/fiorep712-pixel/slate-screenwriter/releases/latest/download/Slate-Screenwriter-Linux.AppImage) (or the .deb / .rpm on the Releases page)

### First time opening it

Slate Screenwriter is free and isn't registered with Apple or Microsoft, so your computer asks once before opening it.

- **Windows:** if you see "Windows protected your PC", click **More info**, then **Run anyway**.
- **Mac:** open the .dmg and drag Slate Screenwriter into Applications. Open it. If you see "Apple could not verify…", click **Done**. Then go to **System Settings → Privacy & Security**, scroll down, and click **Open Anyway** next to Slate Screenwriter.

## Where your scripts are saved

Everything is saved automatically on your computer, in **Documents › Slate Screenwriter › Slate library.json**. Back up that folder to keep your scripts safe. If you reinstall the app, it picks your scripts back up from there.

## For the developer

- `web/index.html` is the app. It's generated from the claude.ai version with `python3 tools/desktopify.py <slate.html> web/index.html`.
- `src-tauri/` wraps it as a desktop app with [Tauri](https://tauri.app).
- To release a new version: bump `version` in `src-tauri/tauri.conf.json`, commit, then go to **Actions → Build Slate Screenwriter → Run workflow**. The installers appear on the Releases page in about 15 minutes.
- Local build: `npm install`, then `npx tauri build`.
