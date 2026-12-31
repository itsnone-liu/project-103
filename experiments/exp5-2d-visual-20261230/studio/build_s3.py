"""Rebuild the S3 plates, passes and measurements, leaving S2 artifacts alone."""
import sys,json
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
from scene import Camera,Stock,paint,develop,defocus,LIGHTS,CAMERAS,MOODS,DEPTH,SIZE,SEAT,FLOOR,READER
import numpy as np
from PIL import Image,ImageChops
out=root/'s3'

def board(name,tiles):
    cols=2 if len(tiles)==4 else 3
    w=1920//cols;h=w*9//16
    im=Image.new('RGB',(1920,h*(len(tiles)//cols)))
    for j,tile in enumerate(tiles):
        assert tile.size==(w,h)
        im.paste(tile,(j%cols*w,j//cols*h))
    im.save(out/(name+'.png'))
    return im.size

def edge_probe(radius,key):
    # Standard deviation of the derivative of a blurred step edge.
    a=Image.new('RGBA',(512,32),'black');a.paste('white',(256,0,512,32))
    v=np.asarray(defocus(a,key,radius))[16,:,0].astype(float)
    slope=np.diff(v)/255; x=np.arange(len(slope))-255
    return round(float(np.sqrt(np.sum(slope*x*x))),3)

def shadow_probe(cam):
    # Compare measured alpha centroid of an actual opaque test cut to its unlit silhouette.
    probe=Camera(light=cam.light,size=(320,180),aa=6)
    p=Stock(probe,'probe'); p.dot('#FEFEFE',960,540,44,44,2)
    a=np.asarray(p.im.crop((840,420,1081,661)))[:,:,3].astype(float)
    a[a==255]=0
    if not a.any():return None
    y,x=np.indices(a.shape); return [round(float(((v-120)*a).sum()/a.sum()),2) for v in (x,y)]

def direction(cam):
    sx,sy=cam.lamp[:2]; delta=shadow_probe(cam)
    bad=[v for v in cam.log if (np.sign(v[1]),np.sign(v[2]))!=(sx,sy)]
    counts=Counter(v[0] for v in cam.log)
    ok=not bad and set(counts)=={'far','lake','stage','bench','frame','reader','protagonist'}
    ok=ok and set(cam.probes)=={'leaf','bench','protagonist'}
    if sx:
        ok=ok and delta is not None and all(x*s>0 for pair in [delta,*cam.probes.values()] for x,s in zip(pair,(sx,sy)))
    else:
        ok=ok and delta is None and cam.lamp[3]==0 and all(pair==[0,0] for pair in cam.probes.values())
    return dict(passed=bool(ok),counts=counts,sign=[sx,sy],mismatches=len(bad),exposed_shadow_centroid_px=delta,
                component_shadow_shift_px=cam.probes,opacity=cam.lamp[3],paper_gain=cam.lamp[4],ink=cam.lamp[2])

def posture(cam,im):
    # Measure solid shoe pixels in the pass, not the surrounding cast penumbra.
    a=np.asarray(im.getchannel('A')); solid=a>245
    def xy(x,y): return tuple(round(v/cam.aa) for v in cam.xy(x,y))
    def bottom(x,y,w,h):
        left,top=xy(x-w,y-h); right,base=xy(x+w,y+h)
        rows=np.where(solid[top:base,left:right])[0]
        return int(rows.max()+top) if len(rows) else -1
    result={}; ok=True; scale=cam.scale/cam.aa
    floor=xy(0,FLOOR)[1]; seat=xy(0,SEAT)[1]
    for side,bones in cam.joints.items():
        hx,hy=bones['hip'];kx,ky=bones['knee'];sx,sy=bones['sole']
        y=bottom(sx,sy,11,19); gap=floor-y
        forward=(hx-kx)*scale; drop=(ky-hy)*scale
        good=(y>0 and gap>40*scale and abs(y-xy(sx,sy)[1])<=2 and forward>65*scale and 0<drop<forward*.45 and abs(sx-kx)<25 and sy-ky>140)
        ok=ok and good
        result[side]=dict(world=bones,knee_forward_px=round(forward,2),knee_drop_px=round(drop,2),sole_y_px=y,clearance_px=gap,passed=good)
    hip_bottom=bottom(READER[0],SEAT,18,24)
    mark=dict(cam.contacts)['seat']; peak=mark.getextrema()[1]
    ok=ok and len(result)==2 and abs(hip_bottom-seat)<=6*scale+1 and peak>100
    return dict(passed=bool(ok),legs=result,floor_y_px=floor,seat_y_px=seat,hip_bottom_y_px=hip_bottom,contact_alpha_peak=peak)

def check_passes():
    imgs={}
    stats={}
    for k in ['bg','char','fx','composite']:
        with Image.open(out/(k+'.png')) as f:
            assert f.size==SIZE and f.mode=='RGBA';imgs[k]=f.copy()
        a=np.asarray(imgs[k])[:,:,3]
        stats[k]=[int((a==0).sum()),int(((a>0)&(a<255)).sum()),int((a==255).sum())]
    result=Image.alpha_composite(Image.alpha_composite(imgs['bg'],imgs['char']),imgs['fx'])
    delta=max(v[1] for v in ImageChops.difference(result,imgs['composite']).getextrema())
    ok=stats['bg'][2]==stats['composite'][2]==1920*1080 and min(stats['char'])>0 and min(stats['fx'][:2])>0 and stats['fx'][2]==0 and delta==0
    return dict(passed=ok,alpha_bins=['0','1..254','255'],pixels=stats,max_recomposition_error=delta)

def main():
    out.mkdir(exist_ok=True)
    dims={}; lamps={};frames=[];poses={};ref=None;locked=True
    for light in LIGHTS:
        cam=Camera(light=light,size=(960,540),aa=3)
        stages=paint(cam);frames.append(develop(cam,stages)['composite']);lamps[light]=direction(cam)
        poses['wide_'+light]=posture(cam,stages['people'])
        contacts=dict(cam.contacts)
        if ref is None:ref=contacts
        locked=locked and set(contacts)==set(ref)=={'shoes','seat','iron'} and all(ImageChops.difference(im,ref[k]).getbbox() is None for k,im in contacts.items())
    dims['light']=board('light',frames)
    shots=[frames[0]]
    for shot in list(CAMERAS)[1:]:
        cam=Camera(shot=shot,size=(960,540),aa=3)
        current=paint(cam);shots.append(develop(cam,current)['composite'])
        if shot=='full':poses['full']=posture(cam,current['people'])
    dims['shot']=board('shot',shots)
    cam=Camera(size=(640,360),aa=4);stages=paint(cam)
    radii=[0,8,20]; variants=[develop(cam,stages,r) for r in radii]
    dims['depth']=board('depth',[v['composite'] for v in variants])
    dims['atmosphere']=board('atmosphere',[develop(cam,stages,mood=m)['composite'] for m in MOODS])
    same_actor=all(ImageChops.difference(v['char'],variants[0]['char']).getbbox(alpha_only=False) is None for v in variants)
    sigmas={k:[edge_probe(r,k) for r in radii] for k in DEPTH}
    ok=all(abs(v-r*DEPTH[key])<=max(.25,r*.035) for key,vs in sigmas.items() for v,r in zip(vs,radii))
    cam=Camera();layers=develop(cam,paint(cam),mood='dusk')
    for k,im in layers.items():im.save(out/(k+'.png'))
    channels=check_passes()
    poses['export']=posture(cam,layers['char'])
    grade=len({(v[2],v[4]) for v in LIGHTS.values()})==1
    report=dict(passed=ok and same_actor and all(x['passed'] for x in lamps.values()) and channels['passed'] and locked and grade and all(v['passed'] for v in poses.values()),
                contact_masks_identical=locked,grade_locked=grade,posture=poses,
                board_sizes=dims,shadow=lamps,passes=channels,
                depth=dict(passed=ok and same_actor,requested_px=radii,edge_sigma_px=sigmas,char_rgba_unchanged=same_actor))
    (out/'qc.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print(report)
    return report['passed']
if __name__=='__main__':sys.exit(not main())
