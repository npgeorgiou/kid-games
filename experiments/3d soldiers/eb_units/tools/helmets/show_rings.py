"""For yourself: the rings (rings_by_hand.py, else rings_found.json) drawn on the originals: python3 show_rings.py out.png numbers (from 1)."""
from draft_rings import *
from rings_by_hand import HAND
def drawn(h,d,S=250):
    rings,end,down=d['rings'],d['end'],d.get('down',[])+([d['brim']] if 'brim' in d else [])
    P,F,U,T=original(h-1);z1=max([p[2] for r in rings for p in r if p is not None]+[np.max(np.array(end).reshape(-1,3)[:,2])])/1000;c=(0,.05,(z1+1.47)/2);w=max(.40,(z1-1.47)*1.12);out=[]
    from extrude import filled
    R=[filled(r) for r in rings]
    for yaw,pitch in((90,2),(35,28)):
        im=shot([(P,F,U,T,0xffffff,None)],yaw,pitch,S=S,w=w,c=c)[:,:,::-1].copy();y,q=np.radians([yaw,pitch]);d=np.array([np.sin(y)*np.cos(q),np.cos(y)*np.cos(q),np.sin(q)]);r=np.cross([0,0,1.],d);r/=np.linalg.norm(r);u=np.cross(d,r);to=lambda p:np.stack([S/2+(p-c)@r*S/w,S/2-(p-c)@u*S/w],-1).round().astype(np.int32)
        for i,L in enumerate(R):cv2.polylines(im,[to(L)],False,(0,255,0),1,16)
        for a in range(7):cv2.polylines(im,[to(np.array([L[a] for L in R]+[np.array(end).reshape(-1,3).mean(0)/1000.]))],False,(255,60,255),1,16)
        for L in down:cv2.polylines(im,[to(np.array([p for p in L if p is not None])/1000)],False,(0,220,255),1,16)
        cv2.polylines(im,[to(np.c_[0*RIMS[h-1][:,0]+.13,RIMS[h-1]])],False,(255,150,0),1,16) if yaw==90 else None
        cv2.polylines(im,[to(np.array(end).reshape(-1,3)/1000.)],False,(255,0,0),2,16);out.append(im)
    im=np.hstack(out);cv2.putText(im,str(h),(4,16),0,.55,(255,0,0),2,16);return im
if __name__=='__main__':
    D=json.load(open(HERE+'/data/rings_found.json'));L=[drawn(int(h),dict(D.get(h,{}),**HAND.get(int(h),{}))) for h in sys.argv[2:] if h in D or int(h) in HAND]
    while len(L)%3:L.append(L[0]*0+255)
    Image.fromarray(np.vstack([np.hstack(L[i:i+3]) for i in range(0,len(L),3)])).save(sys.argv[1])
