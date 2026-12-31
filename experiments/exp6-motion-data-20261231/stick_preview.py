# -*- coding: utf-8 -*-
"""实验六·Kimodo 路线第一步：运动数据 → 侧视火柴人预览（重定向前的质量验证）。

输入: kimodo_walk_test.npz (SOMA 77 关节, 30fps, Y-up, 前进 +Z)
输出:
  stick_sheet.png   跟随镜头 24 帧密集接触表（0.17s 采样）
  stick.mp4         30fps 跟随镜头视频
  tracks.png        足部 Z 轨迹 + 髋高曲线 + 接触标志（验证脚钉地）
"""
import sys, math
import numpy as np
import av
from PIL import Image, ImageDraw

sys.stdout.reconfigure(encoding='utf-8')

import os
NPZ = sys.argv[1]
TAG = sys.argv[2]
STEP = int(sys.argv[3]) if len(sys.argv) > 3 else 5
OUT = r'D:\AI-Teaching-Assistant\groups\g1\exp5-2d\exp6-kimodo'

# SOMA77 关节索引（bone_order 顺序）
J = {'Hips':0,'Spine1':1,'Spine2':2,'Chest':3,'Neck1':4,'Neck2':5,'Head':6,'HeadEnd':7,
     'LSho':11,'LArm':12,'LFore':13,'LHand':14,
     'RSho':39,'RArm':40,'RFore':41,'RHand':42,
     'LLeg':67,'LShin':68,'LFoot':69,'LToe':70,
     'RLeg':72,'RShin':73,'RFoot':74,'RToe':75}

d = np.load(NPZ, allow_pickle=True)
pj = d['posed_joints']          # (120,77,3) 世界坐标
fc = d['foot_contacts']         # (120,6) [L_heel,L_toe,L_toeend,R_heel,R_toe,R_toeend]
root = d['smooth_root_pos']     # (120,3)
N = pj.shape[0]; FPS = 30
print(f'frames={N} fps={FPS} travel Z: {root[:,2].min():.2f}→{root[:,2].max():.2f} m')

# --- 侧视投影: screen_x = Z(前进), screen_y = Y(上); X = 深度(近远) ---
def proj(p): return (p[2], p[1], p[0])  # (sx, sy, depth)

S = 300.0  # px per meter (帧内)
def draw_frame(i, W=520, H=700, follow=True):
    im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
    gz = root[i,2] if follow else 0.0
    ox, oy = W/2 - 0.0*S, H - 90  # 屏幕原点
    def P(j):
        p = pj[i, J[j]]
        sx = (p[2]-gz)*S + W/2
        sy = oy - p[1]*S
        return (sx, sy, p[0])
    def line(a, b, w=7, col=(35,35,45)):
        dr.line([a[:2], b[:2]], fill=col, width=w)
    # 深度: X<0 = 远(细浅), X>0 = 近(粗深)
    def limbs(chain, col, base_w):
        for a, b in zip(chain[:-1], chain[1:]):
            dep = (a[2]+b[2])/2
            k = 1.0 if dep < 0 else 1.25
            line(a, b, int(base_w*k), col)
    # 腿: 颜色区分接触(支撑=红点标记脚)
    Lc = (fc[i,1] > 0.5)  # 左 toe 接触
    Rc = (fc[i,4] > 0.5)
    lcol = (200,60,50) if Lc else (90,110,200)
    rcol = (200,60,50) if Rc else (90,110,200)
    limbs([P('Hips'),P('LLeg'),P('LShin'),P('LFoot'),P('LToe')], lcol, 10)
    limbs([P('Hips'),P('RLeg'),P('RShin'),P('RFoot'),P('RToe')], rcol, 10)
    # 躯干/头
    limbs([P('Hips'),P('Spine1'),P('Spine2'),P('Chest'),P('Neck1'),P('Neck2'),P('Head')], (35,35,45), 12)
    hd = P('Head'); he = P('HeadEnd')
    dr.ellipse([he[0]-13, he[1]-13, he[0]+13, he[1]+13], fill=(35,35,45))
    # 手臂(在躯干后画=先画, 用浅色)
    limbs([P('Chest'),P('LSho'),P('LArm'),P('LFore'),P('LHand')], (150,150,165), 6)
    limbs([P('Chest'),P('RSho'),P('RArm'),P('RFore'),P('RHand')], (150,150,165), 6)
    # 地面线
    dr.line([(0, oy+6), (W, oy+6)], fill=(200,200,205), width=3)
    # 接触标记: 十字画在接触脚的脚尖世界位置
    for ch, toe in ((1,'LToe'), (4,'RToe')):
        if fc[i, ch] > 0.5:
            p = pj[i, J[toe]]
            sx = (p[2]-gz)*S + W/2; sy = oy - p[1]*S
            dr.line([(sx-9, sy-9), (sx+9, sy+9)], fill=(220,30,30), width=4)
            dr.line([(sx-9, sy+9), (sx+9, sy-9)], fill=(220,30,30), width=4)
    dr.text((10, 8), f'F{i:03d} t={i/FPS:.2f}s L{"C" if Lc else "-"} R{"C" if Rc else "-"}', fill=(30,30,30))
    return im

# 1) 跟随镜头密集表: 24 帧, 每 5 帧(0.167s)
frames = [draw_frame(i) for i in range(0, N, STEP)][:24]
cols, rows = 6, 4
w, h = frames[0].size
tw, th = w//2, h//2
sheet = Image.new('RGB', (cols*tw, rows*th), 'white')
for k, f in enumerate(frames):
    sheet.paste(f.resize((tw, th), Image.LANCZOS), ((k%cols)*tw, (k//cols)*th))
sheet.save(OUT + '\\\\' + TAG + '_sheet.png'); print('sheet ok', len(frames))

# 2) 跟随镜头视频
container = av.open(OUT + '\\\\' + TAG + '.mp4', 'w')
st = container.add_stream('libx264', rate=FPS); st.width = 520; st.height = 700
st.pix_fmt = 'yuv420p'; st.options = {'crq': '20', 'crf': '20'}
for i in range(N):
    fr = av.VideoFrame.from_image(draw_frame(i))
    for pk in st.encode(fr): container.mux(pk)
for pk in st.encode(): container.mux(pk)
container.close(); print('mp4 ok')

# 3) 轨迹图: 足 Z(世界) + 髋 Y, 接触期背景
W, H = 1200, 560
im = Image.new('RGB', (W, H), 'white'); dr = ImageDraw.Draw(im)
L, R, B, T = 60, W-40, H-50, 30
zmin, zmax = pj[:,:,2].min(), pj[:,:,2].max()
ymin, ymax = root[:,1].min()-0.02, root[:,1].max()+0.02
def XZ(z): return L + (z-zmin)/(zmax-zmin) * (R-L)
def YY(y): return B - (y-ymin)/(ymax-ymin) * (B-T)
# 接触背景
for i in range(N):
    if fc[i,1] > 0.5:
        dr.rectangle([XZ(pj[i,J['LToe'],2])-2, T, XZ(pj[i,J['LToe'],2])+2, B], fill=(255,230,230))
    if fc[i,4] > 0.5:
        dr.rectangle([XZ(pj[i,J['RToe'],2])-2, T, XZ(pj[i,J['RToe'],2])+2, B], fill=(230,255,230))
for nm, jo, col in (('LToe', 'LToe', (90,110,200)), ('RToe', 'RToe', (220,120,60)),
                    ('LFoot','LFoot',(60,80,160)), ('RFoot','RFoot',(190,95,40))):
    pts = [(XZ(pj[i,J[jo],2]), YY(pj[i,J[jo],1])) for i in range(N)]
    dr.line(pts, fill=col, width=3)
for k, nm in enumerate(('LToe','LFoot','RToe','RFoot')):
    dr.text((L+5, T+10+16*k), nm, fill=(90,110,200) if k<2 else (220,120,60))
# 髋高
pts = [(XZ(root[i,2]), YY(root[i,1])) for i in range(N)]
dr.line(pts, fill=(30,30,30), width=4)
dr.text((L+80, T+50), 'Hips Y (root height)', fill=(30,30,30))
# 时间刻度
for sec in range(0, 5):
    i = min(sec*FPS, N-1)
    x = XZ(pj[i, J['LToe'], 2])
    dr.line([(x, B), (x, B+8)], fill=(120,120,120)); dr.text((x-5, B+10), f'{sec}s', fill=(120,120,120))
dr.text((L, 5), 'Z forward (m) / feet Z+Y / hips Y; pink=L contact, green=R contact', fill=(80,80,80))
im.save(OUT + '\\\\' + TAG + '_tracks.png'); print('tracks ok')
print('DONE')

