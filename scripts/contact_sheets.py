import json, os
from PIL import Image, ImageDraw, ImageFont, ImageOps
rows = json.load(open("photos_index.json"))
OUT = "contact_sheets"; os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT): os.remove(os.path.join(OUT, f))
for i, r in enumerate(rows, 1): r["id"] = i
json.dump(rows, open("photos_index.json", "w"), ensure_ascii=False, indent=1)
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 22)
T, COLS, PER = 300, 6, 48
days = {}
for r in rows: days.setdefault(r["dt"][:10], []).append(r)
for d, rs in days.items():
    for s in range(0, len(rs), PER):
        chunk = rs[s:s+PER]; nrows = (len(chunk)+COLS-1)//COLS
        sheet = Image.new("RGB", (COLS*(T+6)+6, nrows*(T+6)+6), (20,20,20))
        dr = ImageDraw.Draw(sheet)
        for k, r in enumerate(chunk):
            im = Image.open(os.path.join("originals_copy", r["name"])); im.draft("RGB", (T*2, T*2))
            im = ImageOps.exif_transpose(im).convert("RGB"); im.thumbnail((T, T))
            x, y = 6+(k%COLS)*(T+6), 6+(k//COLS)*(T+6)
            sheet.paste(im, (x+(T-im.width)//2, y+(T-im.height)//2))
            lab = f"{r['id']} {r['dt'][11:16]}"
            dr.rectangle([x, y, x+120, y+28], fill=(0,0,0)); dr.text((x+4, y+2), lab, fill=(255,255,0), font=font)
        sheet.save(f"{OUT}/{d}_{s//PER+1:02d}.jpg", quality=80)
print(sorted(os.listdir(OUT)))
