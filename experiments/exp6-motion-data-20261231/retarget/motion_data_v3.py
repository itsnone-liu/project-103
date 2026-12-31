"""Experiment 6 r3 (v3): Kimodo SOMA77 mocap -> existing paper rig, per-shot config.

Shot 1 (walk -> stop, 250 frames) keeps the eye-approved v2 walk retarget verbatim
(same projection, same limb panels, same formulas); only the source file, frame count
and start x are configurable. Shot 2 (stand -> half squat -> hold, 200 frames) adds a
sit retarget driven by the same NPZ (root drop, legs, torso tilt, arms, contact flags)
and the head yaw/pitch from global_rot_mats[:,6].

No authored phase curves or limb oscillators: every per-frame value is a function of
the capture (linear interpolation between 30 fps samples at the remapped time).
Y maps to screen y (up); forward +Z maps to screen x (right). X is depth only.
"""
from pathlib import Path
from functools import lru_cache
from math import atan2, degrees, radians, tan, sin
import numpy as np

FPS = 25
GROUND = 257 + .741 * 975
UNIT = .741
HIP_STOCK = 257 + UNIT * 488
D = Path(__file__).resolve().parent.parent.parent / 'exp6-kimodo'
L_LEG = (67, 68, 69, 70, 71); R_LEG = (72, 73, 74, 75, 76)
L_ARM = (12, 13, 14, 15); R_ARM = (40, 41, 42, 43)

SHOTS = {
    'shot1': dict(npz=D / 'walkstop_seed404.npz', start=358., frames=250, kind='walk',
                  tmap='identity', source='kimodo-walk'),
    'shot2': dict(npz=D / 'shot2_sit_seed505.npz', start=770., frames=200, kind='sit',
                  tmap='sit', source='kimodo-sit'),
}

# ---------------------------------------------------------------------------
# Shot-2 time remap (the only two allowed transforms from the brief):
#   stand segment  src 0 .. 0.67 s   -> film 0 .. 2.50 s   (stretched)
#   sink  segment  src 0.67 .. 2.70 s -> played at 0.8x     (film 2.50 .. 5.0375 s)
#   hold: source continues at its own rate from 2.70 s, clamped at the capture end.
# ---------------------------------------------------------------------------
SIT_STAND_SRC = 0.67
SIT_STAND_FILM = 2.50
SIT_SINK_RATE = 0.8
SIT_SINK_SRC_END = 2.70
SIT_SINK_FILM = (SIT_SINK_SRC_END - SIT_STAND_SRC) / SIT_SINK_RATE   # 2.5375 s


def tmap_sit(t):
    if t <= SIT_STAND_FILM:
        return SIT_STAND_SRC * (t / SIT_STAND_FILM)
    if t <= SIT_STAND_FILM + SIT_SINK_FILM:
        return SIT_STAND_SRC + (t - SIT_STAND_FILM) * SIT_SINK_RATE
    return SIT_SINK_SRC_END + (t - SIT_STAND_FILM - SIT_SINK_FILM)


def tmap(name, t):
    if name == 'identity':
        return t
    if name == 'sit':
        return tmap_sit(t)
    raise ValueError(name)


# ---------------------------------------------------------------------------
# Loading / resampling
# ---------------------------------------------------------------------------
@lru_cache(None)
def load(key):
    z = np.load(SHOTS[key]['npz'])
    return (z['posed_joints'].astype(float), z['foot_contacts'].astype(float),
            z['smooth_root_pos'].astype(float), z['global_rot_mats'].astype(float))


def _lerp(arr, s):
    T = len(arr)
    s = min(float(T) - 1., max(0., s))
    a = min(T - 1, int(s)); b = min(T - 1, a + 1); t = s - a
    return arr[a] * (1 - t) + arr[b] * t


# ---------------------------------------------------------------------------
# Shot 1: walk -> stop (v2 retarget, same formulas)
# ---------------------------------------------------------------------------
@lru_cache(None)
def walk_source(key='shot1'):
    js, contact, root, _ = load(key)
    tips = np.r_[js[contact[:, 1] > .5, 71, 1], js[contact[:, 4] > .5, 76, 1]]
    floor = float(np.median(tips))
    height = float(np.mean(root[:, 1]))
    scale = (GROUND - HIP_STOCK) / (height + floor)
    baseline = {}
    for name, leg, ch in (('L', L_LEG, 0), ('R', R_LEG, 1)):
        st = contact[:, 1 + 3 * ch] > .5
        baseline[name] = float(np.median(np.degrees(np.arctan2(
            js[st, leg[4], 1] - js[st, leg[2], 1],
            js[st, leg[4], 2] - js[st, leg[2], 2]))))
    return js, contact, root, scale, floor, baseline


@lru_cache(None)
def walk_poses(key='shot1'):
    cfg = SHOTS[key]
    js, contact, root, scale, floor, baseline = walk_source(key)
    j0 = js[0]
    z0 = float(j0[0, 2]); ymean = float(root[:, 1].mean())
    lean0 = degrees(atan2(j0[3, 1] - j0[0, 1], j0[3, 2] - j0[0, 2]))
    pitch0 = degrees(atan2(j0[7, 1] - j0[4, 1], j0[7, 2] - j0[4, 2]))
    start = cfg['start']; n_frames = cfg['frames']

    def point(j, k):
        return [float(start + (j[k, 2] - z0) * scale), float(GROUND - scale * (j[k, 1] - floor))]

    result = []
    for n in range(n_frames):
        s = min(len(js) - 1., tmap(cfg['tmap'], n / FPS) * 30.0)
        j = _lerp(js, s); flags = _lerp(contact, s)
        feet = {}
        for name, leg, ch in (('L', L_LEG, 0), ('R', R_LEG, 1)):
            hip, knee, ankle, toe, tip = [point(j, k) for k in leg]
            toeon = flags[1 + 3 * ch] > .5; heel = flags[3 * ch] > .5
            stage = 'flat' if toeon and heel else ('push' if toeon else 'swing')
            raw = degrees(atan2(tip[1] - ankle[1], tip[0] - ankle[0]))
            feet[name] = dict(hip=hip, knee=knee, ankle=ankle, toe=tip, tip=tip, ball=toe,
                stage=stage, pitch=raw + baseline[name], shadow=1. if toeon else .28,
                d=60., depth=float(j[leg[2], 0]), toeon=bool(toeon), heelon=bool(heel))
        arms = {}
        for name, idx in (('L', L_ARM), ('R', R_ARM)):
            shoulder, elbow, wrist, hand = [point(j, k) for k in idx]
            arms[name] = dict(shoulder=shoulder, elbow=elbow, wrist=wrist, hand=hand,
                nearhand=point(j, 15 if name == 'L' else 43), depth=float(j[idx[1], 0]))
        result.append(dict(x=start + (j[0, 2] - z0) * scale, feet=feet, arms=arms,
            order=('R', 'L') if j[L_LEG[2], 0] > j[R_LEG[2], 0] else ('L', 'R'),
            hips_y=GROUND - scale * (j[0, 1] - floor), hips_dx=(j[0, 2] - z0) * scale - start,
            bob=-(scale * (j[0, 1] - ymean)) / UNIT,
            lean=degrees(atan2(j[3, 1] - j[0, 1], j[3, 2] - j[0, 2])) - lean0,
            head_pitch=degrees(atan2(j[7, 1] - j[4, 1], j[7, 2] - j[4, 2])) - pitch0,
            source_time=s / 30., take=[bool(x > .5) for x in flags]))
    for q in result: q['source'] = cfg['source']; q['kind'] = 'walk'
    return result


def walk_pose(n, key='shot1'):
    ps = walk_poses(key); cfg = SHOTS[key]
    return ps[max(0, min(cfg['frames'] - 1, int(n)))]


# ---------------------------------------------------------------------------
# Shot 2: stand -> sink -> hold (sit retarget)
# ---------------------------------------------------------------------------
BODY_ANGLE = 53.0          # same 3/4 view as the walker and the stock shot-2 opening
HEAD_TURN_GAIN = 1.0       # data yaw (deg, + = toward camera) -> rig angle offset
HEAD_PITCH_GAIN = 0.54     # data pitch 0..74 deg -> rigid nod 0..40 deg (rig support)
HEAD_PITCH_CAP = 40.0
HEAD_SMOOTH = 3            # moving-average window (source samples) on yaw / pitch


@lru_cache(None)
def sit_source(key='shot2'):
    js, contact, root, grm = load(key)
    tips = np.r_[js[contact[:, 1] > .5, 71, 1], js[contact[:, 4] > .5, 76, 1]]
    floor = float(np.median(tips))
    height = float(root[0, 1])
    scale = (GROUND - HIP_STOCK) / (height + floor)
    z0 = float(root[0, 2]); s = sin(radians(SHOTS[key].get('angle', BODY_ANGLE)))
    # 3/4 view projection: forward +Z -> screen x (cos of yaw is folded into the rig's stock
    # 3/4 templates); lateral X (+ = person's left = near side) -> screen x by -sin(angle).
    lateral = (js[:, :, 0] - js[:, :1, 0]) * s
    wx = SHOTS[key]['start'] + (js[:, :, 2] - z0) * scale - lateral * scale
    wy = GROUND - (js[:, :, 1] - floor) * scale
    baseline = {}
    for name, leg, ch in (('L', L_LEG, 0), ('R', R_LEG, 1)):
        raw_up = np.degrees(np.arctan2(wy[:, leg[2]] - wy[:, leg[4]], wx[:, leg[4]] - wx[:, leg[2]]))
        baseline[name] = float(np.median(raw_up[contact[:, 1 + 3 * ch] > .5]))
    # head yaw / pitch from the head joint's world rotation matrix (not the neck->head vector)
    R = grm[:, 6]
    yaw = np.degrees(np.arctan2(R[:, 0, 2], R[:, 2, 2]))
    pitch = np.degrees(np.arcsin(np.clip(-R[:, 1, 2], -1, 1)))
    def smooth(a):
        k = np.ones(HEAD_SMOOTH) / HEAD_SMOOTH
        pad = np.r_[a[:1].repeat(HEAD_SMOOTH // 2), a, a[-1:].repeat(HEAD_SMOOTH // 2)]
        return np.convolve(pad, k, mode='valid')
    yaw = smooth(yaw); pitch = smooth(pitch)
    # rigid paper torso: lean follows the hips -> shoulder-midpoint line (the data spine is
    # curved; the shoulders are what a rigid cut-out can reproduce). + = shoulder forward (+x).
    sx = (wx[:, 11] + wx[:, 39]) / 2; sy = (wy[:, 11] + wy[:, 39]) / 2
    torso = np.degrees(np.arctan2(sx - wx[:, 0], -(sy - wy[:, 0])))
    torso = torso - torso[0]
    # head yaw: data [yaw0 .. yawmax] -> rig supported [angle .. 88] (continuous, no per-frame jumps)
    y0 = float(yaw[0]); ymax = float(yaw.max())
    hgain = (88.0 - BODY_ANGLE) / max(1e-6, ymax - y0)
    return js, contact, root, wx, wy, scale, floor, baseline, yaw, pitch, torso, y0, hgain


@lru_cache(None)
def sit_poses(key='shot2'):
    cfg = SHOTS[key]
    js, contact, root, wx, wy, scale, floor, baseline, yaw, pitch, torso, y0, hgain = sit_source(key)
    result = []
    for n in range(cfg['frames']):
        s = min(len(js) - 1., tmap(cfg['tmap'], n / FPS) * 30.0)
        x = _lerp(wx, s); y = _lerp(wy, s); fl = _lerp(contact, s)
        def P(k): return [float(x[k]), float(y[k])]
        feet = {}
        for name, leg, ch in (('L', L_LEG, 0), ('R', R_LEG, 1)):
            hip, knee, ankle, toe, tip = [P(k) for k in leg]
            toeon = fl[1 + 3 * ch] > .5; heel = fl[3 * ch] > .5
            raw = degrees(atan2(tip[1] - ankle[1], tip[0] - ankle[0]))
            feet[name] = dict(hip=hip, knee=knee, ankle=ankle, toe=tip, tip=tip, ball=toe,
                stage='flat' if toeon and heel else ('push' if toeon else 'swing'),
                pitch=raw + baseline[name], shadow=1. if toeon else .28,
                d=60., depth=float(_lerp(js[:, leg[2], 0], s)), toeon=bool(toeon), heelon=bool(heel))
        arms = {}
        for name, idx in (('L', L_ARM), ('R', R_ARM)):
            shoulder, elbow, wrist, hand = [P(k) for k in idx]
            arms[name] = dict(shoulder=shoulder, elbow=elbow, wrist=wrist, hand=hand,
                nearhand=P(15 if name == 'L' else 43), depth=float(_lerp(js[:, idx[1], 0], s)))
        tt = float(_lerp(torso, s)); yy = float(_lerp(yaw, s)); pp = float(_lerp(pitch, s))
        ha = min(88., max(BODY_ANGLE, BODY_ANGLE + (yy - y0) * hgain))
        result.append(dict(x=float(x[0]), feet=feet, arms=arms,
            order=('R', 'L') if float(_lerp(js[:, 69, 0], s)) >= float(_lerp(js[:, 74, 0], s)) else ('L', 'R'),
            hips_y=float(y[0]), hips_x=float(x[0]),
            drop=(float(y[0]) - 257) / UNIT - 488.,          # design units, 0 = stock hip height
            torso=tt, head_yaw=yy, head_pitch=min(HEAD_PITCH_CAP, max(0., HEAD_PITCH_GAIN * pp)),
            body_angle=BODY_ANGLE, head_angle=ha,
            source_time=s / 30., take=[bool(v > .5) for v in fl]))
    for q in result: q['source'] = cfg['source']; q['kind'] = 'sit'
    return result


def sit_pose(n, key='shot2'):
    ps = sit_poses(key); cfg = SHOTS[key]
    return ps[max(0, min(cfg['frames'] - 1, int(n)))]


def pose(n, key='shot1'):
    return walk_pose(n, key) if SHOTS[key]['kind'] == 'walk' else sit_pose(n, key)


# legacy v2 API (shot1)
def poses(): return walk_poses('shot1')
def source(): return walk_source('shot1')


# ---------------------------------------------------------------------------
# Renderer adapters (same stock panels as v2 motion_data.py)
# ---------------------------------------------------------------------------
def _leg_panel(p, cloth, seam, shade, plane, a, b, W, r, extra):
    from character import local, curve
    T, l = local(a, b)
    pts = curve((-W, 0), (-W - 1, l * .55, -r, l + extra), (r, l + extra), (r + 2, l * .65, W, 0),
                (W, -W * 1.32, 0, -W), (-W, -W, -W, 0))
    p.cut(cloth, [T(*u) for u in pts], .32)
    p.line(seam, 2, T(-W + 5, 1), T(-r + 5, l - 4), z=0)


def draw_leg(actor, name):
    from character import local, curve
    from gait import rotate
    p = actor.p; q = actor.motion; foot = q['feet'][name]; unit = actor.unit
    near = name == 'L'
    def L(pt): return ((pt[0] - actor.world_x) / unit, (pt[1] - 257) / unit)
    hip, knee, ankle, toe = [L(foot[k]) for k in ('hip', 'knee', 'ankle', 'toe')]
    p.bob_trace.append(dict(side=name, hip=p.project(*hip, False), knee=p.project(*knee, False),
                            ankle=p.project(*ankle, False)))
    p.foot_trace[name] = {**foot, 'toe_local': toe, 'ankle_local': ankle}
    cloth = actor.pants if near else '#47495C'
    seam = '#3B3D4B' if near else '#606377'
    shade = '#171822' if near else '#37394D'
    plane = '#2A2C39' if near else '#53566A'
    _leg_panel(p, cloth, seam, shade, plane, hip, knee, 46, 39, 4)
    T, l = local(hip, knee)
    p.cut(plane, [T(*u) for u in curve((-42, 0), (-26, 20, -31, 65), (-34, l * .7, -38, l - 27),
                                       (-44, 44, -42, 0))], 0)
    p.line(seam, 2.5, T(-34, 14), (*T(-14, 38), *T(19, 42)), z=0)
    _leg_panel(p, cloth, seam, shade, plane, knee, ankle, 38, 31, 0)
    x, y = knee
    p.dot(cloth, x, y, 39, 39, 0)
    p.path(plane, (x - 27, y - 7), (x + 5, y - 26, x + 35, y - 13), (x + 40, y + 3, x + 32, y + 15),
           (x + 13, y - 4, x - 27, y - 7), z=0)
    p.path(shade, (x - 34, y + 1), (x - 5, y - 9, x + 21, y + 13), (x - 3, y + 1, x - 24, y + 15), z=0)
    p.line(seam, 1.7, (x - 29, y - 6), (x - 9, y - 13, x + 16, y - 5), z=0)
    dlocal = foot['d'] / UNIT
    def shoe(u, v):
        dx, dy = rotate((u, v + 48), foot['pitch'])
        return ankle[0] + dx, ankle[1] + dy
    def piece(color, *nodes, z=.4): p.cut(color, [shoe(*u) for u in curve(*nodes)], z)
    piece(actor.skin, (-17, -90), (17, -90), (16, -28), (-17, -28))
    piece('#D3D1CA', (-31, -18), (dlocal, -16), (dlocal, 0), (-31, 0), z=.48)
    piece('#F1F0EB', (-31, -12), (-31, -48), (-27, -53), (-9, -38, 12, -52), (22, -55), (50, -32),
          (dlocal, -32, dlocal, -14), (dlocal - 5, -9, -31, -11))
    for k in range(3):
        u = 18 + 7 * k; v = -43 + k * 6
        p.line('#C5C4BD', 2, shoe(u - 8, v), shoe(u + 10, v - 3))
    p.foot_trace[name].update(sole=[shoe(-31, -18), shoe(dlocal, -18)])


def draw_arm(actor, name, S=None):
    """Stock sleeve/hand driven by the projected shoulder-elbow-wrist chain.
    S: explicit shoulder anchor in local design coordinates (sit); None -> stock pose anchor."""
    from character import local, curve, L
    p = actor.p; q = actor.motion; i = 1 if name == 'R' else -1
    s, f = actor.s, actor.f
    S0 = (i * 95 * f - 14 * s + i * 14 * s * f, 222 - i * 12 * s)
    source = q['arms'][name]
    rel = lambda key: ((source[key][0] - source['shoulder'][0]) / actor.unit,
                       (source[key][1] - source['shoulder'][1]) / actor.unit)
    S = S0 if S is None else S
    elbow = (S[0] + rel('elbow')[0], S[1] + rel('elbow')[1])
    wrist = (S[0] + rel('wrist')[0], S[1] + rel('wrist')[1])
    u2 = (source['wrist'][0] - source['elbow'][0], source['wrist'][1] - source['elbow'][1])
    T, l = local(S, elbow)
    p.cut(actor.cloth, [T(x, y) for x, y in curve((-33, 0), (-33, -39, 0, -39), (33, -39, 33, 0),
          (38, l * .6, 34, l + 7), (29, l - 7), (-29, l - 7), (-38, l * .6, -33, 0))])
    T, l = local(elbow, wrist)
    p.cut(actor.cloth, [T(x, y) for x, y in curve((-34, 0), (-34, -39, 0, -39), (34, -39, 34, 0),
          (39, l * .6, 29, l - 23), (24, l - 16), (-24, l - 16), (-29, l * .6, -34, 0))])
    actor.hand(wrist, atan2(u2[0], u2[1]), i, 'loose')
    p.cut(L, [T(-25, l - 22), T(25, l - 22), T(23, l + 1), T(-23, l + 1)], .68)
    tr = getattr(p, 'arm_trace', None)
    if tr is not None:
        tr.append(dict(side=name, shoulder=list(p.project(*S, integer=False)),
            elbow=list(p.project(*elbow, integer=False)), wrist=list(p.project(*wrist, integer=False)),
            action='loose', local_elbow=list(elbow), local_wrist=list(wrist), source_world=source))


def draw_walk_actor(actor):
    """Shot 1: identical to the v2 draw_actor (stock torso/head/pack; movement inputs from data)."""
    p = actor.p; q = actor.motion
    actor._lean = 278 * np.tan(np.radians(q['lean']))
    actor.weight_x = actor.weight_y = 0.
    p.twist = 0.; p.roll = 0.; p.chest_turn = 0.; p.body_dx = p.body_dy = 0.
    p.lean = 0.; p.data_dx = 0.; p.data_dy = 0.
    far, near = q['order']
    draw_leg(actor, far); draw_leg(actor, near)
    p.lean = actor._lean
    p.data_dy = q['bob']
    draw_arm(actor, far)
    if not actor.back:
        actor.pack()
    actor.torso()
    p.rigid_head = True
    p.pitch = -np.radians(q['head_pitch'])
    p.head_dy = 0.; p.head_dx = 0.
    actor.head()
    p.pitch = 0.; p.head_dy = 0.; p.head_dx = 0.
    p.rigid_head = False
    draw_arm(actor, near)
    if p.bob_trace is not None: p.bob_trace.append(dict(head=list(p.project(0, 65, integer=False))))


def draw_sit_actor(actor):
    """Shot 2: pelvis drop + torso tilt drive the stock torso/pack/head templates;
    legs and arms are drawn in absolute data coordinates (no second transform on top)."""
    p = actor.p; q = actor.motion
    actor.weight_x = actor.weight_y = 0.
    p.twist = 0.; p.roll = 0.; p.chest_turn = 0.; p.body_dx = p.body_dy = 0.
    p.lean = 0.; p.data_dx = 0.; p.data_dy = 0.
    far, near = q['order']
    draw_leg(actor, far); draw_leg(actor, near)
    lean = 278 * tan(radians(q['torso']))
    p.lean = lean; p.data_dy = q['drop']
    if not actor.back:
        actor.pack()
    actor.torso()
    # rigid head: yaw through the rig's supported angle interpolation, pitch via head_drop
    p.rigid_head = True
    saved = (actor.a, actor.head_turn, actor.head_drop, actor.gaze_x)
    actor.a = q['body_angle']
    actor.head_turn = q['head_angle'] - q['body_angle']
    actor.head_drop = q['head_pitch'] / 1.45
    actor.gaze_x = 0.
    actor.head()
    actor.a, actor.head_turn, actor.head_drop, actor.gaze_x = saved
    p.pitch = 0.; p.head_dy = 0.; p.head_dx = 0.
    p.rigid_head = False
    # arms: anchor at the leaned / dropped stock shoulder, offsets from the data
    p.lean = 0.; p.data_dy = 0.
    for name in ('R', 'L'):
        i = 1 if name == 'R' else -1
        s, f = actor.s, actor.f
        S = (i * 95 * f - 14 * s + i * 14 * s * f + lean * (500 - 222) / 310.,
             222 - i * 12 * s + q['drop'])
        draw_arm(actor, name, S)
    if p.bob_trace is not None: p.bob_trace.append(dict(head=list(p.project(0, 65, integer=False))))


def draw_actor(actor):
    return draw_sit_actor(actor) if actor.motion.get('kind') == 'sit' else draw_walk_actor(actor)


# ---------------------------------------------------------------------------
# Quantitative helpers (QC): angles and drift in source/film units
# ---------------------------------------------------------------------------
def knee_deg(q, name):
    a, k, c = (np.array(q['feet'][name][j]) for j in ('hip', 'knee', 'ankle'))
    v = np.dot(a - k, c - k) / (np.linalg.norm(a - k) * np.linalg.norm(c - k))
    return degrees(np.arccos(np.clip(v, -1, 1)))


def envelope_px(key):
    """Largest 30-fps source joint step, converted to 1080p film px (25 fps resample bound = 1.2x)."""
    js, _, _, _, _, _ = walk_source(key) if SHOTS[key]['kind'] == 'walk' else (None,) * 6
    if js is None:
        js, _, _, wx, wy, scale, *_ = sit_source(key)
        step = max(np.max(np.abs(np.diff(wx, axis=0))), np.max(np.abs(np.diff(wy, axis=0))))
        return step * 1.2, scale
    scale = walk_source(key)[3]
    step = float(np.max(np.linalg.norm(np.diff(js, axis=0), axis=-1)))
    return step * scale * 1.2, scale
