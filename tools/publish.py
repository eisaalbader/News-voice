"""Add today's mp3 to the site folder, keep the last 30 days, write latest.mp3, latest.json,
days.json and a plain index page.
Run: python3 tools/publish.py SITE_DIR DATE NEW.mp3 SCRIPT.txt"""
import sys, os, json, shutil, datetime as dt
site, date, mp3, script = sys.argv[1:5]
KEEP = 30
os.makedirs(f"{site}/audio", exist_ok=True)
shutil.copy(mp3, f"{site}/audio/{date}.mp3")
shutil.copy(mp3, f"{site}/latest.mp3")
shutil.copy(script, f"{site}/audio/{date}.txt")
sec = json.load(open(mp3 + ".json"))["sec"]
p = f"{site}/days.json"
days = json.load(open(p)) if os.path.exists(p) else []
days = [d for d in days if d["date"] != date] + [{"date": date, "sec": sec, "src": f"audio/{date}.mp3"}]
days.sort(key=lambda d: d["date"], reverse=True)
cut = (dt.date.fromisoformat(date) - dt.timedelta(days=KEEP)).isoformat()
for d in [d for d in days if d["date"] <= cut]:
    for ext in ("mp3", "txt"):
        f = f"{site}/audio/{d['date']}.{ext}"
        if os.path.exists(f):
            os.remove(f)
days = [d for d in days if d["date"] > cut]
json.dump(days, open(p, "w"), indent=1)
json.dump(days[0], open(f"{site}/latest.json", "w"))
rows = "".join(f'<li><a href="{d["src"]}">{d["date"]}</a> · {d["sec"]//60}:{d["sec"]%60:02d} · '
               f'<a href="audio/{d["date"]}.txt">script</a></li>' for d in days)
open(f"{site}/index.html", "w").write(
    '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width">'
    '<title>Morning news voice</title><style>body{font:17px/1.6 system-ui,sans-serif;max-width:640px;margin:40px auto;'
    'padding:0 16px;color:#111;background:#fff}a{color:#111}li{margin:6px 0}audio{width:100%}</style></head><body>'
    f'<h1>Morning news voice</h1><p>Latest: {days[0]["date"]}</p><audio controls preload="none" src="latest.mp3"></audio>'
    f'<ul>{rows}</ul></body></html>')
open(f"{site}/.nojekyll", "w").close()
print(f"site has {len(days)} days, newest {days[0]['date']}")
