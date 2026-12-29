# Standing to nose down. The far front leg and the tag are lifted off first and carried on their own, so the head can pass in front of them.
from guide import *
def poly(pts,soft=1.2):
    m=np.zeros((CH,CW),np.uint8); cv2.fillPoly(m,[np.array(pts,np.int32)],255); return cv2.GaussianBlur(m.astype(np.float32)/255,(0,0),soft)[...,None]
def fill(p,m):
    """paint over m from what is around it, clear edge included"""
    k=(m[...,0]>.05).astype(np.uint8)*255; q=(np.clip(p,0,1)*255).astype(np.uint8); a=cv2.inpaint(q[...,:3].copy(),k,5,cv2.INPAINT_TELEA); b=cv2.inpaint(q[...,3].copy(),k,5,cv2.INPAINT_TELEA); f=np.dstack([a,b]).astype(np.float32)/255; return p*(1-m)+f*m
def over(a,b): return a+b*(1-a[...,3:])
def disc(c,r): y,x=np.mgrid[0:CH,0:CW]; return np.clip((r-np.hypot(x-c[0],y-c[1]))/1.5+.5,0,1)[...,None].astype(np.float32)
A0,B0=pic('stand'),pic('sniff')
TA,TB=at('stand',[(560.5,295)])[0],at('sniff',[(511,472)])[0]
tag=A0*disc(TA,15.2); A=fill(A0,disc(TA,20)); B=fill(B0,disc(TB,20.2))
LA=poly(at('stand',[(483,408),(500,385),(528,372),(545,372),(560,470),(570,540),(504,540),(502,506),(490,488)])); LB=poly(at('sniff',[(430,430),(494,438),(520,478),(556,505),(580,535),(520,540),(490,505),(462,470)]))
legA,legB=A*LA,B*LB
# what the leg covered: the body carries on a little under it, the rest is air
bodyA=A*(1-poly(at('stand',[(484,420),(505,398),(560,378),(575,470),(575,545),(503,545),(501,506),(489,488)]))); bodyB=B*(1-poly(at('sniff',[(440,447),(497,447),(520,482),(551,503),(580,535),(520,545),(470,520)])))
H=['cb','cf','eye','nose','jaw','top','ear']
G=[('chain',['t0','t1','t2','t3']),('rig',H),('lin',['rump','back','withers','belly','nk','ne','nh','fh','nhk','fhk','nkn','br'])]
PA=at('stand',dict(a=(512,390),b=(512,455),c=(520,500),d=(545,520))); PB=at('sniff',dict(a=(470,440),b=(497,478),c=(518,505),d=(545,522)))
def step(t):
    b,_,_=guided(bodyA,bodyB,STAND,SNIFF,G,t); l,_,_=guided(legA,legB,PA,PB,[('chain',['a','b','c','d'])],t)
    # the tag hangs from the low end of the collar
    ca=rig([STAND[k] for k in H],[SNIFF[k] for k in H],t)[1]; oa,ob=np.array(TA)-STAND['cf'],np.array(TB)-SNIFF['cf']; p=ca+oa*(1-t)+ob*t-np.array(TA)
    tg=cv2.warpAffine(tag,np.float32([[1,0,p[0]],[0,1,p[1]]]),(CW,CH)); return over(tg,over(b,l))
