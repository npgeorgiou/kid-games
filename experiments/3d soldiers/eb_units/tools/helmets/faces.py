"""The helmets' real faces: squares wherever two triangles came from one square."""
import numpy as np
def faces(F,diag):
    dg={tuple(x) for x in np.asarray(diag).tolist()};by={};out=[];used=set();F=[tuple(map(int,f)) for f in F]
    for i,f in enumerate(F):
        for k in range(3):
            e=tuple(sorted((f[k],f[(k+1)%3])))
            if e in dg:by.setdefault(e,[]).append((i,k))
    for e,l in by.items():
        if len(l)==2 and l[0][0] not in used and l[1][0] not in used:
            (i,k),(j,m)=l;a,b,c=F[i][k],F[i][(k+1)%3],F[i][(k+2)%3];d=F[j][(m+2)%3];out.append((a,d,b,c));used|={i,j}
    return out+[f for i,f in enumerate(F) if i not in used]
