# Every sitting and standing picture of Wilma laid on one canvas the way the trail draws them, front paws in one place.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rife import *
P=os.environ.get('TRAIL_ART','before/public/img/')
P9=os.environ.get('TRAIL_IMG','public/img/')         # the still pictures at one size, from size.py
CW,CH,OX,GR=960,576,560,544          # canvas; x of the front paws (sit.paw), y of the ground line
SIT=dict(sit=409.5,tilt=407,bark=352,happy=349)      # where the near front paw stands in each sitting picture
MID=409.5-481/2                       # from the middle of the sitting picture to that paw
def place(im,ax,ay,s=1.0):
    """im so that its point (ax,ay) lands on (OX,GR), scaled by s"""
    M=np.array([[s,0,OX-ax*s],[0,s,GR-ay*s]],np.float32); return np.clip(cv2.warpAffine(im,M,(CW,CH),flags=cv2.INTER_CUBIC if s!=1 else cv2.INTER_LINEAR),0,1)
def pic(k):
    im=load(P9+f'wilma9-{k}.webp'); h,w=im.shape[:2]
    return place(im,SIT[k] if k in SIT else w/2+MID,h)            # the others are drawn centered on her spot, like the trail does
def at(k,pts):
    """joints that were placed by hand on the pictures at their first size, carried to the new size"""
    from size import grow
    a=load(P+f'wilma6-{k}.webp').shape; b=load(P9+f'wilma9-{k}.webp').shape; one=not isinstance(pts,dict); q={i:p for i,p in enumerate(pts)} if one else pts; o={}
    y0=grow(k,0,a[0])[1]
    for n,(X,Y) in q.items(): x,y=grow(k,X-560+163.5+a[1]/2,Y-544+a[0]); o[n]=(float(x)+560-MID-b[1]/2,float(y-y0)+544)
    return list(o.values()) if one else o
SD=1/1.052                                         # the ten sitting-down pictures were 5 percent larger than the trot
UP=(-4,-14)                                        # and she held her head lower than in the pictures on either side
COLLAR=[(563,257),(567,257),(570,257),(569,257),(566,257),(559,257),(548,257),(533,258),(518,260),(506,262)]   # the middle of her collar in each
def lift(f,c):
    from size import neck
    x,y=np.meshgrid(np.arange(CW,dtype=np.float32),np.arange(CH,dtype=np.float32)); u,v=x.copy(),y.copy()
    for _ in range(25): p,q=neck(u,v,c,UP); u+=x-p; v+=y-q
    return np.clip(cv2.remap(f,u.astype(np.float32),v.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0),0,1)
def atsd(pts):
    from size import neck
    return {n:tuple(float(v) for v in neck(np.float32(560+(x-560)*SD),np.float32(540+(y-544)*SD),COLLAR[1],UP)) for n,(x,y) in pts.items()}
def sd():
    w=load(P+'wilma7-sitdown.webp'); S=[place(w[:,698*i:698*i+698],251.4*2,239.5*2+4/SD,SD) for i in range(10)]
    return [lift(f,c) for f,c in zip(S,COLLAR)]
def onbg(p,bg=(.47,.59,.31)): return (np.clip(p[...,:3]+(1-p[...,3:])*np.array(bg,np.float32),0,1)*255).astype(np.uint8)
_w=[load(P+'wilma7-walk.webp')[:,688*i:688*i+688] for i in range(14)]
# the walk is drawn 20 to the left of the middle of its cell
def wk(i): return place(_w[i],344-40+MID,462)
