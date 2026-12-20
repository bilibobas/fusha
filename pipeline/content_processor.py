import os, time
from deep_translator import GoogleTranslator, MyMemoryTranslator
from common import log
LIMIT = int(os.getenv("TRANSLATE_LIMIT", "80"))
def _tr(text):
    for T in (GoogleTranslator(source="ar", target="ru"), MyMemoryTranslator(source="ar-SA", target="ru-RU")):
        try:
            r = T.translate(text)
            if r and r.strip(): return r.strip()
        except Exception: pass
    return ""
def translate_titles(items):
    """Машинный перевод заголовков онлайн-переводчиком (Google, запасной — MyMemory). Без ключей и ИИ-моделей."""
    todo = [i for i in items if not i.get("title_ru") and i["type"] != "music"][:LIMIT]; n = 0
    for i in todo:
        r = _tr(i["title_ar"])
        if r: i["title_ru"] = r; i["machine_translated"] = True; n += 1
        time.sleep(0.3)
    log(f"translated {n}/{len(todo)}")
