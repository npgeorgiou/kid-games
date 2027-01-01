from common import *
import pickle,numpy as np,glob,sys,re
import cas
def meas(P):   # T-pose body: arm span, shoulder height (top of the arm at |x|>0.6 of the span) above the foot sole, head top
    P=np.asarray(P);s=np.abs(P[:,0]).max();arm=P[np.abs(P[:,0])>.6*s]
    return 2*s,arm[:,1].max()-P[:,1].min(),P[:,1].min()
A=[]
for f in sorted(glob.glob(W+'eb1src/*.cas')):
    m=cas.load(f);B=[o for o in m.meshes if re.match('body',o.name,re.I)]
    if B:A.append(meas(np.concatenate([o.p for o in B])))
A=np.array(A);print('EB1',len(A),'span',np.median(A[:,0]).round(3),'shoulder',np.median(A[:,1]).round(3),'sole',np.median(A[:,2]).round(3))
d=pickle.load(open(W+'eb2_all.pkl','rb'))['out'];E=[]
for k,v in d.items():
    g={a.lower():P for a,c,P in v['body']}
    arms=[P for a,P in g.items() if a in('arms','pants&arms','limbs')] or [P for a,P in g.items() if a in('body','bodies','torso')]
    legs=[P for a,P in g.items() if a in('legs','feet','foot','calves','pants&arms','limbs')]
    if arms and legs:
        P=np.concatenate(arms);L=np.concatenate(legs);s=np.abs(P[:,0]).max();arm=P[np.abs(P[:,0])>.6*s]
        E.append((2*s,arm[:,1].max()-L[:,1].min(),L[:,1].min()))
E=np.array(E);print('EB2',len(E),'span',np.median(E[:,0]).round(3),'shoulder',np.median(E[:,1]).round(3),'sole',np.median(E[:,2]).round(3))
print('scale span',np.median(A[:,0])/np.median(E[:,0]),'shoulder',np.median(A[:,1])/np.median(E[:,1]))
