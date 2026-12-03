"""Seasonal variants of the hex terrain tiles by per-pixel recolouring.
Model: 1. sort each pixel by hue into grass, foliage, sand, rock or snow; 2. move each class to that season's colour
(standard hue/saturation/value remap); 3. outlines and shadows (dark or grey pixels) stay as drawn."""
import sys, glob, os
import numpy as np
from PIL import Image

def rgb2hsv(rgb):
    mx=rgb.max(-1); mn=rgb.min(-1); d=mx-mn; r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    dd=np.where(d==0,1,d)
    h=np.where(mx==r,((g-b)/dd)%6,np.where(mx==g,(b-r)/dd+2,(r-g)/dd+4))/6
    return np.where(d==0,0,h), np.where(mx==0,0,d/np.where(mx==0,1,mx)), mx
def hsv2rgb(h,s,v):
    h=h%1; i=np.floor(h*6).astype(int)%6; f=h*6-np.floor(h*6); p=v*(1-s); q=v*(1-f*s); t=v*(1-(1-f)*s)
    out=np.zeros(h.shape+(3,))
    for k,(x,y,z) in enumerate([(v,t,p),(q,v,p),(p,v,t),(p,q,v),(t,p,v),(v,p,q)]):
        m=i==k; out[m]=np.stack([x[m],y[m],z[m]],-1)
    return out

SEASONS=['spring','summer','autumn','winter']
def snow(h,s,v,amount):  # blend towards blue-white snow, keeping the light and shade
    return h*0+.6, s*(1-amount)+.03*amount, np.clip(v*(1-amount)+(.8+.2*v)*amount,0,1)
def recolour(img,pack,season):
    a=np.asarray(img.convert('RGBA')).astype(float)/255; h,s,v=rgb2hsv(a[...,:3])
    ink=(v<.28)|(s<.10)&(pack!='tundra')             # outlines and greys stay
    grass=(h>.15)&(h<.35)&~ink; foliage=(h>=.35)&(h<.52)&~ink
    warm=((h<.15)|(h>.9))&~ink                         # sand, earth, rock
    cold=(h>=.52)&(h<.7)&(s>=.04)&(v>=.28)             # snow and ice
    H,S,V=h.copy(),s.copy(),v.copy(); snowy=np.zeros(h.shape)
    def put(m,nh,ns,nv): H[m],S[m],V[m]=nh[m],ns[m],np.clip(nv[m],0,1)
    if pack!='desert':                                 # plants of the land follow the season
        if season=='spring': put(grass,h*0+.30,s*.95,v*1.08); put(foliage,h*0+.33,s*.85,v*1.12)
        if season=='summer': put(grass,h*0+.30,s,v)  # the drawn grass is yellow-green (94 degrees); summer grass is green
        if season=='autumn': put(grass,h*0+.13,s*.85,v*.97); put(foliage,.015+(1-v)*.12+h*0,np.minimum(s*1.15,1),v*1.05)
        if season=='winter': put(grass,*snow(h,s,v,1)); put(foliage,h*0+.40,s*.5,v*.8); snowy=foliage*np.clip((v-.35)*2.6,0,.9)  # snow lies on the lit side of the trees
    if pack=='desert':
        if season=='spring': put(grass,h*0+.27,s,v*1.05)
        if season=='winter': put(warm,h,s*.7,v*1.03)
    if pack=='forest' and season=='winter': put(warm,*snow(h,s,v,.35))
    if pack=='mountain' and season=='winter': put(warm,*snow(h,s,v,np.clip((v-.22)*2.6,0,1)))
    if pack=='tundra' and season!='winter':            # the snow melts to moss and earth
        hue,sat={'spring':(.11,.30),'summer':(.20,.38),'autumn':(.06,.45)}[season]
        melt={'spring':.75,'summer':1,'autumn':1}[season]
        m=cold&~((season=='spring')&(v>.93))
        put(m,h*0+hue,s*0+sat*melt,v*.92)
    rgb=hsv2rgb(H,S,V); w=snowy[...,None]; rgb=rgb*(1-w)+np.array([.93,.95,.97])*w
    out=np.concatenate([rgb,a[...,3:]],-1)
    return Image.fromarray((out*255+.5).astype('uint8'),'RGBA')

def plain(img):
    """A tile of only grass: everything inside the rim (trees, tufts, shadows) is painted over with the grass around it.
    Standard technique: normalized convolution (blur the grass alone, divide by the blurred grass mask)."""
    from PIL import ImageFilter
    a=np.asarray(img.convert('RGBA')).astype(float)/255; h,s,v=rgb2hsv(a[...,:3])
    alpha=Image.fromarray((a[...,3]*255).astype('uint8'))
    inside=np.asarray(alpha.filter(ImageFilter.MinFilter(17))).astype(float)/255>.5    # the rim (8 px) stays as drawn
    grass=(h>.15)&(h<.35)&(v>.62)&(s>.2)
    def blur(x,r): return np.asarray(Image.fromarray((x*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
    w=blur(grass.astype(float),40)+1e-6; out=a.copy()
    for c in range(3): out[...,c]=np.where(inside,blur(a[...,c]*grass,40)/w,a[...,c])
    return Image.fromarray((np.clip(out,0,1)*255+.5).astype('uint8'),'RGBA')

if __name__=='__main__':
    src,dst=sys.argv[1],sys.argv[2]
    few=glob.glob(os.path.join(src,'forestPack','forest_*_fewTrees.png'))[0]   # the pack has no tile of only grass: make one
    plain(Image.open(few)).save(os.path.join(src,'forestPack','forest_21_plain.png'))
    for f in sorted(glob.glob(os.path.join(src,'*Pack','*.png'))):
        pack=os.path.basename(os.path.dirname(f))[:-4]; im=Image.open(f)
        for se in SEASONS:
            o=os.path.join(dst,se,pack); os.makedirs(o,exist_ok=True)
            recolour(im,pack,se).save(os.path.join(o,os.path.basename(f)[:-4]+'.webp'),quality=85,method=4)
