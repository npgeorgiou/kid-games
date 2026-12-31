from mod_files import *
import pickle,glob,collections,json
N=dict(f_rome='Rome',f_carthage='Carthage',f_makedonia='Makedonia',f_epeiros='Epeiros',f_kh='Koinon Hellenon',f_seleukid='Arche Seleukeia',f_ptolemaioi='Ptolemaioi',f_baktria='Baktria',f_hayasdan='Hayasdan',f_pontos='Pontos',f_parthia='Pahlava',f_aedui='Aedui',f_arverni='Arverni',f_casse='Pritanoi',f_lusotannan='Lusotannan',f_sweboz='Sweboz',f_getai='Getai',f_saba='Saba',f_saka='Saka Rauka',f_sauromatae='Sauromatae',f_numidia='Numidia',f_pergamon='Pergamon',f_gandhara='Gandhara',f_lugia='Lugia',f_bosporan='Bosporan',f_arevaci='Arevaci',f_boii='Boii',f_nabatu='Nabatu',f_belgai='Belgai')
A=[];bad=[];raw=0
for f in sorted(glob.glob('res/*.pkl')):
    o,b=pickle.load(open(f,'rb'));bad+=[(f,)+x for x in b];raw+=len(o);A+=o
print(raw,'pictures',len(bad),'failed');print(collections.Counter(str(b[-1])[:50] for b in bad),sorted({b[1].split('/')[-1] for b in bad})[:20])
A.sort(key=lambda d:-(d['img'][...,3]>0).sum()) if 0 else None
T=np.zeros((0,1728),np.float32);D_=[]
for d in A:
    v=d['t'].ravel().astype(np.float32)
    if D_:
        e=np.abs(T-v).mean(1);j=e.argmin()
        if e[j]<4:D_[j]['by']+=d['by'];continue
    D_.append(d);T=np.vstack([T,v])
print('designs',len(D_))
C=collections.Counter()
for d in D_:
    fs={f for f,_ in d['by'] if f!='slave'};fs={f for f in fs if f in N}
    people=re.sub('^eb_|_(core|elite|regionals)$','',d['mesh'].split('/')[-2]).replace('_',' ')
    d['home']=[N[f] for f in sorted(fs)] if 1<=len(fs)<=2 else ['Many factions - '+people if fs else 'Rebels - '+people]
    d['units']=list(dict.fromkeys(u for f,u in d['by'] if f in fs) or dict.fromkeys(u for _,u in d['by']))
    for h in d['home']:C[h]+=1
for k,v in sorted(C.items()):print(k,v,end='; ')
pickle.dump(D_,open('designs.pkl','wb'))
