"""Contact-driven S4 gait, all geometry in world units, positive y down."""
from math import sin,cos,radians,pi,hypot,sqrt

# Alternating ankle stations with feet flat. Index 0 is the outgoing near foot.
STATIONS=(330.,386.,455.,526.,599.,672.,742.,798.)
STEP=20
UNIT=.741
THIGH=162.
SHIN=161.


def ease(t):
    t=min(1.,max(0.,t))
    return t*t*(3-2*t)


def rotate(p,angle):
    c,s=cos(radians(angle)),sin(radians(angle))
    return c*p[0]-s*p[1],s*p[0]+c*p[1]


def shoe(i,n):
    # Each foot owns one track and one front edge; pitch rotates about that edge.
    index=1 if i==1 else 0
    idx=index+2*min(3,(n+(20 if i<0 else 0))//40)
    age=n-(idx-1)*STEP
    d=60 if i>0 else 68
    floor=257+UNIT*(975-21*(i>0))
    x=STATIONS[idx]+d
    rise=0.
    if age<4:
        stage='touch' if age==0 else 'load'
        pitch=9*(1-ease(age/4))
    elif age<=15 or idx>=6:
        stage='flat'; pitch=0.
    elif age<=23:
        stage='push'; pitch=24*ease((age-15)/8)
    else:
        stage='swing'; t=(age-23)/17
        x+=(STATIONS[idx+2]-STATIONS[idx])*ease(t)
        rise=32*sin(pi*t)**1.6
        pitch=24+6*ease(t/.22)-29*ease((t-.22)/.56)+8*ease((t-.78)/.22)
    toe=(x,floor-rise)
    def point(u,v):
        dx,dy=rotate((u,v),pitch)
        return x+dx,toe[1]+dy
    return dict(stage=stage,toe=toe,heel=point(-d-23,0),pitch=pitch,rise=rise,
                ankle=point(-d,-48),floor=floor,d=d,age=age)


def solve(hip,ankle):
    # Positive forward solution of the two-circle intersection, no scaling or branch swaps.
    x,y=hip; dx,dy=ankle[0]-x,ankle[1]-y
    length=hypot(dx,dy)
    if not abs(THIGH-SHIN)<length<THIGH+SHIN:raise ValueError((hip,ankle,length))
    along=(THIGH**2-SHIN**2+length**2)/(2*length)
    bend=sqrt(THIGH**2-along**2)
    return x+(along*dx+bend*dy)/length,y+(along*dy-bend*dx)/length


def pose(n):
    # Pelvis crosses the midpoints of each new pair of supports. Slow only on final transfer.
    mid=[(a+b)/2 for a,b in zip(STATIONS,STATIONS[1:])]
    j=min(5,n//STEP); u=min(1.,n/STEP-j)
    a,b=mid[j:j+2]; v=(mid[j+2]-a)/2 if j<5 else 0.; w=(b-mid[j-1])/2 if j else b-a
    x=a+(b-a)*ease(u)+u*(1-u)*((1-u)*w-u*v)
    # Low 2 frames after touchdown, high at single support, settle after final roll-down.
    phase=(n-2)%20
    feet={i:shoe(i,n) for i in (1,-1)}
    # Lift sooner, keep the support long through passing, soften then extend
    # just before heel rise. Bound reach by both legs without stretching either.
    high=ease(phase/7) if phase<=7 else 1-ease((phase-10)/10)
    y=625-16*high if n<122 else 625-15.5*ease((n-122)/12)
    separation=21-6*ease((n-110)/12)
    for i,foot in feet.items():
        ax,ay=foot['ankle']
        y=max(y,ay+21*UNIT*(i>0)-sqrt((THIGH+SHIN-1.05)**2-(ax-x-i*separation)**2))
    if n<122 and 7<phase<12:
        y+=1.6*sin(pi*(phase-7)/5)**2
    for i,foot in feet.items():
        hip=(x+i*separation,y-21*UNIT*(i>0))
        foot.update(hip=hip,knee=solve(hip,foot['ankle']))
    return dict(x=x,y=y,feet=feet,arm=cos(pi*min(n,120)/STEP)*(1-ease((n-120)/14)))


def draw_leg(actor,i):
    """Build fitted paper panels in the solved frame, with no second torso transform."""
    from character import local,curve
    p=actor.p; foot=actor.motion['feet'][i]
    def to_local(pt):return ((pt[0]-actor.world_x)/UNIT,(pt[1]-257)/UNIT)
    hip,knee,ankle,toe=[to_local(foot[key]) for key in ('hip','knee','ankle','toe')]
    p.bob_trace.append(dict(side=i,hip=p.project(*hip,False),knee=p.project(*knee,False),ankle=p.project(*ankle,False)))
    p.foot_trace[i]=[*toe,foot['rise'],hip[0],*knee,actor.world_x,hip[1]]
    def shoe(u,v):
        dx,dy=rotate((u-foot['d']/UNIT,v),foot['pitch'])
        return toe[0]+dx,toe[1]+dy
    def piece(color,*nodes,z=.4):p.cut(color,[shoe(*v) for v in curve(*nodes)],z)
    d=foot['d']/UNIT
    piece(actor.skin,(-17,-90),(17,-90),(16,-28),(-17,-28))
    piece('#D3D1CA',(-31,-18),(d,-16),(d,0),(-31,0),z=.48)
    piece('#F1F0EB',(-31,-12),(-31,-48),(-27,-53),(-9,-38,12,-52),(22,-55),(50,-32),(d,-32,d,-14),(d-5,-9,-31,-11))
    for j in range(3):
        u=18+7*j; v=-43+j*6
        p.line('#C5C4BD',2,shoe(u-8,v),shoe(u+10,v-3))
    # Preserve near/far depth even when the two silhouettes overlap.
    cloth=actor.pants if i<0 else '#47495C'
    seam='#3B3D4B' if i<0 else '#606377'
    shade='#171822' if i<0 else '#37394D'
    plane='#2A2C39' if i<0 else '#53566A'
    def panel(a,b,w,r,extra):
        T,l=local(a,b)
        points=curve((-w,0),(-w-1,l*.55,-r,l+extra),(r,l+extra),(r+2,l*.65,w,0),(w,-w*1.32,0,-w),(-w,-w,-w,0))
        p.cut(cloth,[T(*pt) for pt in points],.32)
        p.line(seam,2,T(-w+5,1),T(-r+5,l-4),z=0)
    panel(hip,knee,46,39,4)
    T,l=local(hip,knee)
    p.cut(plane,[T(*pt) for pt in curve((-42,0),(-26,20,-31,65),(-34,l*.7,-38,l-27),(-44,44,-42,0))],0)
    p.line(seam,2.5,T(-34,14),(*T(-14,38),*T(19,42)),z=0)
    panel(knee,ankle,38,31,0)
    # The shared knee cap bridges both panels; folds taper into the side seam.
    x,y=knee
    p.dot(cloth,x,y,39,39,0)
    p.path(plane,(x-27,y-7),(x+5,y-26,x+35,y-13),(x+40,y+3,x+32,y+15),
           (x+13,y-4,x-27,y-7),z=0)
    p.path(shade,(x-34,y+1),(x-5,y-9,x+21,y+13),(x-3,y+1,x-24,y+15),z=0)
    p.line(seam,1.7,(x-29,y-6),(x-9,y-13,x+16,y-5),z=0)
