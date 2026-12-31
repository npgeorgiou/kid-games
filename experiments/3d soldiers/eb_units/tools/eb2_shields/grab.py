"""Figures (animals, people) drawn from the colour picture: outline of the figure, then the pen lines inside it."""
from ink import *
import zipfile,io
from PIL import Image
def picture(i):
    return np.array(Image.open(io.BytesIO(zipfile.ZipFile(os.path.join(os.path.dirname(os.path.abspath(__file__)),'pictures.zip')).read(f'{i}.webp'))).convert('RGB'))
# b = the box round it; mode: g = cut from its ground, t<gap> = line drawing filled, d / l / r / b = only the dark, light, red or blue ink, a = the best of them; @r = nothing outside the circle r
def figure(i,b,mode='g',detail=.8,it=6,keep=.04,eps=.3):
    """b = box around the figure, in hundredths."""
    cv2.setRNGSeed(1);im=picture(i);H,W=im.shape[:2];sc=max(H,W)/100;q=4;x0,y0,x1,y1=b;pad=4
    X=lambda x:int(round(W/2+x*sc));Y=lambda y:int(round(H/2+y*sc));a0,a1=max(0,X(x0-pad)),min(W,X(x1+pad));b0,b1=max(0,Y(y0-pad)),min(H,Y(y1+pad))
    c=cv2.resize(im[b0:b1,a0:a1],None,fx=q,fy=q,interpolation=cv2.INTER_CUBIC);c=cv2.bilateralFilter(c,7,30,5);h,w=c.shape[:2];m=np.full((h,w),cv2.GC_BGD,np.uint8);p=int(pad*sc*q*.8);m[p:h-p,p:w-p]=cv2.GC_PR_FGD
    mode,_,cr_=mode.partition('@');m0=m
    if cr_:
        yy,xx=np.mgrid[0:h,0:w];out_=((xx/q+a0-W/2)**2+(yy/q+b0-H/2)**2)>(float(cr_)*sc)**2;m[out_]=0
    lab=cv2.cvtColor(c,cv2.COLOR_RGB2LAB).astype(np.float32);edm=(m==0)
    if cr_:edm=(~out_)&(((xx/q+a0-W/2)**2+(yy/q+b0-H/2)**2)>((float(cr_)-2.5)*sc)**2) if ((~out_)&(m==0)).sum()<800 else (~out_)&(m==0)
    ed=lab[edm]
    bg=np.median(ed,0);d=np.linalg.norm(lab-bg,axis=2);s=np.percentile(np.linalg.norm(ed-bg,axis=1),80);ins=np.zeros((h,w),bool);ins[p:h-p,p:w-p]=1;ins&=(m!=0);m[ins&(d<min(s*1.2,np.percentile(d[ins],70)))]=cv2.GC_PR_BGD
    if mode[0] in 'dlrb':                                                            # only the dark (or light) ink inside the box
        Lq=cv2.GaussianBlur(lab[...,{'r':1,'b':2}.get(mode[0],0)],(0,0),1.5);v=np.clip(Lq,0,255).astype(np.uint8);th,_=cv2.threshold(v[ins].reshape(-1,1),0,255,cv2.THRESH_OTSU);th*=float(mode[1:] or 1);f=(((v<th) if mode[0] in 'db' else (v>th))&ins).astype(np.uint8);f=cv2.morphologyEx(f,cv2.MORPH_OPEN,np.ones((3,3),np.uint8));m=f;detail=0;keep=.004
    elif mode[0]=='t':                                                               # line drawing on a plain ground: everything that is not ground, small gaps closed
        dd=np.where(ins,d,0);u=np.clip(dd/np.percentile(dd[ins],99)*255,0,255).astype(np.uint8);th,_=cv2.threshold(u[ins].reshape(-1,1),0,255,cv2.THRESH_OTSU);f=((u>th*.85)&ins).astype(np.uint8);r=int((float(mode[1:] or 1))*sc*q)|1;f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,cv2.getStructuringElement(2,(r,r)));m=f.copy()
        inv,lb,st,_=cv2.connectedComponentsWithStats(1-f)
        for j in range(1,inv):
            if st[j,4]<(2.2*sc*q)**2:f[lb==j]=1
        m=f
    else:
        A,B=np.zeros((1,65)),np.zeros((1,65));cv2.grabCut(c,m,None,A,B,it,cv2.GC_INIT_WITH_MASK)
    A,B=np.zeros((1,65)),0;f=((m==1)|(m==3)).astype(np.uint8);f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
    n,lb,st,_=cv2.connectedComponentsWithStats(f);mx=st[1:,4].max() if n>1 else 0;f=np.isin(lb,[j for j in range(1,n) if st[j,4]>keep*mx]).astype(np.uint8)
    # to the common 1100 px square
    def put(a):
        o=np.zeros((N,N),np.uint8);k=K/(sc*q);r=cv2.resize(a.astype(np.float32),None,fx=k,fy=k,interpolation=cv2.INTER_AREA if k<1 else cv2.INTER_LINEAR)>.5;ox=int(round(M+((a0-W/2)/sc)*K));oy=int(round(M+((b0-H/2)/sc)*K));o[oy:oy+r.shape[0],ox:ox+r.shape[1]]=r;return o
    F=put(f);g=solid(vec(cv2.morphologyEx(F,cv2.MORPH_OPEN,cv2.getStructuringElement(2,(5,5)))),eps)
    if detail:
        L=cv2.GaussianBlur(lab[...,0],(0,0),1.6);r=int(1.6*sc*q)|1;ff=f.astype(np.float32);med=cv2.GaussianBlur(L*ff,(0,0),r*.6)/(cv2.GaussianBlur(ff,(0,0),r*.6)+1e-3);L=cv2.GaussianBlur(lab[...,0]*ff,(0,0),1.6)/(cv2.GaussianBlur(ff,(0,0),1.6)+1e-3);t=np.abs(L-med);dark=(L-med);inner=cv2.erode(f,cv2.getStructuringElement(2,(int(.9*sc*q)|1,)*2))
        v=dark[inner>0]
        if len(v)>50:
            sg=-1 if abs(np.percentile(v,6))>=abs(np.percentile(v,94)) else 1;thr=max(7,np.percentile(np.abs(v),88)*detail);ln=((dark*sg>thr)&(inner>0)).astype(np.uint8);LN=put(ln);LN=cv2.morphologyEx(LN,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));n,lb,st,_=cv2.connectedComponentsWithStats(LN);out=np.zeros_like(LN)
            for j in range(1,n):
                if max(st[j,2],st[j,3])>22 and st[j,4]>90:out[lb==j]=1
            if out.any():
                s_=strokes(out,1.2);g=g.difference(s_.buffer(.05))
    return g
def best(i,b,mode,trace):
    """The figure as asked; if that clearly missed (too little, too much, or running along the box), the other ways, and the old trace last."""
    if mode[0]!='a':return figure(i,b,mode)
    from shapely.geometry import box
    A=(b[2]-b[0])*(b[3]-b[1]);inner=box(b[0]+.4,b[1]+.4,b[2]-.4,b[3]-.4);r=mode[1:];C=[]
    for q in('g','t.6','t1.2'):
        try:g=figure(i,b,q+r)
        except cv2.error:continue
        a=g.area/A
        if g.is_empty:continue
        rim=g.difference(inner).area/max(g.area,.1);o=g.intersection(trace).area/max(trace.area,1);C.append((abs(a-.38)*.5+(a<.12)*2+rim*8-o*1.2+(q!='g')*.1,q,g))
    t=solid(vec(ras(trace)));C.append((abs(t.area/A-.38)*.5+(t.area/A<.1)*2-.35,'k',t));C.sort(key=lambda c:c[0]);return C[0][2]
