"""Draws every shield of the 14 factions face-on and whole (the mod stores most as a half or a quarter), one picture per design and faction.

Usage: faction_shields.py <EB Data folder> <output folder>     (needs numpy, opencv, pillow)
The Data folder needs descr_model_battle.txt, export_descr_unit.txt, models_unit (models and textures) and loading_screen/symbols.
1. The unit list says which unit of which faction wears which texture on which model.
2. The shield's outside is drawn from the model with that texture; the spare javelins behind it are left out.
3. Near-equal pictures of one faction become one; "all shields.png" shows them all with the faction's emblem.
"""
import collections, os, re, sys, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "accessories"))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from cas import load
D, R = os.path.abspath(sys.argv[1]) + "/", os.path.abspath(sys.argv[2])
os.environ.setdefault("ACC_MODELS", D + "models_unit")
os.chdir(D)
F=dict(macedon='Makedonia',thrace='Epeiros',greek_cities='Koinon Hellenon',romans_julii='Arche Seleukeia',numidia='Ptolemaioi',scythia='Arverni',britons='Pritanoi',dacia='Getai',carthage='Pontos',romans_scipii='Hayasdan',germans='Sweboz',spain='Lusotannan',egypt='Carthage',seleucid='Rome')
strip=lambda s:s.split(';')[0].rstrip()
txt='\n'.join(map(strip,open('descr_model_battle.txt',encoding='latin-1').read().split('\n')))
raw=open('export_descr_unit.txt',encoding='latin-1').read();used=collections.defaultdict(lambda:collections.defaultdict(list))
for b in re.split(r'(?m)^type\s+',raw)[1:]:
    if not re.search(r'(?m)^category\s+infantry',b):continue
    d=re.search(r'(?m)^dictionary\s+(\S+)\s*(?:;\s*(.*))?$',b);n=(d[2] or '').strip() or d[1]
    m=re.search(r'(?m)^soldier\s+([^,]+)',b)[1].strip().lower()
    for o in strip(re.search(r'(?m)^ownership\s+(.*)',b)[1]).split(','):used[m][o.strip()].append(n)
disk={}
for r,d,x in os.walk('models_unit'):
    for f in x:disk[os.path.join(r,f).lower()]=os.path.join(r,f)
S=512;out=[];G={}
def draw(P,uv,T,A):
    """P: n x 2 plane points (up = -row), depth nearest first; returns RGBA."""
    xy,dep=P;lo=xy[np.unique(T)].min(0);hi=xy[np.unique(T)].max(0);s=(S-8)/(hi-lo).max();q=(xy-(lo+hi)/2)*s+S/2;im=np.zeros((S,S,4),np.float32);zb=np.full((S,S),-1e9);H,W=A.shape[:2]
    pre=A.astype(np.float32).copy();pre[...,:3]*=pre[...,3:]/255
    for t in T:
        a,b,c=q[t];d=(b[0]-a[0])*(c[1]-a[1])-(c[0]-a[0])*(b[1]-a[1])
        if abs(d)<1e-3:continue
        x0,y0=np.floor(q[t].min(0)).astype(int).clip(0,S-1);x1,y1=np.ceil(q[t].max(0)).astype(int).clip(0,S-1);X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1))
        u=((X-a[0])*(c[1]-a[1])-(c[0]-a[0])*(Y-a[1]))/d;v=((b[0]-a[0])*(Y-a[1])-(X-a[0])*(b[1]-a[1]))/d;m=(u>=-.004)&(v>=-.004)&(u+v<=1.004)
        z=dep[t[0]]*(1-u-v)+dep[t[1]]*u+dep[t[2]]*v;zz=zb[y0:y1+1,x0:x1+1];m&=z>zz-1e-6
        if not m.any():continue
        tx=(1-u-v)[...,None]*uv[t[0]]+u[...,None]*uv[t[1]]+v[...,None]*uv[t[2]]
        col=cv2.remap(pre,(tx[...,0]*W-.5).astype(np.float32),(tx[...,1]*H-.5).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_WRAP)
        m&=col[...,3]>90;zz[m]=z[m];im[y0:y1+1,x0:x1+1][m]=col[m]
    n_,lb,st,_=cv2.connectedComponentsWithStats((im[...,3]>60).astype(np.uint8))
    if n_>2:im[lb!=1+st[1:,4].argmax()]=0
    al=im[...,3].clip(0,255);im[...,:3]=np.where(al[...,None]>0,im[...,:3]*255/np.maximum(al[...,None],1),0);im[...,3]=al;im=im.clip(0,255).astype(np.uint8);ys,xs=np.nonzero(im[...,3]>60);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1];k=S/max(im.shape[:2]);return cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
from comp import comps
def board(P,F):
    """The triangles of the shield itself, without the spare javelins behind it."""
    keep=[]
    for c in comps(type('o',(),dict(p=[tuple(x) for x in P],f=[tuple(x) for x in F]))):
        q=P[np.unique(c)];e=np.sort(np.ptp((q-q.mean(0))@np.linalg.svd(q-q.mean(0),full_matrices=False)[2].T,0))[::-1]
        if not(e[0]>.5 and e[1]<.16): keep+=list(c)
    return np.array(keep)
for b in re.split(r'(?m)^type\s+',txt)[1:]:
    n=b.split('\n')[0].strip().lower()
    if n not in used:continue
    c=re.search(r'(?m)^model_flexi\w*\s+(\S.*?\.cas)',b,re.I);cp=c and disk.get('models_unit/'+c[1].split('/')[-1].lower())
    if not cp:continue
    m=G.get(cp) or load(cp);G[cp]=m
    for f,p in re.findall(r'(?m)^texture\s+([\w]+)\s*,\s*(.+)$',b):
        f=f.lower()
        if f not in F or f not in used[n]:continue
        k='models_unit/'+p.strip().lower().split('models_unit/')[-1];q=disk.get(k+'.dds') or disk.get(k)
        if not q:continue
        A=np.asarray(Image.open(q).convert('RGBA'))
        for o in m.meshes:
            if o.rigid is None or m.names[o.rigid] not in('bone_Lhand','bone_Lelbow') or 'shield' not in o.name.lower():continue
            P=np.array(o.p);uv=np.array(o.uv);T=board(P,np.array(o.f));N=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);ar=np.linalg.norm(N,axis=1)
            front=N[:,1]>ar*.2;n0=N[front].sum(0);n0/=np.linalg.norm(n0);side=1;keep=(N@n0>ar*.3)&(ar>1e-9)
            if keep.sum()>1:
                t=T[keep];a=np.cross([0,0,1.],n0);a/=np.linalg.norm(a);b=np.cross(n0,a);xz=np.stack([P@a,P@b],1);g=np.zeros(2)     # seen from outside: a = right, b = up
                for tr in t:
                    e=np.array([uv[tr[1]]-uv[tr[0]],uv[tr[2]]-uv[tr[0]]]);h=np.array([xz[tr[1]]-xz[tr[0]],xz[tr[2]]-xz[tr[0]]])
                    if abs(np.linalg.det(e))<1e-7:continue
                    J=np.linalg.solve(e,h);g+=-J[1]/np.linalg.norm(J[1]+1e-9)*abs(np.linalg.det(h))
                (_,_),(w0,h0),an=cv2.minAreaRect(xz[np.unique(t)].astype(np.float32));an=np.radians(an);x=np.array([np.cos(an),np.sin(an)]);y=np.array([-x[1],x[0]])
                if w0>h0*1.12:up=x
                elif h0>w0*1.12:up=y
                else:up=g/np.linalg.norm(g) if np.linalg.norm(g)>1e-6 else np.array([0,1.])
                if up@g<0:up=-up
                right=np.array([up[1],-up[0]]);pl=np.stack([xz@right,-(xz@up)],1)
                im=draw((pl,P@n0),uv,t,A);out.append(dict(f=F[f],units=used[n][f],tex=os.path.basename(q),img=im,side=side,cas=os.path.basename(cp),mesh=o.name))
O=out
ORDER={'Makedonia':'macedon','Epeiros':'thrace','Koinon Hellenon':'greek_cities','Arche Seleukeia':'julii','Ptolemaioi':'numidia','Arverni':'scythia','Pritanoi':'britons','Getai':'dacia','Pontos':'carthage','Hayasdan':'scipii','Sweboz':'germania','Lusotannan':'spain','Carthage':'egypt','Rome':'seleucid'}
G=collections.defaultdict(list)
def comp(a,s,bg=(247,245,240)):
    im=Image.fromarray(a);im.thumbnail((s,s),Image.LANCZOS);c=Image.new('RGB',(s,s),bg);c.paste(im,((s-im.width)//2,(s-im.height)//2),im);return c
for o in O:
    t=np.asarray(comp(o['img'],24)).astype(float);d=next((g for g in G[o['f']] if np.abs(g['t']-t).mean()<8),None)
    if d: d['units']+=[u for u in o['units'] if u not in d['units']]
    else: G[o['f']].append(dict(t=t,img=o['img'],units=list(o['units'])))
font=lambda s,b=0:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
s=150;W=9;rows=sum(-(-len(G[f])//(W)) for f in ORDER);im=Image.new('RGB',(230+W*(s+14),rows*(s+56)+30*len(ORDER)),(247,245,240));d=ImageDraw.Draw(im);y=10
for f,e in ORDER.items():
    os.makedirs(R+'/'+f,exist_ok=True);em=np.asarray(Image.open(f'{D}loading_screen/symbols/symbol128_{e}.tga').convert('RGBA'));Image.fromarray(em).save(f'{R}/{f}/{f} - emblem.png')
    d.text((14,y+134),f,(30,30,30),font(17,1));im.paste(comp(em,128),(30,y))
    for j,g in enumerate(G[f]):
        X,Y=200+j%W*(s+14),y+j//W*(s+56);im.paste(comp(g['img'],s),(X,Y));u=[re.sub(r'\s*\(.*','',x).strip() for x in g['units']];n=u[0]
        for k,l in enumerate((textwrap.wrap(n,24)+([f'+ {len(u)-1} more'] if len(u)>1 else []))[:3]):d.text((X+s/2,Y+s+3+k*14),l,(90,85,75),font(11),anchor='mt')
        fn=re.sub(r'[^\w \-]','',n);p=f'{R}/{f}/{fn}.png';k=2
        while os.path.exists(p):p=f'{R}/{f}/{fn} {k}.png';k+=1
        a=Image.fromarray(g['img']);a.thumbnail((256,256),Image.LANCZOS);a.save(p)
    y+=-(-len(G[f])//W)*(s+56)+20
im=im.crop((0,0,im.width,y));im.save(R+'/all shields.png');print(im.size,{f:len(v) for f,v in G.items()},sum(map(len,G.values())))
