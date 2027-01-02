# -*- coding: utf-8 -*-
"""exp8 全篇量产：状态锚（日=VL01帧/夜=夜分级/改造=i2i）＋12 镜提示词（exp7 电影级 beat 原文）
＋3 个并行 shots 文件。锚就绪后本脚本退出，提交由 pwsh 三个后台进程并行跑。"""
import json
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
E8 = Path(r'D:\AI-Teaching-Assistant\groups\g1\exp8-boot')
E7 = G1 = Path(r'D:\AI-Teaching-Assistant\groups\g1')
REF = E7 / 'exp7-diffusion' / 'ref'
OUT = E8 / 'out'
REFS = E8 / 'refs'
PY = r'D:\ComfyUI_windows_portable\python_embeded\python.exe'
FF = r'D:\qjcNetDiskDownload\deepseek-harness\project\103\tools\ffmpeg\bin'
VL01 = OUT / 'VL01_s485158972456379_0.mp4'

# ---- 1) 日锚：VL01 抽 3 帧 ----
REFS.mkdir(exist_ok=True)
for i, t in enumerate(['2.0', '6.5', '11.0']):
    r = subprocess.run([FF + r'\ffmpeg.exe', '-y', '-ss', t, '-i', str(VL01), '-frames:v', '1',
                        str(REFS / f'day_t{i}.png')], capture_output=True)
    assert (REFS / f'day_t{i}.png').exists(), f'日帧 {t} 失败'
print('日锚 3 帧')

# ---- 2) 夜锚：夜分级 ----
sys.path.insert(0, str(E8))
from night_grade import night_grade
for i in range(3):
    night_grade(str(REFS / f'day_t{i}.png'), str(REFS / f'night_t{i}.png'))
print('夜锚 3 帧')

# ---- 3) 改造锚：i2i 0.72（同步等它完成）----
hop_prompt = E8 / 'prompts' / 'hop_redesign.txt'
hop_prompt.parent.mkdir(exist_ok=True)
hop_prompt.write_text(
    'Flat vector editorial illustration. Redesign the same print room keeping the bones EXACTLY '
    '(sand-cream walls, deep-teal wainscot, wooden door on the right, two tall arched windows on the left, '
    'long counter with printers on the left, terracotta floor): now tidy and reorganized with a dark straight '
    'pickup line painted on the floor from the door to the counter, TWO binding-station desks on the right '
    'side, a low wooden screen partition with a small side table in the far corner. Bright warm daylight.',
    encoding='utf-8')
j = {'stage': 'exp8-anchor-redesign', 'jobs': [
    {'id': 'anchor_redesign', 'kind': 'i2i', 'prompt_file': 'prompts/hop_redesign.txt',
     'ref': 'refs/day_t1.png', 'denoise': 0.72, 'w': 1344, 'h': 768, 'seed': 202501100001, 'rolls': 2}]}
(E8 / 'jobs_anchor.json').write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding='utf-8')
r = subprocess.run([PY, '-X', 'utf8', str(E8 / 'img_shots.py'), '--go', '--jobs', str(E8 / 'jobs_anchor.json')],
                   capture_output=True, text=True, encoding='utf-8', timeout=900)
print((r.stdout or '')[-400:])
red = sorted(OUT.glob('anchor_redesign_s*_0.png'), key=lambda p: p.stat().st_mtime)
assert red, '改造锚生成失败'
redesign_ref = red[-1].name
print('改造锚 →', redesign_ref)

# ---- 4) 12 镜提示词（exp7 原文拷贝）----
PROMPT_SRC = {
    'S01': 'S01_ref2va_v2.txt', 'S02': 'S02_prompt.txt', 'S03': 'S03_prompt.txt',
    'S04': 'S04R_prompt.txt', 'S24': 'S24R_prompt.txt',
    'S21': 'S21R_prompt.txt', 'S22': 'S22R_prompt.txt', 'S23': 'S23_prompt.txt',
    'S45': 'S45R_prompt.txt', 'S46': 'S46R_prompt.txt', 'S47': 'S47_prompt.txt', 'S48': 'S48R_prompt.txt',
}
(E8 / 'prompts' / 'final').mkdir(exist_ok=True)
for sid, src in PROMPT_SRC.items():
    (E8 / 'prompts' / 'final' / f'{sid}.txt').write_text(
        (REF / src).read_text(encoding='utf-8'), encoding='utf-8')
print('12 镜提示词')

# ---- 5) 3 个 shots 文件 ----
DUR = {'S01': 6.3, 'S02': 6.2, 'S03': 6.5, 'S04': 3.3, 'S24': 7.4,
       'S21': 7.1, 'S22': 7.8, 'S23': 6.9,
       'S45': 6.8, 'S46': 5.9, 'S47': 7.5, 'S48': 8.1}
GROUPS = {
    'day': (['S01', 'S02', 'S03', 'S04', 'S24'], ['refs/day_t0.png', 'refs/day_t1.png', 'refs/day_t2.png']),
    'night': (['S21', 'S22', 'S23'], ['refs/night_t0.png', 'refs/night_t1.png', 'refs/night_t2.png']),
    'redesign': (['S45', 'S46', 'S47', 'S48'], [f'out/{redesign_ref}']),
}
for g, (sids, refs) in GROUPS.items():
    shots = [{'id': sid, 'kind': 'ref2va', 'prompt_file': f'prompts/final/{sid}.txt',
              'images': refs, 'duration': DUR[sid], 'steps': 4, 'megapixels': 2.07, 'repeats': 1}
             for sid in sids]
    (E8 / f'shots_full_{g}.json').write_text(
        json.dumps({'stage': f'exp8-full-{g}', 'shots': shots}, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f'shots_full_{g}.json: {len(sids)} 镜')
print('全就绪')
