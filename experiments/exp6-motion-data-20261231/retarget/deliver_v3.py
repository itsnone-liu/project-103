"""Experiment 6 r3 (v3) delivery boards + numeric QC for s4/final_v3.mp4.

Boards: compare_v3.png (shot1 OLD/V2/V3 triples + shot2 OLD/V3 at 0,2,4,6,6.96 s),
dense_shot1_v3.png (0.2-0.4 s sampling, follow-camera walk with rig overlay),
dense_shot2_v3.png (0.4 s sampling, stock pose/detail/full panel format).
QC: s4/qc_v3.json items (1)..(5) of the round brief.
"""
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import hashlib
import json
import math
import sys
import numpy as np
import av
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))
import film
import film_v3 as fv
import motion_data_v3 as mv
import scene as st
import planes_v3 as pv

OUT = ROOT / 's4'
F3 = OUT / 'frames_v3'
F2 = OUT / 'frames_v2'
F1 = OUT / 'frames'
FPS = 25
N1, N2 = 250, 200
Z1, Z2 = 1.18, 1.60


def decode(path, lo=0, hi=10 ** 9):
    out = {}
    with av.open(str(path)) as f:
        for i, fr in enumerate(f.decode(video=0)):
            if i > hi:
                break
            if i >= lo:
                out[i] = fr.to_image().convert('RGB')
    return out


def font(size):
    return ImageFont.load_default(size=size)


# ---------------------------------------------------------------------------
# 1) walker bboxes (alpha of the protagonist layer per frame, follow camera)
# ---------------------------------------------------------------------------
def _bbox_chunk(args):
    a, b = args
    rows = []
    cam0, planes = fv.static_env(0)
    wp = fv.wide_planes()
    for f in range(a, b):
        cam = fv.cam_at(fv.CAM[f])
        params = fv.acting1(f)
        cam.contacts.clear(); cam.arm_trace.clear(); cam.feet.clear(); cam.bob_trace.clear()
        layer = st.people(cam, params, only=['protagonist'])
        bb = layer.getbbox()          # (x0, y0, x1, y1) over the 1920x1080 plate
        fa = pv.crop(wp['far'], float(fv.CAM[f]), st.DEPTH['far']).getchannel('A').getextrema()[0]
        la = pv.crop(wp['lake'], float(fv.CAM[f]), st.DEPTH['lake']).getchannel('A').getextrema()[0]
        rows.append(dict(f=f, bbox=bb, far_alpha_min=int(fa), lake_alpha_min=int(la)))
    return rows


def walker_bboxes(workers=6):
    jobs = [(a, min(N1, a + 25)) for a in range(0, N1, 25)]
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for r in pool.map(_bbox_chunk, jobs):
            rows.extend(r)
    rows.sort(key=lambda r: r['f'])
    return rows


# ---------------------------------------------------------------------------
# 2) numeric metrics
# ---------------------------------------------------------------------------
def knee_deg(q, name):
    a, k, c = (np.array(q['feet'][name][j]) for j in ('hip', 'knee', 'ankle'))
    v = np.dot(a - k, c - k) / (np.linalg.norm(a - k) * np.linalg.norm(c - k))
    return math.degrees(math.acos(float(np.clip(v, -1, 1))))


def rig_vs_source_knee():
    """Difference between the knee angle drawn by the rig (2D screen projection) and the 3D
    hip-knee-ankle angle of the mocap at the same source time. Not a pass/fail gate; documents
    how much the 2D retarget bends the joint."""
    def ang(a, k, c):
        v = np.dot(a - k, c - k) / (np.linalg.norm(a - k) * np.linalg.norm(c - k))
        return math.degrees(math.acos(float(np.clip(v, -1, 1))))
    out = {}
    ps = mv.walk_poses('shot1'); js = mv.walk_source('shot1')[0]
    e = []
    for q in ps:
        j = mv._lerp(js, min(len(js) - 1., q['source_time'] * 30))
        for name, leg in (('L', mv.L_LEG), ('R', mv.R_LEG)):
            e.append(abs(ang(j[leg[0]], j[leg[1]], j[leg[2]]) - mv.knee_deg(q, name)))
    out['shot1'] = dict(mean_deg=round(float(np.mean(e)), 2), max_deg=round(float(np.max(e)), 2))
    ps = mv.sit_poses('shot2'); js = mv.sit_source('shot2')[0]
    e = []
    for q in ps:
        j = mv._lerp(js, min(len(js) - 1., q['source_time'] * 30))
        for name, leg in (('L', mv.L_LEG), ('R', mv.R_LEG)):
            e.append(abs(ang(j[leg[0]], j[leg[1]], j[leg[2]]) - mv.knee_deg(q, name)))
    out['shot2'] = dict(mean_deg=round(float(np.mean(e)), 2), max_deg=round(float(np.max(e)), 2),
                        note='sit projection folds lateral X into screen x at the 53 deg 3/4 body angle, so the screen angle differs slightly from the 3D joint angle')
    return out


def walk_metrics():
    ps = mv.walk_poses('shot1'); js, contact, root, scale, floor, baseline = mv.walk_source('shot1')
    scale_film = scale * Z1
    def ivs(name, mode='stance'):
        out = []; s = None
        for n, q in enumerate(ps):
            on = (q['feet'][name]['stage'] != 'swing') if mode == 'stance' else q['feet'][name]['toeon']
            if on and s is None: s = n
            if not on and s is not None: out.append((s, n - 1)); s = None
        if s is not None: out.append((s, len(ps) - 1))
        return out
    stance = []
    for name in ('L', 'R'):
        for a, b in ivs(name):
            tr = [q['feet'][name] for q in ps[a:b + 1]]
            o = tr[0]['ball']
            dr = max(math.dist(s['ball'], o) for s in tr) * 1000 / scale
            z = (max(s['ball'][0] for s in tr) - min(s['ball'][0] for s in tr)) * 1000 / scale
            y = (max(s['ball'][1] for s in tr) - min(s['ball'][1] for s in tr)) * 1000 / scale
            stance.append(dict(side=name, start=a, end=b, frames=b - a + 1, ball_drift_mm=round(dr, 2),
                               drift_xy_mm=round(math.hypot(z, y), 2),
                               knee_min_deg=round(min(knee_deg(q, name) for q in ps[a:b + 1]), 2),
                               knee_max_deg=round(max(knee_deg(q, name) for q in ps[a:b + 1]), 2)))
    allk = [(knee_deg(q, k), n, k) for n, q in enumerate(ps) for k in ('L', 'R')]
    stance_k = [knee_deg(q, k) for n, q in enumerate(ps) for k in ('L', 'R') if q['feet'][k]['stage'] != 'swing']
    env = float(np.max(np.linalg.norm(np.diff(js, axis=0), axis=-1))) * scale * 1.2 * Z1
    steps = []
    for n in range(1, len(ps)):
        for k in ('L', 'R'):
            for j in ('hip', 'knee', 'ankle', 'ball', 'toe'):
                a = ps[n]['feet'][k][j]; b = ps[n - 1]['feet'][k][j]
                steps.append((math.dist(a, b) * Z1, n, k, j))
    mx = max(steps)
    return dict(
        source=dict(file='exp6-kimodo/walkstop_seed404.npz', frames=len(js), fps=30, seconds=len(js) / 30,
                    forward_m=round(float(root[-1, 2] - root[0, 2]), 4),
                    speed_mps=round(float((root[-1, 2] - root[0, 2]) / (len(js) / 30)), 4),
                    per_second_speed_mps=[round(float(np.linalg.norm(root[min(len(js) - 1, s * 30 + 30)] - root[s * 30])), 3) for s in range(9)] + [round(float(np.linalg.norm(root[-1] - root[270])), 3)]),
        retarget=dict(screen_x='+Z', screen_y='Y-up', depth='X ordering only', scale_px_per_m=round(scale, 5),
                      target_start_x=mv.SHOTS['shot1']['start'], end_x=round(ps[-1]['x'], 2),
                      world_travel_px=round(ps[-1]['x'] - ps[0]['x'], 2),
                      time_mapping='t=n/25 s; linear interpolation at source sample index t*30'),
        stance_contacts=stance,
        stance_ball_drift_mm_range=[min(s['ball_drift_mm'] for s in stance), max(s['ball_drift_mm'] for s in stance)],
        stance_drift_xy_mm_range=[min(s['drift_xy_mm'] for s in stance), max(s['drift_xy_mm'] for s in stance)],
        knee_angle_deg=dict(min=round(min(allk)[0], 2), max=round(max(allk)[0], 2),
                            stance_min=round(min(stance_k), 2), stance_max=round(max(stance_k), 2),
                            stance_range_spread=round(max(stance_k) - min(stance_k), 2)),
        hip_vertical_range=dict(world_px=round(max(q['hips_y'] for q in ps) - min(q['hips_y'] for q in ps), 3),
                                film_px=round((max(q['hips_y'] for q in ps) - min(q['hips_y'] for q in ps)) * Z1, 3),
                                source_mm=round(float(np.ptp(root[:, 1])) * 1000, 2)),
        lean_deg=dict(min=round(min(q['lean'] for q in ps), 3), max=round(max(q['lean'] for q in ps), 3)),
        head_pitch_deg=dict(min=round(min(q['head_pitch'] for q in ps), 3), max=round(max(q['head_pitch'] for q in ps), 3)),
        max_joint_step=dict(film_px=round(mx[0], 3), frame=mx[1], foot=mx[2], point=mx[3]),
        source_envelope_film_px=round(env, 3), below_envelope=bool(mx[0] <= env + 1e-6),
        coverage=dict(stage_counts={name: {k: sum(q['feet'][name]['stage'] == k for q in ps) for k in ('flat', 'push', 'swing')} for name in ('L', 'R')},
                      planted_samples=[sum(1 for q in ps if q['feet'][k]['toeon']) for k in ('L', 'R')],
                      last_frame={name: dict(stage=ps[-1]['feet'][name]['stage'], pitch_deg=round(ps[-1]['feet'][name]['pitch'], 2),
                                             toeon=ps[-1]['feet'][name]['toeon'], heelon=ps[-1]['feet'][name]['heelon']) for name in ('L', 'R')}))


def sit_metrics():
    ps = mv.sit_poses('shot2')
    js, contact, root, wx, wy, scale, floor, baseline, yaw, pitch, torso, y0, hgain = mv.sit_source('shot2')
    # source envelope: max per-sample joint screen displacement under the same projection
    dx = np.diff(wx, axis=0); dy = np.diff(wy, axis=0)
    src_step = float(np.max(np.hypot(dx, dy)))
    env = src_step * 1.2 * Z2
    def ivs(name):
        out = []; s = None
        for n, q in enumerate(ps):
            on = q['feet'][name]['stage'] != 'swing'
            if on and s is None: s = n
            if not on and s is not None: out.append((s, n - 1)); s = None
        if s is not None: out.append((s, len(ps) - 1))
        return out
    stance = []
    for name in ('L', 'R'):
        for a, b in ivs(name):
            tr = [q['feet'][name] for q in ps[a:b + 1]]
            o = tr[0]['ball']
            dr = max(math.dist(s['ball'], o) for s in tr) * 1000 / scale
            z = (max(s['ball'][0] for s in tr) - min(s['ball'][0] for s in tr)) * 1000 / scale
            y = (max(s['ball'][1] for s in tr) - min(s['ball'][1] for s in tr)) * 1000 / scale
            stance.append(dict(side=name, start=a, end=b, frames=b - a + 1, ball_drift_mm=round(dr, 2), drift_xy_mm=round(math.hypot(z, y), 2),
                               knee_min_deg=round(min(knee_deg(q, name) for q in ps[a:b + 1]), 2),
                               knee_max_deg=round(max(knee_deg(q, name) for q in ps[a:b + 1]), 2)))
    allk = [knee_deg(q, k) for q in ps for k in ('L', 'R')]
    steps = []
    for n in range(1, len(ps)):
        for k in ('L', 'R'):
            for j in ('hip', 'knee', 'ankle', 'ball', 'toe'):
                steps.append((math.dist(ps[n]['feet'][k][j], ps[n - 1]['feet'][k][j]) * Z2, n, k, j))
    mx = max(steps)
    # also all-joint (incl. torso/arms/head) max step in film px
    keys = [('arm', 'L', 'shoulder'), ('arm', 'L', 'elbow'), ('arm', 'L', 'wrist'), ('arm', 'R', 'shoulder'), ('arm', 'R', 'elbow'), ('arm', 'R', 'wrist')]
    arm_steps = [(math.dist(ps[n]['arms'][k][j], ps[n - 1]['arms'][k][j]) * Z2, n, k, j) for n in range(1, len(ps)) for _, k, j in keys]
    amx = max(arm_steps)
    hip_range_world = max(q['hips_y'] for q in ps) - min(q['hips_y'] for q in ps)
    end = ps[-1]
    hip_drop_m = (end['hips_y'] - ps[0]['hips_y']) / scale
    # sole vs ground at the end frame
    soles = {}
    for k in ('L', 'R'):
        f = end['feet'][k]
        soles[k] = dict(ankle_y=round(f['ankle'][1], 2), toe_y=round(f['toe'][1], 2),
                        pitch_deg=round(f['pitch'], 2), stage=f['stage'], toeon=f['toeon'], heelon=f['heelon'])
    return dict(
        source=dict(file='exp6-kimodo/shot2_sit_seed505.npz', frames=len(js), fps=30, seconds=len(js) / 30,
                    hip_drop_m=round(float(root[0, 1] - root[-1, 1]), 4), forward_m=round(float(root[0, 2] - root[-1, 2]), 4)),
        time_mapping=dict(stand_src_s=[0.0, mv.SIT_STAND_SRC], stand_film_s=[0.0, mv.SIT_STAND_FILM],
                          sink_src_s=[mv.SIT_STAND_SRC, mv.SIT_SINK_SRC_END], sink_rate=mv.SIT_SINK_RATE,
                          sink_film_s=[mv.SIT_STAND_FILM, mv.SIT_STAND_FILM + mv.SIT_SINK_FILM],
                          hold_film_s=[mv.SIT_STAND_FILM + mv.SIT_SINK_FILM, (N2 - 1) / 25],
                          hold_source_s=[mv.SIT_SINK_SRC_END, ps[-1]['source_time']],
                          source_end_clamped_at_s=round((len(js) - 1) / 30, 3)),
        retarget=dict(scale_px_per_m=round(scale, 5), ground_y=round(mv.GROUND, 3), body_angle_deg=mv.BODY_ANGLE,
                      head_yaw_source_deg=[round(float(yaw.min()), 2), round(float(yaw.max()), 2)],
                      head_pitch_source_deg=[round(float(pitch.min()), 2), round(float(pitch.max()), 2)],
                      head_turn_rig_range_deg=[round(min(q['head_angle'] for q in ps), 2), round(max(q['head_angle'] for q in ps), 2)],
                      head_pitch_rig_range_deg=[round(min(q['head_pitch'] for q in ps), 2), round(max(q['head_pitch'] for q in ps), 2)],
                      head_smoothing='moving average 3 source samples (0.1 s) before resampling',
                      torso_tilt_rig_range_deg=[round(min(q['torso'] for q in ps), 2), round(max(q['torso'] for q in ps), 2)],
                      max_frame_step=dict(head_angle_deg=round(max(abs(ps[n]['head_angle'] - ps[n - 1]['head_angle']) for n in range(1, len(ps))), 3),
                                          head_pitch_deg=round(max(abs(ps[n]['head_pitch'] - ps[n - 1]['head_pitch']) for n in range(1, len(ps))), 3),
                                          torso_deg=round(max(abs(ps[n]['torso'] - ps[n - 1]['torso']) for n in range(1, len(ps))), 3),
                                          hip_drop_film_px=round(max(abs(ps[n]['hips_y'] - ps[n - 1]['hips_y']) for n in range(1, len(ps))) * Z2, 3))),
        stance_contacts=stance,
        stance_ball_drift_mm_range=[min(s['ball_drift_mm'] for s in stance), max(s['ball_drift_mm'] for s in stance)],
        stance_drift_xy_mm_range=[min(s['drift_xy_mm'] for s in stance), max(s['drift_xy_mm'] for s in stance)],
        knee_angle_deg=dict(min=round(min(allk), 2), max=round(max(allk), 2), end_frame={k: round(knee_deg(end, k), 2) for k in ('L', 'R')}),
        hip_vertical_range=dict(world_px=round(hip_range_world, 3), film_px=round(hip_range_world * Z2, 3),
                                source_mm=round(float(np.ptp(root[:, 1])) * 1000, 2)),
        max_joint_step=dict(feet_film_px=round(mx[0], 3), frame=mx[1], foot=mx[2], point=mx[3],
                            arms_film_px=round(amx[0], 3), arm_frame=amx[1]),
        source_envelope_film_px=round(env, 3), below_envelope=bool(max(mx[0], amx[0]) <= env + 1e-6),
        end_frame=dict(hip_world_y=round(end['hips_y'], 2), hip_drop_m=round(hip_drop_m, 4),
                       hip_drop_film_px=round((end['hips_y'] - ps[0]['hips_y']) * Z2, 1),
                       knee_angle_deg={k: round(knee_deg(end, k), 2) for k in ('L', 'R')},
                       feet=soles, torso_tilt_deg=round(end['torso'], 2),
                       head_turn_deg=round(end['head_angle'], 2), head_pitch_deg=round(end['head_pitch'], 2),
                       arms_forward_x={k: round(end['arms'][k]['wrist'][0] - end['hips_x'], 1) for k in ('L', 'R')}))


# ---------------------------------------------------------------------------
# 3) video-level checks
# ---------------------------------------------------------------------------
def video_check():
    src = OUT / 'final.mp4'; dst = OUT / 'final_v3.mp4'
    chk = {}
    def pix(path, lo, hi):
        d = {}
        with av.open(str(path)) as f:
            for i, fr in enumerate(f.decode(video=0)):
                if i > hi: break
                if i >= lo: d[i] = hashlib.sha256(fr.to_ndarray(format='rgb24').tobytes()).hexdigest()
        return d
    a = pix(src, 350, 699); b = pix(dst, 450, 799)
    chk['tail_decoded_pixels_identical'] = all(b[k + 100] == v for k, v in a.items())
    chk['tail_frames_compared'] = len(b)
    def pk(path):
        with av.open(str(path)) as f:
            return [hashlib.sha256(bytes(p)).hexdigest() for p in f.demux(video=0) if p.pts is not None and p.size]
    o = pk(src); n = pk(dst)
    chk['total_access_units'] = len(n)
    chk['tail_access_units_identical'] = o[350:] == n[450:]
    chk['tail_access_unit_count'] = len(n[450:])
    chk['tail_frame_sha'] = [dict(old_frame=350 + i, new_frame=450 + i, access_unit_sha16=o[350 + i][:16], new_access_unit_sha16=n[450 + i][:16],
                                  match=o[350 + i] == n[450 + i]) for i in range(len(n) - 450)]
    chk['tail_frame_sha_all_match'] = all(r['match'] for r in chk['tail_frame_sha'])
    chk['new_access_units_changed_vs_old'] = o[0:350] != n[0:450]
    with av.open(str(dst)) as f:
        v = f.streams.video[0]
        prev = None; scene = []; frames = 0
        for i, fr in enumerate(f.decode(video=0)):
            frames = i + 1
            arr = fr.reformat(width=320, height=180, format='rgb24').to_ndarray().astype(float)
            if prev is not None: scene.append((i - 1, round(float(abs(arr - prev).mean()), 4)))
            prev = arr
        chk['container'] = dict(frames=frames, duration_s=round(f.duration / 1e6, 3), audio_streams=len(f.streams.audio),
                                codec=v.codec_context.name, width=v.width, height=v.height, pix_fmt=v.codec_context.pix_fmt,
                                fps=float(v.average_rate), size_bytes=dst.stat().st_size, bit_rate_bps=f.bit_rate)
    chk['cuts'] = [dict(expected=c, strongest=max([s for s in scene if c - 3 <= s[0] <= c + 2], key=lambda s: s[1]),
                        detected=max([s for s in scene if c - 3 <= s[0] <= c + 2], key=lambda s: s[1])[0] == c - 1)
                   for c in (250, 450, 625)]
    def psnr(x, y):
        mse = ((x.astype('f') - y.astype('f')) ** 2).mean()
        return round(10 * math.log10(255 * 255 / mse), 2) if mse else 99.
    picks = (0, 60, 125, 200, 249, 250, 300, 375, 449)
    res = {}
    with av.open(str(dst)) as f:
        for i, fr in enumerate(f.decode(video=0)):
            if i in picks:
                with Image.open(F3 / f'{i:04d}.png') as im:
                    res[str(i)] = psnr(fr.to_ndarray(format='rgb24'), np.asarray(im.convert('RGB')))
    chk['psnr_vs_png_db'] = res
    chk['passed'] = bool(chk['tail_decoded_pixels_identical'] and chk['tail_access_units_identical']
                         and all(c['detected'] for c in chk['cuts']) and frames == 800
                         and chk['container']['audio_streams'] == 0 and chk['container']['width'] == 1920
                         and chk['container']['height'] == 1080 and chk['container']['fps'] == 25.0)
    return chk


def _edge_stats():
    rows = []; fails = []
    for i in range(450):
        im = np.asarray(Image.open(F3 / f'{i:04d}.png').convert('RGB'), float)
        strips = [im[:, :4], im[:, -4:], im[:4], im[-4:]]
        m = min(float(s.mean()) for s in strips); lo = int(min(s.min() for s in strips))
        rows.append((m, lo))
        if m < 40 or lo < 8:
            fails.append(i)
    return dict(n=len(rows), border_mean_min=round(min(r[0] for r in rows), 2), border_lum_min=int(min(r[1] for r in rows)), fails=fails)


def _render_checks():
    """End-frame checks measured on the rendered alpha layer (not eyeballed).
    Shot 2 final: hips & knees inside the frame, both soles on the same ground line as the seated
    reader (no float / no penetration; the medium camera bottom edge sits below the knees, as in
    the stock shot 2). Shot 1 final: walker stopped (both contacts on), fully in frame, and the
    bench seat between walker and reader clear."""
    cam2, _ = fv.static_env(1)
    cam2.contacts.clear(); cam2.arm_trace.clear(); cam2.feet.clear(); cam2.bob_trace.clear()
    lay2 = st.people(cam2, fv.acting2(199), only=['protagonist'])
    bb2 = lay2.getbbox()
    q = mv.sit_pose(199)
    def proj(p):
        xy = cam2.xy(p[0], p[1]); return (xy[0] / 2, xy[1] / 2)
    pts = {f'{k}_{j}': [round(v, 1) for v in proj(q['feet'][k][j])] for k in ('L', 'R') for j in ('hip', 'knee', 'ankle', 'toe')}
    gy = round(cam2.xy(q['x'], mv.GROUND)[1] / 2, 1)
    # seal sole against the ground line: lowest drawn sole point of each foot (ankle + rotated sole,
    # same construction as draw_leg: rotate((-31,-18+48)) / rotate((d,-18+48)))
    import math as _m
    from gait import rotate
    soles = {}
    for k in ('L', 'R'):
        f = q['feet'][k]; d = 60 / .741
        lo = max(rotate((u, -18 + 48), f['pitch'])[1] for u in (-31, d))
        sole_y = proj((f['ankle'][0], f['ankle'][1] + lo))[1]
        soles[k] = round(sole_y - gy, 2)          # + = sole bottom below the design ground line (film px)
    rdr = st.people(cam2, fv.acting2(199), only=['reader']).getbbox()
    out2 = dict(protagonist_bbox_px=bb2, hips_knees_in_frame=bool(all(0 <= pts[f'{k}_{j}'][1] <= 1079 for k in ('L', 'R') for j in ('hip', 'knee'))),
                screen_points_px=pts, ground_screen_y=gy, frame_bottom_px=1079,
                ground_below_frame_px=round(gy - 1079, 1),
                sole_bottom_minus_ground_line_film_px=soles,
                grounded_no_float=bool(all(-1.0 <= v <= 12.0 for v in soles.values())),
                stock_ground_line_screen_y=round(cam2.xy(770, mv.GROUND)[1] / 2, 1),
                stock_shot2_note='stock medium camera (1.60,1074,548) and station (770,257): the design ground line is 151 px below the frame bottom, exactly as for the stock standing figure; hips/knees are in frame, feet are cut by the frame edge as in OLD shot 2. Sole panels overlap the ground line by the stock amount (same draw_leg as v2).')
    cam0, _ = fv.static_env(0); camf = fv.cam_at(fv.CAM[249])
    camf.contacts.clear(); camf.arm_trace.clear(); camf.feet.clear(); camf.bob_trace.clear()
    lay1 = st.people(camf, fv.acting1(249), only=['protagonist'])
    bb1 = lay1.getbbox()
    w1 = mv.walk_pose(249)
    reg = st.people(cam0, fv.acting1(249), only=['reader']).getbbox()
    out1 = dict(walker_bbox_px=bb1, walker_fully_in_frame=bool(bb1[0] >= 0 and bb1[2] <= 1919 and bb1[1] >= 0 and bb1[3] <= 1079),
                both_feet_stage={k: w1['feet'][k]['stage'] for k in ('L', 'R')},
                walker_bbox_right_edge_px=bb1[2], reader_bbox_px=reg,
                clear_seat_span_px=[bb1[2], reg[0]], clear_seat_width_px=reg[0] - bb1[2],
                walker_travel_last_10_frames_world_px=round(float(w1['x'] - mv.walk_pose(239)['x']), 3),
                walker_speed_last_1s_mps=round(float(mv.walk_pose(249)['x'] - mv.walk_pose(224)['x']) / 365.78, 4))
    return dict(shot1_final=out1, shot2_final=out2)


def frame_sha(dirpath, n):
    return hashlib.sha256((dirpath / f'{n:04d}.png').read_bytes()).hexdigest()


# ---------------------------------------------------------------------------
# 4) boards
# ---------------------------------------------------------------------------
def compare_board():
    old = decode(OUT / 'final.mp4'); v2 = decode(OUT / 'final_v2.mp4'); v3 = decode(OUT / 'final_v3.mp4')
    ts = [(0, '0.00'), (50, '2.00'), (100, '4.00'), (150, '6.00'), (174, '6.96')]
    pad, gap, label, cw, ch = 14, 10, 32, 592, 333
    top = 92
    rows1 = len(ts); rows2 = len(ts)
    w = pad * 2 + cw * 3 + gap * 2
    h = top + rows1 * (ch + label + gap) + 46 + rows2 * (ch + label + gap) + pad
    ink, paper = '#14272D', '#FFF1D3'
    board = Image.new('RGB', (w, h), ink); d = ImageDraw.Draw(board)
    d.text((pad, 12), 'EXPERIMENT 6 r3 (v3)  |  SHOT 01: OLD / V2 (fixed cam, seed101) / V3 (follow cam, walkstop seed404)   -   SHOT 02: OLD / V3 (sit seed505, retimed)',
           font=font(20), fill=paper)
    d.text((pad, 44), '1920x1080 25 fps   same timestamps   shot1 0-6.96 s of 10.0 s   shot2 0-6.96 s of 8.0 s   shots 03-04 untouched (bitstream copy, frames 450-799 = old 350-699)',
           font=font(15), fill='#BFDDE2')
    y = top
    for (n, t) in ts:
        for col, (tag, img, color) in enumerate((('OLD', old[n], '#F0C36C'), ('V2', v2[n], '#C9B4F0'), ('V3', v3[n], '#60DDD5'))):
            x = pad + col * (cw + gap)
            d.rectangle((x, y, x + cw - 1, y + label - 1), fill='#223D45')
            d.text((x + 8, y + 5), f'{tag}   SHOT 01   {t} s   F{n:03d}', font=font(18), fill=color)
            board.paste(img.resize((cw, ch), Image.Resampling.LANCZOS), (x, y + label))
        y += ch + label + gap
    y += 26
    for (n, t) in ts:
        for col, (tag, img, color) in enumerate((('OLD', old[175 + n], '#F0C36C'), ('V3', v3[250 + n], '#60DDD5'))):
            x = pad + col * (cw + gap)
            d.rectangle((x, y, x + cw - 1, y + label - 1), fill='#223D45')
            d.text((x + 8, y + 5), f'{tag}   SHOT 02   {t} s   F{175 + n:03d} / F{250 + n:03d}', font=font(18), fill=color)
            board.paste(img.resize((cw, ch), Image.Resampling.LANCZOS), (x, y + label))
        y += ch + label + gap
    board.save(OUT / 'compare_v3.png')
    return ts


def _project(x_world, y_world, cam_x, box, zoom=Z1):
    u = 960 + zoom * (x_world - cam_x); v = 540 + zoom * (y_world - 560)
    return round((u - box[0]) * 576 / (box[2] - box[0])), round((v - box[1]) * (576 / (box[2] - box[0])))


def dense_shot1():
    frames = decode(OUT / 'final_v3.mp4', 0, 249)
    picks = list(range(0, 250, 10)) + [249]
    cols, cw = 6, 576
    body_h, det_h, head, foot = 324, 310, 40, 96
    pad, gap = 20, 20
    rows = math.ceil(len(picks) / cols)
    board_w = pad + cols * (cw + gap)
    board_h = 112 + rows * (head + body_h + det_h + foot + gap)
    ink, paper = '#14272D', '#FFF1D3'
    board = Image.new('RGB', (board_w, board_h), ink); draw = ImageDraw.Draw(board)
    title, big, label, small = [font(s) for s in (34, 26, 21, 18)]
    draw.text((pad, 14), '01   /   FOLLOW CAMERA v3   /   KIMODO walkstop_seed404     +     CAMERA FOLLOW     /     25 FPS', font=title, fill=paper)
    draw.text((pad, 62), 'MP4   /   FULL FRAME  +  SAME-FRAME FEET DETAIL (camera-relative)   |   RING = toe now,  CROSS = planted toe ref,  DASHED = ground   |   dX = offset from ref in 1080p px,  +pitch = heel up', font=label, fill='#DBEAED')
    ps = mv.walk_poses('shot1')
    refs = {name: ps[47 if name == 'L' else 30]['feet'][name]['toe'] for name in ('L', 'R')}
    sides = ((-1, 'L', '#FFBC74'), (1, 'R', '#66ECED'))
    for j, n in enumerate(picks):
        x, y = pad + (j % cols) * (cw + gap), 112 + (j // cols) * (head + body_h + det_h + foot + gap)
        q = ps[n]; camx = float(fv.CAM[n]); fr = frames[n]
        cx = 960 + Z1 * (q['x'] - camx)
        bx0 = max(0, min(1920 - cw, round(cx - 288)))
        db = (bx0, 756, bx0 + cw, 1080)
        draw.rectangle((x, y, x + cw - 1, y + head + body_h + det_h + foot - 1), fill='#253F45')
        draw.text((x + 12, y + 5), f'F {n:03d}    /    {n / FPS:.2f} s', font=big, fill=paper)
        draw.text((x + cw - 12, y + 20), f'{n / FPS:.1f} s', font=small, fill='#FFDB8F', anchor='rm')
        board.paste(fr.resize((cw, body_h), Image.Resampling.LANCZOS), (x, y + head))
        det = fr.resize((cw, det_h), Image.Resampling.LANCZOS, box=db)
        guide = ImageDraw.Draw(det)
        sx = cw / (db[2] - db[0]); sy = det_h / (db[3] - db[1])
        for side, name, color in sides:
            f = q['feet'][name]; ref = refs[name]
            gy = round((540 + Z1 * (mv.GROUND - 560) - db[1]) * sy)
            for u in range(0, cw, 16): guide.line((u, gy, u + 7, gy), fill=color, width=2)
            rx = round((960 + Z1 * (ref[0] - camx) - db[0]) * sx)
            ry = round((540 + Z1 * (ref[1] - 560) - db[1]) * sy)
            for v in range(ry - 90, ry + 90, 10):
                guide.line((rx, v, rx, v + 4), fill=color, width=2)
            for stroke, width in ((ink, 5), (color, 2)):
                guide.line((rx - 6, ry, rx + 6, ry), fill=stroke, width=width); guide.line((rx, ry - 6, rx, ry + 6), fill=stroke, width=width)
            tx = round((960 + Z1 * (f['toe'][0] - camx) - db[0]) * sx)
            ty = round((540 + Z1 * (f['toe'][1] - 560) - db[1]) * sy)
            radius = 11 if name == 'R' else 15
            for r, width, stroke in ((radius + 1, 5, ink), (radius, 3, color)):
                guide.ellipse((tx - r, ty - r, tx + r, ty + r), outline=stroke, width=width)
            guide.text((tx + side * 23, ty - 20), name[0], anchor='mm', fill=color, stroke_fill=ink, stroke_width=2, font=label)
            dx = (f['toe'][0] - ref[0]) * Z1
            tx0 = x + 12 + (0 if name == 'L' else 288)
            draw.text((tx0, y + head + body_h + det_h + 8), name, fill=color, font=label)
            draw.text((tx0 + 132, y + head + body_h + det_h + 8), f['stage'].upper(), fill=paper, font=label)
            draw.text((tx0, y + head + body_h + det_h + 40), f"Pitch {f['pitch']:+.1f} deg", fill='#E5F1EA', font=small)
            draw.text((tx0, y + head + body_h + det_h + 66), f'dX {dx:+.1f} px   /   ref F{47 if name == "L" else 30}', fill='#E5F1EA', font=small)
        board.paste(det, (x, y + head + body_h))
    board.save(OUT / 'dense_shot1_v3.png')
    return picks


def dense_shot2():
    frames = decode(OUT / 'final_v3.mp4', 250, 449)
    picks = list(range(0, 200, 10)) + [199]
    cols, w, h = 6, 616, 540
    panels = [((200, 0, 776, 1080), (288, 540), (0, 0)), ((264, 32, 744, 560), (320, 352), (296, 0)), (None, (320, 180), (296, 360))]
    gap, top, label = 24, 80, 44
    rows = math.ceil(len(picks) / cols)
    board = Image.new('RGB', (gap + cols * (w + gap), top + rows * (h + label + gap)), '#14272D')
    draw = ImageDraw.Draw(board)
    big, small = font(29), font(21)
    draw.text((gap, 21), '02   /   SIT   /   KIMODO shot2_sit_seed505 (stand stretch 2.5 s, sink 0.8x, hold)   0.4 s  /  POSE + DETAIL + FULL FRAME', fill='#FFF1D3', font=big)
    for j, n in enumerate(picks):
        x = gap + (j % cols) * (w + gap); y = top + (j // cols) * (h + label + gap)
        draw.rectangle((x, y, x + w - 1, y + label - 1), fill='#253F45'); draw.rectangle((x, y, x + 5, y + label - 1), fill='#F4B84A')
        draw.text((x + 17, y + 5), f'{n / FPS:.1f} s', font=big, fill='#FFDB8F')
        draw.text((x + w - 14, y + 22), f'F {n:03d}', anchor='rm', font=small, fill='#E5F1EA')
        fr = frames[250 + n]
        for box, size, (dx, dy) in panels:
            panel = fr.resize(size, Image.Resampling.LANCZOS, box=box)
            board.paste(panel, (x + dx, y + label + dy))
    board.save(OUT / 'dense_shot2_v3.png')
    return picks


def main(workers=6):
    ts = compare_board(); print('compare ok', flush=True)
    p1 = dense_shot1(); print('dense1', len(p1), flush=True)
    p2 = dense_shot2(); print('dense2', len(p2), flush=True)
    bb = walker_bboxes(workers)
    xs0 = [r['bbox'][0] for r in bb]; xs1 = [r['bbox'][2] for r in bb]
    ys0 = [r['bbox'][1] for r in bb]; ys1 = [r['bbox'][3] for r in bb]
    centers = [(r['bbox'][0] + r['bbox'][2]) / 2 / 1920 for r in bb]
    edges = _edge_stats()
    q = dict(
        shot1=dict(
            frames=N1,
            walker_bbox_px=dict(x_min=min(xs0), x_max=max(xs1), y_min=min(ys0), y_max=max(ys1),
                                per_frame_x_min_min=int(min(xs0)), per_frame_x_max_max=int(max(xs1)),
                                all_frames_fully_in_frame=bool(min(xs0) >= 0 and max(xs1) <= 1919 and min(ys0) >= 0 and max(ys1) <= 1079),
                                frames_touching_left_edge=[r['f'] for r in bb if r['bbox'][0] < 2],
                                frames_touching_right_edge=[r['f'] for r in bb if r['bbox'][2] > 1917]),
            walker_center_frac=dict(first=round(centers[0], 4), at_follow_start=round(centers[fv.CAM_START], 4),
                                    min_after_follow_start=round(min(centers[fv.CAM_START:]), 4), max_after_follow_start=round(max(centers[fv.CAM_START:]), 4),
                                    final=round(centers[-1], 4),
                                    within_40_55pct_after_follow_start=bool(min(centers[fv.CAM_START:]) >= 0.40 and max(centers[fv.CAM_START:]) <= 0.55)),
            camera=dict(follow_start_frame=fv.CAM_START, cam_x_first=round(float(fv.CAM[0]), 2), cam_x_final=round(float(fv.CAM[-1]), 2),
                        total_pan_world_px=round(float(fv.CAM[-1] - fv.CAM[0]), 2), total_pan_film_px=round(float(fv.CAM[-1] - fv.CAM[0]) * Z1, 2),
                        max_frame_step_film_px=round(float(np.abs(np.diff(fv.CAM)).max()) * Z1, 2), monotonic=bool((np.diff(fv.CAM) >= -1e-9).all()),
                        lookahead_frames=fv.CAM_LOOK, lookahead_offset_world_px=fv.CAM_OFFSET, tau_s=fv.CAM_TAU, ease_frames=fv.CAM_EASE,
                        parallax_depth=dict(st.DEPTH), plane_coverage_world_px=pv.coverage()),
            frame_edges=dict(far_crop_alpha_min_over_250=min(r['far_alpha_min'] for r in bb),
                             far_crop_opaque_all_frames=bool(min(r['far_alpha_min'] for r in bb) == 255),
                             lake_plane='transparent above the waterline by design; far plane (opaque, 255) fills behind it',
                             rendered_png_border_4px_mean_min=edges['border_mean_min'], rendered_png_border_4px_lum_min=edges['border_lum_min'],
                             rendered_frames_scanned=edges['n'], blank_or_black_border_frames=edges['fails'],
                             check='far & lake crop alpha per frame (opaque planes cover 1920x1080); rendered PNG 4-px border (left/right/top/bottom) mean brightness & min luminance'),
            last_frame_png_sha256=frame_sha(F3, 249)),
        metrics_walk=walk_metrics(),
        metrics_sit=sit_metrics(),
        rig_vs_source_knee=rig_vs_source_knee(),
        video=video_check(),
    )
    q['shot2'] = dict(frames=N2, first_global_frame=N1, last_global_frame=N1 + N2 - 1,
                      last_frame_png_sha256=frame_sha(F3, N1 + N2 - 1))
    q['tail'] = dict(source='s4/final.mp4 frames 350-699 -> final_v3.mp4 frames 450-799',
                     old_frame_sha_sample={str(n): frame_sha(F1, n) for n in (350, 450, 525, 625, 699)},
                     stream_copy='ffmpeg concat demuxer, -auto_convert 0, no filter, no re-encode')
    (OUT / 'qc_v3.json').write_text(json.dumps(q, ensure_ascii=False, indent=2), encoding='utf8')
    print(json.dumps({k: q['shot1'][k] for k in ('walker_center_frac', 'camera')}, ensure_ascii=False), flush=True)
    print('walk', q['metrics_walk']['stance_ball_drift_mm_range'], q['metrics_walk']['max_joint_step'], q['metrics_walk']['source_envelope_film_px'], q['metrics_walk']['below_envelope'], flush=True)
    print('sit', q['metrics_sit']['stance_ball_drift_mm_range'], q['metrics_sit']['max_joint_step'], q['metrics_sit']['source_envelope_film_px'], q['metrics_sit']['below_envelope'], flush=True)
    print('video', q['video']['passed'], q['video']['tail_access_units_identical'], q['video']['tail_decoded_pixels_identical'], q['video']['container'], flush=True)
    return q


if __name__ == '__main__':
    main()
