# resurvey_103.py — 批量包外移后 103/ 全树重走（拿准数）
import sys, json, time
sys.path.insert(0, r"D:\baidu-sync")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import bdpan

ROOT = "/apps/ss2archive/103"
BUDGET = 4000


def walk(dirpath, depth=0):
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                    params={"method": "list", "access_token": bdpan.get_token(),
                            "dir": dirpath, "web": 1, "order": "name",
                            "start": 0, "limit": 1000})
    if out.get("errno", 0) != 0:
        print("LIST ERR %s: %s" % (dirpath, out), flush=True)
        return None, 0, 0
    files, dirs, bytes_ = [], [], 0
    for e in out.get("list", []):
        if e.get("isdir"):
            dirs.append(e["server_filename"])
        else:
            files.append({"name": e["server_filename"], "size": e["size"]})
            bytes_ += e["size"]
    return files, dirs, bytes_


def main():
    t0 = time.time()
    nfiles, nbytes, ndirs, stopped = 0, 0, 0, False
    tree = {"name": "103", "isdir": True, "children": []}
    stack = [(ROOT, tree)]
    while stack:
        if ndirs > BUDGET:
            print("[budget stop] %d dirs" % ndirs, flush=True)
            stopped = True
            break
        path, node = stack.pop()
        files, dirs, bytes_ = walk(path)
        if files is None:
            continue
        node["children"] = [{"name": f["name"], "size": f["size"], "isdir": False} for f in files]
        nfiles += len(files)
        nbytes += bytes_
        for d in dirs:
            child = {"name": d, "isdir": True, "children": []}
            node["children"].append(child)
            stack.append((path + "/" + d, child))
            ndirs += 1
        if ndirs % 100 == 0 and ndirs:
            print("  … %d dirs / %d files / %.1f MB (%.0fs)" % (ndirs, nfiles, nbytes / 1048576, time.time() - t0), flush=True)
    print("FINAL 103/: %d files / %.2f MB / %d dirs / budget_stop=%s / %.0fs" % (
        nfiles, nbytes / 1048576, ndirs, stopped, time.time() - t0), flush=True)
    json.dump({"total_files": nfiles, "total_bytes": nbytes, "n_dirs": ndirs, "budget_stop": stopped,
               "tree": tree, "walked_at": time.strftime("%Y-%m-%d %H:%M:%S")},
              open(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_netpan_103_after.json", "w", encoding="utf-8"),
              ensure_ascii=False)


if __name__ == "__main__":
    main()
