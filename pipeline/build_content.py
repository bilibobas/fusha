import json, os, sys
from common import log, now
import analyzer, news_collector, video_collector, music_collector, deduplication, content_processor
ROOT = os.path.join(os.path.dirname(__file__), "..")
DATA = os.path.join(ROOT, "site", "data"); os.makedirs(DATA, exist_ok=True)
def load(n):
    p = os.path.join(DATA, n + ".json")
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return []
def save(n, v):
    s = json.dumps(v, ensure_ascii=False, indent=1); json.loads(s)  # контроль корректности JSON
    tmp = os.path.join(DATA, n + ".tmp"); open(tmp, "w", encoding="utf-8").write(s)
    os.replace(tmp, os.path.join(DATA, n + ".json"))
src = json.load(open(os.path.join(os.path.dirname(__file__), "sources.json")))
fresh = {"news": news_collector.collect(src["news"]), "videos": video_collector.collect(src["videos"]),
         "music": music_collector.collect(src["artists"])}
meta = {"updated_at": now(), "new": {}, "total": {}}
for name, new in fresh.items():
    old = load(name); known = {i["id"] for i in old}
    new = [i for i in new if i["id"] not in known]
    content_processor.translate_titles(new)
    merged, added = deduplication.merge(old, new)
    if name != "music": analyzer.run(merged, DATA)
    save(name, merged); meta["new"][name] = added; meta["total"][name] = len(merged)
    log(f"{name}: +{added}, всего {len(merged)}")
save("metadata", meta)
if not any(fresh.values()): log("ВНИМАНИЕ: ни один источник не ответил"); sys.exit(1)
