# -*- coding: utf-8 -*-
"""_archive_stage.py — 整理《专业制图》教材工程的网盘归档包并生成 SHA256 清单。

用法:
  python _archive_stage.py            # 生成归档包（tar.gz）＋manifest 到 _archive/
  python _archive_stage.py --verify   # 只校验当前文件与已有 manifest 是否一致

产出:
  _archive/专业制图_教材工程_v1.0.tar.gz      教材读本 DOCX＋教师手册 DOCX＋读本/手册源文＋教学配套＋核心文档
  _archive/manifest_专业制图_v1.0.json        逐件 SHA256 + 字节数
  _archive/专业制图_教材工程_v1.0.sha256.txt  纯 SHA256 清单（给人看的）

说明：
  - 旧口径材料（_retired_old/）与进度文件（交接记录/_batch_state）不进入归档。
  - 配图（_figures/）与交互卡（线上实践/）不进入本包：配图版 DOCX v1.1 随配图包另卷归档。
  - 本脚本冻结为 v1.0 教材工程，只收 `*_v1.0.docx`；配图补产后的 v1.1 不得混入 v1.0 归档。
"""
import argparse
import hashlib
import json
import pathlib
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
    """收集本轮活跃交付文件（相对 ROOT 的路径）。"""
    items = []

    # 1) 装配 DOCX（v1.0 冻结口径；v1.1 配图版另行随配图包归档）
    for p in sorted((ROOT / "装配").glob("*_v1.0.docx")):
        items.append(("装配", p))

    # 2) 读本与教师手册源文
    for p in sorted((ROOT / "_chapters").glob("ch*.md")):
        items.append(("读本源文", p))
    for p in sorted((ROOT / "_manual").glob("ch*.md")):
        items.append(("教师手册", p))
    for p in sorted((ROOT / "_manual").glob("_*.md")):
        items.append(("教师手册", p))

    # 3) 核心文档
    for nm in ("课程定位_14733_事实核实_v1.md", "00_调研与教材编写方案_v0.1.md",
               "_book_bible.md"):
        p = ROOT / nm
        if p.exists():
            items.append(("核心文档", p))

    # 4) 教学配套（现行口径）
    for nm in ("专业制图_课程教学纲要_v1.md", "专业制图_阶段练习卷_v1.md",
               "专业制图_阶段练习卷_参考答案_v1.md", "专业制图_练习题库_v1.md",
               "专业制图_练习题库_v1_答案.csv"):
        p = ROOT / nm
        if p.exists():
            items.append(("教学配套", p))

    # 去重
    seen, out = set(), []
    for sub, p in items:
        key = str(p.resolve())
        if key not in seen:
            seen.add(key)
            out.append((sub, p))
    return out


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


def verify(items):
    mpath = STAGE / f"manifest_{NAME}.json"
    if not mpath.exists():
        print("缺 manifest：", mpath)
        return False
    old = json.loads(mpath.read_text(encoding="utf-8"))
    cur = build_manifest(items)
    if old == cur:
        print(f"manifest 一致：{len(cur)} 件")
        return True
    old_map = {m["path"]: m for m in old}
    cur_map = {m["path"]: m for m in cur}
    for k in sorted(set(old_map) | set(cur_map)):
        if old_map.get(k) != cur_map.get(k):
            print("差异：", k, old_map.get(k), "->", cur_map.get(k))
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", action="store_true")
    args = ap.parse_args()

    items = collect()
    if not items:
        print("无可归档产物")
        return 1
    by_sub = {}
    for sub, p in items:
        by_sub.setdefault(sub, []).append(p)
    print(f"待归档 {len(items)} 件：")
    for k, v in sorted(by_sub.items()):
        tot = sum(x.stat().st_size for x in v)
        print(f"  {k}: {len(v)} 件 / {tot/1024:.1f} KB")

    if args.verify:
        ok = verify(items)
        return 0 if ok else 1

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
    return 0


if __name__ == "__main__":
    sys.exit(main())
