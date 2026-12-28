# Five more trees, made from the trail's own art: the shape is bent, the crown recoloured, and the spruce is lifted out of the evening backdrop.
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sr import load,up4
from PIL import Image
from scipy.ndimage import gaussian_filter,map_coordinates,binary_fill_holes,label
R=os.environ['TRAIL_ART']; O=os.environ.get('OUT','out')
def rd(k): return np.asarray(Image.open(O+'/'+k+'@2.png').convert('RGBA')).astype(np.float32)/255
def pm(a): b=a.copy(); b[...,:3]*=a[...,3:]; return b
def un(b): a=b.copy(); a[...,:3]=np.where(b[...,3:]>1e-3,b[...,:3]/np.maximum(b[...,3:],1e-3),0); return np.clip(a,0,1)
def bend(a,sx,sy,amp,seed,trunk):
    """stretch, then push the crown about with a slow wobble; the trunk below 'trunk' stays put"""
    h,w=a.shape[:2]; H,W=round(h*sy),round(w*sx); r=np.random.default_rng(seed); pad=round(amp*1.5)
    y,x=np.mgrid[0:H,0:W+2*pad].astype(np.float32); v=y/H; k=np.clip((trunk-v)/.25,0,1)
    dx=gaussian_filter(r.standard_normal(y.shape),W*.13); dy=gaussian_filter(r.standard_normal(y.shape),W*.13); dx*=amp/np.abs(dx).max(); dy*=amp/np.abs(dy).max()
    b=pm(a); o=np.stack([map_coordinates(b[...,i],[(y+dy*k)/sy,(x-pad+dx*k)/sx],order=1,cval=0) for i in range(4)],-1); return un(o)
def tone(a,cols,trunk,mix=1,gam=1,green=True):
    """crown colours from its own light and dark: cols are (level, colour) steps. Bark (low colour, below the crown) is left alone"""
    c=a[...,:3]; L=c@np.array([.3,.59,.11]); mx=c.max(-1); mn=c.min(-1); sat=(mx-mn)/(mx+1e-3)
    bark=((c[...,0]-c[...,1])>.02)&((c[...,0]-c[...,1])<.26)&(sat<.72)&(L<.62)&(np.abs(c[...,1]-c[...,2]-.12)<.12)
    m=1-gaussian_filter(bark.astype(np.float32),1.5); yy=(np.mgrid[0:a.shape[0],0:a.shape[1]][0])/a.shape[0]; m=np.clip(m,0,1)*np.clip((trunk-yy)/.04,0,1)*mix
    if green: m=np.maximum(m,gaussian_filter(((c[...,1]>c[...,0]*.93)&(a[...,3]>.2)).astype(np.float32),1.2).clip(0,.5)*2*np.clip((trunk+.06-yy)/.04,0,1))   # no green leaf left in a crown that has turned
    lv=[k for k,_ in cols]; t=np.stack([np.interp(np.clip(L,0,1)**gam,lv,[int(h[1+2*i:3+2*i],16)/255 for _,h in cols]) for i in range(3)],-1)
    o=a.copy(); o[...,:3]=c*(1-m[...,None])+t*m[...,None]; return o
def save(a,k):
    im=Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8),'RGBA'); im=im.crop(Image.fromarray(((a[...,3]>.04)*255).astype(np.uint8)).getbbox()); im.save(O+'/'+k+'@2.png'); print(k,im.size)
if __name__=='__main__':
    # a copper oak, lower and wider, turned the other way
    a=rd('tree2')[:,::-1]; a=bend(a,1.0,1.0,34,3,.70); save(tone(a,[(0,'#3a1c10'),(.22,'#7a3417'),(.42,'#b5561f'),(.62,'#de8a34'),(.8,'#f3bd5e'),(1,'#ffe39a')],.80),'tree5')
    # a golden birch
    a=rd('tree4'); a=bend(a,1.16,.98,20,8,.74); save(tone(a,[(0,'#6b4310'),(.25,'#b87516'),(.45,'#e39c1f'),(.65,'#f7c23d'),(.82,'#ffe07a'),(1,'#fff3c4')],.74,.92),'tree6')
    # a burgundy maple
    a=rd('tree0')[:,::-1]; a=bend(a,1.1,.94,30,12,.70); save(tone(a,[(0,'#2c0f16'),(.25,'#64202a'),(.45,'#983437'),(.65,'#c95a49'),(.82,'#e98c66'),(1,'#ffc79a')],.73),'tree7')
    # a broad green maple
    a=rd('tree3'); a=bend(a,1.24,.96,38,21,.74); save(tone(a,[(0,'#22340f'),(.25,'#456020'),(.45,'#73892a'),(.65,'#a5b43c'),(.82,'#d3d565'),(1,'#f0eda6')],.77,green=False),'tree8')
