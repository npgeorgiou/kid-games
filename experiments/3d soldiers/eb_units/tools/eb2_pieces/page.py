"""The cut page: per culture and kind, the pieces of EB1 and EB2 that are alike, in groups, each a turnable model; untick to cut it from that culture; Save file writes the cuts.
Groups: the piece with the most alike ones (under the likeness limit and the size limit, both sliders) takes them all, then the next among the rest."""
from common import *
import pickle,json,base64,numpy as np,sys
from homes_eb2 import CUL
E2=pickle.load(open(W+'eb2_items.pkl','rb'))['items'];E1=pickle.load(open(W+'eb1_items.pkl','rb'))
A=pickle.load(open(W+'alike.pkl','rb'))
b64=lambda a:base64.b64encode(np.ascontiguousarray(a).tobytes()).decode()
def geo(P,F):
    lo,hi=P.min(0),P.max(0);q=np.round((P-lo)/np.maximum(hi-lo,1e-6)*65535).astype('<u2')
    return dict(lo=[round(x,5) for x in lo],hi=[round(x,5) for x in hi],p=b64(q),f=b64(F.astype('<u2' if len(P)<65536 else '<u4')))
pieces=[]
for p in E1:
    g=geo(np.asarray(p['P'],float),np.asarray(p['F']))
    pieces.append(dict(g,id=p['id'],game='EB1',kind=p['kind'],cultures=p['cultures'] or ['none'],factions=[],units=p['units'],src=p['src'][0]['object']))
for p in E2:
    g=geo(p['P'][:,[0,2,1]],p['F'][:,::-1])
    us=list(dict.fromkeys(u['unit'] for s in p['src'] for u in s['units']))
    src='; '.join(dict.fromkeys('%s | %s %s | part %s'%(s['mesh'].split('/')[-1],s['group'],s['variant'],s['part']) if 'part' in s else '%s | %s %s'%(s['mesh'].split('/')[-1],s['group'],s['variant']) for s in p['src']))
    pieces.append(dict(g,id=p['id'],game='EB2',kind=p['kind'],cultures=p['cultures'] or ['none'],factions=p['factions'],units=', '.join(us),src=src))
idx={q['id']:i for i,q in enumerate(pieces)}
CAP={'helmet':.07,'shield':.03,'torc':.04,'weapon':.01}          # the alike slider's top per kind
L=[(idx[A['ids'][i]],idx[A['ids'][j]],d,r) for (i,j),(d,r) in A['pairs'].items() if d<CAP[pieces[idx[A['ids'][i]]]['kind']]]
pairs=dict(a=b64(np.array([x[0] for x in L],'<u2')),b=b64(np.array([x[1] for x in L],'<u2')),d=b64(np.array([round(x[2]*1e5) for x in L],'<u2')),r=b64(np.array([min(255,round(x[3]*50)) for x in L],'u1')))
data=dict(cultures=CUL+['none'],pieces=pieces,pairs=pairs,cap=CAP)
html=open(HERE+'/page_template.html',encoding='utf-8').read().replace('/*DATA*/null',json.dumps(data,ensure_ascii=False,separators=(',',':')))
open(sys.argv[1],'w',encoding='utf-8').write(html);print(len(pieces),'pieces',len(L),'pairs',len(html)//1e6,'MB')
