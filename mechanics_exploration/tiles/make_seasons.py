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
    """A tile of only grass, in the pack's own painting: the trees, their trunks and their shadows are covered with
    pieces of the same tile's grass taken from beside them (texture by copying patches, the standard inpainting idea),
    so the painted light, the grass strokes and the rim stay as drawn."""
    from PIL import ImageFilter
    a=np.asarray(img.convert('RGBA')).astype(float)/255; h,s,v=rgb2hsv(a[...,:3])
    def grow(m,size): return np.asarray(Image.fromarray((m*255).astype('uint8')).filter(ImageFilter.MaxFilter(size)))>127
    tree=(h>=.35)&(h<.52)&(s>.2)
    tree=grow(tree,15)
    below=tree.copy()                                   # trunk and shadow hang below the crown
    for k in range(1,26): below[k:]|=tree[:-k]
    shade=below&(v<.62)|tree                           # what is under the crown and darker than the lit grass
    hole=grow(shade,9)
    inside=np.asarray(Image.fromarray((a[...,3]*255).astype('uint8')).filter(ImageFilter.MinFilter(25)))>127
    hole&=inside
    def blur(x,r): return np.asarray(Image.fromarray((np.clip(x,0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(r))).astype(float)/255
    keep=(~hole)&inside&(v>.45); w=blur(keep.astype(float),22); fill=a.copy()  # the soft painted grass around flows in
    for c in range(3): fill[...,c]=blur(a[...,c]*keep,22)/np.maximum(w,.05)
    soft=blur(hole.astype(float),2)[...,None]; out=a*(1-soft)+fill*soft
    # the pack's own grass strokes, copied from the drawn ones into the emptied places
    tuft=(20,70,56,98)                                   # left, top, right, bottom of a drawn stroke group
    x0,y0,x1,y1=tuft; patch=a[y0:y1,x0:x1]; m=blur((v[y0:y1,x0:x1]<.4).astype(float),.6)[...,None]  # only the strokes' ink
    for px,py in [(100,128),(160,150),(50,140)]:
        if hole[py:py+y1-y0,px:px+x1-x0].mean()>.5: out[py:py+y1-y0,px:px+x1-x0]=out[py:py+y1-y0,px:px+x1-x0]*(1-m)+patch*m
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
