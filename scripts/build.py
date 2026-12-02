"""Build site/: resize photos -> WebP, write site/data/data.js from photos_index.json + content.json.
Run: .venv/bin/python scripts/build.py   (add --force to re-encode all photos)"""
import json, sys, os
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageOps
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC, OUT = f"{ROOT}/originals_copy", f"{ROOT}/site/photos"
CONTENT = f"{ROOT}/content.json"
FORCE = "--force" in sys.argv
ROT = (json.load(open(CONTENT)) if os.path.exists(CONTENT) else {}).get("rot", {})  # {id: градусы против часовой}
CROPS = (json.load(open(CONTENT)) if os.path.exists(CONTENT) else {}).get("crops", {})  # {id: [l,t,r,b] доли}
MONTHS = ["января","февраля","марта","апреля","мая","июня","июля","августа","сентября","октября","ноября","декабря"]

def conv(p):
    full, thumb = f"{OUT}/{p['id']:03d}.webp", f"{OUT}/t{p['id']:03d}.webp"
    if not FORCE and os.path.exists(full) and os.path.exists(thumb): return
    im = ImageOps.exif_transpose(Image.open(f"{SRC}/{p['name']}")).convert("RGB")
    if ROT.get(str(p["id"])): im = im.rotate(ROT[str(p["id"])], expand=True)
    cr = CROPS.get(str(p["id"]))
    if cr: W, H = im.size; im = im.crop((int(cr[0]*W), int(cr[1]*H), int(cr[2]*W), int(cr[3]*H)))
    a = im.copy(); a.thumbnail((1920, 1920), Image.LANCZOS); a.save(full, "WEBP", quality=78, method=6)
    b = im.copy(); b.thumbnail((400, 400), Image.LANCZOS); b.save(thumb, "WEBP", quality=70)

if __name__ == "__main__":
    idx = [p for p in json.load(open(f"{ROOT}/photos_index.json"))
           if p.get("status") != "rejected" and p["dt"].startswith("2026-08")
           and p["id"] not in json.load(open(CONTENT)).get("hidden", [])]
    idx.sort(key=lambda p: p["dt"])
    with ProcessPoolExecutor() as ex: list(ex.map(conv, idx, chunksize=8))
    c = json.load(open(CONTENT)) if os.path.exists(CONTENT) else {}
    c.setdefault("title", "Пелагеейское движение, Якутск (2026)")
    c.setdefault("subtitle", "Фотоистория поездки · 4–11 августа 2026")
    c.setdefault("cover", idx[0]["id"]); c.setdefault("days", {}); c.setdefault("captions", {})
    days = []
    for p in idx:
        d = p["dt"][:10]
        if not days or days[-1]["date"] != d:
            n = len(days) + 1; y, m, dd = map(int, d.split("-"))
            c["days"].setdefault(d, {"title": f"День {n}", "text": ""})
            days.append({"date": d, "label": f"{dd} {MONTHS[m-1]}", **c["days"][d], "photos": []})
        days[-1]["photos"].append({"id": p["id"], "time": p["dt"][11:16], "caption": c["captions"].get(str(p["id"]), ""),
            "ar": round((lambda s: s[0]/s[1])(Image.open(f"{OUT}/{p['id']:03d}.webp").size), 4)})
    for k in c["captions"]: pass
    json.dump(c, open(CONTENT, "w"), ensure_ascii=False, indent=1)
    data = {"title": c["title"], "subtitle": c["subtitle"], "cover": c["cover"], "days": days, "intro": c.get("intro"), "v": int(__import__("time").time())}
    open(f"{ROOT}/site/data/data.js", "w").write("window.TRIP = " + json.dumps(data, ensure_ascii=False) + ";\n")
    print(len(idx), "photos,", len(days), "days")
