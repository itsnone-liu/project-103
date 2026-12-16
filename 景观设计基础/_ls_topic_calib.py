# -*- coding: utf-8 -*-
"""_ls_topic_calib.py — 口播字数/音节校准：把数字转成中文读法后比较 ine-3-02 与 ls-7-03"""
import re
from pathlib import Path

ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

D = "零一二三四五六七八九"


def int2cn(s: str) -> str:
    n = int(s)
    if n == 0:
        return "零"
    if n < 10:
        return D[n]
    if n < 20:
        return "十" + (D[n % 10] if n % 10 else "")
    if n < 100:
        return D[n // 10] + "十" + (D[n % 10] if n % 10 else "")
    if n < 1000:
        r = D[n // 100] + "百"
        rem = n % 100
        if rem == 0:
            return r
        if rem < 10:
            return r + "零" + D[rem]
        return r + (D[rem // 10] + "十" + (D[rem % 10] if rem % 10 else ""))
    if n < 10000:
        r = D[n // 1000] + "千"
        rem = n % 1000
        if rem == 0:
            return r
        if rem < 100:
            return r + "零" + int2cn(str(rem))
        return r + int2cn(str(rem))
    return str(n)


def norm(text: str) -> str:
    # 百分数
    def pct(m):
        v = m.group(1)
        return "百分之" + norm(v)
    text = re.sub(r"(\d+(?:\.\d+)?)%", pct, text)
    # 小数
    def dec(m):
        a, b = m.group(1), m.group(2)
        return int2cn(a) + "点" + "".join(D[int(c)] for c in b)
    text = re.sub(r"(\d+)\.(\d+)", dec, text)
    # 整数
    text = re.sub(r"\d+", lambda m: int2cn(m.group(0)), text)
    return text


def load(p: Path):
    body = p.read_text(encoding="utf-8").split("## 口播稿")[1]
    lines = [l.strip() for l in body.splitlines() if re.match(r"^\d+\.\s", l.strip())]
    return [re.sub(r"^\d+\.\s*", "", l) for l in lines]


for name, p in [("ine-3-02", ROOT / "runs" / "ine-3-02" / "topic-ine-3-02.md"),
                ("ls-7-03", ROOT / "runs" / "ls-7-03" / "topic-ls-7-03.md")]:
    texts = load(p)
    raw = sum(len(x) for x in texts)
    nz = [norm(x) for x in texts]
    spoken = sum(len(re.sub(r"[，。：；、？！—（）\s]", "", x)) for x in nz)
    print(f"{name}: 句数={len(texts)} 原始字数={raw} 读法字数(去标点)={spoken} 每秒读法字(按成片312.7s)={spoken / 312.658:.2f}")
