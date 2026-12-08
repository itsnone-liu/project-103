"""B3 后端决策固化：批内统一 WEB_2D（纸面色板＋真色实验块＋确定性 2D 画布）。

用法: python _b3_decide.py gc-7-02 [gc-7-03 ...]
"""
import json
import sys
from pathlib import Path

WD = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")

REASON = ("批内统一 WEB_2D：纸面色板＋真色实验块＋读数卡，单变量两版同框与教材图角标"
          "都由 2D 画布确定性绘制，避免无头 WebGL 光栅化色偏（与 6-01…6-05 一致）。")

for seg in sys.argv[1:]:
    p = WD / "runs" / seg / "decision.json"
    p.parent.mkdir(parents=True, exist_ok=True)
    old = {}
    if p.exists():
        try:
            old = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            old = {}
    d = {
        "backend": "WEB_2D",
        "reason": REASON,
        "alternative": old.get("alternative"),
        "risk": "材质与光泽靠绘制与标注表达，不是物理渲染；用读数卡与打样对照补足可信度。",
        "why_not": {
            "custom": "三维/写实材质需要 WebGL，无头软渲染易色偏，且离线资源风险高。",
            "manim": "数学对象强，纸面信息图与中文排版弱。",
        },
    }
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
    print(seg, "-> WEB_2D", p.stat().st_size, "B")