"""Лингвистический разбор без ИИ: правила и словари (qalsadi + словарь arramooz). Перевод слов — онлайн-переводчик."""
import os, re, json, time
import qalsadi.analex as ax
from common import log
import content_processor as cp
LIMIT = int(os.getenv("ANALYZE_LIMIT", "60")); TR_LIMIT = int(os.getenv("LEXICON_LIMIT", "150"))
AR = re.compile(r"[\u0600-\u06FF]+"); DIAC = re.compile(r"[\u064B-\u0652\u0670\u0640]")
POS = {"Verb": "глагол", "Noun": "имя", "STOPWORD": "служебное слово"}
TAGS = {"الماضي": "прошедшее время", "المضارع": "настоящее время", "الأمر": "повелительное наклонение",
 "المجهول": "страдательный залог", "منصوب": "винительный падеж", "مرفوع": "именительный падеж", "مجرور": "родительный падеж",
 "تعريف": "определённость (ال)", "ينون": "танвин", "مصدر": "масдар", "جامد": "неотглагольное", "مشتق": "отглагольное",
 "جار": "предлог", "مبني": "неизменяемое", "هو": "3 л. м. р.", "هي": "3 л. ж. р.", "هم": "3 л. мн.", "أنا": "1 л. ед.", "نحن": "1 л. мн.", "أنت": "2 л. м. р."}
def tags_ru(c):
    out = []
    for p in re.split(r"[:\s]+", c.get_tags() or ""):
        if p in TAGS and TAGS[p] not in out: out.append(TAGS[p])
    return out
def score(c):  # без контекста: частотный вариант, страдательный залог и редкие слова штрафуются
    return (c.freq or 0) * (0.01 if "المجهول" in (c.get_tags() or "") else 1)
def token(cands):
    c = max(cands, key=score); t = str(c.type)
    return dict(voc=c.vocalized, lemma=c.original, root=c.root or "", pos=POS.get(t.split(":")[0], POS.get(t.split(":")[0][:8], t)),
                tags=tags_ru(c), alts=len(cands))
def run(items, data_dir):
    adir = os.path.join(data_dir, "analysis"); os.makedirs(adir, exist_ok=True)
    lp = os.path.join(data_dir, "lexicon.json")
    try: lex = json.load(open(lp, encoding="utf-8"))
    except Exception: lex = {}
    an, cache, done, budget = ax.Analex(), {}, 0, TR_LIMIT
    for it in items:
        if it["type"] == "music" or it.get("has_analysis") or done >= LIMIT: continue
        words = {}
        for w in {DIAC.sub("", "") + w.replace("\u0640", "") for w in AR.findall((it.get("title_ar") or "") + " " + (it.get("summary_ar") or ""))}:
            if len(DIAC.sub("", w)) < 2: continue
            try:
                if w not in cache:
                    r = an.check_text(w); cache[w] = token(r[0]) if r and r[0] else None
                tk = cache[w]
                if not tk: continue
                key = DIAC.sub("", tk["lemma"])
                if key not in lex and budget > 0: lex[key] = cp._tr(key); budget -= 1; time.sleep(0.3)
                words[w] = {**tk, "ru": lex.get(key, "")}
            except Exception as ex: log(f"analyze skip {w}: {ex}")
        json.dump({"id": it["id"], "generated_by": "qalsadi (правила и словари, без ИИ)", "words": words},
                  open(os.path.join(adir, it["id"] + ".json"), "w", encoding="utf-8"), ensure_ascii=False)
        it["has_analysis"] = True; done += 1
    json.dump(lex, open(lp, "w", encoding="utf-8"), ensure_ascii=False)
    log(f"analysis: {done} материалов, переведено слов {TR_LIMIT - budget}")
