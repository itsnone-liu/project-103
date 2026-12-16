# -*- coding: utf-8 -*-
"""_ls_seed_assets.py — 把景观设计基础读本配图拷进 runs/<seg>/code/assets（只放正名，不建别名）

2026-12-17 教训（ls-7-03）：astra 生成的 web2d 代码会写
  const extra = Object.keys(injected()).filter(x => !files.includes(x) && /\\.(png|jpe?g|webp)$/i.test(x))
把"除 files 以外的图片"当成第二张图，于是同图别名被当成另一张——主图被压到半高（594×269）＋下方重复缩略图。
项目（构成/设计表达/室内）历史上的多别名法在新代码里会害人；景观课一律只放正名 fig-NN-MM.png。
"""
import shutil
from pathlib import Path

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
FIG = WD / "景观设计基础" / "_figures" / "png"

MAP = {"ls-7-03": ["07-04", "07-05"]}

for seg, fids in MAP.items():
    dst = WD / "runs" / seg / "code" / "assets"
    dst.mkdir(parents=True, exist_ok=True)
    # 清掉旧别名（若有）
    keep = {f"fig-{fid}.png" for fid in fids}
    for old in dst.glob("*.png"):
        if old.name not in keep:
            old.unlink()
            print(f"  rm alias {old.name}")
    for fid in fids:
        src = FIG / f"fig-{fid}.png"
        assert src.exists(), src
        shutil.copyfile(src, dst / f"fig-{fid}.png")
        print(f"{seg} <- fig-{fid}.png")
