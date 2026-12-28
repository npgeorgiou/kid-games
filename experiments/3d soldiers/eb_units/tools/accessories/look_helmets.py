"""Every helmet beside the mod's own painted head it comes from: python3 look_helmets.py <out folder> [model number,...]

Needs ACC_MODELS and ACC_WORK (heads.pkl of 4_helmets.py). Per helmet: the mod's head in its paint, then ours on the user's head; front, side, half behind. Sixteen to a picture.
"""
import ctypes, importlib.util, os, pickle, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import cv2, numpy as np
spec = importlib.util.spec_from_file_location('helmets', HERE + '/4_helmets.py'); H = importlib.util.module_from_spec(spec); spec.loader.exec_module(H)
from paint import picture, shown
RASTER = r'''
#include <math.h>
// triangles on screen: x, y, depth (bigger = nearer) per corner; paint coordinates and light per corner; one colour per triangle where there is no paint
void raster(int n,const float*p,const float*uv,const float*sh,const int*flat,const unsigned char*tex,int tw,int th,unsigned char*img,float*zb,int S){
 for(int t=0;t<n;t++){const float*a=p+9*t,*b=a+3,*c=a+6;float d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0]);if(fabsf(d)<1e-6)continue;
 int x0=fmaxf(0,floorf(fminf(a[0],fminf(b[0],c[0])))),x1=fminf(S-1,ceilf(fmaxf(a[0],fmaxf(b[0],c[0])))),y0=fmaxf(0,floorf(fminf(a[1],fminf(b[1],c[1])))),y1=fminf(S-1,ceilf(fmaxf(a[1],fmaxf(b[1],c[1]))));
 for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float X=x+.5f,Y=y+.5f,v=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d,w=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d,u=1-v-w;if(u<0||v<0||w<0)continue;
 float z=u*a[2]+v*b[2]+w*c[2];if(z<=zb[y*S+x])continue;float s=u*sh[3*t]+v*sh[3*t+1]+w*sh[3*t+2];int col[3]={flat[t]>>16&255,flat[t]>>8&255,flat[t]&255};
 if(tex){const float*q=uv+6*t;float U=u*q[0]+v*q[2]+w*q[4],V=u*q[1]+v*q[3]+w*q[5];U-=floorf(U);V-=floorf(V);const unsigned char*T=tex+4*((int)(V*th)%th*tw+(int)(U*tw)%tw);if(T[3]<128)continue;for(int k=0;k<3;k++)col[k]=T[k];}
 zb[y*S+x]=z;for(int k=0;k<3;k++){float q=col[k]*s;img[3*(y*S+x)+k]=q>255?255:q;}}}}
'''
folder = tempfile.mkdtemp(); open(folder + '/r.c', 'w').write(RASTER); subprocess.run(['gcc', '-O3', '-shared', '-fPIC', folder + '/r.c', '-o', folder + '/r.so', '-lm'], check=True)
C = ctypes.CDLL(folder + '/r.so'); ptr = lambda a: a.ctypes.data_as(ctypes.c_void_p)

def shot(items, yaw, S=170, wide=.62, pitch=8):
    """A picture of items (points, triangles, paint coordinates, paint, colours), seen from yaw degrees (0 = the face)."""
    img = np.zeros((S, S, 3), np.uint8); img[:] = 185, 196, 189; deep = np.full((S, S), -1e9, np.float32); y, q = np.radians([yaw, pitch])
    d = np.array([np.sin(y) * np.cos(q), np.cos(y) * np.cos(q), np.sin(q)]); r = np.cross([0, 0, 1], d); r /= np.linalg.norm(r); u = np.cross(d, r); light = d * .75 + u * .55 + r * .35; light /= np.linalg.norm(light)
    for P, F, uv, paint, colour in items:
        T = P[F]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); N = np.zeros_like(P)
        for c in range(3): np.add.at(N, F[:, c], n)
        N = N[F]; N /= np.linalg.norm(N, axis=2, keepdims=True) + 1e-12; shade = (.45 + .6 * abs(N @ light)).astype(np.float32); Q = T - [0, .05, 1.66]
        p = np.stack([S / 2 + Q @ r * S / wide, S / 2 - Q @ u * S / wide, Q @ d * S / wide], 2).astype(np.float32).copy(); flat = np.ascontiguousarray(np.broadcast_to(colour, len(F)).astype(np.int32)); paint = None if paint is None else np.ascontiguousarray(paint)
        k = np.ascontiguousarray(uv[F].astype(np.float32)) if uv is not None else np.zeros((len(F), 3, 2), np.float32)
        C.raster(len(F), ptr(p), ptr(k), ptr(shade), ptr(flat), None if paint is None else ptr(paint), 0 if paint is None else paint.shape[1], 0 if paint is None else paint.shape[0], ptr(img), ptr(deep), S)
    return img[:, :, ::-1]

if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True); only = {int(x) for x in sys.argv[2].split(',')} if len(sys.argv) > 2 else None; V, T = H.mesh(H.ref()['BASE BODY.001']); T = T[(V[T][:, :, 2] > 1.35).all(1)]; rows = []
    for o in pickle.load(open(os.environ['ACC_WORK'] + '/heads.pkl', 'rb')):
        i = o['src'][0]
        if only and i not in only: continue
        P, F, U = H.head(i); mod = [(H.MOD_HEAD(P), F, U, picture(shown(i, U, F)[1]), 0)]; ours = [(V, T, None, None, 0x4a4a4a), (o['P'], o['F'], None, None, np.where(o['second'], 0xd8b020, 0x3f8f4a))]
        row = np.hstack([shot(z, yaw) for z in (mod, ours) for yaw in (0, 90, 150)]).copy(); cv2.putText(row, f"{i} {o['units'][0][:30]}", (4, 14), 0, .45, (0, 0, 0), 1, cv2.LINE_AA); rows.append(row)
    for n in range(0, len(rows), 16):
        r = rows[n:n + 16]; r += [np.zeros_like(r[0])] * (len(r) % 2); cv2.imwrite(f'{out}/helmets_{n // 16}.jpg', np.vstack([np.hstack(r[k:k + 2]) for k in range(0, len(r), 2)]))
    print('helmets', len(rows))
