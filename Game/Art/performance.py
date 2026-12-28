"""Pose the cast. Author hands and elbows in chest space to keep props attached."""
from math import sin, cos, pi, sqrt, exp
from sculpt import sub, mul, dot, unit, clamp, aim, rotate, ZERO, ONE, TAU
from dragons import SIDES

HIDE=(.001,)*3


def perform(d,act,t,phase):
    posed={}
    def joint(key,p=ZERO,r=ZERO,scale=ONE):
        posed[key]=(p,r,scale)
    def move(key,position,r=ZERO):
        joint(key,sub(position,d.pivots[key]),r)
    def bone(key,origin,end,start,finish):
        old=sub(end,origin)
        new=sub(finish,start)
        length=sqrt(dot(new,new)/dot(old,old))
        joint(key,sub(start,origin),aim((0,-1,0),new),(1,length,1))

    # One breath, with delayed shoulders, head, tail, wing tips and beard.
    u=TAU*phase
    breath=sin(u)
    wake=sin(u-.57)
    happy=act=="joy"
    cross=act=="sulk"
    pose=act=="proud"
    hope=act=="hope"
    gaze=act=="inspect"
    nod=act=="approve"
    sorry=act=="puzzle"
    blink=clamp(1-abs(phase-.765)*29)
    blink=blink*blink*(3-2*blink)
    # Anticipate, spring up, then settle. Keep the tail and wings a beat behind.
    f=clamp((t-.14)/.69)
    jump=4*f*(1-f) if happy else 0
    crouch=(.16*sin(pi*clamp(t/.14))+.085*sin(pi*clamp((t-.83)/.18))) if happy else 0
    jiggle=(sin(3*u-.73)*.047 if happy or nod else 0)
    joint("root",(0,.545*jump,0),(-7*jump,0,4*jump),(1+crouch*.5,1-crouch,1+crouch*.4))
    joint("chest",(0,breath*.023+jiggle-.075*hope+.044*pose,0),
          (3.8*gaze-6*pose+breath*1.5-4*cross,0,1.3*wake))
    joint("tail",r=(0,11*sin(u-.94)+5*sin(2*u),6*sin(u-1.26)+14*jump))
    tilt=7*hope+10*cross+6*pose-13*sorry+3*wake
    pitch=-8*hope+1*cross-13*pose-10*happy+8*gaze+1.75*wake
    pitch+=6*sin(2.0*u-.3) if nod else -3*sin(3*u) if happy else 0
    yaw=5*sin(u-.3)-8*cross-4*pose
    joint("head",(0,-.085*gaze+.03*wake,.125*gaze),(pitch,yaw,tilt))
    joint("tuft",r=(6*sin(u-1.67)+12*jump,0,5*sin(u-1)))
    if d.old:
        joint("moustache",r=(4*sin(2*u-.45),0,3*sin(u-.83)))
        joint("beard",(0,-.166*nod,.02),(6*sin(u-.93),0,4*sin(u-.756)))
    if d.c:
        joint("specs",(0,-.066*gaze+.013*sin(u),.026*gaze),(5*gaze,0,3*wake))
        joint("page",r=(0,0,2.3*sin(2*u)))
    laugh=happy or nod
    closed=happy or pose
    for name,on in (("smile",not(laugh or cross)),("laugh",laugh),("pout",cross)):
        if not on:joint(name,scale=HIDE)
    if laugh:
        joint("jaw",scale=HIDE)
        joint("snout",scale=(1,.65,1))
    for s in SIDES:
        suffix=str(s)
        # Flatten the entire eye including its pupil for blinks. Separate arcs
        # give the delighted and proud poses their unmistakable silhouette.
        sy=.001 if closed else (.6 if cross else 1)*(1-.994*blink)
        joint("eye"+suffix,(0,-.039*cross,0),(0,0,s*15*cross),HIDE if closed else (1,sy,1))
        joint("lid"+suffix,r=(0,0,s*-9*pose),scale=ONE if closed else HIDE)
        eye_x=-.03*s if hope else .019*s*cross+.018*sin(u)
        joint("pupil"+suffix,(eye_x,.061*hope-.035*gaze,-.009*hope),
              scale=(1.13,1.11,1) if hope else (.825,.835,1) if cross else ONE)
        angle=22*cross-23*hope-14*pose+12*sorry*s
        joint("brow"+suffix,(0,-.102*cross+.053*happy+.027*hope+.016*breath+
                           s*.089*sorry,.074*cross+.04*hope),(0,0,angle*s))
        joint("wing"+suffix,r=(0,s*(6*breath-7*jump+9*cross),
              s*(5*sin(2*u-.48)-18*cross-6*hope+14*pose+14*jump+18*happy*sin(3*u))))
        joint("foot"+suffix,(0,.085*jump,0),(-36*jump,0,s*14*jump))
        def side(v):return s*v[0],v[1],v[2]
        a,b,h=map(side,(d.shoulder,d.elbow,d.hand))
        elbow,paw=b,h
        roll=0
        if d.c:
            dy=(.163+.083*sin(2*u)) if s==1 and (nod or gaze) else 0
            elbow=side((.842,1.082,.447))
            paw=side((.428,.789+dy,1.069))
            roll=-s*9
        elif d.f:
            if s==-1:
                # Swing the rim outside the whiskers at rest. Lift it on the
                # viewer's side of the snout, rotating about the grip.
                angle=0 if gaze else 32
                x,y,z=(-.514,2.29,1.81) if gaze else (-1.04,1.255,1.40)
                grip=(-1.014,1.79,.79)
                target=(x,y+.033*wake,z)
                def on_loupe(point):
                    return sub(target,rotate(sub(grip,point),(0,0,angle)))
                move("lens",on_loupe(d.pivots["lens"]),(0,0,angle))
                paw=on_loupe((-1.062,1.687,.676))
                elbow=(-.845,1.465,.96) if gaze else (-.893,1.024,.64)
                roll=angle
            else:
                elbow=(.78,1.074,.327)
                paw=(.704,.726,.735)
        elif hope:
            elbow=side((.61,1.072,.432))
            paw=side((.194,1.292+.035*wake,.753))
            roll=-s*57
        elif cross:
            elbow=side((.623,1.094,.445))
            paw=side((-.058,1.194+s*.112,.717+s*.072))
            roll=s*52
        elif pose:
            elbow=side((.549,1.234,.537))
            paw=side((.234,1.376+.048*wake,1.036))
            roll=s*18
        elif happy:
            elbow=side((.881,1.504+.126*breath,.321))
            paw=side((1.179,1.901+.115*breath+.106*jump,.593))
            roll=s*53
        bone("upper"+suffix,a,b,a,elbow)
        bone("lower"+suffix,b,h,elbow,paw)
        move("paw"+suffix,paw,(-22*pose-13*hope,0,roll))
    return posed


def rehearse(d):
    acts=["idle","inspect","approve","puzzle"] if d.old else ["idle","hope","proud","sulk","joy"]
    for action in acts:
        seconds={"joy":2.4,"inspect":1.7,"approve":1.9,"sulk":3.3}.get(action,3.2)
        d.clip(action,seconds,lambda t,u:perform(d,action,t,u))
    return d
