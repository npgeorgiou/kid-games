"""One drawing of each design (the best of those alike), with the homes and units of all that carry it -> eb2.xz (kept here as traces.json.xz, whose numbers review.txt uses), and small colour pictures -> th.bin."""
from paint_trace import *
import pickle
N=len(pickle.load(open('list.pkl','rb')));Y=[pickle.load(open(f'ch2/{i}.pkl','rb')) for i in range(N)];S=[];ok=[]
for i,y in enumerate(Y):
    if not y[3]:continue
    m=255-paint([np.array(q).reshape(-1,2) for q in y[3]],y[4]*1000,1000,.2);s=cv2.GaussianBlur(cv2.resize(m.astype(np.float32)/255,(72,72),interpolation=cv2.INTER_AREA),(0,0),1.2);f=s.mean()
    if f<.004:continue
    s=s-s.mean();S.append(s.ravel()/np.linalg.norm(s));ok.append(i)
S=np.array(S);C=S@S.T;q=np.array([max(Y[i][1]) for i in ok]);print(len(ok),np.histogram(q,np.arange(.3,1.01,.1)));o=np.argsort(-q)
for th in (.7,.76,.82):
    lead=[];of={}
    for k in o:
        c=[l for l in lead if C[k,l]>th and abs(Y[ok[k]][4]-Y[ok[l]][4])<.3]
        if c:of[ok[k]]=ok[max(c,key=lambda l:C[k,l])]
        else:lead.append(k)
    print(th,len(lead),(q[lead]>.55).sum())
    if th==.76:pickle.dump(([ok[k] for k in lead],of),open('lead.pkl','wb'))

import json,lzma
lead,of=pickle.load(open('lead.pkl','rb'));K=pickle.load(open('list.pkl','rb'));grp={i:[i] for i in lead}
for a,b in of.items():
    while b in of:b=of[b]
    grp[b].append(a)
out=[];th=[];nov=0
for i in lead:
    y=pickle.load(open(f'ch2/{i}.pkl','rb'));homes={}
    for k in grp[i]:
        for h,u in K[k]['homes'].items():homes.setdefault(h,[]);homes[h]+=[x for x in u if x not in homes[h]]
    d=[]
    for q in y[3]:
        q=np.round(np.array(q).reshape(-1,2)).astype(int);d.append([q[0].tolist(),np.diff(q,axis=0).ravel().tolist()])
    out.append(dict(id=i,n=len(grp[i]),q=max(y[1]),v=y[2],w=round(y[4]*1000),homes=homes,d=d));th.append(y[5])
b=json.dumps(out,separators=(',',':'),ensure_ascii=False).encode();open('eb2.xz','wb').write(lzma.compress(b));open('th.bin','wb').write(pickle.dumps(th));print(len(b),os.path.getsize('eb2.xz'),os.path.getsize('th.bin'))
