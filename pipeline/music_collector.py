from common import get, uid, log, now
def collect(artists):
    out = []
    for a in artists:
        try:
            r = get("https://itunes.apple.com/search", params={"term": a, "entity": "song", "limit": 15}).json()
            for t in r.get("results", []):
                if a.lower().split()[0] not in t.get("artistName", "").lower(): continue
                url = t.get("trackViewUrl")
                out.append(dict(id=uid(url), type="music", title=t["trackName"], title_ar=t["trackName"], title_ru="",
                    artist=t["artistName"], url=url, preview=t.get("previewUrl", ""), source="Apple Music (iTunes API)",
                    image=t.get("artworkUrl100", "").replace("100x100", "400x400"), genre=t.get("primaryGenreName", ""),
                    country=t.get("country", ""), published_at=t.get("releaseDate", now()), fetched_at=now()))
            log(f"music OK {a}")
        except Exception as ex: log(f"music FAIL {a}: {ex}")
    return out
