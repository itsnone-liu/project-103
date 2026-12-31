"""S4 cut-paper film. Animation lives here; scene.py remains the renderer of record."""
from math import sin, cos, pi
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
import scene as st
import gait
import motion_data
OUT = ROOT / 's4'
SIZE = (1920, 1080)
FPS = 25

# A film cut has a hard time boundary. Within a shot, camera/lens/light/atmosphere stay on one rig.
SHOTS = [
    dict(id='01', name='岸边来人', frames=175, light='ul', shot='wide',
         camera=(1.18, 960, 560), radius=0, mood='clear', strength=1.0),
    dict(id='02', name='一个人的空位', frames=175, light='ul', shot='medium',
         camera=(1.60, 1074, 548), radius=(3, 26), mood='clear', strength=1.0),
    dict(id='03', name='停在黄昏', frames=175, light='ul', shot='medium',
         camera=(3.0, 796, 360), radius=9, mood='dusk', strength=(.55, 1.0)),
    dict(id='04', name='未落座', frames=175, light='ul', shot='full',
         camera=(1.32, 952, 592), radius=20, mood='mist', strength=(.68, 1.0)),
]
for i, s in enumerate(SHOTS):
    s['start'] = i * s['frames']
    s['end'] = s['start'] + s['frames']
TOTAL = sum(s['frames'] for s in SHOTS)

def clamp(t): return max(0., min(1., t))
def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)
def smooth(a, b, f):
    """Quartic-quintic pulse: zero velocity and acceleration at both ends."""
    u = span(f, a, b)
    return u * u * u * (u * (u * 6 - 15) + 10)
def span(f, a, b): return clamp((f - a) / (b - a))
def mix(a, b, t):
    t = clamp(t)
    if isinstance(a, tuple): return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t
def keys(f, rows):
    for (f0, v0), (f1, v1) in zip(rows, rows[1:]):
        if f <= f1: return mix(v0, v1, ease(span(f, f0, f1)))
    return rows[-1][1]

# brow lift, inner lift, asymmetry, eye aperture, gaze x/y, mouth half-width, curve, opening.
CALM    = (0, 0, 0, 7, 0, 0, 10, 3, 0)
ALERT   = (1, 2, 0, 8, 2, 0, 9, 2, 1)
WORRY   = (2, 5, 0, 7, -1, 1, 10, -2, 1)
WORRY_2 = (4, 6, 0, 6, -2, 2, 9, -3, 2)
HOVER   = (4, 7, 0, 8, -2, 2, 8, -1, 4)
LOOK_SEAT = (0, 6, 0, 5, -4, 4, 10, -3, 0)
STILL   = (1, 5, 0, 6, -1, 2, 10, -2, 2)
READ_DOWN = (0, 0, 0, 6, 0, 3, 9, 2, 0)
READ_UP = (4, 0, 0, 8, 3, -2, 8, 3, 0)

def spec(index): return SHOTS[index]
def shot_camera(index):
    s = SHOTS[index]
    return st.Camera(s['shot'], s['light'], SIZE, 2, camera=s['camera'])

def at(index, f, name):
    value = SHOTS[index][name]
    if not isinstance(value, tuple): return float(value)
    a, b = value
    span_frames = {'radius': (12, 94), 'strength': (0, 76 if index == 3 else 78)}[name]
    return a + (b - a) * ease(span(f, *span_frames))

def reader(position=None, mood=READ_DOWN, angle=48):
    return dict(position=position or st.READER[:2], unit=st.READER[2], angle=angle,
                pose='sit', mood=mood, props=dict(m=mood))

def acting(index, f):
    actors=_acting(index,f)
    if index>=2:
        for actor in actors.values():actor['props']['legacy_face']=True
    return actors

def _acting(index, f):
    """Character parameters at a local frame. No character or limb is edited outside the rig."""
    n = SHOTS[index]['frames'] - 1
    if index == 0:
        # v2: shot1 motion, including root, limbs, lean/head pitch and both toe channels,
        # comes from the Kimodo capture. Stock acting constants stay for the reader.
        from motion_data import pose as data_pose
        motion=data_pose(f)
        x=motion['x']
        m = keys(f, [(0, CALM), (46, ALERT), (88, WORRY), (127, LOOK_SEAT),
                      (147, WORRY), (174, STILL)])
        rp = dict(position=(x, 257), unit=.741,
                  angle=53,
                  pose='walk', mood=m,
                  props=dict(gait_phase=0., gait_amp=0., offer=0., motion=motion,
                             performance=True,
                             strap_hand=0., grip=0., lean_extra=0.,
                             reach=0., weight_x=0., weight_y=0.,
                             head_drop=0., torso_roll=0., chest_turn=0.))
        # The reader is slower to notice: head stays down until the footsteps come close.
        rm = keys(f, [(0, READ_DOWN), (100, READ_DOWN), (132, READ_UP), (174, READ_UP)])
        return {'protagonist': rp, 'reader': reader(mood=rm)}
    if index == 1:
        # Local frames = 25 * (global seconds - 7). Eyes lead the neck.
        gaze=smooth(20,30,f)
        look=smooth(20,30,f)
        release=smooth(50,66,f)
        turn=smooth(70,90,f)
        knee=smooth(100,120,f)
        carry=smooth(116,140,f)
        # The body finishes sinking at 12.6 s. Only the grip and gaze continue.
        grip=smooth(140,150,f)
        m=keys(f,[(0,STILL),(20,WORRY),(30,ALERT),(50,ALERT),(70,WORRY),
                  (90,HOVER),(120,WORRY),(150,WORRY_2)])
        rp=dict(position=(770,257),unit=.741,angle=53-23*turn,pose='stand',mood=m,
                props=dict(performance=True,gait_phase=0.,gait_amp=0.,offer=0.,reach=0.,
                    head_turn=29*look-19*release+19*turn+4*grip,
                    head_drop=19*look-12*release+4*knee+4*grip,gaze_x=4*gaze,
                    open_eye=look-release,torso_roll=32*turn-7*knee,chest_turn=35*turn+9*knee,
                    lean_extra=.65+20*knee,weight_x=-4.5+57*knee+16*carry,
                    weight_y=58*knee+10*carry,knee_bend=knee,
                    grip=grip,shoulder_pull=0.,strap_taut=grip,strap_hand=1.))
        return {'protagonist': rp, 'reader': reader()}
    if index == 2:
        m = keys(f, [(0, WORRY), (33, WORRY_2), (69, LOOK_SEAT), (101, WORRY),
                      (132, HOVER), (153, STILL), (174, WORRY_2)])
        a = keys(f, [(0, 42.), (45, 16.), (82, 11.), (116, 19.), (145, 24.), (174, 19.)])
        rp = dict(position=(773 - 5 * ease(span(f, 15, 145)),
                            257 + .8 * sin(2 * pi * f / 118)), unit=.741,
                  angle=a, pose='stand', mood=m,
                  props=dict(gait_phase=0., gait_amp=0., offer=0.,
                             lean_extra=-.45 * ease(span(f, 35, 90)) +
                                        .45 * ease(span(f, 118, 168)), reach=0.))
        return {'protagonist': rp, 'reader': reader()}
    m = keys(f, [(0, STILL), (47, WORRY), (98, WORRY_2), (127, HOVER),
                  (148, WORRY_2), (174, HOVER)])
    rm = keys(f, [(0, READ_DOWN), (30, READ_DOWN), (64, READ_UP), (125, ALERT), (174, READ_UP)])
    rp = dict(position=(782 - 10 * ease(span(f, 12, 124)), 257), unit=.741,
              angle=keys(f, [(0, 27.), (72, 46.), (122, 50.), (174, 48.)]),
              pose='stand', mood=m,
              props=dict(gait_phase=0., gait_amp=0., offer=.76 * ease(span(f, 93, 153)),
                         lean_extra=2.65 * ease(span(f, 86, 154)), reach=0.))
    return {'protagonist': rp, 'reader': reader(mood=rm)}

def cached_environment(index):
    """Four raw paper planes, drawn once at the shot camera and reused on every frame."""
    cam = shot_camera(index)
    return cam, st.paint_environment(cam)


# The four shots share one external lamp and stock. Atmosphere only changes in its own plane.
assert len({(s['light'],) for s in SHOTS}) == 1

def render_from_planes(index, f, cam, planes):
    """Five-plane develop: cached environment plus this frame's people plate."""
    params = acting(index, f)
    cam.contacts.clear()
    cam.arm_trace.clear()
    cam.feet.clear()
    cam.bob_trace.clear()
    five = dict(planes, people=st.people(cam, params))
    return st.develop(cam, five, radius=at(index, f, 'radius'), mood=SHOTS[index]['mood'],
                      strength=at(index, f, 'strength'))

def render_passes(index, f):
    cam, planes = cached_environment(index)
    return render_from_planes(index, f, cam, planes)

def global_frame(index, f): return SHOTS[index]['start'] + f
def locate(global_index):
    for i, s in enumerate(SHOTS):
        if global_index < s['end']: return i, global_index - s['start']
    raise IndexError(global_index)

def save_shot(index, directory, log=None):
    """Worker entry: four cached set planes, five-plane develop, RGB sequence."""
    import json
    from PIL import ImageChops
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    cam, planes = cached_environment(index)
    paint_calls = 1
    env_id = id(planes)
    checked = []
    for f in range(SHOTS[index]['frames']):
        passes = render_from_planes(index, f, cam, planes)
        composite = passes['composite']
        if f % 25 == 0 or f == SHOTS[index]['frames'] - 1:
            from PIL import Image
            rebuilt = Image.alpha_composite(Image.alpha_composite(passes['bg'], passes['char']), passes['fx'])
            diff = ImageChops.difference(rebuilt, composite)
            checked.append(dict(frame=global_frame(index, f), layer_error=max(v[1] for v in diff.getextrema()),
                                fx_alpha_max=passes['fx'].getchannel('A').getextrema()[1],
                                bg_alpha_min=passes['bg'].getchannel('A').getextrema()[0]))
        composite.convert('RGB').save(directory / f"{global_frame(index, f):04d}.png", compress_level=1)
    if log:
        record = dict(shot=index, id=SHOTS[index]['id'], frames=SHOTS[index]['frames'],
                      cached_environment_objects=1, paint_environment_calls=paint_calls, env_id=env_id,
                      plane_names=['far', 'lake', 'stage', 'frame', 'people'], layer_checks=checked)
        Path(log).write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding='utf8')
    return index


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--shot', type=int, required=True)
    ap.add_argument('--frames', required=True)
    ap.add_argument('--log')
    opt = ap.parse_args()
    save_shot(opt.shot, opt.frames, opt.log)
