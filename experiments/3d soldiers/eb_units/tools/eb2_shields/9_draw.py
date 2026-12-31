"""Every EB2 shield drawn by hand: drawings.txt has one line per shield, its number and the marks (marks.py) it is made of. fit.py lets the marks settle on the
mod's paint, grab.py draws the animals and people; the generated border is laid round -> symbols/eb2_shields.json. Run 8_review.py first (traced.json), then: python3 9_draw.py
A line that starts with ! keeps its marks exactly where they are written."""
import json,os,sys,importlib
from multiprocessing import Pool
from shapely import affinity
from shapely.geometry import Point,Polygon,box
from shapely.ops import unary_union
from fit import HERE,X,job,read
from tags import shield_parts
review=importlib.import_module('8_review')
def ellipse(w,r):return affinity.scale(Point(0,0).buffer(1,96),w*r,50*r)
def same(g,b,x,y,k=1,a=0):
    """A figure of another shield (the part in box b) set at x,y."""
    g=g.intersection(box(*b));q=g.bounds;m=((q[0]+q[2])/2,(q[1]+q[3])/2);return affinity.translate(affinity.rotate(affinity.scale(g,k,k,origin=m),a),x-m[0],y-m[1])
if __name__=='__main__':
    with Pool() as p:R=p.map(job,read(os.path.join(HERE,'drawings.txt')),2)
    S={r[0]:r[2] for r in R if r[1]>=0};bad=[r[0] for r in R if r[1]<0];print(len(S),'drawn, not drawn:',bad)
    S[903]=S[903].difference(box(-26,-32,.5,-7)).union(same(S[900],(-25,-32,-1,-8),-11.5,-18));S[1514]=same(S[1466],(-40,-45,40,0),-3.5,-28,.6,-6)
    out=[]
    for x in X.values():
        w=x['w']/2;r=x['ringed'];g=S.get(x['id'])
        if g is not None and not g.is_empty:
            if r or not x['long']:g=g.intersection(ellipse(w,r[0] if r else .985))
            if r:g=g.union(review.ring_of(r[2],r[1]/50,w))
            elif x['rim']:g=g.union(review.borders_ring(.965,1.4,w))
            P=[p for p in shield_parts.polys(g.buffer(0)) if p.area>.12]
            rings=[[[round(a*100),round(b*100)] for a,b in q.simplify(.035).coords[:-1]] for p in P for q in (p.exterior,*[h for h in p.interiors if Polygon(h).area>.05])];x['rings']=[q for q in rings if len(q)>2]
        out.append({k:x[k] for k in ('name','homes','units','tags','rings')})
    json.dump(out,open(os.path.join(HERE,'..','symbols','eb2_shields.json'),'w'),ensure_ascii=False,separators=(',',':'))
