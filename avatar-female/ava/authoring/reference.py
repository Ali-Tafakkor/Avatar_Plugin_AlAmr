"""Ava's two photographic coordinate systems. All stations are native image pixels."""
import numpy as np
from PIL import Image
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d

S=.000318
MID=390.
ORIGIN=974.
TOP=.0+1.700

def spline(points):
    a=np.asarray(points,float)
    f=PchipInterpolator(a[:,0],a[:,1])
    return lambda v:f(np.clip(v,a[0,0],a[-1,0]))

side_row=spline([(15,16),(115,113),(180,177),(260,257),(320,320),(350,350),(379,377),
                 (400,399),(452,446),(485,477),(506,496),(525,518.5),(539,533),
                 (558,552),(577,568.5),(601,591.5),(636,629),(657,649),(685,679),
                 (714,706),(737,725),(815,801),(1050,1025)])

def world(x,y,p):
    return np.array([(x-MID)*S,TOP-(y-16)*S,.062+(ORIGIN-p)*S])

def photo_uv(x,y):
    return ((x-75)/630,(y-88)/690)

def read_contour(image,rows,left,right,threshold,outer=False):
    out=[]
    for y in rows:
        line=image[y,left:right].astype(float)
        if outer:
            mask=line.max(axis=1)<threshold
        else:
            mask=(line[:,0]-line[:,2]>threshold)&(line[:,0]>78)
        hits=np.flatnonzero(mask)
        if len(hits):out.append([y,left+hits[0],left+hits[-1]])
    out=np.asarray(out,float)
    sample=np.unique(np.r_[np.arange(0,len(out),3),len(out)-1])
    return [spline(list(zip(out[sample,0],gaussian_filter1d(out[:,k],3.7 if outer else 2.)[sample]))) for k in (1,2)]

class Aperture:
    """Two independent traced boundaries between the medial and lateral endpoints."""
    def __init__(self,top,bottom,count=96):
        self.top=spline(top);self.bottom=spline(bottom)
        self.left,self.right=top[0][0],top[-1][0]
        self.center=(self.right+self.left)/2
        self.angle=np.linspace(0,2*np.pi,count,endpoint=False)
        t=np.cos(self.angle)
        x=self.center+(self.right-self.left)*.5*t
        self.loop=np.c_[x,np.where(np.sin(self.angle)>=0,self.top(x),self.bottom(x))]

    def includes(self,p,pad=0.):
        x,y=p.T
        return (x>self.left-pad)&(x<self.right+pad)&(y>self.top(x)-pad)&(y<self.bottom(x)+pad)

def traced_eyes():
    return [
        Aperture([(245,385),(251,379),(259,372),(267,367),(279,363),(291,362.1),
                  (302,363.8),(314,370),(325,379),(334,386),(340,390.5)],
                 [(245,385),(253,389),(269,394),(282,397.0),(293,398),(305,395.6),
                  (319,393.3),(333,391.7),(340,390.5)]),
        Aperture([(438,389.5),(445,382),(454,374),(467,364),(479,361),(488,360.5),
                  (501,362),(512,366),(523,371),(532,378),(539,382.4)],
                 [(438,389.5),(449,390.6),(461,392.4),(474,395.8),(488,397.4),
                  (501,396.6),(513,393.8),(526,388.4),(539,382.4)])]

def expanded(feature,scale_x,up,down):
    x=np.linspace(feature.left,feature.right,31)
    mid=(feature.top(x)+feature.bottom(x))*.5
    c=feature.center
    phase=np.sqrt(np.clip(1-((x-c)/((feature.right-feature.left)*.5))**2,0,1))
    dest=c+(x-c)*scale_x
    return Aperture(np.c_[dest,mid+(feature.top(x)-mid)*1.1-up*phase],
                    np.c_[dest,mid+(feature.bottom(x)-mid)*1.1+down*phase],len(feature.loop))

lip_seam=spline([(312,588.4),(319,589.4),(331,593.8),(343,596.8),(357,599.4),
                 (374,600.9),(389,602.4),(398,602.7),(412,600.8),(429,598.2),
                 (444,594.7),(460,589.6),(473,583.0)])
lips=Aperture([(312,588.4),(326,587.8),(342,584.0),(356,580.7),(370,576.8),(378,576.9),
               (391,581.8),(398,582),(413,576.7),(421,576.6),(435,580.2),(449,582.7),
               (463,582.8),(473,583.0)],
              [(312,588.4),(324,595.6),(336,607.7),(351,622.0),(371,632.4),
               (390,636.1),(407,636.9),(422,631.1),(439,620.3),(454,606.7),(467,590.8),(473,583.0)],128)

nostrils=[
    Aperture([(348.5,524),(353,520.8),(360,520.4),(368,522.1),(374.5,527.2)],
             [(348.5,524),(354,527.6),(364,530),(371,529.5),(374.5,527.2)],64),
    Aperture([(409.3,527),(415.6,521.4),(424.2,519.3),(432.5,519.7),(437,521.7)],
             [(409.3,527),(413.8,529.1),(422,527.2),(431,525.6),(437,521.7)],64)]

class Portrait:
    def __init__(self,path):
        self.rgb=np.asarray(Image.open(path).convert('RGB'))
        self.eyes=traced_eyes()
        self.orbits=[expanded(e,1.31,22,25) for e in self.eyes]
        self.oral=expanded(lips,1.18,13,16)
        self.tip,self.side_rim=read_contour(self.rgb,range(153,726),835,1201,34)
        l,r=read_contour(self.rgb,range(178,737),155,621,34)
        rows=np.arange(353,736,2.)
        # The opening includes the small visible hairline above her forehead.
        lpoints=[(108,388),(115,350),(128,319),(145,286),(165,261),(185,242),
                 (207,224),(230,211),(257,199),(284,189),(315,183),(340,183)]
        rpoints=[(108,388),(115,431),(128,461),(145,484),(165,505),(185,524),
                 (207,540),(230,552),(257,564),(284,575),(315,583),(340,586)]
        self.left=spline(lpoints+list(zip(rows,l(rows)))+[(739,397)])
        self.right=spline(rpoints+list(zip(rows,r(rows)))+[(739,397)])
        # Under the jaw the skin is in deep shadow. Track the warm tissue edge
        # separately from the bright central profile, right up to the black cloth.
        jaw_rows=np.arange(646,727)
        jaw_edge=[]
        for row in jaw_rows:
            line=self.rgb[row,915:1185].astype(float)
            warm=np.flatnonzero((line[:,0]-line[:,2]>19)&(line[:,0]>39))
            jaw_edge.append(915+warm[-1])
        jaw=spline(list(zip(jaw_rows,gaussian_filter1d(jaw_edge,1.3))))
        temple=[]
        for v in np.arange(184.,739.,2):
            h=side_row(v);t=np.clip((h-650)/24,0,1)
            temple.append((v,float((1-t)*self.side_rim(h)+t*jaw(h))))
        self.temple=spline([(106,928),(125,925),(146,939),(171,961)]+temple+[(739,1056)])
        self.rim_top=108.;self.rim_bottom=739.
        self.outer_left,self.outer_right=read_contour(self.rgb,range(17,820),0,768,101,True)
        self.forward_cap,self.rear_cap=read_contour(self.rgb,range(19,195),772,1536,104,True)
        self.holes=[*self.orbits,self.oral,*nostrils]

    def bounds(self,v):
        lo=self.left(v);hi=self.right(v)
        return np.minimum(lo,hi),np.maximum(lo,hi)

    def forward(self,v):
        v=np.asarray(v)
        return self.tip(side_row(v))
