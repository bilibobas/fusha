import re
def norm(s): return re.sub(r"\W+", "", s or "").lower()
def merge(old, new):
    """Добавляет новые материалы, ничего не удаляя. Дубли — по id и по нормализованному заголовку."""
    by_id = {i["id"]: i for i in old}; titles = {norm(i.get("title_ar")) for i in old}; added = 0
    for i in new:
        k = norm(i.get("title_ar"))
        if i["id"] in by_id or (i["type"] != "music" and k in titles): continue
        by_id[i["id"]] = i; titles.add(k); added += 1
    return sorted(by_id.values(), key=lambda x: x.get("published_at", ""), reverse=True), added
