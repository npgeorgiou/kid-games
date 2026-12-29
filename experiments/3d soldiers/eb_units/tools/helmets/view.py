"""Pictures for yourself, never for him: python3 view.py out.png numbers (from 1): each helmet from 7 sides, front, side, behind, above and below, the original over ours. Look at ALL sides before saying a helmet is right."""
from build import *
VI=[(0,3),(45,3),(90,3),(135,3),(180,3),(150,55),(30,-25)]
def row(n,S=190,W=None):
    W=W or '.'
    d=np.load(f'{W}/c{n}.npz');P,F,role,pc=np.nan_to_num(d['P']),d['F'],d['role'],d['pc'];p0,f0,u0,t0=original(n);t=p0[:,2].max();w=max(.42,(t-1.42)*1.1);c0=(0,.03,(t+1.42)/2);t1=max(P[:,2].max(),1.8);c1=(0,.03,(t1+1.40)/2);w1=max(.42,(t1-1.40)*1.1);O=[(p0,f0,u0,t0,0,None)];K=[(BP,HEAD_F,None,None,SKIN,None),(EYE_P,EYE_F,None,None,0xffffff,None)]+[(P,F[pc==g],None,None,np.where(role[pc==g]==3,TWO,ONE),soft(P,F[pc==g])) for g in np.unique(pc)]
    a=np.hstack([shot(O,a,e,S,w,c0) for a,e in VI]);b=np.hstack([shot(K,a,e,S,w1,c1) for a,e in VI]);v=np.vstack([a,b]).copy();cv2.putText(v,f'{n+1} {NAMES[n][0][:30]}',(4,12),0,.4,(0,0,255),1,16);return v
if __name__=='__main__':
    L=[int(x)-1 for x in sys.argv[2:]];R=[row(n) for n in L if os.path.exists(f'c{n}.npz')]
    if len(R)%2:R.append(R[0]*0+255)
    h=len(R)//2;cv2.imwrite(sys.argv[1],np.hstack([np.vstack(R[:h]),np.vstack(R[h:])]) if h>2 else np.vstack(R[:]))
