"""Pigmentation of separate anatomical surfaces, sampled from Ava's own diptych."""
import numpy as np
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter, map_coordinates
from scipy.interpolate import LinearNDInterpolator
from reference import MID, ORIGIN, S, TOP, side_row, lips, nostrils, Aperture
from features import IRISES

def sample(image,x,y):
    p=[y,x]
    return np.stack([map_coordinates(image[:,:,i],p,order=1,mode='nearest') for i in range(3)],axis=-1)

def extend(image,valid):
    nearest=distance_transform_edt(~valid,return_distances=False,return_indices=True)
    return image[nearest[0],nearest[1]]

def linear(rgb):
    a=np.asarray(rgb)/255.
    return np.where(a<.04045,a/12.92,((a+.055)/1.055)**2.4)

def display(rgb):
    a=np.maximum(0,rgb)
    return 255*np.where(a<=.0031308,12.92*a,1.055*np.maximum(a,0)**(1/2.4)-.055)

class Pigment:
    def __init__(self,s,response=None):
        self.ref=s.ref
        self.rgb=s.ref.rgb.astype(float)
        self.front=linear(self.rgb[:,:768]);self.profile=linear(self.rgb[:,768:])
        if response:
            for name,img in [('front',self.front),('side',self.profile)]:
                # The grey pass provides only diffuse irradiance and self-shadow.
                # Skin pigmentation remains independently relightable in the GLB.
                grey=np.array(Image.open(response/('response-'+name+'.png')).convert('RGB')).astype(float)
                response_map=linear(grey).mean(axis=-1)/.45
                response_map=gaussian_filter(response_map,1.6)
                np.divide(img,np.clip(response_map,.41,1.52)[:,:,None],out=img)
        y,x=np.mgrid[:1024,:768]
        within=(x>148)&(x<640)&(y>102)&(y<743)
        lo,hi=s.ref.bounds(y)
        within&=(x>lo-1)&(x<hi+1)
        red=self.rgb[:,:768,0]-self.rgb[:,:768,2]
        self.face_valid=within&((red>23)|(y<353))
        for opening in [*s.ref.eyes,lips,*nostrils]:
            self.face_valid&=~opening.includes(np.c_[x.ravel(),y.ravel()],.1).reshape(x.shape)
        back=self.rgb[:,768:]
        self.side_valid=(back[:,:,0]-back[:,:,2]>32)&(back[:,:,0]>84)&(x>72)&(x<436)&(y>145)&(y<725)
        # Exclude eyebrow, eye, hairline, nasal vestibule and vermilion in profile.
        self.side_valid&=~(((x+768-967)/66)**2+((y-322)/22)**2<1)
        aperture=Aperture([(946,355),(957,355),(970,360),(981,367),(993,373),(1008,381)],
                          [(946,355),(956,368),(960,398),(974,395),(991,386),(1008,381)])
        self.side_valid&=~aperture.includes(np.c_[x.ravel()+768,y.ravel()],2).reshape(x.shape)
        self.side_valid&=~(((x+768-900)/32)**2+((y-518)/11)**2<1)
        self.side_valid&=~(((x+768-942)/52)**2+((y-596)/40)**2<1)
        self.safe_front=extend(self.front,self.face_valid)
        self.safe_side=extend(self.profile,self.side_valid)

    def skin(self,s,m):
        h,w=1152,1024;y,x=np.mgrid[:h,:w];xx=75+(x+.5)/w*630;yy=88+(y+.5)/h*690
        front=sample(self.safe_front,xx,yy)
        # Map the actual eyelids, philtrum and alae after sculpt registration.
        # Their own UV-to-position correspondence includes the turned lid rims.
        surface=next(part for part in m.parts if part.name=='AvaFace')
        xyz=np.asarray(surface.p);uv=np.asarray(surface.uv)*[630,690]+[75,88]
        chart=np.c_[MID+xyz[:,0]/S,16+(TOP-xyz[:,1])/S]
        indices=np.arange(len(uv))
        exposed=((indices<surface.front_vertex_count)|(indices>=surface.detail_vertex_start))&(np.max(np.abs(uv-chart),axis=1)<.25)
        sites,ids=np.unique(np.round(uv[exposed],4),axis=0,return_inverse=True)
        depths=np.full(len(sites),np.inf)
        np.minimum.at(depths,ids,ORIGIN-(xyz[exposed,2]-.062)/S)
        measured=LinearNDInterpolator(sites,depths)(xx,yy)
        p=np.where(np.isfinite(measured),measured,s.p(xx,yy))
        slope=np.gradient(gaussian_filter(p,2),axis=1)*w/630
        side=sample(self.safe_side,p-768,side_row(yy))
        valid=map_coordinates(gaussian_filter(self.side_valid.astype(float),3),[side_row(yy),p-768],order=1,mode='nearest')
        # Profile pigment is strongest on the lateral ala, cheek and lower jaw.
        # Eye-adjacent tissue and the vermilion transitions are charted frontally.
        contribution=np.clip((np.abs(slope)-.38)/1.65,0,1)*np.clip((valid-.73)/.23,0,1)*.84
        ax=np.abs(xx-390)
        contribution*=1-.42*np.exp(-.5*((ax-99)/53)**2-.5*((yy-379)/35)**2)
        adc=front*(1-contribution[:,:,None])+side*contribution[:,:,None]
        rng=np.random.default_rng(2831)
        brow=(yy>296)&(yy<348)&(ax>34)&(ax<186)&(adc[:,:,0]<.16)
        adc+=gaussian_filter(brow.astype(float),1.2)[:,:,None]*np.array([.012,.009,.006])
        noise=rng.normal(size=(h,w))
        rgb=display(adc)+noise[:,:,None]*[.60,.53,.45]
        tex=m.texture('Ava • cheek, forehead and orbital skin pigment',rgb.clip(0,255),True)
        high=np.log(np.maximum(.012,adc@np.array([.26,.60,.14])))
        micro=np.clip(high-gaussian_filter(high,2),-.10,.10)
        pore=gaussian_filter(noise,.68)
        relief=1.1*micro+.24*pore-.55*np.maximum(0,-pore-.20)**1.4
        dy,dx=np.gradient(relief)
        n=m.texture('Ava • separate pore microrelief',np.dstack((128-30*dx,128+30*dy,np.zeros_like(dx)+254)).clip(0,255),True)
        m.mat('Skin','ffffff',.56,tex,(n,.52),spec=.31)
        rough=(.94-.17*np.exp(-.5*((xx-390)/46)**2-.5*((yy-480)/83)**2)+.030*pore).clip(.69,1)
        packed=255*np.dstack((np.ones_like(rough),rough,np.zeros_like(rough)))
        m.doc['materials'][-1]['pbrMetallicRoughness']['metallicRoughnessTexture']={'index':m.texture('Ava • skin roughness',packed,True)}

    def eyes(self,m):
        n=320;iy,ix=np.mgrid[:n,:n]
        for j,eye in enumerate(self.ref.eyes):
            name='Right' if j==0 else 'Left';cx,cy,r=IRISES[j]
            sx=eye.left-3+(ix+.5)/n*(eye.right-eye.left+6);sy=346+(iy+.5)/n*65
            tex=sample(self.front,sx,sy)
            valid=(sy>eye.top(sx)+1.15)&(sy<eye.bottom(sx)-.85)&(sx>eye.left+1)&(sx<eye.right-1)&(np.hypot(sx-cx,sy-cy)>r+1.15)
            tex=extend(tex,valid)
            m.mat('Sclera'+name,'ffffff',.42,m.texture('Ava • sclera '+name,display(tex).clip(0,255),True),spec=.18)
            u=((ix+.5)/n-.5)/.49;v=((iy+.5)/n-.5)/.49;rr=np.hypot(u,v)
            fx=cx+u*r;fy=cy+v*r
            rgb=sample(self.rgb,fx,fy)
            clean=(fy>=eye.top(fx)+.85)&(fy<=eye.bottom(fx)-.55)&(rr<=1)
            glint=(rgb[:,:,2]>rgb[:,:,0]*.91)&(rgb[:,:,2]>47)&(rr<.92)
            mirror=sample(self.rgb,cx-u*r,cy+np.abs(v)*r)
            rgb=np.where((~clean|glint)[:,:,None],mirror,rgb)
            rim=np.clip((rr-.91)/.085,0,1)
            rgb=rgb*(1-.45*rim[:,:,None])
            rays=np.sin(np.arctan2(v,u)*135+np.sin(rr*16+np.arctan2(v,u)*11))
            rgb+=rays[:,:,None]*np.clip((rr-.39)*4,0,1)[:,:,None]*np.array([2.6,1.7,1])
            m.mat('Iris'+name,'e0d7d1',.33,m.texture('Ava • brown limbus, stroma and pupil '+name,rgb.clip(0,255)),spec=.12)
            m.doc['materials'][-1]['extensions']['KHR_materials_clearcoat']={'clearcoatFactor':.075,'clearcoatRoughnessFactor':.08}
        m.doc['extensionsUsed'].append('KHR_materials_clearcoat')

    def mouth(self,m):
        y,x=np.mgrid[:400,:680];xx=300+(x+.5)/680*184;yy=560+(y+.5)/400*91
        col=sample(self.front,xx,yy)
        pigment=display(col)
        dy,dx=np.gradient(gaussian_filter(pigment.mean(axis=-1),.85))
        normal=m.texture('Ava • vermilion striations',np.dstack((128-1.6*dx,128+1.6*dy,np.zeros_like(dy)+254)).clip(0,255),True)
        m.mat('Lips','ffffff',.47,m.texture('Ava • lip pigmentation',pigment.clip(0,255),True),(normal,.41),spec=.35)
        m.mat('Brows','2b201b',.86,double=True,spec=.2)
        m.mat('Lashes','2c211d',.61,double=True,spec=.22)
        m.mat('Nasal interior','694639',.90,double=True)
        m.mat('Mouth interior','44272a',.84,double=True)
        m.mat('Teeth','d8cdbb',.50)
        m.mat('Hand skin','c29377',.58)
