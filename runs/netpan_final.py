# netpan_final.py — 归并后 /apps/ss2archive/103/ 全树精盘（无截断）
import json, sys

sys.path.insert(0, r"D:\baidu-sync")
import bdpan

ROOT = "/apps/ss2archive/103"
OUT = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_netpan_final.json"


def list_dir(remote):
    entries, start = [], 0
    while True:
        out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                        params={"method": "list", "access_token": bdpan.get_token(),
                                "dir": remote, "web": 1, "order": "name",
                                "start": start, "limit": 1000})
        if "list" not in out:
            print("[list fail]", remote, json.dumps(out, ensure_ascii=False)[:150], flush=True)
            return entries, False
        batch = out["list"]
        entries.extend(batch)
        if len(batch) < 1000:
            return entries, True
        start += 1000


BUDGET = [4000]


def walk(remote):
    tree = {"name": remote.strip("/").split("/")[-1], "isdir": True, "children": []}
    ents, ok = list_dir(remote)
    for it in ents:
        node = {"name": it.get("server_filename", "?"), "isdir": bool(it.get("isdir")),
                "size": it.get("size", 0), "mtime": it.get("server_mtime", 0), "children": None}
        tree["children"].append(node)
        if node["isdir"]:
            if BUDGET[0] <= 0:
                print("[budget stop]", remote + "/" + node["name"], flush=True)
                continue
            BUDGET[0] -= 1
            node["children"] = walk(remote + "/" + node["name"])["children"]
    tree["children"].sort(key=lambda n: (not n["isdir"], n["name"]))
    return tree


def tally(n):
    if n["isdir"]:
        f = b = d = 0
        for c in n["children"] or []:
            cf, cb, cd = tally(c)
            f += cf; b += cb; d += cd
        return f, b, d + 1
    return 1, n["size"], 0


tree = walk(ROOT)
f, b, d = tally(tree)
print("103/ TOTAL: %d files, %d bytes (%.2f MB), %d dirs" % (f, b, b / 1048576, d), flush=True)
for c in tree["children"]:
    cf, cb, cd = tally(c)
    print("  %-22s %5d 件 %10.2f MB (%d 子目录)" % (c["name"], cf, cb / 1048576, cd), flush=True)
with open(OUT, "w", encoding="utf-8") as fp:
    json.dump(tree, fp, ensure_ascii=False, indent=1)
print("saved:", OUT, flush=True)
print("DONE", flush=True)
