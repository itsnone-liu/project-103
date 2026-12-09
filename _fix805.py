# -*- coding: utf-8 -*-
"""8-05：字幕带只铺底（旁白交给 .ass），教材图卡片收在 y940 以上，角标移到卡片右上外侧。"""
import io

P = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\gc-8-05\code\index.html"
s = io.open(P, encoding="utf-8").read()

old = '''function drawCaption(i){
  ctx.fillStyle=COLORS.ink;ctx.fillRect(0,956,W,124);
  ctx.fillStyle=COLORS.teal;ctx.fillRect(52,979,7,58);
  wrapText(narration[i],78,1017,1780,31,COLORS.paper,500,12);
}'''
new = '''function drawCaption(i){
  // 字幕带只铺底，旁白文字一律由 mux 的 .ass 单层烧制（避免重影）
  ctx.fillStyle=COLORS.ink;ctx.fillRect(0,950,W,130);
  ctx.fillStyle=COLORS.teal;ctx.fillRect(52,962,7,106);
}'''
assert s.count(old) == 1
s = s.replace(old, new)

old2 = "const BOX = { x: 300.0, y: 150.0, w: 1320.0, h: 825.0 };"
new2 = "const BOX = { x: 300.0, y: 130.0, w: 1320.0, h: 700.0 };"
assert s.count(old2) == 1
s = s.replace(old2, new2)

old3 = "const TAG = '教材图 8-3', TAGX = 1230.0, TAGY = 1022.0;"
new3 = "const TAG = '教材图 8-3', TAGX = 1420.0, TAGY = 110.0;"
assert s.count(old3) == 1
s = s.replace(old3, new3)

io.open(P, "w", encoding="utf-8").write(s)
print("8-05 patched")