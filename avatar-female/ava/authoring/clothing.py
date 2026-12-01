import numpy as np
from math import pi, sin, cos, exp, sqrt
from model import curve

def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

def mix(a,b,t):
    return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in a.keys()|b.keys()}

def torso(y):
    keys=[('hips',.94),('spine',1.045),('spine1',1.16),('spine2',1.32)]
    for (a,l),(b,h) in zip(keys,keys[1:]):
        if y<=h:return mix({a:1},{b:1},ease((y-l)/(h-l)))
    return {'spine2':1}

def panel_weights(x,y):
    if y>=1.:return torso(y)
    left=ease((x+.10)/.20)
    legs=mix({'rightupleg':1},{'leftupleg':1},left)
    shin=mix({'rightleg':1},{'leftleg':1},left)
    legs=mix(legs,shin,.67*ease((.58-y)/.28))
    return mix({'hips':1},legs,ease((.995-y)/.32))

def build_coat(m):
    part=m.surface('ManteauCoat','Navy manteau panels','hips')
    ys=[.376,.39,.45,.58,.72,.88,.98,1.08,1.15,1.23,1.31,1.375,1.405,1.43]
    widths=[.204,.204,.202,.198,.191,.179,.162,.139,.129,.136,.147,.158,.121,.070]
    fronts=[.120,.121,.120,.119,.122,.128,.116,.100,.096,.117,.123,.090,.065,.044]
    backs=[.137,.137,.137,.136,.134,.131,.126,.112,.105,.113,.108,.085,.064,.048]
    w,front,back=[curve(list(zip(ys,k))) for k in (widths,fronts,backs)]
    prev=None
    for y in np.unique(np.r_[np.linspace(ys[0],ys[-1],87),.378,.383])[::-1]:
        r=w(y);df=front(y);db=back(y)
        ring=[]
        for j,a in enumerate(np.linspace(-pi,pi,145)):
            sn,cs=sin(a),cos(a)
            drop=float(ease((1.1-y)/.49))
            creases=.0032*drop*(.64*cos(7*a+.9*(y-.52))+.34*sin(11*a-2*y)+.23*cos(15*a+.3))
            creases+=.0018*exp(-((y-1.05)/.21)**2)*cos(3*a+1.1)
            x=(r+creases)*sn
            z=-.010+((df if cs>0 else db)+creases)*cs
            hidden=1-.19*float(ease((y-(1.238+.093*abs(sn)**2))/.077))
            x*=hidden;z*=hidden
            z+=.00125*exp(-(a/.085)**8) if abs(a)<.3 else 0
            pos=np.array([x,y+.0032*drop*(sin(a*3+.4)+.42*cos(2*a)),z])
            ring.append(part.vertex(pos,(j/144,(1.43-y)/(1.43-.376)),panel_weights(x,y)))
        if prev is not None:part.bridge(prev,ring,closed=False)
        prev=ring
    inner=[part.vertex(np.array(part.p[i])*np.array([.984,1,.982])+[0,.004,0],part.uv[i],part.weights[i]) for i in prev]
    part.bridge(prev,inner,closed=False)


def sleeves(m,side,sign):
    pos=m.rig.pos
    upper,elbow,wrist=[pos[side+k] for k in ('arm','forearm','hand')]
    surface=m.surface(side.title()+'ManteauSleeve','Navy manteau',side+'arm')
    prev=None
    for t in np.linspace(-.11,1.027,64):
        fore=float(ease((t-.36)/.33))
        p=(1-fore)*(upper+(elbow-upper)*t/.52)+fore*(elbow+(wrist-elbow)*(t-.52)/.48)
        if t<0:p=upper+[sign*.021*t/.11,-.012*t/.11,0]
        rx=np.interp(t,[-.11,.0,.20,.38,.54,.78,1.03],[.012,.045,.050,.049,.044,.040,.037])
        rz=np.interp(t,[-.11,.0,.20,.38,.54,.78,1.03],[.015,.050,.057,.053,.048,.045,.043])
        tuck=1-.34*float(ease((.18-t)/.16))
        rx*=tuck;rz*=tuck
        combined=mix({side+'arm':1},{side+'forearm':1},fore)
        combined=mix(combined,{'spine2':1},.56*float(ease((.16-t)/.26)))
        # A regular open cuff loop surrounds the wrist in both bind and flexion.
        combined=mix(combined,{side+'hand':1},.24*float(ease((t-.88)/.14)))
        ring=[]
        for a in np.linspace(-pi,pi,65):
            sn,cs=sin(a),cos(a)
            fold=.0042*exp(-((t-.535)/.105)**2)*sin(32*t+2.6*cs-.8*sn)
            fold+=.0022*exp(-((t-.66)/.135)**2)*sin(36*t+3.1*cs+.8*sn)
            fold+=.0014*cos(5*a+3.4*t)
            dx=(rx+fold)*sn
            ring.append(surface.vertex(p+[dx,dx*sign*.225+cs*.003,(rz+fold)*cs],
                                       (a/pi*1.1,t*3),combined))
        if prev is not None:surface.bridge(prev,ring,closed=False)
        prev=ring
    cuff=[]
    for i in prev:
        p=np.array(surface.p[i]);p=wrist+(p-wrist)*[.91,1,.91]+[-.0015*sign,.005,0]
        cuff.append(surface.vertex(p,surface.uv[i],surface.weights[i]))
    surface.bridge(prev,cuff,closed=False)
    # Continue inside the sleeve, where cuff shadows reveal a wrist in profile.
    connector=m.surface(side.title()+'CuffWrist','Hand skin',side+'hand')
    prev=None
    for dy,rx,rz in [(.053,.028,.032),(.028,.024,.030),(.011,.019,.026),(.001,.017,.024)]:
        row=[]
        for a in np.linspace(-pi,pi,41):
            p=wrist+[-sign*(dy*.23+.004)+rx*sin(a),dy,rz*cos(a)]
            row.append(connector.vertex(p,(a/pi,dy*4),mix({side+'hand':1},{side+'forearm':1},float(ease(dy/.068)))))
        if prev is not None:connector.bridge(prev,row,closed=False)
        prev=row


def legs(m,side,sign):
    surface=m.surface(side.title()+'Trouser','Tailored trousers',side+'upleg');prev=None
    ys=[.055,.065,.090,.16,.26,.38,.45,.53,.65,.79,.90,.96]
    w=curve(list(zip(ys,[.041,.042,.044,.050,.056,.059,.062,.066,.071,.077,.079,.065])))
    d=curve(list(zip(ys,[.063,.065,.062,.069,.075,.075,.073,.081,.090,.100,.104,.083])))
    for y in np.unique(np.r_[np.linspace(.055,.96,68),.058,.064])[::-1]:
        ring=[]
        blend=float(ease((.525-y)/.14))
        weight=mix({side+'upleg':1},{side+'leg':1},blend)
        weight=mix(weight,{side+'foot':1},.15*float(ease((.14-y)/.09)))
        for a in np.linspace(-pi,pi,73):
            s,c=sin(a),cos(a)
            folds=.0038*exp(-((y-.133)/.06)**2)*sin(79*y+c*2.7+sign*s)
            folds+=.0028*exp(-((y-.45)/.064)**2)*sin(57*y+c*2.2)
            folds+=.0024*cos(4*a+.24)*(.55+.45*float(ease((.85-y)/.2)))
            conceal=1-.29*float(ease((y-.42)/.24))
            x=(sign*(.072+.009*float(ease((y-.42)/.43)))+(w(y)+folds)*s)*conceal
            z=-.015+.016*exp(-((y-.44)/.152)**2)+(d(y)+folds)*c*conceal
            y2=y+.0045*exp(-((y-.060)/.026)**2)*sin(2*a+.5)
            ring.append(surface.vertex([x,y2,z],(a/pi*1.2,y*4),weight))
        if prev is not None:surface.bridge(prev,ring,closed=False)
        prev=ring


def shoulder_envelope(model):
    from scipy.spatial import ConvexHull
    points=np.concatenate([np.array(s.p) for s in model.parts if s.name=='ManteauCoat' or s.name.endswith('ManteauSleeve')])
    levels=np.linspace(1.21,1.44,75); hulls=[]
    for level in levels:
        band=points[np.abs(points[:,1]-level)<.009]
        if len(band)<5:
            hulls.append(None);continue
        hulls.append(ConvexHull(band[:,[0,2]]).equations)
    def outer(y,sn,cs):
        i=int(np.clip(np.round((y-levels[0])/(levels[1]-levels[0])),0,len(hulls)-1))
        hull=hulls[i]
        if hull is None or y>levels[-1]:return 0
        d=hull[:,0]*sn+hull[:,1]*cs
        positive=d>1e-5
        return np.min((.008*hull[:,1]+.0075-hull[:,2])[positive]/d[positive])
    return outer
