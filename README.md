# Hadees Video Maker: free hosting starter

This is an initial deployable project, not a live hosted service yet.

## What it does
- Responsive web dashboard for Android and desktop browsers.
- GitHub Actions schedule: every Friday at 06:00 Asia/Karachi (01:00 UTC).
- Renders a 1080x1920, 38-second MP4 with FFmpeg.
- Publishes the MP4 into the `videos/` folder and lists it on the dashboard.

## Important content integrity rule
The project intentionally ships with an empty Hadith library. Do not publish an entry until its Arabic text, Urdu translation, collection and hadith number have been checked against a reliable edition. The renderer refuses to run if the library is empty. This avoids fabricating or misattributing religious text.

Add entries to `data/hadiths.json` in this shape:
```json
{
  "hadiths": [
    {
      "arabic": "Arabic matn",
      "urdu": "Asaan Urdu tarjuma",
      "source": "Sahih al-Bukhari",
      "number": "verified number"
    }
  ]
}
```

## Free deployment path
1. Create a GitHub account if you do not already have one.
2. Create a public repository named `hadees-video-maker`.
3. Upload all project files while preserving folders.
4. In repository Settings, enable Pages and select GitHub Actions as the build source.
5. In Settings > Actions > General, allow workflow read/write permissions.
6. Add verified Hadith entries to `data/hadiths.json`.
7. Open Actions > Weekly Hadith Video > Run workflow once to test. The Friday schedule then runs automatically.
8. Your dashboard URL will be `https://YOUR-USERNAME.github.io/hadees-video-maker/`.

## Current MVP limitations
- It does not yet fetch or verify new Hadith online automatically.
- It currently renders a silent video. Add a properly licensed instrumental audio track in a later version.
- Free GitHub Actions and Pages have usage, storage and bandwidth limits. Scheduled jobs can be delayed.
- WhatsApp Status publishing remains a manual share from the downloaded MP4.
- The project must be deployed to a GitHub account before a real download URL exists.
