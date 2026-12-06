# probe_durations.py — 远端 mp4 moov 探时长（头/尾 Range，6 线程）
import sys, os, json, time, struct, threading
import http.client, urllib.parse
from concurrent.futures import ThreadPoolExecutor

sys.path.insert(0, r"D:\baidu-sync")
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import bdpan

R = r"D:\qjcNetDiskDownload\deepseek-harness\project\103"
UA = "bdpan-sync/1.0"
COURSES = ["人体工程学", "商业空间设计", "室内构造与材料学", "室内空间设计",
           "室内色彩与图案设计", "现代设计史", "移动UI交互设计", "设计标准与规范", "光与色彩"]


def list_dir(d):
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                    params={"method": "list", "access_token": bdpan.get_token(), "dir": d, "limit": 1000})
    return {e["server_filename"]: e for e in out.get("list", [])}


def meta(remote):
    parent, name = remote.rsplit("/", 1)
    e = list_dir(parent)[name]
    out = bdpan.api("https://pan.baidu.com/rest/2.0/xpan/file",
                    params={"method": "filemetas", "access_token": bdpan.get_token(),
                            "fsids": "[%d]" % e["fs_id"], "dlink": 1})
    ents = out.get("list") or out.get("entries") or out.get("info") or []
    dlink = ents[0]["dlink"]
    url = dlink + ("&" if "?" in dlink else "?") + "access_token=" + bdpan.get_token()
    u = urllib.parse.urlsplit(url)
    # 先跟一次重定向拿最终节点
    c = http.client.HTTPSConnection(u.netloc, timeout=60)
    c.request("GET", u.path + "?" + u.query, headers={"User-Agent": UA, "Range": "bytes=0-0"})
    r = c.getresponse()
    r.read()
    loc = r.getheader("Location")
    c.close()
    if loc:
        lu = urllib.parse.urlsplit(loc)
        return lu.netloc, lu.path + "?" + lu.query, int(e["size"])
    return u.netloc, u.path + "?" + u.query, int(e["size"])


def _fetch(netloc, path, start, end):
    c = http.client.HTTPSConnection(netloc, timeout=60)
    c.request("GET", path, headers={"User-Agent": UA, "Range": "bytes=%d-%d" % (start, end)})
    r = c.getresponse()
    b = r.read()
    c.close()
    if r.status != 206:
        raise IOError("status %d" % r.status)
    return b


def mvhd(buf):
    i = buf.find(b"mvhd")
    if i < 0 or i + 24 > len(buf):
        return None
    ts, dur = struct.unpack(">II", buf[i + 16:i + 24])
    if not ts:
        return None
    return dur / ts


def probe(remote):
    for attempt in range(5):
        try:
            netloc, path, total = meta(remote)
            d = mvhd(_fetch(netloc, path, 0, 131071))
            if d:
                return round(d, 1)
            d = mvhd(_fetch(netloc, path, max(0, total - 1048576), total - 1))
            if d:
                return round(d, 1)
            return None
        except Exception:
            time.sleep(1.5 * (attempt + 1))
    return "FAIL"


def main():
    idx = json.loads(open(R + r"\runs\_video_index.json", encoding="utf-8").read())
    lock = threading.Lock()
    done = [0]
    for course in COURSES:
        vids = [v for v in idx[course] if not v["name"].endswith("_feishu.mp4")]
        outp = R + r"\runs\_durations_%s.json" % course
        if os.path.exists(outp):
            print("SKIP", course, flush=True)
            continue
        res = {}

        def work(v):
            d = probe(v["path"])
            with lock:
                res[v["path"]] = d
                done[0] += 1
                if done[0] % 25 == 0:
                    print("[%s] %d/%d done" % (time.strftime("%H:%M:%S"), done[0], len(vids)), flush=True)
            return d

        with ThreadPoolExecutor(max_workers=6) as ex:
            list(ex.map(work, vids))
        json.dump(res, open(outp, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        ok = sum(1 for v in res.values() if isinstance(v, float))
        print("DONE %s: %d/%d 取到时长 -> %s" % (course, ok, len(vids), outp), flush=True)


if __name__ == "__main__":
    main()
