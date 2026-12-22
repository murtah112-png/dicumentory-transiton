# dicumentory-transiton

Work from a Claude Code session: a video editor app and the scripts behind my IAC 2026 volunteer reel.

## What's here

| Folder | What it is |
|---|---|
| `cutroom/` | **Cutroom**, a CapCut-style video editor in one HTML file. Works in Safari on iPad. Open `index.html`. |
| `cutroom-offline/` | Offline version of Cutroom (installable PWA). See `cutroom-offline/README.md`. Serve the folder over HTTPS (e.g. GitHub Pages) and "Add to Home Screen" on iPad. |
| `video-edit/` | Caption files (`.ass` / `.srt`) for the IAC 2026 reel. |
| `video-edit/pipeline/` | The ffmpeg + Python scripts that built the reel. The current pipeline is in `v17/`; `v9/` and `br/` are earlier versions and shared helpers (collages, logo cards, sound effects). |
| `docs/IAC2026_chat_memory.md` | Summary of the session: decisions, style preferences, timeline. Paste it into a new chat to continue. |

## Notes

- Video, audio and image files are **not** in this repo (see `.gitignore`). The scripts expect the raw clips, mic recordings, photos and logos at the paths they used in the session, so you'd need to point them at your own copies to re-run them.
- Pipeline tools: ffmpeg, Python 3 with numpy, scipy, Pillow and faster-whisper.
