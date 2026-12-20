# -*- coding: utf-8 -*-
"""_xgt_3test.py — 专业效果图线上实践卡三场景实测
（照 _ls_3test.py 克隆，复用 _dsb3test 基建）。
场景1 内嵌带 parentOrigin：父页收到 COURSE_PRACTICE_SUBMIT，resultHtml>2000，0 报错
场景2 内嵌不带：0 消息、0 报错、提交可点
场景3 file:// 直开：可加载、退出码 0
结果落 _labs/xgt_3test_result.json。缺页面的卡记 skip（批产进行中可反复跑）。
"""
from __future__ import annotations
import json, re, sys, threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse, parse_qs

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _dsb3test as BASE  # chrome()/free_port()

# 父页模板：按钮候选改序——data-act/-action="submit" 优先 → 文案含「提交」→
# 兜底「导出报告」（实测：导出按钮常在 DOM 前位，旧 /提交|导出报告/ 文本
# 首个命中即只走下载路径不发 postMessage）。逐候选点击＋两段式补拍。
PARENT_TPL = """<!doctype html><meta charset=utf-8><title>td</title><body>
<iframe id=f width=1400 height=900 src="__CARDSRC__"></iframe><pre id=out>pending</pre>
<script>
const msgs=[],errors=[];
window.addEventListener('message',e=>{
  if(e.data&&e.data.type==='COURSE_PRACTICE_SUBMIT') msgs.push({len:(e.data.resultHtml||'').length,origin:e.origin});
});
window.addEventListener('error',e=>errors.push(String(e.message)));
async function main(){
  const mode='__MODE__';
  const ifr=document.getElementById('f');
  await new Promise(r=>{ifr.onload=()=>setTimeout(r,3000)});
  let labOk=false,smokeOk=false,clicked=false;
  try{
    const w=ifr.contentWindow;
    labOk=!!(w.__LAB&&w.__LAB.state);
    try{const s=w.__LAB.debug.smoke();smokeOk=!!(s&&s.ok);}catch(e){}
    await new Promise(r=>setTimeout(r,150));
    try{w.HTMLAnchorElement.prototype.click=function(){};}catch(e){}
    const D=ifr.contentDocument;
    const seen=new Set();const cands=[];const add=b=>{if(b&&!seen.has(b)){seen.add(b);cands.push(b);}};
    D.querySelectorAll('[data-act="submit"]').forEach(add);
    D.querySelectorAll('[data-action="submit"]').forEach(add);
    Array.from(D.querySelectorAll('button')).filter(b=>/提交/.test(b.textContent||'')).forEach(add);
    Array.from(D.querySelectorAll('button')).filter(b=>/导出报告/.test(b.textContent||'')).forEach(add);
    for(const b of cands){
      if(b.disabled) continue;
      b.click(); clicked=true;
      await new Promise(r=>setTimeout(r,700));
      if(msgs.length) break;
      if(!b.disabled){ b.click(); await new Promise(r=>setTimeout(r,700)); }
      if(msgs.length) break;
    }
  }catch(e){errors.push('parent-js:'+e)}
  await new Promise(r=>setTimeout(r,2500));
  const out={mode,labOk,smokeOk,clicked,messages:msgs.length,firstLen:(msgs[0]||{}).len||0,firstOrigin:(msgs[0]||{}).origin||'',errors:errors.length,errList:errors.slice(0,3)};
  document.getElementById('out').textContent='THREE_SCENARIO_JSON:'+JSON.stringify(out)+' TSEND';
}
main().catch(e=>document.getElementById('out').textContent='THREE_SCENARIO_JSON:'+JSON.stringify({mode:'__MODE__',fatal:String(e)})+' TSEND');
</script></body></html>"""

ROOT = BASE.ROOT
QUEUE = json.loads((ROOT / "_labs" / "queue.json").read_text(encoding="utf-8-sig"))
SPECS = [s for s in QUEUE if s.get("course") in ("专业效果图",)]
ENDPOINT = "/_xgt3test_parent.html"
OUTNAME = "xgt_3test_result.json"


class H(SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw):
        super().__init__(*a, directory=str(ROOT), **kw)

    def log_message(self, *a):
        pass

    def do_GET(self):
        p = urlparse(self.path)
        if p.path == ENDPOINT:
            q = parse_qs(p.query)
            card = (q.get("card", [""])[0]).lstrip("/")
            mode = q.get("mode", ["with"])[0]
            origin = f"http://{self.headers.get('Host', '127.0.0.1')}"
            suffix = f"?parentOrigin={origin}" if mode == "with" else ""
            html = PARENT_TPL.replace("__CARDSRC__", f"/{card}{suffix}").replace("__MODE__", mode)
            body = html.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        super().do_GET()


def main():
    results = {}
    port = BASE.free_port()
    srv = ThreadingHTTPServer(("127.0.0.1", port), H)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    try:
        for s in SPECS:
            card = f"{s['dir']}/{s['page']}".replace("\\", "/")
            page = ROOT / s["dir"] / s["page"]
            if not page.exists():
                results[s["id"]] = {"skip": "无页面"}
                continue
            r = {"card": s["page"]}
            for mode, key in (("with", "s1_embed_origin"), ("without", "s2_embed_plain")):
                url = f"{base}{ENDPOINT}?mode={mode}&card={card.replace('/', '%2F')}"
                dom, rc = BASE.chrome(["--virtual-time-budget=20000", "--dump-dom", url], timeout=120)
                m = re.search(r"THREE_SCENARIO_JSON:(\{.*?\})\s*TSEND", dom, re.S)
                if not m:
                    dom, rc = BASE.chrome(["--virtual-time-budget=20000", "--dump-dom", url], timeout=120)
                    m = re.search(r"THREE_SCENARIO_JSON:(\{.*?\})\s*TSEND", dom, re.S)
                if not m:
                    dom, rc = BASE.chrome(["--dump-dom", url], timeout=120)
                    m = re.search(r"THREE_SCENARIO_JSON:(\{.*?\})\s*TSEND", dom, re.S)
                data = json.loads(m.group(1)) if m else {"mode": mode, "missing": True}
                r[key] = data
            dom, rc = BASE.chrome(["--virtual-time-budget=8000", "--dump-dom", page.as_uri()], timeout=90)
            r["s3_file"] = {"rc": rc, "title_ok": bool(re.search(r"<title>[^<]{2,}</title>", dom))}
            ok = (r.get("s1_embed_origin", {}).get("messages") == 1
                  and r.get("s1_embed_origin", {}).get("firstLen", 0) > 2000
                  and r.get("s1_embed_origin", {}).get("errors") == 0
                  and r.get("s1_embed_origin", {}).get("clicked") is True
                  and r.get("s2_embed_plain", {}).get("messages") == 0
                  and r.get("s2_embed_plain", {}).get("errors") == 0
                  and r.get("s2_embed_plain", {}).get("clicked") is True
                  and r["s3_file"]["rc"] == 0 and r["s3_file"]["title_ok"])
            r["pass"] = ok
            results[s["id"]] = r
            print(f"{s['id']} {'PASS' if ok else 'FAIL'} "
                  f"s1msg={r.get('s1_embed_origin',{}).get('messages')} "
                  f"s1len={r.get('s1_embed_origin',{}).get('firstLen')} "
                  f"s2msg={r.get('s2_embed_plain',{}).get('messages')} "
                  f"s3rc={r['s3_file']['rc']}", flush=True)
    finally:
        srv.shutdown()
    out = ROOT / "_labs" / OUTNAME
    out.write_text(json.dumps(results, ensure_ascii=False, indent=1), encoding="utf-8")
    have = [v for v in results.values() if "skip" not in v]
    npass = sum(1 for v in have if v.get("pass"))
    print(f"DONE {npass}/{len(have)} pass（skip {len(results)-len(have)} 无页面）→ {out}")
    return 0 if have and npass == len(have) else 1


if __name__ == "__main__":
    sys.exit(main())
