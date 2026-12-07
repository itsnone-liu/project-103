import json, subprocess, sys
from PIL import Image

SEG = sys.argv[1]
TIMES = [int(x) for x in sys.argv[2].split(",")]
BASE = rf"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\{SEG}"
FF = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\tools\ffmpeg\bin\ffmpeg.exe"

tim = json.load(open(rf"D:\qjcNetDiskDownload\deepseek-harness\project\103\audio\timing_{SEG}.json", encoding="utf-8"))
print(f"== {SEG} 时长 {tim['total']:.1f}s / {len(tim['starts'])} 句 ==")
for i, (s, t) in enumerate(zip(tim["starts"], tim["texts"]), 1):
    if i in (1, 5, 8, 17, 18, 29, 30, 40, 41, 50, 51, 52):
        print(f"  {i:>2} @{s:7.1f}s {t[:36]}")

for k, sec in enumerate(TIMES, 1):
    out = rf"{BASE}\out\frame-{k:02d}.jpg"
    subprocess.run([FF, "-y", "-ss", str(sec), "-i", rf"{BASE}\out\final_{SEG}.mp4",
                    "-frames:v", "1", "-q:v", "3", out], capture_output=True)

for k in range(1, len(TIMES) + 1):
    im = Image.open(rf"{BASE}\out\frame-{k:02d}.jpg").convert("RGB")
    px = im.load()
    W, H = im.size
    tot = 0; dark = 0; n = 0
    for y in range(0, H, 8):
        for x in range(0, W, 8):
            r, g, b = px[x, y]
            yv = 0.299 * r + 0.587 * g + 0.114 * b
            tot += yv; n += 1
            if yv < 60: dark += 1
    corners = [px[60, 60], px[W - 60, 60], px[60, H - 60], px[W - 60, H - 60]]
    ch = "#%02X%02X%02X" % corners[1]
    print(f"frame-{k:02d} t={TIMES[k-1]:>4}s  Y={tot/n:6.1f}  dark<{100*dark/n:4.1f}%  右上角纸色≈{ch}")
