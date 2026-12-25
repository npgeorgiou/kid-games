"""Step 2c: pteryges. The mod paints them on its skirts, so every painted strip is traced here and becomes a real strip hanging around the user's base body.

1. ROWS: the strips of one half of each design, front to back, read off the unrolled skirt (750 pixels = 180 degrees, 750 pixels = 1 EB unit down from z .13):
   (left, right, bottom) of each strip's lower edge, plus the row's top and the shape of its tips.
2. A row goes all the way round: as many strips of that width as fit, edge to edge, with their own lengths; the mod leaves the front open only to save paint.
3. A strip hangs from the waist: outward with the hips, then straight down, each row on top of the one before it, a half strip further round.
"""
import os,sys,json,pickle;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lib import cult
from paint import wearers
R=json.load(open(os.environ['ACC_WORK']+'/ref.json'))['BASE BODY.001'];V=np.array(R['v'])
GAP,LAYER,THICK=.016,.012,.012
WAIST,LONG=.768,1.25                                                              # where they hang from, and how much longer than on the mod's short skirts
# rows from the skirt outwards: (top, tip, strips)
ROWS={
 (11,97):[(38,'square',[(78,130,200),(160,208,190),(240,290,207),(312,365,197),(430,490,207),(505,575,205),(620,705,207)]),
          (38,'square',[(107,160,165),(203,250,168),(285,322,167),(365,410,172),(465,515,182),(572,645,170)])],
 (13,):[(25,'square',[(45,105,218),(125,180,215),(197,245,210),(262,335,203),(360,430,195),(445,500,200),(512,580,195),(590,665,200)]),
        (25,'square',[(78,135,130),(153,200,127),(222,280,130),(295,365,122),(378,440,135),(455,515,150),(545,620,135)])],
 (43,):[(45,'square',[(75,123,192),(127,178,195),(188,240,192),(250,330,185),(340,435,187),(442,515,192),(522,575,192),(585,685,193)]),
        (45,'square',[(85,138,137),(147,210,133),(218,265,135),(283,375,137),(385,463,148),(475,532,156),(547,625,150)])],
 (45,):[(60,'pointed',[(98,168,232),(180,235,228),(255,345,225),(360,450,228),(462,530,235),(550,672,235)])],
 (53,):[(70,'square',[(60,150,207),(156,240,205),(246,345,203),(351,440,205),(451,545,207),(552,650,207)]),
        (70,'square',[(60,150,132),(156,240,130),(246,345,128),(351,440,130),(451,545,132),(552,650,132)])],
 (62,):[(100,'square',[(125,180,277),(193,240,283),(280,350,262),(385,450,280),(472,535,267),(567,660,280)]),
        (100,'square',[(90,138,230),(162,210,218),(228,285,235),(320,395,222),(418,485,213),(505,590,222),(606,695,235)]),
        (100,'square',[(108,162,180),(183,235,190),(250,327,193),(360,437,175),(455,512,185),(535,635,163)])],
 (89,):[(5,'square',[(60,128,188),(140,203,187),(215,280,182),(292,378,180),(390,465,180),(477,550,175),(560,640,178),(650,720,178)]),
        (5,'square',[(85,155,113),(175,235,110),(250,325,115),(342,415,125),(430,500,133),(525,600,127),(620,690,125)])],
 (91,):[(65,'square',[(95,150,230),(170,225,225),(240,302,233),(330,392,228),(417,487,215),(505,582,228),(610,700,252)]),
        (65,'square',[(133,185,175),(210,265,183),(285,345,183),(367,435,167),(455,515,187),(540,640,180)])],
 (92,):[(5,'square',[(65,130,188),(142,200,180),(210,267,180),(280,368,180),(378,455,185),(463,530,185),(550,660,187),(680,740,185)]),
        (5,'square',[(48,92,150),(102,160,147),(170,238,143),(248,322,143),(335,410,145),(418,487,147),(495,610,150),(618,720,148)])],
 (95,):[(35,'square',[(82,145,212),(157,215,210),(230,285,205),(300,365,212),(383,470,218),(488,570,212),(580,680,228)]),
        (35,'square',[(107,165,167),(195,242,177),(262,330,165),(343,415,165),(447,502,175),(522,610,165)])],
 (100,):[(40,'square',[(78,135,188),(153,205,182),(215,275,180),(285,370,170),(380,460,175),(465,530,170),(550,640,182),(655,740,172)]),
         (40,'square',[(100,160,105),(165,230,98),(237,305,105),(312,400,110),(405,470,122),(475,565,125),(577,685,118)]),
         (15,'pointed',[(95,150,75),(160,210,67),(228,280,70),(298,350,48),(362,410,48),(418,470,48),(480,540,48),(577,660,50)])],
 (101,):[(140,'square',[(105,155,255),(197,240,258),(318,358,250),(442,498,258),(553,598,262),(663,705,265)]),
         (140,'square',[(60,103,228),(158,195,225),(243,315,230),(360,440,240),(500,550,245),(600,660,238)]),
         (20,'square',[(108,156,155),(197,245,152),(317,340,155),(402,478,160),(537,595,160),(667,705,160)]),
         (20,'square',[(57,106,132),(158,195,135),(247,315,143),(342,400,145),(480,535,150),(597,665,143)])]}
ALSO={(11,97):[11,97,(12,'^Thorakitai'),15,86,93]}                             # more units with the same strips
height=lambda y:np.interp(.13-y/750,[-.46,-.05,.13,.30],[.30,.62,.80,1.02])
# the body's outline from above, slice by slice: how far out it reaches in each direction, never less than higher up
T=np.array([(p[0],p[i],p[i+1]) for p in R['polys'] for i in range(1,len(p)-1)])
Z=np.arange(.84,.28,-.02);DIR=np.linspace(0,np.pi,91)
def outline(z):
    pts=[]
    for a,b in ((0,1),(1,2),(2,0)):
        A,B=V[T[:,a]],V[T[:,b]];s=(A[:,2]-z)*(B[:,2]-z)<0;t=((z-A[s,2])/(B[s,2]-A[s,2]))[:,None];pts.append(A[s]+(B[s]-A[s])*t)
    P=np.concatenate(pts);P=P[abs(P[:,0])<.5];P=np.concatenate([P,P*[-1,1,1]])[:,:2]
    import cv2;H=cv2.convexHull(P.astype(np.float32))[:,0];out=[]
    for d in DIR:
        u=np.array([np.sin(d),np.cos(d)]);best=0
        for p,q in zip(H,np.roll(H,-1,0)):
            m=np.array([u,p-q]).T
            if abs(np.linalg.det(m))<1e-9: continue
            r,s=np.linalg.solve(m,p)
            if r>0 and -1e-6<=s<=1+1e-6: best=max(best,r)
        out.append(best)
    return out
FAR=np.maximum.accumulate(np.array([outline(z) for z in Z]),0)
from scipy.ndimage import gaussian_filter1d,maximum_filter1d
FAR=gaussian_filter1d(maximum_filter1d(FAR,9,axis=1,mode='reflect'),5,axis=1,mode='reflect')     # rounder than the body: cloth does not follow its corners
def far(d,z): return np.array([np.interp(z,Z[::-1],np.array([np.interp(d,DIR,r) for r in FAR])[::-1])])[0]
HALF=np.array([far(np.pi/2,.65),(far(0,.65)+far(np.pi,.65))/2])
_a=np.linspace(0,2*np.pi,721);_xy=np.stack([HALF[0]*np.sin(_a),HALF[1]*np.cos(_a)],1);_way=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(_xy,axis=0),axis=1))])
def turn(share):
    """Direction (0 = front) after that share of the way round the hips."""
    w=np.interp(np.asarray(share)%1,_way/_way[-1],np.arange(721));return np.unwrap(np.arctan2(np.interp(w,np.arange(721),_xy[:,0]),np.interp(w,np.arange(721),_xy[:,1])))
def strip(l,r,top,bottom,layer,tip):
    zt=WAIST if top<130 else height(top);zb=zt-(height(top)-height(bottom))*LONG;P=[]
    levels=[0,.5,1] if tip=='square' else [0,.5,.86,1]
    for k in levels:
        z=zt+(zb-zt)*k;D=turn([l,r])
        if tip=='pointed' and k==1: D=np.array([D.mean()]*2)
        rad=np.array([far(abs(d),z) for d in D])
        ends=np.stack([np.sin(D)*rad,np.cos(D)*rad],1);push=0
        for s in (.25,.5,.75):                                            # a flat strip must clear the body's corners between its edges too
            m=ends[0]*(1-s)+ends[1]*s;push=max(push,far(abs(np.arctan2(*m)),z)-np.linalg.norm(m))
        for d in ((D[0],D[1]) if not(tip=='pointed' and k==1) else (D[0],)):
            q=far(abs(d),z)+push+GAP+LAYER*layer;P+=[(np.sin(d)*q,np.cos(d)*q,z),(np.sin(d)*(q-THICK),np.cos(d)*(q-THICK),z)]
    F=[];n=len(levels)
    for a in range(n-1):
        i=a*4;last=tip=='pointed' and a==n-2
        if last: F+=[(i,i+2,i+4),(i+1,i,i+4),(i+1,i+4,i+5),(i+2,i+3,i+5),(i+2,i+5,i+4)]
        else: F+=[(i,i+2,i+6),(i,i+6,i+4),(i+1,i,i+4),(i+1,i+4,i+5),(i+2,i+3,i+7),(i+2,i+7,i+6)]
    if tip=='square': i=(n-1)*4;F+=[(i,i+2,i+3),(i,i+3,i+1)]
    uv=[(j%4//2,p) for p in [k for k in levels] for j in range(4)][:len(P)]
    return np.array(P),np.array(F),np.array(uv,float)
OUT=[]
for models,rows in ROWS.items():
    P,F,U=[],[],[];n=0
    for layer,(top,tip,strips) in enumerate(rows):
        width=np.mean([r-l for l,r,_ in strips]);count=2*round(750/(width*1.3));own=[b for _,_,b in strips]
        for k in range(count):
            half=min(k,count-k)*2/count*(len(own)-1)                               # the lengths run from front to back on both sides
            m=(k+.5*(layer%2))/count;p,f,u=strip(m-.43/count,m+.43/count,top,own[round(half)],layer,tip)
            P.append(p);F.append(f+n);U.append(u);n+=len(p)
    cultures=[]
    for i in models:
        if cult(i) not in cultures: cultures.append(cult(i))
    OUT.append(dict(cat='pteryges',coll='pteryges',bone='bone_pelvis',P=np.concatenate(P),F=np.concatenate(F),uv=np.concatenate(U),src=list(models),cult=cultures,mode='traced',units=wearers(ALSO.get(models,models))))
pickle.dump(OUT,open(os.environ['ACC_WORK']+'/pteryges.pkl','wb'));print(len(OUT),[len(o['F']) for o in OUT])
