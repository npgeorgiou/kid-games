from mod_files import *
import pickle,collections
D_=pickle.load(open('designs.pkl','rb'))
OWN={'british':'Pritanoi','sweboz':'Sweboz','lugian':'Lugia','leusitane':'Lusotannan','sakan':'Saka Rauka','sabaean':'Saba','nabatu':'Nabatu','parthian':'Pahlava','dacian':'Getai','carthaginian':'Carthage','baktrian':'Baktria','bosporan':'Bosporan','numidian':'Numidia','camillan':'Rome','polybian':'Rome','marian':'Rome','celtiberian':'Arevaci','indian':'Gandhara','sauromatian':'Sauromatae','machimoi':'Ptolemaioi',
 'officer arevaci':'Arevaci','officer carthage':'Carthage','officer getai':'Getai','officer indian':'Gandhara','officer lusotannan':'Lusotannan','officer roman':'Rome','officer sweboz':'Sweboz','officer lugia':'Lugia'}
ALIAS={'officer celtic':'celtic','officer hellenic':'hellenistic','officer iberian':'iberian','officer italic':'italic','officer steppe':'steppe','western steppe':'steppe','eastern steppe':'steppe','client rulers':'hellenistic'}
H=collections.defaultdict(list)
for d in D_:
    for h in d['home']:
        if ' - ' in h:
            p=h.split(' - ')[1];h=OWN.get(p) or 'People - '+ALIAS.get(p,p).title()
        H[h].append(d)
def sig(a,n=44):
    h,w=a.shape[:2];al=a[...,3:].astype(np.float32)/255;m=al>0;L=cv2.cvtColor(a[...,:3],cv2.COLOR_RGB2LAB).astype(np.float32)
    L=np.where(m,L,L[m[...,0]].mean(0));s=cv2.resize(L,(n,n),interpolation=cv2.INTER_AREA);s=s[5:-5,5:-5]
    return s-cv2.GaussianBlur(s,(0,0),12)
def same(x,y):
    if np.abs(x-y).mean()<4:return True
    e=lambda s:np.sqrt((cv2.Sobel(s,cv2.CV_32F,1,0)**2+cv2.Sobel(s,cv2.CV_32F,0,1)**2).sum(2))
    u,v=e(x).ravel(),e(y).ravel();u=u-u.mean();v=v-v.mean();return u@v/np.sqrt((u@u)*(v@v)+1e-9)>TH
TH=float(sys.argv[1]) if len(sys.argv)>1 else .9
tot=0;R={}
for h in sorted(H):
    K=[]
    for d in H[h]:
        s=sig(d['img']);k=next((k for k in K if same(k['s'],s)),None)
        if k:k['more'].append(d);k['units']+=[u for u in d['units'] if u not in k['units']]
        else:K.append(dict(s=s,d=d,more=[],units=list(d['units']),flat=float(np.abs(s).mean())))
    R[h]=K;tot+=len(K);print(h,len(H[h]),'->',len(K),end='; ')
print('\ntotal',tot);pickle.dump(R,open('pat.pkl','wb'))
