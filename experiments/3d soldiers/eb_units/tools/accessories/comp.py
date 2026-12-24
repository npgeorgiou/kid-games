"""Splits a mesh into its loose parts."""
import sys,os,collections;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cas import load
D=os.environ['ACC_MODELS']+'/'
def comps(o):
    key={};par=list(range(len(o.p)))
    def find(a):
        while par[a]!=a: par[a]=par[par[a]];a=par[a]
        return a
    for i,p in enumerate(o.p):
        k=tuple(round(x,4) for x in p)
        if k in key: par[find(i)]=find(key[k])
        else: key[k]=i
    for a,b,c in o.f: par[find(a)]=find(b);par[find(b)]=find(c)
    g=collections.defaultdict(list)
    for t in o.f: g[find(t[0])].append(t)
    return list(g.values())
