"""1. Every helmet, shield, torc and wielded weapon variant of the EB2 foot units (no slingers); its cultures are its units' own people, or the culture of the faction whose people have none (Armenians: Eastern). A faction of two peoples takes both cultures in the unit maker (ALSO there); pieces never spread to another culture.
2. Scale: EB1 shoulder height / EB2 shoulder height of the mods' T-posed bodies, about the sole (scale.py); then each piece, about its own middle, as much bigger as the unit maker made the EB1 pieces of its kind (weapons: of its soldier type) than the mod's (source/eb2_kind_scale.json, scale.py), so it fits his body as an EB1 piece does. A piece's number is kept by its shape at the first scale.
3. Pieces: a weapon or shield variant is split into its connected parts (points in one place joined); a part touching a longer one (under 3 cm) joins it when it is under half as long (a hilt, a guard, an axe head) or lies on its long axis (under 1.5 cm off it, parallel): javelins side by side in a bundle, crossed pila, a bow and its arrow stay apart. A shield's touching parts are one; it keeps its boards (parts of at least 30% of the biggest one's area); weapons under 30 cm long (hilts of sheathed swords, loose fletchings) and those under 1.2 m over 7 cm thick in their middle third are quivers and bow cases; a part carried on the body (middle under 45 cm from the body's axis, the hands are 85 cm out) under 1 m long is a scabbard (straps and loops go, a hilt standing out of the mouth goes), or a quiver if over 5 cm thick. Identical copies in several meshes are one piece with all their sources. Numbers stay in source/eb2_piece_ids.json."""
from common import *
import os,sys,re,pickle,json,hashlib,collections,numpy as np
from homes_eb2 import *
S=1.524/1.505;SOLE1,SOLE2=-0.976,-0.958
d=pickle.load(open(W+'eb2_all.pkl','rb'))['out'];low={k.lower():k for k in d}
by=collections.defaultdict(list)                # mesh -> (unit, its culture, homes)
for u in US:
    if u['sling']:continue
    for m in dict.fromkeys(x.lower() for x in u['meshes']):
        c,h=unit_homes(u,m)
        if h:by[m].append((u['name'],c,h))
from scipy.spatial import cKDTree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
def parts(X,F,along):
    n=len(X);_,same=np.unique(np.round(X,4),axis=0,return_inverse=True);same=same.ravel()
    a,b=np.r_[F[:,0],F[:,1],np.arange(n)],np.r_[F[:,1],F[:,2],n+same]
    k,g=connected_components(coo_matrix((np.ones(len(a)),(a,b)),shape=(2*n,2*n)),directed=False);g=g[:n]          # triangles sharing a point, and points in one place
    C=[]
    for c in np.unique(g):
        f=F[g[F[:,0]]==c];A=X[f];v=np.unique(f);Y=X[v];m=Y.mean(0);ax=np.linalg.svd(Y-m,full_matrices=False)[2][0]
        C.append(dict(P=Y,F=np.searchsorted(v,f),area=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1).sum()/2,mid=m,ax=ax,len=np.ptp((Y-m)@ax),tree=cKDTree(Y)))
    C.sort(key=lambda c:-c['len'])
    out=[]
    for c in C:                                                     # longest first: a part joins a longer one it touches when it is under half as long (hilt, guard, axe head) or continues it on its axis
        host=None if along is None else next((o for o in out if o['tree'].query(c['P'],distance_upper_bound=.03)[0].min()<.03 and (not along or c['len']<.5*o['len'] or abs(c['ax']@o['ax'])>.95 and np.linalg.norm(np.cross(c['mid']-o['mid'],o['ax']))<.015)),None)
        if host:host['F']=np.r_[host['F'],c['F']+len(host['P'])];host['P']=np.r_[host['P'],c['P']];host['area']+=c['area']
        else:out.append(c)
    return out
def middle_thickness(Y):              # the thickness of a part's middle third along its length: a quiver or bow case is thick there, a weapon is not
    m=Y.mean(0);V=np.linalg.svd(Y-m,full_matrices=False)[2];Z=(Y-m)@V.T;t=(Z[:,0]-Z[:,0].min())/max(np.ptp(Z[:,0]),1e-9);M=Z[(t>1/3)&(t<2/3)]
    return np.ptp(M[:,2]) if len(M)>2 else 0
def extents(Y):
    m=Y.mean(0);return np.ptp((Y-m)@np.linalg.svd(Y-m,full_matrices=False)[2].T,0)
def weapon_part(Y):                # a part of a weapon group: held in a hand (the T-pose hands are 0.85 m out), or carried on the body under 1 m long: a quiver or bow case if thick in its middle, else a scabbard
    if abs(Y.mean(0)[0])>.45 or np.ptp(Y,0).max()>=1:return 'quiver' if middle_thickness(Y)>.07 and np.ptp(Y,0).max()<1.2 else 'weapon'
    return 'quiver' if middle_thickness(Y)>.05 else 'scabbard'
def pieces(kind,X,F,variant):
    if kind=='weapon':
        out=[]
        for c in parts(X,F,True):
            if np.ptp(c['P'],0).max()<.3:continue
            k=weapon_part(c['P'])
            if k!='scabbard':out.append((k,c['P'],c['F']))
            elif extents(c['P'])[1]<=.35*extents(c['P'])[0]:out.append((k,)+no_hilt(X,F,c))      # a scabbard as in the scabbard groups: no loops, no hilt standing out
        return out
    if kind=='shield':
        p=parts(X,F,False);m=max(c['area'] for c in p);return [(kind,c['P'],c['F']) for c in p if c['area']>=.3*m]
    if kind=='scabbard':              # the sheath itself: no straps or loops (wide for their length), no hilt standing out of its mouth; a variant named after its sword (xiphos, falcata) holds that sword
        if not re.search('scab|sheath',variant.lower()):return []
        out=[]
        for c in parts(X,F,True):
            e=extents(c['P'])
            if e[0]<.15 or e[1]>.35*e[0]:continue
            out.append((kind,)+no_hilt(X,F,c))
        return out
    if kind=='quiver':return [(kind,c['P'],c['F']) for c in parts(X,F,False) if np.ptp(c['P'],0).max()>=.3 and extents(c['P'])[1]<=.6*extents(c['P'])[0]]
    return [(kind,X,F)]
def no_hilt(X,F,c):                   # the connected parts of a joined scabbard; a part lying mostly beyond the longest one's ends is a hilt
    sub=parts(c['P'],c['F'],None);body=sub[0];t=lambda Y:(Y-body['mid'])@body['ax'];lo,hi=t(body['P']).min(),t(body['P']).max()
    keep=[q for q in sub if q is body or np.mean((t(q['P'])>=lo-.01)&(t(q['P'])<=hi+.01))>.5]
    P=np.concatenate([q['P'] for q in keep]);o=np.cumsum([0]+[len(q['P']) for q in keep]);return P,np.concatenate([q['F']+o[i] for i,q in enumerate(keep)])
KINDS=['helmet','shield','torc','weapon','scabbard','quiver']
P={}
for m,us in by.items():
    if m not in low:print('missing',m);continue
    for it in d[low[m]]['items']:
        homes=sorted({h for _,_,h in us for h in h})
        if it['kind']=='shield':homes=[h for h in homes if h not in OTH]        # no work on the Other factions' shields
        if not homes:continue
        X=it['P'].astype(float).copy();X[:,1]=(X[:,1]-SOLE2)*S+SOLE1;X[:,0]*=S;X[:,2]*=S
        ps=pieces(it['kind'],X,it['F'],it['variant'])
        for j,(kind,Y,G) in enumerate(ps):
            key=hashlib.md5(kind.encode()+np.round(Y,4).tobytes()+G.tobytes()).hexdigest()
            p=P.setdefault(key,dict(kind=kind,P=Y,F=G,src=[],key=key))
            src=dict(mesh=low[m],group=it['group'],variant=it['variant'],part='%d of %d'%(j+1,len(ps)),units=[])
            for n,c,h in us:
                hh=[x for x in h if x in homes]
                if hh:src['units'].append(dict(unit=n,people=c,homes=hh))
            if src['units']:p['src'].append(src)
L=[p for p in P.values() if p['src']];L.sort(key=lambda p:(KINDS.index(p['kind']),p['src'][0]['mesh'],p['src'][0]['variant']))
IDS=json.load(open(EB+'/source/eb2_piece_ids.json')) if os.path.exists(EB+'/source/eb2_piece_ids.json') else {}      # a piece keeps its number for good; a new one takes the next
n=max([int(v.split()[-1]) for v in IDS.values()]+[0])
for p in L:
    if p['key'] not in IDS:n+=1;IDS[p['key']]='EB2 %s %d'%(p['kind'],n)
json.dump(IDS,open(EB+'/source/eb2_piece_ids.json','w'),indent=0)
for p in L:
    p['id']=IDS[p['key']]
    hs=sorted({h for s in p['src'] for u in s['units'] for h in u['homes']})
    p['factions']=[h for h in hs if h[0].isupper()];p['home_cultures']=[h for h in hs if h.islower()]
    cul={u['people'] or FAC.get(h,OTH.get(h,h)) for s in p['src'] for u in s['units'] for h in u['homes']}
    p['cultures']=[c for c in CUL if c in cul]
NAME=[('bow',r'bow|toxon|arcus'),('javelin',r'jav|pil|akon|saun|solif|dart|verut|lanc|gaes|matar|tragul|longche'),('pike',r'sariss|sarisa|pike'),('two-hander',r'rhomph|falx|two'),
      ('curved sword',r'kopis|falcat|machair|makhair|sica|drepan'),('sword',r'sword|xiphos|gladius|spath|latene|akinak|sax|blade|antenn|knife|dag|pugio'),
      ('axe',r'axe|sagar|pelek|hatchet|bipen'),('club',r'club|mace|rhopal|koryn'),('spear',r'xyston|kontos|spear|dory|doru|lonch|hasta|lance')]
UN={u['name']:u for u in US}
def weapon_type(p):        # his EB1 kinds: from the variant's name, else the unit's stats for that hand (missile arrow: bow, other missile: javelin, else its sound), longest over 3.4 m: pike
    if np.ptp(p['P'],0).max()>3.4:return 'pike'
    V=collections.Counter()
    for s in p['src']:
        t=next((t for t,r in NAME if re.search(r,s['variant'].lower())),None)
        if t:V[t]+=3;continue
        for u in s['units']:
            st=UN[u['unit']]['sec' if s['group'].lower().startswith('second') else 'pri'];at=UN[u['unit']]['sec_attr' if s['group'].lower().startswith('second') else 'pri_attr']
            if len(st)<9:continue
            V['bow' if 'arrow' in st[2] else 'javelin' if st[2]!='no' else 'pike' if {'long_pike','short_pike'}&set(at) else {'sword':'sword','knife':'sword','axe':'axe','mace':'club','club':'club'}.get(st[8],'spear')]+=1
    return V.most_common(1)[0][0] if V else 'spear'
ANIM={'sword':'swordsman','curved sword':'swordsman','spear':'spearman','axe':'axeman','club':'axeman','javelin':'javelinman','pike':'pikeman','bow':'archer','two-hander':'two_hander'}      # the unit maker's soldier types (animations), as its EB1 weapons have them
for p in L:p['wtype']=weapon_type(p) if p['kind']=='weapon' else None;p['animation']=ANIM.get(p['wtype'])
KS=json.load(open(EB+'/source/eb2_kind_scale.json'))
for p in L:
    p['kind_scale']=KS['weapon '+p['animation']] if p['kind']=='weapon' else KS[p['kind']];m=(p['P'].min(0)+p['P'].max(0))/2;p['P']=(p['P']-m)*p['kind_scale']+m
pickle.dump(dict(items=L,scale=S,kind_scale=KS,sole=(SOLE2,SOLE1)),open(W+'eb2_items.pkl','wb'))
print(len(L),collections.Counter(p['kind'] for p in L))
print(collections.Counter(c for p in L for c in p['cultures']))
