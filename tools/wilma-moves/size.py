# One dog, one size. The poses were painted at slightly different sizes: next to the trotting Wilma her head was 9 percent smaller sitting,
# 4 percent smaller standing and 14 percent smaller leaping. This lays each painting at the trotting Wilma's size, measured on her head, collar and tag, and writes it as wilma9-*.webp.
import os,sys,numpy as np,cv2; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from PIL import Image
from rife import load
P=os.environ.get('TRAIL_ART','before/public/img/'); OUT=os.environ.get('TRAIL_IMG','public/img/')
# body: how much the whole picture grows. head: how much more the head grows than that, from the collar (x, y in the painting) up along the neck.
SIZE=dict(stand=(1.046,1,None,None),sit=(1.05,1.044,(312,157),(.35,-.94)),tilt=(1.055,1.045,(309,190),(.3,-.95)),bark=(1.06,1.042,(250,169),(.3,-.95)),happy=(1.065,1.022,(242,160),(.3,-.95)),
          sniff=(1.06,1,None,None),bow=(1.03,1,None,None),leap=(1.09,1.09,(408,142),(.6,-.8)))
def neck(x,y,c,d,n=(.5,-.87)):
    """how the neck carries the head: everything from the collar c on moves by d, and it fades out down the neck. The back and the tail stay"""
    s=lambda t:(lambda q:q*q*(3-2*q))(np.clip(t,0,1)); w=s(((x-c[0])*n[0]+(y-c[1])*n[1]+100)/100)*s((x-c[0]+135)/75); return x+d[0]*w,y+d[1]*w
def grow(k,x,y):
    """where a point of the painting goes"""
    s,h,c,n=SIZE[k]; x=np.asarray(x,np.float32); y=np.asarray(y,np.float32)
    if h!=1:
        v=np.clip(((x-c[0])*n[0]+(y-c[1])*n[1]+12)/52,0,1); f=1+(h-1)*v*v*(3-2*v); x,y=c[0]+(x-c[0])*f,c[1]+(y-c[1])*f
    if k=='stand': x,y=neck(x,y,(382,162),(10,20))   # painted with her head high: brought toward the way she carries it on the trot, so it does not bob when she stops
    return x*s,y*s
def sized(k):
    im=load(P+f'wilma6-{k}.webp'); h,w=im.shape[:2]; s=SIZE[k][0]
    # the grown head may reach over the edge: room above and in front, never below or behind, so the paws keep their place
    X,Y=grow(k,*np.meshgrid(np.arange(w),np.arange(h))); a=im[...,3]>.02; top=max(0,int(np.ceil(-Y[a].min()))); W,H=int(np.ceil(max(w*s,X[a].max()+2))),int(round(h*s))
    x,y=np.meshgrid(np.arange(W,dtype=np.float32),np.arange(-top,H,dtype=np.float32)); u,v=x/s,y/s
    for _ in range(25): p,q=grow(k,u,v); u+=(x-p)/s; v+=(y-q)/s
    return np.clip(cv2.remap(im,u,v,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0),0,1),top
if __name__=='__main__':
    for k in SIZE:
        f,top=sized(k); a=f[...,3:]; c=np.where(a>0,f[...,:3]/np.maximum(a,1e-3),0); im=Image.fromarray((np.clip(np.dstack([c,a]),0,1)*255+.5).astype(np.uint8)); fn=OUT+f'wilma9-{k}.webp'; im.save(fn,quality=84,method=6,alpha_quality=90); print(k,im.size,'top',top,os.path.getsize(fn)//1024,'KB')
