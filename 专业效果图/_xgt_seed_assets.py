# -*- coding: utf-8 -*-
r"""_xgt_seed_assets.py — 按 spec 把读本配图拷进 runs/<seg>/code/assets（只放正名）。

xgt 读本配图 PNG 在 专业效果图\_figures\png（1600×1200，_figs_render 产物）。
2026-12-17 教训（ls-7-03）：别名会被 sol 的
  Object.keys(injected()).filter(x => !files.includes(x))
误当"第二张图"，主线整课一律只放正名 fig-NN-MM.png，多余 png 删掉。
必须在 codegen 阶段前运行（assets 与 index.html 同目录，删 code/ 即丢图——
mz-7-04 教训③：删 runs/<seg>/code 后必须重放对证图，否则 ERR_FILE_NOT_FOUND）。
"""
import json
import shutil
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FIG = ROOT / "专业效果图" / "_figures" / "png"
SEED_SPEC = ROOT / "专业效果图" / "_xgt_seed_spec.json"
SPECS = [SEED_SPEC] + list((ROOT / "专业效果图").glob("_xgt_b*_spec.json"))

for spec in SPECS:
    for sp in json.loads(spec.read_text(encoding="utf-8"))["segments"]:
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
