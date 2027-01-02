# -*- coding: utf-8 -*-
"""探针2-①：用 RH「一键角色设计」工作流出高质量剪纸角色设定图。
图手术：绕过内置 Gemini 提示流水线（其模板强制 CG/好莱坞画风，与剪纸冲突），
直接把剪纸风格设定集提示写进 Nano Banana 2 节点；参考图=代码域正面全身。
"""
import sys, json, time
from pathlib import Path
sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\820')
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\820\experiments')
from experiments import rh_task

SANDBOX = '2093518439926218753'   # ref2va/t2v 载体（仅作验证用 id，内容被整体覆盖）
SHEET_PROMPT = """Create a professional character reference sheet in layered cut-paper collage style: flat color planes with soft paper grain, subtle offset drop shadows between paper layers, hand-cut paper edges. Strictly no photorealism, no 3D rendering, no gradients. Everything looks cut from colored paper and layered by hand.

The character is the young woman from the reference image: shoulder-length brown hair, round friendly face, yellow hooded jacket, dark red backpack with two shoulder straps, dark trousers, white sneakers. Preserve her exact identity, face, body proportions and clothing in every view.

Sheet layout on a clean warm cream paper background with thin cut-paper dividers:
- Left panel: full-body front view, standing straight, arms relaxed at her sides, neutral calm expression.
- Right upper panel: two full-body views side by side - a right-facing side profile (walking pose, one arm swinging forward) and a back view showing the backpack and its two straps.
- Right lower panel: three facial close-ups in a row - (1) neutral calm, (2) hesitant uneasy glance to the side, (3) gentle small smile.

Every view uses the same flat cut-paper shapes, the same palette (yellow jacket, dark red backpack, brown hair, dark trousers, white shoes, cream paper), and the same soft even lighting. Consistent character proportions across all views, crisp hand-cut edges, subtle paper grain, high resolution, no background clutter, no text labels."""

def main():
    key = rh_task.load_api_key()
    g = json.loads((HERE / 'wf_graphs' / 'char_design_2030608514263031810.json').read_text(encoding='utf-8'))
    # 1) 参考图上传
    up = rh_task.upload_file(key, HERE / 'assets' / 'ref_protagonist_front_full.png')
    print('参考图上传：', up)
    g['10']['inputs']['image'] = up
    # 2) 绕过 LLM 链：Nano Banana 直接吃我们的提示
    g['3']['inputs']['prompt'] = SHEET_PROMPT
    g['3']['inputs']['seed'] = 1855192491
    g['3']['inputs']['aspectRatio'] = '21:9'
    g['3']['inputs']['resolution'] = '2k'
    # 3) 剪掉不再被引用的节点（1/23/6/5/24/2/26）
    for nid in ('1', '23', '6', '5', '24', '2', '26'):
        g.pop(nid, None)
    print('图节点：', sorted(g, key=int))
    # 4) 提交（通道 A：sandbox id 仅作验证，内容被 workflow 参数整体覆盖）
    tid = rh_task.run_workflow_json(key, json.dumps(g, ensure_ascii=False), sandbox_id=SANDBOX)
    print('task_id：', tid)
    out = rh_task.wait_task(key, tid, poll=15, max_wait=900)
    outs = out.get('taskOutputs') or []
    pts = [o.get('chargedPoint') for o in outs if isinstance(o, dict) and o.get('chargedPoint')]
    cost = [o.get('taskCostTime') for o in outs if isinstance(o, dict) and o.get('taskCostTime')]
    print('chargedPoint=', pts, 'costTime=', cost, 'state=', out.get('taskState'))
    urls = rh_task.collect_file_urls(out)
    print('outputs：', len(urls))
    dst = HERE / 'out' / 'ai_char_sheet.png'
    for u in urls:
        if u.lower().split('?')[0].endswith(('.png', '.jpg', '.jpeg', '.webp')):
            rh_task.download(u, dst)
            print('已存：', dst, dst.stat().st_size, 'bytes')
            break
    else:
        print('!! 没有图像输出，urls：', urls)
    # 台账
    import csv, hashlib
    h = hashlib.sha256(dst.read_bytes()).hexdigest() if dst.exists() else ''
    row = ['probe2', 'char_sheet', 'imggen(nanobanana2)', SANDBOX, tid, '1855192491', '', '',
           pts[0] if pts else 'unknown', cost[0] if cost else '', out.get('taskState', ''),
           str(dst) if dst.exists() else '', h, '绕过内置LLM链，直接剪纸设定集提示；21:9 2k']
    with (HERE / 'ledger.csv').open('a', encoding='utf-8-sig', newline='') as f:
        csv.writer(f).writerow(row)
    print('台账已记。')

if __name__ == '__main__':
    main()
