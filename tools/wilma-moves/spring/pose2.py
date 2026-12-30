from base import *
D2R=np.pi/180
G=dict(hdl=(469,226),mth=(718,207),badge=(468,249),tag=(597,312),buck=(445,304),t0=(252,325),t1=(215,385),t2=(170,435),t3=(110,447),rump=(275,320),back=(350,262),withers=(470,225),belly=(440,375),chest=(575,320),
 cb=(520,205),cf=(615,275),eye=(655,133),nose=(727,165),jaw=(690,235),top=(615,93),er=(598,125),et=(580,200),
 h1=(330,375),h2=(315,482),h3=(385,525),k1=(372,400),k2=(376,458),k3=(418,503),f1=(500,390),f2=(488,475),f3=(515,530),e1=(540,390),e2=(531,470),e3=(545,514))
L=dict(hdl=(390,316),mth=(641,300),badge=(396,333),tag=(548,377),buck=(385,380),t0=(235,338),t1=(165,310),t2=(138,250),t3=(180,205),rump=(232,358),back=(320,328),withers=(425,302),belly=(400,440),chest=(530,385),
 cb=(452,283),cf=(562,350),eye=(581,215),nose=(660,235),jaw=(622,305),top=(560,178),er=(520,208),et=(412,205),
 h1=(258,388),h2=(155,432),h3=(78,490),k1=(290,440),k2=(168,468),k3=(100,518),f1=(500,418),f2=(612,415),f3=(695,440),e1=(560,388),e2=(640,384),e3=(708,397))
TOR=['rump','back','withers','belly','chest','badge','tag','buck','hdl']; HD=['cb','cf','eye','nose','jaw','top','mth']; CH=dict(t=['t0','t1','t2','t3'],h=['h1','h2','h3'],k=['k1','k2','k3'],f=['f1','f2','f3'],e=['e1','e2','e3'])
CHAINS=dict(ear=['er','et'],**CH)
def ang(a,b): return np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0]))
def rot(v,d): c,s=np.cos(d*D2R),np.sin(d*D2R); return np.array([v[0]*c-v[1]*s,v[0]*s+v[1]*c])
def measure(P):
    P={k:np.array(v,float) for k,v in P.items()}; o=np.mean([P[n] for n in ('rump','back','withers','belly')],0); th=ang(P['rump'],P['withers']); m=dict(o=o,th=th,off={n:rot(P[n]-o,-th) for n in TOR})
    hc=(P['cb']+P['cf'])/2; m['hc']=rot(hc-o,-th); m['ha']=ang(P['eye'],P['nose']); m['hoff']={n:rot(P[n]-hc,-m['ha']) for n in HD}
    m['er']=rot(P['er']-hc,-m['ha']); m['ch']={}
    for k,ns in CHAINS.items():
        m['ch'][k]=dict(at=rot(P[ns[0]]-o,-th),l=[np.hypot(*(P[b]-P[a])) for a,b in zip(ns,ns[1:])],a=[ang(P[a],P[b]) for a,b in zip(ns,ns[1:])])
    return m
MG,ML=measure(G),measure(L)
def build(q,w=None):
    """q: th, ha (head), t/h/k/f/e/ear lists of world angles, w: 0 the gathered picture, 1 the leaping one; root at 0,0"""
    w=q['w'] if w is None else w; mix=lambda a,b:np.array(a)*(1-w)+np.array(b)*w; o={}
    for n in TOR: o[n]=rot(mix(MG['off'][n],ML['off'][n]),q['th'])
    hc=rot(mix(MG['hc'],ML['hc']),q['th'])
    for n in HD: o[n]=hc+rot(mix(MG['hoff'][n],ML['hoff'][n]),q['ha'])
    for k,ns in CHAINS.items():
        a,b=MG['ch'][k],ML['ch'][k]; p=hc+rot(mix(MG['er'],ML['er']),q['ha']) if k=='ear' else rot(mix(a['at'],b['at']),q['th']); o[ns[0]]=p; l=mix(a['l'],b['l'])
        for i,n in enumerate(ns[1:]): p=p+l[i]*np.array([np.cos(q[k][i]*D2R),np.sin(q[k][i]*D2R)]); o[n]=p
    return o
def params(M): return dict(th=M['th'],ha=M['ha'],**{k:list(M['ch'][k]['a']) for k in CHAINS})
def dense(P):
    """more points along each limb, so it turns as a stick and does not melt"""
    o={n:np.array(P[n],float) for n in TOR+HD}
    for k,ns in CHAINS.items():
        for i,(a,b) in enumerate(zip(ns,ns[1:])):
            for j,u in enumerate((0,1/3,2/3) if k!='ear' else (0,.5)): o[f'{k}{i}{j}']=np.array(P[a],float)*(1-u)+np.array(P[b],float)*u
        o[k+'z']=np.array(P[ns[-1]],float)
    # the paw goes on a little past its joint
    for k in 'hkfe': o[k+'y']=o[k+'z']+(o[k+'z']-o[k+'12'])*.45
    return o
def bend(p,src,dst,al=1.25,st=4):
    ns=list(src); h,w=p.shape[:2]; y,x=np.mgrid[0:h:st,0:w:st].astype(np.float32); V=np.stack([x.ravel(),y.ravel()],1); D=np.array([dst[n] for n in ns],np.float32); S=np.array([src[n] for n in ns],np.float32)
    d2=((V[:,None]-D[None])**2).sum(-1)+1; W=1/d2**al; W/=W.sum(1,keepdims=True); pc=W@D; qc=W@S; ph=D[None]-pc[:,None]; qh=S[None]-qc[:,None]
    c=(W*(ph*qh).sum(-1)).sum(1); s=(W*(ph[...,0]*qh[...,1]-ph[...,1]*qh[...,0])).sum(1); n=np.sqrt(c*c+s*s)+1e-9; c/=n; s/=n; r=V-pc
    X=r[:,0]*c-r[:,1]*s+qc[:,0]; Y=r[:,0]*s+r[:,1]*c+qc[:,1]; k=(st-1)/2
    f=lambda z:cv2.warpAffine(cv2.resize(z.reshape(x.shape).astype(np.float32),(x.shape[1]*st,x.shape[0]*st),interpolation=cv2.INTER_LINEAR)[:h,:w],np.array([[1,0,-k],[0,1,-k]],np.float32),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP,borderMode=cv2.BORDER_REPLICATE)
    return np.clip(cv2.remap(p,f(X),f(Y),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0),0,1)
