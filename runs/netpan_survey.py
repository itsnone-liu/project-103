# netpan_survey.py — 递归盘点 /apps/ss2archive/103 与 /apps/ss2archive/103课程课件
import json, sys, time

sys.path.insert(0, r"D:\baidu-sync")
import bdpan

ROOTS = ["/apps/ss2archive/103", "/apps/ss2archive/103课程课件"]
OUT = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_netpan_survey.json"


def list_dir(remote):
    """xpan list 分页枚举，返回 entries（含 fs_id/size/mtime/isdir）"""
    entries, start = [], 0
    while True:
        out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                        params={"method": "list", "access_token": bdpan.get_token(),
                                "dir": remote, "web": 1, "order": "name",
                                "start": start, "limit": 1000})
        if "list" not in out:
            print("  [list fail]", remote, json.dumps(out, ensure_ascii=False)[:200])
            return entries, False
        batch = out["list"]
        entries.extend(batch)
        if len(batch) < 1000:
            return entries, True
        start += 1000


def walk(remote, tree, budget):
    ents, ok = list_dir(remote)
    for it in ents:
        name = it.get("server_filename", "?")
        node = {"name": name, "isdir": bool(it.get("isdir")),
                "size": it.get("size", 0), "fs_id": it.get("fs_id"),
                "mtime": it.get("server_mtime", 0), "children": None}
        tree["children"].append(node)
        if node["isdir"]:
            if budget[0] <= 0:
                print("  [budget stop]", remote + "/" + name)
                continue
            budget[0] -= 1
            node["children"] = []
            walk(remote + "/" + name, node, budget)
    tree["children"].sort(key=lambda n: (not n["isdir"], n["name"]))


def tally(node):
    files = bytes_ = 0
    if node["isdir"]:
        for c in node["children"] or []:
            f, b = tally(c)
            files += f
            bytes_ += b
    else:
        files, bytes_ = 1, node["size"]
    return files, bytes_


result = {}
for root in ROOTS:
    print("== walking", root)
    tree = {"name": root.strip("/").split("/")[-1], "isdir": True,
            "size": 0, "fs_id": None, "mtime": 0, "children": []}
    walk(root, tree, [200])  # 目录数预算 200，防失控
    f, b = tally(tree)
    result[root] = tree
    print("   %s: %d 文件, %d bytes (%.2f MB)" % (root, f, b, b / 1048576))

with open(OUT, "w", encoding="utf-8") as fp:
    json.dump(result, fp, ensure_ascii=False, indent=1)
print("saved:", OUT)

# 打印两棵树的结构骨架（目录 + 顶层文件）
for root, tree in result.items():
    print("\n=====", root)
    def show(n, depth=0):
        pad = "  " * depth
        if n["isdir"]:
            f, b = tally(n)
            print("%s[DIR] %s  (%d 件, %.2f MB)" % (pad, n["name"], f, b / 1048576))
            for c in n["children"] or []:
                show(c, depth + 1)
        else:
            print("%s- %s  %d B" % (pad, n["name"], n["size"]))
    for c in tree["children"]:
        show(c, 1)
