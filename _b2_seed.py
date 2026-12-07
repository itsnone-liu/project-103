import shutil
from pathlib import Path

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FIG = WD / "构成" / "_figures" / "png"

MAP = {
    "gc-3-01": "3-1", "gc-3-02": "3-2", "gc-3-03": "3-4", "gc-3-04": "3-3", "gc-3-05": "3-5",
    "gc-4-01": "4-2", "gc-4-02": "4-6", "gc-4-03": "4-5", "gc-4-04": "4-7", "gc-4-05": "4-1",
    "gc-5-01": "5-7", "gc-5-02": "5-1", "gc-5-03": "5-4", "gc-5-04": "5-6", "gc-5-05": "5-3",
}

for seg, fid in MAP.items():
    src = FIG / f"fig-{fid}.png"
    assert src.exists(), src
    dst = WD / "runs" / seg / "code" / "assets"
    dst.mkdir(parents=True, exist_ok=True)
    flat = fid.replace("-", "")
    names = [f"fig-{fid}.png", f"fig{flat}.png", f"{fid}.png", f"figure-{fid}.png",
             f"textbook-{fid}.png", f"教材图{flat}.png"]
    for n in names:
        shutil.copyfile(src, dst / n)
    print(seg, fid, len(names), "aliases")