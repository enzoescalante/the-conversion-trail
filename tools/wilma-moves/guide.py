# For moves too big for RIFE alone (tail, lowered head): both pictures are first bent toward the same in-between posture by hand-placed joints, then RIFE joins the two.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from pose import *
def rig(a,b,t):
    """a rigid group of points part of the way from a to b: it turns, it does not shrink through the middle"""
    a=np.array(a,float); b=np.array(b,float); ca,cb=a.mean(0),b.mean(0); u,v=a-ca,b-cb
    th=np.arctan2((u[:,0]*v[:,1]-u[:,1]*v[:,0]).sum(),(u*v).sum()); R=lambda q:np.array([[np.cos(q),-np.sin(q)],[np.sin(q),np.cos(q)]])
    r=v@R(th)-u; return ca+(cb-ca)*t+(u+r*t)@R(th*t).T
def chain(a,b,t):
    """a tail: every link turns from where it was to where it goes, the short way round"""
    a=np.array(a,float); b=np.array(b,float); o=[a[0]+(b[0]-a[0])*t]
    for i in range(1,len(a)):
        p,q=a[i]-a[i-1],b[i]-b[i-1]; x,y=np.arctan2(p[1],p[0]),np.arctan2(q[1],q[0]); d=(y-x+np.pi)%(2*np.pi)-np.pi; n=np.hypot(*p)+(np.hypot(*q)-np.hypot(*p))*t; o.append(o[-1]+n*np.array([np.cos(x+d*t),np.sin(x+d*t)]))
    return np.array(o)
def bend(p,src,dst,al=1.2,st=4):
    """moving least squares, rigid: p with its points src carried to dst"""
    h,w=p.shape[:2]; y,x=np.mgrid[0:h:st,0:w:st].astype(np.float32); V=np.stack([x.ravel(),y.ravel()],1); D=np.array(dst,np.float32); S=np.array(src,np.float32)
    d2=((V[:,None]-D[None])**2).sum(-1)+1; W=1/d2**al; W/=W.sum(1,keepdims=True); pc=W@D; qc=W@S; ph=D[None]-pc[:,None]; qh=S[None]-qc[:,None]
    c=(W*(ph*qh).sum(-1)).sum(1); s=(W*(ph[...,0]*qh[...,1]-ph[...,1]*qh[...,0])).sum(1); n=np.sqrt(c*c+s*s)+1e-9; c/=n; s/=n; r=V-pc
    X=r[:,0]*c-r[:,1]*s+qc[:,0]; Y=r[:,0]*s+r[:,1]*c+qc[:,1]; f=lambda z:cv2.resize(z.reshape(x.shape).astype(np.float32),(x.shape[1]*st,x.shape[0]*st),interpolation=cv2.INTER_LINEAR)[:h,:w]
    # resize puts samples at cell centers
    k=(st-1)/2; g=lambda z:cv2.warpAffine(z,np.array([[1,0,-k],[0,1,-k]],np.float32),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return np.clip(cv2.remap(p,f(X),f(Y),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0),0,1)
def clean(o,a,b,r=9):
    """nothing far from either picture, and no see-through smears: she is there or she is not"""
    m=np.maximum(a[...,3],b[...,3]); m=cv2.dilate(m,np.ones((r,r))); o=o*(m[...,None]>.05); al=o[...,3]; k=np.clip((al-.28)/.44,0,1); k=k*k*(3-2*k); return np.concatenate([o[...,:3]/np.maximum(al,1e-3)[...,None]*k[...,None],k[...,None]],-1)*(al[...,None]>.02)
def guided(A,B,pa,pb,groups,t,**kw):
    """groups: list of (kind, names)"""
    L={}
    for kind,names in groups:
        f=rig if kind=='rig' else chain if kind=='chain' else (lambda a,b,t:np.minimum(chain(a,b,t),[9999,max(a[-1][1],b[-1][1])])) if kind=='leg' else (lambda a,b,t:np.array(a,float)*(1-t)+np.array(b,float)*t); q=f([pa[n] for n in names],[pb[n] for n in names],t)
        for n,v in zip(names,q): L.setdefault(n,v)
    ns=list(L); T=[L[n] for n in ns]; a=bend(A,[pa[n] for n in ns],T); b=bend(B,[pb[n] for n in ns],T); return clean(between(a,b,t,**kw),a,b),a,b
STAND=dict(t0=(238,268),t1=(168,246),t2=(143,192),t3=(203,120),rump=(230,300),back=(330,250),withers=(425,248),belly=(400,392),chest=(545,330),cb=(470,220),cf=(565,258),eye=(568,120),nose=(652,130),jaw=(625,212),top=(550,90),ear=(520,200),nk=(462,522),fk=(545,520),ne=(455,400),fe=(512,395),nh=(190,522),fh=(280,512),nhk=(180,430),fhk=(238,440))
S1=dict(t0=(250,272),t1=(202,348),t2=(160,402),t3=(97,443),rump=(262,310),back=(360,216),withers=(480,206),belly=(440,370),chest=(590,350),cb=(523,200),cf=(625,275),eye=(667,134),nose=(745,172),jaw=(697,250),top=(630,92),ear=(590,203),nk=(515,535),fk=(550,520),ne=(485,390),fe=(540,390),nh=(370,532),fh=(280,512),nhk=(298,474),fhk=(240,430))
SNIFF=dict(t0=(240,282),t1=(172,262),t2=(147,215),t3=(203,162),rump=(230,320),back=(340,268),withers=(470,295),belly=(395,415),chest=(470,440),cb=(560,366),cf=(505,435),eye=(615,470),nose=(645,522),jaw=(590,528),top=(610,392),ear=(555,490),nk=(425,525),fk=(545,522),ne=(385,415),fe=(455,445),nh=(168,524),fh=(302,522),nhk=(170,435),fhk=(248,455))
STAND.update(tag=(560,296),nkn=(462,455),fkn=(512,455),nel=(440,360),br=(500,350)); SNIFF.update(tag=(511,472),nkn=(392,465),fkn=(497,478),nel=(385,380),br=(455,370))
STAND=at('stand',STAND); S1=atsd(S1); SNIFF=at('sniff',SNIFF)
