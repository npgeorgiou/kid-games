"""Borders and routes of a shield, laid from its tags: the drawing shows exactly what the shield maker will lay.
1. expand(tags): short words of drawings.txt written out as the words of symbols/shield_tags.txt; widths and inner edges are worked out from the rows.
     border @47 rows / @38 rows   outer side at 47, at 38 ... (hundredths of the shield's height)
     border @45~12~5 rows         a wreath: two branches from the foot up, open 12 degrees each side of the top and 5 of the foot
     moons n d r turn = rows      n half circles, r = their outer side, round points d from the middle, the first at turn degrees from the top; their ends run on to the edge or its border;
                                  neighbours stay clear of each other
     rails x y0 y1 = rows         upright lines at x and -x, from y0 to y1, outer row first; and their mirror below when y1 < 0
     ring @r rows / @r rows       borders round the middle, inside everything else: their outer side at r; @a,b = a lozenge a high and b wide to each side of the middle
     line x0 y0 x1 y1 = rows      one line, its upper (left) side first
   (all lengths in hundredths of the shield's height)
2. laid(tags, outline): the ink of all of them, bent along the shield's own edge or their line."""
import os,sys,math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','symbols'))
import numpy as np
from shapely import affinity
from shapely.geometry import LineString,Point,Polygon,box
from shapely.ops import unary_union
import borders,shield_parts
def expand(tags,w):
    """w = half the shield's width."""
    out=[];n=lambda *a:' '.join(f'{float(x):.3f}'.rstrip('0').rstrip('.') for x in a)
    for t in (x.strip() for x in tags.split(';')):
        head,_,rows=(x.strip() for x in t.partition('='));k,*v=head.split()
        if k=='border':
            fixed='fixed ' if v[:1]==['fixed'] else '';rows=t[t.index('@'):]
            r=min(float(p.split()[0][1:].split('~')[0])-borders.strip(p.split(' ',1)[1])['T'] for p in rows.split(' / '));out.append(f'border {fixed}{n(r/50-.006)} = {rows}')
        elif k in('moons','rails','line'):
            v=[float(x) for x in v];T=borders.strip(rows)['T'];h=T/50;L=[]
            if k=='moons':
                m,d,r,a0=int(v[0]),v[1],v[2],v[3] if len(v)>3 else 0;r=(min(r,d*math.sin(math.pi/m)-.8) if d<=50 else r)-T/2;L=[('arc',d/w*math.sin(math.radians(a0+360*i/m)),-d/50*math.cos(math.radians(a0+360*i/m)),r/50,h) for i in range(m)]
            elif k=='rails':
                x,a,b=v[0]/w,v[1]/50,v[2]/50
                for a,b in ((a,b),(-b,-a)) if b<0 else ((a,b),):L+=[('line',x,a,x,b,h*50/w),('line',-x,b,-x,a,h*50/w)]
            else:x0,y0,x1,y1=v;L=[('line',x0/w,y0/50,x1/w,y1/50,h if abs(x1-x0)>abs(y1-y0) else h*50/w)]
            out+=[f'route {q[0]} {n(*q[1:])} = {rows}' for q in L]
        else:out.append(t)
    return '; '.join(out)
def along(rows,P,closed):
    """A border laid along the points P, its first row on their left; P is its middle line."""
    u=borders.strip(rows);T=u['T'];P=np.asarray(P,float);P=np.vstack([P,P[:1]]) if closed else P;d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))];L=d[-1];s=np.linspace(0,L,max(24,int(L/.35)));Q=np.stack([np.interp(s,d,P[:,0]),np.interp(s,d,P[:,1])],1)
    V=np.gradient(Q,axis=0)
    if closed:V[0]=V[-1]=Q[1]-Q[-2]
    V/=np.hypot(*V.T)[:,None]+1e-9;N=np.stack([V[:,1],-V[:,0]],1);n=max(1,round(L/(u['P']*T)));tip=not closed and 'tip' in u and n>3;st=L/(n+.6*tip)
    def lay(c,off):
        c=np.array(c);a=c[:,0]/u['P']*st+off;a=a%L if closed else np.clip(a,0,L);e=((.5-c[:,1])*T)[:,None];g=lambda A:np.stack([np.interp(a,s,A[:,0]),np.interp(a,s,A[:,1])],1);return g(Q)+g(N)*e
    if u['plain']:
        out=[]
        for q in shield_parts.polys(u['g']):
            m=(q.bounds[1]+q.bounds[3])/2;E=Q+N*(.5-m)*T;l=Polygon(E).exterior if closed else LineString(E);out.append(l.buffer((q.bounds[3]-q.bounds[1])*T/2,cap_style=2))
        return unary_union(out)
    out=[]
    for i in range(n+tip):
        for q in shield_parts.polys(u['g' if not tip or 0<i<n else 'tip' if i else 'foot'].segmentize(.12)):
            f=Polygon(lay(q.exterior.coords,i*st),[lay(h.coords,i*st) for h in q.interiors]).buffer(0)
            if f.area<1.6*u['P']*T*T:out.append(f.buffer(.03))
    return unary_union(out)
def crossing(E,foot,T,wide):
    """The feet of a wreath's two branches: each stem goes on over the other one and ends outside it."""
    a=np.degrees(np.arctan2(E[:,0],-E[:,1]))%360;at=lambda t:E[int(np.argmin(abs(a-t)))];out=[]
    for side in(1,-1):
        P=[]
        for t in np.linspace(-1.15,1,24):q=at(180+side*t*foot);out_=max(0,(1-t)/2)**1.6*.34*T;P.append(q*(1+out_/np.hypot(*q)))
        out.append(LineString(P).buffer(max(wide,.7)/2))
    return unary_union(out)
def edge(o,at,w):
    """The shield's edge at the height at (its outline o drawn in evenly), clockwise from the top."""
    a=np.linspace(0,2*math.pi,721)[:-1]
    if o.symmetric_difference(affinity.scale(Point(0,0).buffer(1,64),w-.6,49.4)).area<.075*o.area:return np.stack([(w-50+at)*np.sin(a),-at*np.cos(a)],1)      # an oval
    c=o.buffer(-(50-at)-6).buffer(6,32).exterior;P=np.array([c.interpolate(t,True).coords[0] for t in np.linspace(0,1,721)[:-1]]);t=np.arctan2(P[:,0],-P[:,1])
    if Polygon(P).exterior.is_ccw is False:P=P[::-1]                                                                      # y points down: this turn is clockwise for the eye
    return np.roll(P,-int(np.argmin(abs(np.arctan2(P[:,0],-P[:,1])))),0)
def laid(tags,o,w):
    inner=o;out=[];parts=[t.split() for t in tags.split(';')];b=next((t for t in parts if t and t[0]=='border'),None)
    if b:
        q=' '.join(b[b.index('=')+1:]).split(' / ')
        for p in q:
            at,rows=p.split(' ',1);at,*branch=(float(x) for x in at[1:].split('~'));T=borders.strip(rows)['T'];E=edge(o,at-T/2,w)
            if not branch:out.append(along(rows,E,True));continue
            a=np.degrees(np.arctan2(E[:,0],-E[:,1]));top,foot=branch
            for side in(1,-1):L=E[(side*a>top)&(side*a<180-foot)];out.append(along(rows,L[::-side],False))
            if borders.strip(rows)['stem'] and foot<15:out.append(crossing(E,foot,T,borders.strip(rows)['stem']*T))
        inner=Polygon(edge(o,float(b[b.index('=')-1])*50,w))
    keep=[]
    for t in parts:
        if t and t[0]=='ring':
            for P,T,rows in rings(t):keep.append(along(rows,P,True))
            continue
        if not t or t[0] not in('route','bands','vbands','band'):continue
        if t[0]=='route':pts,_=shield_parts.route_of(t[1:t.index('=')]);keep.append(along(' '.join(t[t.index('=')+1:]),[(x*w,y*50) for x,y in pts],False));continue
        i=next(i for i,x in enumerate(t) if x[0]=='@')
        for p in ' '.join(t[i:]).split(' / '):
            at,rows=p.split(' ',1);T=borders.strip(rows)['T'];m=float(at.strip('@!'))+T/2;up=t[0]=='vbands'
            for k in (1,) if at.endswith('!') else (1,-1):
                L=[(k*m,y) for y in np.linspace(70,-70,99)[::-1 if k>0 else 1]] if up else [(x,k*m) for x in np.linspace(-90,90,99)[::k]]
                keep.append(along(rows,L,False))
    return unary_union(out),unary_union(keep).intersection(inner) if keep else Polygon(),inner
def rings(t):
    """(middle line, thickness, rows) of each border of a ring tag."""
    out=[]
    for p in ' '.join(t[1:]).split(' / '):at,rows=p.split(' ',1);T=borders.strip(rows)['T'];out.append((shield_parts.ring_of(at[1:].split(','),T),T,rows))
    return out
def strips(tags,w):
    """Where bands and routes lie: a symbol's ink there gives way to them."""
    out=[]
    for t in (t.split() for t in tags.split(';')):
        if t and t[0]=='route':pts,wide=shield_parts.route_of(t[1:t.index('=')]);out.append(affinity.scale(LineString(pts).buffer(wide/2,cap_style=2),w,50,origin=(0,0)))
        elif t and t[0]=='ring':
            for P,T,_ in rings(t):out.append(LineString([*P,P[0]]).buffer(T/2))
        elif t and t[0] in('bands','vbands','band'):
            i=next(i for i,x in enumerate(t) if x[0]=='@')
            for p in ' '.join(t[i:]).split(' / '):
                at,rows=p.split(' ',1);T=borders.strip(rows)['T'];y=float(at.strip('@!'))
                for a,b in ((y,y+T),) if at.endswith('!') else ((y,y+T),(-y-T,-y)):out.append(box(a,-60,b,60) if t[0]=='vbands' else box(-90,a,90,b))
    return unary_union(out)
