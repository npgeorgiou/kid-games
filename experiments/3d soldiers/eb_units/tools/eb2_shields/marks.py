"""The pen for the EB2 shields: every shield is one line of text made of these marks. Middle 0,0; y down; shield 100 high.
1. Lines: c = brush line through points, an end written @x,y,turns rolls into a spiral around x,y; z = straight line with sharp corners; ar = arrow.
2. Shapes: s = smooth closed outline (* = sharp corner), p = straight-sided shape, and the ready marks (wheel, target, crescent, star, flower, torc ...).
   im = a figure taken from the paint by its colours (paint.py); xo = two marks, the ink they share left out; fd = a part of the field (r l u d halves, q quarters).
3. Repeats: X mirrored left-right, Y mirrored up-down, Q both, H turned half round, N turned n times."""
import numpy as np, math, os
from shapely.geometry import Polygon,Point,MultiPolygon,LineString
from shapely.ops import unary_union
from shapely import affinity,make_valid
rd=math.radians
def nums(t):return [tuple(float(a) for a in q.strip('*@').split(',')) for q in t.split()]
def cr(P,closed=False,k=8):
    P=np.asarray(P,float);n=len(P)
    if n<3 and not closed:return np.array([P[0]+(P[-1]-P[0])*u for u in np.linspace(0,1,k+1)])
    if n==3 and not closed:
        a,b=np.hypot(*(P[1]-P[0])),np.hypot(*(P[2]-P[1]));m=min(.75,max(.25,a/(a+b+1e-9)));t=np.linspace(0,1,2*k+1)[:,None]
        return P[0]*(t-m)*(t-1)/m+P[1]*t*(t-1)/(m*(m-1))+P[2]*t*(t-m)/(1-m)
    A=np.vstack([P[-1],P,P[0],P[1]]) if closed else np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);out=[]
    for i in range(1,len(A)-2):
        a,b,c,d=A[i-1:i+3];kn=lambda u,v:max(1e-3,np.hypot(*(v-u))**.5);t1=kn(a,b);t2=t1+kn(b,c);t3=t2+kn(c,d)
        for t in np.linspace(t1,t2,k,endpoint=False):
            A1=(t1-t)/t1*a+t/t1*b;A2=(t2-t)/(t2-t1)*b+(t-t1)/(t2-t1)*c;A3=(t3-t)/(t3-t2)*c+(t-t2)/(t3-t2)*d;B1=(t2-t)/t2*A1+t/t2*A2;B2=(t3-t)/(t3-t1)*A2+(t-t1)/(t3-t1)*A3;out.append((t2-t)/(t2-t1)*B1+(t-t1)/(t2-t1)*B2)
    if not closed:out.append(P[-1])
    return np.array(out)
def rollin(prev,J,cx,cy,turns,end):
    J=np.array(J);C=np.array([cx,cy]);d=J-prev;v=C-J;side=1 if d[0]*v[1]-d[1]*v[0]>=0 else -1;r=np.hypot(*v);a=math.atan2(-v[1],-v[0]);n=max(3,int(turns*10));e=end if end else max(.2,1-.62*turns)
    return [C+r*(1-(1-e)*i/n)*np.array([math.cos(a+side*2*math.pi*turns*i/n),math.sin(a+side*2*math.pi*turns*i/n)]) for i in range(1,n+1)]
def path(t):
    q=t.split();P=[];S=E=None
    for i,a in enumerate(q):
        v=tuple(float(x) for x in a.strip('@').split(','))
        if a[0]=='@':
            if i==0:S=v
            else:E=v
        else:P.append(np.array(v))
    mid=list(P)
    if E:mid=mid+rollin(P[-2],P[-1],E[0],E[1],E[2],E[3] if len(E)>3 else 0)
    if S:mid=rollin(P[1],P[0],S[0],S[1],S[2],S[3] if len(S)>3 else 0)[::-1]+mid
    return cr(mid,k=5)
def wid(P,w):
    if not isinstance(w,(tuple,list)):return np.full(len(P),float(w))
    d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];return np.interp(d/max(d[-1],1e-6),np.linspace(0,1,len(w)),w)
def c(t,w=1.6,ball=0):
    P=path(t);o=[('l',P,wid(P,w))]
    if ball:o.append(('p',[disc(P[-1],ball)]))
    return o
def z(t,w=1.6):return [('z',np.array(nums(t)),w)]
def zc(t,w=1.6):P=nums(t);return [('z',np.array(P+P[:2]),w)]
def cc(t,w=1.6):P=cr(nums(t),True);return [('l',np.vstack([P,P[:1]]),np.full(len(P)+1,float(w)))]
def ar(t,w=1.2,h=3.5,b=0):
    P=cr(nums(t));d=P[-1]-P[-2];d/=np.hypot(*d);n=np.array([-d[1],d[0]]);e=P[-1];hd=[('p',[np.array([e+d*h*.35,e-d*h*.75+n*h*.5,e-d*h*.45,e-d*h*.75-n*h*.5])])]
    return [('l',P,wid(P,w))]+hd
def s(t):
    q=t.split();V=[tuple(float(x) for x in a.strip('*').split(',')) for a in q];K=[i for i,a in enumerate(q) if a[-1]=='*']
    if not K:return [('p',[cr(V,True)])]
    V=V[K[0]:]+V[:K[0]];K=[k-K[0] for k in K]+[len(V)];V=V+V[:1];return [('p',[np.vstack([cr(V[a:b+1])[:-1] for a,b in zip(K,K[1:])])])]
def p(t):return [('p',[np.array(nums(t))])]
def ho(a,b):
    """a with b cut out."""
    return [('cut',a,b)]
def disc(C,r,ry=None,a=0,n=40):
    u=np.linspace(0,2*math.pi,n,endpoint=False);x,y=r*np.cos(u),(ry or r)*np.sin(u);k,q=math.cos(rd(a)),math.sin(rd(a));return np.stack([C[0]+x*k-y*q,C[1]+x*q+y*k],1)
def ci(x,y,r,ry=None,a=0):return [('p',[disc((x,y),r,ry,a)])]
def ri(x,y,r,w=1.3,ry=None,a=0):P=disc((x,y),r-w/2,ry-w/2 if ry else None,a,60);return [('l',np.vstack([P,P[:1]]),np.full(61,float(w)))]
def do(t,r=1):return [('p',[disc(q,r)]) for q in nums(t)]
def wh(x,y,r,n=8,w=1.2,hub=0,a=0,ry=None):
    o=ri(x,y,r,w,ry);k=(ry or r)/r;o+=[('z',np.array([(x,y),(x+(r-w/2)*math.sin(rd(a+360*i/n)),y-(r-w/2)*k*math.cos(rd(a+360*i/n)))]),w) for i in range(n)];return o+(ci(x,y,hub) if hub else [])
def tg(x,y,r,w=1.2,n=2,dot=1.2,ry=None):
    o=[];g=(r-dot)/n if n else 0
    for i in range(n):q=r-i*g;o+=ri(x,y,q,w,q*ry/r if ry else None)
    return o+(ci(x,y,dot,dot*ry/r if ry else None) if dot else [])
def mv(o,x=0,y=0,k=1,a=0,m=1,ky=1):
    C,S=math.cos(rd(a)),math.sin(rd(a));T=np.array([[C*m*k,-S*k*ky],[S*m*k,C*k*ky]]);f=lambda P:np.asarray(P)[:,:2]@T.T+(x,y);out=[]
    for q in o:
        if q[0]=='keep':out.append(q);continue
        if q[0]=='p':out.append(('p',[f(R) for R in q[1]]))
        elif q[0]=='geo':out.append(('geo',affinity.affine_transform(q[1],[T[0,0],T[0,1],T[1,0],T[1,1],x,y])))
        elif q[0] in('cut','and','xor'):out.append((q[0],mv(q[1],x,y,k,a,m,ky),mv(q[2],x,y,k,a,m,ky)))
        elif q[0]=='field':out.append(('field',mv(q[1],x,y,k,a,m,ky)))
        elif q[0]=='z':out.append(('z',f(q[1]),q[2]*abs(k)))
        else:out.append(('l',f(q[1]),q[2]*abs(k)))
    return out
def mo(x,y,r,a=0,k=.42,sy=1):
    i=r*(1.02-k*.32);dy=-r*k*1.25;yy=(r*r-i*i+dy*dy)/(2*dy);xx=math.sqrt(max(.01,r*r-yy*yy));A0=math.atan2(yy,xx);A1=math.pi-A0;B0=math.atan2(yy-dy,xx);B1=math.atan2(yy-dy,-xx);B1=B1 if B1>B0 else B1+2*math.pi
    u=np.linspace(A0,A1,30);v=np.linspace(B1,B0,30);P=np.vstack([np.stack([r*np.cos(u),r*np.sin(u)],1),np.stack([i*np.cos(v),dy+i*np.sin(v)],1)]);P[:,1]-=0;return mv([('p',[P])],x,y,1,a,1,sy)
def st(x,y,n,r,r2,a=0,ky=1):
    f=np.radians(a-90+np.arange(2*n)*180/n);q=np.where(np.arange(2*n)%2,r2,r);return [('p',[np.stack([x+q*np.cos(f),y+q*np.sin(f)*ky],1)])]
def pet(l,w,r0=0,b=.6,tip=0):
    """A petal pointing up from r0 to l, widest at b; tip 1 = round end."""
    h=l-r0
    if b<=.36 and not tip:                                                         # a ray: round foot, straight sides, sharp tip
        q=min(w/2,h*.3);u=np.linspace(0,math.pi,9);return [('p',[np.vstack([np.stack([q*np.cos(u),-r0-q+q*np.sin(u)],1),[(0,-l)]])])]
    k=[(0,-r0),(w/2,-r0-h*b)]+([(w*.36,-l+h*.05)] if tip else [])+[(0,-l)]+([(-w*.36,-l+h*.05)] if tip else [])+[(-w/2,-r0-h*b)]
    t=' '.join(f'{a},{b_}'+('*' if i==0 or (not tip and i==2) else '') for i,(a,b_) in enumerate(k));return s(t)
def fl(x,y,n,r,w,a=0,r0=0,b=.6,tip=0,hub=0,k2=1):
    o=[]
    for i in range(n):o+=mv(pet(r*(k2 if i%2 else 1),w,r0,b,tip),x,y,1,a+360*i/n)
    return o+(ci(x,y,hub) if hub else [])
def to(x,y,r,w=1.3,a=0,b=1.4,g=44,ry=None):
    u=np.radians(np.linspace(a+g/2,a+360-g/2,40));P=np.stack([x+(r-w/2)*np.sin(u),y-((ry or r)-w/2)*np.cos(u)],1);o=[('l',P,np.full(40,float(w)))]
    return o+(do(f'{P[0,0]},{P[0,1]} {P[-1,0]},{P[-1,1]}',b) if b else [])
def bd(x,y,r,n,d,a=0,ry=None):return [('p',[disc((x+r*math.sin(rd(a+360*i/n)),y-(ry or r)*math.cos(rd(a+360*i/n))),d)]) for i in range(n)]
def bt(x,y,r,n,d,a=0,g=50):return [('p',[disc((x+r*math.sin(q),y-r*math.cos(q)),d)]) for q in np.radians(np.linspace(a+g/2,a+360-g/2,n))]
def sq(x,y,w,h=None,a=0):h=h or w;return mv([('p',[np.array([(-w/2,-h/2),(w/2,-h/2),(w/2,h/2),(-w/2,h/2)])])],x,y,1,a)
def lz(x,y,w,h):return [('p',[np.array([(x,y-h/2),(x+w/2,y),(x,y+h/2),(x-w/2,y)])])]
def ch(x0,y0,x1,y1,nx,ny,odd=0):
    a,b=(x1-x0)/nx,(y1-y0)/ny;return [('p',[np.array([(x0+i*a,y0+j*b),(x0+(i+1)*a,y0+j*b),(x0+(i+1)*a,y0+(j+1)*b),(x0+i*a,y0+(j+1)*b)])]) for i in range(int(nx)) for j in range(int(ny)) if (i+j)%2==odd]
def cl(x0,y0,x1,y1,nx,ny):
    """Lozenges set point to point in a box."""
    a,b=(x1-x0)/nx,(y1-y0)/ny;box=[('p',[np.array([(x0,y0),(x1,y0),(x1,y1),(x0,y1)])])];return ins([q for i in range(int(nx)+1) for j in range(int(ny)+1) for q in lz(x0+i*a,y0+(j+.5)*b,a,b)],box)
def ins(a,b):return [('and',a,b)]
def ts(x,y,r,a=0,m=1,w=1.4,turns=1.5,n=3,R=.55):
    """Spirals (three) let out from the middle."""
    q=r*(1-R);C=r*R;o=[]
    for i in range(int(n)):o+=mv(c(f'0,0 {q*.72},{-C*.35} {q},{-C} @0,{-C},{turns}',w),x,y,1,a+360*i/n,m)
    return o
def ss(x,y,h,w=1.6,a=0,m=1,turns=1.05,f=.42,k=1):
    """An S with rolled ends; k = lower end bigger than the upper; f = share of the height the two rolls take."""
    r=h*f/2;r2=r*k;r1=r*(2-k);e=f'{turns},.25' if turns<1 else turns
    return mv(c(f'@0,{-h/2+r1},{e} {-r1},{-h/2+r1*1.05} {-r1*.62},{-h/2+r1*1.85} 0,{r1-r2} {r2*.62},{h/2-r2*1.85} {r2},{h/2-r2*1.05} @0,{h/2-r2},{e}',w),x,y,1,a,m)
def sp(x,y,r,turns=2,a=0,m=1,w=1.4):
    u=np.linspace(0,1,int(24*turns)+4);t=-2*math.pi*turns*(1-u)+rd(a)-math.pi/2;q=(r-w/2)*(.12+.88*u);P=np.stack([x+m*q*np.cos(t),y+q*np.sin(t)],1);return [('l',P,np.full(len(P),float(w)))]
def la(t,n,l,w,stem=.8,sp_=38,sides=2,tip=0,b=.5):
    """Twig: a stem with n leaves (or pairs of leaves)."""
    P=cr(nums(t),k=10);d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];o=[('l',P,np.full(len(P),float(stem)))] if stem else []
    for i in range(int(n)):
        u=d[-1]*(i+.6)/n;x,y=np.interp(u,d,P[:,0]),np.interp(u,d,P[:,1]);e=min(d[-1],u+1);v=(np.interp(e,d,P[:,0])-np.interp(e-1.5,d,P[:,0]),np.interp(e,d,P[:,1])-np.interp(e-1.5,d,P[:,1]));an=math.degrees(math.atan2(v[1],v[0]))+90
        for sd in((-1,1) if sides==2 else (sides,)):o+=mv(pet(l,w,.2,b,tip),x,y,1,an+sd*sp_)
    return o
def wg(x,y,l,n=6,a=0,m=1,h=.55,f=1.7):
    """A spread wing: shoulder at x,y, feathers hanging from its top edge, the longest at the tip."""
    o=s(f'0,0* {l*.18},{-l*.16} {l*.55},{-l*.2} {l*.86},{-l*.1}* {l*.6},{-l*.06} {l*.3},{l*.0} {l*.1},{l*.1}')
    for i in range(int(n)):
        u=(i+.5)/n;x0=l*(.08+.74*u);y0=l*(.06-.14*u);L=l*h*(.55+.5*u);an=180-(12+58*u**1.3);o+=mv(pet(L,l*f/n*.42,0,.62,1),x0,y0,1,an)
    return mv(o,x,y,1,a,m)
def fe(t,n,l0,l1,a0,a1,w,tip=1):
    """Feathers in a row along a line, turning from a0 to a1."""
    P=cr(nums(t),k=10);o=[]
    for i in range(int(n)):
        u=i/max(1,n-1);q=P[int(round(u*(len(P)-1)))];o+=mv(pet(l0+(l1-l0)*u,w,0,.62,tip),q[0],q[1],1,a0+(a1-a0)*u)
    return o
def ta(x,y,h,w=1.2,arms=0,fill=0):
    """Tanit's sign: triangle, bar, disc; arms = raised hands."""
    b=h*.3;t=y+h/2;m=y-h*.08;r=h*.17;o=(p(f'{x},{m} {x+b},{t} {x-b},{t}') if fill else zc(f'{x},{m} {x+b},{t-w/2} {x-b},{t-w/2}',w))+(z(f'{x-b*1.1},{m} {x+b*1.1},{m}',w) if not arms else z(f'{x-b},{m-arms} {x-b},{m} {x+b},{m} {x+b},{m-arms}',w))
    return o+(ci(x,m-r-w*.4,r) if fill else ri(x,m-r,r,w))
def zz(x0,x1,y,n,h,w):return z(' '.join(f'{x0+(x1-x0)*i/(2*n)},{y+(h/2 if i%2 else -h/2)}' for i in range(int(2*n)+1)),w)
def wa(x0,x1,y,n,h,w):return c(' '.join(f'{x0+(x1-x0)*i/(2*n)},{y+(h/2 if i%2 else -h/2)}' for i in range(int(2*n)+1)),w)
def sw(x0,x1,y,n,h):u=(x1-x0)/n;return [('p',[np.array([(x0+i*u,y),(x0+(i+1)*u,y),(x0+(i+.5)*u,y+h)])]) for i in range(int(n))]
def ke(x0,x1,y,n,h,w,m=1):
    """Greek key."""
    u=(x1-x0)/n;h=h-w;return [q for i in range(int(n)) for q in z(' '.join(f'{x0+(i+a)*u},{y+m*b*h}' for a,b in((0,.5),(0,-.5),(.66,-.5),(.66,.1),(.33,.1),(.33,-.14))),w)]+z(f'{x0-w/2},{y+m*h/2} {x1},{y+m*h/2}',w)
def X(o):return o+mv(o,m=-1)
def Y(o):return o+mv(o,m=-1,a=180)
def Q(o):return X(Y(o))
def H(o):return o+mv(o,a=180)
def N(n,o,a=0):return [q for i in range(int(n)) for q in mv(o,a=a+360*i/n)]
def mt(x,o):return o+mv(mv(o,-x),m=-1,x=x)      # mirrored about a line at x
def whole(P):
    """The area of an outline; one that crosses itself keeps all its loops."""
    g=Polygon(P)
    return g if g.is_valid else unary_union([p for p in getattr(make_valid(g),'geoms',[make_valid(g)]) if p.area>0])
def geom(o,fld=None):
    G=[]
    for q in o:
        if q[0]=='keep':continue
        if q[0]=='p':
            g=whole(q[1][0])
        elif q[0]=='geo':g=q[1].buffer(0)
        elif q[0]=='xor':g=geom(q[1],fld).symmetric_difference(geom(q[2],fld))
        elif q[0]=='cut':g=geom(q[1],fld).difference(geom(q[2],fld))
        elif q[0]=='and':g=geom(q[1],fld).intersection(geom(q[2],fld))
        elif q[0]=='z':
            P=q[1];closed=len(P)>3 and np.allclose(P[0],P[-2]) and np.allclose(P[1],P[-1]);g=LineString(P[:-1] if closed else P).buffer(q[2]/2,cap_style=3 if closed else 2,join_style=2,mitre_limit=8)
            if closed:g=g.union(LineString(P[-3:]).buffer(q[2]/2,cap_style=2,join_style=2,mitre_limit=8))
        elif q[0]=='field':g=geom(q[1],fld).intersection(fld) if fld is not None else geom(q[1])
        else:
            P,w=q[1],q[2];g=unary_union([MultiPolygon([Point(P[i]).buffer(max(w[i]/2,.04),10),Point(P[i+1]).buffer(max(w[i+1]/2,.04),10)]).convex_hull for i in range(len(P)-1)])
        G.append(g)
    return unary_union(G)
def F(o):return [('field',o)]                      # a pattern that fills the shield to its edge
def tf(x,y,r,a=0,w=.5,n=3,sp_=55,tip=1,b=.68):
    """Fan of n drops."""
    return mv([q for i in range(int(n)) for q in mv(pet(r,r*w,0,b,tip),a=(i-(n-1)/2)*sp_)],x,y,1,a)
def qf(x,y,r,a=0,n=4,d=.5,hub=0):return bd(x,y,r*(1-d),n,r*d,a)+(ci(x,y,hub) if hub else [])
def sun(x,y,r,n,w=1,l=2,dot=1.5,a=0):return ri(x,y,r-l*1.3,w)+(ci(x,y,dot) if dot else [])+[('z',np.array([(x+q*math.sin(rd(a+360*i/n)),y-q*math.cos(rd(a+360*i/n))) for q in(r-l,r)]),w) for i in range(n)]
def tr(x,y,r,a=0,m=1,n=3,w=(4.5,4.5,.4),bow=.42):
    """Whirl of n bent, pointed arms."""
    w=tuple(q*r/9 for q in w);return mv(N(n,c(f'0,0 {r*bow*.75},{-r*.45} {r*.12},{-r}',w)),x,y,1,a,m)
def tc(x,y,r,w=1.2,a=45,n=4,t=3,g=.45):
    """Cross with forked ends."""
    o=z(f'0,0 0,{-r*.62}',w)+z(f'{-r*g*.62},{-r*.62} {r*g*.62},{-r*.62}',w)+[q for i in range(int(t)) for q in z(f'{r*g*(-.55+1.1*i/(t-1))},{-r*.62} {r*g*(-.55+1.1*i/(t-1))},{-r}',w)];return mv(N(n,o),x,y,1,a)
def cb(x,y,h,w0,w1,n=6,d=1.1,a=0):
    """Club: thick end up, with knots."""
    o=c(f'0,{-h/2+w0/2} 0,{h/2-w1/2}',(w0,w1));
    for i in range(int(n)):
        u=(i+.5)/n*.86;yy=-h/2+w0/2+u*(h-w0);q=(w0+(w1-w0)*u)/2;o+=do(f'{-q*1.05},{yy} {q*1.05},{yy+h/n*.35}',d)
    return mv(o,x,y,1,a)
def k(x0,y0,x1,y1):return [('keep',(x0,y0,x1,y1))]
def hm(x,y,r,a=0,w=3,g=90):
    """Crescent with long horns: an open ring thinning to its points."""
    u=np.radians(np.linspace(a+g/2,a+360-g/2,50));q=r-w/2;P=np.stack([x+q*np.sin(u),y-q*np.cos(u)],1);return [('l',P,w*np.sin(np.linspace(0.02,math.pi-.02,50))**.7)]
def rw(n,dx,dy,o):
    """n copies in a row, each moved by dx,dy, the row's middle where o is drawn."""
    return [q for i in range(int(n)) for q in mv(o,(i-(n-1)/2)*dx,(i-(n-1)/2)*dy)]
def az(t,w=1.2,h=3.5):P=nums(t);return z(t,w)+ar(f'{P[-2][0]},{P[-2][1]} {P[-1][0]},{P[-1][1]}',w,h)
def ra(t,w,b=.3,tip=0):(x,y),(u,v)=nums(t);return mv(pet(math.hypot(u-x,v-y),w,0,b,tip),x,y,1,math.degrees(math.atan2(v-y,u-x))+90)
def tw(t,n,l,w=1.6,sp_=45):
    """Bare twig: a stem with n pairs of straight side shoots."""
    (x,y),(u,v)=nums(t);L=math.hypot(u-x,v-y);o=z(f'0,0 0,{-L}',w)
    for i in range(int(n)):h=L*(.12+.72*i/max(1,n-1));o+=z(f'{-l*math.sin(rd(sp_))},{-h-l*math.cos(rd(sp_))} 0,{-h} {l*math.sin(rd(sp_))},{-h-l*math.cos(rd(sp_))}',w)
    return mv(o,x,y,1,math.degrees(math.atan2(v-y,u-x))+90)
def ln(x,y,w,h,a=0):return mv(s(f'0,{-h/2}* {w/2},0 0,{h/2}* {-w/2},0'),x,y,1,a)
def wo(rx,ry,n,amp,w=1.2,a=0):
    """A closed wavy line around an oval."""
    u=np.linspace(0,2*math.pi,int(n)*14,endpoint=False);s_=1+amp/((rx+ry)/2)*np.sin(n*u+rd(a));P=np.stack([rx*s_*np.sin(u),-ry*s_*np.cos(u)],1);return [('l',np.vstack([P,P[:1]]),np.full(len(P)+1,float(w)))]
def swk(x,y,r,w=1.4,a=0,m=1):return mv(N(4,z(f'0,0 0,{-r+w/2} {r*.8},{-r+w/2}',w)),x,y,1,a,m)
def lk(x,y,r,w=1.2,a=0,d=1.0,b=0,g=30):
    """Two rings linked: side by side when a = 0."""
    q=r*d/2;return mv(to(-q,0,r,w,-90,b,g)+to(q,0,r,w,90,b,g) if g else ri(-q,0,r,w)+ri(q,0,r,w),x,y,1,a)
def tu(x,y,r,a=0):
    """Small lily: a middle petal and two bent-back ones."""
    return mv(pet(r,r*.35,0,.6)+X(c(f'0,0 {r*.3},{-r*.55} {r*.8},{-r*.6} {r*.95},{-r*.3}',(r*.15,r*.24,r*.2,.15))),x,y,1,a)
def face():
    """Bearded mask in a drop, two spirals of hair."""
    return ho(s('0,-9.5 6,-10.5 9,-5 7,3 3,10 0,12 -3,10 -7,3 -9,-5 -6,-10.5'),X(c('1.5,-5 2.5,-8 @5,-7.2,1.1',.8)+s('1.5,.5* 4,-1.8 6.5,-.5* 4,.8'))+p('0,-3 1.4,4 -1.4,4')+c('-2.5,6 0,7 2.5,6',.9))
def hk(x,y,r,a=0,m=1):
    """One curl of a running wave."""
    return mv(c(f'{-r*.1},{r*.6} {-r*.05},{-r*.1} {r*.35},{-r*.5} {r*.65},{-r*.2} {r*.4},{r*.02}',(r*.5,r*.42,r*.34,r*.26,r*.1)),x,y,1,a,m)
def dl(t,w=1.8,d=.7,g=1.9):
    """A line with a row of dots on both sides."""
    P=nums(t);o=z(t,w)
    for (x,y),(u,v) in zip(P,P[1:]):
        L=math.hypot(u-x,v-y);n=max(1,int(L/g));a,b=(u-x)/L,(v-y)/L
        for i in range(n):q=(i+.5)*L/n;o+=[('p',[disc((x+a*q+k*-b*(w/2+d*1.3),y+b*q+k*a*(w/2+d*1.3)),d,n=12)]) for k in(-1,1)]
    return o
def pl(x,y,r,a=0):
    """Three ringed balls, each with a pointed leaf bent round it."""
    return mv(N(3,ri(0,-r*.4,r*.33,r*.11)+ci(0,-r*.4,r*.1)+s(f'{-r*.55},{-r*.45}* {-r*.3},{-r*.95} {r*.2},{-r*.98} {r*.6},{-r*.75}* {r*.1},{-r*.8} {-r*.3},{-r*.72}')),x,y,1,a)
def wr(r,n,l=7,w=2.4,ry=None,gap=12,stem=.8,x=0,y=0):
    """Laurel wreath, two branches tied at the foot."""
    ry=ry or r;P=' '.join(f'{r*math.sin(rd(a))},{-ry*math.cos(rd(a))}' for a in np.linspace(180-gap*.5,gap,8));return mv(X(la(P,n,l,w,stem,32)),x,y)
def A_(x,y,h,w=5,b=.62):
    """Letter A."""
    k=h*.42;q=-h/2+h*b;return z(f'{x-k},{y+h/2} {x},{y-h/2+w*.9} {x+k},{y+h/2}',w)+z(f'{x-k*b},{y+q} {x+k*b},{y+q}',w*.85)
def L_(x,y,h,w=5):k=h*.45;return z(f'{x-k},{y+h/2} {x},{y-h/2+w*.9} {x+k},{y+h/2}',w)
def M_(x,y,h,w=4):k=h*.42;return z(f'{x-k},{y+h/2} {x-k*.72},{y-h/2} {x},{y+h*.28} {x+k*.72},{y-h/2} {x+k},{y+h/2}',w)
def vase(o):return s('0,16* 2.8,15 1.5,11 5,6 8.5,-2 8,-7 3.5,-9.5 3,-14 6,-17* -6,-17* -3,-14 -3.5,-9.5 -8,-7 -8.5,-2 -5,6 -1.5,11 -2.8,15')+X(c('7.5,-5 11.5,-11 10,-16.5 4,-16',2)) if o else []
def fig(mode,x0,y0,x1,y1):
    """An animal, person or head: its outline and inner lines are drawn over the picture itself (grab.py)."""
    return [('keep',(x0,y0,x1,y1),mode)]
def ry(x,y,n,r,w,a=0,r0=4,hub=3,k2=1,b=.22):
    """Star of loose rays round a ball."""
    return fl(x,y,n,r,w,a,r0,b,0,hub,k2)
SHIELD=[0]                                         # the number of the shield being drawn, for im
def im(cage,inks,grounds,**k):
    """A figure taken from the shield's own paint (paint.py): the corners of its area, its colours, the colours round it."""
    from paint import taken
    return [('geo',taken(SHIELD[0],cage,inks,grounds,**k))]
def bf(name,w,h,x=0,y=0,m=1):
    """A finished figure in place of one the paint shows too poorly, as big as the box w by h lets it, its middle at x,y (m = -1: looking the other way): a picture the user sent (his_pictures), else one of figures.json."""
    import sys;sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','symbols'))
    from creatures import F as figure
    from pen import his
    g=(his(name) if name in ('crab','snake','griffin','horse head') else figure(name)).g;a,b,c_,d=g.bounds;k_=min(w/(c_-a),h/(d-b));return mv([('geo',affinity.translate(g,-(a+c_)/2,-(b+d)/2))],x,y,k_,0,m)
def xo(a,b):return [('xor',a,b)]
def fd(part):
    """A part of the field, to the shield's edge: r l u d = halves, q = upper right and lower left, v = the other two."""
    B={'r':((0,-60,99,60),),'l':((-99,-60,0,60),),'u':((-99,-60,99,0),),'d':((-99,0,99,60),),'q':((0,-60,99,0),(-99,0,0,60)),'v':((-99,-60,0,0),(0,0,99,60))}[part]
    return F([('p',[np.array([(a,b),(c_,b),(c_,d),(a,d)])]) for a,b,c_,d in B])
def tn(o,a,k=1,x=None,y=None):
    """Turned a degrees round its own middle (and set at x,y): a figure painted lying or head down stands up."""
    b=geom(o).bounds;p,q=(b[0]+b[2])/2,(b[1]+b[3])/2;return mv(mv(o,-p,-q),p if x is None else x,q if y is None else y,k,a)
def sg(r0,r1,h):
    """The upper right quarter of a ring from r0 to r1, h clear of the cross through the middle."""
    return ins(ho(ci(0,0,r1),ci(0,0,r0)),p(f'{h},-60 60,-60 60,{-h} {h},{-h}'))
def br(o,a=-1.2,b=1.2):
    """A figure crossed by the shield's upright rib (from x a to b): the rib taken out, the figure closed across it."""
    g=geom(o);far=lambda x0,x1:Polygon([(x0,-70),(x1,-70),(x1,70),(x0,70)]);L,R=(shp for shp in (g.intersection(far(a-.7,a)),g.intersection(far(b,b+.7))));g=g.difference(far(a,b));P=lambda q:[p for p in getattr(q,'geoms',[q]) if p.geom_type=='Polygon' and not p.is_empty];add=[]
    for p in P(L):
        for q in P(R):
            if min(p.bounds[3],q.bounds[3])-max(p.bounds[1],q.bounds[1])>-.8:add.append(p.union(q).convex_hull)
    return [('geo',unary_union([g,*add]).buffer(.05))]
def be(a,b,w=.8):
    """a in front of b: a gap w wide between them."""
    return a+[('geo',geom(b).difference(geom(a).buffer(w)))]

def oc(x,y,r,n,step,w=1,gap=110,ry=None,a=0):
    """n open circles one inside the other, all open on the same side (up), the gap in degrees."""
    return mv([q for i in range(int(n)) for q in to(0,0,r-i*step,w,0,0,gap,(ry or r)-i*step)],x,y,1,a)
def bl(r,a=0):
    """The winged thunderbolt: three barbed darts and two flames up and down, four raised wings."""
    o=Y(ar('0,-5 0,-29',1.6,4.6)+sq(0,-4,5,1.1))+Q(ar('1.8,-6 10,-24.5',1.1,3.8)+c('1.2,-6 3,-13 3.9,-19 6,-26.5',(1,1.3,1,.3))+c('2.4,-3.2 7,-4 10.4,-7.6 14,-16.5',(1.6,2.3,2.1,.3))+c('5.6,-5.2 9,-9.6 10.4,-16',(1.1,1.6,.3))+c('3.4,-5 6,-8.4 7.2,-13',(.9,1.3,.3)))+ci(0,0,2.9)
    return mv(o,0,0,r/30,a)
def fi(o,x0,y0,x1,y1):
    """A figure hidden by the boss and its plate (the box x0,y0 x1,y1), finished behind it: what ends at one side goes on, smoothly widening or narrowing, to what begins at the other."""
    B=Polygon([(x0,y0),(x1,y0),(x1,y1),(x0,y1)]);g=geom(o).difference(B);e=.5;add=[]
    def ends(strip,k):return sorted((p.bounds[k],p.bounds[k+2]) for p in getattr(g.intersection(strip),'geoms',[g.intersection(strip)]) if p.geom_type=='Polygon' and p.bounds[k+2]-p.bounds[k]>.5)
    R=lambda a,b,c_,d:Polygon([(a,b),(c_,b),(c_,d),(a,d)])
    for A,C,q in ((ends(R(x0,y0-e,x1,y0),0),ends(R(x0,y1,x1,y1+e),0),lambda a,b:[(a[0],y0-e),(a[1],y0-e),(b[1],y1+e),(b[0],y1+e)]),(ends(R(x0-e,y0,x0,y1),1),ends(R(x1,y0,x1+e,y1),1),lambda a,b:[(x0-e,a[0]),(x0-e,a[1]),(x1+e,b[1]),(x1+e,b[0])])):
        if not A or not C:continue
        m=lambda t:(t[0]+t[1])/2
        for i in range(max(len(A),len(C))):a=A[round(i*(len(A)-1)/max(1,max(len(A),len(C))-1))];b=C[round(i*(len(C)-1)/max(1,max(len(A),len(C))-1))];add.append(Polygon(q(a,b)).convex_hull)
    return [('geo',unary_union([g,*add]).buffer(.05))]
def hu(o,rx,ry=None,hub=0,far=1.4):
    """A design that stops round the boss (an oval rx,ry), finished behind it: each limb that begins near it goes on, narrowing, to the middle, where they meet (hub: a ball there)."""
    ry=ry or rx;E=lambda k:Polygon(disc((0,0),rx*k,ry*k));g=geom(o).difference(E(.97));add=[]
    for p_ in getattr(g,'geoms',[g]):
        if p_.geom_type!='Polygon':continue
        near=min(math.hypot(x/rx,y/ry) for x,y in p_.exterior.segmentize(.5).coords)
        if near>1.5:continue
        foot=p_.intersection(E(near+far/min(rx,ry)))
        for q_ in getattr(foot,'geoms',[foot]):
            if q_.geom_type=='Polygon' and q_.area>.2:add.append(unary_union([q_,Point(0,0).buffer(min(1.1,max(.3,q_.area/far*.3)))]).convex_hull)
    return [('geo',unary_union([g,*add,*([Point(0,0).buffer(hub)] if hub else [])]).buffer(.04))]
