"""Every EB2 shield from its line in drawings.txt -> symbols/eb2_shields.json: python3 9_draw.py <number> <number> ... ('all' = every one, 6 minutes; only the shields named change).
Run tags.py and 8_review.py first (traced.json: the old traces that written marks settle on).
A line: number, marks | how it is taken apart.
1. The marks (marks.py) draw only the symbols and fields. fit.py lets written marks settle on the mod's paint, a ! in front keeps them where they are written; im(...) takes a figure from the paint
   by its colours (paint.py).
2. The words after | (lay.py and symbols/shield_tags.txt) lay its borders, wreaths, half circles, lines and bands, and say which of the symbols are main or secondary; symbols that would touch a border get smaller (clear).
3. In front of the marks: ^90 = the picture lies on its side or stands on its head: turned that much with the clock to stand upright (marks as in the picture, borders as they then lie);
   *9,11,2 = the design stops round the boss (an oval 9 wide, 11 high to each side): it is finished behind it, its limbs meeting in the middle, with a ball of 2 there (hu in marks.py);
   ~r = a part of the field is dark (r l u d halves, q quarters: fd in marks.py), the symbols on it left open."""
import json,os,sys
from multiprocessing import Pool
from shapely import affinity
from shapely.geometry import Polygon
import lay,marks
from fit import HERE,X,job,read
from homes import about
from paint import outline
from tags import shield_parts
def drawn(line):
    """A shield's number, tags, ink, the ink of its symbols and fields alone, and half its width."""
    no,t=line;t,tags=(x.strip() for x in t.split('|'));turn,field,o=0,None,outline(no)
    if t[0]=='^':turn,t=t[1:].split(' ',1);turn=float(turn);o=affinity.rotate(o,turn,origin=(0,0))
    if t[0]=='~':field,t=t[1:].split(' ',1)
    hidden=None
    if t[0]=='*':hidden,t=t[1:].split(' ',1)
    half=max(-o.bounds[0],o.bounds[2])+.6;tags=lay.expand(tags,half);edge,lines,inner=lay.laid(tags,o,half);marks.SHIELD[0]=no
    if t.lstrip('!')=='-':g=Polygon()
    elif no in X and t[0]!='!' and 'im(' not in t:g=job((no,t))[2]
    else:g=marks.geom(eval(t.lstrip('!'),vars(marks)),o)
    if hidden:g=marks.geom(marks.hu([('geo',g)],*map(float,hidden.split(','))))
    if turn:g=affinity.rotate(g,turn,origin=(0,0))
    if field:g=g.symmetric_difference(marks.geom(marks.fd(field),o))
    g=g.intersection(inner)
    if not field and 'F(' not in t and 'fd(' not in t and edge.area:g=clear(g,inner)
    g=g.difference(lay.strips(tags,half));return no,tags,g.union(lines).union(edge),g,half
ROOM=1.2
def clear(g,inner):
    """The symbols a little smaller, all together, where they would touch the border: there is always room between a border and what it holds."""
    free=inner.buffer(-ROOM)
    for k in (1,.98,.96,.94,.92,.9,.88,.86,.84,.82,.8):
        q=affinity.scale(g,k,k,origin=(0,0))
        if q.difference(free).area<.15:return q
    return q
def rings(g):
    """The outlines in hundredths, crumbs left out."""
    R=[q for p in shield_parts.polys(g.buffer(0)) if p.area>.12 for q in (p.exterior,*[h for h in p.interiors if Polygon(h).area>.05])]
    return [q for q in ([[round(a*100),round(b*100)] for a,b in r.simplify(.02).coords[:-1]] for r in R) if len(q)>2]
if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    FILE=os.path.join(HERE,'..','symbols','eb2_shields.json');shields={s['no']:s for s in json.load(open(FILE,encoding='utf-8'))};names={s['name'] for s in shields.values()}
    lines=[l for l in read(os.path.join(HERE,'drawings.txt')) if sys.argv[1]=='all' or str(l[0]) in sys.argv[1:]]
    def new_name(unit):k=next(k for k in range(1,999) if f'{unit} {k}' not in names);names.add(f'{unit} {k}');return f'{unit} {k}'
    with Pool() as p:
        for no,tags,g,free,half in p.imap(drawn,lines):
            a=about(no);name=shields[no]['name'] if no in shields else new_name(a['units'][0])      # a name never changes: his saved file finds a symbol by it
            shields[no]={**a,'name':name,'tags':tags,'rings':rings(g),'free':rings(free),'half':round(half,2)}
    json.dump(list(shields.values()),open(FILE,'w'),ensure_ascii=False,separators=(',',':'));print(len(lines),'drawn')
