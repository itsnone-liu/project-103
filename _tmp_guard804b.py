import io

p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\gc-8-04\code\index.html"
s = io.open(p, encoding="utf-8").read()
old = "    ctx.drawImage(img, 0, 0, fw, fh);\n"
new = "    if (imgReady) ctx.drawImage(img, 0, 0, fw, fh);\n"
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
print("guarded drawImage 8-04")