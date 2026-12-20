import feedparser
from common import get, uid, log, iso, now
def collect(chs):
    out = []
    for c in chs:
        try:
            p = feedparser.parse(get("https://www.youtube.com/feeds/videos.xml?channel_id=" + c["channel_id"]).content)
            for e in p.entries:
                vid = e.get("yt_videoid")
                if not vid: continue
                out.append(dict(id=uid(vid), type="video", youtube_id=vid, title_ar=e.title.strip(), title_ru="",
                    summary_ar=(e.get("summary") or "")[:300], url=e.link, source=c["name"],
                    image=f"https://i.ytimg.com/vi/{vid}/hqdefault.jpg", published_at=iso(e.get("published_parsed")), fetched_at=now()))
            log(f"video OK {c['name']}: {len(p.entries)}")
        except Exception as ex: log(f"video FAIL {c['name']}: {ex}")
    return out
