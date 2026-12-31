"""Draws every shield of Europa Barbarorum 2 face-on from its model. Run 1 to 4 in one scratch folder, EB2_DATA=<the mod's data folder>.
Needs numpy, opencv, pillow. 1 stops after 160 seconds: run it again until it says 0 to do.
A mesh's u runs over two pictures side by side: 0 to .5 is the body's texture, .5 to 1 the attachments'. Its space is left-handed.
"""
from draw import *
import collections,pickle,time
from multiprocessing import Pool
from units import M, units
disk={os.path.join(r,f)[len(D):].lower():os.path.join(r,f) for r,_,x in os.walk(D+'unit_models') for f in x}
US=units();job=collections.defaultdict(lambda:collections.defaultdict(list))        # texture -> mesh -> [(faction, unit)]
for u in US:
    own=u['era'] or u['rec'] or {'slave'}
    for m in u['models']+u['off']:
        if m not in M or not M[m]['mesh']:continue
        for f in own|{'slave'}:
            v=M[m]['tex'].get(f)
            if v and len(v)>1:job[v[0].lower()+'|'+v[-1].lower()][M[m]['mesh'][0].lower()].append((f,u['name']))
fn=lambda t:'+'.join(q.split('/')[-1] for q in t.split('|'))+'.pkl'
def one(t):
    out=[];bad=[];A=None                                                    # one picture: the body's texture left, the attachments' right, as the mesh's u counts them
    for m,by in job[t].items():
        try:G,P,U=mesh(disk[m])
        except Exception as e:bad.append((m,repr(e)));continue
        parts=collections.defaultdict(list)
        for a,c,T in G:
            s=(a+' '+c).lower()
            if 'shield' in s and not re.search('hand?le|hanle|strap|belt|grip|baldric|sica|xiphos|machaira|boss|back ?side|sh_back|aspis_back',s):parts[a,c].append(T)
        for k,T in parts.items():
            try:
                if A is None:
                    x,y=(np.asarray(texture(disk[q])) for q in t.split('|'));z=max(x.shape[0],y.shape[0]);A=np.hstack([q if q.shape[:2]==(z,z) else cv2.resize(q,(z,z),interpolation=cv2.INTER_CUBIC) for q in (x,y)]).astype(np.float32)
                a=face(P,U,np.concatenate(T),A)
            except Exception as e:bad.append((m,k,repr(e)));continue
            if a is None:bad.append((m,k,'empty'));continue
            t24=np.full((24,24,3),240.);h,w=a.shape[:2];s=24/max(h,w);b=cv2.resize(a,(max(1,round(w*s)),max(1,round(h*s))),interpolation=cv2.INTER_AREA).astype(float);y,x=(24-b.shape[0])//2,(24-b.shape[1])//2
            al=b[...,3:]/255;t24[y:y+b.shape[0],x:x+b.shape[1]]=b[...,:3]*al+240*(1-al)
            d=next((o for o in out if np.abs(o['t']-t24).mean()<4),None)
            if d is None:d=dict(t=t24,img=a,tex=t,mesh=m,part=k,by=[]);out.append(d)
            d['by']+=by
    return t,out,bad
if __name__=='__main__':
    os.makedirs('res',exist_ok=True);t0=time.time();todo=[t for t in job if not os.path.exists('res/'+fn(t))]
    print(len(job),'textures',len(todo),'to do')
    with Pool(4) as p:
        for t,o,b in p.imap_unordered(one,todo):
            pickle.dump((o,b),open('res/'+fn(t),'wb'))
            if time.time()-t0>160:p.terminate();break
    print(len(os.listdir('res')))
