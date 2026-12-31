"""S4: trace actual projected drawing anchors before rasterisation, not the encoded pixels."""
import sys, json, math
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import film


def sample(i):
    cam=film.st.Camera(size=(480,270),aa=1,camera=film.SHOTS[i]['camera'])
    def px(pt): return [round(4*v,4) for v in pt]
    rows=[]
    for f in range(175):
        params=film.acting(i,f); a=params['protagonist']; props=a['props']
        cam.feet.clear(); cam.arm_trace.clear(); cam.bob_trace.clear(); cam.contacts.clear()
        film.st.people(cam,params)
        row=dict(f=f,seconds=(175*i+f)/25,x=a['position'][0],angle=a['angle'],feet={},arms={})
        for item in cam.bob_trace:
            if 'head' in item: row['head']=px(item['head'])
            elif 'zipper' in item: row['zipper']=list(map(px,item['zipper']))
            else:
                k=item['side']; v=cam.feet[k]
                h,n,t=[px(item[key]) for key in ('hip','knee','ankle')]
                u=math.atan2(h[1]-n[1],h[0]-n[0]); w=math.atan2(t[1]-n[1],t[0]-n[0])
                row['feet'][k]=dict(hip=h,knee=n,ankle=t,flex_deg=round(180-math.degrees(math.acos(math.cos(u-w))),3),
                    sole_world=[round(a['position'][j]+v[j]*a['unit'],6) for j in (0,1)],lift=v[2])
        if i==0:
            for side,foot in props['motion']['feet'].items():
                row['feet'][side].update({k:foot[k] for k in ('pitch','stage','heel','toe','age','floor')})
        for arm in cam.arm_trace:
            row['arms'][arm['side']]={k:px(arm[k]) if k in ('shoulder','elbow','wrist') else arm[k] for k in arm}
        row['controls']={k:v for k,v in props.items() if type(v) in (int,float)}
        rows.append(row)
    return rows


def span(values): return round(max(values)-min(values),3)


def main():
    walk,act=sample(0),sample(1)
    drift=[]; land=[]; steps=[]
    for a,b in zip(walk,walk[1:]):
        for k in (-1,1):
            v,w=a['feet'][k],b['feet'][k]
            if not v['lift'] and not w['lift']: drift.append(math.dist(v['sole_world'],w['sole_world']))
            if v['lift'] and not w['lift']:land.append(b['f'])
    for j in range(6):
        segment=walk[j*20:j*20+21]; k=1 if j%2 else -1
        def opposite(side):
            def arm(x):return x['arms'][side]['local_wrist'][0]
            def foot(x):return x['feet'][side]['sole_world'][0]-x['x']
            return (arm(segment[-1])-arm(segment[0]))*(foot(segment[-1])-foot(segment[0]))<0
        steps.append(dict(landing=segment[-1]['f'],swing_side=k,
            head_half_range_px=span([x['head'][1] for x in segment])/2,
            shoulder_half_ranges_px=[span([x['arms'][s]['shoulder'][1] for x in segment])/2 for s in (-1,1)],
            lift_px=round(span([x['feet'][k]['sole_world'][1] for x in segment])*1.18,2),
            flex_range_deg=span([x['feet'][k]['flex_deg'] for x in segment]),
            opposite_swing=opposite(-1) and opposite(1),
            opposite_arm_leads=segment[-1]['arms'][-k]['wrist'][0]>segment[-1]['arms'][k]['wrist'][0],
            far_wrist_span_px=span([x['arms'][1]['wrist'][0]-x['x']*1.18 for x in segment]),
            support_passed=segment[4]['x']<segment[4]['feet'][-k]['heel'][0]+23<segment[15]['x']))
    import gait
    zoom=film.SHOTS[0]['camera'][0]
    feet=[r['feet'][i] for r in walk for i in (-1,1)]
    pairs=[(a['feet'][i],b['feet'][i]) for a,b in zip(walk,walk[1:]) for i in (-1,1)]
    contacts=[]
    for start in range(0,120,20):
        side=-1 if start%40 else 1
        track=[r['feet'][side] for r in walk[start:start+25]]
        flat=[pt for pt in track if pt['stage']=='flat']
        contacts.append(dict(start=start,side=side,toe_world=track[0]['toe'],
            knee_interior_deg={str(n):round(180-track[n]['flex_deg'],2) for n in (2,9,10,12,14,15)},
            flat_heel_drift=max(math.dist(flat[0]['heel'],pt['heel']) for pt in flat),
            roll_sequence=[track[n]['stage'] for n in (0,2,4,10,15,19,23,24)],
            pitches=[round(track[n]['pitch'],3) for n in (0,4,23)],
            above_support_before_push=walk[start+4]['x']<track[4]['heel'][0]+23<walk[start+15]['x'],
            load_to_pass_rise_px=round(walk[start+2]['head'][1]-walk[start+10]['head'][1],3)))
    # The penultimate landing is deliberately held, not pushed off into a seventh step.
    mechanics=dict(contacts=contacts,max_bone_error_world=max(abs(math.dist(pt[u],pt[v])/zoom-length)
            for pt in feet for u,v,length in [('hip','knee',gait.THIGH),('knee','ankle',gait.SHIN)]),
        max_knee_step_px=max(math.dist(a['knee'],b['knee']) for a,b in pairs),
        max_ground_penetration=max(max(pt['toe'][1],pt['heel'][1])-pt['floor'] for pt in feet),
        continuous_support=all(any(pt['stage']!='swing' for pt in row['feet'].values()) for row in walk),
        arm_common_mode_px=span([sum(a['local_wrist'][0] for a in row['arms'].values())*zoom*.741/2 for row in walk[:121]]),
        final_pair_flat=all(pt['stage']=='flat' for pt in walk[-1]['feet'].values()))
    def shoulder(r):return r['arms'][1]['shoulder'][1]-r['arms'][-1]['shoulder'][1]
    def zipper(r):return r['zipper'][0][0]-r['zipper'][1][0]
    def delta(key,a,b):return [round(y-x,2) for x,y in zip(key(act[a]),key(act[b]))]
    def hip(r):return [sum(v['hip'][j] for v in r['feet'].values())/2 for j in range(2)]
    def wrist(r):return r['arms'][-1]['wrist']
    beats=dict(head_xy_px=delta(lambda r:r['head'],20,40),shoulder_height_difference_change_px=round(shoulder(act[90])-shoulder(act[70]),2),
        zipper_top_vs_bottom_change_px=round(zipper(act[90])-zipper(act[70]),2),hip_xy_px=delta(hip,100,120),
        shoulder_xy_px=delta(lambda r:r['arms'][-1]['shoulder'],100,120),
        brake_wrist_xy_px=delta(wrist,140,150),brake_head_xy_px=delta(lambda r:r['head'],140,150),
        open_eye_hold=all(r['controls']['open_eye']==1 and r['head']==act[30]['head'] and r['angle']==act[30]['angle'] and
                          r['controls']['head_turn']==29 and r['controls']['head_drop']==19 for r in act[30:51]),
        frozen_body_max_delta_px=max(math.dist(pt,ref) for r in act[140:] for k in (-1,1) for pt,ref in
            [(r['arms'][k]['shoulder'],act[140]['arms'][k]['shoulder']),
             (r['feet'][k]['hip'],act[140]['feet'][k]['hip']), (r['feet'][k]['knee'],act[140]['feet'][k]['knee']),
             (r['zipper'][k==1],act[140]['zipper'][k==1])]),
        grip_sync=all(r['controls']['grip']==r['controls']['strap_taut']==film.smooth(140,150,r['f']) for r in act),
        seat_gaze_held=all(r['controls']['head_drop']>=15 and r['controls']['gaze_x']==4 for r in act[150:]),
        max_wrist_step_px=round(max(math.dist(wrist(a),wrist(b)) for a,b in zip(act,act[1:])),3),
        held=all(film.acting(1,f)==film.acting(1,150) for f in range(151,175)),
        feet_fixed=all(x['feet'][k]['sole_world']==act[0]['feet'][k]['sole_world'] for x in act for k in (-1,1)))
    cut={key:round(math.dist(walk[-1]['arms'][-1][key],act[0]['arms'][-1][key]),5) for key in ('local_elbow','local_wrist')}
    report=dict(units='1080p projected px before rounding; sole_world in scene units; local_* in puppet units',
        walk=dict(steps=steps,landings=land,max_support_shoe_drift_world=max(drift),mechanics=mechanics,samples=walk),
        acting=dict(beats=beats,cut_local_delta=cut,samples=act))
    (ROOT/'s4/motion_qc.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf8')
    print(land,max(drift),steps,beats,cut)
    return report

if __name__=='__main__': main()
