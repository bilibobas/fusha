import hashlib, time, datetime as dt, requests
def log(m): print(f"[{dt.datetime.utcnow():%H:%M:%S}] {m}", flush=True)
def now(): return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
def uid(s): return hashlib.sha1(s.strip().encode()).hexdigest()[:16]
def iso(t):
    return dt.datetime(*t[:6], tzinfo=dt.timezone.utc).isoformat(timespec="seconds") if t else now()
def get(url, tries=3, **kw):
    for i in range(tries):
        try:
            r = requests.get(url, headers={"User-Agent": "ArabicHub/1.0 (personal study)"}, timeout=25, **kw)
            r.raise_for_status(); return r
        except Exception as e:
            if i == tries - 1: raise
            time.sleep(2 ** i)
