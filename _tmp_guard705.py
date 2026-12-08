import io

p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\gc-7-05\code\index.html"
s = io.open(p, encoding="utf-8").read()

old_err = "  if(!im.complete||!im.naturalWidth)throw new Error('P103_ASSET_ERROR: 教材图 7-6 尚未解码');\n"
new_err = "  const imReady=!!(im&&im.complete&&im.naturalWidth);\n"
assert s.count(old_err) == 1, s.count(old_err)
s = s.replace(old_err, new_err)

old_draw = ("  const scale=Math.min(w/im.naturalWidth,h/im.naturalHeight)*(.96+.04*enter);\n"
            "  const dw=im.naturalWidth*scale,dh=im.naturalHeight*scale;\n"
            "  const dx=x+(w-dw)/2,dy=y+(h-dh)/2;\n"
            "  ctx.save();ctx.globalAlpha=exit;ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip();ctx.drawImage(im,dx,dy,dw,dh);ctx.restore();\n")
new_draw = ("  if(imReady){\n"
            "    const scale=Math.min(w/im.naturalWidth,h/im.naturalHeight)*(.96+.04*enter);\n"
            "    const dw=im.naturalWidth*scale,dh=im.naturalHeight*scale;\n"
            "    const dx=x+(w-dw)/2,dy=y+(h-dh)/2;\n"
            "    ctx.save();ctx.globalAlpha=exit;ctx.beginPath();ctx.rect(x,y,w,h);ctx.clip();ctx.drawImage(im,dx,dy,dw,dh);ctx.restore();\n"
            "  }\n")
assert s.count(old_draw) == 1, s.count(old_draw)
s = s.replace(old_draw, new_draw)
io.open(p, "w", encoding="utf-8").write(s)
print("guarded 7-05 asset draw")