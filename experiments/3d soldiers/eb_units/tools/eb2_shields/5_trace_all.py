"""Traces every shield of the game's peoples (not the steppe, Arabian and Indian ones) after 1 to 3, four ways each -> v/. Stops after 150 seconds: run it until all are done."""
from paint_trace import *
import pickle,time,zlib
from multiprocessing import Pool
SKIP=('Saba','Nabatu','Gandhara','Saka Rauka','Sauromatae','People - Arabian','People - Steppe')
DROP={('ligurian_spearmen','Shield_02'),('british_retainer_cavalry','shield_03'),('pontikoi_doryphoroi','shield'),('galatian_raiders_late','Shield_01')}
disk={os.path.join(r,f)[len(D):].lower():os.path.join(r,f) for r,_,x in os.walk(D+'unit_models') for f in x}
def one(x):
    try:
        i,d=x;G,P,U=mesh(disk[d['mesh']]);x,y=(np.asarray(texture(disk[q])) for q in d['tex'].split('|'));z=max(x.shape[0],y.shape[0]);A=np.hstack([q if q.shape[:2]==(z,z) else cv2.resize(q,(z,z)) for q in (x,y)]).astype(np.float32)
        r=both(P,U,np.concatenate([t for a,c,t in G if (a,c)==d['part']]),A);B,cov=variants(*r);im=r[0]
        pickle.dump(dict(im=cv2.imencode('.png',cv2.cvtColor(im,cv2.COLOR_RGBA2BGRA))[1],b=[cv2.imencode('.png',b*255)[1] for b in B],cov=cv2.imencode('.png',cov.astype(np.uint8)*255)[1]),open(f'v/{i}.pkl','wb'));return 1
    except Exception as e:return (i,d['mesh'],repr(e))
if __name__=='__main__':
    os.makedirs('v',exist_ok=True)
    if not os.path.exists('list.pkl'):
        R=pickle.load(open('pat.pkl','rb'));K={}
        for h in R:
            if h in SKIP:continue
            for k in R[h]:
                d=k['d']
                if (d['mesh'].split('/')[-1][:-10],d['part'][1]) in DROP:continue
                e=K.setdefault((d['mesh'],d['tex'],d['part']),dict(mesh=d['mesh'],tex=d['tex'],part=d['part'],homes={}));e['homes'][h]=k['units'][:8]
        pickle.dump(list(K.values()),open('list.pkl','wb'))
    K=pickle.load(open('list.pkl','rb'));t=time.time();todo=[(i,d) for i,d in enumerate(K) if not os.path.exists(f'v/{i}.pkl')];print(len(K),len(todo))
    with Pool(4) as p:
        for r in p.imap_unordered(one,todo):
            if r!=1:print(r)
            if time.time()-t>150:p.terminate();break
    print(len(os.listdir('v')))

