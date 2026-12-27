# From a render to a picture that sits with the painted art: brush-like smoothing that keeps edges, the painted
# landmarks' tone and warmth, a soft clean edge, cut to size.
import sys,os,numpy as np
from PIL import Image
from scipy.ndimage import uniform_filter,gaussian_filter
def kuwahara(a,r):
    """classic four-window filter: flat strokes inside, crisp edges"""
    k=r+1; lum=a@np.array([.3,.59,.11]); best=None
    out=np.zeros_like(a); bv=np.full(lum.shape,1e9)
    for dy in(-1,1):
        for dx in(-1,1):
            o=(int(dy*r/2+ (0)),int(dx*r/2))
            m=uniform_filter(lum,k,origin=o); v=uniform_filter(lum*lum,k,origin=o)-m*m; w=v<bv; bv=np.where(w,v,bv)
            c=np.stack([uniform_filter(a[...,i],k,origin=o) for i in range(3)],-1); out[w]=c[w]
    return out
IMG=os.environ.get('TRAIL_ART','before/public/img/')
def add_plants(o,plants):
    """the trail's own painted flowers and grass at the foot: (picture, x centre, height, base, flip), all as shares of the height"""
    if not plants: return o
    H=o.height; items=[]
    for k,x,h,b,f in plants:
        a=Image.open(IMG+k+'.webp').convert('RGBA'); hh=round(h*H); a=a.resize((round(a.width*hh/a.height),hh),Image.LANCZOS)
        if f: a=a.transpose(Image.FLIP_LEFT_RIGHT)
        items.append((a,round(o.width/2+x*H-a.width/2),round(H-hh+b*H)))
    x0=min([0]+[i[1] for i in items]); x1=max([o.width]+[i[1]+i[0].width for i in items]); y1=max([H]+[i[2]+i[0].height for i in items])
    c=Image.new('RGBA',(x1-x0,y1)); c.alpha_composite(o,(-x0,0))
    for a,x,y in items: c.alpha_composite(a,(x-x0,y))
    return c
def fill_cart(o,items):
    """flowers standing in the cart: painted plants placed over it, then the front board and rail laid back on top"""
    H=o.height; A=np.asarray(o)[...,3]; cx=o.width/2; pad=int(H*.55); c=Image.new('RGBA',(o.width,H+pad)); c.alpha_composite(o,(0,pad))
    # the top of the front rail, in the middle of the board
    for k,x,h,b in items:
        a=Image.open(IMG+k+'.webp').convert('RGBA'); hh=round(h*H); a=a.resize((round(a.width*hh/a.height),hh),Image.LANCZOS); c.alpha_composite(a,(max(0,round(cx+x*H-a.width/2)),max(0,pad+round(b*H)-hh)))
    f=np.asarray(o).copy(); f[:int(H*.045)]=0; c.alpha_composite(Image.fromarray(f,'RGBA'),(0,pad)); return c.crop(c.getbbox())
def process(src,dst,height,strokes=4,mix=.6,sat=1.08,gain=1.0,q=90,warm=0.0,grain=.05,plants=(),inside=None):
    im=Image.open(src).convert('RGBA'); a=np.asarray(im).astype(np.float32)/255; al=a[...,3]; c=a[...,:3]
    # spread colour under the edge so filtering never pulls in black
    w=al[...,None]; blur=np.stack([gaussian_filter(c[...,i]*al,6) for i in range(3)],-1)/(gaussian_filter(al,6)[...,None]+1e-4); c=c*w+blur*(1-w)
    k=kuwahara(c,strokes); k=kuwahara(k,max(2,strokes//2)); c=c*(1-mix)+k*mix
    c=np.clip(c+(c-gaussian_filter(c,(1.6,1.6,0)))*.7,0,1)            # crisp again
    rng=np.random.default_rng(5); h,wd=al.shape            # the grain of the brush and canvas
    n=gaussian_filter(rng.standard_normal((h,wd)),(1.7,.8))-gaussian_filter(rng.standard_normal((h,wd)),(.8,1.7)); n/=n.std(); n2=gaussian_filter(rng.standard_normal((h,wd)),5); n2/=n2.std()
    c=np.clip(c*(1+grain*n[...,None]+.02*n2[...,None]),0,1)
    g=(c@np.array([.3,.59,.11]))[...,None]; c=np.clip(g+(c-g)*sat,0,1); c=c*gain; c=np.clip(c+np.array([.03,.01,-.03])*warm,0,1)
    al=np.clip((al-.06)/.9,0,1)
    o=Image.fromarray((np.dstack([c,al])*255+.5).astype(np.uint8),'RGBA'); bb=Image.fromarray(((al>.05)*255).astype(np.uint8)).getbbox(); o=o.crop(bb)
    if inside: o=fill_cart(o,inside)
    o=add_plants(o,plants)
    p=np.asarray(o).astype(np.float32); pm=p.copy(); pm[...,:3]*=p[...,3:]/255; W=round(o.width*height/o.height)
    ch=[Image.fromarray(pm[...,i]).resize((W,height),Image.LANCZOS) for i in range(4)]; r=np.stack([np.asarray(x) for x in ch],-1); A=np.clip(r[...,3:],0,255); r[...,:3]=np.where(A>1,r[...,:3]/np.maximum(A,1)*255,0); r[...,3:]=A
    Image.fromarray(np.clip(r+.5,0,255).astype(np.uint8),'RGBA').save(dst,quality=q,method=6,alpha_quality=95); print(dst,W,height)
if __name__=='__main__': process(sys.argv[1],sys.argv[2],int(sys.argv[3]))
