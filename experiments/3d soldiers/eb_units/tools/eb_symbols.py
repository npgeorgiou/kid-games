"""Collects every symbol of the mod: one folder per faction, plus the units without a faction, armour, body paint and field standards.

Usage: eb_symbols.py <EB Data folder> <output folder>     (needs numpy, opencv, pillow, shapely, mapbox_earcut)
The Data folder needs descr_model_battle.txt, export_descr_unit.txt, models_unit (models and TEXTURES), loading_screen/symbols, banners, MODELS/TEXTURES.
1. Shields: the unit list says which unit of which faction wears which texture on which model; the shield's outside is drawn face-on from the model,
   whole (the mod stores most as a half or a quarter), without the spare javelins behind it. A design belongs to a faction if no more than two have it.
2. Faction symbols: the emblem, the cut-out symbol, and the unit's and general's banners of the faction and of its rebels.
3. Armour, body paint and field standards: seen from the front on the unit that wears them.
Two overview pictures show everything with its name.
"""
import collections, json, os, re, sys, textwrap
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "accessories"))
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from cas import load
D, R = os.path.abspath(sys.argv[1]) + "/", os.path.abspath(sys.argv[2])
os.environ["ACC_MODELS"] = D + "models_unit"
os.chdir(D)
F=dict(macedon='Makedonia',thrace='Epeiros',greek_cities='Koinon Hellenon',romans_julii='Arche Seleukeia',numidia='Ptolemaioi',romans_brutii='Baktria',scythia='Arverni',gauls='Aedui',britons='Pritanoi',germans='Sweboz',dacia='Getai',
    spain='Lusotannan',egypt='Carthage',saba='Saba',seleucid='Rome',carthage='Pontos',romans_scipii='Hayasdan',parthia='Pahlava',pontus='Saka Rauka',armenia='Sauromatae',slave='Eleutheroi',merc='Eleutheroi')
FREE='Eleutheroi'                                                                # rebels and mercenaries: they get only what no faction has
strip=lambda s:s.split(';')[0].rstrip()
txt='\n'.join(map(strip,open('descr_model_battle.txt',encoding='latin-1').read().split('\n')))
raw=open('export_descr_unit.txt',encoding='latin-1').read();used=collections.defaultdict(lambda:collections.defaultdict(list))
for b in re.split(r'(?m)^type\s+',raw)[1:]:
    if not re.search(r'(?m)^category\s+(infantry|cavalry)',b):continue
    d=re.search(r'(?m)^dictionary\s+(\S+)\s*(?:;\s*(.*))?$',b);n=(d[2] or '').strip() or d[1]
    m=re.search(r'(?m)^soldier\s+([^,]+)',b)[1].strip().lower()
    for o in strip(re.search(r'(?m)^ownership\s+(.*)',b)[1]).split(','):used[m][o.strip()].append(n)
    used[m]['merc'].append(n)
disk={}
for r,d,x in os.walk('models_unit'):
    for f in x:disk[os.path.join(r,f).lower()]=os.path.join(r,f)
sheets={k.split('/')[-1]:v for k,v in disk.items() if k.endswith('.dds')}                  # textures by file name, for a folder laid out otherwise
S=512;out=[];G={};done={}
def draw(P,uv,T,A,pieces=False):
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
    if n_>2 and not pieces:im[lb!=1+st[1:,4].argmax()]=0
    al=im[...,3].clip(0,255)
    if (al>60).sum()<400:return None
    im[...,:3]=np.where(al[...,None]>0,im[...,:3]*255/np.maximum(al[...,None],1),0);im[...,3]=al;im=im.clip(0,255).astype(np.uint8);ys,xs=np.nonzero(im[...,3]>60);im=im[ys.min():ys.max()+1,xs.min():xs.max()+1];k=S/max(im.shape[:2]);return cv2.resize(im,None,fx=k,fy=k,interpolation=cv2.INTER_CUBIC)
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
    if n not in used and not re.search('officer|general',n):continue
    c=re.search(r'(?m)^model_flexi\w*\s+(\S.*?\.cas)',b,re.I);cp=c and disk.get('models_unit/'+c[1].split('/')[-1].lower())
    if not cp:continue
    m=G.get(cp) or load(cp);G[cp]=m
    for f,p in re.findall(r'(?m)^texture\s+([\w]+)\s*,\s*(.+)$',b):
        f=f.lower()
        if f not in F or n in used and f not in used[n]:continue
        k='models_unit/'+p.strip().lower().split('models_unit/')[-1];q=disk.get(k+'.dds') or disk.get(k) or sheets.get(k.split('/')[-1]+'.dds')
        if not q:continue
        A=np.asarray(Image.open(q).convert('RGBA'))
        for o in m.meshes:
            if o.rigid is None or 'mount' in cp or m.names[o.rigid] not in('bone_Lhand','bone_Lelbow') or 'shield' not in o.name.lower():continue
            units=used[n][f] if n in used else [re.sub('^eb[a-z]*_|_(infantry|cavalry)','',n).replace('_',' ').title()]
            if (q,cp,o.name) in done:
                if done[q,cp,o.name] is not None:out.append(dict(f=F[f],units=units,img=done[q,cp,o.name]))
                continue
            done[q,cp,o.name]=None
            P=np.array(o.p);uv=np.array(o.uv);T=board(P,np.array(o.f))
            if len(T)==0:continue
            N=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]);ar=np.linalg.norm(N,axis=1)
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
                done[q,cp,o.name]=draw((pl,P@n0),uv,t,A)
                if done[q,cp,o.name] is not None:out.append(dict(f=F[f],units=units,img=done[q,cp,o.name]))
def comp(a,s,bg=(247,245,240)):
    im=Image.fromarray(a);k=s/max(im.size);im=im.resize((max(1,round(im.width*k)),max(1,round(im.height*k))),Image.LANCZOS);c=Image.new('RGB',(s,s),bg);c.paste(im,((s-im.width)//2,(s-im.height)//2),im);return c
thumb=lambda a:np.asarray(comp(a,24)).astype(float)
pic=lambda p:np.asarray(Image.open(p).convert('RGBA'))
MANY='Units that many factions can hire'
ALL=[]                                                                           # every design once, with the units of each faction that carry it
for o in out:
    t=thumb(o['img']);d=next((g for g in ALL if np.abs(g['t']-t).mean()<8),None)
    if d is None:d=dict(t=t,img=o['img'],by=collections.defaultdict(list));ALL.append(d)
    d['by'][o['f']]+=[u for u in o['units'] if u not in d['by'][o['f']]]
G={f:[] for f in [*dict.fromkeys(F.values()),MANY]}
for d in ALL:
    own=[f for f in d['by'] if f!=FREE]
    for f in own if 1<=len(own)<=2 else [MANY if own else FREE]:
        G[f].append(dict(img=d['img'],units=d['by'][f] if f in d['by'] else list(dict.fromkeys(u for v in d['by'].values() for u in v))))
# ---- faction symbols: name of the emblem, of the standards, and (sheet, column, row) of the cut-out symbol
SIGN={'Makedonia':('macedon','macedonia',(2,0,0)),'Epeiros':('thrace','thrace',(5,1,1)),'Koinon Hellenon':('greek_cities','greek_cities',(4,1,1)),'Arche Seleukeia':('julii','julii',(1,0,0)),'Ptolemaioi':('numidia','numidia',(5,0,0)),
    'Baktria':('brutii','brutii',(1,1,0)),'Arverni':('scythia','scythia',(5,1,0)),'Aedui':('gauls','gauls',(3,0,1)),'Pritanoi':('britons','briton',(4,0,0)),'Sweboz':('germania','germans',(3,1,1)),'Getai':('dacia','dacia',(4,0,1)),
    'Lusotannan':('spain','spain',(5,0,1)),'Carthage':('egypt','egypt',(2,1,0)),'Saba':('saba','saba',(1,1,1)),'Rome':('seleucid','seleucid',(2,0,1)),'Pontos':('carthage','carthage',(2,1,1)),'Hayasdan':('scipii','scipii',(1,0,1)),
    'Pahlava':('parthia','parthia',(3,0,0)),'Saka Rauka':('pontus','pontus',(3,1,0)),'Sauromatae':('armenia','armenia',(4,1,0)),FREE:('slaves','slave',(7,0,0))}
def sheet_cell(n,x,y):
    a=pic(f'banners/symbols{n}.tga.dds');h=a.shape[0]//2;return a[y*h:y*h+h,x*h:x*h+h]
def banners(p):
    """The unit's banner and the general's banner on one standard texture."""
    a=pic(p);k=a.shape[0]/256;c=lambda x0,y0,x1,y1:a[int(y0*k):int(y1*k),int(x0*k):int(x1*k)];return c(0,0,107,254),c(109,0,250,170)
has={f.lower():f for f in os.listdir('MODELS/TEXTURES')}
SIGNS={}
for f,(em,st,cell) in SIGN.items():
    L=[('emblem',pic(f'loading_screen/symbols/symbol128_{em}.tga')),('symbol',sheet_cell(*cell))]
    for k,n in ((f'standard_{st}.tga.dds',''),(f'standard_{st}_rebels.tga.dds','rebel ')):
        if k in has and not (n and f=='Saba'): b,g=banners('MODELS/TEXTURES/'+has[k]);L+=[(n+'banner',b),(n+'general banner',g)]      # Saba's rebels have an empty banner
    SIGNS[f]=[(n,a if a[...,3].max()>30 else np.dstack([a[...,:3],np.full(a.shape[:2],255,np.uint8)])) for n,a in L]
OTHER=[('Signs no faction uses',[(n,sheet_cell(*c)) for n,c in (('trident',(6,0,0)),('knot',(6,1,0)),('crescent moon',(6,0,1)),('palmette',(6,1,1)),('archer',(7,1,0)),('horse',(7,0,1)),('hand of Tanit',(8,0,0)),('war elephant',(8,1,0)))]+
    [(n,banners('MODELS/TEXTURES/'+has[f'standard_{k}.tga.dds'])[1]) for k,n in (('illyria','thunderbolt'),('senate','Roman eagle'),('greek_rebels','Greek rebels'),('barb_rebels','barbarian rebels'),('eastern_rebels','eastern rebels'))])]
# ---- armour, body paint and field standards, seen on the unit
from paint import tables,FS
def seen_on(unit,yaw,z,size,skip='loak|cabbard|word|quiv|elt|agger'):
    """A square cut from the unit seen from `yaw` degrees, `size` high around height z (model units)."""
    i,q=next((i,q) for i,f in enumerate(FS) for u,q in tables()[f.lower()] if unit in u);m=load('models_unit/'+FS[i]);k=m.w[7][1]/.659;A=pic(q);Ps,Us,Ts,n=[],[],[],0
    for o in m.meshes:
        if o.rigid is not None and m.names[o.rigid] in('bone_Rhand','bone_Lhand','bone_Lelbow') or re.search(skip,o.name):continue
        Ps.append(np.array(o.p)[:,[0,2,1]]/k);Us.append(np.array(o.uv));Ts.append(np.array(o.f)+n);n+=len(o.p)
    P,U,T=map(np.concatenate,(Ps,Us,Ts));a=np.radians(yaw);x=P[:,0]*np.cos(a)+P[:,1]*np.sin(a);d=-P[:,0]*np.sin(a)+P[:,1]*np.cos(a)
    c=P[T].mean(1);keep=(abs(x[T]).max(1)<size)&(abs(c[:,2]-z)<size);im=draw((np.stack([x,-P[:,2]],1),d),U,T[keep],A)
    xs,zs=x[np.unique(T[keep])],P[np.unique(T[keep]),2];s=S/max(np.ptp(xs),np.ptp(zs));cx,cy=(0-xs.min())*s,(zs.max()-z)*s;h=size*s/2
    return im[int(max(0,cy-h)):int(cy+h),int(max(0,cx-h)):int(cx+h)]
WORN=[('Spartiates Hoplitai',0,.36,.34),('Epilektoi Hoplitai',0,.22,.30),('Peltastai',0,.36,.36),('Hastati Samnitici (Samnite Medium Spearmen)',0,.33,.36),('Dorkim Kdosim',0,.40,.32),('Roman Centurion',0,.30,.36),('Cwmyr',0,.31,.40),
    ('Scortamareva',0,.36,.30),('Asturian Axemen',0,.37,.30),('Gaeroas',0,.32,.36),('Gaeroas',180,.32,.36),('Milnaht',0,.32,.36),('Milnaht',180,.32,.36),('Uirodusios',0,.30,.40),('Thanvare Payahdag',0,.28,.36),('Parasu Pattya Sreni',0,.34,.30),
    ('Gestikapoinann',0,.37,.26),('Iberi Scutari',0,.36,.30),('Cohortes Praetoriana',0,.42,.24),('Galathraikes',0,.30,.36),('Pheraspidai',0,.40,.36),('Thrakioi Peltastai',-90,.80,.28),('Kleruchoi Agema',0,.76,.28),('Kluddargos',-90,.80,.30),('Carnute Cingetos',-90,.80,.36)]
OTHER.append(('Armour and body paint',[(u.split(' (')[0]+(' - back' if y==180 else ''),seen_on(u,y,z,s)) for u,y,z,s in WORN]))
# field standards: the banner, animal or idol on the standard bearer's texture, as (left, top, right, bottom) of 512; the draco and the Roman hand from their models
BANNER=(289,0,433,174);T_='models_unit/TEXTURES/officers/'
CUTS=[(f'Hellenic banner, {n}',f'ebofficer_hellenic_standard_bearer_sor_{k}.TGA.dds',BANNER) for k,n in (('macedon','Makedonia'),('thrace','Epeiros'),('greek','Koinon Hellenon'),('julii','Arche Seleukeia'),('numidia','Ptolemaioi'),('brutii','Baktria'),('carthage','Pontos'),('slave','rebels'))]+[
    ('Celtic animal, Pritanoi','ebofficer_celtic_standardbearer_psycho_britons.tga.DDS',(370,262,512,382)),('Celtic boar, Aedui','ebofficer_celtic_standardbearer_psycho_gauls.tga.DDS',(393,378,512,505)),
    ('Celtic plaque, Arverni','ebofficer_celtic_standardbearer_psycho_scythia.tga.DDS',(390,200,512,257)),('Celtic animal, rebels','ebofficer_celtic_standardbearer_psycho_slave.tga.DDS',(370,274,512,380)),
    ('Germanic idol, Sweboz','ebofficer_germanic_standardbearer_seyd_stefan25_germans.tga.dds',(366,218,488,416))]
poles=[]
for n,q,b in CUTS:
    a=pic(T_+q);k=a.shape[0]/512;poles.append((n,a[int(b[1]*k):int(b[3]*k),int(b[0]*k):int(b[2]*k)]))
for i,f in enumerate(FS):
    side={'dracones':1,'roman_early_standard':-1}.get(next((k for k in ('dracones','roman_early_standard') if k in f.lower()),''))
    if side is None:continue
    m=load('models_unit/'+f);o=next(o for o in m.meshes if 'standard' in o.name.lower() or o.name.lower()=='draco');P=np.array(o.p);T=np.array(o.f);C=P[T].mean(1);ar=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)
    up=np.linalg.svd(P-P.mean(0),full_matrices=False)[2][0]
    if ((C@up)*ar).sum()/ar.sum()<(P@up).mean():up=-up
    t=T[(C@up)>(P@up).max()-.95];nr=np.linalg.eigh((lambda N:N.T@N)(np.cross(P[t][:,1]-P[t][:,0],P[t][:,2]-P[t][:,0])))[1][:,2];nr-=up*(nr@up);nr*=side/np.linalg.norm(nr);a=np.cross(nr,up);seen=set()
    for u,q in tables()[f.lower()]:
        if q not in seen:seen.add(q);poles.append((u[0].replace(' Bearer',''),draw((np.stack([P@a,-(P@up)],1),P@nr),np.array(o.uv),t,pic(q),True)))
OTHER.append(('Field standards',poles))
# ---- files and overview pictures
font=lambda s,b=0:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
short=lambda u:re.sub(r'\s*\(.*','',u).strip()
def save(folder,name,a):
    os.makedirs(f'{R}/{folder}',exist_ok=True);n=re.sub(r"[^\w \-]",'',name);p=f'{R}/{folder}/{n}.png';k=2
    while os.path.exists(p):p=f'{R}/{folder}/{n} {k}.png';k+=1
    a=Image.fromarray(a);a.thumbnail((256,256),Image.LANCZOS);a.save(p);return os.path.relpath(p,R)
def overview(name,groups,s=140,W=12):
    """groups: (title, [(label lines, picture)])"""
    im=Image.new('RGB',(20+W*(s+12),sum(-(-len(g)//W)*(s+52)+44 for _,g in groups)+20),(247,245,240));d=ImageDraw.Draw(im);y=14
    for title,g in groups:
        d.text((14,y),title,(30,30,30),font(20,1));y+=34
        for j,(l,a) in enumerate(g):
            X,Y=14+j%W*(s+12),y+j//W*(s+52);im.paste(comp(a,s),(X,Y))
            for k,t in enumerate(l[:3]):d.text((X+s/2,Y+s+3+k*14),t,(90,85,75),font(11),anchor='mt')
        y+=-(-len(g)//W)*(s+52)+10
    im.save(f'{R}/{name}.jpg',quality=92);print(name,im.size)
sheet=[];worn={}                                                                 # shield picture -> every unit that carries it, for eb1_originals.py
for f in SIGN:
    title='No faction (rebels and mercenaries)' if f==FREE else f;g=[]
    for n,a in SIGNS[f]:save(title,f'{f} - {n}',a);g.append((textwrap.wrap(n,22),a))
    for x in G[f]:u=[short(v) for v in x['units']];u=list(dict.fromkeys(u));worn[save(title,'shield - '+u[0],x['img'])]=u;g.append((textwrap.wrap(u[0],22)+([f'+ {len(u)-1} more'] if len(u)>1 else []),x['img']))
    sheet.append((title,g));print(title,len(SIGNS[f]),'signs',len(G[f]),'shields')
for title,L in OTHER:
    for n,a in L:save(title,n,a)
sheet.append((MANY,[]))
for x in G[MANY]:u=list(dict.fromkeys(map(short,x['units'])));worn[save(MANY,'shield - '+u[0],x['img'])]=u;sheet[-1][1].append((textwrap.wrap(u[0],22)+([f'+ {len(u)-1} more'] if len(u)>1 else []),x['img']))
print(MANY,len(G[MANY]))
half=len(sheet)//2;overview('symbols 1',sheet[:half]);overview('symbols 2',sheet[half:]);overview('symbols 3',[(t,[(textwrap.wrap(n,22),a) for n,a in L]) for t,L in OTHER])
json.dump(worn,open(f'{R}/units.json','w',encoding='utf-8'),ensure_ascii=False,indent=0)
