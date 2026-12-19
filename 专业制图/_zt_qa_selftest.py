# -*- coding: utf-8 -*-
"""_zt_qa_selftest.py — 对 _zt_seed_qa 的 ass 解析/句匹配/ts 换算做离线合成样本验证。"""
import importlib.util
import shutil
import tempfile
from pathlib import Path

spec = importlib.util.spec_from_file_location(
    "ztqa", r"D:\qjcNetDiskDownload\deepseek-harness\project\103\专业制图\_zt_seed_qa.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

tmp = Path(tempfile.mkdtemp())
(tmp / "storyboard.md").write_text(
    "## Narration\n1. 第一句测试。\n2. 第二句｜带呼吸标记。\n", encoding="utf-8")
ass = tmp / "final.ass"
ass.write_text("""[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Microsoft YaHei,48,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,20,20,54,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.00,0:00:05.00,Default,,0,0,0,,第一句测试。
Dialogue: 0,0:00:05.46,0:00:10.64,Default,,0,0,0,,第二句  带呼吸标记。
""", encoding="utf-8")

ds, st = m._ass_parse(ass)
print("dialogues:", len(ds), "| style:", st)
narr = m._narration_texts(tmp)
print("narr:", narr)
norm = m._norm if callable(getattr(m, "_norm", None)) else (
    lambda s: s.replace("\\N", "").replace("｜", "").replace(" ", ""))
ok = all(norm(ds[i]["text"])[:10] == norm(narr[i])[:10] for i in range(len(ds)))
print("texts_match:", ok)
print("ts2sec(0:00:05.46) =", m._ts2sec("0:00:05.46"))
print("band: 48+54 =", 48 + 54, "<=150 ->", (48 + 54) <= 150)
assert len(ds) == 2 and st["Fontsize"] == 48 and st["MarginV"] == 54
assert ok
assert abs(m._ts2sec("0:00:05.46") - 5.46) < 1e-6
shutil.rmtree(tmp)
print("SELFTEST PASS")
