# python make_tile.py photo.png fabric_tile.png
# Tileable texture: (1) flatten low-frequency light, (2) roll by a weave-aligned half offset so the old edges meet in the middle,
# (3) cover that middle cross with the original through minimum-error cut paths (image quilting, Efros & Freeman).
import sys, cv2, numpy as np
src=cv2.imread(sys.argv[1]).astype(np.float32)
H,W=src.shape[:2]
g=cv2.cvtColor(src,cv2.COLOR_BGR2GRAY)
low=cv2.GaussianBlur(src,(0,0),60); flat=src-low+low.mean(axis=(0,1))
O=flat
def best_shift(n, axis):
    best=None
    for s in range(n//2-12,n//2+13):
        R=np.roll(g,s,axis=axis); e=np.mean((R-g)**2)
        if best is None or e<best[0]: best=(e,s)
    return best[1]
dx=best_shift(W,1); dy=best_shift(H,0)
R=np.roll(np.roll(O,dy,0),dx,1)
cx=dx; cy=dy   # seam lines of R are at x=dx and y=dy
err=np.sum((R-O)**2,axis=2)
def vcut(err, x0, x1, side):
    # DP min path top->bottom in columns [x0,x1); returns path x per row
    E=err[:,x0:x1].copy(); h,w=E.shape; C=E.copy(); B=np.zeros((h,w),int)
    for y in range(1,h):
        prev=C[y-1]; l=np.r_[np.inf,prev[:-1]]; r=np.r_[prev[1:],np.inf]
        st=np.stack([l,prev,r]); a=st.argmin(0); C[y]+=st.min(0); B[y]=a-1
    x=int(C[-1].argmin()); p=[0]*h
    for y in range(h-1,-1,-1): p[y]=x+x0; x+=B[y,x] if y>0 else 0
    return p
band=90
mask=np.zeros((H,W),np.float32)
L=vcut(err,cx-band,cx-8,0); Rr=vcut(err,cx+8,cx+band,1)
for y in range(H): mask[y,L[y]:Rr[y]]=1
T=vcut(err.T,cy-band,cy-8,0); Bt=vcut(err.T,cy+8,cy+band,1)
for x in range(W): mask[T[x]:Bt[x],x]=1
mask=cv2.GaussianBlur(mask,(0,0),6)[...,None]
out=R*(1-mask)+O*mask
out=np.clip(out,0,255).astype(np.uint8)
cv2.imwrite(sys.argv[2],out)
print(dx,dy)
