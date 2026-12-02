# Hadees Video Maker

A free, GitHub-hosted starter project for generating a vertical Hadith video every Friday.

## What this version does
- A GitHub Actions workflow runs every Friday at 06:00 Pakistan time (01:00 UTC).
- It reads a Hadith entry from `data/hadiths.json`.
- It renders a vertical 1080x1920 MP4 and saves it as `videos/latest.mp4`.
- GitHub Pages can show a download link to the latest generated video.

## Important limitations
- This is a starter system, not a guarantee of uninterrupted free hosting. GitHub Actions schedules can be delayed and public repository usage is subject to GitHub limits and terms.
- The included Hadith is a demonstration entry. Verify its Arabic wording, Urdu translation, collection and numbering with a trusted printed or scholarly source before publishing. Add further reviewed entries to `data/hadiths.json`.
- No audio track is bundled. Add a music file that you have permission to use at `assets/background.mp3`, then the renderer will include it. Do not upload copyrighted nasheed/music without permission.
- GitHub Pages serves the dashboard. It does not automatically send WhatsApp messages or publish WhatsApp Status. Download the MP4 and share it manually.

## Setup
1. Upload all files and folders in this project to the root of your GitHub repository.
2. In GitHub, open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, select `main` and `/ (root)`, then Save.
4. Open **Actions** and enable workflows if GitHub asks.
5. Run **Weekly Hadith Video** once manually using **Run workflow** to test.
6. After it succeeds, open your GitHub Pages URL. It will show the latest MP4 download link.

## Add a reviewed Hadith
Edit `data/hadiths.json`. Keep each entry's `reviewed` field set to `true` only after checking the exact Arabic, translation, source and hadith number with a reliable source. The workflow stops if the selected entry is not marked reviewed.

## Schedule
The workflow uses `cron: '0 1 * * 5'`, which corresponds to Friday 06:00 in Pakistan (Asia/Karachi, UTC+5).
