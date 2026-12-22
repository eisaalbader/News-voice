# News voice

A free GitHub Actions job that reads the morning news briefing aloud for the Daily news page.

- Runs every day at 5:45 AM Kuwait (02:45 UTC), and on demand from the Actions tab (Run workflow).
- Gathers stories from free feeds (`tools/feeds.json`), writes about five minutes of script
  (`tools/make_script.py`), reads it with Kokoro on the runner's CPU (`tools/voice.py`).
- If `scripts/YYYY-MM-DD.txt` exists for the day, that script is read instead of the feed one.
- Publishes to the `audio` branch, one commit, last 30 days kept:
  - latest: `https://raw.githubusercontent.com/eisaalbader/news-voice/audio/latest.mp3`
  - by day: `https://raw.githubusercontent.com/eisaalbader/news-voice/audio/audio/YYYY-MM-DD.mp3`
  - details: `latest.json`, `days.json`, and the script beside each mp3
- No keys, no paid services.
