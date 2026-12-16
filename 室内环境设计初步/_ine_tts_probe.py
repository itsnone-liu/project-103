# -*- coding: utf-8 -*-
"""P103 probe: measure TTS duration of ine-3-02 narration before storyboard."""
import json, os, re, subprocess, sys
from pathlib import Path
ROOT = Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
sys.path.insert(0, str(ROOT))
topic = (ROOT / "runs" / "ine-3-02" / "topic-ine-3-02.md").read_text(encoding="utf-8")
i = topic.find("## 口播稿")
sents = [l.split(". ", 1)[1].strip() for l in topic[i:].splitlines() if re.match(r"^\d+\. ", l)]
print("n_sent", len(sents), "chars", sum(len(s) for s in sents))
scene = {"title": "ine-3-02-probe", "voice": os.environ.get("P103_VOICE", "cosy:cosyvoice-v2/longxiaochun_v2"),
         "bgm": {"file": "bgm/Wholesome.mp3", "gain": 0.13}, "rate_base": -8, "gap": 0.25, "tail": 1.5,
         "sentences": [{"text": s, "pause_after": 0.25} for s in sents]}
sp = ROOT / "audio" / "scene_ine-3-02-probe.json"
sp.write_text(json.dumps(scene, ensure_ascii=False, indent=2), encoding="utf-8")
r = subprocess.run([sys.executable, str(ROOT / "audio.py"), "tts", str(sp)], capture_output=True, text=True, encoding="utf-8", errors="replace")
print("rc", r.returncode, (r.stdout or "")[-400:], (r.stderr or "")[-300:])
tp = ROOT / "audio" / "timing_ine-3-02-probe.json"
if tp.exists():
    t = json.loads(tp.read_text(encoding="utf-8"))
    print("TOTAL", t["total"])
