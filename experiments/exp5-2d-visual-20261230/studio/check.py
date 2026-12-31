"""Re-render the complete design matrix; verify the actual flattened pixels."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from build import *

def check():
    tests=[]; errors=[]; colors={}; offsets=set(); glass={}
    scales=set(); contacts={}; margins=[]
    for role,a,pose,m,shot in itertools.product(ROLES,angles,POSES,MOODS,('full','bust')):
        r=role=='reader'; full=shot=='full'; size=(320,640) if full else (320,340)
        key=f'{role}/{a}/{pose}/{m}/{shot}'; q={}
        im=render(role,a,pose,m,shot,size=size,audit=q,bg=None)
        rgba=np.asarray(im)
        data=rgba[rgba[:,:,3]>=250,:3].astype(np.int16)
        offsets.update(q['offsets']); pixels=q['glass_pixels']
        if full:
            scales.add(q['scale'])
            yy,xx=np.where(rgba[:,:,3]>=250)
            edge=int(min(xx.min(),yy.min(),size[0]-1-xx.max(),size[1]-1-yy.max()))
            margins.append(edge)
            if edge<1:errors.append([key,'cropped'])
            need=[]
            if a<180 and not r and pose=='stand':need=[0,1,2]
            if a<180 and r:need=[3,4]+([5] if a else [])
            for j in need:
                label=['webbing','opposed thumb','curled fingers','book grip','book thumb','under spine'][j]
                contacts.setdefault(label,[]).append(q['contact'][j])
                if q['contact'][j]<5:errors.append([key,label,q['contact'][j]])
        if q['layers']<8 or not all(dx>0 and dy>0 for dx,dy in q['offsets']):errors.append([key,'layers or shadows'])
        if r:
            want=[0,1] if a<90 else [0] if a==90 else [2]
            glass.setdefault(a,[]).append(min(pixels[j] for j in want))
            if glass[a][-1]<5:errors.append([key,'missing eyewear'])
        elif any(pixels):errors.append([key,'unexpected eyewear'])
        targets=['#23282E','#B73F38','#902121'] if r else ['#8B6141','#F6BB1F','#863633']
        if a!=180:targets.append('#E7D7C1' if r else '#E4DBBF')
        if full:
            targets.extend(['#1A1D20','#86563D'] if r else ['#1D1E29','#F1F0EB'])
            if a!=180:targets.extend(['#8C9071'] if r else ['#FBD358','#C79414'])
        counts={}
        for hexcode in targets:
            rgb=ImageColor.getrgb(hexcode)
            hits=int(np.count_nonzero(np.max(np.abs(data-np.array(rgb,dtype='i2')),axis=-1)<=10))
            colors.setdefault(hexcode,[]).append(hits); counts[hexcode]=hits
            if hits<4:errors.append([key,hexcode,hits])
        tests.append([key,q['layers'],pixels,counts])
    boards={}
    for path in sorted(out.glob('*.png')):
        with Image.open(path) as im:
            boards[path.name]=im.size; im.verify()
            if im.width!=1920:errors.append([path.name,'width'])
    if len(boards)!=7:errors.append('board count')
    if len(scales)!=1:errors.append('inconsistent full-frame magnification')
    results=dict(passed=not errors,errors=errors,frames=len(tests),boards=boards,
        full_scales=sorted(scales),minimum_opaque_margin=min(margins),
        contact_visible_ID_min_pixels_and_frames={k:[min(v),len(v)] for k,v in contacts.items()},
        size_px={'full':[320,640],'bust':[320,340]},layer_range=[min(t[1] for t in tests),max(t[1] for t in tests)],
        shadow={'tested':'all submitted cast masks; dx=dy>0, offsets in output pixels','offsets':sorted(offsets)},
        glasses={'test':'visible part ID AND final RGB within 22/channel of #17151A; both rims at 0/45, near rim at 90, temples at 180; minimum 5 each required','minimum_by_yaw':{k:min(v) for k,v in glass.items()},'reader_frames':sum(map(len,glass.values()))},
        palette={'test':'final RGB per-channel tolerance 10, >=4 matching pixels per expected visible color','min_pixels_and_frames':{k:[min(v),len(v)] for k,v in colors.items()}},
        columns=['role/yaw/pose/mood/shot','cast layer count','visible ink pixels: near rim, far rim, bridge and temples','matching pixel counts'],rows=tests)
    print(results['passed'],errors[:6],results['layer_range'],results['glasses'],results['palette'])
    (root/'qc.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
    return not errors

if __name__=='__main__':sys.exit(not check())
