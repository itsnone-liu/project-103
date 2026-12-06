# netpan_move.py — 网盘归并执行：根级/103课程课件 → /apps/ss2archive/103/
# 目录级服务端移动（不重传），逐项验证后清理空目录。日志 runs/netpan_move.log
import json, sys, time

sys.path.insert(0, r"D:\baidu-sync")
import bdpan

R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
ROOT = "/apps/ss2archive"
DEST = ROOT + "/103"


def log(*a):
    print(*a, flush=True)


def fm(opera, filelist, ondup="fail"):
    form = {"async": "1", "filelist": json.dumps(filelist, ensure_ascii=False), "ondup": ondup}
    return bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                     params={"method": "filemanager", "opera": opera,
                             "access_token": bdpan.get_token()},
                     form=form)


def ls_names(remote):
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                    params={"method": "list", "access_token": bdpan.get_token(),
                            "dir": remote, "web": 1, "order": "name", "start": 0, "limit": 1000})
    return [it.get("server_filename") for it in (out.get("list") or [])], out


def move(src, dest_dir, newname, verify_in_dest=True):
    log("MOVE %s -> %s/%s" % (src, dest_dir, newname))
    out = fm("move", [{"path": src, "dest": dest_dir, "newname": newname}])
    infos = out.get("info") or []
    ok = out.get("errno") == 0 and all(i.get("errno") == 0 for i in infos)
    if not ok:
        log("  FAIL:", json.dumps(out, ensure_ascii=False)[:300])
        return False
    if out.get("taskid"):  # 异步任务：等它落位
        log("  taskid", out.get("taskid"), "polling dest…")
    for attempt in range(12):
        time.sleep(5 if attempt else 1)
        names, _ = ls_names(dest_dir)
        if newname in names:
            log("  OK (verified in dest after %ds)" % (1 + 5 * attempt))
            # 源侧确认消失
            parent = "/".join(src.split("/")[:-1])
            srcname = src.split("/")[-1]
            pnames, _ = ls_names(parent)
            if srcname in pnames:
                log("  WARN: 源侧仍存在 %s（可能为目录移动中的过渡态）" % srcname)
            return True
    log("  FAIL: dest 未见 %s（12 次轮询）" % newname)
    return False


def rm(path):
    out = fm("delete", [path])
    infos = out.get("info") or []
    ok = out.get("errno") == 0 and all(i.get("errno") == 0 for i in infos)
    log("RM   %s => %s" % (path, "OK" if ok else json.dumps(out, ensure_ascii=False)[:200]))
    return ok


results = {"ok": [], "fail": []}

# 0) 清掉冒烟测试残留
rm(ROOT + "/test/mvtest/bdpan_mv_smoke.txt")
rm(ROOT + "/test/mvtest")

# 1) 目标子目录
bdpan.mkdir(DEST + "/批量包")

# 2) 12 门整目录课程
COURSES = ["构成", "光与色彩", "环境心理学", "计算机辅助设计", "人体工程学", "商业空间设计",
           "设计标准与规范", "设计概论", "室内构造与材料学", "室内空间设计",
           "室内色彩与图案设计", "装饰材料与构造"]
for c in COURSES:
    (results["ok"] if move(ROOT + "/" + c, DEST, c) else results["fail"]).append(c)

# 3) 三门重名课：根级课件源码 → 103/<课>/课件源码
for c in ("设计制图", "现代设计史", "移动UI交互设计"):
    (results["ok"] if move(ROOT + "/" + c + "/课件源码", DEST + "/" + c, "课件源码")
     else results["fail"]).append(c + "/课件源码")

# 4) 设计表达装配包：103课程课件/设计表达 → 103/设计表达/装配包
(results["ok"] if move(ROOT + "/103课程课件/设计表达", DEST + "/设计表达", "装配包")
 else results["fail"]).append("设计表达/装配包")

# 5) 根级批量 tar ×14 ＋ 103_mui_clone_test
TARS = ["batch2.tar", "batch3.tar", "batch4.tar", "batch5.tar", "batch6.tar", "batch7.tar",
        "batch8.tar", "batch9.tar", "batch9_extra.tar", "batch10.tar", "batch11.tar",
        "batch14.tar", "batch15.tar", "batch16.tar"]
for t in TARS:
    (results["ok"] if move(ROOT + "/" + t, DEST + "/批量包", t) else results["fail"]).append(t)
(results["ok"] if move(ROOT + "/103_mui_clone_test", DEST + "/移动UI交互设计", "103_mui_clone_test")
 else results["fail"]).append("103_mui_clone_test")

# 6) 空目录退役（先确认已空）
for d in ("设计制图", "现代设计史", "移动UI交互设计", "103课程课件/设计表达", "103课程课件"):
    names, _ = ls_names(ROOT + "/" + d)
    if names:
        log("SKIP rm %s（非空: %s）" % (d, names[:5]))
        results["fail"].append("EMPTY-CHECK:" + d)
        continue
    rm(ROOT + "/" + d)

# 7) 根目录终态
names, _ = ls_names(ROOT)
log("ROOT FINAL:", json.dumps(names, ensure_ascii=False))
log("SUMMARY ok=%d fail=%d %s" % (len(results["ok"]), len(results["fail"]),
                                  json.dumps(results["fail"], ensure_ascii=False) if results["fail"] else ""))
with open(R + r"\runs\_netpan_move_result.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=1)
log("DONE")
