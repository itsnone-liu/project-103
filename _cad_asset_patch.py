# _cad_asset_patch.py — index.html 资产候选路径收窄（只留实际存在的组合，消 netfail 噪声）
from pathlib import Path

p = Path("runs/cad-3-02/code/index.html")
t = p.read_text(encoding="utf-8")

old1 = 'const files=["fig-3-2.jpg","fig-3-2.png","fig-3-2.jpeg","fig-3-2.webp","fig_3_2.jpg","fig_3_2.png"];'
new1 = 'const files=["fig-3-2.jpg","fig-3-2.png","fig-3-2.jpeg","fig-3-2.webp"];'
old2 = 'for(const dir of ["./assets/","./code/assets/","./"])'
new2 = 'for(const dir of ["./assets/"])'

assert old1 in t, "锚串1未命中"
assert old2 in t, "锚串2未命中"
t = t.replace(old1, new1).replace(old2, new2)
p.write_text(t, encoding="utf-8")
print("patched OK")
print("剩余 fig_3_2 引用:", t.count("fig_3_2"))
print("剩余 ./code/assets 引用:", t.count("./code/assets/"))
print("剩余 裸 ./ 目录试探:", t.count('","./")'))
