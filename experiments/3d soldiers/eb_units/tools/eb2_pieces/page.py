"""The cut page: per culture and kind (weapons in a section per type), the EB1 and EB2 pieces that are alike, in groups, each a turnable model; a click on a piece cuts it from that culture; Save file writes the cuts.
1. Weapons stand under the soldier type (animation) they are for, as in the unit maker. Groups: the piece with the most alike ones (under the likeness limit and the size limit, both sliders) takes them all, then the next among the rest.
2. Every piece is shown at one size and one way round, so shapes compare by eye: helmets as worn, width 1; the rest longest side 1, standing on their length: a weapon with the end away from its hand up, a scabbard or quiver with its higher end up, turned upright the shortest way so it keeps its roll from the hand; shields and torcs with the end and side with more surface up and right.
3. EB2 pieces are the merged ones (merge.py): each lists every mesh, variant and unit that uses it. Factions: an EB2 piece's own (homes_eb2.py); an EB1 piece's are those of its units in unit_maker/unit_factions.json (the mod's EB1 factions already under their EB2 names); the Other factions are left out."""
from common import *
import pickle,json,base64,numpy as np,sys
from homes_eb2 import CUL,FAC
import re
UF=json.load(open(EB+'/unit_maker/unit_factions.json',encoding='utf-8'))
def eb1_factions(units):      # the factions of an EB1 piece: those of its units
    fs=set()
    for u in re.split(r', | \+ ',units):
        fs|=set(UF.get(u,UF.get(u.split(' (')[0],[])))
    return [f for f in FAC if f in fs]
M=pickle.load(open(W+'eb2_merged.pkl','rb'));E2=M['items'];E1=pickle.load(open(W+'eb1_items.pkl','rb'))
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
HANDS={'EB1':np.array([[.972,-.011,1.177],[-.964,-.011,1.181]]),'EB2':np.array([[.851,-.019,.484],[-.852,-.016,.475]])}      # his body's hand bones; the EB2 T-pose hands (ends of the arms), scaled
def upright(a):             # the smallest turn that brings direction a to straight up (Rodrigues), so the piece keeps its roll from the soldier's hand
    a=a/np.linalg.norm(a);z=np.array([0,0,1.]);v=np.cross(a,z);c=a@z
    if np.linalg.norm(v)<1e-9:return np.eye(3) if c>0 else np.diag([1,-1,-1.])
    K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]);return np.eye(3)+K+K@K/(1+c)
def shown(P,F,kind,game):   # part 2: the display frame, size 1
    if kind=='helmet':
        lo,hi=P.min(0),P.max(0);return (P-(lo+hi)/2)/(hi[0]-lo[0])
    A=P[F];a=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1)/2;C=A.mean(1);w=a/max(a.sum(),1e-12)
    c=(C*w[:,None]).sum(0);X=C-c;V=np.linalg.svd(X*np.sqrt(w)[:,None],full_matrices=False)[2];ax=V[0]
    if kind=='weapon':      # the end away from the hand that holds it goes up (point, blade, axe head)
        t=(P-c)@ax;h=HANDS[game][np.argmin(np.linalg.norm(HANDS[game]-c,axis=1))];ends=(c+ax*t.max(),c+ax*t.min())
        if np.linalg.norm(ends[0]-h)<np.linalg.norm(ends[1]-h):ax=-ax
    elif kind in('scabbard','quiver'):                   # the end that hangs higher on the soldier goes up (the mouth)
        if ax[2]<0:ax=-ax
    else:                   # shields, torcs: the end and side with more surface up and right, the broad side facing you
        for k in (0,1):
            t=X@V[k];lo,hi=t.min(),t.max()
            if w[t>hi-(hi-lo)*.3].sum()<w[t<lo+(hi-lo)*.3].sum():V[k]=-V[k]
        R=np.array([V[1],np.cross(V[0],V[1]),V[0]]);Q=(P-c)@R.T;lo,hi=Q.min(0),Q.max(0);return (Q-(lo+hi)/2)/np.ptp(Q,0).max()
    Q=(P-c)@upright(ax).T;lo,hi=Q.min(0),Q.max(0);return (Q-(lo+hi)/2)/np.ptp(Q,0).max()
def geo(P,F):
    lo,hi=P.min(0),P.max(0);q=np.round((P-lo)/np.maximum(hi-lo,1e-6)*65535).astype('<u2')
    return dict(lo=[round(x,5) for x in lo],hi=[round(x,5) for x in hi],p=b64(q),f=b64(F.astype('<u2' if len(P)<65536 else '<u4')))
pieces=[]
for p in E1:
    F=np.asarray(p['F']);g=geo(shown(np.asarray(p['P'],float),F,p['kind'],'EB1'),F)
    pieces.append(dict(g,id=p['id'],game='EB1',kind=p['kind'],type=p.get('wtype'),cultures=p['cultures'] or ['none'],factions=eb1_factions(p['units']),units=p['units'],src=' + '.join(s.get('object') or 'EB1 model %s' % s['model'] for s in p['src'])))
for p in E2:
    P,F=p['P'][:,[0,2,1]],p['F'][:,::-1];g=geo(shown(P,F,p['kind'],'EB2'),F)
    us=list(dict.fromkeys(u['unit'] for s in p['src'] for u in s['units']))
    src='; '.join(dict.fromkeys('%s | %s %s'%(s['mesh'].split('/')[-1],s['group'],s['variant'])+(' | part %s'%s['part'] if 'part' in s else '') for s in p['src']))
    pieces.append(dict(g,id=p['id'],game='EB2',kind=p['kind'],type=p.get('animation'),weapon=p.get('wtype'),cultures=p['cultures'] or ['none'],factions=[f for f in FAC if f in p['factions']],units=', '.join(us),src=src,copies=p['copies']))
idx={q['id']:i for i,q in enumerate(pieces)}
CAP={'helmet':.07,'shield':.03,'torc':.04,'weapon':.01,'scabbard':.03,'quiver':.06}          # the alike slider's top per kind
L=[(idx[a],idx[b],d,r) for (a,b),(d,r) in M['pairs'].items() if a in idx and b in idx and d<CAP[pieces[idx[a]]['kind']]]
pairs=dict(a=b64(np.array([x[0] for x in L],'<u2')),b=b64(np.array([x[1] for x in L],'<u2')),d=b64(np.array([round(x[2]*1e5) for x in L],'<u2')),r=b64(np.array([min(255,round(x[3]*50)) for x in L],'u1')))
TYPES=['swordsman','spearman','axeman','javelinman','pikeman','archer','two_hander']      # the unit maker's Units tab
data=dict(cultures=CUL+['none'],factions=list(FAC),pieces=pieces,pairs=pairs,cap=CAP,types=TYPES,renamed={a:b for a,b in json.load(open(EB+'/source/eb1_id_map.json')).items() if a!=b})
html=open(HERE+'/page_template.html',encoding='utf-8').read().replace('/*DATA*/null',json.dumps(data,ensure_ascii=False,separators=(',',':')))
open(sys.argv[1],'w',encoding='utf-8').write(html);print(len(pieces),'pieces',len(L),'pairs',len(html)//1e6,'MB')
