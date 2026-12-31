"""Of the four drawings of a shield the one whose outlines lie best on the paint's own sharp edges -> ch2/. Stops after 155 seconds: run it until all are done."""
from paint_trace import *
import pickle,json
from multiprocessing import Pool
E_=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
def pad(m,n=40):return cv2.copyMakeBorder(m,n,n,n,n,cv2.BORDER_CONSTANT)
def inner(a,px):return cv2.distanceTransform(pad(a),cv2.DIST_L2,5)[40:-40,40:-40]>px
def outline(a):
    """The shield's outline: an ellipse where the model means one, else its own corners."""
    h,w=a.shape;ov=np.zeros_like(a);cv2.ellipse(ov,((w-1)/2,(h-1)/2) and (int(w/2),int(h/2)),(int(w/2),int(h/2)),0,0,360,1,-1)
    return ov if (ov&a).sum()/(ov|a).sum()>.955 else a
def one(i):
    d=pickle.load(open(f'v/{i}.pkl','rb'));im=cv2.cvtColor(cv2.imdecode(d['im'],-1),cv2.COLOR_BGRA2RGBA);a=(im[...,3]>0).astype(np.uint8);h,w=a.shape;cov=cv2.imdecode(d['cov'],-1)>0
    f=smooth(im);can=np.zeros((h,w),np.uint8);lab=cv2.cvtColor(f,cv2.COLOR_RGB2LAB)
    for c,(lo,hi) in enumerate(((35,95),(18,45),(18,45))):can|=cv2.Canny(cv2.GaussianBlur(lab[...,c],(0,0),1.5),lo,hi,L2gradient=True)
    ok=inner(a,.045*h)&~(cv2.dilate(cov.astype(np.uint8),np.ones((19,19)))>0);edge=(can>0)&ok;n,lb,st,_=cv2.connectedComponentsWithStats(edge.astype(np.uint8),connectivity=8);edge&=st[lb,4]>40;ne=edge.sum()
    de=cv2.distanceTransform((~edge).astype(np.uint8),cv2.DIST_L2,5);sc=[];B=[]
    for q in d['b']:
        b=finish((cv2.imdecode(q,-1)>0).astype(np.uint8),a,cov);B.append(b);bd=(cv2.morphologyEx(b,cv2.MORPH_GRADIENT,np.ones((3,3)))>0)&ok;nb=bd.sum()
        if nb<250 or ne<150:sc.append(0);continue
        db=cv2.distanceTransform((~bd).astype(np.uint8),cv2.DIST_L2,5);p=(de[bd]<5).mean();r=(db[edge]<6).mean();wide=2*(b>0).sum()/(nb/2+1)                 # an ink that is only the seams between colours is thin
        sc.append(2*p*r/(p+r+1e-6)*min(1,wide/13)**.4-(.03 if (b&ok).sum()/ok.sum()>.5 else 0))
    j=int(np.argmax(sc))
    if sc[j]<.3:return i,sc,None,None,w/h,None
    return i,[round(float(x),2) for x in sc],j,vec(B[j]),w/h,thumb(im)
def vec(b):return [np.round(q,1).ravel().tolist() for q in rings(b,None)]
def finish(b,a,cov):
    h,w=a.shape;o=outline(a);b=b&inner(o,.024*h)&a;band=~inner(o,.055*h);yy,xx=np.mgrid[:h,:w]
    if w<.85*h:                                                                     # a long shield's rib: a narrow run of ink on the middle line, row by row
        c=w//2
        for y in range(h):
            r=b[y];x=next((c+k for k in (0,-6,6,-12,12) if r[c+k]),None)
            if x is None:continue
            l=x-np.argmin(r[x::-1]) if (r[x::-1]==0).any() else 0;e=x+np.argmin(r[x:]) if (r[x:]==0).any() else w
            if e-l<.085*w+4 and abs((l+e)/2-c)<.03*w:r[l:e+1]=0
    b=b.astype(np.uint8);n,lb,st,ce=cv2.connectedComponentsWithStats(b)
    if n>1:
        k=np.bincount(lb.ravel(),(band&(b>0)).ravel().astype(float),n)/np.maximum(st[:,4],1);k[0]=0;gone=k>.75
        near=cv2.dilate(cov.astype(np.uint8),np.ones((31,31)))>0
        if cov.any():                                                               # the boss's plate: solid, in the middle, beside the boss
            for j in np.unique(lb[near&(b>0)]):
                x0,y0,ww,hh,ar=st[j]
                if j and y0>.36*h and y0+hh<.64*h and x0>.12*w and x0+ww<.88*w and ar>.6*ww*hh:gone[j]=True
        b=np.where(gone[lb],0,b).astype(np.uint8)
    return clean(b,420)
def thumb(im):
    t=Image.fromarray(im);t.thumbnail((128,128),3);f=io.BytesIO();t.save(f,'WEBP',quality=60);return f.getvalue()
def job(i):pickle.dump(one(i),open(f'ch2/{i}.pkl','wb'))
if __name__=='__main__':
    import time;os.makedirs('ch2',exist_ok=True);N=len(pickle.load(open('list.pkl','rb')));t=time.time();todo=[i for i in range(N) if not os.path.exists(f'ch2/{i}.pkl')]
    with Pool(4) as p:
        for _ in p.imap_unordered(job,todo,2):
            if time.time()-t>155:p.terminate();break
    print(len(os.listdir('ch2')))

