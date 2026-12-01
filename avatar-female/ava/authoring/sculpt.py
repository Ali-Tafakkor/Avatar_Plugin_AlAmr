"""Loft Ava's measured sagittal sections and sculpt her own orbital and oral topology."""
import numpy as np
from scipy.interpolate import PchipInterpolator, RegularGridInterpolator
from scipy.spatial import Delaunay, cKDTree
from scipy.ndimage import gaussian_filter
from reference import MID, ORIGIN, S, world, photo_uv, spline, side_row, lips, lip_seam, nostrils

def bell(x,y,cx,cy,rx,ry):
    return np.exp(-.5*((x-cx)/rx)**2-.5*((y-cy)/ry)**2)

def smooth(t):
    t=np.clip(t,0,1)
    return t*t*(3-2*t)

axis=spline([(16,386),(110,401),(190,389),(316,387),(380,389),(470,390),
             (523,392),(597,394),(657,394),(739,397),(900,390)])

class Sculpt:
    def __init__(self,ref):
        self.ref=ref
        # Fractions along each cross-section, registered to the photographed
        # anterior profile and the cloth/cheek boundary seen by the side camera.
        frac=[0,.07,.14,.22,.31,.44,.60,.77,.90,1.]
        stations=[
            (155,[0,.004,.014,.035,.071,.15,.28,.48,.72,1]),
            (260,[0,.004,.018,.048,.083,.15,.25,.43,.70,1]),
            (319,[0,.009,.030,.068,.126,.20,.29,.48,.73,1]),
            (350,[0,.012,.042,.093,.162,.26,.38,.54,.75,1]),
            (379,[0,.010,.051,.134,.218,.32,.42,.55,.73,1]),
            (411,[0,.023,.104,.196,.250,.293,.337,.46,.70,1]),
            (454,[0,.032,.124,.216,.259,.285,.318,.44,.69,1]),
            (486,[0,.024,.096,.176,.261,.298,.335,.45,.68,1]),
            (506,[0,.019,.099,.160,.263,.303,.351,.48,.70,1]),
            (529,[0,.041,.108,.166,.232,.287,.349,.50,.72,1]),
            (550,[0,.020,.071,.13,.183,.249,.333,.50,.72,1]),
            (577,[0,.008,.035,.080,.14,.246,.348,.51,.73,1]),
            (602,[0,.009,.031,.067,.137,.233,.337,.51,.73,1]),
            (639,[0,.006,.026,.057,.103,.155,.275,.48,.74,1]),
            (674,[0,.006,.023,.055,.098,.159,.265,.43,.70,1]),
            (719,[0,.005,.021,.051,.093,.16,.29,.50,.73,1]),
            (739,[0,.006,.022,.053,.096,.17,.30,.51,.74,1])]
        table=np.asarray([s[1] for s in stations])
        lin=PchipInterpolator([s[0] for s in stations],table,axis=0)
        ys=np.arange(98,751.,1.5);xs=np.arange(90,691.,1.5)
        self.xs,self.ys=xs,ys
        rows=[]
        hairline=spline([(98,930),(122,932),(146,942),(165,951),(175,953),(185,947)])
        for y in ys:
            left,right=ref.bounds(y);c=float(np.clip(axis(y),left,right))
            u=np.where(xs<c,(c-xs)/max(10,c-left),(xs-c)/max(10,right-c))
            reach=PchipInterpolator(frac,lin(np.clip(y,155,739)))(np.minimum(u,1.0))
            front=float(ref.forward(y));edge=float(ref.temple(y))
            if y<185:
                w=smooth((y-167)/18)
                front=(1-w)*float(hairline(y))+front*w
                edge=max(front+6,edge)
            p=front+(edge-front)*reach+np.maximum(0,u-1)*32
            a=np.abs(xs-axis(y))
            p-=8.8*bell(a,y,108,446,42,38)+5.2*bell(a,y,83,320,40,13)
            p+=5.2*bell(a,y,88,382,44,22)+2.2*bell(a,y,76,407,27,7)
            p-=8.2*bell(a,y,43,509,11.8,12.5)
            p+=5.2*bell(a,y,55,510,5.0,13)+2.4*bell(a,y,54+(y-521)*.27,543,5.5,21)
            p-=2.2*bell(a,y,12,554,4.2,15)+3.6*bell(a,y,71,568,24,17)
            p+=2.1*bell(a,y,0,557,5.6,17)-2.4*bell(a,y,34,674,27,18)
            rows.append(p)
        field=np.asarray(rows)
        # A profile measures the projecting nose and lips, not the cheek plane
        # at their sides. Keep the fine sagittal contour at the centre, and
        # carry much broader changes over the two independent cheek patches.
        yy,xx=np.meshgrid(ys,xs,indexing='ij')
        ax=np.abs(xx-axis(yy));lo,hi=ref.bounds(yy)
        central=29+20*np.exp(-((yy-510)/34)**2)+15*np.exp(-((yy-598)/34)**2)
        weight=smooth((ax-central)/29)*smooth((yy-361)/49)*smooth((715-yy)/45)
        weight*=smooth(np.minimum(xx-lo,hi-xx)/20)
        broad=gaussian_filter(field,(31,3.8))
        field=(1-weight)*field+weight*broad
        def grid(z):return RegularGridInterpolator((ys,xs),z,bounds_error=False,fill_value=None)
        self.interp=grid(field)
        # The outer end of each nasal vestibule turns posteriorly. Its frontal
        # opening and its depth across the alar base are separate measurements.
        for k,opening in enumerate(nostrils):
            loop=opening.loop
            lateral=(loop[:,0]-opening.left)/(opening.right-opening.left)
            if not k:lateral=1-lateral
            wanted=882.0+36.5*lateral+4.4*np.sin(opening.angle)**2-2.8*np.sin(opening.angle)
            correction=wanted-self.p(loop[:,0],loop[:,1])
            region=(abs(xx-opening.center)<45)&(abs(yy-524)<42)
            tree=cKDTree(loop);dist,ids=tree.query(np.c_[xx[region],yy[region]],k=4)
            weights=1/np.maximum(dist,.15)**2
            field[region]+=np.sum(correction[ids]*weights,axis=1)/weights.sum(axis=1)*np.exp(-.5*(dist[:,0]/7.8)**2)
        self.interp=grid(field)

    def p(self,x,y):
        x,y=np.broadcast_arrays(x,y)
        return self.interp(np.stack([np.clip(y,self.ys[0],self.ys[-1]),np.clip(x,self.xs[0],self.xs[-1])],axis=-1)).reshape(x.shape)

def form_targets(mesh,index,x,y,lip=None):
    side='Left' if x>MID else 'Right';sign=1 if x>MID else -1
    corner=bell(x,y,468 if sign>0 else 316,588,26,21)
    if corner>.018:
        mesh.target('mouthSmile'+side,index,S*corner*np.array([sign*12,14,2]))
        mesh.target('mouthFrown'+side,index,S*corner*np.array([-sign*1.3,-10,-1]))
    opening=(smooth((y-601)/44)*np.exp(-((x-393)/114)**4)*smooth((754-y)/54)) if lip is None else lip
    if opening>.01:mesh.target('jawOpen',index,S*opening*np.array([0,-31,-7]))
    if 260<y<355:
        weight=bell(x,y,492 if sign>0 else 286,321,58,14)
        if weight>.015:
            mesh.target('browInnerUp',index,S*weight*np.exp(-((abs(x-390)-57)/43)**2)*np.array([0,13,1]))
            mesh.target('browOuterUp'+side,index,S*weight*np.exp(-((abs(x-390)-130)/46)**2)*np.array([0,11,1]))
            mesh.target('browDown'+side,index,S*weight*np.array([-sign*3.1,-8.7,1.8]))

def foundation(model,s):
    ref=s.ref;mesh=model.surface('AvaFace','Skin');points=[];left_ids=[];right_ids=[]
    # Staggered rows are denser through the small facial structures. Both the
    # feature loops and the ear-to-ear cranium are authored in this subject's chart.
    ys=np.unique(np.r_[np.arange(108,739,3.8),np.arange(480,540,2.4),np.arange(720,739,.9),739.0])
    for j,y in enumerate(ys):
        lo,hi=ref.bounds(y);lo-=8;hi+=8
        interior=np.arange(lo+2.25+(j%2)*2.1,hi-1.6,4.25)
        row=np.c_[interior,np.full_like(interior,y)]
        keep=np.ones(len(row),dtype=bool)
        for hole in ref.holes:keep &= ~hole.includes(row,1.55)
        left_ids.append(len(points));points.append([lo,y]);points.extend(row[keep]);right_ids.append(len(points));points.append([hi,y])
    feature_ids=[]
    for h in ref.holes:
        feature_ids.append(list(range(len(points),len(points)+len(h.loop))));points.extend(h.loop)
    pts=np.asarray(points)
    triangles=Delaunay(pts).simplices;mid=pts[triangles].mean(axis=1)
    lo,hi=ref.bounds(mid[:,1]);keep=(mid[:,0]>=lo-8.05)&(mid[:,0]<=hi+8.05)
    for h,ids in zip(ref.holes,feature_ids):
        keep &= ~h.includes(mid,-.03)&~np.all(np.isin(triangles,ids),axis=1)
    mesh.f=triangles[keep,::-1].tolist()
    distances=s.p(*pts.T)
    edge_l,edge_r=ref.bounds(pts[:,1])
    distances+=4.4*np.maximum(0,np.maximum(edge_l-pts[:,0],pts[:,0]-edge_r))
    for (x,y),dist in zip(pts,distances):
        i=mesh.vertex(world(x,y,dist),photo_uv(x,y));form_targets(mesh,i,x,y)
    mesh.front_vertex_count=len(mesh.p)
    prev=None;back_rings=[]
    for j,y in enumerate(ys):
        l,r=left_ids[j],right_ids[j];lo,hi=pts[l,0],pts[r,0];cx=(lo+hi)/2;half=(hi-lo)/2
        # Hidden temporal width and occipital depth are estimated from the outer scarf.
        rx=min(float(ref.outer_right(y)-MID)-15,252)
        rear=float(np.interp(y,[108,165,240,360,470,610,720,739],[1330,1430,1480,1490,1440,1350,1240,1210]))
        ring=[r]
        for a in np.linspace(0,np.pi,69)[1:-1]:
            t=np.sin(a);x=cx+(half+(rx-half)*t**.63)*np.cos(a)
            rim=distances[r]*(1-a/np.pi)+distances[l]*(a/np.pi)
            d=rim+(rear-rim)*t**.91
            ring.append(mesh.vertex(world(x,y,d),photo_uv(np.clip(x,lo+1,hi-1),y)))
        ring.append(l)
        if prev is not None:mesh.bridge(prev,ring,closed=False)
        prev=ring;back_rings.append(ring)
    # Continue under the fabric to an enclosed cranial dome and a blended neck.
    for top in (True,False):
        j=0 if top else -1; y0=ys[j]
        front=list(range(left_ids[j],right_ids[j]+1)); perimeter=front+back_rings[j][1:-1]
        last=perimeter
        p=np.asarray([mesh.p[i] for i in perimeter])
        middle=np.array([0,p[:,1].mean(),-.022 if top else -.007])
        throat=spline([(739,983),(739.8,1021),(741.4,1064),(744,1090),(748,1102),(780,1110),(839,1124),(904,1134)])
        steps=np.linspace(.035,1,25) if top else np.r_[.004,.012,.022,np.linspace(.035,1,25)]
        for t in steps:
            y=y0+(-72 if top else 164)*t
            f=(np.cos(t*np.pi*.5)**1.7 if top else 1-.28*t)
            ring=[]
            for idx,pt in zip(perimeter,p):
                pos=middle+(pt-middle)*f;pos[1]=world(MID,y,ORIGIN)[1]
                if top:
                    pos[2]=min(pos[2],world(MID,y,ref.forward_cap(y)+12)[2])
                else:
                    depth=throat(y)+smooth((y-739)/8)*(36+80*(pos[0]/.044)**2)
                    pos[2]=min(pos[2]*(1-.55*t)-.008*t,world(MID,y,depth)[2])
                blend=0 if top else float(smooth(t))
                ring.append(mesh.vertex(pos,mesh.uv[idx],{'head':1-blend,'neck':blend}))
            mesh.bridge(last,ring,reverse=top);last=ring
        mesh.f.extend((last[0],last[k],last[k+1]) for k in range(1,len(last)-1))
    mesh.detail_vertex_start=len(mesh.p)
    return mesh,feature_ids

def fibre(mesh,coords,radius):
    prev=None
    for j,p in enumerate(coords):
        d=coords[min(j+1,len(coords)-1)]-coords[max(0,j-1)];d/=max(1e-12,np.linalg.norm(d))
        normal=np.cross(d,[0,0,1.]);normal/=max(1e-12,np.linalg.norm(normal));bit=np.cross(d,normal)
        r=radius*(1-.94*(j/(len(coords)-1))**1.25)
        row=[mesh.vertex(p+r*(normal*np.cos(a)+bit*np.sin(a))) for a in (0,2.0944,4.1888)]
        if prev is not None:mesh.bridge(prev,row,reverse=True)
        prev=row

def build_brows(model,s):
    mesh=model.surface('Eyebrows','Brows')
    r=np.random.default_rng(1287)
    for xa,xb in [(202,357),(421,573)]:
        yy,xx=np.mgrid[289:348,xa:xb];rgb=s.ref.rgb[yy,xx].astype(float)
        ink=np.clip((133-rgb[:,:,0])/88,0,1.0)**2
        lo,hi=s.ref.bounds(yy);ink*=smooth((xx-lo-3)/10)*smooth((hi-xx-3)/10)
        guide=([(205,337),(230,323),(256,315),(280,315),(315,324),(340,330),(355,338)]
               if xa<390 else [(422,338),(441,327),(468,319),(496,314),(522,312),(547,318),(570,329)])
        mid=spline(guide)(xx)
        breadth=3.0+12*np.maximum(0,1-((xx-(299 if xa<390 else 482))/85)**2)
        ink*=smooth((breadth-np.abs(yy-mid))/3)
        pick=r.choice(xx.size,820,replace=True,p=(ink/ink.sum()).ravel())
        x=xx.ravel()[pick]+r.uniform(-.5,.5,len(pick));y=yy.ravel()[pick]+r.uniform(-.5,.5,len(pick))
        side=np.sign(x.mean()-MID)
        phase=np.clip((np.abs(x-MID)-36)/141,0,1)
        dx=side*(2.2+6.6*phase+r.normal(0,.7,len(pick)))
        dy=-5.4+9*phase+r.normal(0,.85,len(pick))
        for j in range(len(x)):
            xx1=x[j]+dx[j]*np.array([0,.52,1]);yy1=y[j]+dy[j]*np.array([0,.68,1])
            zz=s.p(xx1,yy1)-np.array([.34,.88,.46]);start=len(mesh.p)
            fibre(mesh,np.array([world(a,b,p) for a,b,p in zip(xx1,yy1,zz)]),r.uniform(.13,.33)*S)
            for k in range(start,len(mesh.p)):form_targets(mesh,k,x[j],y[j])
