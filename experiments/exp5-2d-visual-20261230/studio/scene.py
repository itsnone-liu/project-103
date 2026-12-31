"""Lakeside stage. World coordinates, 16:9 camera, straight RGBA passes."""
from math import sin,cos,pi,atan2,hypot
import random
import numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageChops,ImageColor
from character import Puppet,Stack,curve,oval,local

# Magnification, look-at X, look-at Y. Lake horizon is at world y=418.
CAMERAS={'wide':(1,960,540),'full':(1.26,972,595),'medium':(1.78,941,449),'close':(4.45,625,350)}
# One external lamp, one stock and one ink. The painted sun does not illuminate the stage.
PAPER_GAIN=(1.045,1.012,.953)
LIGHTS={name:(x,y,(37,47,79),.36 if x else 0.,PAPER_GAIN)
        for name,(x,y) in dict(ul=(1,1),ur=(-1,1),ll=(1,-1),flat=(0,0)).items()}
SEAT=709
FLOOR=933
READER=(1374,SEAT-580*.638,.638)
BENCH_RISE=770-SEAT
MOODS=('clear','dusk','mist')
DEPTH={'far':1.,'lake':.42,'stage':0.,'people':0.,'frame':0.}
SIZE=(1920,1080)

def blur(im,r):
    if not r:return im
    if im.mode=='RGBA':return im.convert('RGBa').filter(ImageFilter.GaussianBlur(r)).convert('RGBA')
    return im.filter(ImageFilter.GaussianBlur(r))

def tint(im,values):
    return im.point([min(255,round(i*m)) for m in (*values,1) for i in range(256)])

class Stock(Stack):
    external_seat=True
    def __init__(self,cam,name,origin=(0,0),unit=1,base=None):
        self.cam=cam; self.name=name
        xx,yy=cam.xy(*origin)
        super().__init__(cam.big,cam.scale*unit,xx,yy,base,None)
    def cast(self,mask,k,z):
        vx,vy,ink,alpha,_=self.cam.lamp
        d=max(1,round(7*k*z)); dx,dy=d*vx,d*vy
        shade=mask.filter(ImageFilter.GaussianBlur(max(.55,2.45*k*z))).point(lambda a:round(a*alpha))
        probe='leaf' if self.name=='frame' and z==1.55 else self.name
        if probe in ('leaf','bench','protagonist') and z>=1 and probe not in self.cam.probes:
            def center(band):
                a=np.asarray(band,dtype='f'); m=a.sum(dtype=float)
                return (np.dot(a.sum(0),np.arange(a.shape[1]))/m,np.dot(a.sum(1),np.arange(a.shape[0]))/m) if m else None
            source=center(mask); cast=center(shade)
            self.cam.probes[probe]=[round(float(b-a+v)/self.cam.aa,3) for a,b,v in zip(source,cast,(dx,dy))] if cast else [0,0]
        sh=Image.new('RGBA',mask.size,ink);sh.putalpha(shade)
        self.cam.log.append((self.name,dx,dy))
        return sh,dx,dy
    def plate(self):
        return self.im.resize(self.cam.size,Image.Resampling.LANCZOS)
    def sprig(self,x,y,angle,length,w,color,vein=None,z=1):
        t=angle*pi/180; T,_=local((x,y),(x+length*cos(t),y+length*sin(t)))
        self.cut(color,[T(*v) for v in curve((0,0),(-w,length*.37,0,length),(w*.86,length*.55,0,0))],z)
        if vein:self.line(vein,1.6,T(0,0),T(0,length*.73))
    def crown(self,x,y,w,h,color,seed,z=1):
        rng=random.Random(seed); points=[]; count=13
        for i in range(count):
            a=2*pi*i/count; b=a+2*pi/count; l=rng.uniform(1.08,1.32)
            if not points: points.append((x+w,y))
            points.append((x+w*l*cos((a+b)/2),y+h*l*sin((a+b)/2),x+w*cos(b),y+h*sin(b)))
        self.path(color,*points,z=z)

class Camera:
    def __init__(self,shot='wide',light='ul',size=SIZE,aa=2,camera=None):
        if size[0]*9!=size[1]*16:raise ValueError('Use a 16:9 frame')
        self.shot=shot; self.light=light; self.lamp=LIGHTS[light]; self.size=size
        self.film=camera is not None
        self.big=tuple(int(v*aa) for v in size); self.aa=aa; self.log=[]
        self.probes={};self.joints={};self.contacts=[];self.arm_trace=[];self.feet={};self.bob_trace=[]
        zoom,self.x,self.y=CAMERAS[shot] if camera is None else camera
        self.zoom=zoom; self.scale=zoom*self.big[0]/1920
    def xy(self,x,y):return (self.big[0]/2+(x-self.x)*self.scale,self.big[1]/2+(y-self.y)*self.scale)
    def surface(self):return Image.new('RGBA',self.size)
    def shadow(self,im,d,blur_px,strength,name):
        vx,vy,ink,alpha,_=self.lamp; k=self.scale/self.aa
        dx=vx*round(d*k);dy=vy*round(d*k)
        self.log.append((name,dx,dy))
        matte=im.getchannel('A').filter(ImageFilter.GaussianBlur(blur_px*k)).point(lambda x:round(x*alpha*strength))
        sh=Image.new('RGBA',self.size,ink);sh.putalpha(matte)
        out=self.surface();out.alpha_composite(sh,(dx,dy));out.alpha_composite(im);return out

def horizon(cam):
    p=Stock(cam,'far',base='#F5D89A')
    p.dot('#FFF0BF',797,185,101,101,.9)
    for x,y,k in [(320,184,1),(1030,136,.81),(1343,223,.56),(628,246,.31)]:
        p.cut('#FFF4D6',[(x+k*u,y+k*v) for u,v in curve((0,0),(18,-41,64,-33),(111,-131,192,-50),(255,-64,267,-26),(307,-27,331,0))],1.18)
        p.cut('#F3E6C7',[(x+k*u,y+k*v) for u,v in curve((135,0),(151,-19,179,-17),(211,-57,245,-21),(270,-23,285,0))],.42)
    for x,y,k in [(934,168,1),(988,192,.6),(918,212,.45)]:
        p.cut('#815946',[(x+u*k,y+v*k) for u,v in curve((-25,-8),(-11,-10,0,-1),(12,-15,27,-14),(9,-9,1,6),(-10,-4,-25,-8))],.32)
    hills=[('#B38378',[(0,378),(226,283,359,264),(480,251,988,449)]),
           ('#8D9AA1',[(443,439),(817,254,937,251),(1020,240,1433,439)]),
           ('#C47B55',[(841,439),(1167,234,1298,227),(1407,223,1822,444)]),
           ('#718E86',[(1150,445),(1423,285,1691,224),(1770,211,1960,270)]),
           ('#A6AB6B',[(-60,266),(284,299,718,454)]),
           ('#D7AE63',[(53,450),(510,300,677,311),(808,315,1119,449)]),
           ('#568676',[(550,448),(938,298,1055,306),(1162,308,1468,445)]),
           ('#95A462',[(1087,453),(1531,272,1960,301)])]
    for j,(color,path) in enumerate(hills):
        p.path(color,*path,(path[-1][-2],500),(path[0][0],500),z=1.02+.1*j)
        p.line('#EACD97',2.3,*path)
    rng=random.Random(9)
    for i in range(42):
        x=i*48; h=rng.uniform(20,69)*(1 if i%9<6 else .5)
        if i%7 in [2,3]:
            p.path('#355D53',(x-17,425),(x-10,401,x,401-h),(x+17,396,x+18,425),z=.68)
        else:p.crown(x,423,40,h*.66,rng.choice(['#456E58','#648356','#365F56']),i,.55)
    return p.plate()

def sail(p,x,y,k,flag):
    def piece(c,*q,z=.9):p.cut(c,[(x+u*k,y+v*k) for u,v in curve(*q)],z)
    piece('#764737',(-83,-22),(80,-22),(53,0),(-61,0))
    piece('#BA6B40',(-79,-20),(76,-20),(65,-11),(-70,-11),z=.22)
    piece('#73503A',(-5,-22),(-4,-172),(0,-172),(1,-22))
    piece('#FEF1CD',(-13,-149),(-59,-103,-76,-39),(-12,-32))
    piece('#FFF9E4',(6,-160),(73,-88,83,-39),(6,-32))
    piece('#DEBE81',(20,-121),(50,-79,59,-43),(70,-44),z=.24)
    piece(flag,(-2,-173),(19,-185,46,-171),(31,-166,43,-157),(23,-169,-2,-156))
    piece('#D4E7D7',(-93,3),(-35,-1,0,6),(50,0,109,4),(43,7,-2,10),z=.22)

def water(cam):
    p=Stock(cam,'lake');p.path('#74A8AE',(-100,418),(2060,418),(2060,870),(-100,870),z=.85)
    p.path('#6199A3',(-100,507),(470,540,958,498),(1510,467,2040,500),(2040,881),(-100,881),z=.4)
    p.path('#4B8996',(-100,604),(566,544,1183,614),(1740,662,2050,569),(2050,887),(-100,887),z=.55)
    rng=random.Random(77)
    for j in range(7):
        for i in range(9):
            x=i*230+rng.randrange(-96,30); y=445+j*36+rng.randrange(-9,10); w=rng.randrange(38,166)
            p.path(rng.choice(['#A4C9C0','#41808C','#CEE2CC']),(x,y),(x+w*.28,y-4,x+w*.54,y),(x+w*.76,y+2,x+w,y-1),(x+w*.6,y+6,x,y),z=.33)
    for x,y,k,c in [(320,508,.87,'#B34435'),(971,504,1.14,'#BE4735'),(1556,469,.58,'#E5AB42')]:sail(p,x,y,k,c)
    return p.plate()

def bank(cam):
    p=Stock(cam,'stage'); rng=random.Random(103)
    for i in range(19):
        p.crown(114*i,757+rng.randint(-18,16),91,rng.randint(45,110),rng.choice(['#45674D','#6B824C','#8A914A']),100+i,1.25)
    p.path('#ADAB58',(-100,763),(280,692,940,761),(1500,798,2060,690),(2060,986),(-100,978),z=1.5)
    p.path('#DCC29C',(-100,864),(600,811,2020,867),(2020,1210),(-100,1210),z=.7)
    for j in range(29):
        x=rng.randrange(0,1920);y=rng.randrange(867,1090)
        p.sprig(x,y,rng.randrange(-22,23),rng.randrange(12,39),rng.randrange(5,13),rng.choice(['#C89053','#B69968','#E7D6AF']),z=.45)
    return p.plate()

def contact(cam,name,patches):
    # Local compression marks, not projections. No light-dependent offset or grading.
    im=cam.surface(); draw=ImageDraw.Draw(im)
    for x,y,w,h,a in patches:
        draw.ellipse([tuple(round(q/cam.aa) for q in cam.xy(u,v)) for u,v in [(x-w,y-h),(x+w,y+h)]],fill=(55,33,30,a))
    im=blur(im,1.65*cam.scale/cam.aa)
    cam.contacts.append((name,im.getchannel('A')))
    return im

def bench(cam):
    p=Stock(cam,'bench',(0,-BENCH_RISE)); iron='#36494A'; edge='#864832'
    lift=BENCH_RISE
    for x in (779,1421):
        p.path(iron,(x-14,555),(x+14,555),(x+21,890+lift),(x-13,890+lift),z=1.6)
        p.path('#263A3E',(x-39,776),(x+26,776),(x+48,919+lift),(x+18,919+lift),(x,810),(x-42,810),z=1.1)
    for j,y in enumerate([567,632,697]):
        p.path(edge,(710,y+6),(1490,y+6),(1490,y+53),(710,y+53),z=1.55)
        p.path(['#CF8D58','#BE784E','#BE784E'][j],(710,y),(1490,y),(1490,y+46),(710,y+46),z=.42)
        p.line('#F2BE7C',2,(712,y+2),(1489,y+2))
        for x in (779,1421):
            p.dot(iron,x,y+23,6.4,6.4,.64);p.dot('#94A097',x-1,y+21,2.7,2.7)
        for x in (970,1230):p.line(edge,2,(x,y),(x,y+46))
        p.line('#A86643',1.4,(817,y+33),(917,y+27,951,y+31))
    p.path(edge,(679,789),(1521,789),(1521,812),(679,812),z=1.44)
    for i in range(3):
        a=710+260*i;b=a+260
        p.path('#E0A666',(a,753),(b-2,753),(b-2+(i-1)*15+15,792),(a+(i-1)*15-15,792),z=.7)
    p.line('#9C573A',3,(698,770),(1503,770));p.line('#F1C084',3,(682,790),(1518,790))
    for x in (733,1467):
        p.path(iron,(x-13,738),(x+12,738),(x+16,FLOOR+lift),(x-13,FLOOR+lift),z=.9)
        p.path('#516262',(x-14,739),(x+12,739),(x+35,759),(x-25,759),z=.68)
    base=contact(cam,'iron',[(x,FLOOR,28,5,92) for x in (733,1467)])
    base.alpha_composite(cam.shadow(p.plate(),12,4,.90,'bench'))
    return base

def foreground(cam):
    p=Stock(cam,'frame');rng=random.Random(27)
    for side in (1,-1):
        def pt(x,y):return (x if side==1 else 1920-x,y)
        def cut(c,*nodes,z=1):p.cut(c,[pt(*v) for v in curve(*nodes)],z)
        for i in range(6):
            x,y=pt(rng.randint(-55,305),rng.randint(7,158)); p.crown(x,y,185,148,['#4A734E','#395F50','#607C4A'][i%3],35+i,2)
        cut('#654033',(32,913),(143,870,139,696),(151,486,111,390),(55,283,-36,231),(-36,185),(82,242,146,318),(177,236,169,87),(226,19),(218,289),(271,186,413,96),(395,139),(294,242,223,376),(192,571,238,766),(251,851,325,901),(196,877),(153,913),z=2.4)
        cut('#895739',(96,883),(172,843,168,659),(165,395),(135,334),(181,370),(187,286),(211,256),(187,574,217,781),(226,849,278,886),(193,859),z=.48)
        cut('#704632',(231,306),(349,176),(486,131),(348,206),z=1.3)
        for i,(u,v,w,h) in enumerate([(-16,27,230,209),(167,25,212,125),(318,2,174,118),(454,-31,152,107),(33,166,114,160),(278,139,93,73)]):
            x,y=pt(u,v+(16 if side<0 else 0));p.crown(x,y,w,h,(['#254F43','#628348','#41694A','#789445','#365C47','#507644'] if side==1 else ['#496C43','#879846','#516D3E','#A8A949','#355B43','#7A9040'])[i],i+55,2.25)
        for i in range(10):
            x,y=pt(rng.randrange(-70,300),rng.randint(846,1050));p.crown(x,y,rng.randint(73,149),rng.randint(74,159),rng.choice(['#496C42','#2D5649','#819341','#6D8342']),i+4,1.86)
        for i in range(25):
            u=rng.randrange(-20,415);x,y=pt(u,1100-rng.randrange(0,86));a=rng.randrange(-140,-32)
            p.sprig(x,y,a if side==1 else 180-a,rng.randint(74,204),rng.randint(47,106),rng.choice(['#30594C','#416E53','#809748','#A6AA4B']),'#C2BC75',1.55)
        for i in range(6):
            u=rng.randrange(274,420); x,y=pt(u,rng.randrange(921,1050))
            for j in range(5):p.sprig(x,y,72*j+13,13,11,'#FFE1A0',z=.34)
            p.dot('#B15F36',x,y,4.4,4.4,.24)
    return p.plate()

class BenchReader(Puppet):
    def seat_fit(self,i,hip,knee,foot):
        # Advance the knees toward the empty seat and let the shins drop back slightly.
        knee=(151+48*i,549-10*i)
        foot=(knee[0]-18+6*i,827-11*i)
        x,y,k=READER
        self.p.cam.joints[str(i)]={key:[round(x-k*u,2),round(y+k*v,2)]
            for key,(u,v) in [('hip',hip),('knee',knee),('sole',foot)]}
        return knee,foot
    def leg(self,i):
        super().leg(i)
        u,v=151+48*i,549-10*i
        self.p.path('#323640',(u-85,v-35),(u+14,v-53,u+36,v-12),
                    (u+28,v+13,u-18,v+10),(u-85,v-14),z=.35)
        self.p.line('#11161C',3,(u-28,v+18),(u-2,v+9,u+30,v+13))
    def torso(self):
        super().torso()
        self.p.path('#15171B',(-67,523),(55,523),(84,533,96,547),
                    (35,534,-54,537),z=.28)

DEFAULT_ACTORS=dict(reader=dict(position=READER,unit=READER[2],angle=48,pose='sit',mood='平静',
                                props=dict(m=(0,0,0,6,0,3,9,2,0))),
                    protagonist=dict(position=(563,256),unit=.741,angle=58,pose='stand',mood='紧张'))

def people(cam, actors=None, only=None):
    """Paint independent moving actors with scale and position in world units.
    only: optional iterable of roles to paint (default: all). Used by the r3 follow
    camera to keep the seated reader on the static set layer while the walker is
    projected through the moving camera."""
    config={k:dict(v) for k,v in DEFAULT_ACTORS.items()}
    if actors:
        for role,over in actors.items():config[role].update(over)
    out=cam.surface()
    for role,cfg in config.items():
        if only is not None and role not in only:continue
        x,y=cfg['position'][:2];unit=cfg['unit'];r=role=='reader'
        p=Stock(cam,role,(x,y),unit)
        p.arm_trace=cam.arm_trace if role=='protagonist' else None
        p.foot_trace=cam.feet if role=='protagonist' else None
        p.bob_trace=cam.bob_trace if role=='protagonist' else None
        p.mirror_x=cfg.get('mirror',r);p.film_grip=cam.film
        cls=BenchReader if r else Puppet
        actor=cls(p,role,cfg['angle'],cfg['pose'],cfg['mood'],True,'auto');actor.bob=0
        actor.back_dir=cfg.get('back_dir',-1 if r else 1 if x<900 else -1) if cam.film else cfg.get('back_dir',1)
        for key,val in cfg.get('props',{}).items():
            if key!='back_dir':setattr(actor,key,val)
        actor.world_x=x; actor.unit=unit
        shows_shadow=cfg.get('cast',True) and actor.show_shadow
        if cfg.get('ground_contact',True):
            if r and not actor.seat_mix:
                out.alpha_composite(contact(cam,'seat',[(x-12,SEAT+1,89,12,110),(x-6,SEAT,67,7,175)]))
            if not r and not actor.seat_mix and not actor.performance:
                out.alpha_composite(contact(cam,'shoes',[(x+8,977,68,7,105),(x+48,962,46,5,70)]))
        if actor.seat_mix:
            p.local_contact_only=True
            actor.draw()
            # Compression stays in place on the bench, while the elevated actor casts from its thighs.
            out.alpha_composite(cam.shadow(p.plate(),11,3.2,.94,role+'_body'))
        else:
            actor.draw()
        if actor.performance:
            if actor.pose=='walk':
                marks=[]
                for shoe in actor.motion['feet'].values():
                    # Capture-driven toe shadow: strength .28 with no toe contact, 1.0 with.
                    if 'toeon' in shoe:
                        tx,ty=shoe['toe']
                        # Same contact geometry; toe-channel strength .28 / 1.0.
                        width=13*shoe['shadow']; height=5*(.35+.65*shoe['shadow'])
                        alpha=round(110*shoe['shadow']);ty+=1.5*(shoe['shadow']-.28)
                    else:
                        if shoe['stage']=='swing':continue
                        tx,ty=shoe['toe']; length=shoe['d']+23
                        width=12+(length/2-12)*max(0,1-shoe['pitch']/10);alpha=110
                    marks.append((tx-width,ty-1,width,5,alpha))
            else:
                marks=[(x+unit*(v[0]+24),y+unit*v[1]-2,46,6,105) for v in cam.feet.values() if not v[2]]
            out.alpha_composite(contact(cam,'shoes',marks))
        if not actor.seat_mix and shows_shadow:
            out.alpha_composite(cam.shadow(p.plate(),11,3.4,.92,role))
        if r and actor.seat_mix:
            # Compression stays anchored to the bench, not to the moving cut-out.
            marks=cam.surface()
            for mx,my,w,h,a in [(x-18,SEAT+1,77,11,100),(x-22,SEAT,62,7,170)]:
                tmp=Image.new('RGBA',(max(1,round(2*w*cam.scale/cam.aa)),max(1,round(2*h*cam.scale/cam.aa))),(55,33,30,a))
                tmp=tmp.filter(ImageFilter.GaussianBlur(1.2*cam.scale/cam.aa))
                marks.alpha_composite(tmp,tuple(round(q/cam.aa)-tmp.width//2 for q in cam.xy(mx,my)))
            out.alpha_composite(marks)
    return out

def grain(im,seed=931):
    a=np.array(im);w,h=im.size; rng=np.random.default_rng(seed)
    noise=rng.normal(0,4.1,(h,w)).astype('f')
    for x,y,sigma in [(5,4,2.3),(15,3,1.3),(20,16,1.5)]:
        mat=rng.normal(0,sigma,(h//y+1,w//x+1)).astype('f')
        noise+=np.asarray(Image.fromarray(mat).resize(im.size,Image.Resampling.BICUBIC))
    a[:,:,:3]=np.clip(a[:,:,:3].astype('f')+noise.round()[:,:,None],0,255)
    a[a[:,:,3]==0,:3]=0
    return Image.fromarray(a)

def wash(im,c,weight):
    t=Image.new('RGBA',im.size,c)
    t.putalpha(im.getchannel('A'));return Image.blend(im,t,weight)

def optics(cam,mood,actors,mist=0.):
    out=cam.surface()
    if mood=='clear' or mist<=0:return out
    w,h=cam.size; y,x=np.ogrid[:h,:w];x=x.astype('f')/w;y=y.astype('f')/h
    def veil(c,amount):
        layer=Image.new('RGBA',cam.size,c)
        layer.putalpha(Image.fromarray(np.uint8(255*np.clip(amount,0,1))))
        out.alpha_composite(layer)
    if mood=='mist':
        belt=np.exp(-((y-.44-.04*np.sin(x*10))/.25)**2)
        veil('#E1F4F5',(.04+.16*belt+.07*np.exp(-((y-.89+.04*np.cos(9*x))/.1)**2))*mist)
    else:
        vx,vy=cam.lamp[:2]
        sx,sy=.5-.34*vx,.5-.38*vy
        d2=((x-sx)*1.24)**2+(y-sy)**2
        edge=np.maximum(abs(x-.5)*2,abs(y-.5)*2)
        veil('#FF812E',mist*(np.maximum(0,.285*edge**3-.045)+np.maximum(0,.16*np.exp(-d2/.28)-.035)))
        veil('#FFDA72',mist*.22*np.exp(-d2/.073))
        for u,v in [(sx+.12*vx,sy+.14*vy),(sx+.32*vx,sy+.27*vy)]:
            veil('#FFE4A1',mist*.065*np.exp(-((x-u)/.09)**2-((y-v)/.047)**2))
        solid=actors.getchannel('A').point(lambda a:255 if a>225 else 0)
        shift=max(1,round(3.5*cam.scale/cam.aa))
        away=Image.new('L',cam.size);away.paste(solid,(vx*shift,vy*shift))
        rim=ImageChops.subtract(solid,away).filter(ImageFilter.GaussianBlur(.45))
        veil('#FFE7A1',np.asarray(rim,dtype='f')*(mist*.32/255))
    return out

def defocus(im,layer,radius):
    return blur(im,DEPTH[layer]*radius)

def paint(cam,actors=None):
    stage=bank(cam);stage.alpha_composite(bench(cam))
    return dict(far=horizon(cam),lake=water(cam),stage=stage,frame=foreground(cam),people=people(cam,actors))

def paint_environment(cam):
    stage=bank(cam);base=bench(cam)
    cam.contacts=[]
    stage.alpha_composite(base)
    return dict(far=horizon(cam),lake=water(cam),stage=stage,frame=foreground(cam))

def prepare_environment(cam,planes):
    """Grade/blur the cached set once. Every moving cut-out still goes through develop."""
    bg=cam.surface()
    for key in ('far','lake','stage','frame'):
        bg.alpha_composite(planes[key])
    return grain(tint(bg,cam.lamp[4]))

def develop(cam,planes,radius=0,mood='clear',mist=None,strength=1.0):
    if mood not in MOODS or radius<0 or (mist is not None and not 0<=mist<=1) or not 0<=strength<=1:
        raise ValueError('Invalid atmosphere or blur')
    if mist is not None and mood in ('clear','dusk'):mood='mist'
    amount=strength
    if mood=='mist' and mist is not None:amount*=mist
    if mood=='mist' and amount<=0:amount=0.
    if mood!='mist':mist=None
    bg=cam.surface()
    for key in ('far','lake','stage','frame'):
        im=defocus(planes[key],key,radius)
        if mood=='mist' and key in ('far','lake') and amount>0:
            gray=im.convert('L').convert('RGBA'); gray.putalpha(im.getchannel('A'))
            im=Image.blend(im,gray,(.65 if key=='far' else .32)*amount)
            im=wash(im,'#CDE9ED',(.54 if key=='far' else .30)*amount)
        bg.alpha_composite(im)
    bg=grain(tint(bg,cam.lamp[4])); char=grain(tint(planes['people'],cam.lamp[4]),232)
    if mood=='mist' and amount>0:
        m=Image.new('RGBA',cam.size,'#E1F4F5')
        w,h=cam.size; yy,xx=np.ogrid[:h,:w];xx=xx.astype('f')/w;yy=yy.astype('f')/h
        a=.04+.16*np.exp(-((yy-.44-.04*np.sin(xx*10))/.25)**2)+.07*np.exp(-((yy-.89+.04*np.cos(9*xx))/.1)**2)
        m.putalpha(Image.fromarray(np.uint8(255*np.clip(a*amount,0,1))))
    else:m=None
    fx=optics(cam,mood if amount>0 else 'clear',char,amount)
    if m is not None:fx.alpha_composite(m)
    comp=Image.alpha_composite(Image.alpha_composite(bg,char),fx)
    return dict(bg=bg,char=char,fx=fx,composite=comp)

def render_scene(shot='wide',light='ul',radius=0,mood='clear',*,size=SIZE,aa=2):
    """Return bg, char, fx and composite as same-size RGBA images."""
    cam=Camera(shot,light,size,aa)
    return develop(cam,paint(cam),radius,mood)
