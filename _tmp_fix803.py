import io

p = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\gc-8-03\code\index.html"
s = io.open(p, encoding="utf-8").read()
old = ('        ["顶","墙","地"].forEach((r,q)=>box(x,465+q*82,350,60,8,rgba(C.paper2,.85),rgba(C.ink2,.18),1));\n'
       '        txt(r,x-16,505+q*82,21,C.ink2,600,"right");\n')
new = ('        ["顶","墙","地"].forEach((r,q)=>{box(x,465+q*82,350,60,8,rgba(C.paper2,.85),rgba(C.ink2,.18),1);\n'
       '          txt(r,x-16,505+q*82,21,C.ink2,600,"right");});\n')
assert s.count(old) == 1, s.count(old)
s = s.replace(old, new)
io.open(p, "w", encoding="utf-8").write(s)
print("fixed r scope in 8-03")