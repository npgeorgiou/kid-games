"""Pictures for yourself, never for him: python3 view.py [numbers] -> v0.png.. in the work folder: original (2 views), his head (3 views)"""
from build import *
import sys
def row(n,S=170):
    d=np.load(f'c{n}.npz');P,F,role,pc=np.nan_to_num(d['P']),d['F'],d['role'],d['pc'];p0,f0,u0,t0=original(n);t=p0[:,2].max();w=max(.5,(t-1.42)*1.25);c0=(0,.03,(t+1.42)/2);t1=max(P[:,2].max(),1.8);c1=(0,.03,(t1+1.40)/2);w1=max(.5,(t1-1.40)*1.25);O=[(p0,f0,u0,t0,0,None)];K=[(BP,HEAD_F,None,None,SKIN,None),(EYE_P,EYE_F,None,None,0xffffff,None)]+[(P,F[pc==g],None,None,np.where(role[pc==g]==3,TWO,ONE),None) for g in np.unique(pc)]
    v=np.hstack([shot(O,a,3,S,w,c0) for a in(40,150)]+[shot(K,a,3,S,w1,c1) for a in(40,90,150)]).copy();cv2.putText(v,f'{n} {NAMES[n][0][:30]}',(4,12),0,.4,(0,0,0),1,16);return v
if __name__=='__main__':
    L=[int(x) for x in sys.argv[1:]] or list(range(105));R=[row(n) if os.path.exists(f'c{n}.npz') else np.zeros((170,850,3),np.uint8) for n in L];R+=[R[0]*0+255]*(len(R)%2)
    R=[np.hstack(R[i:i+2]) for i in range(0,len(R),2)]
    for k in range(0,len(R),11):cv2.imwrite(f'v{k//11}.png',np.vstack(R[k:k+11]))
