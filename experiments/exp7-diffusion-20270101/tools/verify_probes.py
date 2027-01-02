# -*- coding: utf-8 -*-
"""探针产物核验：解码检查、联系表、台账修复（如实记账，未知费用记 unknown）。"""
import sys, csv, hashlib, json, subprocess
from pathlib import Path
import av
from PIL import Image

sys.stdout.reconfigure(encoding='utf-8')
HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
QC = HERE / 'qc'
QC.mkdir(exist_ok=True)


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def probe(p: Path):
    c = av.open(str(p))
    s = c.streams.video[0]
    frames = []
    n = 0
    for fr in c.decode(video=0):
        if n % max(1, int(s.frames or 120) // 8) == 0 and len(frames) < 8:
            frames.append(fr.to_image())
        n += 1
    info = dict(codec=s.codec_context.name, w=s.width, h=s.height,
                rate=str(s.average_rate), frames=n, dur=round(float(c.duration) / 1e6, 2))
    c.close()
    return info, frames


clips = sorted(OUT.glob('*.mp4'))
rows = []
print('=== 产物核验 ===')
for p in clips:
    try:
        info, frames = probe(p)
    except Exception as e:
        print(f'{p.name}: 解码失败 {e}')
        continue
    print(f"{p.name}: {info['codec']} {info['w']}x{info['h']} rate={info['rate']} "
          f"frames={info['frames']} dur={info['dur']}s sha={sha256(p)[:12]}")
    rows.append(dict(name=p.name, path=p, info=info, frames=frames, sha=sha256(p)))
    # 单片联系表（8 帧，640 宽）
    if frames:
        w, h = 640, int(640 * info['h'] / info['w'])
        sheet = Image.new('RGB', (w * 4, h * 2), 'white')
        for i, im in enumerate(frames[:8]):
            sheet.paste(im.resize((w, h), Image.LANCZOS), ((i % 4) * w, (i // 4) * h))
        sheet.save(QC / (p.stem + '_sheet.png'))

# 总览：每片 6 帧，480x270
if rows:
    cw, ch = 480, 270
    over = Image.new('RGB', (cw * 6, ch * len(rows)), 'white')
    for r, row in enumerate(rows):
        fr = row['frames']
        pick = [fr[min(len(fr) - 1, int(i * (len(fr) - 1) / 5))] for i in range(6)] if fr else []
        for i, im in enumerate(pick):
            over.paste(im.resize((cw, ch), Image.LANCZOS), (i * cw, r * ch))
    over.save(QC / 'overview_all.png')
    print('总览：', QC / 'overview_all.png', over.size)

# 探针 A 的 task_id 已知 → 回填 coins / cost
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\820')
sys.path.insert(0, r'D:\qjcNetDiskDownload\deepseek-harness\project\820\experiments')
from experiments import rh_task  # noqa: E402
key = rh_task.load_api_key()
backfill = {}
for tid in ('2138458853597757952', '2138459098138264064'):
    try:
        outs = rh_task.task_outputs(key, tid)
        items = outs if isinstance(outs, list) else (outs.get('taskOutputs') or [])
        coins = sum(float(o.get('consumeCoins') or 0) for o in items if isinstance(o, dict))
        cost = max((float(o.get('taskCostTime') or 0) for o in items if isinstance(o, dict)), default='')
        backfill[tid] = (coins if coins else 'unknown', cost)
        print(f'task {tid}: coins={backfill[tid][0]} cost={cost}')
    except Exception as e:
        print(f'task {tid}: 查询失败 {str(e)[:100]}')

# 重写台账（如实：A 用回填值；B/C 的 task_id 与 coins 未捕获 → 记 unknown 并注明原因）
old = list(csv.DictReader((HERE / 'ledger.csv').open(encoding='utf-8-sig')))
cols = old[0].keys() if old else []
new_rows = []
for r in old:
    shot = r['镜头']
    if r['状态'] == 'SUCCESS' and r['task_id'] in backfill:
        r['coins'], r['cost_time_s'] = backfill[r['task_id']]
    if r['状态'] == 'FAILED':
        # 任务本身成功（mp4 已落盘），失败的是本地解包后处理
        seed = r['seed']
        cand = [x for x in rows if f'_{shot}_' in x['name'] and f'_s{seed}_' in x['name']]
        if cand:
            x = cand[0]
            r['状态'] = 'SUCCESS'
            r['产物'] = str(x['path'])
            r['sha256'] = x['sha']
            r['coins'] = 'unknown'
            r['备注'] = ('任务成功、产物已落盘；本地解包后处理异常（ZipFile 上下文内 unlink → WinError 32）'
                         '导致 task_id 与 coins 未捕获')
    new_rows.append(r)
with (HERE / 'ledger.csv').open('w', encoding='utf-8-sig', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(cols))
    w.writeheader()
    w.writerows(new_rows)
print('\n=== 台账（修复后）===')
for r in new_rows:
    print(f"{r['镜头']:7s} {r['路线']:7s} {r['状态']:8s} coins={r['coins']:>8s} "
          f"cost={r['cost_time_s']:>6s} {Path(r['产物']).name if r['产物'] else '-'}")
