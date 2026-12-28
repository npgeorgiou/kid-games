"""Teaches the small model that finds a helmet's lower edge (10 minutes): python3 learn.py, then score_edges.py. Needs scikit-learn. A new model changes every helmet: look at all of them again."""
from edge import *
import pickle
from sklearn.ensemble import HistGradientBoostingClassifier as GB
from sklearn.model_selection import GroupKFold
D=all_unrolled();K=[n for n in range(105) if NAMES[n][1] in HE.EDGE]
SKIP={7,14,23,63,28,84,103,3,48,29,53,67,72}
HAIR={2,5,13,17,21,25,34,56,58,59,60,62,64,65,70,71,73,79,81,87,88,90,92,93,94,96,102}      # answer key: under these there is hair or neck, no guard
_o=np.load('edge_first_guess.npz');OLD={n:np.where(_o[str(n)]==255,np.nan,_o[str(n)]/254) for n in range(105)}                          # what the first model (without HAIR) saw: neck guards it was sure of count as helmet                                                        # traces that are plainly wrong or no plain edge: not learnt from
FE={n:features(D[n]) for n in range(105)};yy=np.arange(HI)[:,None]
def data(n):
    e=traced(n);X=[];Y=[];W=[]
    for (F,has),q in zip(FE[n],OLD[n]):
        lab=(yy<e[None]).astype(int);r=F[...,7];re=r[np.clip(e.astype(int)-3,0,HI-1),np.arange(WI)];g=(yy>e[None])&(np.arange(WI)[None]>48)&(r>re[None]-.012);m=has&(yy>45)
        if n not in HAIR:sure=np.nan_to_num(q)>.8;m&=~g|sure;lab=np.where(g&sure,1,lab)
        X.append(F[m]);Y.append(lab[m]);d=abs(yy-e[None])[m];W.append(np.where(d<2,.2,1.+1.*(d<20)))
    return np.vstack(X),np.concatenate(Y),np.concatenate(W)
tr=[n for n in K if n not in SKIP];DA={n:data(n) for n in tr};P_={}
fit=lambda T:GB(max_iter=220,learning_rate=.08,max_leaf_nodes=24,min_samples_leaf=80,l2_regularization=1.).fit(np.vstack([DA[n][0] for n in T]),np.concatenate([DA[n][1] for n in T]),np.concatenate([DA[n][2] for n in T]))
folds=[[n for i,n in enumerate(range(105)) if i%6==k] for k in range(6)]
for k in range(6):
    m=fit([n for n in tr if n not in folds[k]])
    for n in folds[k]:P_[n]=[np.where(h,m.predict_proba(F.reshape(-1,F.shape[-1]))[:,1].reshape(HI,WI),np.nan) for F,h in FE[n]]
    print(k,flush=True)
pickle.dump(P_,open('prob.pkl','wb'));m=fit(tr);pickle.dump(m,open('edge_model.pkl','wb'))
