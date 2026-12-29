"""The page he judges the helmets on: every one as two MODELS that turn together, the original with its paint left, ours on his head right. Never pictures.
python3 page.py [numbers, counted from 1 as he counts] [--out file.html]   (default: all, ../../output/helmets_old_new.html)"""
import io
from build import *
from faces import faces
from faults import BAD
OUT=UNITS+'/output/helmets_old_new.html'
b64=lambda a,t:base64.b64encode(np.asarray(a,t).tobytes()).decode()
points=lambda P:b64((P.reshape(-1)*8000).round(),np.int16)
def corners(P,F,shade=vn):return points(P[F]),b64((shade(P,F).reshape(-1)*127).round(),np.int8)
def one(n):
    d=np.load(f'c{n}.npz');P,F,sec,pc=d['P'],d['F'],d['sec'].astype(bool),d['pc'];parts=[];nq=nt=0
    for j in np.unique(pc):
        k=pc==j;c=int(sec[k][0]);p,no=corners(P,F[k],soft);Q=faces(F[k],d['diag']);nq+=sum(len(q)==4 for q in Q)*(1-c);nt+=sum(len(q)==3 for q in Q)*(1-c)
        E=np.array(sorted({tuple(sorted((q[a],q[(a+1)%len(q)]))) for q in Q for a in range(len(q))}));parts.append(dict(p=p,n=no,c=c,e=points(P[E])))
    p0,f0,u0,t0=original(n);f0=f0[:,::-1];p,no=corners(p0,f0,soft);b=io.BytesIO();Image.fromarray(cv2.resize(t0,(256,256),interpolation=cv2.INTER_AREA) if t0.shape[0]>256 else t0).save(b,'WEBP',quality=80,exact=True)
    return dict(name=f'{n+1} {NAMES[n][0]}',nq=int(nq),nt=int(nt),crest=int(sec.sum()),parts=parts,op=p,on=no,ou=b64(u0[f0].reshape(-1),np.float32),tex='data:image/webp;base64,'+base64.b64encode(b.getvalue()).decode(),bad='' if 'rings' in d.files else BAD.get(n,''),marks=[points(d[k]) for k in('m0','m1','m2','m3')])
HTML='''<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Helmets old and new</title><style>
html,body{margin:0;height:100%;overflow:hidden;background:#c9d2cb;font:16px system-ui,sans-serif;color:#222}canvas{display:block;touch-action:none}
#bar{position:fixed;left:0;right:0;bottom:0;display:flex;flex-wrap:wrap;gap:6px;padding:10px;justify-content:center;background:#ffffffcc}button{font:inherit;padding:10px 12px;border:0;border-radius:8px;background:#e3e7e4;color:#222;cursor:pointer}button.on{background:#2d5d8a;color:#fff}
.t{position:fixed;top:12px;width:50%;text-align:center;pointer-events:none}.t span{background:#ffffffdd;padding:4px 10px;border-radius:8px;display:inline-block;margin:0 6px 4px}.t b{font-weight:600}#bad{color:#a02020}#bad:empty{display:none}
#note{position:fixed;right:12px;width:min(420px,calc(50% - 24px));box-sizing:border-box;height:84px;font:inherit;padding:8px 10px;border:2px solid #2d5d8a;border-radius:8px;background:#fffffff0;resize:none;z-index:3}#list small.mine{color:#2d5d8a}
#list{position:fixed;inset:0;overflow:auto;background:#c9d2cb;z-index:5;padding:12px;columns:260px}#list[hidden]{display:none}#list button{display:block;width:100%;text-align:left;background:#fff;margin:0 0 6px;break-inside:avoid}#list small{display:block;color:#a02020}</style></head><body>
<div class="t" style="left:0"><span><b>Original</b></span></div><div class="t" style="right:0"><span><b id="t"></b></span><br><span id="bad"></span></div><textarea id="note" placeholder="What is wrong with this helmet?"></textarea><div id="bar"></div><div id="list" hidden></div><script>/*THREE*/</script><script>
const D=/*DATA*/,note=document.getElementById('note'),KEY='helmet notes /*ROUND*/';let notes={};try{notes=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
const T=THREE,u8=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0)),f=s=>new Float32Array(u8(s).buffer),fp=s=>Float32Array.from(new Int16Array(u8(s).buffer),v=>v/8000),fn=s=>Float32Array.from(new Int8Array(u8(s).buffer),v=>v/127),el_=i=>document.getElementById(i),N=D.h.length;
const R=new T.WebGLRenderer({antialias:true});document.body.prepend(R.domElement);R.setScissorTest(true);R.autoClear=false;const cam=new T.PerspectiveCamera(28,1,.05,20);cam.up.set(0,0,1);
const at=(a,k)=>new T.BufferAttribute(a,k);function geo(p,n,u){const g=new T.BufferGeometry();g.setAttribute('position',at(fp(p),3));g.setAttribute('normal',at(fn(n),3));if(u)g.setAttribute('uv',at(f(u),2));return g}
function scene(){const s=new T.Scene();s.background=new T.Color(0xc9d2cb);s.add(new T.HemisphereLight(0xffffff,0x6a6f68,1.1));const l=new T.DirectionalLight(0xffffff,2.4);s.add(l);s.l=l;const g=new T.Group();s.add(g);s.g=g;return s}
const A=scene(),B=scene(),mat=c=>new T.MeshLambertMaterial({color:c,side:T.DoubleSide}),M=[mat(0xc4c6ca),mat(0xa82a2a),mat(0xd8a080),mat(0xffffff)],body=geo(D.bp,D.bn),eyes=geo(D.yp,D.yn);let cur=0,wire=false,marked=false,yaw=.7,el=.15,dist=1.5;
function show(i){cur=(i+N)%N;const h=D.h[cur];A.g.clear();B.g.clear();const tx=new T.TextureLoader().load(h.tex,draw);tx.flipY=false;tx.wrapS=tx.wrapT=T.RepeatWrapping;tx.colorSpace=T.SRGBColorSpace;
A.g.add(new T.Mesh(geo(h.op,h.on,h.ou),new T.MeshLambertMaterial({map:tx,alphaTest:.5,side:T.DoubleSide})));B.g.add(new T.Mesh(body,M[2]),new T.Mesh(eyes,M[3]));
for(const p of h.parts){B.g.add(new T.Mesh(geo(p.p,p.n),M[p.c]));if(wire)B.g.add(new T.LineSegments(new T.BufferGeometry().setAttribute('position',at(fp(p.e),3)),new T.LineBasicMaterial({color:0x222222})))}
if(marked)h.marks.forEach((m,i)=>{const l=new T.LineSegments(new T.BufferGeometry().setAttribute('position',at(fp(m),3)),new T.LineBasicMaterial({color:i%2?0x00b030:0x1030ff}));(i<2?A:B).g.add(l)});
el_('t').textContent='New: '+h.nq+' squares, '+h.nt+' triangles'+(h.crest?' + '+h.crest+' crest':'');el_('bad').textContent=h.bad;note.value=notes[h.name]||'';name_.textContent=h.name;faces_.classList.toggle('on',wire);marks_.classList.toggle('on',marked);draw()}
function draw(){note.style.bottom=el_('bar').offsetHeight+12+'px';const w=innerWidth,H=innerHeight-el_('bar').offsetHeight,k=w/2/H<.8?.8/(w/2/H):1,r=dist*k;R.setPixelRatio(devicePixelRatio);R.setSize(w,H);const c=new T.Vector3(0,0,1.69);cam.position.set(c.x+r*Math.sin(yaw)*Math.cos(el),c.y+r*Math.cos(yaw)*Math.cos(el),c.z+r*Math.sin(el));cam.lookAt(c);cam.aspect=w/2/H;cam.updateProjectionMatrix();
[[A,0],[B,w/2]].forEach(([s,x])=>{s.l.position.copy(cam.position).sub(c).add(new T.Vector3(1.1*Math.cos(yaw),-1.1*Math.sin(yaw),1.1));R.setViewport(x,0,w/2,H);R.setScissor(x,0,w/2,H);R.clear();R.render(s,cam)})}
const pt=new Map();let gap=0;const cv=R.domElement,zoom=k=>{dist=Math.max(.5,Math.min(4,dist*k));draw()};cv.onpointerdown=e=>{pt.set(e.pointerId,e);cv.setPointerCapture(e.pointerId);gap=0};cv.onpointerup=cv.onpointercancel=e=>{pt.delete(e.pointerId);gap=0};
cv.onpointermove=e=>{const o=pt.get(e.pointerId);if(!o)return;if(pt.size==1){yaw-=(e.clientX-o.clientX)*.008;el=Math.max(-1.4,Math.min(1.5,el+(e.clientY-o.clientY)*.008))}pt.set(e.pointerId,e);if(pt.size==2){const[a,b]=[...pt.values()],d=Math.hypot(a.clientX-b.clientX,a.clientY-b.clientY);if(gap)zoom(gap/d);gap=d}draw()};
addEventListener('wheel',e=>e.target==note||zoom(e.deltaY>0?1.1:.9));addEventListener('resize',draw);addEventListener('keydown',e=>{if(e.target==note)return;if(e.key=='ArrowRight')show(cur+1);if(e.key=='ArrowLeft')show(cur-1);if(e.key=='Escape')el_('list').hidden=true});
const mk=(t,fn,box=el_('bar'))=>{const b=document.createElement('button');b.textContent=t;b.onclick=fn;box.append(b);return b};
mk('Previous',()=>show(cur-1));const name_=mk('',()=>{el_('list').hidden=false});mk('Next',()=>show(cur+1));const faces_=mk('Show real faces',()=>{wire=!wire;show(cur)}),marks_=mk('Show marks',()=>{marked=!marked;show(cur)});
const marks=[];note.oninput=()=>{const n=D.h[cur].name;if(note.value.trim())notes[n]=note.value;else delete notes[n];try{localStorage.setItem(KEY,JSON.stringify(notes))}catch(e){}marks[cur].textContent=notes[n]||'';count()};
const copy_=mk('',async()=>{const t=D.h.filter(h=>notes[h.name]).map(h=>h.name+': '+notes[h.name].trim()).join('\\n');if(!t)return;try{await navigator.clipboard.writeText(t)}catch(e){const a=document.createElement('textarea');a.value=t;document.body.append(a);a.select();document.execCommand('copy');a.remove()}copy_.textContent='Copied, paste it in the chat';setTimeout(count,2500)}),count=()=>copy_.textContent='Copy my notes ('+Object.keys(notes).length+')';count();
D.h.forEach((h,i)=>{const b=mk(h.name,()=>{el_('list').hidden=true;show(i)},el_('list'));if(h.bad){const s=document.createElement('small');s.textContent=h.bad;b.append(s)}const m=document.createElement('small');m.className='mine';m.textContent=notes[h.name]||'';b.append(m);marks.push(m)});show(0);
</script></body></html>'''
if __name__=='__main__':
    a=sys.argv[1:];out=OUT
    if '--out' in a:i=a.index('--out');out=a[i+1];del a[i:i+2]
    hp,hn=corners(BP,BF);data=json.dumps(dict(h=[one(n) for n in ([int(x)-1 for x in a] or range(len(NAMES))) if os.path.exists(f'c{n}.npz')],bp=hp,bn=hn,yp=corners(EYE_P,EYE_F)[0],yn=corners(EYE_P,EYE_F)[1]));three=open(UNITS+'/../../../games/domatiakia/lib/three.min.js').read().replace('</script','<\\/script')
    open(out,'w').write(HTML.replace('/*THREE*/',three).replace('/*DATA*/',data).replace('/*ROUND*/',__import__('hashlib').md5(data.encode()).hexdigest()[:8]));print(out,os.path.getsize(out)//1000,'KB')
