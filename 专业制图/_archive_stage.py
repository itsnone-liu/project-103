# -*- coding: utf-8 -*-
"""_archive_stage.py — 整理《专业制图》教材工程的网盘归档包并生成 SHA256 清单。

用法:
  python _archive_stage.py            # 生成归档包（tar.gz）＋manifest 到 _archive/
  python _archive_stage.py --verify   # 只校验本地产物清单

产出:
  _archive/专业制图_教材工程_v1.0.tar.gz      读本 DOCX（两版）＋手册 DOCX＋配图 96 幅＋源文件
  _archive/manifest_专业制图_v1.0.json        逐件 SHA256 + 字节数
  _archive/专业制图_教材工程_v1.0.sha256.txt  纯 SHA256 清单（给人看的）
"""
import argparse
import hashlib
import json
import os
import pathlib
import shutil
import sys
import tarfile

sys.stdout.reconfigure(encoding="utf-8")

ROOT = pathlib.Path(__file__).resolve().parent
STAGE = ROOT / "_archive"
NAME = "专业制图_教材工程_v1.0"


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1024 * 1024), b""):
            h.update(b)
    return h.hexdigest()


def collect():
    """收集要归档的结果文件（相对 ROOT 的路径）。只收结果文件，源文件另计。"""
    items = []
    # 1) 装配 DOCX
    for p in sorted((ROOT / "装配").glob("*.docx")):
        items.append(("装配", p))
    # 2) 配图 PNG（成品）
    for p in sorted((ROOT / "_figures" / "png").glob("fig-*.png")):
        items.append((f"配图96幅/PNG/{p.stem[:2]}", p))
    # 3) 配图 SVG 源
    for p in sorted((ROOT / "_figures" / "svg").glob("fig-*.svg")):
        items.append((f"配图96幅/SVG/{p.stem[:2]}", p))
    # 4) 读本与手册源文
    for p in sorted((ROOT / "_chapters").glob("ch*.md")):
        items.append(("读本源文", p))
    for p in sorted((ROOT / "_manual").glob("ch*.md")):
        items.append(("教师手册条目", p))
    for p in sorted((ROOT / "_manual").glob("_*.md")):
        items.append(("教师手册条目", p))
    # 5) 核心文档
    for nm in ("考试大纲_14733_课程事实核实_v1.md", "00_调研与教材编写方案_v0.1.md",
               "_book_bible.md", "figure_catalog.md"):
        p = ROOT / nm
        if p.exists():
            items.append(("核心文档", p))
    # 6) 考务件（若已产出）
    for p in sorted(ROOT.glob("专业制图_*.md")):
        items.append(("考务件", p))
    for p in sorted(ROOT.glob("专业制图_*.csv")):
        items.append(("考务件", p))
    # 7) 交互卡（若已产出）
    labs = ROOT / "线上实践" / "labs"
    if labs.exists():
        for p in sorted(labs.rglob("*")):
            if p.is_file() and p.suffix in (".html", ".md", ".json", ".js"):
                items.append(("线上实践", p))
    return items


def build_manifest(items):
    man = []
    for sub, p in items:
        rel = f"{sub}/{p.name}"
        man.append({
            "path": rel,
            "bytes": p.stat().st_size,
            "sha256": sha256(p),
        })
    return man


def write_tar(items, out):
    with tarfile.open(out, "w:gz") as tf:
        for sub, p in items:
            tf.add(p, arcname=f"{NAME}/{sub}/{p.name}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    items = collect()
    if not items:
        print("无可归档产物"); return
    by_sub = {}
    for sub, p in items:
        by_sub.setdefault(sub, []).append(p)
    print(f"待归档 {len(items)} 件：")
    for k, v in sorted(by_sub.items()):
        tot = sum(x.stat().st_size for x in v)
        print(f"  {k}: {len(v)} 件 / {tot/1024:.1f} KB")

    if args.verify:
        return

    STAGE.mkdir(parents=True, exist_ok=True)
    man = build_manifest(items)
    mpath = STAGE / f"manifest_{NAME}.json"
    mpath.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
    print("写", mpath.name)

    spath = STAGE / f"{NAME}.sha256.txt"
    spath.write_text("\n".join(f"{m['sha256']}  {m['path']}" for m in man) + "\n", encoding="utf-8")
    print("写", spath.name)

    tar = STAGE / f"{NAME}.tar.gz"
    write_tar(items, tar)
    print("写", tar.name, f"{tar.stat().st_size/1024/1024:.2f} MB")
    print(f"SHA256 {sha256(tar)}")


if __name__ == "__main__":
    main()
