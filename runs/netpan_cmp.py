# netpan_cmp.py — 根级课程目录 vs 103/ 同名目录 比对（读两份 survey json）
import json

R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
s103 = json.loads(open(R + r"\runs\_netpan_survey.json", encoding="utf-8").read())["/apps/ss2archive/103"]
sroot = json.loads(open(R + r"\runs\_netpan_survey_root.json", encoding="utf-8").read())

in103 = {c["name"]: c for c in s103["children"] if c["isdir"]}


def flat(node, prefix, acc):
    for c in node["children"] or []:
        rel = prefix + c["name"]
        if c["isdir"]:
            flat(c, rel + "/", acc)
        else:
            acc[rel] = (c["size"], c["mtime"])


def tally(n):
    if n["isdir"]:
        f = b = 0
        for c in n["children"] or []:
            cf, cb = tally(c)
            f += cf; b += cb
        return f, b
    return 1, n["size"]


# 1) 总账
tf = tb = 0
for c, tree in sroot.items():
    f, b = tally(tree)
    tf += f; tb += b
    dup = " ←与103/同名" if c in in103 else ""
    print("%-14s %5d 件 %10.2f MB%s" % (c, f, b / 1048576, dup))
print("根级 15 课程目录合计: %d 件, %.2f MB" % (tf, tb / 1048576))

# 2) 同名目录细比
for c in sroot:
    if c not in in103:
        continue
    a, b = {}, {}
    flat(in103[c], "", a)
    flat(sroot[c], "", b)
    only_root = sorted(set(b) - set(a))
    only_103 = sorted(set(a) - set(b))
    both_same = {k for k in (set(a) & set(b)) if a[k] == b[k]}
    both_diff = sorted(k for k in (set(a) & set(b)) if a[k] != b[k])
    print("\n== %s: 根 %d 件 vs 103/ %d 件 | 仅根 %d | 仅103 %d | 全同 %d | 同名异 %d"
          % (c, len(b), len(a), len(only_root), len(only_103), len(both_same), len(both_diff)))
    for k in only_root[:15]:
        print("   仅根: %s (%d B)" % (k, b[k][0]))
    for k in only_103[:15]:
        print("   仅103: %s (%d B)" % (k, a[k][0]))
    for k in both_diff[:15]:
        print("   异: %s 根=(%d,%d) 103=(%d,%d)" % (k, b[k][0], b[k][1], a[k][0], a[k][1]))
