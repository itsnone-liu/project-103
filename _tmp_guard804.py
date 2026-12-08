import io

p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\gc-8-04\code\index.html"
s = io.open(p, encoding="utf-8").read()
old = ("    const img = resolveTextbookAsset();\n"
       "    if (!img.complete || !img.naturalWidth) {\n"
       "      throw new Error('P103_ASSET_ERROR: 教材图 8-5 尚未解码完成');\n"
       "    }\n")
new = ("    let img = null;\n"
       "    try { img = resolveTextbookAsset(); } catch (e) { img = null; }\n"
       "    const imgReady = !!(img && img.complete && img.naturalWidth);\n")
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
print("guarded 8-04 asset")