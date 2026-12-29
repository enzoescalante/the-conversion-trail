"""Wilma's red chest harness and the things she fetches.
Paints them in code (no picture tool). In every picture it follows the line of her back from the collar, lays the back panel, the chest strap, the girth strap and the
handle on it, and notes where the handle and her mouth are. Run it after make_moves.py and before pack.py (about three minutes):
    python harness.py        reads OUT/clips.pkl and TRAIL_IMG/wilma9-*.webp, writes OUT/worn/clips.pkl, OUT/worn/anch.json, TRAIL_IMG/wilma12-*.webp and TRAIL_IMG/fetch-*.webp
    OUT=$OUT/worn python pack.py 66 46
In index.html each row of MV is a row of moves.json followed by the same row of anch.json's clips, and GEAR is its kit. The wilma9 stills are in the history of this repository.
POSE says how the straps lie in each still picture; the pictures between two stills go from one to the other."""
import os,json,pickle
import cv2; cv2.setNumThreads(1)
import numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFilter
W0=os.environ.get('OUT','out')+'/'; I=os.environ.get('TRAIL_IMG','public/img/')
K=2          # how many times larger things are painted: 2 for the harness, 8 for the small things
rs=np.random.RandomState(5)
def noise(h,w,s,a):
    n=rs.randn(max(2,int(h/s)),max(2,int(w/s))); n=cv2.resize(n,(w,h),interpolation=cv2.INTER_CUBIC); return n*a
def paint(mask,base,light=(-.5,-.8),depth=.35,grain=(26,.05),fine=(5,.03),edge=6):
    """a filled shape with rounded light, brushy grain and a darker rim"""
    h,w=mask.shape; m=mask.astype(np.float32); d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); R=edge*K
    hgt=np.sqrt(np.clip(1-(1-np.clip(d/R,0,1))**2,0,1)); hgt=cv2.GaussianBlur(hgt,(0,0),K*.7); gx=cv2.Sobel(hgt,cv2.CV_32F,1,0)*R/8; gy=cv2.Sobel(hgt,cv2.CV_32F,0,1)*R/8
    s=-(gx*light[0]+gy*light[1]); s=np.clip(-s,-1.2,1.2)*-1; lit=1+depth*np.clip(s,-1,1); yy=np.linspace(.10,-.12,h)[:,None]
    c=np.array(base,np.float32)[None,None]*(lit+yy+noise(h,w,grain[0],grain[1])+noise(h,w,fine[0],fine[1]))[...,None]
    c*= (1-.35*np.clip(1-d/(1.1*K),0,1))[...,None]
    return np.dstack([np.clip(c,0,255),m*255])
def over(a,b):
    aa=b[...,3:]/255; o=aa+a[...,3:]/255*(1-aa); c=(b[...,:3]*aa+a[...,:3]*a[...,3:]/255*(1-aa))/np.maximum(o,1e-4); return np.dstack([c,o*255])
def shape(w,h,fn):
    im=Image.new('L',(w*K,h*K),0); fn(ImageDraw.Draw(im)); return np.asarray(im.filter(ImageFilter.GaussianBlur(K*.35))).astype(np.float32)/255
def pts(p): return [(x*K,y*K) for x,y in p]
def curve(p,n=24):
    out=[]; N=len(p)
    for i in range(N):
        a,b,c,d=[np.array(p[(i+q-1)%N],float) for q in range(4)]
        for t in np.linspace(0,1,n,endpoint=False): out.append(tuple(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3)))
    return pts(out)
CORD=(196,72,62)
def roll(W=104,H=34,ribbon=True):
    A=np.zeros((H*K,W*K,4),np.float32); m=shape(W,H,lambda d:d.rounded_rectangle([5*K,5*K,(W-5)*K,(H-5)*K],4*K,fill=255)); y=(np.arange(H*K)/K-H/2)/(H/2-5); prof=np.clip(1.06-.30*(y+.35)**2-.18*np.clip(y,0,1)**2,.55,1.1)
    c=np.array([240,219,178],np.float32)[None,None]*(prof[:,None]+noise(H*K,W*K,40,.018)+noise(H*K,W*K,5,.018))[...,None]; e=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); c*=(1-.38*np.clip(1-e/(1.3*K),0,1))[...,None]; A=np.dstack([c.clip(0,255),m*255])
    im=Image.fromarray(A.clip(0,255).astype(np.uint8)); d=ImageDraw.Draw(im); d.line(pts([(9,H*.70),(W-9,H*.70)]),fill=(176,146,100,190),width=int(1.2*K)); d.line(pts([(9,H*.74),(W-9,H*.74)]),fill=(255,244,214,150),width=int(.8*K))
    for x in (8,W-8): # the ends, with a turn of paper showing
        d.ellipse([(x-4.6)*K,5*K,(x+4.6)*K,(H-5)*K],fill=(214,184,132,255),outline=(142,108,64,255),width=int(1.1*K)); d.arc([(x-2.4)*K,10*K,(x+2.4)*K,(H-10)*K],20,320,fill=(142,108,64,255),width=int(1.1*K))
    A=np.asarray(im.filter(ImageFilter.GaussianBlur(K*.25))).astype(np.float32)
    if ribbon:
        r=shape(W,H,lambda d:d.rectangle([(W/2-6)*K,4.4*K,(W/2+6)*K,(H-4.4)*K],fill=255)); rb=np.array(CORD,np.float32)[None,None]*((prof*1.02)[:,None]+noise(H*K,W*K,6,.03))[...,None]; A=over(A,np.dstack([rb.clip(0,255),r*255]))
        A=over(A,paint(shape(W,H,lambda d:(d.ellipse([(W/2-13)*K,10*K,(W/2)*K,20*K],fill=255),d.ellipse([(W/2)*K,10*K,(W/2+13)*K,20*K],fill=255),d.ellipse([(W/2-3.6)*K,11.4*K,(W/2+3.6)*K,18.6*K],fill=255))),(214,84,72),edge=4,depth=.5))
    return A
def peg():
    W,H=14,34; A=paint(shape(W,H,lambda d:(d.polygon(pts([(3,2),(6.5,2),(7,16),(6.4,32),(2.6,32),(3.4,16)]),fill=255),d.polygon(pts([(7.5,2),(11,2),(10.6,16),(11.4,32),(7.6,32),(7,16)]),fill=255))),(206,162,104),edge=2.2,depth=.4)
    b=shape(W,H,lambda d:d.rounded_rectangle([2*K,12*K,12*K,16*K],1*K,fill=255)); return over(A,paint(b,(140,140,146),edge=1.4))
def post(W=40,H=250):
    m=shape(W,H,lambda d:d.polygon(pts([(5,16),(20,3),(35,16),(35.6,H-4),(20,H-1),(4.4,H-4)]),fill=255)); h,w=m.shape
    x=np.linspace(-1,1,w)[None]; g=cv2.resize(rs.randn(8,34),(w,h),interpolation=cv2.INTER_CUBIC)*.10+cv2.resize(rs.randn(20,90),(w,h),interpolation=cv2.INTER_CUBIC)*.05
    c=np.array([150,92,52],np.float32)[None,None]*(1.04-.34*np.clip(x+.05,0,1)**1.5-.10*np.clip(-x-.5,0,1)+g+np.linspace(.08,-.16,h)[:,None])[...,None]; d=cv2.distanceTransform((m>.5).astype(np.uint8),cv2.DIST_L2,5); c*=(1-.35*np.clip(1-d/(1.3*K),0,1))[...,None]
    A=np.dstack([c.clip(0,255),m*255]); cap=shape(W,H,lambda d:d.polygon(pts([(5,16.5),(20,3),(35,16.5),(20,21)]),fill=255)); return over(A,paint(cap,(186,124,74),edge=5,depth=.4))
def small(A,s):
    im=Image.fromarray(A.clip(0,255).astype(np.uint8),'RGBA'); p=np.asarray(im).astype(np.float32); p[...,:3]*=p[...,3:]/255; q=Image.fromarray(p.clip(0,255).astype(np.uint8),'RGBA'); w,h=round(im.width/K*s),round(im.height/K*s); r=np.asarray(Image.merge('RGBA',[c.resize((w,h),Image.LANCZOS) for c in q.split()])).astype(np.float32); al=r[...,3:]; return np.dstack([np.where(al>0,r[...,:3]*255/np.maximum(al,1),0).clip(0,255),al])

C=pickle.load(open(W0+'clips.pkl','rb')); [C.update({k:C[k][:-1]}) for k in ('tilt','bark','happy','sniff','bow')]
MV={k:C[k] for k in ('walk','down','go','tilt','bark','happy','sniff','bow','leap')}; STILL=['sit','stand','tilt','bark','happy','bow','sniff','leap']
FR={(k,n):f.astype(np.float32) for k in MV for n,f in enumerate(MV[k])}
for k in STILL: FR[('S',k)]=np.asarray(Image.open(I+'wilma9-%s.webp'%k).convert('RGBA')).astype(np.float32)
def collar(a):
    r,g,b,al=[a[...,q] for q in range(4)]; m=(al>200)&(r>150)&(r-g>70)&(r-b>60)&(abs(g-b)<45)
    # tongue is pink: b higher
    t=(al>200)&(r>170)&(b>95)&(r-g>50)&(b-g>5); return m&~t,t
def feat(a):
    m,t=collar(a); ys,xs=np.where(m)
    if len(xs)<30: return None
    # keep the main lump
    mx,my=np.median(xs),np.median(ys); k=(abs(xs-mx)<75)&(abs(ys-my)<75); c=np.array([xs[k].mean(),ys[k].mean()])
    P=np.cov(np.vstack([xs[k],ys[k]])); w,v=np.linalg.eigh(P); d=v[:,1]; 
    if d[1]>0: d=-d
    ty,tx=np.where(t); tg=(tx.mean(),ty.mean(),len(tx)) if len(tx)>15 else None
    return c,d,tg
def tagmask(a):
    f=feat(a); c=f[0]; r,g,b,al=[a[...,q] for q in range(4)]; h,w=al.shape; yy,xx=np.mgrid[0:h,0:w]
    m=(al>40)&(np.minimum(np.minimum(r,g),b)>112)&(np.maximum(np.maximum(r,g),b)-np.minimum(np.minimum(r,g),b)<34)&(np.hypot(xx-c[0],yy-c[1])<105)
    m=cv2.morphologyEx(m.astype(np.uint8),cv2.MORPH_CLOSE,np.ones((5,5))); n,l,s,_=cv2.connectedComponentsWithStats(m)
    if n<2: return m*0
    # the disc: the biggest bright grey lump under the collar
    i=1+int(np.argmax(s[1:,4])); return cv2.dilate((l==i).astype(np.uint8),np.ones((5,5))) if s[i,4]>150 else m*0
def lines(a):
    c,d,_=feat(a); t=tagmask(a); m=((a[...,3]>128)&(t==0)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))
    cs,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); q=max(cs,key=len)[:,0,:].astype(float); q=np.array([np.convolve(np.r_[q[-6:,j],q[:,j],q[:6,j]],np.ones(13)/13,'valid') for j in (0,1)]).T
    def go(e,s):
        i=int(np.argmin(np.hypot(*(q-e).T))); p=q[(i+s*np.arange(len(q)))%len(q)]; l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; return p,l
    def at(P,L): p,l=P; return p[min(len(p)-1,int(np.searchsorted(l,L)))]
    e=c+d*52; B=min((go(e,s) for s in (1,-1)),key=lambda P:at(P,112)[0])
    # which way round is the front: the other way from the back
    s=1 if np.allclose(go(e,1)[0][5],B[0][5]) else -1; F=go(c-d*50,-s); return B,F,at,c,d
HERO=(108,-2,1,-25,122,1)   # how it lies on the start page
RED=(186,30,36); DEEP=(128,18,24); SILV=(222,214,200); CREAM=(246,232,204)
EX={('sniff',1):4,('sniff',2):16,('sniff',3):34,('sniff',4):52,('sniff',5):64,('S','sniff'):70}
LL=(2,20,38,56,74,92,110,130)
def raw(k):
    a=FR[k]; B,F,at,c,d=lines(a); x=EX.get(k,0); return np.r_[np.array([at(B,l+x*np.clip(l/16,0,1)) for l in LL]).ravel(),c,d]
R={k:raw(k) for k in FR}
def smooth(k):
    n=len(MV[k]); v=np.array([R[(k,i)] for i in range(n)])
    if k=='walk': return v[(np.arange(n)[:,None]+np.arange(-2,3))%n].mean(1)
    if n<8: return v
    w=np.array([1,2,3,2,1.]); w/=w.sum(); p=np.pad(v,((2,2),(0,0)),mode='edge'); return np.array([(p[i:i+5]*w[:,None]).sum(0) for i in range(n)])
def even(v):   # her back is one even line: a cubic through the eight points
    u=np.linspace(-1,1,8); q=v.copy(); b=q[:16].reshape(8,2)
    for j in (0,1): b[:,j]=np.polyval(np.polyfit(u,b[:,j],3),u)
    return q
P={k:(R[k] if k[1]=='sniff' else even(R[k])) for k in FR if k[0]=='S'}
for k in MV:
    for i,v in enumerate(smooth(k)): P[(k,i)]=v
# where the front of the harness lies, from the lower end of the collar: along the collar (down) and forward; and how much the band sags
# then the lean of the girth strap (degrees, forward) and how far down it shows
POSE={'stand':(92,-6,1,13,170,1),'trot':(92,-6,1,13,157,1),'sit':(104,-2,1,-25,112,1),'tilt':(104,-2,1,-25,112,1),'bark':(104,-2,1,-25,112,1),'happy':(104,-2,1,-25,112,1),'bow':(-14,-48,1,34,176,.2),'sniff':(40,-66,.35,8,146,.35),'leap':(10,-52,1,12,190,.2)}
END={'walk':('trot','trot'),'go':('stand','stand'),'down':('stand','sit'),'tilt':('sit','tilt'),'bark':('sit','bark'),'happy':('sit','happy'),'sniff':('stand','sniff'),'bow':('stand','bow'),'leap':('stand','leap')}
def pose(k):
    if k==('S','hero'): return np.array(HERO,float)
    if k[0]=='S': return np.array(POSE[k[1]],float)
    a,b=END[k[0]]; n=len(C[k[0]])+(1 if k[0] in('tilt','bark','happy','sniff','bow') else 0); u=k[1]/max(1,n-1); return np.array(POSE[a])*(1-u)+np.array(POSE[b])*u
def cat(p,n=16):
    p=np.array(p,float); q=np.vstack([2*p[0]-p[1],p,2*p[-1]-p[-2]]); out=[]
    for i in range(1,len(q)-2):
        a,b,c,d=q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False): out.append(.5*((2*b)+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(out+[q[-2]])
def nor(p): t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]+1e-9; return np.c_[-t[:,1],t[:,0]]
def put(a,k,hi=None):   # hi: the same picture at twice the size, for the start page
    global rs; rs=np.random.RandomState(5)   # the same weave in every picture, so it does not shimmer
    v=P[k]; bk=v[:16].reshape(8,2); c,d=v[16:18],v[18:20]/np.hypot(*v[18:20]); dn,fw,sag,lean,LEN,ext=pose(k); h0,w0=a.shape[:2]
    pad=30; S=lambda p:(np.asarray(p)+pad)*K; H,W=(h0+2*pad)*K,(w0+2*pad)*K
    def mask(fn): im=Image.new('L',(W,H),0); fn(ImageDraw.Draw(im)); return np.asarray(im.filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255
    poly=lambda p:mask(lambda q:q.polygon([tuple(x) for x in S(p)],fill=255))
    def line(p,w): return mask(lambda q:(q.line([tuple(x) for x in S(p)],fill=255,width=max(1,int(round(w*K))),joint='curve')))
    f=np.array([-d[1],d[0]]); f=f if f[0]>0 else -f           # forward, square to the collar
    if k==('S','sniff') or k[0]=='sniff': f=f
    e=c-d*50; fr=e-d*dn+f*fw
    b=cat(bk); l=np.r_[0,np.cumsum(np.hypot(*np.diff(b,axis=0).T))]; n=nor(b); n=n if (n@(c-b.mean(0)*1+np.array([0,80]))).mean()>0 else -n
    if n.mean(0)[1]<0: n=-n
    at=lambda x:int(np.clip(round(np.interp(x,LL,range(8))*16),0,len(b)-1))
    body=np.zeros((H,W,4),np.float32); body[pad*K:(pad+h0)*K,pad*K:(pad+w0)*K]=cv2.resize(a,(w0*K,h0*K),interpolation=cv2.INTER_CUBIC).clip(0,255); al=body[...,3]/255
    if hi is not None: body[pad*K:(pad+h0)*K,pad*K:(pad+w0)*K,:3]=hi; ref=body.copy()
    col,_=collar(a); keep=cv2.dilate((cv2.morphologyEx(col.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))|tagmask(a)).astype(np.uint8),np.ones((3,3))).astype(np.float32); yy,xx=np.mgrid[0:h0,0:w0]; keep*=np.hypot(xx-c[0],yy-c[1])<115
    keep=np.pad(cv2.resize(keep,(w0*K,h0*K)),pad*K)
    # the coat's own light, so the cloth sits in the same light as she does
    lum=body[...,:3].mean(2); s=cv2.GaussianBlur(lum*al,(0,0),9*K)/np.maximum(cv2.GaussianBlur(al,(0,0),9*K),.05); lit=np.clip(.96+.42*(s/62-1),.62,1.22)
    out=body.copy(); L=np.zeros((H,W,4),np.float32)
    # girth
    G0=86; g0=b[at(G0)]; gn=n[at(G0)]; gt=np.array([gn[1],-gn[0]]); gt=gt if gt@(b[at(G0+6)]-b[at(G0-14)])>0 else -gt
    th_=np.radians(lean); gn,gt=gn*np.cos(th_)-gt*np.sin(th_),gt*np.cos(th_)+gn*np.sin(th_)
    t=np.linspace(-6,LEN,40); G=g0+gn*t[:,None]+gt*(6*np.sin(np.clip(t/160,0,1)*np.pi))[:,None]; Gn=nor(G)
    def band(p,w0_,w1_=None,at_=None):
        u=np.linspace(0,1,len(p)); w=np.interp(u,at_ or [0,1],w1_ and [w0_]+w1_ or [w0_,w0_])[:,None]; q=nor(p); return np.vstack([p+q*w/2,(p-q*w/2)[::-1]]),w,q
    def cloth(m,colr,edge=5,depth=.34): 
        nonlocal L; L=over(L,paint(m,colr,edge=edge,depth=depth,grain=(26,.05),fine=(4,.02)))
    def pipe(p,w,colr=SILV,o=1.0): 
        nonlocal L; m=line(p,w)*o*.85; L=over(L,np.dstack([np.ones((H,W,3),np.float32)*np.array(colr,np.float32),m*255*(L[...,3]>40)]))
    gb,w,q=band(G,20); cloth(poly(gb),RED); pipe(G+q*6.2,1.6); pipe(G-q*6.2,1.6)
    # the slide buckle on the girth
    en=cv2.GaussianBlur(poly(np.array([G[-7]+gt*16,G[-7]-gt*16,G[-1]+gn*16-gt*16,G[-1]+gn*16+gt*16])),(0,0),4*K); L[...,:3]*=(1-.55*en)[...,None]
    i=np.argmin(abs(t-(66 if LEN>125 else 58))); m=poly(np.array([G[i]+gn*y+gt*x for x,y in [(-13,-13),(13,-13),(13,13),(-13,13)]])); cloth(m,(66,68,76),edge=3,depth=.6); m=poly(np.array([G[i]+gn*y+gt*x for x,y in [(-8,-4),(8,-4),(8,4),(-8,4)]])); cloth(m,(112,114,122),edge=2,depth=.5)
    # neck band, wider at the chest
    a0=b[at(40)]
    if 'sniff' in k: u_=1. if k[0]=='S' else k[1]/6; fr=a0+np.array([np.interp(u_*6,range(7),q) for q in ((128,90,68,58,46,30,16),(62,110,124,126,136,140,140))]); d=np.array([-.4,-.92]); f=np.array([.92,-.4]); sag=1-.6*u_
    mid=(a0+fr)/2; dr=-d; N=cat([a0-n[at(40)]*8,a0+n[at(40)]*20,mid-d*(27*sag)-f*(16*sag),fr,fr+(fr-mid)/np.hypot(*(fr-mid))*46*ext]); nb,w,q=band(N,25,[27,42,46],[0,.45,.85,1]); cloth(poly(nb),RED,edge=6)
    pipe(N+q*(w/2-4.4),1.8); pipe(N-q*(w/2-4.4),1.8)
    # back panel
    i0,i1=at(18),at(112); u=np.linspace(0,1,i1-i0); th=(40*np.power(np.clip(np.sin(np.clip(u*.94+.03,0,1)*np.pi),0,1),.42))[:,None]; pb=b[i0:i1]; pn=n[i0:i1]; cloth(poly(np.vstack([pb-pn*8,(pb+pn*th)[::-1]])),RED,edge=8,depth=.36); pipe((pb+pn*(th-4.6))[3:-3],1.8)
    # clip to her, under the collar and tag; a soft shade beneath the edge
    la=L[...,3]/255*np.clip(al*1.2-.1,0,1)*(1-np.clip(keep,0,1)); sh=cv2.GaussianBlur(la,(0,0),4*K); sh=np.roll(sh,3*K,0); base=out[...,:3]*(1-.45*np.clip(sh-la*.3,0,1)*al)[...,None]
    c3=L[...,:3]*lit[...,None]; out[...,:3]=c3*la[...,None]+base*(1-la[...,None])
    # over the edge of her back: the handle and the lead ring
    top=np.zeros((H,W,4),np.float32); hp=cat([b[at(42)]+n[at(42)]*5,b[at(47)]-n[at(47)]*6,b[at(64)]-n[at(64)]*9.5,b[at(81)]-n[at(81)]*6,b[at(86)]+n[at(86)]*5]); hb,w,q=band(hp,8)
    top=over(top,paint(line(hp,7.4),DEEP,edge=3,depth=.5)); m=line(hp,1.4); top=over(top,np.dstack([np.ones((H,W,3),np.float32)*np.array((236,120,112),np.float32),m*190]))
    o=b[at(99)]-n[at(99)]*2; r=7; ring=mask(lambda q:q.ellipse([*S(o-r),*S(o+r)],outline=255,width=int(3*K))); top=over(top,paint(ring,(214,216,222),edge=1.6,depth=.7))
    out=over(out,top)
    # the paw patch
    pc=b[at(64)]+n[at(64)]*20; tt=b[at(52)]-b[at(76)]; tt/=np.hypot(*tt); up=-n[at(64)]; r=12.5; m=mask(lambda q:q.ellipse([*S(pc-r),*S(pc+r)],fill=255)); out=over(out,paint(m,CREAM,edge=2.5,depth=.25)*np.array([1,1,1,1.]))
    def paw(q):
        for x,y,rr in [(0,-3.0,5.2),(-6.2,2.6,2.5),(-2.4,6.6,2.6),(2.4,6.6,2.6),(6.2,2.6,2.5)]: z=pc+tt*x+up*y; q.ellipse([*S(z-rr),*S(z+rr)],fill=255)
    m=mask(paw); out=over(out,np.dstack([np.ones((H,W,3),np.float32)*np.array(DEEP,np.float32),m*245]))
    if hi is not None: return out,ref,pad*K
    pre=out.copy(); pre[...,:3]*=pre[...,3:]/255; sm=cv2.resize(pre,(w0+2*pad,h0+2*pad),interpolation=cv2.INTER_AREA); al2=sm[...,3:]; res=np.dstack([np.where(al2>0,sm[...,:3]*255/np.maximum(al2,1),0).clip(0,255),al2])[pad:pad+h0,pad:pad+w0]
    ang=np.degrees(np.arctan2(*(b[at(34)]-b[at(70)])[::-1])); return res,(b[at(64)],ang)
def job(k): return k,put(FR[k],k)
def mouth(a):
    m,t=collar(a); c=feat(a)[0]; yy,xx=np.where(t&(np.add.outer(np.arange(a.shape[0])*0,np.arange(a.shape[1]))>c[0]+25)); 
    if len(xx)<40: return None
    return np.median(xx),np.median(yy)
def small_things():
    global K
    K=8
    for n,a,s in (('roll',roll(),1.6),('peg',peg(),1.6),('post',post(),2)): Image.fromarray(small(a,s).round().astype(np.uint8),'RGBA').save(I+'fetch-%s.webp'%n,quality=86,method=6,alpha_quality=90)
if __name__=='__main__':
    OX,OY=560,544; paw={'sit':409.5,'tilt':407,'bark':352,'happy':349}; os.makedirs(W0+'worn',exist_ok=True); A={'clips':{},'kit':{}}; N={}
    with Pool() as p: D=dict(p.imap_unordered(job,list(FR),chunksize=2))
    def row(k,ox,oy): g,ang=D[k][1]; m=mouth(FR[k]); return [round(g[0]-ox),round(g[1]-oy),round(ang)]+([round(m[0]-ox),round(m[1]-oy)] if m else [0,0])
    for k in MV: N[k]=[D[(k,i)][0].round().astype(np.uint8) for i in range(len(MV[k]))]; A['clips'][k]=[row((k,i),OX,OY) for i in range(len(MV[k]))]
    for k in ('tilt','bark','happy','sniff','bow'): N[k].append(N[k][-1])   # pack.py leaves out the last of these, which is the still picture
    pickle.dump(N,open(W0+'worn/clips.pkl','wb'))
    for k in STILL:
        a=D[('S',k)][0]; h,w=a.shape[:2]; A['kit'][k]=row(('S',k),paw.get(k,w/2),h); Image.fromarray(a.round().astype(np.uint8),'RGBA').save(I+'wilma12-%s.webp'%k,quality=84,method=6,alpha_quality=90)
    json.dump(A,open(W0+'worn/anch.json','w')); small_things()
