# _scan_gate.py — 复刻 produce.py v5 参数级判别，列出 gc 代码全部触发点（只读不改）
import re, sys

TXTFN = r"(?:text|fillText|wrap|fitText|fit|txt|drawText|label)"

def v5_scan(cc: str):
    vv = []
    for _m in re.finditer(r"function\s+(\w+)\s*\([^)]*\)\s*\{", cc):
        _depth, _j = 1, _m.end()
        while _depth and _j < len(cc) and _j < _m.end() + 3000:
            if cc[_j] == "{":
                _depth += 1
            elif cc[_j] == "}":
                _depth -= 1
            _j += 1
        _body = cc[_m.end():_j]
        if _body.lstrip().startswith(("return", "/*")):
            continue
        _strip = "\n".join(_l for _l in _body.split("\n") if not _l.strip().startswith(("//", "/*", "*")))
        for _cm in re.finditer(r"\b" + TXTFN + r"\s*\(", _strip):
            _args, _d, _k, _cur = [], 0, _cm.end(), ""
            while _k < len(_strip) and _k < _cm.end() + 300:
                _ch = _strip[_k]
                if _ch in "([{":
                    _d += 1; _cur += _ch
                elif _ch in ")]}":
                    if _d == 0:
                        _args.append(_cur); break
                    _d -= 1; _cur += _ch
                elif _ch == "," and _d == 0:
                    _args.append(_cur); _cur = ""
                else:
                    _cur += _ch
                _k += 1
            if len(_args) < 4 or not _args[2].strip().isdigit():
                continue
            # helper 首参为 ctx/group 时（text(g,"标签",x,y,size)），args[1] 是字符串、args[2] 其实是 x
            if _args[1].strip().startswith(('"', "'", "`")):
                continue
            if not (930 <= int(_args[2].strip()) <= 1079):
                continue
            _size = next((a for a in _args[3:5] if a.strip().isdigit() and int(a.strip()) >= 26), None)
            if _size is not None and not _args[0].strip().startswith(('"', "'", "`")):
                vv.append((_m.group(1), _strip[_cm.start():_cm.start()+90].replace("\n", " ")))
    return vv

cc = open(sys.argv[1], encoding="utf-8").read()
hits = v5_scan(cc)
print(f"v5 触发 {len(hits)} 处：")
for fn, frag in hits:
    print(f"  [{fn}] {frag}")
# 附加：粗扫全文件中 y 字面量真落在 930-1079 的 TXTFN 调用（真字幕带嫌疑，含字符串首参）
raw = [l.strip() for l in cc.split("\n")
       if re.search(TXTFN + r"\s*\(\s*[\"'`].*[\"'`]\s*,\s*[\w\$\.\[\]\(\)]+\s*,\s*(9[3-9]\d|10[0-7]\d)\s*,", l)]
print(f"\n固定标签落在 y∈[930,1079]（放行类，参考）: {len(raw)}")
for l in raw[:6]:
    print(f"  {l[:100]}")
