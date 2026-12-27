# Wilma's walk and sit-down, brought to the look of her painted standing picture: twice the size, the same warm black,
# the same fur. Collar, tongue, eye and tag keep their own colours.
import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, os
from sr import *
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from concurrent.futures import ProcessPoolExecutor
I=os.environ.get('TRAIL_ART','before/public/img/'); Wd=os.environ.get('OUT','out')+'/'
def big(job):
    k,i,n=job; f=f'{Wd}{k}{i}.npy'
    if os.path.exists(f): return
    im=np.asarray(Image.open(I+k+'.webp').convert('RGBA')).astype(np.float32)/255; cw=im.shape[1]//n; a=im[:,i*cw:(i+1)*cw]; al=a[...,3]; c=a[...,:3]
    # colour carried out past the edge first, so the edge stays dark and clean
    m=(al>.9).astype(np.float32); s=np.stack([gaussian_filter(c[...,j]*m,3) for j in range(3)],-1)/(gaussian_filter(m,3)[...,None]+1e-3); c=np.where(m[...,None]>0,c,np.where(gaussian_filter(m,3)[...,None]>1e-3,s,.1))
    P=load(Wd+'m.pth'); o=up4(c,P); A=up4(np.repeat(al[...,None],3,-1),P).mean(-1)
    H,W=al.shape; o=np.asarray(Image.fromarray((o*255+.5).astype(np.uint8)).resize((W*2,H*2),Image.LANCZOS)).astype(np.float32)/255
    A=np.asarray(Image.fromarray((A*255+.5).astype(np.uint8)).resize((W*2,H*2),Image.LANCZOS)).astype(np.float32)/255; np.save(f,np.dstack([o,A]).astype(np.float32))
def lab(c):
    l=np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); M=np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]]); x=l@M.T/np.array([.9505,1,1.089]); f=np.where(x>.008856,np.cbrt(np.maximum(x,1e-9)),7.787*x+16/116); return np.stack([116*f[...,1]-16,500*(f[...,0]-f[...,1]),200*(f[...,1]-f[...,2])],-1)
def unlab(L):
    fy=(L[...,0]+16)/116; f=np.stack([fy+L[...,1]/500,fy,fy-L[...,2]/200],-1); x=np.where(f**3>.008856,f**3,(f-16/116)/7.787)*np.array([.9505,1,1.089]); M=np.linalg.inv(np.array([[.4124,.3576,.1805],[.2126,.7152,.0722],[.0193,.1192,.9505]])); l=np.clip(x@M.T,0,1); return np.where(l<=.0031308,l*12.92,1.055*l**(1/2.4)-.055)
def furmask(L,al):
    """1 on fur, 0 on collar, tongue, teeth, eye and tag"""
    red=np.clip((L[...,1]-6)/7,0,1); warm=np.clip((L[...,2]-9)/8,0,1)*np.clip((L[...,1]-2)/5,0,1); bright=np.clip((L[...,0]-58)/10,0,1); m=1-np.maximum.reduce([red,warm,bright]); return m*(al>.02)
def quilt(h,w,src,ok,seed=2,B=48,O=16):
    """fur laid out from her painted flank in overlapping, feathered pieces"""
    r=np.random.default_rng(seed); out=np.zeros((h+B,w+B)); wt=np.zeros_like(out); ys,xs=np.where(ok); t=np.minimum(np.arange(B)+1,O)/O; t=np.minimum(t,t[::-1]); win=np.outer(t,t)
    for y in range(0,h,B-O):
        for x in range(0,w,B-O): i=r.integers(len(ys)); p=src[ys[i]:ys[i]+B,xs[i]:xs[i]+B]; out[y:y+B,x:x+B]+=p*win; wt[y:y+B,x:x+B]+=win**2
    return (out/np.sqrt(np.maximum(wt,1e-3)))[:h,:w]
def ref():
    a=np.asarray(Image.open(I+'wilma6-stand.webp').convert('RGBA')).astype(np.float32)/255; L=lab(a[...,:3]); al=a[...,3]; m=furmask(L,al)*(al>.95); f=m>.9; hp=L[...,0]-gaussian_filter(L[...,0],5); return L,f,hp
def collar(L,al):
    """where the red collar is: centre, slope and length"""
    r=(L[...,1]>22)&(al>.8); lb=__import__('scipy.ndimage',fromlist=['x']); r=lb.binary_closing(r,iterations=5); q,k=lb.label(r); z=lb.sum(r,q,range(1,k+1)); 
    best=None
    for j in np.argsort(z)[::-1][:3]:
        ys,xs=np.where(q==j+1); d=np.cov(xs,ys); w,v=np.linalg.eigh(d); a=v[:,1]; a=a*np.sign(a[0]); 
        if w[1]/max(w[0],1)>3 and a[1]>0: best=(xs.mean(),ys.mean(),np.arctan2(a[1],a[0]),4*np.sqrt(w[1])); break
    return best
def smooth(T,loop):
    A=np.array(T); print('collar',np.round(A[:,2]*57.3,1),np.round(A[:,3])); B=A.copy(); n=len(A)
    for i in range(n):
        id_=[(i+d)%n if loop else min(n-1,max(0,i+d)) for d in(-1,0,1)]; B[i]=A[id_[0]]*.25+A[id_[1]]*.5+A[id_[2]]*.25
    B[:,3]=np.median(A[:,3]); return B
def head():
    a=np.asarray(Image.open(I+'wilma6-stand.webp').convert('RGBA')).astype(np.float32)/255; L=lab(a[...,:3]); return a[...,:3],a[...,3],collar(L,a[...,3])
TX,TY=428,210
def untag(c,al,L,t,sc):
    H,W=al.shape; yy,xx=np.mgrid[0:H,0:W]; da=t[2]-sc[2]; k=t[3]/sc[3]*SCALE; ux,uy=(TX-sc[0])*k,(TY-sc[1])*k; x0=t[0]+ux*np.cos(da)-uy*np.sin(da); y0=t[1]+ux*np.sin(da)+uy*np.cos(da)
    from scipy.ndimage import binary_dilation,binary_opening
    near=np.hypot(xx-x0,yy-y0)<62; hit=near&(L[...,0]>40)&(np.abs(L[...,1])<14); hit=binary_dilation(binary_opening(hit,iterations=2),iterations=5)&near
    good=((al>.9)&~hit&near&(L[...,0]<38)).astype(float); f=np.stack([gaussian_filter(c[...,j]*good,9) for j in range(3)],-1)/(gaussian_filter(good,9)[...,None]+1e-3); h=gaussian_filter(hit.astype(float),1.2)[...,None]; c=c*(1-h)+f*h
    body=gaussian_filter(((al>.5)&~hit).astype(float),7); al=np.where(hit,np.minimum(al,np.clip((body-.30)/.12,0,1)),al); return c,al
def sethead(c,al,S,SA,sc,t):
    """her painted face, collar and tag on this frame, laid on along the collar"""
    H,W=al.shape; yy,xx=np.mgrid[0:H,0:W].astype(np.float32); k=t[3]/sc[3]*SCALE; da=(t[2]-sc[2])*TURN; dx=xx-t[0]; dy=yy-t[1]; ca,sa=np.cos(da),np.sin(da); u=(dx*ca+dy*sa)/k; v=(-dx*sa+dy*ca)/k
    # along and across the collar, in her picture's own pixels: across>0 is toward the body
    a=sc[2]; along=u*np.cos(a)+v*np.sin(a); across=-u*np.sin(a)+v*np.cos(a); X=sc[0]+u; Y=sc[1]+v
    f=lambda z:map_coordinates(z,[Y,X],order=1,mode='constant'); P=np.stack([f(S[...,j]) for j in range(3)],-1); PA=f(SA)
    front=np.clip((20-across)/5,0,1)*(X>318)                      # face and collar side
    tag=np.maximum(np.clip((20-np.hypot(X-TX,Y-TY))/1.5,0,1),np.clip((13-np.hypot(X-435,Y-184))/2,0,1)*np.clip((f(lab(S)[...,0]+0)-38)/10,0,1))
    w=np.maximum(front,tag); keep=np.clip((across-6)/6,0,1); al2=np.where(across<14,al*keep*(np.abs(along)<150),al); al2=np.where(across<6,0,al2)
    A=PA*w+al2*(1-PA*w); C=(P*(PA*w)[...,None]+c*(al2*(1-PA*w))[...,None])/np.maximum(A,1e-4)[...,None]; return np.clip(C,0,1),np.clip(A,0,1)
PADT=44; SCALE=1.0; TURN=1.0
def finish(k,n,out,fur):
    L0,f0,hp=ref(); B=48; ok=np.zeros_like(f0); 
    for y in range(180,330,3):
        for x in range(90,300,3):
            if f0[y:y+B,x:x+B].mean()>.995: ok[y,x]=1
    F=[np.pad(np.load(f'{Wd}{k}{i}.npy'),((PADT,0),(0,0),(0,0))) for i in range(n)]; H,W=F[0].shape[:2]; tex=quilt(H+80,W+80,hp,ok)
    # one tone curve for the whole strip, so no frame flickers
    Ls=[lab(np.clip(x[...,:3],0,1)) for x in F]; ms=[furmask(L,x[...,3])*(x[...,3]>.9) for L,x in zip(Ls,F)]
    v=np.concatenate([gaussian_filter(L[...,0],1.0)[m>.9][::7] for L,m in zip(Ls,ms)]); q=np.linspace(0,1,41); s=np.quantile(v,q); t=np.quantile(gaussian_filter(L0[...,0],1.0)[f0],q); s+=np.arange(41)*1e-4
    ab=[np.median(L0[...,j][f0]) for j in(1,2)]; print('target ab',ab,'was',[np.median(np.concatenate([L[...,j][m>.9][::7] for L,m in zip(Ls,ms)])) for j in(1,2)],'L',t[[8,20,32]],'was',s[[8,20,32]])
    from scipy.ndimage import grey_opening, median_filter
    S,SA,sc=head(); T=smooth([collar(L,x[...,3]) for x,L in zip(F,Ls)],n==14)
    top0=None; cells=[]
    for i,(x,L,m) in enumerate(zip(F,Ls,ms)):
        al=np.clip((x[...,3]-.12)/.80,0,1); fm=gaussian_filter(furmask(L,x[...,3]),1.2)
        l0=L[...,0]; op=gaussian_filter(grey_opening(np.where(fm>.6,l0,20),size=(17,17)),4); l1=np.where(l0>op+3.5,op+3.5+(l0-op-3.5)*.18,l0); L=L.copy(); L[...,0]=l1*fm+l0*(1-fm)
        base=gaussian_filter(L[...,0],1.6); det=L[...,0]-base; nl=.25*base+.75*np.interp(base,s,t)+det*.9
        # fur rides with her back as she bobs
        col=(al[:,W//3:W//2]>.5); ty=np.median(np.argmax(col,0)); top0=ty if top0 is None else top0; dy=ty-top0
        yy,xx=np.mgrid[0:H,0:W]; tx=map_coordinates(tex,[yy+40-dy,xx+40],order=1,mode='wrap')
        leg=np.clip((yy-H*.60)/(H*.14),0,1); shade=np.clip(base/26,.35,1.25); nl=nl+tx*fur*(1-.45*leg)*shade
        o=L.copy(); o[...,0]=nl*fm+L[...,0]*(1-fm); 
        for j in(1,2): o[...,j]=(ab[j-1]+(L[...,j]-ab[j-1])*.10)*fm+L[...,j]*(1-fm)
        c=np.clip(unlab(o),0,1); c=np.clip(c+(c-gaussian_filter(c,(1.1,1.1,0)))*.35,0,1); c,al=untag(c,al,L,T[i],sc); c,al=sethead(c,al,S,SA,sc,T[i]); cells.append(np.dstack([c,al]))
    s=np.concatenate(cells,1); Image.fromarray((s*255+.5).astype(np.uint8),'RGBA').save(out,quality=78,method=6,alpha_quality=85); print(out,s.shape,os.path.getsize(out))
if __name__=='__main__':
    os.environ['OPENBLAS_NUM_THREADS']='1'
    with ProcessPoolExecutor(4) as ex: list(ex.map(big,[('wilma3-walk',i,14) for i in range(14)]+[('wilma4-sitdown',i,10) for i in range(10)]))
    finish('wilma3-walk',14,'out/wilma7-walk.webp',.85); finish('wilma4-sitdown',10,'out/wilma7-sitdown.webp',.85)
