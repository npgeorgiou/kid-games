"""Small things the builder and the page share: lines as pairs of points and the marks of a face."""
from standing import *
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
