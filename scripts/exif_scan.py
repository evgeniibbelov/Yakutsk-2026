import os, json
from PIL import Image, ExifTags
from datetime import datetime
SRC = "originals_copy"
rows = []
for n in sorted(os.listdir(SRC)):
    if not n.lower().endswith((".jpg", ".jpeg")): continue
    p = os.path.join(SRC, n)
    dt = None
    try:
        ex = Image.open(p).getexif()
        sub = ex.get_ifd(0x8769)
        s = sub.get(36867) or sub.get(36868) or ex.get(306)
        if s: dt = datetime.strptime(s.strip()[:19], "%Y:%m:%d %H:%M:%S").isoformat()
    except Exception as e: pass
    src = "exif"
    if not dt:
        dt = datetime.fromtimestamp(os.stat(p).st_mtime).isoformat(); src = "mtime"
    rows.append({"name": n, "dt": dt, "src": src, "size": os.path.getsize(p)})
rows.sort(key=lambda r: (r["dt"], r["name"]))
json.dump(rows, open("photos_index.json", "w"), ensure_ascii=False, indent=1)
from collections import Counter
print(Counter(r["src"] for r in rows))
for d, c in sorted(Counter(r["dt"][:10] for r in rows).items()): print(d, c)
