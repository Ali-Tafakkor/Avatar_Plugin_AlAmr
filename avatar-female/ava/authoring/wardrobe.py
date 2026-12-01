"""Fit the opening, crown and shoulder drape to the two views of Ava."""
import numpy as np
from scipy.interpolate import RegularGridInterpolator
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter
from reference import MID,TOP,S,ORIGIN,world,side_row,spline
from sculpt import smooth
from clothing import build_coat,sleeves,legs,shoulder_envelope,mix
from footwear import leather_materials,make_shoe

def build_body(m):
    leather_materials(m)
    build_coat(m)
    for side,sign in [('left',1),('right',-1)]:
        sleeves(m,side,sign);legs(m,side,sign);make_shoe(m,side,sign)

def stitch_rows(cloth,previous,above,current,below):
    """Triangulate two trimmed parallels without dragging the back of the hood."""
    i=j=0
    while i+1<len(previous) or j+1<len(current):
        if j+1==len(current) or (i+1<len(previous) and above[i+1]<=below[j+1]):
            cloth.f.append((previous[i],current[j],previous[i+1]))
            i+=1
        else:
            cloth.f.append((previous[i],current[j],current[j+1]))
            j+=1

def smooth_shoulders(m):
    hull=shoulder_envelope(m);heights=np.linspace(1.195,1.467,94)
    angles=np.linspace(0,2*np.pi,145,endpoint=False)
    radii=np.array([[hull(h,np.sin(a),np.cos(a)) for a in angles] for h in heights])
    # Spread the finite thickness of the cloth over adjacent body slices.
    # This avoids tracing each discrete sleeve-hull station in the silhouette.
    expanded=maximum_filter(radii,size=(9,5),mode=('nearest','wrap'))
    surface=gaussian_filter(expanded,(2.25,1.65),mode=('nearest','wrap'))
    return RegularGridInterpolator((heights,np.r_[angles,2*np.pi]),
                                   np.c_[surface,surface[:,0]],bounds_error=False,fill_value=0)

def build_scarf(m,s):
    ref=s.ref;cloth=m.surface('Maghnaeh','Ava maghnaeh');angle_steps=145
    front_below=spline([(739,1053),(747,1059),(758,1064),(780,1068),(803,1057),(830,1043)])
    rear=spline([(190,1522),(244,1545),(360,1569),(510,1579),(635,1584),(740,1582),(795,1580)])
    center=spline([(18,1230),(87,1223),(190,1230),(370,1252),(520,1270),(650,1291),(795,1315)])
    under=spline([(185,922),(235,927),(285,939),(365,965),(425,988),(505,1029),
                  (573,1059),(637,1078),(706,1064),(746,1055),(795,1060)])
    ys=np.unique(np.r_[16.25,17.,18.5,20.,np.arange(17.,797.,3.8),np.arange(105,119,.85),np.arange(724,752,.85),795.])
    coords=[];edges=[];rows=[]
    meridians=np.linspace(0,2*np.pi,angle_steps)
    prior_angles=None
    for y in ys:
        a0,a1=float(ref.outer_left(y)),float(ref.outer_right(y))
        if y>714:
            t=float(smooth((y-714)/47));a0=(1-t)*a0+t*(70-(y-748)*.026);a1=(1-t)*a1+t*(677+(y-748)*.11)
        ox=(a1+a0)/2;w=(a1-a0)/2
        pc=float(center(y));back=float(ref.rear_cap(y)) if y<190 else float(rear(y))
        baseline=float(ref.forward_cap(y)) if y<=185 else float(under(y))
        if y<34:
            cap=np.sqrt((y-16)/18)
            l34,r34=ref.outer_left(34),ref.outer_right(34)
            ox=385+(float((l34+r34)/2)-385)*cap;w=float(r34-l34)*.5*cap
            baseline=pc+(float(ref.forward_cap(34))-pc)*cap
            back=pc+(float(ref.rear_cap(34))-pc)*cap
        opened=ref.rim_top<y<ref.rim_bottom
        if opened:
            lx,rx=ref.bounds(y);lx=float(lx)+.50;rx=float(rx)-.50
            rr=float(np.arcsin(np.clip((rx-ox)/w,0,.977)))
            ll=float(np.arcsin(np.clip((ox-lx)/w,0,.977)))
            right=float(s.p(rx,y))-3.5;left=float(s.p(lx,y))-3.5
            crown_fit=1-float(smooth((y-146)/56))
            right+=crown_fit*min(0,baseline-right)
            left+=crown_fit*min(0,baseline-left)
            crown_close=1-float(smooth((y-108)/18))
            right+=crown_close*(baseline-right);left+=crown_close*(baseline-left)
            chin=float(smooth((y-708)/21))
            underside=float(ref.temple(y))-3.0
            right+=chin*(underside-right);left+=chin*(underside-left)
        else:
            rr=ll=0.
            if y<=ref.rim_top:right=left=baseline
            else:right=left=float(front_below(y))
        stop=2*np.pi-ll
        if opened:
            main=meridians[(meridians>rr+.022)&(meridians<stop-.022)]
            a=np.unique(np.r_[rr,rr+.009,main,stop-.009,stop])
        else:
            a=meridians
        sin,cos=np.sin(a),np.cos(a)
        xf=ox+w*sin
        p=pc-np.where(cos>=0,pc-baseline,back-pc)*cos
        edge=np.minimum(a-rr,2*np.pi-ll-a)
        edge_angle=np.where(sin>=0,rr,ll)
        predicted=pc-(pc-baseline)*np.cos(edge_angle)
        observed=np.where(sin>=0,right,left)
        # A local facing follows the cheek and turns under the chin. Its sharp
        # change of depth must not create rings around the entire headdress.
        width=.42+.17*float(smooth((710-y)/150))
        p+=(observed-predicted)*np.exp(-(edge/width)**2)
        facing=np.exp(-((edge-.029)/.035)**2)*1.6*smooth((y-100)/24)*smooth((743-y)/22)
        upper_drape=smooth((y-264)/220)
        turn=np.minimum(a,2*np.pi-a)
        first=1.55-.00165*(y-330)
        pleat=(-7.7*np.exp(-((turn-first)/.112)**2)+5.5*np.exp(-((turn-first-.14)/.14)**2)
               -3.1*np.exp(-((turn-first-.49)/.14)**2))*upper_drape
        ripple=(facing+pleat*smooth(edge/.21)+2.7*np.cos(5*a+.004*y)*upper_drape*smooth(edge/.19))
        xf+=ripple*sin;p-=ripple*cos
        pos=np.asarray([world(x,y,z) for x,z in zip(xf,p)])
        # The posterior cranium remains enclosed at the temples even in profile.
        row=[cloth.vertex(pt,(ang/(2*np.pi),(y-17)/1390)) for pt,ang in zip(pos,a)]
        if rows:stitch_rows(cloth,rows[-1],prior_angles,row,a)
        if opened:edges.append((row[0],row[-1]))
        rows.append(row);prior_angles=a
        coords.append(np.c_[np.interp(meridians,a,xf),np.full(angle_steps,y),np.interp(meridians,a,p),meridians])
    crown=cloth.vertex(world(385,16,1231),(.5,0))
    cloth.f.extend((crown,rows[0][j],rows[0][j+1]) for j in range(angle_steps-1))
    last=np.asarray([cloth.p[i] for i in rows[-1]]);prev=rows[-1]
    envelope=smooth_shoulders(m);a=meridians
    for t in np.linspace(0,1,65)[1:]:
        row=[]
        for j,ang in enumerate(a):
            sn,cs=np.sin(ang),np.cos(ang)
            end_y=1.228+.098*abs(sn)**2.12-.007*max(0.,-cs)
            h=last[j,1]*(1-t)+end_y*t; shoulder=smooth((t-.05)/.67)
            side='leftarm' if sn>=0 else 'rightarm'
            w=mix({'head':1},{'neck':1},smooth(t/.48))
            w=mix(w,{'spine2':1},smooth((t-.15)/.55));w=mix(w,{side:1},.87*abs(sn)**4*smooth((t-.19)/.51))
            blend=.71*shoulder+.29*t
            width=.204+(sn*.002);xx=(1-blend)*last[j,0]+blend*width*sn
            targetz=-.009+(.135 if cs>0 else .144)*cs
            zz=(1-blend)*last[j,2]+blend*targetz
            wave=.0050*np.sin(np.pi*t*.81)*(np.cos(6*ang+.9*t)+.47*np.sin(10*ang-1.6*t))
            xx+=sn*wave;zz+=cs*wave
            vect=np.array([xx,zz+.008]);length=np.linalg.norm(vect)
            theta=np.arctan2(vect[0],vect[1])%(2*np.pi)
            required=envelope([[h,theta]]).item()
            grow=.5*(required-length+np.hypot(required-length,.004))
            xx,zz=(vect+vect/length*grow)-[0,.008]
            row.append(cloth.vertex([xx,h,zz],(j/(angle_steps-1),(778+t*612)/1390),w))
        cloth.bridge(prev,row,closed=False);prev=row
    hem=[cloth.vertex(np.asarray(cloth.p[i])*[.99,1,.99]+[0,.0016,0],cloth.uv[i],cloth.weights[i]) for i in prev]
    cloth.bridge(prev,hem,closed=False)
    for k in (0,1):
        edge=[pair[k] for pair in edges];turn=[]
        for i in edge:
            x,y,z=cloth.p[i];turn.append(cloth.vertex([x*.998,y,z-.00135],cloth.uv[i]))
        cloth.bridge(edge,turn,reverse=k==1,closed=False)
        lining=[]
        for i in turn:
            x,y,z=cloth.p[i]
            inset=min(abs(x),.0032)
            dy=np.clip((1.555-y)*.04,-.002,.002)
            lining.append(cloth.vertex([x-np.sign(x)*inset,y+dy,z-.005],cloth.uv[i]))
        cloth.bridge(turn,lining,reverse=k==1,closed=False)
    # Only fabric pixels are eligible. The eyes and skin never enter a scarf map.
    rgb=ref.rgb.astype(float);grey=rgb@np.array([.27,.55,.18])
    tex_h,tex_w=768,1024;v,u=np.mgrid[:tex_h,:tex_w];u=(u+.5)/tex_w;v=(v+.5)/tex_h
    yy=17+1390*v
    sample_points=np.stack([np.clip(yy,ys[0],ys[-1]),u],axis=-1)
    atlas=RegularGridInterpolator((ys,np.linspace(0,1,angle_steps)),np.asarray(coords))(sample_points)
    x,y,p,ang=atlas.transpose(2,0,1)
    def fabric_sample(xf,yf):
        c=[yf,xf]
        a=map_coordinates(grey,c,order=1,mode='nearest')
        saturation=map_coordinates(rgb[:,:,0]-rgb[:,:,2],c,order=1,mode='nearest')
        return (a-39)*np.clip((95-a)/24,0,1)*np.clip((20-saturation)/8,0,1)
    f=fabric_sample(x,y)
    lateral=fabric_sample(np.clip(p,775,1533),side_row(y))
    weight=np.clip(np.abs(np.sin(ang))*.86,0,1)
    texture=(f*(1-weight)+lateral*weight)*np.clip((826-yy)/50,0,1)*np.clip(np.minimum(u,1-u)*110,0,1)
    rng=np.random.default_rng(108)
    weave=rng.normal(size=u.shape)*2.1+1.6*np.cos(2*np.pi*(u*295-v*470))
    value=np.clip(174+texture*1.35+weave,101,252)
    dy,dx=np.gradient(weave)
    textile=m.texture('Ava • textile grain',np.dstack((128-4*dx,128+4*dy,np.zeros_like(dx)+253)).clip(0,255),True)
    m.mat('Ava maghnaeh','3b3a3d',.90,m.texture('Ava • charcoal weave and facing',np.repeat(value[:,:,None],3,axis=2),True),(textile,.32),double=True,spec=.14)
    mat=m.doc['materials'][-1]
    mat['extensions']['KHR_materials_sheen']={'sheenColorFactor':[.006,.0055,.0065],'sheenRoughnessFactor':.84}
