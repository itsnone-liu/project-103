"""Exp6 delivery boards and numeric QC from motion_data + encoded v2 output."""
from pathlib import Path
from fractions import Fraction
import hashlib
import math
import sys
import json
import numpy as np
import av
from PIL import Image, ImageDraw, ImageFont

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT))
import motion_data as md
import make_s4 as m
from gait import rotate
OUT=m.OUT
FPS=25
PAIRS=tuple(range(0,175,13))  # 0.52 s is the closest 25 fps grid point? See below.


def ts(n):
    return f'{n/25:.2f} s'


def pairs():
    # 0.5 s sampling with 14 timestamp-matched pairs. The film is 7.00 s at 25 fps,
    # so the first 14 half-seconds are 0.00…6.50 s (frame 162); exact 25 fps frames.
    return [round(k*12.5) for k in range(14)]


def decode(path):
    out={}
    with av.open(str(path)) as f:
        for i,fr in enumerate(f.decode(video=0)):
            out[i]=fr.to_image().convert('RGB')
    return out


def _font(size):
    return ImageFont.load_default(size=size)


def compare_board():
    old=decode(OUT/'final.mp4');new=decode(OUT/'final_v2.mp4')
    picked=pairs();assert len(picked)==14
    pad=18; gap=12; top=106; row=330; label=38; cw=944; ch=531
    w=pad*2+cw*2+gap; h=top+7*(ch+label+gap)+pad
    ink='#14272D';paper='#FFF1D3';line='#2F4C55'
    board=Image.new('RGB',(w,h),ink);d=ImageDraw.Draw(board)
    d.text((pad,14),'01  /  SAME SHOT, SAME TIME   |   OLD: AUTHORED KINEMATIC CURVE     /     NEW: KIMODO CAPTURE',font=_font(27),fill=paper)
    d.text((pad,52),'1920x1080  25 fps     OLD left  /  NEW right     cut at 7.00 s     shots 02-04 untouched (bitstream copy)',font=_font(19),fill='#BFDDE2')
    for j,n in enumerate(picked):
        x0=pad; y0=top+j*(ch+label+gap)
        for col,(tag,box,color) in enumerate((('OLD',old[n],'#F0C36C'),('NEW',new[n],'#60DDD5'))):
            x=x0+col*(cw+gap)
            d.rectangle((x,y0,x+cw-1,y0+label-1),fill='#223D45')
            d.text((x+9,y0+5),f'{tag}   /   {ts(n)}   /   F{n:03d}',font=_font(24),fill=color)
            board.paste(box.resize((cw,ch),Image.Resampling.LANCZOS,box=(0,0,1920,1080)),(x,y0+label))
        # Divider stays outside the picture cells.
        sx=x0+cw+gap//2;d.line((sx,y0+label,sx,y0+label+ch),fill='#6D9B9F',width=1)
    board.save(OUT/'compare_shot1.png')
    return picked


def project(toe):
    u,v=toe
    return (round((960+1.18*(u-960)-288)*1.2),round((540+1.18*(v-560)-810)*1.2))


def dense_gait_v2():
    import make_s4
    frames=decode(OUT/'final_v2.mp4')
    # Reuse original board geometry and labels, but all guide anchors are in the new
    # capture's screen coordinates. Do not call old gait.pose for any marker.
    gait_indices=m.GAIT
    feet={n:md.pose(n)['feet'] for n in gait_indices}
    cols=m.GAIT_COLS;size=m.GAIT_SIZE
    ink,paper='#14272D','#FFF1D3'
    board=Image.new('RGB',size,ink);draw=ImageDraw.Draw(board)
    title,big,label,small=[_font(s) for s in (34,26,21,18)]
    draw.text((20,14),'01   /   FOOT CONTACT v2   /   KIMODO CAPTURE     +     FIXED CAMERA     /     25 FPS',font=title,fill=paper)
    draw.text((20,62),'MP4   /   FULL BODY  +  SAME-FRAME DETAIL      |      RIG OVERLAY:  ring = ankle→toe-end now,  cross = planted toe-end,  dashed = floor      |      dX = offset from cross in 1080p px,  +pitch = heel up',font=label,fill='#DBEAED')
    def ivs_of(name):
        out=[];st=None
        for n in range(175):
            on=md.pose(n)['feet'][name]['stage']!='swing'
            if on and st is None:st=n
            if not on and st is not None:out.append((st,n-1));st=None
        if st is not None:out.append((st,174))
        return out
    # Stable anchors: L toe while planted around F47; R toe while planted around F30.
    refs={name:md.pose(n)['feet'][name]['toe'] for name,n in (('L',47),('R',30))}
    sides=((-1,'L','#FFBC74'),(1,'R','#66ECED'))
    full_box=(64,100,904,1080);shoe_box=(288,810,1104,1080)  # wider than old window: data travels right

    for j,n in enumerate(gait_indices):
        x,y=20+(j%cols)*596,112+(j//cols)*1164
        draw.rectangle((x,y,x+575,y+1139),fill='#253F45')
        draw.text((x+12,y+5),f'F {n:03d}    /    {n/FPS:.2f} s',font=big,fill=paper)
        draw.text((x+561,y+20),'KEY' if n%5 else '0.20 s',font=small,fill='#FFDB8F',anchor='rm')
        im=frames[n]
        board.paste(im.resize((576,672),Image.Resampling.LANCZOS,box=full_box),(x,y+40))
        detail=im.resize((576,324),Image.Resampling.LANCZOS,box=shoe_box);guide=ImageDraw.Draw(detail)
        for col,(side,name,color) in enumerate(sides):
            ref=refs[name];ax,ay=project(ref)
            for u in range(col*8,576,16):
                guide.line((u,ay,u+6,ay),fill=ink,width=3);guide.line((u,ay,u+6,ay),fill=color)
            for v in range(ay-96,ay+47,12):
                guide.line((ax,v,ax,v+4),fill=ink,width=3);guide.line((ax,v,ax,v+4),fill=color)
            for stroke,width in ((ink,5),(color,2)):
                guide.line((ax-6,ay,ax+6,ay),fill=stroke,width=width)
                guide.line((ax,ay-6,ax,ay+6),fill=stroke,width=width)
            f=feet[n][name];dx=(f['toe'][0]-ref[0])*1.18;tx=x+12+col*288
            draw.text((tx,y+1044),name,fill=color,font=label)
            draw.text((tx+132,y+1044),f['stage'].upper(),fill=paper,font=label)
            draw.text((tx,y+1076),f"Pitch {f['pitch']:+.1f} deg",fill='#E5F1EA',font=small)
            draw.text((tx,y+1104),f'dX {dx:+.1f} px   /   ref contact',fill='#E5F1EA',font=small)
        for side,name,color in sides:
            u,v=project(feet[n][name]['toe']);radius=11 if name=='R' else 16
            for r,width,stroke in ((radius+1,5,ink),(radius,3,color)):
                guide.ellipse((u-r,v-r,u+r,v+r),outline=stroke,width=width)
            if 0<=u<576 and 0<=v<324:guide.text((u+side*23,v-22),name[0],anchor='mm',fill=color,stroke_fill=ink,stroke_width=2,font=label)
        board.paste(detail,(x,y+712))
    board.save(OUT/'dense_gait_v2.png')
    return gait_indices,refs


def metrics():
    ps=md.poses();js,flags,root,scale,floor,baseline=md.source()
    def kangle(q,name):
        a,kn,c=[np.array(q['feet'][name][k]) for k in ('hip','knee','ankle')]
        return math.degrees(math.acos(np.clip(np.dot(a-kn,c-kn)/(np.linalg.norm(a-kn)*np.linalg.norm(c-kn)),-1,1)))
    def intervals(name,mode='stance'):
        out=[];st=None
        for n,q in enumerate(ps):
            on=(q['feet'][name]['stage']!='swing') if mode=='stance' else q['feet'][name]['toeon']
            if on and st is None:st=n
            if not on and st is not None:out.append((st,n-1));st=None
        if st is not None:out.append((st,174))
        return out
    def worlddist(a,b):return math.dist(a,b)
    stance=[]
    for name in ('L','R'):
        for a,b in intervals(name):
            track=[q['feet'][name] for q in ps[a:b+1]]
            origin=track[0]['ball']
            dr=max(math.dist(s['ball'],origin) for s in track)*1000/scale
            z=(max(s['ball'][0] for s in track)-min(s['ball'][0] for s in track))*1000/scale
            stance.append(dict(side=name,start=a,end=b,frames=b-a+1,stationary_ball_px=round(max(math.dist(s['ball'],origin) for s in track),3),
                               ball_drift_mm=round(dr,2),z_drift_mm=round(z,2),contact_drift_xy_mm=round(math.hypot(z,(max(s['ball'][1] for s in track)-min(s['ball'][1] for s in track))*1000/scale),2),
                               knee_min_deg=round(min(kangle(q,name) for q in ps[a:b+1]),2),knee_max_deg=round(max(kangle(q,name) for q in ps[a:b+1]),2)))
    joints=('hips','head','chest','neck')
    shift={}
    for name in ('L','R'):
        shift[name+'_knee_max_px']=round(max(math.dist(ps[n]['feet'][name]['knee'],ps[n-1]['feet'][name]['knee'])*1.18 for n in range(1,175)),3)
        shift[name+'_ankle_max_px']=round(max(math.dist(ps[n]['feet'][name]['ankle'],ps[n-1]['feet'][name]['ankle'])*1.18 for n in range(1,175)),3)
        shift[name+'_toe_max_px']=round(max(math.dist(ps[n]['feet'][name]['toe'],ps[n-1]['feet'][name]['toe'])*1.18 for n in range(1,175)),3)
    for name in ('L','R'):
        shift[name+'_wrist_max_px']=round(max(math.dist(ps[n]['arms'][name]['wrist'],ps[n-1]['arms'][name]['wrist'])*1.18 for n in range(1,175)),3)
    # Envelope: source max 30fps joint displacement, resampled 25fps interpolation is
    # bounded by 1.2 times max sample displacement. Tolerance is float only.
    env=float(np.linalg.norm(np.diff(js,axis=0),axis=-1).max())*scale*1.2*1.18
    allvals=[(math.dist(ps[n]['feet'][side][key],ps[n-1]['feet'][side][key])*1.18,n,side,key)
             for n in range(1,175) for side in ('L','R') for key in ('hip','knee','ankle','ball','toe')]
    maxshift=max(allvals)
    q=dict(
        source=dict(file='exp6-kimodo/shot1_walk_seed101.npz',frames=210,fps=30,seconds=7.0,mean_hip_m=round(float(root[:,1].mean()),6),
                    hip_height_mm_range=round(float(np.ptp(root[:,1]))*1000,2),forward_m=round(float(root[-1,2]-root[0,2]),4),speed_mps=round(float((root[-1,2]-root[0,2])/7),4),
                    max_joint_step_mm=round(float(np.max(np.linalg.norm(np.diff(js,axis=0),axis=-1)))*1000,2),max_joint_step_frame=int(np.argmax(np.linalg.norm(np.diff(js,axis=0),axis=-1).max(-1)))),
        retarget=dict(screen_x='+Z',screen_y='Y-up',depth='X ordering only',scale_px_per_m=round(scale,5),ground_y=round(md.GROUND,3),mean_hip_y=round(float(np.mean([q['hips_y'] for q in ps])),3),
                      time_mapping='t=n/25 s; linear interpolation at 30 fps source sample index n*30/25; endpoint frame174 clamps6.96s→sample208.8',
                      translation_px=round((root[-1,2]-root[0,2])*scale*1.18,2),foot_flat_angle_deg={'L':round(baseline['L'],3),'R':round(baseline['R'],3)},
                      target_start_x=md.START),
        stance_contacts=stance,stance_ball_drift_mm_range=[min(s['ball_drift_mm'] for s in stance),max(s['ball_drift_mm'] for s in stance)],
        knee_angle_deg=dict(min=round(min(kangle(q,k) for q in ps for k in ('L','R')),2),max=round(max(kangle(q,k) for q in ps for k in ('L','R')),2),
                            stance_min=round(min(s['knee_min_deg'] for s in stance),2),stance_max=round(max(s['knee_max_deg'] for s in stance),2),
                            swing_max=round(max(max(kangle(q,k) for q in ps if q['feet'][k]['stage']=='swing') for k in ('L','R')),2)),
        hip_vertical_range=dict(world_px=round(max(q['hips_y'] for q in ps)-min(q['hips_y'] for q in ps),3),film_px=round((max(q['hips_y'] for q in ps)-min(q['hips_y'] for q in ps))*1.18,3),
                                source_mm=round(float(np.ptp(root[:,1]))*1000,2)),
        lean_deg=dict(min=round(min(q['lean'] for q in ps),3),max=round(max(q['lean'] for q in ps),3)),head_pitch_deg=dict(min=round(min(q['head_pitch'] for q in ps),3),max=round(max(q['head_pitch'] for q in ps),3)),
        frame_to_frame_1080px=shift,hip_max_step_px=round(max(abs(ps[n]['hips_y']-ps[n-1]['hips_y'])*1.18 for n in range(1,175)),3),
        max_joint_step=dict(px=maxshift[0],frame=maxshift[1],side=maxshift[2],point=maxshift[3]),
        resampled_ball_shift_max_px=round(max(v[0] for v in allvals if v[3]=='ball'),2),
        envelope_1080px=round(env,3),resampled_any_joint_below_envelope=bool(maxshift[0]<=env+1e-6),
        coverage=dict(stage_counts={name:{k:sum(q['feet'][name]['stage']==k for q in ps) for k in ('flat','push','swing')} for name in ('L','R')},
                      planted_samples=None),
        note='Linear source resampling; X is used only for depth ordering, never as horizontal travel. Last source frame is still in stride: no stop or sit is synthesized.')
    q['coverage']['planted_samples']=[sum(1 for q in ps if q['feet'][k]['toeon']) for k in ('L','R')]
    q['coverage']['shadow_strength']={'toe contact strength':1.0,'no toe contact strength':.28}
    (OUT/'qc_v2.json').write_text(json.dumps(q,ensure_ascii=False,indent=2),encoding='utf8')
    return q


def video_check():
    src=OUT/'final.mp4';dst=OUT/'final_v2.mp4';check={}
    def phash(path,lo,hi):
        d={}
        with av.open(str(path)) as f:
            for i,fr in enumerate(f.decode(video=0)):
                if lo<=i<=hi:d[i]=hashlib.sha256(fr.to_ndarray(format='rgb24').tobytes()).hexdigest()
        return d
    a=phash(src,175,699);b=phash(dst,175,699)
    check['shots2to4_decoded_pixels_identical']=a==b;check['tail_decoded_frames_compared']=len(b)
    check['tail_source_png_sha256']= {str(n):frame_sha(n) for n in (175,349,350,699)}
    with av.open(str(dst)) as f:
        v=f.streams.video[0]
        frames=[];prev=None;scene=[]
        for i,fr in enumerate(f.decode(video=0)):
            arr=fr.reformat(width=320,height=180,format='rgb24').to_ndarray().astype(float)
            if prev is not None:scene.append((i-1,round(float(abs(arr-prev).mean()),4)))
            prev=arr
        check['container']=dict(duration_s=f.duration/1e6,audio_streams=len(f.streams.audio),size_bytes=dst.stat().st_size,bit_rate_bps=f.bit_rate,frames=(i+1),codec=v.codec_context.name,width=v.width,height=v.height,fps=float(v.average_rate))
    check['cuts']=[dict(expected=c,strongest=max([s for s in scene if c-3<=s[0]<=c+2],key=lambda s:s[1]),detected=max([s for s in scene if c-3<=s[0]<=c+2],key=lambda s:s[1])[0]==c-1) for c in (175,350,525)]
    # H.264 packet bytes from the old file must survive exactly from the cut forward.
    def hashes(path):
        with av.open(str(path)) as f:
            return [hashlib.sha256(bytes(p)).hexdigest() for p in f.demux(video=0) if p.pts is not None and p.size]
    old=hashes(src);new=hashes(dst)
    check['tail_h264_access_units_identical']= old[175:]==new[175:];check['tail_access_unit_count']=len(new[175:])
    check['shot1_new_access_units_changed']=old[0:175]!=new[0:175]
    # PSNR decoded vs PNG, a PSNR-style loss proxy at sample points.
    def psnr(a,b):
        mse=((a.astype('f')-b.astype('f'))**2).mean();return round(10*math.log10(255*255/mse),2) if mse else 99.
    picks=(0,55,92,146,174);res={}
    with av.open(str(dst)) as f:
        for i,fr in enumerate(f.decode(video=0)):
            if i in picks:
                with Image.open(OUT/'frames_v2'/f'{i:04d}.png') as im:res[str(i)]=psnr(fr.to_ndarray(format='rgb24'),np.asarray(im.convert('RGB')))
    check['shot1_v2_psnr_db']=res
    check['passed']=bool(check['shots2to4_decoded_pixels_identical'] and check['tail_h264_access_units_identical'] and all(x['detected'] for x in check['cuts']) and check['container']['frames']==700 and check['container']['audio_streams']==0 and check['container']['width']==1920 and check['container']['height']==1080)
    return check


def frame_sha(n):return hashlib.sha256((m.FRAMES/f'{n:04d}.png').read_bytes()).hexdigest()


def main():
    picked=compare_board();print('compare pairs',picked,flush=True)
    gait,refs=dense_gait_v2();print('dense gait',gait,flush=True)
    q=metrics();print('metrics',q['stance_ball_drift_mm_range'],q['knee_angle_deg'],q['envelope_1080px'],q['resampled_any_joint_below_envelope'],flush=True)
    v=video_check();print('video',v['passed'],v['tail_h264_access_units_identical'],v['shots2to4_decoded_pixels_identical'],flush=True)


if __name__=='__main__':main()
