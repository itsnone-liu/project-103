# -*- coding: utf-8 -*-
"""S1 角色设计锚 — 实验五：二维视觉升级（方向C·色纸拼贴剪纸风）
每角色一张完整技术型设定板（character-sheet-board 纪律），RunningHub Flux2-Klein。
用法: python s1_gen.py [主角tag|all]
产物: exp5-2d/s1_chars/
"""
import json, sys, time, urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
ROOT = Path(__file__).resolve().parent
OUT = ROOT / 's1_chars'
OUT.mkdir(parents=True, exist_ok=True)
KEY = Path(r'D:\qjcNetDiskDownload\deepseek-harness\project\820\.rh_apikey').read_text().strip()
T2I_WF = "2073934557337964546"
BASE = "https://www.runninghub.ai"
STATE = OUT / '_s1_state.json'

CHARACTERS = {
    "protagonist": {
        "name": "主角·黄衣背包女",
        "anchor": (
            "一位年轻女性（约20岁出头），棕色齐肩中长发、发梢利落，脸型圆润柔和、眉眼温和，"
            "气质安静略带犹豫。穿黄色连帽外套（拉链半开）、深色直筒长裤、白色运动鞋，"
            "背一个红色双肩背包，包带较宽。身高约162cm的普通身材。"
        ),
    },
    "reader": {
        "name": "配角·看书圆眼镜青年",
        "anchor": (
            "一位年轻男性（约20岁出头），黑色短发微卷、圆框眼镜，脸型偏瘦长、神情专注安静，"
            "穿红色条纹圆领毛衣（细横条纹）、深色长裤、棕色休闲皮鞋，"
            "习惯双手捧一本绿色封面的书。身高约175cm的偏瘦身材。"
        ),
    },
}

SHEET_PROMPT = (
    "专业角色设定板（character design sheet board），色纸拼贴/剪纸插画风格。{anchor}\n"
    "版式：纯白背景，干净网格分区，专业技术型设定板，不是海报不是情绪插画。\n"
    "主展示区（占画面最大最清晰）：同一角色的正面、四分之三侧面、侧面、背面四个标准站姿，"
    "并排一行，附身高比例参考线。\n"
    "主展示区下方模块，从左到右从上到下：\n"
    "1) 配色系统：6-8个色块（主色/辅助色/强调色）\n"
    "2) 表情系统：8个头像（平静/好奇/紧张/惊讶/害怕/悲伤/坚定/放松）\n"
    "3) 头部结构：四分之三视角、侧面、仰视、俯视四个头部分析图\n"
    "4) 服装细节：发型、背包/书本配饰、鞋子三张细节图\n"
    "5) 手部动作：放松、指向、抓握、接触面部四张手部特写\n"
    "一致性硬规则：所有模块必须是同一个角色，脸型、五官、发型、头身比、服装结构、配色严格一致，"
    "不得漂移。以主展示区为绝对标准。\n"
    "剪纸风格约束：人物由分层彩色纸片剪裁叠贴而成，边缘有细腻切割感，轻微纸纹，"
    "投影方向统一。标签简洁（中英短标签），无水印无Logo。"
)

def post(path, payload, timeout=90):
    req = urllib.request.Request(BASE + path, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read())

def save_state(st):
    STATE.write_text(json.dumps(st, ensure_ascii=False, indent=1), encoding="utf-8")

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
    print(f"[{tag}] outputs: {len(files)} images", flush=True)
    return files

def gen_sheet(char_key, st, attempt=1):
    tag = f"{char_key}_sheet{attempt:02d}"
    if st.get(tag, {}).get("done"):
        print(f"[{tag}] already done, skip", flush=True)
        return
    spec = CHARACTERS[char_key]
    prompt = SHEET_PROMPT.format(anchor=spec["anchor"])
    (OUT / f"{tag}_prompt.txt").write_text(prompt, encoding="utf-8")
    if st.get(tag, {}).get("task"):
        tid = st[tag]["task"]
        print(f"[{tag}] resume task {tid}", flush=True)
    else:
        ni = [
            {"nodeId": "16", "fieldName": "text", "fieldValue": prompt},
            {"nodeId": "1", "fieldName": "value", "fieldValue": "1920"},
            {"nodeId": "15", "fieldName": "value", "fieldValue": "1080"},
        ]
        r = post("/task/openapi/create", {"apiKey": KEY, "workflowId": T2I_WF, "nodeInfoList": ni})
        if r.get("code") != 0:
            raise RuntimeError(f"create failed {tag}: {json.dumps(r, ensure_ascii=False)[:300]}")
        tid = (r.get("data") or {}).get("taskId")
        print(f"[{tag}] task {tid}", flush=True)
        st.setdefault(tag, {})["task"] = tid
        save_state(st)
    if not poll(tid, tag):
        st[tag]["done"] = False
        save_state(st)
        return
    imgs = outputs(tid, tag)
    if imgs:
        dest = OUT / f"{tag}.png"
        req = urllib.request.Request(imgs[0], headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=120) as r, open(dest, "wb") as w:
            w.write(r.read())
        print("  saved", dest, flush=True)
        st[tag] = {"task": tid, "done": True, "file": str(dest), "url": imgs[0]}
        save_state(st)

def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    st = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    if mode == "all":
        for ck in CHARACTERS:
            gen_sheet(ck, st)
    else:
        gen_sheet(mode, st)
    print("S1 DONE", flush=True)

if __name__ == "__main__":
    main()
