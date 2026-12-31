"""S4 shot1 only: Kimodo SOMA77 mocap -> the existing paper rig.

No authored phase curves or limb oscillators: root, projected joints, torso/neck
lean and contact flags all come from the NPZ. The film samples the source at
t=n/25 s by linear interpolation between 30 fps samples. Y maps to screen y (up);
forward Z maps to screen x. X is depth only. Stock head/torso shapes, palette,
light, shot, camera and all other shots stay as they were.
"""
from pathlib import Path
from functools import lru_cache
from math import hypot, atan2, degrees, pi
import numpy as np

NPZ=Path(__file__).resolve().parent.parent.parent/'exp6-kimodo'/'shot1_walk_seed101.npz'
FPS=25
GROUND=257+.741*975
UNIT=.741
HIP_STOCK=257+UNIT*488
START=358.
L_LEG=(67,68,69,70,71); R_LEG=(72,73,74,75,76)
L_ARM=(12,13,14,15); R_ARM=(40,41,42,43)


@lru_cache(None)
def source():
    npz=np.load(NPZ)
    joints_src=npz['posed_joints'].astype(float)
    contact=z= npz['foot_contacts'].astype(float)
    root=npz['smooth_root_pos'].astype(float)
    # Toe-ended contact heights establish the sole plane. Root mean height sets scale.
    tips=np.r_[joints_src[contact[:,1]>.5,71,1],joints_src[contact[:,4]>.5,76,1]]
    floor=float(np.median(tips))
    height=float(np.mean(root[:,1]))
    scale=(GROUND-HIP_STOCK)/(height+floor)
    baseline={}
    for name,leg,ch in (('L',L_LEG,0),('R',R_LEG,1)):
        st=contact[:,1+3*ch]>.5
        baseline[name]=float(np.median(np.degrees(np.arctan2(
            joints_src[st,leg[4],1]-joints_src[st,leg[2],1],
            joints_src[st,leg[4],2]-joints_src[st,leg[2],2]))))
    return joints_src,contact,root,scale,floor,baseline


def point(j,k):
    js,_,_,scale,floor,_=source()
    return [float(START+(j[k,2]-js[0,0,2])*scale),float(GROUND-scale*(j[k,1]-floor))]


@lru_cache(None)
def poses():
    js,contact,root,scale,floor,baseline=source()
    j0=js[0]
    z0=float(j0[0,2]); ymean=float(root[:,1].mean())
    lean0=degrees(atan2(j0[3,1]-j0[0,1],j0[3,2]-j0[0,2]))
    pitch0=degrees(atan2(j0[7,1]-j0[4,1],j0[7,2]-j0[4,2]))
    result=[]
    for n in range(175):
        s=min(209,n*30/25); a=min(209,int(s)); b=min(209,a+1); t=s-a
        j=js[a]*(1-t)+js[b]*t
        flags=contact[a]*(1-t)+contact[b]*t
        feet={};heelon={}
        for name,leg,ch in (('L',L_LEG,0),('R',R_LEG,1)):
            hip,knee,ankle,toe,tip=[point(j,k) for k in leg]
            toeon=flags[1+3*ch]>.5; heel=flags[3*ch]>.5
            heelon[name]=bool(heel)
            stage='flat' if toeon and heel else ('push' if toeon else 'swing')
            raw=degrees(atan2(tip[1]-ankle[1],tip[0]-ankle[0]))
            # Baseline is stored in Y-up degrees; screen Y is inverted. Both terms therefore
            # use screen signs before subtracting the source rest-foot inclination.
            feet[name]=dict(hip=hip,knee=knee,ankle=ankle,toe=tip,tip=tip,ball=toe,
                stage=stage,pitch=raw+baseline[name],shadow=1. if toeon else .28,
                d=60.,depth=float(j[leg[2],0]),toeon=bool(toeon),heelon=bool(heel))
        arms={}
        for name,idx in (('L',L_ARM),('R',R_ARM)):
            shoulder,elbow,wrist,hand=[point(j,k) for k in idx]
            arms[name]=dict(shoulder=shoulder,elbow=elbow,wrist=wrist,hand=hand,nearhand=point(j,15 if name=='L' else 43),
                depth=float(j[idx[1],0]))
        result.append(dict(x=START+(j[0,2]-z0)*scale,feet=feet,arms=arms,
            order=('R','L') if j[L_LEG[2],0]>j[R_LEG[2],0] else ('L','R'),
            hips_y=GROUND-scale*(j[0,1]-floor),hips_dx=(j[0,2]-z0)*scale-START,
            bob=-(scale*(j[0,1]-ymean))/UNIT,
            lean=degrees(atan2(j[3,1]-j[0,1],j[3,2]-j[0,2]))-lean0,
            head_pitch=degrees(atan2(j[7,1]-j[4,1],j[7,2]-j[4,2]))-pitch0,
            source_time=s,take=[bool(x>.5) for x in flags]))
    for q in result:q['source']='kimodo'
    return result


def pose(n):return poses()[max(0,min(174,int(n)))]


def evidence(n):
    q=pose(n)
    return dict(x=q['x'],hips_y=q['hips_y'],lean=q['lean'],head_pitch=q['head_pitch'],
        feet={k:{a:v[a] for a in ('hip','knee','ankle','toe','tip','stage','pitch','depth')}
              for k,v in q['feet'].items()},
        arms={k:{a:v[a] for a in ('shoulder','elbow','wrist','hand','depth')}
              for k,v in q['arms'].items()})


# ---- Renderer adapters: fitted stock paper panels, all endpoints data-driven. ----
def _leg_panel(p,cloth,seam,shade,plane,a,b,W,r,extra):
    from character import local,curve
    T,l=local(a,b)
    pts=curve((-W,0),(-W-1,l*.55,-r,l+extra),(r,l+extra),(r+2,l*.65,W,0),
              (W,-W*1.32,0,-W),(-W,-W,-W,0))
    p.cut(cloth,[T(*u) for u in pts],.32)
    p.line(seam,2,T(-W+5,1),T(-r+5,l-4),z=0)


def draw_leg(actor,name):
    from character import local,curve
    from gait import rotate
    p=actor.p; q=actor.motion; foot=q['feet'][name]; unit=actor.unit
    near=name=='L'  # source X>0 is closer to the viewer; only changes layering / tone.
    def L(pt):return ((pt[0]-actor.world_x)/unit,(pt[1]-257)/unit)
    hip,knee,ankle,toe=[L(foot[k]) for k in ('hip','knee','ankle','toe')]
    p.bob_trace.append(dict(side=name,hip=p.project(*hip,False),knee=p.project(*knee,False),
                            ankle=p.project(*ankle,False)))
    p.foot_trace[name]={**foot,'toe_local':toe,'ankle_local':ankle}
    cloth=actor.pants if near else '#47495C'
    seam='#3B3D4B' if near else '#606377'
    shade='#171822' if near else '#37394D'
    plane='#2A2C39' if near else '#53566A'
    _leg_panel(p,cloth,seam,shade,plane,hip,knee,46,39,4)
    T,l=local(hip,knee)
    p.cut(plane,[T(*u) for u in curve((-42,0),(-26,20,-31,65),(-34,l*.7,-38,l-27),
                                     (-44,44,-42,0))],0)
    p.line(seam,2.5,T(-34,14),(*T(-14,38),*T(19,42)),z=0)
    _leg_panel(p,cloth,seam,shade,plane,knee,ankle,38,31,0)
    x,y=knee
    p.dot(cloth,x,y,39,39,0)
    p.path(plane,(x-27,y-7),(x+5,y-26,x+35,y-13),(x+40,y+3,x+32,y+15),
           (x+13,y-4,x-27,y-7),z=0)
    p.path(shade,(x-34,y+1),(x-5,y-9,x+21,y+13),(x-3,y+1,x-24,y+15),z=0)
    p.line(seam,1.7,(x-29,y-6),(x-9,y-13,x+16,y-5),z=0)
    # Stock cut shoe, pivoted at the measured ankle, rotated by contact/bone pitch.
    dlocal=foot['d']/UNIT
    def shoe(u,v):
        dx,dy=rotate((u,v+48),foot['pitch'])
        return ankle[0]+dx,ankle[1]+dy
    def piece(color,*nodes,z=.4):p.cut(color,[shoe(*u) for u in curve(*nodes)],z)
    piece(actor.skin,(-17,-90),(17,-90),(16,-28),(-17,-28))
    piece('#D3D1CA',(-31,-18),(dlocal,-16),(dlocal,0),(-31,0),z=.48)
    piece('#F1F0EB',(-31,-12),(-31,-48),(-27,-53),(-9,-38,12,-52),(22,-55),(50,-32),
          (dlocal,-32,dlocal,-14),(dlocal-5,-9,-31,-11))
    for k in range(3):
        u=18+7*k; v=-43+k*6
        p.line('#C5C4BD',2,shoe(u-8,v),shoe(u+10,v-3))
    p.foot_trace[name].update(sole=[shoe(-31,-18),shoe(dlocal,-18)])


def draw_arm(actor,name):
    """Stock sleeve/hand driven by the projected shoulder-elbow-wrist chain."""
    from character import local,curve,L
    p=actor.p; q=actor.motion; i=1 if name=='R' else -1
    s,f=actor.s,actor.f
    S0=(i*95*f-14*s+i*14*s*f,222-i*12*s)
    source=q['arms'][name]
    rel=lambda key:((source[key][0]-source['shoulder'][0])/actor.unit,(source[key][1]-source['shoulder'][1])/actor.unit)
    S=S0; elbow=(S0[0]+rel('elbow')[0],S0[1]+rel('elbow')[1]); wrist=(S0[0]+rel('wrist')[0],S0[1]+rel('wrist')[1])
    u2=(source['wrist'][0]-source['elbow'][0],source['wrist'][1]-source['elbow'][1])
    T,l=local(S,elbow)
    p.cut(actor.cloth,[T(x,y) for x,y in curve((-33,0),(-33,-39,0,-39),(33,-39,33,0),
          (38,l*.6,34,l+7),(29,l-7),(-29,l-7),(-38,l*.6,-33,0))])
    T,l=local(elbow,wrist)
    p.cut(actor.cloth,[T(x,y) for x,y in curve((-34,0),(-34,-39,0,-39),(34,-39,34,0),
          (39,l*.6,29,l-23),(24,l-16),(-24,l-16),(-29,l*.6,-34,0))])
    actor.hand(wrist,atan2(u2[0],u2[1]),i,'loose')
    p.cut(L,[T(-25,l-22),T(25,l-22),T(23,l+1),T(-23,l+1)],.68)
    tr=getattr(p,'arm_trace',None)
    if tr is not None:
        tr.append(dict(side=name,shoulder=list(p.project(*S,integer=False)),elbow=list(p.project(*elbow,integer=False)),
            wrist=list(p.project(*wrist,integer=False)),action='loose',local_elbow=list(elbow),local_wrist=list(wrist),
            source_world=source))


def draw_actor(actor):
    """Stock torso/head/pack and layering; only the movement inputs are data-driven."""
    from character import local
    p=actor.p; q=actor.motion
    actor._lean=278*np.tan(np.radians(q['lean']))
    actor.weight_x=actor.weight_y=0.
    p.twist=0.; p.roll=0.; p.chest_turn=0.; p.body_dx=p.body_dy=0.
    p.lean=0.; p.data_dx=0.; p.data_dy=0.
    # Far limbs first; measured X determines which leg sits behind.
    far,near=q['order']
    draw_leg(actor,far); draw_leg(actor,near)
    # Torso/head retain the stock anchors and silhouettes. Lean and pitch only.
    p.lean=actor._lean
    p.data_dy=q['bob']
    draw_arm(actor,far)
    if not actor.back:
        actor.pack()
    actor.torso()
    p.rigid_head=True
    p.pitch=-np.radians(q['head_pitch'])
    p.head_dy=0.; p.head_dx=0.
    actor.head()
    p.pitch=0.; p.head_dy=0.; p.head_dx=0.
    p.rigid_head=False
    draw_arm(actor,near)
    if p.bob_trace is not None:p.bob_trace.append(dict(head=list(p.project(0,65,integer=False))))
