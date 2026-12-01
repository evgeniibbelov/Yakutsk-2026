"""Скачивает публичную папку Яндекс.Диска в originals_copy/. Только чтение."""
import json, os, sys, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor

KEY = "https://disk.yandex.ru/d/lOl_rJtEVzVz7g"
API = "https://cloud-api.yandex.net/v1/disk/public/resources"
OUT = os.path.join(os.path.dirname(__file__), "..", "originals_copy")
os.makedirs(OUT, exist_ok=True)

def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return r.read()

items = json.loads(get(API + "?" + urllib.parse.urlencode({"public_key": KEY, "limit": 1000})))["_embedded"]["items"]
files = [i for i in items if i["type"] == "file"]

def fetch(it):
    dst = os.path.join(OUT, it["name"])
    if os.path.exists(dst) and os.path.getsize(dst) == it["size"]:
        return "skip"
    for _ in range(4):
        try:
            href = json.loads(get(API + "/download?" + urllib.parse.urlencode({"public_key": KEY, "path": "/" + it["name"]})))["href"]
            data = get(href)
            if len(data) == it["size"]:
                with open(dst, "wb") as f: f.write(data)
                return "ok"
        except Exception as e:
            err = e
    return f"FAIL {it['name']} {err}"

with ThreadPoolExecutor(4) as ex:
    res = list(ex.map(fetch, files))
print({k: res.count(k) for k in ("ok", "skip")}, [r for r in res if r.startswith("FAIL")])
