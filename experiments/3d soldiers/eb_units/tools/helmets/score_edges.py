"""Turns the model's guesses into the edge lines the builder uses (lines.json) and draws them (green) over the older traced ones (pink): u.png. Every head is judged by a model that did not learn from it."""
from edge import *
import pickle,warnings
D=all_unrolled();P_=pickle.load(open('prob.pkl','rb'));res={}
def line(n):
    p=np.nanmean(np.stack(P_[n]),0);L=np.log(np.clip(p,.02,.98)/(1-np.clip(p,.02,.98)));L=np.nan_to_num(L,nan=0)
    a=nd.gaussian_filter(np.nan_to_num(p,nan=.5),(1,1.5));ed=np.maximum(-(np.roll(a,-2,0)-np.roll(a,2,0)),0)*6;ed[:4]=ed[-4:]=0
    return path(L,ed),p
if __name__=='__main__':
    im=[];E=[]
    for n in range(105):
        s,p=line(n);res[n]=s;c=D[n][0][0].astype(np.uint8)[:,:,::-1];r=cv2.resize(c,(182,170),interpolation=cv2.INTER_NEAREST)[40:].copy();h=np.arange(WI)*2
        if NAMES[n][1] in HE.EDGE:e=traced(n);cv2.polylines(r,[np.c_[h,e-40].astype(int)],False,(255,0,255),1);k=np.arange(WI)<48;E.append((n,np.median(abs(s-e)),abs(s-e)[k].mean(),abs(s-e).mean()))
        cv2.polylines(r,[np.c_[h,s-40].astype(int)],False,(0,255,0),1);cv2.putText(r,f'{n}',(3,12),0,.4,(255,255,255),1);im.append(r)
    im+=[im[0]*0]*3;cv2.imwrite('u.png',np.vstack([np.hstack(im[i:i+12]) for i in range(0,108,12)]));E=np.array(E);print('median row error (1 row = 2.7 mm)',np.median(E[:,1]),'front mean<3:',(E[:,2]<3).sum(),'of',len(E));print([(int(a),round(b,1),round(c,1)) for a,_,b,c in E if b>4])
    json.dump({str(k):v.tolist() for k,v in res.items()},open('lines.json','w'))
