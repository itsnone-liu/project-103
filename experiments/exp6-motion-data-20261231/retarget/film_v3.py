"""Experiment 6 r3 (v3) film pipeline: shot 1 follow camera + shot 2 sit retarget.

Shot 1 (250 frames): far/lake planes pan with the camera by scene.DEPTH, stage/frame stay
fixed, the reader stays on the static set, the walker is projected through the follow
camera. Shot 2 (200 frames): same medium camera rig as the stock shot 2, protagonist and
reader as before, protagonist drawn by the sit retarget of motion_data_v3.

Everything else (lamp, palette, grain, tint, defocus, develop) uses scene.py as is.
"""
from pathlib import Path
from math import exp
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path: sys.path.insert(0, str(ROOT))
import scene as st
import film
import motion_data_v3 as mv
import planes_v3 as pv

SIZE = (1920, 1080)
FPS = 25
OUT = ROOT / 's4'
WALK = mv.walk_poses('shot1')
CAM_OFFSET = 48.8      # world px: steady-state camera leads the walker by this much
CAM_LOOK = 2           # frames of lookahead
CAM_TAU = 0.30         # s, exponential follow time constant
CAM_EASE = 14          # frames for the camera to take over from the stock position


def _frac(x, cam):
    return (960 + 1.18 * (x - cam)) / 1920.


def _smooth(f, a, b):
    u = max(0., min(1., (f - a) / (b - a)))
    return u * u * (3 - 2 * u)


def camera_path():
    """Follow camera x(f): the stock camera holds while the walker is still left of 40% of the
    frame; once the walker's 2-frame lookahead target passes the stock centre, an exponential
    follow (tau = CAM_TAU) takes over with a CAM_EASE-frame smoothstep blend. The camera never
    moves backwards: the blend is applied to the rightward travel only."""
    x = np.array([q['x'] for q in WALK]); n = len(x)
    f0 = next(f for f in range(n) if _frac(x[f], 960.) >= 0.40)
    target = np.array([x[min(n - 1, f + CAM_LOOK)] + CAM_OFFSET for f in range(n)])
    fol = np.empty(n); fol[0] = target[0]; a = 1 - exp(-(1 / FPS) / CAM_TAU)
    for f in range(1, n): fol[f] = fol[f - 1] + (target[f] - fol[f - 1]) * a
    cam = np.empty(n); cam[0] = 960.
    for f in range(n):
        w = _smooth(f, f0, f0 + CAM_EASE)
        cam[f] = 960. + max(0., fol[f] - 960.) * w
    return cam, f0


CAM, CAM_START = camera_path()

# ---------------------------------------------------------------------------
# Cached set layers
# ---------------------------------------------------------------------------
_cache = {}


def static_env(index):
    key = ('env', index)
    if key not in _cache:
        cam = film.shot_camera(index)
        planes = st.paint_environment(cam)
        _cache[key] = (cam, planes)
    return _cache[key]


def wide_planes():
    if 'wide' not in _cache:
        cam, planes = pv.build()
        _cache['wide'] = planes
    return _cache['wide']


def cam_at(x):
    return st.Camera('wide', 'ul', SIZE, 2, camera=(1.18, float(x), 560))


def acting1(f):
    """Shot-1 acting (v3): walk pose from walkstop_seed404 over 250 frames; stock face beats
    and the stock reader, keyed proportionally to the longer walk (250/175)."""
    k = 250 / 175.
    m = film.keys(f, [(0 * k, film.CALM), (46 * k, film.ALERT), (88 * k, film.WORRY),
                      (127 * k, film.LOOK_SEAT), (147 * k, film.WORRY), (174 * k, film.STILL)])
    motion = mv.walk_pose(f)
    rp = dict(position=(motion['x'], 257), unit=.741, angle=53., pose='walk', mood=m,
              props=dict(gait_phase=0., gait_amp=0., offer=0., motion=motion,
                         performance=True, strap_hand=0., grip=0., lean_extra=0.,
                         reach=0., weight_x=0., weight_y=0.,
                         head_drop=0., torso_roll=0., chest_turn=0.))
    rm = film.keys(f, [(0, film.READ_DOWN), (100 * k, film.READ_DOWN), (132 * k, film.READ_UP),
                       (174 * k, film.READ_UP)])
    return {'protagonist': rp, 'reader': film.reader(mood=rm)}


def render_shot1(f):
    """Return (bg, char, composite) RGBA for global frame f (0..249)."""
    cam0, planes = static_env(0)
    cam = cam_at(CAM[f])
    wp = wide_planes()
    bg = cam0.surface()
    for key in ('far', 'lake'):
        bg.alpha_composite(pv.crop(wp[key], float(CAM[f]), st.DEPTH[key]))
    for key in ('stage', 'frame'):
        bg.alpha_composite(planes[key])
    bg = st.grain(st.tint(bg, cam0.lamp[4]))
    params = acting1(f)
    reader = st.people(cam0, params, only=['reader'])
    cam.contacts.clear(); cam.arm_trace.clear(); cam.feet.clear(); cam.bob_trace.clear()
    walker = st.people(cam, params, only=['protagonist'])
    char = reader.copy(); char.alpha_composite(walker)
    char = st.grain(st.tint(char, cam0.lamp[4]), 232)
    comp = Image.alpha_composite(bg, char)
    return bg, char, comp


def acting2(f):
    """Shot-2 acting: protagonist from the sit retarget, reader unchanged (stock)."""
    m = film.keys(f, [(0, film.STILL), (20, film.WORRY), (30, film.ALERT), (50, film.ALERT),
                      (70, film.WORRY), (90, film.HOVER), (120, film.WORRY), (150, film.WORRY_2)])
    q = mv.sit_pose(f)
    rp = dict(position=(q['x'], 257), unit=.741, angle=53., pose='walk', mood=m,
              props=dict(performance=True, gait_phase=0., gait_amp=0., offer=0., reach=0.,
                         head_turn=0., head_drop=0., gaze_x=0., open_eye=0., torso_roll=0.,
                         chest_turn=0., lean_extra=0., weight_x=0., weight_y=0., knee_bend=0.,
                         grip=0., shoulder_pull=0., strap_taut=0., strap_hand=0.,
                         motion=q, legacy_face=False))
    return {'protagonist': rp, 'reader': film.reader()}


def render_shot2(f):
    """Return (bg, char, composite) RGBA for shot-2 frame f (0..199) at global 250+f."""
    cam, planes = static_env(1)
    params = acting2(f)
    cam.contacts.clear(); cam.arm_trace.clear(); cam.feet.clear(); cam.bob_trace.clear()
    five = dict(planes, people=st.people(cam, params))
    passes = st.develop(cam, five, radius=film.at(1, f, 'radius'), mood=film.SHOTS[1]['mood'],
                        strength=film.at(1, f, 'strength'))
    return passes['bg'], passes['char'], passes['composite']
