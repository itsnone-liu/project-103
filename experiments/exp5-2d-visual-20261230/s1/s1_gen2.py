# -*- coding: utf-8 -*-
"""S1 角色设计锚 v2 — 聚焦板策略（ Flux 单张大板漂移教训）
每角色两张：转面板（四视图+配色） + 表情头部板（8表情+4头视角）。
强化：单一角色锁定、统一站姿、无文字、剪纸结构感。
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
        "anchor": (
            "角色：一位年轻女性，约20岁出头，棕色齐肩中长发（发梢微内扣），脸型圆润柔和、眉眼温和，"
            "穿黄色连帽外套（圆领、拉链半开、帽子自然垂在背后）、深色直筒长裤、白色运动鞋，"
            "背红色双肩背包（宽包带）。气质安静、略带犹豫。"
        ),
        "hard": (
            "画面中只允许出现这一个角色，绝对不得出现第二个人物或同一角色的另一套服装设计。"
            "所有视图发型一致（棕色齐肩发）、服装一致（黄色连帽外套+红色背包+深色长裤+白鞋）。"
        ),
    },
    "reader": {
        "anchor": (
            "角色：一位年轻男性，约20岁出头，黑色短发微卷（蓬松碎发），圆框眼镜（每个视图和头像都必须戴），"
            "偏瘦长脸型、神情专注安静，穿红色细横条纹圆领毛衣（圆领，不是V领）、深色长裤、棕色休闲皮鞋，"
            "双手捧一本绿色封面的书。"
        ),
        "hard": (
            "画面中只允许出现这一个角色，绝对不得出现第二个人物、长发形象或无眼镜形象。"
            "所有视图和头像必须戴圆框眼镜；毛衣必须是圆领；发型保持黑色短发微卷。"
        ),
    },
}

TURNAROUND = (
    "角色转面设定板（character turnaround sheet），色纸拼贴/剪纸插画风格，纯白背景，干净技术型排版。\n"
    "{anchor}\n"
    "板面内容：一整行并排四个等高全身视图——①正面（脸正对镜头）②四分之三侧面（身体转向45度）"
    "③正侧面（纯侧脸）④背面（展示背面与背包/后侧服装）。"
    "四个视图姿势完全相同：自然站立、双臂自然垂放、双脚并拢，身高比例一致、头顶脚底水平对齐，"
    "四个视图下方各画一条统一的地面线。底部一行8个配色色块（从角色身上取色）。\n"
    "{hard}\n"
    "剪纸风格：人物由分层彩色纸片剪裁叠贴，边缘有清晰切割感，纸层投影方向统一，轻微纸纹。\n"
    "不要任何文字、数字、标签、水印。整板干净专业。"
)

FACES = (
    "角色表情与头部设定板（expression & head study sheet），色纸拼贴/剪纸插画风格，纯白背景，干净技术型排版。\n"
    "{anchor}\n"
    "板面内容：上方一行8个表情头像——平静、好奇、紧张、惊讶、害怕、悲伤、坚定、放松；"
    "中间一行4个头部视角——四分之三视角、正侧面、仰视、俯视；"
    "下方一行4个手部动作特写——放松垂放、指向、抓握（握书/握背包带）、轻触脸颊。\n"
    "所有头像和视角必须是同一张脸、同一个人，只改变表情与角度，不得改变脸型、发型、眼镜、服装领口。\n"
    "{hard}\n"
    "剪纸风格：头部由分层彩色纸片剪裁叠贴，边缘有清晰切割感，纸层投影方向统一，轻微纸纹。\n"
    "不要任何文字、数字、标签、水印。整板干净专业。"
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

def gen_board(char_key, board_key, template, st, attempt=1):
    tag = f"{char_key}_{board_key}{attempt:02d}"
    if st.get(tag, {}).get("done"):
        print(f"[{tag}] already done, skip", flush=True)
        return
    spec = CHARACTERS[char_key]
    prompt = template.format(anchor=spec["anchor"], hard=spec["hard"])
    (OUT / f"{tag}_prompt.txt").write_text(prompt, encoding="utf-8")
    if st.get(tag, {}).get("task"):
        tid = st[tag]["task"]
        print(f"[{tag}] resume task {tid}", flush=True)
    else:
        h = "1080" if board_key == "turn" else "1080"
        ni = [
            {"nodeId": "16", "fieldName": "text", "fieldValue": prompt},
            {"nodeId": "1", "fieldName": "value", "fieldValue": "1920"},
            {"nodeId": "15", "fieldName": "value", "fieldValue": h},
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
    st = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}
    for ck in CHARACTERS:
        gen_board(ck, "turn", TURNAROUND, st)
        gen_board(ck, "face", FACES, st)
    print("S1v2 DONE", flush=True)

if __name__ == "__main__":
    main()
