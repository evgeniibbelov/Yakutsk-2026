"""Накладывает музыку на Yakutia_2026.mp4 -> Yakutia_2026_music.mp4 (видео не перекодируется).
Список отрезков: (файл в music/, с секунды, до секунды). Стыки: переход внахлёст 2,5 с."""
import subprocess, os, glob, unicodedata
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
M = os.path.join(ROOT, "music")
XF, DUR = 2.5, 881
def f(part):
    for p in glob.glob(M + "/*"):
        if part.lower() in unicodedata.normalize("NFC", os.path.basename(p)).lower(): return p
    raise SystemExit("нет файла: " + part)
TRACKS = [
    ("Струсберг", 0, 98), ("Визбор", 10.5, 81.5), ("Бутырин", 3, 118), ("Гимн Республики", 5, 59.5),
    ("Белый день", 108, 124), ("Осенний перелёт", 5, 52), ("Египтянин", 55, 117), ("Белый день", 135, 155),
    ("Brassens", 9, 27), ("Северное горловое", 3, 76), ("Ухнем", 62.5, 80.5), ("Привет с большого", 62, 81), ("Про комаров", 56, 102), ("Белое безмолвие", 100, 161), ("Если я заболею", 0, 129),
]
# Отдельный трек с фиксированной позицией на видео: (файл, с песни, позиция на видео с)
TAIL = ("Прогулка по городу", 0, 13*60+30)
cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", os.path.join(ROOT, "Yakutia_2026.mp4")]
for n, _, _ in TRACKS: cmd += ["-i", f(n)]
cmd += ["-i", f(TAIL[0])]
fc, total = [], 0.0
for i, (n, a, b) in enumerate(TRACKS):
    fx = ",afade=t=in:d=1.5" if i == 0 else ""
    fc.append(f"[{i+1}:a]atrim={a}:{b},asetpts=PTS-STARTPTS{fx}[s{i}]")
    total += (b - a) - (XF if i else 0)
prev = "s0"
for i in range(1, len(TRACKS)):
    fc.append(f"[{prev}][s{i}]acrossfade=d={XF}:c1=tri:c2=tri[m{i}]"); prev = f"m{i}"
fc.append(f"[{prev}]afade=t=out:st={total-XF}:d={XF}[main]")
tl = DUR - TAIL[2]
fc.append(f"[{len(TRACKS)+1}:a]atrim={TAIL[1]}:{TAIL[1]+tl},asetpts=PTS-STARTPTS,afade=t=in:d={XF},afade=t=out:st={tl-3}:d=3,adelay={int(TAIL[2]*1000)}:all=1[tail]")
fc.append(f"[main][tail]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={DUR}[a]")
cmd += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(DUR),
        "-movflags", "+faststart", os.path.join(ROOT, "Yakutia_2026_music.mp4")]
subprocess.run(cmd, check=True); print("музыка до", total, "с")
