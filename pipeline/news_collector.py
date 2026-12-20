import re, html, feedparser
from common import get, uid, log, iso, now
def collect(feeds):
    out = []
    for f in feeds:
        try:
            p = feedparser.parse(get(f["url"]).content); n = 0
            for e in p.entries:
                url, title = e.get("link"), (e.get("title") or "").strip()
                if not url or not title: continue
                img = ""
                for m in e.get("media_content", []) + e.get("media_thumbnail", []): img = m.get("url", img)
                s = re.sub(r"<[^>]+>", "", html.unescape(e.get("summary", ""))).strip()[:300]
                out.append(dict(id=uid(url), type="news", title_ar=title, title_ru="", summary_ar=s, url=url,
                    image=img, source=f["name"], published_at=iso(e.get("published_parsed")), fetched_at=now())); n += 1
            log(f"news OK {f['name']}: {n}")
        except Exception as ex: log(f"news FAIL {f['url']}: {ex}")
    return out
