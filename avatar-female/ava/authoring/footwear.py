"""Ava's almond-toe leather loafers, cut from an asymmetric shoe last."""
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter
from clothing import mix

Z=np.array([-.090,-.087,-.080,-.065,-.047,-.025,-.002,.021,.044,.065,
            .083,.100,.115,.128,.139,.148,.154,.156])
def section(values):
    return PchipInterpolator(Z,np.asarray(values)*.001)
medial=section([0,13,22,27,29,30,30,32,36,39,41,40,36,30,23,14,6,0])
lateral=section([0,14,23,28,30,31,32,35,39,42,42,39,33,26,18,11,5,0])
top=section([54,61,66,69,72,76,76,70,62,49,40,36,33,30,27,23,18,15])
bed=section([21,21,21,21,20,19,17,14,10,7.7,7.2,7.3,7.8,8.5,9.7,11,12.4,13.3])
opening=PchipInterpolator([-.084,-.080,-.068,-.052,-.030,-.004,.016,.034,.047,.052],
                          [0,.013,.0215,.024,.0245,.024,.0207,.0147,.008,0])
def ease(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)
def axis(z):
    # The toe sits slightly medial to the heel, with room for the first metatarsal.
    return .073+.005*ease((z+.070)/.093)-.007*ease((z-.060)/.093)
def weights(side,z):
    return mix({side+'foot':1},{side+'toebase':1},float(.77*ease((z-.056)/.083)))
def assign_contact(surface,stations):
    p=np.asarray(surface.p);contact=set()
    for z in stations:
        strip=np.flatnonzero(np.abs(p[:,2]-z)<.004)
        if not len(strip):continue
        low=strip[p[strip,1]<p[strip,1].min()+.0022]
        contact.update([int(low[np.argmin(p[low,0])]),int(low[np.argmin(p[low,1])]),int(low[np.argmax(p[low,0])])])
    surface.extras['contactVertices']=sorted(contact)

def leather_materials(m):
    h,w=768,768
    yy,xx=np.mgrid[:h,:w];z=Z[0]+(Z[-1]-Z[0])*(yy+.5)/h
    u=(xx+.5)/w;side=np.sin((u-.5)*np.pi)
    # The saddle, apron seam and individual stitches live on the leather UV.
    # The collar, last, sole and heel below are the structural volumes.
    span=.067+.012*np.abs(side)**1.7
    saddle=ease((z-span)/.0012)*ease((span+.017-z)/.0012)*ease((.97-np.abs(side))/.045)
    edge=np.minimum(np.abs(z-span),np.abs(z-span-.017))
    stitch=(.5+.5*np.cos((u-.5)*np.pi*132))**4
    seam=(np.exp(-((edge-.0016)/.00048)**2)*stitch-np.exp(-(edge/.0005)**2))*(np.abs(side)<.95)
    apron=.147-.114*np.abs(side)**2.5
    rolled=np.exp(-((z-apron)/.00135)**2)*ease((z-.037)/.023)*ease((.96-np.abs(side))/.045)
    thread=np.exp(-((z-apron+.0023)/.00063)**2)*(.60+.40*np.cos((u+z*2.7)*360))*ease((z-.039)/.020)
    rng=np.random.default_rng(6259)
    grain=gaussian_filter(rng.normal(size=(h,w)),.62)
    broad=gaussian_filter(rng.normal(size=(h,w)),13)*29
    raw=2.9*grain+1.6*broad+4.7*saddle+7*seam+4*rolled+5*thread
    rgb=(np.array([41,37,39])+raw[:,:,None]).clip(18,76)
    relief=.34*grain+.62*saddle+.68*rolled+.19*seam
    dy,dx=np.gradient(relief)
    normal=m.texture('Ava • leather grain and raised stitching',np.dstack((128-38*dx,128+38*dy,np.zeros_like(dx)+253)).clip(0,255),True)
    m.mat('Ava loafer leather','ffffff',.54,m.texture('Ava • black calfskin and saddle',rgb,True),(normal,.44),double=True,spec=.38)
    m.mat('Ava leather lining','292327',.78,double=True,spec=.16)
    m.mat('Ava thin outsole','242125',.67,double=True,spec=.23)
    m.mat('Ava low heel','282428',.57,double=True,spec=.28)
    m.mat('Ava sock','242329',.94,double=True,spec=.08)

def make_shoe(m,side,sign):
    prefix=side.title();foot=side+'foot'
    # Cap the hidden ends via the loft itself. Tiny polar rings avoid a flat toe wall.
    z=np.unique(np.r_[Z[0]+.000045,np.linspace(Z[0]+.0002,Z[-1]-.0002,101),
                      -.084,-.0837,-.080,.047,.0515,.052,Z[-1]-.000045])
    upper=m.surface(prefix+'ShoeUpper','Ava loafer leather',foot)
    lining=m.surface(prefix+'ShoeLining','Ava leather lining',foot)
    sole=m.surface(prefix+'ShoeSole','Ava thin outsole',foot)
    prev_sole=None;previous=[None,None];edge_loops=[[],[]]
    for iz,depth in enumerate(z):
        inside,outside=float(medial(depth)),float(lateral(depth))
        welt=float(bed(depth));height=float(top(depth));center=axis(depth);wt=weights(side,depth)
        half_open=float(opening(depth)) if -.084<=depth<=.052 else 0
        for hand,direction in enumerate((-1,1)):
            width=(inside if direction<0 else outside)*.976
            start=np.arcsin(np.clip(half_open/max(width,1e-8),0,.965))
            angles=np.linspace(start,np.pi/2,36)
            row=[]
            for a in angles:
                # The forefoot contracts towards the toe while remaining wide at the ball.
                dx=direction*width*np.sin(a)
                h=welt-.00055+(height-welt)*np.cos(a)**.86
                uv=(.5+direction*a/np.pi,(depth-Z[0])/(Z[-1]-Z[0]))
                row.append(upper.vertex([sign*(center+dx),h,depth],uv,wt))
            if previous[hand] is not None:
                upper.bridge(previous[hand],row,reverse=direction*sign<0,closed=False)
            previous[hand]=row
            if -.084<=depth<=.052:edge_loops[hand].append(row[0])
        if iz in (0,len(z)-1):
            end=Z[0] if iz==0 else Z[-1]
            cap=upper.vertex([sign*axis(end),(height+welt)/2,end],(.5,float(iz>0)),wt)
            arc=previous[0][::-1]+previous[1][1:]
            for j in range(len(arc)):
                tri=(arc[j],arc[(j+1)%len(arc)],cap)
                upper.f.append(tri if (iz==0)==(sign>0) else tri[::-1])
        bottom=welt-(.0054+.0009*ease((depth-.045)/.055))
        # A continuous thin beveled sole, visibly separated from the little block heel.
        around=np.linspace(0,2*np.pi,75,endpoint=False)
        row=[]
        for a in around:
            sn,cs=np.sin(a),np.cos(a)
            width=outside if sn>=0 else inside
            xx=np.sign(sn)*abs(sn)**.42*width
            hh=(welt+bottom)/2+(welt-bottom)/2*np.sign(cs)*abs(cs)**.45
            row.append(sole.vertex([sign*(center+xx),hh,depth],(a/(2*np.pi),depth),wt))
        if prev_sole is not None:sole.bridge(prev_sole,row,reverse=sign<0)
        else:
            for i in range(1,len(row)-1):
                tri=(row[0],row[i],row[i+1]);sole.f.append(tri if sign>0 else tri[::-1])
        prev_sole=row
    for i in range(1,len(row)-1):
        tri=(row[0],row[i+1],row[i]);sole.f.append(tri if sign>0 else tri[::-1])
    assign_contact(sole,np.linspace(-.088,.154,31))
    # This is an open topline. Give the return physical thickness and a recessed footbed.
    contour=edge_loops[0]+edge_loops[1][::-1]
    prev=None
    for portion,drop in [(0,0),(.032,.0012),(.065,.0033),(.11,.009),(.14,.015)]:
        row=[]
        for i in contour:
            x,y,d=upper.p[i];c=sign*axis(d)
            row.append(lining.vertex([x+(c-x)*portion,y-drop,d+(-.020-d)*portion*.36],upper.uv[i],upper.weights[i]))
        if prev is not None:lining.bridge(prev,row,reverse=sign<0)
        prev=row
    # A separate 15 mm breast under the rear sole leaves daylight at the waist.
    heel=m.surface(prefix+'ShoeHeel','Ava low heel',foot);prev=None
    for h,spread in [(0.0015,.91),(.0023,.96),(.0038,.985),(.0138,1),(.0168,1.015)]:
        row=[]
        for a in np.linspace(0,2*np.pi,77,endpoint=False):
            sn,cs=np.sin(a),np.cos(a)
            d=-.054+(.0315 if cs<0 else .025)*np.sign(cs)*abs(cs)**(.82 if cs<0 else .42)*spread
            width=(float(lateral(d)) if sn>0 else float(medial(d)))*.94
            xx=sign*(axis(d)+np.sign(sn)*abs(sn)**.70*width*spread)
            row.append(heel.vertex([xx,h,d],(a/(2*np.pi),h),{foot:1}))
        if prev is None:
            for i in range(1,len(row)-1):
                tri=(row[0],row[i],row[i+1]);heel.f.append(tri if sign<0 else tri[::-1])
        else:heel.bridge(prev,row,reverse=sign>0)
        prev=row
    for i in range(1,len(row)-1):
        tri=(row[0],row[i],row[i+1]);heel.f.append(tri if sign>0 else tri[::-1])
    assign_contact(heel,np.linspace(-.082,-.030,16))
    sock=m.surface(prefix+'Ankle','Ava sock',foot);prev=None
    for h,rx,rz,zc in [(.023,.021,.054,-.008),(.036,.024,.052,-.008),(.054,.0255,.048,-.011),
                        (.074,.025,.040,-.013),(.090,.024,.036,-.018),(.123,.025,.032,-.020),(.153,.026,.031,-.018)]:
        row=[]
        for a in np.linspace(0,2*np.pi,63,endpoint=False):
            p=[sign*.073+rx*np.sin(a),h,zc+rz*np.cos(a)]
            row.append(sock.vertex(p,(a/(2*np.pi),h),mix({foot:1},{side+'leg':1},.90*float(ease((h-.069)/.071)))))
        if prev is not None:sock.bridge(prev,row,reverse=True)
        prev=row
