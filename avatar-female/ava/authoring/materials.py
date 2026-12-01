import numpy as np
from scipy.ndimage import gaussian_filter

def cloth_materials(m):
    rng=np.random.default_rng(49)
    h=512; y,x=np.mgrid[:h,:h]
    yarn=np.sin(2*np.pi*x/4.0+.45*np.sin(2*np.pi*y/32))*np.sin(2*np.pi*y/4)
    twill=np.sin(2*np.pi*(x-y)/9.84615)
    noise=gaussian_filter(rng.normal(size=(h,h)),.60)
    fiber=yarn*.52+twill*.26+noise*.44
    dy,dx=np.gradient(fiber)
    norm=m.texture('Textile weave - normal',np.dstack((128-23*dx,128+23*dy,np.zeros_like(dx)+253)).clip(0,255),True)
    h=1024;w=1536;yy,xx=np.mgrid[:h,:w];v=(yy+.5)/h;u=(xx+.5)/w;edge=np.minimum(u,1-u)
    grain=rng.normal(size=(h,w));cross=np.sin(xx*np.pi*.81)*np.cos(yy*np.pi*.74)
    nap=gaussian_filter(grain,3.2)*16+grain*3.1+cross*2.8
    cloth=242+nap
    opening=np.clip((v-.12)*75,0,1)*np.clip((.568-v)*80,0,1)
    cloth-=opening*(40*np.exp(-(edge/.0027)**2)+23*np.exp(-((edge-.008)/.0011)**2))
    cloth+=opening*6*np.exp(-((edge-.005)/.0025)**2)
    cloth-=np.clip((v-.56)*100,0,1)*23*np.exp(-(edge/.0024)**2)
    cloth-=19*np.exp(-((v-.984)/.002)**2)
    m.mat('Charcoal maghnaeh','2b2a2e',.90,m.texture('Scarf weave and turned facing',np.repeat(cloth[:,:,None],3,axis=2).clip(0,255),True),normal=(norm,.40),double=True,spec=.18)
    m.doc['materials'][-1]['extensions']['KHR_materials_sheen']={'sheenColorFactor':[.052,.051,.056],'sheenRoughnessFactor':.83}
    m.doc['extensionsUsed'].append('KHR_materials_sheen')
    m.mat('Navy manteau','24283b',.85,normal=(norm,.45),double=True,spec=.20)
    m.mat('Tailored trousers','242429',.88,normal=(norm,.38),double=True,spec=.19)
    m.mat('Black leather','252429',.42)
    m.mat('Shoe outsole','222124',.72)
    # Front placket and pocket welts are pigment in the garment UV, including their stitching.
    h=1024;w=1536;v,u=np.mgrid[:h,:w];f=(u+.5)/w;v=(v+.5)/h
    a=(f-.5)*2*np.pi
    pigment=np.full((h,w),246.) + rng.normal(0,1.5,(h,w))
    for line in [-.092,.092]:
        pigment-=38*np.exp(-((a-line)/.006)**2)+10*np.exp(-((a-line-.009)/.006)**2)
        pigment+=7*np.exp(-((a-line+.010)/.008)**2)
    for side in (-1,1):
        t=np.clip((v-.41)/.147,0,1)
        path=side*(1.04+.15*t)
        mask=np.clip((v-.408)*320,0,1)*np.clip((.561-v)*320,0,1)
        pigment-=mask*(40*np.exp(-((a-path)/.017)**2)+10*np.exp(-((a-path-.023)/.015)**2))
    pigment-=14*np.exp(-((v-.982)/.0025)**2)
    al=m.texture('Manteau placket and welt stitching',np.repeat(pigment[:,:,None],3,axis=2).clip(0,255),True)
    # Body and sleeves share the navy dye; the sleeves use unprinted fabric.
    m.mat('Navy manteau panels','24283b',.85,texture=al,double=True,spec=.20)
