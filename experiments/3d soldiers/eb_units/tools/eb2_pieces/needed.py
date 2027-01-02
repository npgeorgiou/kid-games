from common import *
import sys,os,re,json,collections
os.environ.setdefault('EB2_DATA',W+'ebii/data')
from units import M,units
raw=open(os.environ['EB2_DATA']+'/export_descr_unit.txt',encoding='latin-1').read()
blk={b.split('\n')[0].split(';')[0].strip().lower():b for b in re.split(r'(?m)^type\s+',raw)[1:]}
US=units();out=[];need=set()
for u in US:
    b=blk[u['type']];cat=re.search(r'(?m)^category\s+(\w+)',b)[1]
    pri=re.search(r'(?m)^stat_pri\s+(.*)$',b)[1]
    if cat!='infantry':continue
    sling='sling' in pri.lower() or 'sling' in u['type'] or pri.split(',')[2].strip().lower() in ('stone','glandes','cobble')      # sling shot
    ms=[M[m]['mesh'][0] for m in u['models'] if m in M and M[m]['mesh']]
    st=lambda k:[x.strip().lower() for x in (re.search(r'(?m)^%s\s+(.*)$'%k,b) or [None,''])[1].split(';')[0].split(',')]
    u2=dict(u,pri=st('stat_pri'),pri_attr=st('stat_pri_attr'),sec=st('stat_sec'),sec_attr=st('stat_sec_attr'),era=sorted(u['era']),rec=sorted(u['rec']),own=sorted(u['own']),sling=sling,meshes=ms,cls=re.search(r'(?m)^class\s+(\w+)',b)[1])
    out.append(u2)
    if not sling:need|={m.lower() for m in ms}
json.dump(out,open(W+'eb2_units.json','w'),indent=0)
print(len(US),'units',len(out),'infantry',sum(x['sling'] for x in out),'slingers',len(need),'meshes')
open(W+'need.txt','w').write('\n'.join(sorted(need)))
