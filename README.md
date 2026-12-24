# smritiLife — 30s 2D Motion Graphics Video

Interactive 30-second flat-vector 2D motion graphics studio and rendered MP4 videos for **smritiLife** (*Your Personal Assistant on WhatsApp*).

## Live Link (GitHub Pages)
Open the interactive player & download all files directly:
- **Live Player:** https://hasanvaiya.github.io/smritilife-video/

## Ready Files
- `smritiLife-30s-16x9-youtube.mp4` — 1280×720, 30fps, 30s (H.264 + AAC, Bengali voiceover + upbeat electronic BGM + SFX + burned-in Bengali subtitles)
- `smritiLife-30s-9x16-reels.mp4` — 720×1280, 30fps, 30s (Reels / Shorts / TikTok vertical format)
- `smritiLife-voiceover-bn.mp3` — Standalone 30s synced Bengali voiceover track
- `index.html` — Live browser studio (edit website URL, switch `16:9` / `9:16`, upload custom VO, export `.webm`)
- `build_video.py` — Deterministic Python renderer (`edge-tts` + Playwright + `ffmpeg`)
- `SMRITILIFE_PRODUCTION_PACK.md` — Bengali voiceover script & AI prompt pack

## Re-render Locally
```bash
pip install edge-tts playwright imageio-ffmpeg
python build_video.py --voice bn-IN-BashkarNeural --ratio both --site www.yourwebsite.com --fps 30
```
