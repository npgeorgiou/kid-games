"""What the cut, the page and the tests share: eyes, nose, mouth, chin and ears of the originals, their lower edges, lines as pairs of points."""
from common import *
from recognise import by_hand
NOSE_BASE,LIPS=spot(0,.213,1.558)[2],1.520                                       # his mouth: a third of the way from the nose down to the chin
EAR=dict(y=(.034,.092),z=(EYE-.088,EYE-.004))                                    # where his ears belong: from under the eyes' height to the foot of the nose, behind the middle of the cheek
MARKS={int(k):v for k,v in json.load(open('marks.json')).items()}                # eyes, nose, mouth, chin and ears of every original, read off its paint
RIMS={int(k):np.array(v) for k,v in json.load(open('rims.json')).items()}        # the lower edge of every original seen from the side: (forwards, height), front to back
def joined(L):
    P=[];F=[];o=0
    for p,f in L:P.append(p);F.append(np.asarray(f)+o);o+=len(p)
    return np.vstack(P),np.vstack(F)
def segments(*L):
    """lines as pairs of points"""
    return np.vstack([np.stack([l[:-1],l[1:]],1).reshape(-1,3) for l in L if len(l)>1])
def face_lines(P,F,z,eye,ear):
    """eyes, nose, mouth, chin and ears as marks on a head, with the lines between them. z: heights; eye: how far the eyes are from the middle; ear: (forwards, height) of its middle"""
    def on(x,h):
        r=hit(P,F,np.array([[1e-4+x,CY,h+1e-5]]),np.array([[0,1.,0]]))[0];return np.array([x,CY+np.nan_to_num(r,nan=.15)+.004,h])
    side=lambda s,y,h:np.array([s*(np.nan_to_num(hit(P,F,np.array([[1e-4,y,h+1e-5]]),np.array([[1.,0,0]]))[0],nan=.125)+.005),y,h]);cross=lambda c,u,v,r:[np.array([c-r*u,c+r*u]),np.array([c-r*v,c+r*v])];X,Y,Z=np.eye(3);nose,mouth,chin=[on(0,z[k]) for k in('nose','mouth','chin')];L=[[nose,mouth],[mouth,chin],[on(-.03,z['mouth']),mouth],[mouth,on(.03,z['mouth'])]]+cross(nose,X,Z,.008)+cross(chin,X,Z,.008)
    for s in(-1,1):
        e=on(s*eye,z['eyes']);a=side(s,*ear);t=np.linspace(0,2*np.pi,13);L+=cross(e,X,Z,.012)+[[e,nose],[e,side(s,(e[1]+a[1])/2,(e[2]+a[2])/2),a],[side(s,ear[0]+.022*np.sin(q),ear[1]+.038*np.cos(q)) for q in t]]
    return segments([on(-eye,z['eyes']),nose],*[np.array(l) for l in L])
