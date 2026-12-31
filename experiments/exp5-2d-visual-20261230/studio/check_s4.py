"""S4 acceptance check. Reads the delivered MP4; does not overwrite S2 or S3 QC."""
from pathlib import Path
import hashlib
import json
import sys
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 's4'
sys.path.insert(0, str(ROOT))
import film
import measure_s4


def main():
    report = json.loads((OUT / 'video_qc.json').read_text(encoding='utf8'))
    checks = {}
    # 1. Frame identity: each camera has fixed cached environment; moving people remain a separate plane.
    env = [film.cached_environment(i) for i in range(4)]
    ids = [id(x[1]) for x in env]
    independent = [all(id(pl[k]) != id(pl[j]) for j in pl for k in pl if k < j) for cam, pl in env]
    def digest(pl):
        return {k: hashlib.sha256(im.tobytes()).hexdigest() for k, im in pl.items()}
    before = [digest(pl) for cam, pl in env]
    probes = []
    for i, f in [(0, 0), (0, 90), (0, 174), (1, 0), (1, 70), (1, 174), (2, 0), (2, 80), (2, 174), (3, 0), (3, 110), (3, 174)]:
        cam, pl = env[i]
        pass_ = film.render_from_planes(i, f, cam, pl)
        path = OUT / 'frames' / f'{film.global_frame(i, f):04d}.png'
        with Image.open(path) as src:
            source_delta = int(np.abs(np.asarray(pass_['composite'].convert('RGB'), dtype=np.int16) -
                                      np.asarray(src.convert('RGB'), dtype=np.int16)).max())
        rebuilt = Image.alpha_composite(Image.alpha_composite(pass_['bg'], pass_['char']), pass_['fx'])
        plane_error = int(np.abs(np.asarray(rebuilt, dtype=np.int16) - np.asarray(pass_['composite'], dtype=np.int16)).max())
        probes.append(dict(frame=film.global_frame(i, f), cached_env=id(pl) == ids[i],
                           plane_error=plane_error, source_png_delta=source_delta))
    after = [digest(pl) for cam, pl in env]
    reused = all(before[i] == after[i] for i in range(4))
    logs = [json.loads((OUT / 'logs' / f'shot{i+1}.json').read_text(encoding='utf8')) for i in range(4)]
    checks['five_plane_cache'] = dict(passed=len(set(ids)) == 4 and all(independent) and reused and
        all(x['cached_env'] for x in probes) and all(x['plane_error'] == 0 for x in probes) and
        all(x['source_png_delta'] == 0 for x in probes) and all(x['paint_environment_calls'] == 1 for x in logs),
        environments=4, cached_plane_keys=list(env[0][1]), independent_per_camera=independent,
        unchanged_after_multiple_frames=reused, probes=probes)
    # 2. Video contract and measured cuts come from an actual decode.
    v = report['video']; c = report['container']
    cuts = report['cuts']
    checks['delivery'] = dict(passed=bool(report['passed']) and v['frames_decoded'] == 700 and v['fps'] == 25.0 and
        v['width'] == 1920 and v['height'] == 1080 and v['codec'] == 'h264' and v['pix_fmt'] == 'yuv420p' and
        c['audio_streams']==0 and c['duration_s'] == 28.0 and all(x['detected'] for x in cuts), **v, **c)
    # 3. Contract check of the authored parameters, without hard-coding an image judgement.
    def in_range(series, lo, hi): return all(lo <= x <= hi for x in series)
    motion = []
    for i in range(4):
        rs = [film.acting(i, f)['protagonist'] for f in range(175)]
        first, last = rs[0], rs[-1]
        entry = dict(shot=film.SHOTS[i]['id'], first_x=round(first['position'][0], 3), last_x=round(last['position'][0], 3),
                      first_angle=round(first['angle'], 3), last_angle=round(last['angle'], 3),
                      pose_first=first['pose'], pose_last=last['pose'], initial_travel_delta=round(first['position'][0] - 782, 3),
                      last_offer=round(last['props']['offer'], 3), last_lean=round(last['props']['lean_extra'], 3),
                      final_x_gap_from_bench=round(last['position'][0] - 782, 3))
        motion.append(entry)
    phases = {0: (27, 54.5), 1: (30, 53), 2: (10.5, 43.0), 3: (26, 51.0)}
    checks['moving_parameters'] = dict(passed=all(
        in_range([film.acting(i, f)['protagonist']['angle'] for f in range(175)], *phases[i]) for i in range(4)) and
        all(len({film.acting(i, f)['protagonist']['mood'] for f in range(175)}) > 10 for i in range(4)) and
        all(film.acting(i, 0)['protagonist']['position'][0] != film.acting(i, 174)['protagonist']['position'][0] for i in (0,2,3)) and
        all(film.acting(i, f)['protagonist']['pose'] != 'sit' for i in range(4) for f in range(175)) and
        all(not film.acting(i, f)['protagonist']['props']['reach'] for i in range(4) for f in range(175)) and
        motion[-1]['last_offer'] >= .75, motion=motion)
    trace=measure_s4.main()
    walk=trace['walk']; act=trace['acting']; beats=act['beats']
    def ctrl(f,k):return act['samples'][f]['controls'][k]
    ordered=all(ctrl(a,k)==0 and 0<ctrl((a+b)//2,k)<ctrl(b,k) for a,b,k in
                [(20,30,'head_drop'),(70,90,'chest_turn'),(100,120,'knee_bend'),(140,150,'grip')])
    checks['look_turn_grip']=dict(passed=ordered and beats['held'] and beats['feet_fixed'] and
        min(beats['head_xy_px'])>20 and ctrl(40,'gaze_x')>0 and ctrl(36,'head_drop')==ctrl(49,'head_drop') and
        abs(beats['shoulder_height_difference_change_px'])>40 and abs(beats['zipper_top_vs_bottom_change_px'])>25 and
        min(beats['hip_xy_px'])>50 and beats['shoulder_xy_px'][1]>50 and max(beats['brake_wrist_xy_px'])<-15 and
        beats['frozen_body_max_delta_px']==0 and beats['grip_sync'] and beats['open_eye_hold'] and beats['seat_gaze_held'] and
        beats['max_wrist_step_px']<15 and ctrl(174,'grip')==1 and
        ctrl(174,'knee_bend')>.75 and all(r['arms'][-1]['action']=='strap' for r in act['samples']),ordered=ordered,**beats)
    mech=walk['mechanics']
    contact_ok=(mech['max_bone_error_world']<.001 and mech['max_knee_step_px']<18 and
        mech['max_ground_penetration']==0 and mech['continuous_support'] and mech['final_pair_flat'] and
        mech['arm_common_mode_px']<.01 and all(c['flat_heel_drift']==0 and c['above_support_before_push'] and
        c['load_to_pass_rise_px']>=16 and c['roll_sequence'][:5]==['touch','load','flat','flat','flat'] and
        (c['roll_sequence'][5:]==['push','push','swing'] and c['pitches']==[9,0,24] if c['start']<100 else
         c['roll_sequence'][5:]==['flat']*3) for c in mech['contacts']))
    checks['walk_and_cut']=dict(passed=contact_ok and walk['landings']==[20,40,60,80,100,120] and walk['max_support_shoe_drift_world']==0 and
        all(min(step['head_half_range_px'],*step['shoulder_half_ranges_px'])>=8 and step['support_passed'] and
            step['opposite_swing'] and step['opposite_arm_leads'] and 195<step['far_wrist_span_px']<245 and
            step['lift_px']>30 and step['flex_range_deg']>20 for step in walk['steps']) and
        max(act['cut_local_delta'].values())==0 and walk['samples'][-1]['controls']['gait_amp']==0 and
        all(walk['samples'][-1][k]==act['samples'][0][k] for k in ('x','angle')),
        cut_local_delta=act['cut_local_delta'],**{k:v for k,v in walk.items() if k!='samples'})
    import make_s4, av
    expected={'review.png':(1920,1080),'dense_gait.png':make_s4.GAIT_SIZE,'dense_shot2.png':(3864,1904)}
    with av.open(str(OUT/'final.mp4')) as movie:
        picks=set(make_s4.GAIT).union(make_s4.SHOT2)
        images={i:fr.to_image().convert('RGB') for i,fr in enumerate(movie.decode(video=0)) if i in picks}
    # Check the delivered silhouette against the *fixed* contact station, not just the IK trace.
    # Pale neutral shoe paper contrasts with the warm path; allow 3 px for edge AA and grade.
    toe_tests=[]
    for start,side in ((40,1),(60,-1)):
        u,v=walk['samples'][start]['feet'][side]['toe']
        x=round(960+1.18*(u-960)); y=round(540+1.18*(v-560))
        for n in make_s4.GAIT:
            if not start<=n<=start+23:continue
            patch=np.asarray(images[n].crop((x-6,y-9,x+3,y+2)),dtype=int)
            shoe=(patch.min(axis=2)>145)&(np.ptp(patch,axis=2)<37)
            toe_tests.append(dict(frame=n,side=side,station=[x,y],paper_pixels=int(shoe.sum())))
    checks['decoded_contacts']=dict(passed=all(t['paper_pixels']>=5 for t in toe_tests) and len(toe_tests)>=16,
        samples=toe_tests,method='Light neutral shoe pixels by fixed toe pivot; some views overlap the other shoe. Not a drift estimate.')
    verified={}
    for name,size in expected.items():
        with Image.open(OUT/name) as im:
            verified[name]=im.size==size and (name=='review.png' or im.tobytes()==make_s4.dense_sheet(images,gait='gait' in name).tobytes())
    checks['visual_evidence']=dict(passed=all(verified.values()),verified=verified,
        shot2=list(make_s4.SHOT2),gait=list(make_s4.GAIT),review=list(make_s4.REVIEW),
        sha256={name:hashlib.sha256((OUT/name).read_bytes()).hexdigest() for name in [*expected,'final.mp4']})
    result = dict(passed=all(x['passed'] for x in checks.values()), checks=checks)
    (OUT / 'qc.json').write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding='utf8')
    print({k: v['passed'] for k, v in checks.items()})
    return not result['passed']


if __name__ == '__main__':
    raise SystemExit(main())
