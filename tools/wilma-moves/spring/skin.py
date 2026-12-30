from pose2 import *
# every pixel goes with the bones nearest to it: a limb turns as a stick, and only the joint itself bends
def curve(P,ns,n):
    q=np.array([P[k] for k in ns],float); q=np.vstack([2*q[0]-q[1],q,2*q[-1]-q[-2]]); o=[]
    for i in range(1,len(q)-2):
        for u in np.arange(n)/n: a,b,c,e=q[i-1:i+3]; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-e)*u*u+(3*b-a-3*c+e)*u**3))
    return o+[q[-2]]
def bones(P):
    """name: (from, to, radius)"""
    P={k:np.array(v,float) for k,v in P.items() if k[0]!='_'}; b={}
    b['spine1']=(P['rump']*.6+P['belly']*.0+P['back']*.4+np.array([0,0]),(P['back']+P['withers']+P['belly']*2)/4,0); 
    c=(P['back']+P['withers']+P['belly']+P['chest'])/4
    b['hips']=(P['rump'],(P['back']+P['belly'])/2,38); b['chest']=((P['back']+P['belly'])/2,(P['tag']+P['withers'])/2,48); del b['spine1']
    b['neck']=((P['withers']+P['chest'])/2,(P['cb']+P['cf'])/2,30); b['skull']=((P['cb']+P['cf'])/2*.35+P['top']*.65,P['nose']*.75+P['jaw']*.25,38)
    b['ear']=(P['er'],P['et'],15)
    for i,(p,q) in enumerate(zip(*(lambda c:(c,c[1:]))(curve(P,CH['t'],3)))): b[f't{i}']=(p,q,9)
    for k,r in (('h',26),('k',20),('f',18),('e',15)):
        a,m,z=(P[n] for n in CH[k]); b[k+'0']=(a,m,r); b[k+'1']=(m,m+(z-m)*1.28,10)
    return b
TB=['hips','chest']
LAY=[('tail',lambda n:n[0]=='t',['hips']),('k',lambda n:n[0]=='k',TB),('e',lambda n:n[0]=='e' and n!='ear',TB),('body',None,None),('h',lambda n:n[0]=='h' and n!='hips',TB),('f',lambda n:n[0]=='f',TB),('head',lambda n:n in('neck','skull','ear'),['chest'])]
def dist(a,b,r,x,y):
    v=b-a; l=np.hypot(*v)+1e-6; v=v/l; s=(x-a[0])*v[0]+(y-a[1])*v[1]; t=-(x-a[0])*v[1]+(y-a[1])*v[0]; e=np.clip(s,0,l); return np.hypot(s-e,t),s,t,e,v,l
REACH=dict(tail=16,k=15,e=14,h=17,f=16,head=60)
_m={}
# where one leg ends and the other begins, drawn by hand on the two pictures (near leg, far leg)
CUT=dict(G=[('f','e',[(525,360),(517,400),(512,470),(518,500),(531,511),(541,527),(560,548)]),('h','k',[(392,340),(388,390),(360,440),(352,478),(366,497),(378,512),(400,517),(440,522)])],
 L=[('f','e',[(500,386),(540,391),(610,397),(650,405),(700,418),(745,423)]),('h','k',[(40,514),(88,500),(118,489),(142,471),(165,464),(215,465),(300,436)])])
def split(own,ns,S,x,y):
    for near,far,pl in CUT[S['_n']]:
        pl=np.array(pl,float)+S['_o']; best=np.full(x.shape,1e9); side=np.zeros(x.shape)
        for a,b in zip(pl,pl[1:]):
            d,s,t,e,v,l=dist(a,b,0,x,y); k=d<best-1e-4; best[k]=d[k]; side[k]=np.sign(t[k])
        z=S[near+'3']; i,j=int(z[1]),int(z[0]); sg=side[i,j]
        for q in '01':
            n,f=ns.index(near+q),ns.index(far+q); own=np.where((own==f)&(side==sg),n,np.where((own==n)&(side==-sg),f,own))
    return own
def masks(S,shape,im=None):
    """which part of the picture belongs to which layer, by the nearest bone"""
    key=id(S)
    if key in _m: return _m[key]
    bs=bones(S); h,w=shape; y,x=np.mgrid[0:h,0:w].astype(np.float32); ns=list(bs); D=np.stack([dist(*bs[n],x,y)[0]-bs[n][2] for n in ns]); own=split(D.argmin(0),ns,S,x,y); m={}
    if im is not None:       # harness and tag stay on her chest, whatever her legs do
        r,g_,b_,al=[im[...,i] for i in range(4)]; red=((r>.35)&(r>g_*1.7)&(r>b_*1.7)).astype(np.uint8); red=cv2.dilate(cv2.morphologyEx(red,cv2.MORPH_OPEN,np.ones((3,3))),np.ones((11,11))); tg=np.hypot(x-S['tag'][0],y-S['tag'][1])<22; own=np.where(((red>0)|tg)&np.isin(own,[ns.index(n) for n in ('f0','f1','e0','e1')]),ns.index('chest'),own)
    for ln,f,_ in LAY:
        if ln=='body': continue
        a=np.isin(own,[i for i,n in enumerate(ns) if f(n)]).astype(np.uint8)
        if ln in 'hkfe' and im is not None:      # no loose strands along the cut
            q=(a>0)&(im[...,3]>.35); u=cv2.morphologyEx(q.astype(np.uint8),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9))); u=cv2.dilate(u,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))); a=((a>0)&((u>0)|(im[...,3]<=.35)&(cv2.dilate(u,np.ones((5,5)))>0))).astype(np.uint8)
        g=9 if ln in('h','f') else 17; tor=np.isin(own,[i for i,n in enumerate(ns) if n in('hips','chest')]+([ns.index(c) for c in {'k':['h0'],'e':['f0'],'tail':['h0','k0']}.get(ln,[])])).astype(np.uint8)
        m[ln]=cv2.GaussianBlur((a|(cv2.dilate(a,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(g,g)))&tor)).astype(np.float32),(0,0),1.2) if ln!='head' else cv2.GaussianBlur(a.astype(np.float32),(0,0),1.6)
    # the body keeps the top of every limb, so nothing opens at a joint
    low=np.zeros((h,w),np.uint8)
    for k in 'hkfe':
        a,b,r=bs[k+'0']; d,s,t,e,v,l=dist(a,b,r,x,y); low|=(np.isin(own,[ns.index(k+'0'),ns.index(k+'1')])&(s>l*(.55 if k in 'hk' else ((.06 if S['_n']=='G' else .3) if k=='f' else (.2 if S['_n']=='G' else -9))))).astype(np.uint8)
    low|=np.isin(own,[i for i,n in enumerate(ns) if n[0]=='t' and n not in('t0','t1')]).astype(np.uint8)
    m['body']=cv2.GaussianBlur((1-low).astype(np.float32),(0,0),1.6); _m[key]=m; return m
MAPS={}
def warp(im,bs,bt,use,pw=3.2,st=4,keep=None):
    h,w=im.shape[:2]; y,x=np.mgrid[0:h:st,0:w:st].astype(np.float32); x+=(st-1)/2; y+=(st-1)/2; X=np.zeros_like(x); Y=np.zeros_like(x); W=np.zeros_like(x)
    for n in use:
        a,b,r=bt[n]; c,d,_=bs[n]; u=d-c; L=np.hypot(*u)+1e-6; u=u/L; D,s,t,e,v,l=dist(a,b,r,x,y); k=L/l; D=np.maximum(D-r,0)+2+.06*D
        q=1/D**pw; s2=(e*k)+(s-e); X+=q*(c[0]+s2*u[0]-t*u[1]); Y+=q*(c[1]+s2*u[1]+t*u[0]); W+=q
    up=lambda z:cv2.resize((z/W).astype(np.float32),(x.shape[1]*st,x.shape[0]*st),interpolation=cv2.INTER_LINEAR)[:h,:w]
    mx,my=up(X),up(Y)
    if keep: MAPS[keep]=(mx,my)
    return np.clip(cv2.remap(im,mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0),0,1)
def skin(im,S,T):
    bs,bt=bones(S),bones(T); m=masks(S,im.shape[:2],im); o=np.zeros_like(im)
    for ln,f,extra in LAY:
        use=[n for n in bs if (f(n) or n in extra)] if f else [n for n in bs if (n[-1]!='1' and n not in('f0','e0')) or n[0]=='t']
        p=warp(im*m[ln][...,None],bs,bt,use,keep=ln)
        if ln!='body':
            h,w=im.shape[:2]; y,x=np.mgrid[0:h:2,0:w:2].astype(np.float32); D=np.min([dist(*bt[n],x,y)[0]-bt[n][2] for n in use],0); far=np.clip((D-REACH[ln])/6,0,1); p=p*(1-cv2.resize(far.astype(np.float32),(w,h)))[...,None]
        o=p+o*(1-p[...,3:])
    return o
