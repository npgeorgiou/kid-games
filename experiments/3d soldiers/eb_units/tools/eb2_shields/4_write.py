"""Writes the shields as pictures, one folder per faction or people, and the overview sheets: 4_write.py <output folder>"""
import re,sys,os,textwrap,unicodedata,collections
from PIL import Image,ImageDraw,ImageFont
import pickle
P=pickle.load(open('pat.pkl','rb'));R=sys.argv[1]
BROKEN={('ligurian_spearmen','Shield_02'),('british_retainer_cavalry','shield_03'),('pontikoi_doryphoroi','shield'),('galatian_raiders_late','Shield_01')}      # their models give holes or black
man=[[h,k['d']['img'],k['units']] for h in sorted(P) for k in sorted(P[h],key=lambda k:(-round(k['flat']/3),k['units'][0])) if (k['d']['mesh'].split('/')[-1][:-10],k['d']['part'][1]) not in BROKEN]
G=collections.OrderedDict()
FAC=[h for h in dict.fromkeys(m[0] for m in man) if not h.startswith('People')]
for m in man:G.setdefault(m[0].replace('People - ','Shared, ').replace('Officer ',''),[]).append(m)
F=lambda s,b=0:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if b else ''),s)
clean=lambda u:re.sub(r'\s+',' ',re.sub(r"[^\w .\-]",'',unicodedata.normalize('NFC',re.sub(r'\s*\(.*','',u)))).strip() or 'unit'
def sheet(name,groups,s=120,W=16):
    H=sum(-(-len(G[g])//W)*(s+34)+40 for g in groups)+20;im=Image.new('RGB',(20+W*(s+10),H),(247,245,240));d=ImageDraw.Draw(im);y=12
    for g in groups:
        d.text((14,y),f'{g}  ({len(G[g])})',(30,30,30),F(20,1));y+=32
        for j,m in enumerate(G[g]):
            a=Image.open(f'{R}/{g}/{m[3]}').convert('RGBA');a.thumbnail((s,s),Image.LANCZOS);X,Y=12+j%W*(s+10),y+j//W*(s+34);im.paste(a,(X+(s-a.width)//2,Y+(s-a.height)//2),a)
            for k,t in enumerate(textwrap.wrap(clean(m[2][0]),20)[:2]):d.text((X+s/2,Y+s+2+k*12),t,(90,85,75),F(10),anchor='mt')
        y+=-(-len(G[g])//W)*(s+34)+8
    im.save(f'{R}/{name}.jpg',quality=88);print(name,im.size)
for g,L in G.items():
    os.makedirs(f'{R}/{g}');n=collections.Counter()
    for m in L:
        u=clean(m[2][0]);n[u]+=1;f=u+(f' {n[u]}' if n[u]>1 else '')+'.png';m.append(f);a=Image.fromarray(m[1]);a.thumbnail((256,256),Image.LANCZOS);a.save(f'{R}/{g}/{f}')
fs=[g for g in G if not g.startswith('Shared')];h=len(fs)//2
sheet('Factions 1',fs[:h]);sheet('Factions 2',fs[h:]);sheet('Shared by many factions',[g for g in G if g.startswith('Shared')])
print(len(man),[(g,len(L)) for g,L in G.items()])
