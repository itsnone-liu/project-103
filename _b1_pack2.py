import json, hashlib, shutil, os

BASE = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
SEEDS = {
    "gc-2-02": ("骨架与基本形：骨格的规律与非规律（2.2）", 5),
    "gc-2-03": ("骨架与基本形：体检表五法则（2.3）", 183),
    "gc-2-04": ("构成七式：7式×3样＝21卡（2.4/2.5）", 175),
}
for seg, (seed, poster_t) in SEEDS.items():
    O = rf"{BASE}\runs\{seg}\out"
    T = json.load(open(rf"{BASE}\audio\timing_{seg}.json", encoding="utf-8"))
    # poster：取对证位帧
    src = rf"{O}\frame-{poster_t:02d}.jpg"
    if not os.path.exists(src):
        src = rf"{O}\frame-03.jpg"
    shutil.copy(src, rf"{O}\poster.jpg")
    for i in range(1, 7):
        shutil.copy(rf"{O}\frame-0{i}.jpg", rf"{O}\{seg}-frame-0{i}.jpg")
    man = {"course": "构成（平面、色彩、立体）", "model": "claude-opus-5-5 high (llmapi.pro)",
           "chars": sum(len(x) for x in T["texts"]), "duration_s": round(T["total"], 2),
           "sentences": len(T["starts"]), "seed": seed, "produced": "2026-12-07", "files": {}}
    for fn in [f"final_{seg}.mp4", f"final_{seg}.ass", "poster.jpg", "qa_sheet.jpg"]:
        b = open(rf"{O}\{fn}", "rb").read()
        man["files"][fn] = {"bytes": len(b), "sha256": hashlib.sha256(b).hexdigest()}
    json.dump(man, open(rf"{O}\_manifest.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(seg, "ok", man["chars"], "字", man["duration_s"], "s  poster=", os.path.basename(src))