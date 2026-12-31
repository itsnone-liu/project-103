# -*- coding: utf-8 -*-
"""S0 参考板生成 — 实验五：二维视觉升级
方向探索帧（同场景同主体，换风格），RunningHub Flux2-Klein T2I。
用法: python s0_gen.py [smoke|all]
产物: exp5-2d/s0_ref/
"""
import json, sys, time, urllib.request, urllib.error
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 's0_ref'
OUT.mkdir(parents=True, exist_ok=True)
KEY = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\820\.rh_apikey').read_text().strip()
T2I_WF = "2073934557337964546"   # Flux2-Klein 1920x1280, node 5 = text
BASE = "https://www.runninghub.ai"
STATE = OUT / '_s0_state.json'

SCENE = "湖边公园长椅场景：一位穿黄色外套、背红色背包的年轻女性站在长椅旁犹豫要不要坐下；长椅上已坐着两个人，戴圆眼镜穿红色条纹上衣的年轻人在看书，另一位穿青绿色外套的人收拢着坐，两人中间明显留着一个空位。背景是湖面、帆船、层叠山丘、大树和温暖阳光。"
CHARACTER = "一位穿黄色外套、背红色背包的年轻女性插画角色特写，站姿自然，表情温和带着一点犹豫，发型利落。"

DIRECTIONS = {
    "A_modern_flat": {
        "label": "A·现代高级扁平插画（升级版）",
        "style": "现代高级扁平插画风格，editorial illustration 品质：干净的几何造型与色块、精致的细节设计（发型、服饰褶皱、配饰）、统一光源方向带来一致的柔和投影、克制的有限配色（暖色主体+冷色环境）、微妙的渐变与质感、专业绘本/杂志插画完成度。构图讲究，主体明确，无文字。",
    },
    "B_watercolor": {
        "label": "B·柔和水彩绘本",
        "style": "柔和水彩绘本插画风格：透明水彩晕染与叠色、可见的纸张肌理、轻盈的留白、细腻的钢笔/墨线点缀、低饱和清新色系、安静温暖的氛围。笔触松弛但造型准确，专业绘本完成度。无文字。",
    },
    "C_papercut": {
        "label": "C·色纸拼贴剪纸风",
        "style": "色纸拼贴/剪纸风格插画：分层彩色纸张的剪裁与叠放、纸张边缘的细腻切割感、轻微的纸纹与投影分层、平面装饰性构图、鲜明但有品位的配色、当代剪纸动画美术品质。无文字。",
    },
}

def post(path, payload, timeout=90):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def save_state(st):
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")

def run_task(node_info, tag):
    r = post("/task/openapi/create", {"apiKey": KEY, "workflowId": T2I_WF, "nodeInfoList": node_info})
    if r.get("code") != 0:
        raise RuntimeError(f"create failed {tag}: {json.dumps(r, ensure_ascii=False)[:300]}")
    tid = (r.get("data") or {}).get("taskId")
    print(f"[{tag}] task {tid}", flush=True)
    return tid

def poll(tid, tag, max_wait=1500):
    t0 = time.time()
    while time.time() - t0 < max_wait:
        try:
            s = post("/task/openapi/status", {"apiKey": KEY, "taskId": tid})
            st = (s.get("data") if isinstance(s.get("data"), str) else json.dumps(s.get("data"))) or s.get("msg")
        except Exception as e:
            st = f"poll-err {str(e)[:80]}"
        el = int(time.time()-t0)
        if el % 60 < 21:
            print(f"[{tag}] {el}s {st}", flush=True)
        if st == "SUCCESS":
            return True
        if st in ("FAILED", "CANCEL"):
            print(f"[{tag}] terminal {st}", flush=True)
            return False
        time.sleep(20)
    return False

def outputs(tid, tag):
    r = post("/task/openapi/outputs", {"apiKey": KEY, "taskId": tid})
    data = r.get("data")
    files = []
    if isinstance(data, list):
        for f in data:
            if f.get("fileType") in ("png", "image", "jpg", "jpeg", "webp"):
                files.append(f["fileUrl"])
    elif isinstance(data, dict):
        for task_out in data.get("taskOutputs", []):
            for f in (task_out.get("fileList") or task_out.get("fileOutputs") or []):
                if f.get("fileType") == "image":
                    files.append(f["fileUrl"])
    print(f"[{tag}] outputs: {len(files)} images", flush=True)
    return files

def download(url, dest):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as w:
        w.write(r.read())
    print("  saved", dest, flush=True)

def gen_one(direction_key, shot_key, subject, st, landscape=False):
    d = DIRECTIONS[direction_key]
    prompt = subject + " " + d["style"]
    tag = f"{direction_key}_{shot_key}"
    if st.get(tag, {}).get("done"):
        print(f"[{tag}] already done, skip", flush=True)
        return
    (OUT / f"{tag}_prompt.txt").write_text(prompt, encoding="utf-8")
    if st.get(tag, {}).get("task"):
        tid = st[tag]["task"]
        print(f"[{tag}] resume task {tid}", flush=True)
    else:
        ni = [{"nodeId": "16", "fieldName": "text", "fieldValue": prompt}]
        if landscape:
            ni += [{"nodeId": "1", "fieldName": "value", "fieldValue": "1920"},
                   {"nodeId": "15", "fieldName": "value", "fieldValue": "1080"}]
        tid = run_task(ni, tag)
        st.setdefault(tag, {})["task"] = tid
        save_state(st)
    if not poll(tid, tag):
        st[tag]["done"] = False
        save_state(st)
        return
    imgs = outputs(tid, tag)
    if imgs:
        dest = OUT / f"{tag}.png"
        download(imgs[0], dest)
        st[tag] = {"task": tid, "done": True, "file": str(dest), "url": imgs[0]}
        save_state(st)

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "smoke"
    st = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    if mode == "smoke":
        gen_one("A_modern_flat", "scene", SCENE, st)
    elif mode == "landscape":
        for dk in DIRECTIONS:
            gen_one(dk, "sceneL", SCENE, st, landscape=True)
    else:
        for dk in DIRECTIONS:
            gen_one(dk, "scene", SCENE, st)
            gen_one(dk, "char", CHARACTER, st)
    print("S0 DONE", flush=True)

if __name__ == "__main__":
    main()
