#!/usr/bin/env python3
"""Add one episode to the Tech Brief podcast feed.

Usage:
  python3 publish.py EPISODE.mp3 YYYY-MM-DD "Episode title" "One-paragraph description"

Copies the MP3 into episodes/, records it in episodes.json, keeps only the
newest KEEP episodes, and rewrites feed.xml. Run from the repository root.
"""
import json, os, shutil, subprocess, sys
from datetime import datetime, timezone
from email.utils import format_datetime
from xml.sax.saxutils import escape

BASE = "https://raw.githubusercontent.com/vinsindia75/tech-brief/main"
KEEP = 14
ROOT = os.path.dirname(os.path.abspath(__file__))

SHOW = {
    "title": "Tech Brief",
    "author": "Claude",
    "description": "A short daily briefing on the most important AI news: models, platforms, "
                   "enterprise adoption, data, governance and regulation. Public news only.",
    "image": BASE + "/cover.jpg",
    "link": "https://github.com/vinsindia75/tech-brief",
    "language": "en-gb",
}


def duration_seconds(path):
    out = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
        capture_output=True, text=True, check=True).stdout.strip()
    return int(round(float(out)))


def hms(sec):
    return f"{sec // 3600:02d}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def main():
    src, date, title, desc = sys.argv[1:5]
    datetime.strptime(date, "%Y-%m-%d")  # validate
    name = f"{date}-tech-brief.mp3"
    os.makedirs(os.path.join(ROOT, "episodes"), exist_ok=True)
    dst = os.path.join(ROOT, "episodes", name)
    if os.path.abspath(src) != os.path.abspath(dst):
        shutil.copyfile(src, dst)

    db_path = os.path.join(ROOT, "episodes.json")
    eps = json.load(open(db_path)) if os.path.exists(db_path) else []
    eps = [e for e in eps if e["file"] != name]
    eps.append({
        "file": name,
        "date": date,
        "title": title,
        "description": desc,
        "bytes": os.path.getsize(dst),
        "seconds": duration_seconds(dst),
        "published": format_datetime(datetime.now(timezone.utc)),
    })
    eps.sort(key=lambda e: e["date"], reverse=True)

    for old in eps[KEEP:]:
        p = os.path.join(ROOT, "episodes", old["file"])
        if os.path.exists(p):
            os.remove(p)
    eps = eps[:KEEP]
    json.dump(eps, open(db_path, "w"), indent=2)

    items = []
    for e in eps:
        url = f"{BASE}/episodes/{e['file']}"
        items.append(f"""    <item>
      <title>{escape(e['title'])}</title>
      <description>{escape(e['description'])}</description>
      <itunes:summary>{escape(e['description'])}</itunes:summary>
      <enclosure url="{url}" length="{e['bytes']}" type="audio/mpeg"/>
      <guid isPermaLink="false">tech-brief-{e['date']}</guid>
      <pubDate>{e['published']}</pubDate>
      <itunes:duration>{hms(e['seconds'])}</itunes:duration>
      <itunes:explicit>false</itunes:explicit>
      <itunes:episodeType>full</itunes:episodeType>
    </item>""")

    s = SHOW
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{escape(s['title'])}</title>
    <link>{s['link']}</link>
    <atom:link href="{BASE}/feed.xml" rel="self" type="application/rss+xml"/>
    <description>{escape(s['description'])}</description>
    <language>{s['language']}</language>
    <lastBuildDate>{format_datetime(datetime.now(timezone.utc))}</lastBuildDate>
    <itunes:author>{escape(s['author'])}</itunes:author>
    <itunes:summary>{escape(s['description'])}</itunes:summary>
    <itunes:image href="{s['image']}"/>
    <image><url>{s['image']}</url><title>{escape(s['title'])}</title><link>{s['link']}</link></image>
    <itunes:category text="Technology"/>
    <itunes:explicit>false</itunes:explicit>
    <itunes:type>episodic</itunes:type>
    <itunes:block>Yes</itunes:block>
{chr(10).join(items)}
  </channel>
</rss>
"""
    open(os.path.join(ROOT, "feed.xml"), "w").write(feed)
    print(f"feed.xml updated: {len(eps)} episode(s), newest {eps[0]['file']}")


if __name__ == "__main__":
    main()
