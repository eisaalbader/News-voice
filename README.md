# News voice

A free GitHub Actions job that reads the morning news briefing aloud for the Daily news page.

- Starts when a file `runs/YYYY-MM-DD.txt` is pushed to main (any content). This is the dependable start: GitHub's own schedule did not start at all on 23 and 24 Dec 2026.
- Also tries on GitHub's schedule at 4:07, 4:47 and 5:23 AM Kuwait as a backup; later tries stop once today's audio exists.
- Gathers stories from free feeds (`tools/feeds.json`), writes about five minutes of script
  (`tools/make_script.py`), reads it with Kokoro on the runner's CPU (`tools/voice.py`).
- If `scripts/YYYY-MM-DD.txt` exists for the day, that script is read instead of the feed one.
- Publishes to the `audio` branch, one commit, last 30 days kept:
  - latest: `https://raw.githubusercontent.com/eisaalbader/news-voice/audio/latest.mp3`
  - by day: `https://raw.githubusercontent.com/eisaalbader/news-voice/audio/audio/YYYY-MM-DD.mp3`
  - details: `latest.json`, `days.json`, and the script beside each mp3
- No keys, no paid services.
