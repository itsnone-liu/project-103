# -*- coding: utf-8 -*-
"""_mz_b3_assets.py — 按 _mz_b3_spec.json 把读本配图拷进 runs/<seg>/code/assets（只放正名）。

mz 读本配图 PNG 在 D:\AI-Teaching-Assistant\output\模型制作\_figures\png（1600×1200）。
2026-12-17 教训（ls-7-03）：别名会被 sol 的
  Object.keys(injected()).filter(x => !files.includes(x))
误当"第二张图"，主线整课一律只放正名 fig-NN-MM.png，多余 png 删掉。
必须在 codegen 阶段前运行（assets 与 index.html 同目录，删 code/ 即丢图）。
空 figures 段（如 mz-8-04 数控谱系段）：目录建好、多余 png 清空、不拷图。
"""
import json
import shutil
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FIG = Path(r"D:\AI-Teaching-Assistant\output\模型制作\_figures\png")
SPEC = json.loads((ROOT / "模型制作" / "_mz_b3_spec.json").read_text(encoding="utf-8"))

for sp in SPEC["segments"]:
    seg = sp["seg"]
    dst = ROOT / "runs" / seg / "code" / "assets"
    dst.mkdir(parents=True, exist_ok=True)
    keep = {f"{f}.png" for f in sp["figures"]}
    for old in dst.glob("*.png"):
        if old.name not in keep:
            old.unlink()
            print(f"  rm {seg}/{old.name}")
    for f in sp["figures"]:
        src = FIG / f"{f}.png"
        assert src.exists(), src
        if not (dst / src.name).exists():
            shutil.copyfile(src, dst / src.name)
        print(f"{seg} <- {src.name} ({src.stat().st_size:,} B)")
print("assets done")
