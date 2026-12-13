# -*- coding: utf-8 -*-
"""_gl_topic_sync.py — 把 _narration.txt 的定稿旁白写回 topic 文件，并核对句数/字数/禁语"""
import pathlib
import re

BASE = pathlib.Path(r"D:\qjcNetDiskDownload\deepseek-harness\project\103")
nar = [l.strip() for l in (BASE / "runs/gl-1-01/_narration.txt").read_text(encoding="utf-8").splitlines() if l.strip()]
topic = BASE / "runs/gl-1-01/topic-gl-1-01.md"
t = topic.read_text(encoding="utf-8")
head, _, _ = t.partition("## 口播稿")
chars = sum(len(re.sub(r"^\d+\.\s*", "", l)) for l in nar)
head = re.sub(r"旁白 54 句／约 1\.5 千字", f"旁白 {len(nar)} 句／{chars} 字", head)
head = re.sub(r"54 句／约 1\.5 千字，标点计", f"{len(nar)} 句／{chars} 字，标点计", head)
topic.write_text(head + "## 口播稿（逐句，供 TTS；%d 句／%d 字，标点计）\n\n" % (len(nar), chars)
                + "\n".join(nar) + "\n", encoding="utf-8")
print("topic 同步：", len(nar), "句", chars, "字")
for w in ("综上", "由此可见", "所谓", "具有重要意义", "高级感", "考研"):
    if w in head:
        print("表头含禁语", w)
