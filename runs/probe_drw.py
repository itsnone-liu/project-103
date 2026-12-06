import sys, json, struct, time, threading, queue
sys.path.insert(0, r"D:\baidu-sync")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import bdpan, http.client, urllib.parse
COURSE = "设计制图"
idx = json.loads(open(r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_video_index.json", encoding="utf-8").read())[COURSE]
outp = r"D:\qjcNetDiskDownload\deepseek-harness\project\103\runs\_durations_%s.json" % COURSE

dirs = sorted({v["path"].rsplit("/", 1)[0] for v in idx})
fsid = {}
for d in dirs:
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file", params={"method": "list", "access_token": bdpan.get_token(), "dir": d, "limit": 1000})
    for e in out.get("list", []):
        fsid[d + "/" + e["server_filename"]] = (e["fs_id"], e["size"])
res = {}
lock = threading.Lock()
def probe(v):
    remote = v["path"]
    fid, size = fsid[remote]
    for attempt in range(3):
        try:
            out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file", params={"method": "filemetas", "access_token": bdpan.get_token(), "fsids": "[%d]" % fid, "dlink": 1})
            dlink = (out.get("list") or out.get("info"))[0]["dlink"] + "&access_token=" + bdpan.get_token()
            u = urllib.parse.urlsplit(dlink)
            c = http.client.HTTPSConnection(u.netloc, timeout=60)
            c.request("GET", u.path + "?" + u.query, headers={"User-Agent": "bdpan-sync/1.0", "Range": "bytes=0-0"})
            r = c.getresponse(); r.read()
            loc = r.getheader("Location"); c.close()
            lu = urllib.parse.urlsplit(loc)
            total = size
            for a, b in [(0, 131071), (max(0, total - 1048576), total - 1)]:
                c = http.client.HTTPSConnection(lu.netloc, timeout=120)
                c.request("GET", lu.path + "?" + lu.query, headers={"User-Agent": "bdpan-sync/1.0", "Range": "bytes=%d-%d" % (a, b)})
                r = c.getresponse(); buf = r.read(); c.close()
                i = buf.find(b"mvhd")
                if i >= 0 and i + 24 <= len(buf):
                    ts, dur = struct.unpack(">II", buf[i + 16:i + 24])
                    with lock:
                        res[remote] = round(dur / ts, 1)
                    return
            with lock:
                res[remote] = None
            return
        except Exception:
            time.sleep(2 + attempt)
    with lock:
        res[remote] = None
q = queue.Queue()
for v in idx:
    q.put(v)
def w():
    while True:
        try:
            v = q.get_nowait()
        except queue.Empty:
            return
        probe(v)
        q.task_done()
ths = [threading.Thread(target=w, daemon=True) for _ in range(6)]
for t in ths:
    t.start()
for t in ths:
    t.join()
json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
ok = sum(1 for x in res.values() if x)
print("DONE %s: %d/%d 取到时长" % (COURSE, ok, len(res)))
