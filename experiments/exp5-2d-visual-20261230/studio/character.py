"""Original cut-paper puppets. Units: 150 per head; positive yaw faces right."""
from math import sin, cos, pi, radians, hypot, atan2
from PIL import Image, ImageDraw, ImageFilter
import numpy as np

Y,L,D='#F6BB1F','#FBD358','#C79414'
RED,LINE='#B73F38','#902121'
BAG,EDGE='#863633','#5C1E25'
GREEN='#8C9071'
FRAME='#17151A'
PAPER='#FCFAF5'
ROLES=('protagonist','reader')
POSES=('stand','walk','sit')
BINDINGS={'protagonist':'pack','reader':'book'}
# brow lift, inner lift, asymmetry, eye aperture, gaze x/y, mouth half-width, curve, opening
MOODS={
 '平静':(0,0,0,7,0,0,10,3,0), '好奇':(5,-1,5,8,2,-2,5,1,3),
 '紧张':(1,5,1,6,-3,1,11,-2,2), '惊讶':(10,0,0,11,0,0,7,0,10),
 '害怕':(6,7,0,10,-3,0,11,-5,6), '悲伤':(-2,7,0,4,0,2,10,-5,0),
 '坚定':(-3,-6,0,5,1,0,11,0,0), '放松':(1,0,0,0,0,0,14,7,0)}

def curve(*nodes):
    """Pairs are corners, four-tuples are quadratic control/end points."""
    out=[]
    for n in nodes:
        if len(n)==2: out.append(n); continue
        x,y=out[-1]; a,b,c,d=n
        for i in range(1,17):
            t=i/16; u=1-t
            out.append((x*u*u+2*a*u*t+c*t*t,y*u*u+2*b*u*t+d*t*t))
    return out

def oval(x,y,w,h):
    return [(x+w*cos(i*pi/32),y+h*sin(i*pi/32)) for i in range(64)]

def local(a,b):
    x,y=a; dx,dy=b[0]-x,b[1]-y; length=hypot(dx,dy) or .001
    return lambda u,v:(x+(dy*u+dx*v)/length,y+(dy*v-dx*u)/length),length

def span01(t,a,b):
    return max(0.,min(1.,(t-a)/(b-a)))

class Stack:
    def __init__(self,size,scale,cx,top,bg,audit):
        self.im=Image.new('RGBA',size,bg or (0,0,0,0)); self.s=scale
        self.cx=cx; self.top=top; self.layers=[]; self.audit=audit
        self.twist=0; self.lean=0; self.roll=0; self.chest_turn=0; self.body_dx=0; self.body_dy=0; self.data_dx=0; self.data_dy=0; self.rigid_head=False;self.back_dir=1;self.motion_anchor=None
        self.head_dx=0; self.head_dy=0; self.pitch=0
        if audit is not None: self.ids=Image.new('L',size)
    def cast(self,mask,k,z):
        """Default S2 lighting. A scene stack may supply its own light rig."""
        dx=dy=max(1,round(4*k*z)); blur=2.15*k*z
        shade=mask.filter(ImageFilter.GaussianBlur(blur)).point(lambda v:round(v*.16))
        sh=Image.new('RGBA',mask.size,(42,19,12)); sh.putalpha(shade)
        return sh,dx,dy
    def project(self,x,y,integer=True):
        if not self.rigid_head:
            weight=max(0,min(1,(y-145)/70))
            y+=self.twist*x*weight*max(-1,min(1,(357-y)/136))
            x+=self.lean*max(0,min(1,(500-y)/310))
            # Turning the chest toward the bench: the upper jacket swings sideways (zipper and
            # bag strap tilt) and the shoulder line banks one side up / one down over the hips.
            x+=self.chest_turn*max(0.,min(1.,(455.-y)/250.))
            y+=self.roll*(x/100.)*max(0.,min(1.,(470.-y)/170.))
        else:
            if self.pitch:
                c,s=cos(self.pitch),sin(self.pitch)
                x,y=c*x-s*(y-158),158+s*x+c*(y-158)
            x+=self.lean+self.head_dx+self.chest_turn+self.data_dx
            y+=self.head_dy
        x+=self.data_dx
        y+=self.data_dy
        hold=max(0.,min(1.,(690-y)/155))
        x+=self.body_dx*hold; y+=self.body_dy*hold
        x=self.back_dir*x
        if getattr(self,'mirror_x',False):x=-x
        px,py=self.cx+x*self.s,self.top+y*self.s
        return (round(px),round(py)) if integer else (px,py)
    def cut(self,color,pts,z=1,*,stroke=0,stripes=False,tag=0,hole=None):
        def proj(path):
            return [self.project(x,y) for x,y in path]
        p=proj(pts); xs,ys=zip(*p); k=self.s
        pen=max(1,round(stroke*k)); pad=pen+int(10*k*z)+3
        x,y=min(xs)-pad,min(ys)-pad; w,h=max(xs)-x+pad+1,max(ys)-y+pad+1
        if x>=self.im.width or y>=self.im.height or x+w<0 or y+h<0:return
        mask=Image.new('L',(w,h)); dr=ImageDraw.Draw(mask)
        q=[(a-x,b-y) for a,b in p]
        if stroke: dr.line(q,255,pen,joint='curve')
        else: dr.polygon(q,255)
        if hole: dr.polygon([(a-x,b-y) for a,b in proj(hole)],0)
        if z and not getattr(self,'local_contact_only',False):
            sh,dx,dy=self.cast(mask,k,z)
            self.im.alpha_composite(sh,(x+dx,y+dy)); self.layers.append((color,dx,dy))
        if stripes:
            tile=Image.new('RGBA',mask.size,color); d=ImageDraw.Draw(tile)
            if isinstance(stripes,tuple):
                T,length=stripes
                for j in range(-28,int(length)+22,14):
                    d.line([(a-x,b-y) for a,b in proj([T(-58,j),T(58,j)])],LINE,max(1,round(k*2)))
            else:
                for j in range(182,520,14):
                    d.line([(a-x,b-y) for a,b in proj([(-120,j),(120,j)])],LINE,max(1,round(k*2)))
            color=tile
        self.im.paste(color,(x,y,x+w,y+h),mask)
        if self.audit is not None:self.ids.paste(tag,(x,y,x+w,y+h),mask)
        if self.motion_anchor is not None:self.motion_anchor(x,y,x+w,y+h,mask)
    def path(self,c,*nodes,**kw):self.cut(c,curve(*nodes),**kw)
    def line(self,c,width,*nodes,z=0,tag=0):self.cut(c,curve(*nodes),z,stroke=width,tag=tag)
    def dot(self,c,x,y,w,h,z=0,tag=0):self.cut(c,oval(x,y,w,h),z,tag=tag)
    def finish(self,size,seed):
        im=self.im.resize(size,Image.Resampling.LANCZOS)
        a=np.array(im); w,h=size; rng=np.random.default_rng(seed)
        noise=rng.normal(0,3.6,(h,w)).astype('f')
        for m,n in [(4,3),(14,8),(2,10)]:
            g=rng.normal(0,2,(h//m+1,w//n+1)).astype('f')
            noise+=np.asarray(Image.fromarray(g).resize(size,Image.Resampling.BICUBIC))
        a[:,:,:3]=np.clip(a[:,:,:3].astype('f')+(noise*np.where(a[:,:,0]>249,.43,.82)).round()[:,:,None],0,255)
        if self.audit is not None:
            ids=np.array(self.ids.resize(size,Image.Resampling.NEAREST))
            ink=np.max(abs(a[:,:,:3].astype(int)-[23,21,26]),axis=2)<=22
            self.audit.update(scale=self.s/2,contact=[int((ids==j).sum()) for j in range(4,10)],
                              layers=len(self.layers),offsets=sorted(set((x/2,y/2) for _,x,y in self.layers)), 
                              glass_pixels=[int(((ids==i)&ink).sum()) for i in (1,2,3)])
        return Image.fromarray(a)

class Puppet:
    def __init__(self,stack,role,angle,pose,mood,prop,gesture):
        self.p=stack; self.r=role=='reader'; self.a=angle; self.pose=pose
        self.m=tuple(mood) if isinstance(mood,(tuple,list)) else MOODS[mood]
        self.prop=BINDINGS[role] if prop else None; self.g=gesture; self.s=sin(radians(angle)); self.c=cos(radians(angle))
        self.f=abs(self.c); self.back=angle>90
        self.skin,self.hair,self.pants,self.cloth=('#E7D7C1','#23282E','#1A1D20',RED) if self.r else ('#E4DBBF','#8B6141','#1D1E29',Y)
        self.back_dir=1; self.show_shadow=True; self.seat_mix=0.;self.arm_reach=0.
        self.knee_mix=0.;self.sole_focus=0.;self.cloth_rise=0.
        self.gait_phase=None;self.gait_amp=1.;self.stride=40.;self.reach=0.;self.offer=0.;self.lean_extra=0.
        self.head_turn=0.; self.head_drop=0.; self.grip=0.; self.weight_x=0.; self.weight_y=0.; self.walk_shift=0.
        self.knee_bend=0.; self.shoulder_pull=0.; self.strap_taut=0.; self.gaze_x=0.
        self.torso_roll=0.
        self.open_eye=0.
        self.legacy_face=False
        self.strap_hand=0.; self.arm_trace=None; self.foot_trace=None; self.bob_trace=None
        self.performance=False; self.chest_turn=0.; self.unit=1.; self.world_x=0.
        self.plants_plus=None; self.plants_minus=None

        # offer: shoulder-driven reach toward the bench; its last value stays short of the seat.
    def mix(self,*v):
        i=min(3,int(self.a//45)); t=self.a/45-i
        return v[i]*(1-t)+v[i+1]*t
    def head(self):
        """Draw the head at a yaw/pitch offset while neck, torso and feet keep the body yaw.
        The eyes stay as wide as the expression track asks: looking at the seat is a head turn
        plus a gaze path, never closed/sleepy lids.
        """
        if not self.head_turn and not self.head_drop and not self.gaze_x: return self._head()
        saved=(self.a,self.s,self.c,self.f,self.back,self.p.head_dy,self.p.head_dx,self.m)
        self.a=max(0.,min(88.,self.a+self.head_turn))
        self.s=sin(radians(self.a));self.c=cos(radians(self.a));self.f=abs(self.c)
        self.back=self.a>90
        self.m=(*self.m[:3],max(self.m[3],7+0.8*self.gaze_x),self.gaze_x,
                min(4.2,self.gaze_x),*self.m[6:])
        self.p.pitch=radians(self.head_drop*1.45)
        self.p.head_dy=self.head_drop*.55
        self.p.head_dx=0.
        try:
            self._head()
            tr=getattr(self.p,'bob_trace',None)
            if tr is not None:
                tr.append(dict(head=list(self.p.project(0,65,integer=False))))
        finally:
            self.p.pitch=0
            self.a,self.s,self.c,self.f,self.back,self.p.head_dy,self.p.head_dx,self.m=saved
    def _head(self):
        p,r,s,c,k,h=self.p,self.r,self.s,self.c,self.skin,self.hair
        dark='#181D23' if r else '#69452F'; ink='#39261F' if not r else '#262128'
        M=self.mix; x=M(0,14,23,12,0); chin=M(0,26,46,25,0)
        if not r:
            p.path(dark,(-68,70),(-65,0,0,1),(62,-4,67,59),(70-55*s,105,80-58*s,130),(87-55*s,162,61-50*s,174),(70-53*s,159,67-50*s,147),(58-53*s,181,33-50*s,181),(-5-33*s,153,-47,180),(-73,175,-81,147),(-70,159),(-90,133,-76,105),(-69,88,-68,70))
        else:p.dot(dark,-3*s,65,67,63,1)
        if not self.back and not r:
            if self.legacy_face:
                p.path(k,(-23+10*s,111),(23+10*s,116),(29+10*s,174),(10+10*s,196,-29+10*s,174),z=0)
            else:
                # Anchor the throat to the collar, not to the rotating chin. Re-cut this
                # portion above the rear hair so a dark gap cannot split the neck in two.
                rigid=p.rigid_head; p.rigid_head=False
                try:
                    n=10*s
                    p.path('#CEB698',(-12+n,95),(24+n,109),(28+n,168),
                           (27+n,183,n,184),(-26+n,181,-26+n,167),(-24+n,116,-12+n,95),z=0)
                finally:p.rigid_head=rigid
        if self.a<135:
            right=M(53 if r else 58,61,67,52,45); left=M(-53,-44,-16,-30,-44) if r else M(-58,-45,-16,-30,-44)
            if self.legacy_face:
                p.path(k,(left,62),(left,12,x,15),(right,14,right,69),(right,99,right-5,112),
                       (right-(12 if r else 6),132,chin+10,147),(chin,153,chin-11,147),
                       (left+5,129 if r else 135,left+2,98),(left,62))
            else:
                # The ramus drops from the lobule, then turns under the cheek towards the chin.
                nod=min(1.,max(0.,self.head_drop/19))
                root=M(-54,-37,-3,33,56)
                jaw=(root+8+5*nod,121-2*nod)
                if self.performance:
                    # One yaw interpolation and one rigid pitch for pinna, gonion and chin.
                    ear_x=M(-56,-39,-5,31,-57)
                    base=ear_x+4
                    jx=base+4-2*nod; jy=121+2*nod
                    chin_x=chin-9
                    # Thin occlusion lip below the mandible, behind the cheek, over the throat.
                    p.path('#B49679',(base,101),(jx-3,jy-1,jx+2,jy+5),
                           (jx+9,jy+12,chin_x,148),(chin,153,chin+7,147),
                           (jx+10,jy-2),(base,101),z=0)
                    p.path(k,(left,62),(left,12,x,15),(right,14,right,69),(right,99,right-5,112),
                           (right-6,132,chin+9,146),(chin+2,152,chin_x,146),
                           (jx+9,jy+8,jx+3,jy+4),(jx,jy+2,jx,jy-2),
                           (base+1,110,base,102),(left+2,92),(left,62))
                    p.path('#DDC6A7',(base,102),(jx,jy-2),(jx,jy+2,jx+3,jy+4),
                           (jx+9,jy+8,chin_x,146),(jx+12,jy+2,jx+6,jy-3),(base,102),z=0)
                else:
                    p.path(k,(left,62),(left,12,x,15),(right,14,right,69),(right,99,right-5,112),
                           (right-(12 if r else 6),132,chin+9,146),(chin+2,152,chin-9,146),
                           (jaw[0]+5,126),jaw,(root+2,105),(left+2,92),(left,62))
                    p.path('#D9C3A4',(root+2,105),jaw,(jaw[0]+5,126),(chin-9,146),
                           (jaw[0]+10,121),(root+2,105),z=0)
        def pinna(ex,side):
            # A narrow attachment, flared upper rim and rounded lobe. No inner spiral.
            def pt(u,v):return ex+side*u,v
            def segment(a,b,c,d):return (*pt(a,b),*pt(c,d))
            if self.performance and side<0:
                p.path('#DFC4A5',pt(-6,84),segment(-3,74,7,76),segment(17,77,15,87),
                       segment(14,93,8,96),segment(5,97,6,101),segment(7,107,2,107),
                       segment(-3,108,-5,103),segment(-8,100,-7,96),pt(-6,84),z=.14)
                p.path('#C7A587',pt(-3,85),segment(4,79,9,84),segment(12,89,5,93),
                       pt(2,95),segment(4,87,-3,85),z=0)
                p.path('#E7D0AF',pt(-4,98),segment(1,103,4,100),segment(4,107,-2,105),pt(-4,98),z=0)
            else:
                p.path(k,pt(-6,85),segment(-3,72,8,76),segment(17,79,13,91),
                       segment(9,99,8,104),segment(5,112,-2,106),pt(-5,100),z=.32)
                p.path('#D4B798',pt(-3,85),segment(2,79,7,83),segment(10,87,4,95),
                       pt(1,99),segment(3,88,-3,85),z=0)
            p.path(dark if r else h,pt(-6,58),segment(6,55,10,65),segment(12,74,5,79),
                   segment(-2,79,-4,84),segment(-3,70,-6,58),z=.24)
        ears=[]
        for side in (-1,1):
            if side==1 and 49<self.a<136:continue
            ex=M(-56,-39,-5,31, -57) if side<0 else M(56,57,60,57,57)
            if self.back:ex=M(-56,-39,-5,32,57) if side<0 else -57
            ears.append(ex)
            if self.legacy_face:
                p.dot(k,ex,91,11,16,.48)
                p.path('#C38C73',(ex-6,92),(ex-6,78,ex+4,87),(ex-3,87,ex,98),(ex-6,92),z=0)
            else:pinna(ex,side)
        # Behind the part: the rear silhouette occludes the far cheek as yaw increases.
        if self.back:
            edge=M(0,0,-4,42,56)
            if r:
                p.path(h,(-62,80),(-79,23,-33,11),(-16,-7,12,5),(43,0,58,28),(73,47,edge,79),(edge-8,74),(edge-10,105,edge-23,129),(edge-27,121),(10,138),(4,131),(-20,136),(-23,126),(-34,132),(-51,111,-52,78))
            else:
                p.path(h,(-66,66),(-65,-2,-1,1),(63,-5,edge+8,64),(edge+7,109,edge+20,133),(edge+23,158,edge+2,173),(edge+9,159,edge+6,145),(edge,175,26,180),(32,167,29,148),(22,180,10,180),(-30,183,-51,175),(-60,162,-59,140),(-66,162,-55,174),(-87,159,-79,128),(-69,101,-66,66))
            if r and self.a>=135:
                for ex in ears:
                    sign=1 if ex>0 else -1
                    if self.legacy_face:
                        p.dot(k,ex+sign*3,92,12,17,.24)
                        p.line('#C38C73',2.4,(ex+sign*7,96),(ex+sign*10,84,ex-sign*2,89))
                    else:pinna(ex+sign*3,sign)
                    hook=[(ex+sign*15,78),(ex+sign*3,80),(ex-sign*11,80,ex-sign*10,96),(ex-sign*7,104)]
                    p.line('#BD9D7C',7,*hook,z=.15)
                    p.line(FRAME,4.5,*hook,z=.16,tag=3)
            if self.a>=135:return
            if self.a>107:
                ex=ears[0]
                if self.legacy_face:
                    p.dot(k,ex,91,10,15,.45)
                    p.line('#C38C73',3,(ex-5,92),(ex,80,ex+5,89))
                else:pinna(ex,-1)
                if self.a<122:
                    p.line(ink,2.3,(53,85),(57,78,61,84),z=.15)
                    p.dot(ink,58,85,2.7,4.1)
                    p.path(k,(62,91),(69,103),(59,106),z=.4)
                    if r:p.cut(FRAME,oval(59,85,6,17),.32,hole=oval(59,85,3,14),tag=1)
                if r:p.line(FRAME,3,(ex-6,83),(ex+10,80),(55,84),z=.23,tag=3)
                return
        if not self.back:
            if r:
                b=47-43*s**2
                p.path(dark,(-63,68),(-54,43),(-b+6,52),(-b,88),(-b-5,80),(-b-9,62),(-63,68))
            else:
                e=M(-58,-44,-12,-40,-58)
                p.path(h,(-66,54),(-52,19,e+9,38),(e,66,e-7,84),(e-21,151,e+9,179),(e-16,177,e-23,152),(-68,171),(-88,158,-76,117),(-66,82,-66,54))
        lift,tilt,asym,ap,gx,gy,mw,bend,opening=self.m
        eyes=[]
        for side in (-1,1):
            if side>0 and self.a>=68:continue
            ex=M(-21,0,45,65,65) if side<0 else M(21,40,66,65,65)
            scale=M(1,1,.63,.1,0) if side<0 else max(.1,1-self.a**2/4900)
            if self.back: ex=45+(self.a-90)*.44
            ey=85; eyes.append((ex,scale))
            if not r:p.dot('#DBA18A',ex+side*9*scale,105,10*scale,6)
            if r:p.dot('#F7EEDB',ex,ey,17*scale,17,.28)
            u=ex-side*12*scale; v=ex+side*13*scale; by=ey-(23 if r else 19)-lift+side*asym
            p.path(ink,(u,by-tilt),(ex,by-5,v,by+tilt*.58),(ex,by-1,u,by-tilt+(5 if r else 3)),z=.18)
            emphasis=self.open_eye if side<0 else 0.
            w=11*scale+5*emphasis
            ap_eye=ap+.9*emphasis
            if emphasis:
                p.dot('#A77355',ex,ey,w+.85*emphasis,ap_eye+.85*emphasis)
            if ap:
                p.dot('#FFF7E8',ex,ey,w,ap_eye)
                ix=ex+scale*(gx+(1.6 if s>.5 else 0)); iy=ey+gy+(1 if r and self.prop and ap==7 else 0)
                rad=4.4 if ap>9 else 5.8
                if self.performance and self.head_turn:
                    ix=ex+scale*(.9+.77*gx); iy=ey+.77*gy; rad=5.6
                p.dot(ink,ix,iy,rad*scale+2.5*emphasis,min(rad,ap+.2)+emphasis,.14)
                p.dot('#FFF9EB',ix-1.6*scale,iy-2,1.4*scale,1.4)
                p.line(ink,2.1,(ex-w-1,ey),(ex,ey-ap_eye*1.95,ex+w+1,ey),z=.12)
            else:p.line(ink,2.6,(ex-w,ey+1),(ex,ey-7,ex+w,ey+1),z=.15)
        nx=M(0,26,65,63,60); tip=nx+5+7*s
        p.path(k,(nx-2,89),(tip,105),(nx-4,108),z=.54)
        p.path('#C58970',(nx-4,108),(tip,105),(nx+1,110),z=0)
        mx=M(0,25,55,58,58); mw*=1-.43*s**3; yy=123-bend*.33
        if opening:
            p.path('#5E3029',(mx-mw,yy),(mx,yy+bend*2-opening*2,mx+mw,yy),(mx,yy+bend*2+opening*2,mx-mw,yy),z=.23)
            if opening>=6:p.path('#D88979',(mx-mw*.64,yy+bend+opening*.55),(mx,yy+bend+opening*.16,mx+mw*.64,yy+bend+opening*.55),(mx,yy+bend+opening*1.4,mx-mw*.64,yy+bend+opening*.55),z=0)
        else:p.line('#6F4031',2.2,(mx-mw,yy),(mx,yy+2*bend,mx+mw,yy),z=.16)
        if r:
            for i,(ex,scale) in enumerate(eyes):
                w=18*scale
                p.cut(FRAME,oval(ex,85,w,18),.38,hole=oval(ex,85,max(.5,w-3.1),14.9),tag=i+1)
            if len(eyes)==2:
                a,t=eyes[0]; b,u=eyes[1]
                p.line(FRAME,3,(a+17*t,84),((a+b)/2,77,b-17*u,84),z=.25,tag=3)
                if self.a<45:p.line(FRAME,3,(b+17*u,83),(60,79),tag=3)
            p.line(FRAME,3.4,(ears[0],79),(eyes[0][0]-17*eyes[0][1],84),z=.27,tag=3)
        if self.back:return
        part=15+40*s
        if r:
            p.path(h,(-67,70),(-65,49),(-76,54),(-72,32,-55,23),(-66,22,-71,12),(-45,19,-32,8),(-12,-4,5,4),(-3,0),(22,-2,31,11),(46,8,58,25),(65,35,76,34),(72,42,65,44),(72,52,70,66),(part+3,54,part,31),(part-4,47,part-24,52),(part-20,41),(part-36,53,part-51,54),(part-42,44),(-41,62,-56,63),(-53,55),(-67,70))
            p.path(dark,(-67,49),(-45,44,-27,28),(-39,45,-54,49),z=.32)
        else:
            p.path(h,(-67,70),(-69,19,-30,8),(-5,-7,part,8),(69,19,66,66),(part+6,48,part,24),(part-7,41,part-26,47),(part-18,35),(part-43,59,-55+42*s,71),(-60+32*s,64),(-67,70))
            p.path(h,(-66,73),(-60,29,-24,15),(-37,46,-66,73),z=.4)
    def leg(self,i):
        p,s,f,r=self.p,self.s,self.f,self.r
        sit=self.pose=='sit'; walk=self.pose=='walk'; hip=488+30*r
        x=i*(43*f+8*s)
        # The knees flex toward the next seat while the planted soles stay where they are.
        y=hip
        depth=(1-i)*.5*s
        if sit:
            knee=(i*(54*f+10*s)+180*s,y+33+35*f+depth*13)
            foot=(knee[0]+(23-16*i)*s+i*6*f,780+52*r-15*s*(i+1))
        elif walk:
            if self.gait_phase is not None:
                from gait import draw_leg
                return draw_leg(self,i)
            else:
                knee=(x+i*6+(89 if i>0 else -30)*s,y+209+i*16*f)
                foot=(x+i*(9*f+133*s),975+75*r-(36+24*f if i<0 else 0))
            if r and self.prop:y-=i*(6+4*f)  # Lift the loaded hip without tilting the soles.
        else:
            kb=self.knee_bend
            knee=(x+i*6+kb*(158 if i>0 else 114),y+216-18*kb-16*s*i)
            foot=(i*28/.741,975-21*(i>0)) if self.performance else (knee[0],975+75*r-13*s*(i+1))
            if self.performance:p.foot_trace[i]=[*foot,0.,x,*knee,self.world_x,hip]
        if self.performance:
            p.bob_trace.append(dict(side=i,hip=p.project(x,y,False),knee=p.project(*knee,False),ankle=p.project(foot[0],foot[1]-65,False)))
            s=sin(radians(53))
        if hasattr(self,'seat_fit') and sit:
            knee,foot=self.seat_fit(i,(x,y),knee,foot)
        X,H=foot; shoe='#86563D' if r else '#F1F0EB'; sole='#493125' if r else '#D3D1CA'
        p.path(self.skin,(X-18,H-91),(X+18,H-91),(X+16,H-27),(X-18,H-28))
        toe=X+34+77*s-(19*s if i>0 else 0); heel=X-32
        p.path(sole,(heel,H-22),(toe,H-19),(toe,H-5),(toe-5,H,heel,H),z=.48)
        p.path(shoe,(heel,H-15),(heel,H-48),(X-27,H-53),(X-10,H-38,X+12,H-52),(X+22,H-55),(X+24+33*s,H-32),(toe,H-32,toe,H-15),(toe-4,H-9,heel,H-11))
        if not self.back:
            for j in range(3):
                a=X+s*(22+j*9); b=H-43+j*6
                p.line(sole,2,(a-13+6*s,b),(a,b-3,a+13-6*s,b-3*s))
        else:p.line(sole,3,(heel+4,H-32),(X+29,H-32))
        dark='#12151C'; col=self.pants
        def panel(a,b,u,v,extra):
            T,l=local(a,b)
            p.cut(col,[T(x,y) for x,y in curve((-u,0),(-u-4,l*.35,-v-3,l*.75),(-v,l+extra),(v,l+extra),(v+2,l*.6,u,0),(0,-u*1.65,-u,0))])
            p.cut(dark,[T(v-6,l+extra),T(v,l+extra),T(u,0),T(v-8,l*.6)],0)
        if sit and self.back and s<.47:
            # The knees are beyond the far lip; only the lower legs show below it.
            panel((knee[0],hip+85),(X,H-65),35,32,0)
            return
        if sit:
            panel(knee,(X,H-65),38,32,0)
            u,v=knee
            p.path('#292B37' if not r else '#25282B',(x-47,y-18),(x-39,y-42,x+38,y-30),
                   (u+49,v-48,u+42,v+1),(u+40,v+34,u+12,v+36),
                   (u-28,v+37,u-42,v+13),(x-57,y+61,x-47,y-18),z=.62)
            p.path(col,(x-44,y-13),(x+24,y-25),(u+31,v-43,u+40,v-6),
                   (u+25,v+15,u-37,v+8),(x-40,y+35),z=.24)
            if self.seat_mix:
                p.path('#2D3035' if not r else '#2B3032',(x-47,y-23),(u+45,v-54),
                       (u+58,v+20,u+13,v+45),(x+1,y+28,x-58,y+21),z=.2)
                p.line('#41454A',2,(x+20,y-26),(u+4,v-50,u+37,v+2))
                p.line(dark,2,(x-22,y+31),(u-15,v+34,u+20,v+32))
            p.line(dark,2.5,(u-33,v+10),(u,v+17,u+33,v+4))
            p.line(dark,2,(u-26,v+26),(u+2,v+20))
        else:
            panel((x,y),knee,48,38,20)
            panel(knee,(X,H-65),38,32,0)
            p.line(dark,2,(knee[0]-28,knee[1]+5),(knee[0]-6,knee[1]-4,knee[0]+14,knee[1]+4))
    def pack(self):
        p,s,f=self.p,self.s,self.f
        x=-97*s; w=87*f+43*s; a=x-w; b=x+w; mid=x-18*s
        if not self.back:
            for sign in (-1,1):
                if sign>0 and s>.25:continue
                u=sign*94*f-75*s
                p.path(EDGE,(u-14,353),(u+13,350),(u+15,426),(u-15,426),z=.45)
        p.line(EDGE,11,(x-22,235),(x-26,188,x+22,208),(x+26,215,x+23,241),z=.75)
        p.path(EDGE,(a,291),(a,222,x,222),(b,222,b,294),(b,424),(b,451,b-26,451),(a+24,451),(a,451,a,426))
        b-=18*s
        p.path(BAG,(a,304),(a,231,mid,231),(b,231,b,298),(b,420),(b,441,b-17,441),(a+16,441),(a,439,a,420))
        p.path('#924D39',(a+10,302),(a+12,241,mid,241),(b-6,241,b-6,302),(b-6,310),(b-11,249,mid,249),(a+18,249,a+10,310),z=.25)
        a+=12*f-6*s; b-=12*f+25*s
        p.path(BAG,(a,334),(b,334),(b,407),(b,423,b-13,423),(a+11,423),(a,423,a,409))
        p.path('#924D39',(a-2,325),(b+1,325),(b+2,358),(a-2,358))
        p.line(EDGE,3,(a,358),(b,358))
    def torso(self):
        p,r,s,f=self.p,self.r,self.s,self.f; w=93-24*s*s; hem=493+31*r
        if not r:p.path(D,(-w-8,184),(-84,132,-8,143),(64,127,w+4,196),(w,247),(-w,248))
        p.path(self.cloth,(-w,224),(-w,179,-36,171),(31,168),(w,180,w,216),(w+6*s,285),(w-7,355,w+5,hem-37),(w+11,hem-9,w,hem),(-w,hem),(-w-11,hem-11,-w-6,hem-36),(-w+4,332,-w,224),stripes=r)
        p.path(RED if r else Y,(-w,hem-24),(w,hem-24),(w-1,hem),(-w,hem))
        if r:
            for j in range(int(-w+3),int(w),7):p.line(LINE,1.6,(j,hem-23),(j,hem-1))
        else:p.line(D,2,(-w,hem-2),(w,hem-2))
        n=10*s
        neck=self.skin if self.legacy_face else ('#D1B799' if r else '#CEB698')
        p.path(neck,(-25+n,113),(26+n,113),(29+n,164),(45+n,179),(n,208,-43+n,179),(-27+n,165))
        if r:
            p.path(LINE,(n-45,175),(n-37,165),(n,201,n+36,165),(n+45,175),(n,221,n-45,175),z=.6)
            for i in range(-5,6):p.line(RED,2,(n+i*6,184-.53*i*i),(n+i*7.5,197-.68*i*i))
        elif self.back:
            p.path(Y,(-w-6,192),(-86,146,0,150),(w,143,w+7,190),(13,267,-6,266),(-45,259,-w-6,192))
        else:
            x=65*s
            p.path('#FFF0CA',(x-42,179),(x,204,x+19*f,179),(x,252))
            for i in (-1,1):
                a=x+i*(w*.67-(53*s if i==1 else 0)); b=x+i*4
                if i==1 and s>.87:continue
                p.path(Y,(b,370),(a,370),(a+i*20,433),(a+i*12,455),(b,455),z=.61)
                p.line(D,2,(a,374),(a+i*18,431))
            p.line(D,6,(x,242),(x,hem),z=.4); p.line('#FBE4A8',2,(x-1,242),(x-1,hem))
            p.path(D,(x-4,243),(x+5,243),(x+5,263),(x-4,263),z=.46)
            p.path(L,(-w-4,180),(-68,145,-36,155),(x,218),(x,250),(x-28,207,-w-4,180))
            p.path(Y,(w,190),(w-11,145,36+n,155),(x,218),(x,247),(w,190))
        if self.prop and not r:
            for i in (1,-1):
                if i==1 and s>.84:continue
                a=self.strap_x(i); width=24 if i<0 else 24-11*s
                # The webbing returns under the arm to a sewn anchor on the bag.
                dest=-96*f-78*s if i<0 else w+2
                if self.back:
                    p.line(BAG,23,(i*78*f-15*s,195),(i*49*f-62*s,256),z=.54)
                    continue
                start=i*75*f-72*s if i<0 else 73*f+21*s
                if self.performance and i<0:
                    t=self.strap_taut
                    # Both spans share the palm anchor. The slack loop straightens under load.
                    ax=a-26*t; ay=261-36*t
                    web=((start,238),(start,158+20*t,a-9*t,187),
                         (a+22-40*t,219,ax,ay),(a+42-120*t,365-48*t,dest,404))
                    p.line(EDGE,width+2,*web,z=.55); p.line(BAG,width-1,*web)
                    p.line('#B15C46',2,(ax-8,ay),(a+34-120*t,365-48*t,dest-6,404))
                else:
                    p.line(EDGE,width+2,(start,238),(start,166,a,187),(a,245),(a,337),(a,370,dest,404),z=.55)
                    p.line(BAG,width-1,(start,238),(start,166,a,187),(a,245),(a,337),(a,370,dest,404))
                    p.line('#A75340',1.6,(a-width*.35,209),(a-width*.35,334))
                if i<0 or s<.84:
                    anchor=dest-5*i
                    p.path(EDGE,(anchor-11,385),(anchor+11,385),(anchor+11,415),(anchor-11,415),z=.36)
                    p.line('#C88460',1.6,(anchor-7,390),(anchor+7,409),(anchor-7,409),(anchor+7,390),(anchor-7,390))
    def strap_x(self,i):
        return (-62*self.f+52*self.s) if i<0 else (62*self.f+42*self.s)
    def hold_strap(self):
        p,k=self.p,self.skin; x=self.strap_x(-1); g=self.grip
        if self.performance:
            x-=26*g; y=261-36*g
            p.path(k,(x-31,y+27),(x-44,y-25,x-15,y-27),(x+9,y-22),(x+13,y+16),(x-15,y+34),z=.32)
            for j,length in enumerate((29,34,31,25)):
                v=y-28+j*(13-3*g)+6*g; b=x+length-28*g
                p.path(k,(x-21,v),(b-5,v-7+6*g),(b+6,v-7+6*g,b,v+6),(x-21,v+13),z=.18,tag=6)
                p.line('#B58470',1.5,(x-17,v+11),(b-1,v+6))
            p.path(k,(x-30,y+18),(x-34,y-9,x+6-8*g,y-33+29*g),(x+18,y-33+29*g,x+10,y-21+27*g),(x-13,y+17),z=.48,tag=5)
            p.line('#BB8C74',1.6,(x-16,y+13),(x+10,y-21+27*g))
            return
        # Original stock hand, including the two accepted closing shots.
        p.path(k,(x-33,281),(x-37,251,x-24,240),(x-5,226,x+17,241),(x+25,264,x+2,285),(x-14,298),z=.34)
        for j in range(4):
            a=x-32+abs(j-1)*2; y=233+j*11; b=x+10
            p.path(k,(a,y+10),(a-3,y+2,a+7,y),(b-5,y-4),(b+4,y-3,b,y+5),(a+6,y+12),z=.2,tag=6)
            p.line('#BC927A',1.1,(a+3,y+11),(x-8,y+7))
        p.path(EDGE,(x-13,219),(x+13,219),(x+13,294),(x-13,294),z=.38,tag=4)
        p.path(BAG,(x-11,219),(x+11,219),(x+11,294),(x-11,294),z=0,tag=4)
        p.line('#A75340',1.6,(x-9,219),(x-9,294),tag=4)
        p.path(k,(x-31,276),(x-32,257,x-20,248),(x-3,232,x+6,231),(x+15,233,x+9,241),(x-4,253,x-9,264),(x-10,279,x-21,287),z=.52,tag=5)
        p.line('#BE947C',1.2,(x-11,264),(x-6,253,x+6,244))
    def book_points(self):
        s,f=self.s,self.f; bob=self.bob if self.pose=='walk' else 0
        # Fore-edge corners in a common projection, from spine outwards.
        return ((189*s,294+bob),(134*s,410+bob),
                (126*s-93*f,260+12*s+bob),(71*s-86*f,386+8*s+bob),
                (165*s+93*f,260-20*s+bob),(110*s+86*f,386-21*s+bob))
    def book(self):
        p=self.p; A,B,C,D0,E,F=self.book_points(); s=self.s
        def shift(t,x,y):return t[0]+x,t[1]+y
        # The spine lands on the raised palm. The covers mask its upper half.
        if s>.47 and not self.back:
            x,y=B; t=self.f
            p.path(self.skin,(x-48*s,y-8),(x-44*s,y-26,x-9,y-25),
                   (x+32*t+7,y-22),(x+30*t+7,y+5),(x+8,y+19,x-28,y+13),
                   (x-51*s,y+7),z=.35,tag=9)
        # Far board, page block, fanned signatures, near board and folded spine.
        p.path('#555E46',A,shift(E,5,-6),shift(F,5,3),B,z=.62)
        p.path('#70745A',A,E,F,B,z=.22)
        p.path('#DCCAA2',shift(A,-2,-5),shift(E,-4,-15),shift(E,-12,-7),shift(F,-12,-3),B,z=.36)
        p.path('#FFF4D7',shift(A,0,1),(A[0]+15*self.f-22*s,A[1]-31,*shift(E,-5,-15)),E,B,z=.22)
        p.path('#747951',A,E,F,B,z=.32)
        p.path('#E0CFA9',A,shift(C,-7,-6),shift(D0,-9,-5),B,z=.3)
        p.path('#FFF6DC',A,(A[0]-19,A[1]-31,*shift(C,-5,-17)),shift(C,-8,-4),shift(D0,-6,-4),B,z=.25)
        for j in [4,9]:
            p.line('#C9B58F',1.3,A,(A[0]-27,A[1]-23,C[0]-4,C[1]-j))
        p.path(GREEN,A,C,D0,B,z=.46)
        p.line('#646D4F',2,C,D0,B)
        p.path('#525C42',shift(A,-5,0),shift(A,5,0),shift(B,5,0),shift(B,-5,0),z=.43)
        p.line('#AEB08A',1.8,shift(A,-4,1),shift(B,-4,-2))
    def support(self,i):
        p,k=self.p,self.skin; A,B,C,D0,E,F=self.book_points()
        if i>0 and self.s>.47 and not self.back:
            x,y=B; t=self.f
            # Return only the curled fingertips over the loaded edge.
            p.line('#885E47',1.5,(x-27,y-5),(x-3,y+2),(x+4,y+1))
            for j in range(4):
                u=x+19*t-2-10*j; v=y-9-6*t-abs(j-1)*1.5
                p.path(k,(u-5,y+6),(u-6,v),(u-1,v-8,u+4,v),(u+5,y+5),(u,y+9,u-5,y+6),z=.21,tag=9)
                p.line('#B48971',1, (u+4,v+3),(u+5,y+5))
            return
        x,y=D0 if i<0 else F
        # Hand wraps the lower free corner. A sliver of palm stays below the edge.
        def point(u,v):return (x-i*u-v*.38*self.s,y+v)
        def piece(*nodes,tag=7):p.cut(k,[point(*v) for v in curve(*nodes)],.29,tag=tag)
        piece((-19,-17),(-17,-31,1,-27),(22,-9),(34,7),(24,17,4,14),(-18,12,-24,5))
        for j,length in enumerate([32,40,38,29]):
            v=-25+9*j
            if j==3 and i<0:
                # Little finger curls from underneath across the lower cover contour.
                piece((-9,5),(5,9,17,6),(24,3,27,-3),(34,-6,35,1),
                      (32,10,21,14),(7,18,-9,12))
                p.line('#B48D73',1.3,point(5,7),point(18,6),point(26,0))
                continue
            piece((-5,v+1),(length,v-3),(length+7,v,length,v+6),(6,v+10),(-6,v+8))
            p.line('#B48D73',1.25,point(4,v+9),point(length-1,v+6))
        piece((-14,-11),(-23,-37,-8,-52),(-2,-59,4,-51),(3,-39,13,-32),(19,-22,8,-19),(-4,-23,-7,-14),tag=8)
        p.line('#BC9178',1.3,point(-8,-36),point(1,-28),point(9,-26))
    def hand(self,a,angle,side,action):
        p=self.p; k=self.skin; co=cos(angle); si=sin(angle)
        def T(u,v):return a[0]+side*u*co+v*si,a[1]-side*u*si+v*co
        def piece(*nodes,z=.33):p.cut(k,[T(*q) for q in curve(*nodes)],z)
        piece((-14,-9),(13,-9),(19,17,13,31),(-13,31),(-18,22,-14,-9))
        for j in range(4):
            x=-11.4+7.6*j; y=[48,52,49,43][j]
            if action=='point':y=58 if not j else 31
            if action=='grip':y-=14
            if action=='pinch':y=46 if not j else 34
            shift=-6 if action=='pinch' and j==0 else 0
            piece((x-4,21),(x+4,21),(x+shift+3.7,y),(x+shift,y+7,x+shift-3.7,y),z=.15)
            if j:p.line('#BF927B',1,T(x-3.8,25),T(x-3.8,y-1))
        if action=='grip':
            piece((-17,11),(-23,31,-13,34),(7,31),(13,24,5,22),(-8,21),z=.36)
            return
        d=44 if action=='pinch' else 32
        piece((-12,3),(-24,11,-23,d-4),(-22,d+6,-16,d),(-13,21,-5,16))
    def arm(self,i,phase):
        p,s,f,r=self.p,self.s,self.f,self.r
        read=r and self.prop; sit=self.pose=='sit'; walk=self.pose=='walk'
        shoulder=(i*95*f-14*s+i*14*s*f,222-i*12*s+i*10*walk*(self.gait_amp if self.performance else 1)); elbow=(i*119*f-8*s,371)
        wrist=(i*117*f+16*s,491); angle=.04*i; act='loose'
        if i==-1:
            # The strap pulls the held shoulder down and forward during the brake beat.
            shoulder=(shoulder[0]-11*self.shoulder_pull,shoulder[1]+13*self.shoulder_pull)
        if self.gait_phase is not None and walk:
            shoulder=(shoulder[0]-i*6*self.motion['arm'],shoulder[1])
        if read:
            corner=self.book_points()[3 if i<0 else 5]
            if walk:shoulder=(shoulder[0],222-i*12*s+i*4+self.bob*.28)
            elbow=(i*128*f-16*s,408+(i*5+self.bob*.7 if walk else 0))
            wrist=(corner[0]+i*13*f-13*s,corner[1]-1); act='book'
            if i>0 and s>.47 and not self.back:
                bx,by=self.book_points()[1]; wrist=(bx+36*f-39*s,by+5)
        elif sit:
            elbow=(i*106*f,375); wrist=(i*62*f+112*s,480); angle=atan2(-i*f+2*s,.5)
            if self.seat_mix and i==1:
                elbow=(108,341+6*self.seat_mix); wrist=(82-9*self.arm_reach,248+8*self.arm_reach)
                angle=-.16
            elif self.seat_mix and i==-1:
                elbow=(-108,372); wrist=(-68,479); angle=.04
        elif walk:
            if self.gait_phase is not None:
                # One differential drive, no common opening/closing motion.
                turn=-i*self.motion['arm']; amp=self.gait_amp
                # Keep elbows close to the ribs; hands pass each other at different heights.
                elbow=(i*119*f-8*s-i*49*amp+57*turn,371-11*turn*turn)
                wrist=(i*117*f+16*s-i*67*amp+124*turn,491-28*turn*turn-19*turn+i*7*amp)
                angle=.04*i+.32*turn
            else:
                elbow=(i*117*f-i*70*s,354+i*9); wrist=(i*(74 if i<0 else 121)*f-i*(143 if i<0 else 119)*s,433 if i<0 else 464); angle=-i*.57*s+.26*f
            if i==-1 and self.strap_hand:
                # The free arm returns to the strap after the last step; the wrist arcs up its side.
                h=self.strap_hand; w0=(wrist[0],wrist[1])
                wrist=(w0[0]+(self.strap_x(-1)-17-w0[0])*h,w0[1]+(284-w0[1])*h)
                elbow=(elbow[0]+(-121*f-7*s-elbow[0])*h,elbow[1]+(366-elbow[1])*h)
                angle=angle+(2.83-angle)*h; act='strap' if h>=1 else 'loose'
        elif i==-1 and self.prop and not self.back:
            # Tightening pulls the wrist up the webbing while the elbow folds in; the held shoulder
            # is dragged down (shoulder_pull) and the last bit of buckle is taken by the elbow.
            elbow=(-121*f-7*s+30*self.grip,366-29*self.grip); wrist=(self.strap_x(-1)-17-26*self.grip,284-36*self.grip); act='strap'
        if phase==1 and (i==-1 or self.performance):
            trace=getattr(p,'arm_trace',None)
            if trace is not None:
                trace.append(dict(side=i, shoulder=p.project(*shoulder,False), elbow=list(p.project(*elbow, integer=False)),
                                  wrist=list(p.project(*wrist, integer=False)), action=act,
                                  local_elbow=list(elbow), local_wrist=list(wrist)))
        if not read and not sit and i==1 and self.offer:
            k=self.offer; elbow=(elbow[0]+62*k,371-15*k); wrist=(wrist[0]+120*k,491-17*k);angle=.04+.56*k
        if i==-1 and self.g!='auto':
            act=self.g; wrist=(-78*f+88*s,242); elbow=(-126*f,358); angle=2.9
            if act=='touch':wrist=(-47*f+49*s,150); elbow=(-103*f+29*s,305); angle=2.97
            if act=='point':wrist=(92*s-92*f,245); angle=2.55 if s>.5 else -2.62
        def sleeve(a,b,u,v,end):
            T,l=local(a,b)
            p.cut(self.cloth,[T(x,y) for x,y in curve((-u,0),(-u,-39,0,-39),(u,-39,u,0),(u+5,l*.6,v+5,l-end),(v,l-end+7),(-v,l-end+7),(-v-10,l-end,-u,0))],stripes=(T,l) if r else False)
        if self.back and sit and not read and self.s<.47 and phase==1:
            sleeve(elbow,(i*61,475),34,23,9)
            return
        if phase==0:sleeve(shoulder,elbow,33,34,-7);return
        sleeve(elbow,wrist,34,24,23)
        T,l=local(elbow,wrist)
        if act=='strap':self.hold_strap()
        elif act=='book':
            if not (i>0 and s>.47 and not self.back):self.support(i)
        else:
            if self.seat_mix and i==1 and not read:
                grip=self.cloth_rise
                self.hand(wrist,angle,i,'grip' if grip>.38 else 'touch' if grip>.14 else 'loose')
            else:self.hand(wrist,angle,i,act)
        p.cut(RED if r else L,[T(-25,l-22),T(25,l-22),T(23,l+1),T(-23,l+1)],.68)
        if r:
            for j in range(-21,22,6):p.line(LINE,1.6,T(j,l-21),T(j,l))
    def draw(self):
        m=getattr(self,'motion',None)
        src=m.get('source') if (self.performance and isinstance(m,dict)) else None
        if isinstance(src,str) and src.startswith('kimodo') and self.pose in ('walk','sit'):
            from motion_data_v3 import draw_actor
            return draw_actor(self)
        book=self.r and self.prop; pack=not self.r and self.prop
        p=self.p; sit=self.pose=='sit'; walk=self.pose=='walk'
        rear_seat=sit and self.back and self.s<.47
        if rear_seat:
            self.leg(1); self.leg(-1)
        y=550+30*self.r
        if sit and not getattr(p,'external_seat',False):
            x=13*self.s; w=164-62*self.s; floor=780+52*self.r
            for i in (-1,1):
                a=x+i*(w-26); b=a+i*16
                p.path('#C7A786',(a-11,y+7),(a+11,y+7),(b+9,floor),(b-9,floor),z=.54)
            p.path('#B99070',(x-w,y+14),(x+w,y+14),(x+w,y+38),(x-w,y+38),z=.52)
            p.path('#E2C6A2',(x-w+15,y-14),(x+w-14,y-14),(x+w,y+16),(x-w,y+16),z=.32)
            p.dot('#AE8465',x,y+3,w*.76,10)
        if walk:p.twist=0. if self.gait_phase is not None else -.065*self.f
        if self.gait_phase is not None and walk:
            self.weight_y=(self.motion['y']-257)/self.unit-498
        if not rear_seat:
            if self.performance and walk:
                # Legs are solved in world space; the torso transform starts only after them.
                self.leg(1); self.leg(-1)
            else:
                p.body_dx=self.weight_x; p.body_dy=self.weight_y
                p.roll=self.torso_roll; p.chest_turn=self.chest_turn
                self.leg(1); self.leg(-1)
        p.body_dx=self.weight_x; p.body_dy=self.weight_y
        p.roll=self.torso_roll; p.chest_turn=self.chest_turn
        if rear_seat:
            p.dot('#885F48',0,y+9,91,6)
            p.path(self.pants,(-86,y-78),(86,y-78),(99,y-18,76,y+5),
                   (54,y+16,0,y+9),(-54,y+16,-76,y+5),(-99,y-18,-86,y-78),z=.48)
            p.line('#101218',2.4,(0,y-58),(0,y+7))
            for i in (-1,1):
                p.line('#101218',2.2,(i*19,y-38),(i*42,y-28),(i*67,y-40))
            if self.seat_mix:
                p.path('#30343A',(-72,y-30),(73,y-27),(95,y-11,78,y+7),
                       (46,y+19,-14,y+15),(-59,y+17,-90,y-8),z=.19)
                p.line('#45464B',2.8,(-78,y-16),(78,y-15))
                p.line('#1F2327',2.1,(-53,y+6),(0,y+13),(59,y+3))
        elif sit:
            p.path(self.pants,(-77,458+30*self.r),(68,458+30*self.r),(75,y-6),(38,y+5,-18,y+2),(-75,y+1,-77,458+30*self.r),z=.28)
            if self.back:
                p.line('#101218',2.5,(0,y-60),(0,y-6))
                for i in (-1,1):p.line('#111316',2,(i*17,y-42),(i*42,y-30),(i*61,y-43))
        p.twist=(.085 if book else .065)*self.f if walk else -.09*self.s*self.f
        p.lean=(15*self.s+12*self.f if walk else 0)+self.lean_extra
        if self.performance:
            p.lean=self.lean_extra+(16*self.gait_amp if walk else 0)
            p.twist=-.09*self.s*self.f
            p.bob_trace.append(dict(zipper=[p.project(65*self.s,v,False) for v in (242,493)]))
        if pack and not self.back:self.pack()
        if book and self.back:self.book()
        if self.s>.47 or self.back:
            if self.s>.47:self.arm(1,0)
            self.arm(1,1)
        if self.back and self.s<=.47:self.arm(-1,1)
        self.torso()
        if self.back and self.s<=.47:self.arm(1,0)
        if self.s<=.47 and not self.back:self.arm(1,0)
        self.arm(-1,0)
        if pack and self.back and self.s<=.47:self.pack()
        if book and not self.back:
            self.book()
            if self.s>.47:self.support(1)
        if self.s<=.47 and not self.back:self.arm(1,1)
        p.rigid_head=True
        if self.performance and not self.head_turn:p.bob_trace.append(dict(head=p.project(0,65,False)))
        self.head()
        p.rigid_head=False
        if not self.back or self.s>.47:self.arm(-1,1)
        if pack and self.back and self.s>.47:self.pack()

def render(role='protagonist',angle=0,pose='stand',mood='平静',shot='full',*,size=None,prop=True,gesture='auto',bg=PAPER,seed=61,audit=None,step_phase=0.0):
    """Return an RGBA PIL image. Set bg=None for transparent compositing."""
    if role not in ROLES or pose not in POSES or mood not in MOODS or shot not in ('full','bust') or not 0<=angle<=180:raise ValueError('Invalid role, pose, mood, shot or yaw')
    if gesture not in ('auto','point','touch','pinch','grip','loose'):raise ValueError('Invalid gesture')
    full=shot=='full'; w,h=size or ((540,1080) if full else (720,800))
    sit=pose=='sit'; s=sin(radians(angle)); H=1110 if full else 337
    scale=min(h/H,w/(550 if full else 315))*2
    cx=w-(83*s if sit and full else 36*s if full and pose=='walk' else 0)*scale
    top=(2*h-scale*H)*.5+scale*((127 if sit else 27) if full else 24)
    p=Stack((w*2,h*2),scale,cx,top,bg,audit)
    puppet=Puppet(p,role,angle,pose,mood,prop,gesture)
    puppet.bob=6*cos(2*pi*step_phase) if role=='reader' and prop and pose=='walk' else 0
    puppet.draw()
    return p.finish((w,h),seed)
