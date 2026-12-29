import csv, json, subprocess
from datetime import datetime

rows = list(csv.DictReader(open('usage.csv', encoding='utf-8-sig')))
for r in rows:
    r['seq'] = int(r['seq']); r['total'] = float(r['total'])
    r['t'] = datetime.fromisoformat(r['time'])

# 两轮会话边界
sids = sorted(set(r['session'] for r in rows))
r1 = [r for r in rows if r['session']==sids[0]]
r2 = [r for r in rows if r['session']==sids[1]]

def phase(rs, bounds):
    out=[]
    for i,(name,t0,t1) in enumerate(bounds):
        seg=[r for r in rs if t0 <= r['t'] <= t1]
        out.append((name, len(seg), sum(r['total'] for r in seg)/1e6,
                    seg[0]['t'].strftime('%H:%M:%S') if seg else '-', seg[-1]['t'].strftime('%H:%M:%S') if seg else '-'))
    return out

b1 = [
 ('读包+环境', datetime(2026,12,29,11,14,45), datetime(2026,12,29,11,21,30)),
 ('脚本+配音+ASR', datetime(2026,12,29,11,21,30), datetime(2026,12,29,11,33,47)),
 ('时间轴', datetime(2026,12,29,11,33,47), datetime(2026,12,29,11,35,25)),
 ('内容模块', datetime(2026,12,29,11,35,25), datetime(2026,12,29,11,47,8)),
 ('渲染调试(至撞墙)', datetime(2026,12,29,11,47,8), datetime(2026,12,29,11,52,50)),
]
b2 = [
 ('重读包(撞墙重复)', datetime(2026,12,29,11,57,29), datetime(2026,12,29,12,5,0)),
 ('续渲染+合成', datetime(2026,12,29,12,5,0), datetime(2026,12,29,12,31,44)),
 ('质检+note收口', datetime(2026,12,29,12,31,44), datetime(2026,12,29,12,35,40)),
]
print('=== round 1 分阶段 (M tokens) ===')
for n,c,s,t0,t1 in phase(r1,b1): print(f'{n:<18} {c:>4} 条  {s:>7.2f}M  {t0}-{t1}')
print(f"{'合计':<18} {len(r1):>4} 条  {sum(r['total'] for r in r1)/1e6:>7.2f}M")
print()
print('=== round 2 分阶段 (M tokens) ===')
for n,c,s,t0,t1 in phase(r2,b2): print(f'{n:<18} {c:>4} 条  {s:>7.2f}M  {t0}-{t1}')
print(f"{'合计':<18} {len(r2):>4} 条  {sum(r['total'] for r in r2)/1e6:>7.2f}M")
print()
print(f"总 metered: {sum(r['total'] for r in rows)/1e6:.2f}M  (r1 {sum(r['total'] for r in r1)/1e6:.2f}M / r2 {sum(r['total'] for r in r2)/1e6:.2f}M)")

# round 2 前 8 分钟工具调用（找重读边界）
led = subprocess.run(['python','-X','utf8','forensic.py'],capture_output=True,text=True).stdout
r2start=False
for line in led.splitlines():
    if 'glm53-run01' in line or not line.strip(): continue
    try:
        seq=int(line.split()[0])
    except: continue
    if 'turn/end 2026-12-29 11:52' in line: r2start=False
    if 'turn/end 2026-12-29 12:35' in line: break
    if r2start and any(k in line for k in ('read ','write ','edit ','pwsh','glob','job')):
        print('R2:', line[:120])
    if '11:52:50' in line: r2start=True
