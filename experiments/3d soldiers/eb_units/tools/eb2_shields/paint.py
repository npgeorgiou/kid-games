"""A figure (animal, person, thing) taken from the mod's own paint by its colours.
Standard technique: nearest-mean colour segmentation (seeded k-means), then the smooth contour between the two sets.
1. cage = the corners of the area the figure lies in (hundredths of the shield's height, middle 0,0; two corners = a box, 'o x,y a,b' = an oval round x,y); inks = the colours of the figure, grounds = the colours
   round it and of its pen lines (each as three hex digits, 'eed 953'); each colour settles on the paint inside the cage.
2. A point belongs to the nearer set; the picture is enlarged first, so the edge between them is smooth.
   The pictures are 320 or 640 points wide (the mod's own paint, where it is finer): both are enlarged to the same size first.
3. speck = smallest piece of ink kept, hole = smallest gap kept (areas in the same units); pen = the thin inner lines cut out too: how much darker (below 0: lighter)
   than the figure round them they are;
   thin = a line drawing on a shaded ground: only what is that much darker (below 0: lighter) than all round it, its lines up to wide."""
import os,functools
import numpy as np,cv2,contourpy
from PIL import Image
from shapely import affinity
from shapely.geometry import Polygon,MultiPoint
from shapely.ops import unary_union
ORIGINALS=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','symbols','originals','eb2')
lab=lambda c:cv2.cvtColor(np.asarray(c,np.float32)/255,cv2.COLOR_RGB2LAB)
@functools.lru_cache(4)
def picture(no):return np.array(Image.open(os.path.join(ORIGINALS,f'{no}.webp')).convert('RGB'))
def scale(im):return max(im.shape[:2])/100
@functools.lru_cache(64)
def outline(no):
    """The shield itself, cut from the pale paper behind it; 100 high."""
    im=picture(no);H,W=im.shape[:2];k=scale(im);far=np.linalg.norm(lab(im)-lab(np.array([[[248,246,240]]])),axis=2)>7
    m=cv2.morphologyEx(far.astype(np.uint8),cv2.MORPH_OPEN,np.ones((5,5),np.uint8));ys,xs=np.nonzero(m);h=MultiPoint([((x-W/2+.5)/k,(y-H/2+.5)/k) for y in np.unique(ys) for x in (xs[ys==y].min(),xs[ys==y].max())]).convex_hull
    return h.buffer(-.6)
def rings(f,level,k,x0,y0,least):
    out=[]
    for l in contourpy.contour_generator(z=np.pad(f,1,constant_values=-9)).lines(level):
        if len(l)<8:continue
        q=Polygon((l-1)/k+[x0,y0]).buffer(0)
        if q.area>=least:out.append(q)
    return out
def taken(no,cage,inks,grounds,speck=.5,hole=.12,soft=1.,pen=0,thin=0,wide=1.6):
    im=picture(no);H,W=im.shape[:2];k=scale(im);UP=max(1,round(25.6/k));C=np.array([[float(a) for a in q.split(',')] for q in cage.strip('o ').split()])
    if cage[0]=='o':(a,b),(c,d)=C;t=np.linspace(0,2*np.pi,49)[:-1];C=np.stack([a+c*np.cos(t),b+d*np.sin(t)],1)
    if len(C)==2:(a,b),(c,d)=C;C=np.array([(a,b),(c,b),(c,d),(a,d)])
    x0,y0=np.floor((C.min(0)-1)*k+[W/2,H/2]).astype(int);x1,y1=np.ceil((C.max(0)+1)*k+[W/2,H/2]).astype(int);x0,y0,x1,y1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    c=cv2.resize(im[y0:y1,x0:x1],None,fx=UP,fy=UP,interpolation=cv2.INTER_CUBIC);c=cv2.bilateralFilter(c,9,22,6);L=lab(c);K=k*UP
    inside=np.zeros(L.shape[:2],np.uint8);cv2.fillPoly(inside,[((C*k+[W/2,H/2]-[x0,y0])*UP).round().astype(np.int32)],1);inside=inside>0
    seeds=[s for s in (inks+' '+grounds).split()];n=len(inks.split());M=np.array([lab(np.array([[[int(a,16)*17 for a in s]]]))[0,0] for s in seeds]);M0=M.copy();P=L[inside][::7]
    for _ in range(6):                                                                  # each colour moves to the paint nearest to it, not far from where it was named
        w=np.linalg.norm(P[:,None]-M[None],axis=2).argmin(1)
        for i in range(len(M)):
            if (w==i).sum()>20:m=np.median(P[w==i],0);d=m-M0[i];M[i]=M0[i]+d*min(1,16/(np.linalg.norm(d)+1e-6))
    D=np.stack([np.linalg.norm(L-m,axis=2) for m in M],2);f=np.clip(D[...,n:].min(2)-D[...,:n].min(2),-12,12);f=cv2.GaussianBlur(f,(0,0),UP*.45*soft);f[~inside]=-9
    if thin:g=cv2.GaussianBlur(L[...,0],(0,0),UP*.4);d=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT if thin>0 else cv2.MORPH_TOPHAT,cv2.getStructuringElement(2,(int(wide*2*K)|1,)*2));f=cv2.GaussianBlur(d-abs(thin),(0,0),UP*.3);f[~inside]=-9
    if pen:
        g=cv2.GaussianBlur(L[...,0],(0,0),UP*.35);d=cv2.morphologyEx(g,cv2.MORPH_BLACKHAT if pen>0 else cv2.MORPH_TOPHAT,cv2.getStructuringElement(2,(int(1.3*K)|1,)*2));f=np.minimum(f,cv2.GaussianBlur(abs(pen)-d,(0,0),UP*.3))
    X,Y=(x0-W/2)/k,(y0-H/2)/k;g=Polygon()
    for q in sorted(rings(f,0,K,X,Y,min(speck,hole)),key=lambda p:-p.area):g=g.symmetric_difference(q)
    out=[]
    for p in getattr(g,'geoms',[g]):
        if p.area>=speck:out.append(Polygon(p.exterior,[h for h in p.interiors if Polygon(h).area>=hole]))
    out.sort(key=lambda p:-p.area);kept=[]
    for p in out:                                                                       # a crumb that touches nothing bigger is wear of the paint, not drawing
        if thin or p.area>=.02*out[0].area or any(p.distance(q)<1.1 for q in kept):kept.append(p)
    return unary_union(kept).simplify(.03) if kept else Polygon()
