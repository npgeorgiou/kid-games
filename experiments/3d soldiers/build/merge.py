import struct,json,copy
import numpy as np
D="/tmp/g/15 animations/"
names=["die right","die forwards","stand to run","march to run","run to stand","run to march","run","stand idle","march","stand to march","march to stand","stand ready","stab attack","charge attack","stand ready to charge"]
def load(p):
    d=open(p,'rb').read()
    l=struct.unpack('<I',d[12:16])[0]
    j=json.loads(d[20:20+l]); off=20+l
    bl=struct.unpack('<I',d[off:off+4])[0]
    return j,bytearray(d[off+8:off+8+bl])
base,bb=load(D+"1.glb")
bn=[n.get('name') for n in base['nodes']]
ROOT={}
orig=base['animations']; base['animations']=[]
for k in range(1,16):
    j,b=load(D+f"{k}.glb")
    assert [n.get('name') for n in j['nodes']]==bn, k
    for a in j['animations']:
        a=copy.deepcopy(a); a['name']=names[k-1]
        amap={}
        def acc(i):
            if i in amap: return amap[i]
            ac=copy.deepcopy(j['accessors'][i]); bv=j['bufferViews'][ac['bufferView']]
            n={'SCALAR':1,'VEC3':3,'VEC4':4}[ac['type']]
            arr=np.frombuffer(bytes(b),dtype='<f4',count=ac['count']*n,offset=bv.get('byteOffset',0)+ac.get('byteOffset',0)).reshape(ac['count'],n)[1:].copy()
            if n==1: arr=arr-arr[0]
            while len(bb)%4: bb.append(0)
            start=len(bb); bb.extend(arr.astype('<f4').tobytes())
            ac['count']=len(arr); ac['min']=[float(x) for x in arr.min(0)]; ac['max']=[float(x) for x in arr.max(0)]
            base['bufferViews'].append({'buffer':0,'byteOffset':start,'byteLength':arr.nbytes}); ac['bufferView']=len(base['bufferViews'])-1; ac.pop('byteOffset',None)
            base['accessors'].append(ac); amap[i]=len(base['accessors'])-1; return amap[i]
        for s in a['samplers']:
            s['input']=acc(s['input']); s['output']=acc(s['output'])
                # strip root forward motion (pelvis z) -> in place; keep the curve separately
        for c in a['channels']:
            if c['target']['node']==0 and c['target']['path']=='translation':
                sm=a['samplers'][c['sampler']]
                ti=base['accessors'][sm['input']]; to=base['accessors'][sm['output']]
                tb=base['bufferViews'][ti['bufferView']]; ob=base['bufferViews'][to['bufferView']]
                t=np.frombuffer(bytes(bb[tb['byteOffset']:tb['byteOffset']+tb['byteLength']]),dtype='<f4').copy()
                v=np.frombuffer(bytes(bb[ob['byteOffset']:ob['byteOffset']+ob['byteLength']]),dtype='<f4').reshape(-1,3).copy()
                ROOT[names[k-1]]={'t':[round(float(x),3) for x in t],'z':[round(float(x-v[0,2]),4) for x in v[:,2]]}
                v[:,2]=v[0,2]
                bb[ob['byteOffset']:ob['byteOffset']+ob['byteLength']]=v.astype('<f4').tobytes()
                to['min']=[float(x) for x in v.min(0)]; to['max']=[float(x) for x in v.max(0)]
        base['animations'].append(a)
while len(bb)%4: bb.append(0)
base['buffers'][0]['byteLength']=len(bb)
js=json.dumps(base,separators=(',',':')).encode()
while len(js)%4: js+=b' '
out=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(bb))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(bb),0x004E4942)+bytes(bb)
open('/tmp/out/phalanx_all.glb','wb').write(out)
print(len(base['animations']),len(out))

json.dump(ROOT,open('/tmp/out/rootmotion.json','w'))
print({k:round(v['z'][-1],2) for k,v in ROOT.items()})
