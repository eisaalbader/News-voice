"""Write the morning briefing script from free news feeds (no keys, no paid services).

Run: python3 tools/make_script.py OUT.txt [YYYY-MM-DD]
Reads tools/feeds.json, keeps stories from the last 30 hours, drops near-duplicates,
and writes about five minutes of plain spoken English in the style of the Daily news page
briefing: Kuwait first, then the Gulf, then the world, then AI and startups.
"""
import sys, json, re, html, datetime as dt, urllib.request, email.utils
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).parent
OUT = Path(sys.argv[1])
KW = dt.timezone(dt.timedelta(hours=3))
DAY = dt.date.fromisoformat(sys.argv[2]) if len(sys.argv) > 2 else dt.datetime.now(KW).date()
NOW = dt.datetime.now(dt.timezone.utc)
MAX_AGE = dt.timedelta(hours=30)
TARGET_WORDS = 760  # about five minutes at Kokoro's normal speed

UA = {"User-Agent": "Mozilla/5.0 (news-voice briefing bot)"}


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=25) as r:
        return r.read()


def clean(text):
    text = html.unescape(re.sub(r"<[^>]+>", " ", text or ""))
    return re.sub(r"\s+", " ", text).strip()


def when(item):
    for tag in ("pubDate", "{http://purl.org/dc/elements/1.1/}date", "{http://www.w3.org/2005/Atom}updated",
                "{http://www.w3.org/2005/Atom}published"):
        v = item.findtext(tag)
        if not v:
            continue
        try:
            d = email.utils.parsedate_to_datetime(v)
        except Exception:
            try:
                d = dt.datetime.fromisoformat(v.replace("Z", "+00:00"))
            except Exception:
                continue
        return d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc)
    return None


def read_feed(url, google):
    try:
        root = ET.fromstring(get(url))
    except Exception as e:
        print(f"skip {url}: {e}", file=sys.stderr)
        return []
    items = root.findall(".//item") or root.findall(".//{http://www.w3.org/2005/Atom}entry")
    out = []
    for it in items:
        title = clean(it.findtext("title") or it.findtext("{http://www.w3.org/2005/Atom}title"))
        if not title:
            continue
        source = ""
        if google and " - " in title:  # Google News titles end with " - Source"
            title, source = title.rsplit(" - ", 1)
        title = tidy(title)
        d = when(it)
        if d and NOW - d > MAX_AGE:
            continue
        desc = "" if google else clean(it.findtext("description") or it.findtext("{http://www.w3.org/2005/Atom}summary"))
        out.append({"title": title.strip(), "source": source.strip(), "desc": desc, "date": d})
    return out


STOP = set("the and for with from that this into over after amid its are has have will says said new kuwait kuwaiti saudi gulf".split())


def words(s):
    return {w[:-1] if w.endswith("s") and len(w) > 4 else w for w in re.findall(r"[a-z0-9]{3,}", s.lower())} - STOP


def same_story(a, b):
    both = len(a & b)
    return both >= 3 and both / max(1, min(len(a), len(b))) >= 0.4 or both / max(1, min(len(a), len(b))) > 0.6


def tidy(title):
    title = re.sub(r"^(EXCLUSIVE|COMMENTARY|ANALYSIS|OPINION|BREAKING|UPDATE\s*\d*|FACTBOX|EXPLAINER)\s*[:-]\s*", "", title, flags=re.I)
    title = re.sub(r"^([A-Z0-9&]{2,}[ -])+-?\s*(?=[A-Z])", "", title)  # "INDIA RUPEE-Rupee ..." wire tags
    title = re.sub(r"[:|-]\s*(Reuters|Bloomberg|report|sources?)$", "", title, flags=re.I)
    title = re.sub(r"\s*\((ASX|NYSE|NASDAQ|TADAWUL|LSE):[A-Z.]+\)", "", title)
    return title.strip(" -:")


def first_sentences(desc, title, limit=45):
    """One or two sentences of the summary that add to the headline, or nothing."""
    if not desc:
        return ""
    desc = re.sub(r"\(?\b(KUNA|AFP|Reuters|AP|WAM|SPA)\b\)?\s*[-:–]+\s*", "", desc)
    desc = re.split(r"\s(The post|Read more|Continue reading)\b", desc)[0]
    desc = re.sub(r"^[A-Z][A-Z .,]+,\s*\w{3}\.? \d{1,2}\s*[:-]\s*", "", desc)  # "KUWAIT CITY, Dec 22:" dateline
    desc = re.sub(r"(?<=[a-z0-9])\.(?=[A-Z])", ". ", desc)
    parts = re.split(r"(?<=[.!?])\s+", desc)
    keep, n = [], 0
    for p in parts:
        if p.endswith(("...", "…", "[…]")):
            break
        w = len(p.split())
        if n and n + w > limit:
            break
        if w > limit:  # one very long sentence: cut at a clause
            p = " ".join(p.split()[:limit]).rstrip(",;:") + "."
        keep.append(p)
        n += len(p.split())
    text = " ".join(keep).strip()
    if len(words(text) - words(title)) < 4:
        return ""
    return text


SPOKEN = [
    (r"\bAI\b", "A I"), (r"\bGCC\b", "G C C"), (r"\bUAE\b", "U A E"), (r"\bUS\b", "U S"), (r"\bUK\b", "U K"),
    (r"\bEU\b", "E U"), (r"\bCEO\b", "C E O"), (r"\bIPO\b", "I P O"), (r"\bKSA\b", "Saudi Arabia"),
    (r"\bKD\s?(\d[\d,.]*)", r"\1 dinars"), (r"\$(\d[\d,.]*)\s?(bn|billion)\b", r"\1 billion dollars"),
    (r"\$(\d[\d,.]*)\s?(mn|m|million)\b", r"\1 million dollars"), (r"\$(\d[\d,.]*)", r"\1 dollars"),
    (r"(\d)\s?%", r"\1 percent"), (r"\s*[|•]\s*", ". "), (r"[“”]", '"'), (r"[‘’]", "'"),
]


def spoken(s):
    for a, b in SPOKEN:
        s = re.sub(a, b, s)
    s = s.strip()
    return s if s.endswith((".", "!", "?")) else s + "."


def main():
    cfg = json.loads((HERE / "feeds.json").read_text(encoding="utf-8"))
    seen, sections = [], []
    for sec in cfg["sections"]:
        pool = []
        for f in sec["feeds"]:
            pool += read_feed(f["url"], f.get("google", False))
        trusted = [t.lower() for t in cfg["trusted"]]
        def rank(x):  # own feeds and known outlets first, then newest
            src = x["source"].lower()
            ok = not src or any(t in src for t in trusted)
            return (ok, x["date"] or NOW - MAX_AGE)
        pool.sort(key=rank, reverse=True)
        picked = []
        for it in pool:
            w = words(it["title"])
            if len(w) < 3 or any(same_story(w, s) for s in seen):
                continue
            if any(re.search(x, it["title"], re.I) for x in cfg.get("skip", [])):
                continue
            seen.append(w)
            picked.append(it)
            if len(picked) == sec["max"]:
                break
        if picked:
            sections.append((sec, picked))

    weekday = DAY.strftime("%A")
    lines = [f"Good morning. It's {weekday}, {DAY.strftime('%B')} {DAY.day}, and this is your daily news briefing "
             "for Kuwait, the Gulf and the world."]
    total = len(lines[0].split())
    for sec, picked in sections:
        para = [sec["intro"]]
        for i, it in enumerate(picked):
            lead = sec["joins"][i % len(sec["joins"])] if i else ""
            body = spoken(it["title"])
            if lead:
                body = lead + " " + body
            extra = first_sentences(it["desc"], it["title"])
            sentence = body + (" " + spoken(extra) if extra else "")
            if total + len(sentence.split()) > TARGET_WORDS:
                break
            para.append(sentence)
            total += len(sentence.split())
        if len(para) > 1:
            lines.append(" ".join(para))
    lines.append(f"That's your briefing for today. The full stories, with links, are on your Daily news page. "
                 f"Have a good {weekday}.")
    text = "\n\n".join(lines) + "\n"
    OUT.write_text(text, encoding="utf-8")
    print(f"wrote {OUT}: {len(text.split())} words, {sum(len(p) for _, p in sections)} stories", file=sys.stderr)


if __name__ == "__main__":
    main()
