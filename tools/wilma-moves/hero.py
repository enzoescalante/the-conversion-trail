# The start page's painting gets three loose parts: her tail, an eyelid, and what lies behind the tail.
import os, numpy as np, cv2, sys; from PIL import Image
R=os.environ.get('TRAIL_IMG','public/img/')
def make(src,S,out,q):
    a=np.asarray(Image.open(src).convert('RGB')); k=S; x0,y0,x1,y1=[int(v*k) for v in (1150,585,1344,715)]
    c=a[y0:y1,x0:x1].copy(); H,W=c.shape[:2]
    # the tail: dark and hardly any color, grown from a hand-placed outline
    P=np.array([(1190,640),(1205,628),(1222,634),(1250,641),(1290,643),(1318,650),(1324,657),(1300,668),(1262,678),(1225,681),(1196,676),(1186,660)],float)*k-[x0,y0]
    m=np.full((H,W),cv2.GC_BGD,np.uint8); o=cv2.fillPoly(np.zeros((H,W),np.uint8),[P.astype(np.int32)],1); m[cv2.dilate(o,np.ones((int(9*k),)*2))>0]=cv2.GC_PR_BGD; m[o>0]=cv2.GC_PR_FGD; m[cv2.erode(o,np.ones((int(11*k),)*2))>0]=cv2.GC_FGD
    cv2.grabCut(c[...,::-1].copy(),m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); t=((m==1)|(m==3)).astype(np.uint8); n,l,st,_=cv2.connectedComponentsWithStats(t); t=(l==1+np.argmax(st[1:,4])).astype(np.uint8)
    al=cv2.GaussianBlur(cv2.morphologyEx(t,cv2.MORPH_CLOSE,np.ones((5,5)))*255,(0,0),.8*k)
    # behind it: the same path a little lower down, joined in at the edges
    hole=cv2.dilate(t,np.ones((int(7*k),)*2)); xx=np.arange(W); sh=int(62*k); b=a[y0+sh:y1+sh,x0:x1]; 
    if b.shape[0]<H: b=np.vstack([b,b[::-1][:H-b.shape[0]]])
    f=b
    # what the patch covers: only where the tail was
    pa=cv2.GaussianBlur(cv2.dilate(hole,np.ones((int(5*k),)*2))*255,(0,0),1.2*k); pa=pa.astype(np.float32)*np.clip((xx-(1222*k-x0))/(8*k),0,1)[None]; pa=pa.astype(np.uint8)
    # the eyelid: her brow's fur drawn over the eye, with a dark lash line
    ex,ey=985.5*k,216.5*k; r=int(20*k); e=a[int(ey)-r:int(ey)+r,int(ex)-r:int(ex)+r].copy(); em=np.zeros(e.shape[:2],np.uint8); cv2.ellipse(em,(r,r),(int(13.5*k),int(11.5*k)),0,0,360,255,-1); lid=cv2.inpaint(e[...,::-1].copy(),em,4,cv2.INPAINT_TELEA)[...,::-1].copy()
    g=np.random.default_rng(3).normal(0,5,lid.shape[:2]); g=cv2.GaussianBlur(g,(0,0),.7*k); lid=np.clip(lid+g[...,None]*(em[...,None]>0),0,255).astype(np.uint8)
    Z=6; big=np.zeros((2*r*Z,2*r*Z),np.uint8); pts=np.array([((r+d*k)*Z,(r+(5.6-0.030*d*d-0.03*d)*k)*Z) for d in np.linspace(-11,11,40)],np.int32); cv2.polylines(big,[pts],False,255,int(1.9*k*Z),cv2.LINE_AA); ln=cv2.resize(big,(2*r,2*r),interpolation=cv2.INTER_AREA)[...,None]/255*.85
    up=cv2.GaussianBlur(np.roll(ln[...,0],-int(1.6*k),0),(0,0),.8*k)[...,None]*.16; lid=np.clip(lid*(1-ln)+np.array([16,16,19])*ln+255*up*(1-ln)*.35,0,255).astype(np.uint8)
    ea=cv2.GaussianBlur(cv2.erode(em,np.ones((3,3))),(0,0),1.1*k)
    sh=np.zeros((H*2+4,W+2*r+4,4),np.uint8); sh[:H,:W]=np.dstack([c,al]); sh[H+4:,:W]=np.dstack([f,pa]); sh[:2*r,W+4:W+4+2*r]=np.dstack([lid,ea])
    Image.fromarray(sh).save(out,quality=q,method=6); import os; print(out,sh.shape,os.path.getsize(out),(H,W,r)); return a,sh,(x0,y0,H,W,r,int(ex)-r,int(ey)-r)
make(R+'hero3.webp',1,R+'hero-life.webp',84); make(R+'2x/hero3.webp',2,R+'2x/hero-life.webp',78)
# the bees painted in mid-air make way for the ones that fly
h=np.asarray(Image.open(R+'lm-hives.webp').convert('RGBA')).copy(); n,l,st,_=cv2.connectedComponentsWithStats((h[...,3]>8).astype(np.uint8)); print([tuple(v) for v in st[1:]]); 
for i in range(1,n):
    if st[i,4]<1200: h[l==i]=0
Image.fromarray(h).save(R+'lm-hives.webp',quality=88,method=6)
