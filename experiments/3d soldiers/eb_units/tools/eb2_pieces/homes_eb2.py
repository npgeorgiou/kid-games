"""EB2 pieces -> their homes. Reuses native() of tools/eb2_shields/homes.py, the rule that already decides whose EB2 shield is whose."""
from common import *
import sys,json,pickle,collections,re,hashlib
import numpy as np
import homes as H
N=dict(f_rome='Rome',f_carthage='Carthage',f_makedonia='Makedonia',f_epeiros='Epeiros',f_kh='Koinon Hellenon',f_seleukid='Arche Seleukeia',f_ptolemaioi='Ptolemaioi',f_baktria='Baktria',f_hayasdan='Hayasdan',f_pontos='Pontos',f_parthia='Pahlava',f_aedui='Aedui',f_arverni='Arverni',f_casse='Pritanoi',f_lusotannan='Lusotannan',f_sweboz='Swêboz',f_getai='Getai',f_numidia='Numidia',f_pergamon='Pergamon',f_lugia='Lugia',f_bosporan='Bosporos',f_arevaci='Arevaci',f_boii='Boii',f_belgai='Belgai')
FAC={'Makedonia':'hellenic','Epeiros':'hellenic','Koinon Hellenon':'hellenic','Arche Seleukeia':'hellenic','Ptolemaioi':'hellenic','Pergamon':'hellenic','Arverni':'celtic','Pritanoi':'celtic','Boii':'celtic','Belgai':'celtic','Getai':'thracian','Pontos':'eastern','Hayasdan':'eastern','Pahlava':'eastern','Swêboz':'germanic','Lugia':'germanic','Lusotannan':'iberian','Arevaci':'iberian','Carthage':'carthaginian','Rome':'italic'}
OTH={'Aedui':'celtic','Baktria':'hellenic','Bosporos':'hellenic','Numidia':''}
CUL=['hellenic','celtic','thracian','eastern','germanic','iberian','carthaginian','italic']
US=json.load(open(W+'eb2_units.json'))
H.U.update({u['name']:u['type'] for u in US})
def unit_homes(u,mesh):
    c,fs=H.native(u['name'],mesh);own=[N[f] for f in sorted(set(u['era'])|set(u['rec'])) if f in N];out=[]
    for f in own:
        q=next(iter(fs)) if len(fs)==1 else f if f in fs else {'carthaginian':'Carthage'}.get(c,c)
        if q and q!='own' and q not in out:out.append(q)
    if not own and c:out.append({'carthaginian':'Carthage'}.get(c,c))
    return c,out
