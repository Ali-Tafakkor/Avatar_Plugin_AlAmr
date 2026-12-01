import numpy as np
from reference import S, MID, world, photo_uv, lips, lip_seam, nostrils
from sculpt import fibre, form_targets, smooth

IRISES=[(290.2,377.6,18.65),(487.0,376.65,18.75)]

def build_eye(model,s,skin,which,outer_ids):
    eye=s.ref.eyes[which];outer=s.ref.orbits[which]
    sign=-1 if which==0 else 1;name='Right' if which==0 else 'Left'
    cx,cy,radius=IRISES[which];key='eyeBlink'+name
    c=eye.center
    def globe(x,y):
        x,y=np.asarray(x),np.asarray(y);lat=sign*(x-cx)
        orbit=.18*lat*(1-np.exp(-(lat/21)**2))+.0089*np.maximum(0,lat-8)**2
        dome=np.sqrt(np.maximum(.001,1-((x-cx)/58.7)**2-((y-cy)/40.5)**2))
        return 999.4-37.1*dome+orbit+4.0*(1-np.exp(-(lat/17.5)**2))
    def lens(x,y):
        r2=((x-cx)/radius)**2+((y-cy)/radius)**2
        return globe(x,y)-.25-4.4*np.maximum(0,1-r2)**1.30
    x,y=eye.loop.T
    root=lens(x,y)-.88
    upper=np.sin(eye.angle)>=0
    arc=np.abs(np.sin(eye.angle))**.75
    close_line=eye.top(x)*.31+eye.bottom(x)*.69
    prev=None
    for t in (0,.055,.12,.20,.31,.43,.54,.67,.80,.91,1):
        xx=x*(1-t)+outer.loop[:,0]*t;yy=y*(1-t)+outer.loop[:,1]*t
        blend=smooth(t)
        dep=root*(1-blend)+s.p(xx,yy)*blend
        dep+=np.where(upper,-5.7*np.exp(-((t-.23)/.17)**2)+4.8*np.exp(-((t-.49)/.135)**2),
                     -2.35*np.exp(-((t-.24)/.19)**2)+1.55*np.exp(-((t-.64)/.2)**2))*arc
        if t==1:row=outer_ids
        else:
            row=[]
            for j,(u,v,p) in enumerate(zip(xx,yy,dep)):
                i=skin.vertex(world(u,v,p),photo_uv(u,v));row.append(i)
                dy=(close_line[j]-y[j])*(1-t)**1.35
                p_closed=float(lens(u,v+dy))-.95
                dz=max(0,p-p_closed)*(1-t)**.7
                skin.target(key,i,S*np.array([0,-dy,dz+.34*arc[j]*(1-t)]))
                form_targets(skin,i,u,v)
        if prev is not None:skin.bridge(prev,row)
        else:rims=row
        prev=row
    turned=[]
    for j,i in enumerate(rims):
        dst=skin.vertex(skin.p[i]-[0,0,.00048],skin.uv[i]);turned.append(dst)
        skin.target(key,dst,skin.targets[key][i])
    skin.bridge(turned,rims)
    ball=model.surface('Eyeball'+name,'Sclera'+name)
    def ball_uv(xx,yy):return ((xx-eye.left+3)/(eye.right-eye.left+6),(yy-346)/65)
    pole=ball.vertex(world(cx,cy,globe(cx,cy)),ball_uv(cx,cy));prev=None
    for t in np.linspace(.035,1,29):
        xx=cx+(x-cx)*t;yy=cy+(y-cy)*t;pp=globe(xx,yy)
        row=[ball.vertex(world(u,v,p),ball_uv(u,v)) for u,v,p in zip(xx,yy,pp)]
        if prev is None:ball.f.extend((pole,row[j],row[(j+1)%len(row)]) for j in range(len(row)))
        else:ball.bridge(prev,row)
        prev=row
    for size,back in ((.987,3),(.91,13),(.74,30),(.48,54),(.20,66)):
        xx=cx+(x-cx)*size;yy=cy+(y-cy)*size
        row=[ball.vertex(world(u,v,p+back),ball_uv(u,v)) for u,v,p in zip(xx,yy,globe(x,y))]
        for i in row:ball.tint[i]=[max(.17,1-back*.014)]*3
        ball.bridge(prev,row);prev=row
    end=ball.vertex(world(cx,cy,1048))
    ball.f.extend((prev[j],end,prev[(j+1)%len(prev)]) for j in range(len(prev)))
    for i in range(len(ball.p)):ball.target(key,i,[0,0,-.0022])
    iris=model.surface('Iris'+name,'Iris'+name);a=eye.angle;dx=np.cos(a);dy=-np.sin(a)
    lo=np.zeros(len(a));hi=np.ones(len(a))
    for _ in range(14):
        r=.5*(lo+hi);xx=cx+radius*r*dx;yy=cy+radius*r*dy
        inside=(yy>=eye.top(xx)-.40)&(yy<=eye.bottom(xx)+.40)
        lo=np.where(inside,r,lo);hi=np.where(inside,hi,r)
    prev=None
    for t in np.linspace(.0005,1,25):
        xoff=lo*t*dx;yoff=lo*t*dy;xx=cx+radius*xoff;yy=cy+radius*yoff
        row=[iris.vertex(world(u,v,p-.15),(.5+x0*.49,.5+y0*.49))
             for u,v,p,x0,y0 in zip(xx,yy,lens(xx,yy),xoff,yoff)]
        if prev is not None:iris.bridge(prev,row)
        prev=row
    for i in range(len(iris.p)):iris.target(key,i,[0,0,-.0022])
    # Curve fine upper and lower lashes out from the measured waterline.
    lashes=model.surface('Eyelashes'+name,'Lashes');rng=np.random.default_rng(358+which)
    for top,count in ((True,94),(False,44)):
        stations=np.linspace(.075,.98,count)+rng.normal(0,.002,count)
        for u in stations:
            xx=eye.left+(eye.right-eye.left)*(u if sign>0 else 1-u)
            yy=float((eye.top if top else eye.bottom)(xx));pp=float(lens(xx,yy))-.85
            length=(3.5+7.0*u+rng.uniform(-1.5,1.5))*(1 if top else .41)
            p=world(xx,yy,pp);d=1 if top else -1;start=len(lashes.p)
            coords=np.array([p,p+S*np.array([sign*u*1.6,d*.10*length,2.4]),
                             p+S*np.array([sign*u*4.2,d*.48*length,5.6 if top else 2.4]),
                             p+S*np.array([sign*(1.1+u*5.7),d*.9*length,7.7 if top else 3.5])])
            fibre(lashes,coords,S*rng.uniform(.25,.48)*(1 if top else .64))
            dest=eye.top(xx)*.31+eye.bottom(xx)*.69
            dp=S*np.array([0,yy-dest,pp-float(lens(xx,dest))+1.0])
            for i in range(start,len(lashes.p)):lashes.target(key,i,dp)

def build_mouth(model,s,skin,outer_ids):
    outer=s.ref.oral
    x,y=lips.loop.T;seam=lip_seam(x);up=np.sin(lips.angle)>=0
    e=np.abs(np.sin(lips.angle))**.80
    edge_depth=s.p(x,y)
    prev=None
    for t in (0,.11,.25,.44,.67,.85,1):
        xx=x*(1-t)+outer.loop[:,0]*t;yy=y*(1-t)+outer.loop[:,1]*t
        p=s.p(xx,yy)-1.0*(1-t)*e
        if t==1:row=outer_ids
        else:
            row=[]
            for j,(u,v,d) in enumerate(zip(xx,yy,p)):
                i=skin.vertex(world(u,v,d),photo_uv(u,v));row.append(i)
                lower=(1-t)*e[j]*float(not up[j])+t*smooth((v-601)/44)
                form_targets(skin,i,u,v,lower)
        if prev is not None:skin.bridge(prev,row)
        else:rims=row
        prev=row
    verm=model.surface('Vermilion','Lips'); prev=None
    along=(x-393)/81
    seal_p=918.5+64.5*np.abs(along)**1.82+1.6*along
    for t in (0,.055,.12,.21,.33,.47,.61,.74,.85,.94,1):
        yy=seam*(1-t)+y*t
        full=np.where(up,6.6+1.3*np.exp(-(along/.28)**2),8.6+1.65*np.exp(-((np.abs(along)-.30)/.20)**2))
        pp=seal_p*(1-t)+(edge_depth-e)*t-full*np.sin(np.pi*t)*e
        row=[]
        for j,(u,v,p) in enumerate(zip(x,yy,pp)):
            pos=skin.p[rims[j]] if t==1 else world(u,v,p)
            i=verm.vertex(pos,((u-300)/184,(v-560)/91));row.append(i)
            form_targets(verm,i,u,v,e[j]*float(not up[j]))
        if prev is not None:verm.bridge(prev,row)
        else:seal=row
        prev=row
    last=seal
    for recess in (2.5,8.,14.):
        row=[]
        for j,i in enumerate(seal):
            pos=verm.p[i]+S*np.array([0,(1 if up[j] else -1)*min(1.7,recess*.20)*e[j],-recess])
            k=verm.vertex(pos,verm.uv[i]);row.append(k);form_targets(verm,k,x[j],seam[j],e[j]*float(not up[j]))
        verm.bridge(last,row,reverse=True);last=row
    oral=model.surface('MouthInterior','Mouth interior');prev=None
    for t in np.linspace(0,1,14):
        row=[]
        for u in np.linspace(312,473,63):
            frac=(u-393)/81;rr=max(0,1-frac**2)**.67;v=lip_seam(u)+(-4+37*t)*rr
            row.append(oral.vertex(world(u,v,933+64*abs(frac)**1.82+4*np.sin(np.pi*t))))
        if prev is not None:oral.bridge(prev,row,closed=False)
        prev=row
    teeth=model.surface('UpperDentition','Teeth')
    for j in range(8):
        u=393+(j-3.5)*13.2;v=lip_seam(u)+4
        p=933.3+64*(abs(u-393)/81)**1.82
        last=None
        for lat in np.linspace(-1.569,1.569,10):
            row=[]
            for a in np.linspace(0,2*np.pi,20,endpoint=False):
                row.append(teeth.vertex(world(u+7.3*np.cos(lat)*np.sin(a),v+6.6*np.sin(lat),p-2.6*np.cos(lat)*np.cos(a))))
            if last is not None:teeth.bridge(last,row)
            last=row

def build_nose(model,s,skin,ids):
    for j,(hole,border) in enumerate(zip(nostrils,ids)):
        dark=model.surface('Nostril'+('Left' if j else 'Right'),'Nasal interior')
        x,y=hole.loop.T;cx,cy=x.mean(),y.mean();depth=s.p(x,y);prev=border
        for level,(scale,up,back) in enumerate(((.88,.8,1.7),(.70,2.4,5.5),(.48,5.2,11),(.18,8.4,18),(.025,9.5,21))):
            mesh=skin if level<2 else dark
            if level==2:prev=[dark.vertex(skin.p[i]) for i in prev]
            row=[]
            for u,v,p in zip(cx+scale*(x-cx),cy+scale*(y-cy)-up,depth+back):
                i=mesh.vertex(world(u,v,p),photo_uv(u,v));row.append(i)
                if level<2:mesh.tint[i]=(.82,.71,.67) if level==0 else (.38,.26,.23)
            mesh.bridge(prev,row,reverse=True);prev=row
        dark.f.extend((prev[0],prev[k],prev[k+1]) for k in range(1,len(prev)-1))
