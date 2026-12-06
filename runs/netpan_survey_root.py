# netpan_survey_root.py — 盘点根级 15 门课程目录（与 103/ 内同名目录比对）
import json, sys

sys.path.insert(0, r"D:\baidu-sync")
import bdpan

ROOT = "/apps/ss2archive"
COURSES = ["构成", "光与色彩", "环境心理学", "计算机辅助设计", "人体工程学", "商业空间设计",
           "设计标准与规范", "设计概论", "设计制图", "室内构造与材料学", "室内空间设计",
           "室内色彩与图案设计", "现代设计史", "移动UI交互设计", "装饰材料与构造"]
OUT = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_netpan_survey_root.json"


def list_dir(remote):
    entries, start = [], 0
    while True:
        out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                        params={"method": "list", "access_token": bdpan.get_token(),
                                "dir": remote, "web": 1, "order": "name",
                                "start": start, "limit": 1000})
        if "list" not in out:
            print("  [list fail]", remote, json.dumps(out, ensure_ascii=False)[:150])
            return entries, False
        batch = out["list"]
        entries.extend(batch)
        if len(batch) < 1000:
            return entries, True
        start += 1000


def walk(remote, budget=60):
    tree = {"name": remote.strip("/").split("/")[-1], "isdir": True, "children": []}
    ents, ok = list_dir(remote)
    for it in ents:
        node = {"name": it.get("server_filename", "?"), "isdir": bool(it.get("isdir")),
                "size": it.get("size", 0), "fs_id": it.get("fs_id"),
                "mtime": it.get("server_mtime", 0), "children": None}
        tree["children"].append(node)
        if node["isdir"] and budget[0] > 0:
            budget[0] -= 1
            node["children"] = []
            sub = walk(remote + "/" + node["name"], budget)
            node["children"] = sub["children"]
    tree["children"].sort(key=lambda n: (not n["isdir"], n["name"]))
    return tree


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


result = {}
for c in COURSES:
    tree = walk(ROOT + "/" + c, [60])
    f, b = tally(tree)
    result[c] = tree
    print("%s: %d 件, %.2f MB" % (c, f, b / 1048576))

with open(OUT, "w", encoding="utf-8") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=1)
print("saved:", OUT)

# —— 与 103/ 内同名目录逐文件比对 ——
s103 = json.loads(open(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_netpan_survey.json",
                       encoding="utf-8").read())["/apps/ss2archive/103"]
in103 = {c["name"]: c for c in s103["children"] if c["isdir"]}
for c in COURSES:
    if c in in103:
        a, b = {}, {}
        flat(in103[c], "", a)
        flat(result[c], "", b)
        only_root = set(b) - set(a)
        only_103 = set(a) - set(b)
        both_same = {k for k in (set(a) & set(b)) if a[k] == b[k]}
        both_diff = {k for k in (set(a) & set(b)) if a[k] != b[k]}
        print("\n== %s: 根 %d 件 vs 103/ %d 件 | 仅根 %d | 仅103 %d | 同文件(字节+mtime一致) %d | 同名异内容 %d"
              % (c, len(b), len(a), len(only_root), len(only_103), len(both_same), len(both_diff)))
        for k in sorted(only_root)[:12]:
            print("   仅根: %s (%d B, mtime %d)" % (k, b[k][0], b[k][1]))
        for k in sorted(only_103)[:12]:
            print("   仅103: %s (%d B)" % (k, a[k][0], a[k][1]))
        for k in sorted(both_diff)[:12]:
            print("   异内容: %s  根=(%d B,%d) 103=(%d B,%d)" % (k, b[k][0], b[k][1], a[k][0], a[k][1]))
