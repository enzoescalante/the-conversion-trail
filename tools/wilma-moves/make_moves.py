# Draws every in-between picture of Wilma and packs them on three sheets, with the place of each picture.
import json,pickle; from guide import *; import sniff,leap; from PIL import Image
OUT=os.environ.get('OUT','out')+'/'
S=sd(); st,si=pic('stand'),pic('sit'); C={}
def body(k):
    """a sitting picture without its tail, cut just as the trail cuts it"""
    im=load(P9+f'wilma9-{k}.webp').copy(); cut,top=dict(sit=(126,426),tilt=(127,456),bark=(93,443),happy=(87,431))[k]; x=np.arange(im.shape[1]); r=np.clip((x-(cut-12))/16,0,1); im[top:]*=r[None,:,None]; return place(im,SIT[k],im.shape[0])
B={k:body(k) for k in SIT}
def step(a,b,ts): return [clean(between(a,b,t),a,b) if t<1 else b for t in ts]
C['tilt']=step(B['sit'],B['tilt'],(.14,.3,.5,.7,.87,1)); C['bark']=step(B['sit'],B['bark'],(.3,.65,1)); C['happy']=step(B['sit'],B['happy'],(.2,.45,.7,1))
Hd=['cb','cf','eye','nose','jaw','top','ear']; G1=[('chain',['t0','t1','t2','t3']),('rig',Hd),('lin',['rump','back','withers','belly','chest','nk','fk','ne','fe'])]
def tail(p):
    """more joints along the tail, on a smooth curve through the four, so it bends like a rope and has no elbows"""
    q=np.array([p['t0'],p['t1'],p['t2'],p['t3']],float); q=np.vstack([2*q[0]-q[1],q,2*q[3]-q[2]]); o=[]
    for i in range(1,4):
        for u in (0,1/3,2/3): a,b,c,e=q[i-1:i+3]; o.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-e)*u*u+(3*b-a-3*c+e)*u**3))
    return {f'u{i}':tuple(v) for i,v in enumerate(o+[q[4]])}
# her hind paws come forward under her: the back one to the back one, the front one to the front one
DA=dict(STAND,**tail(STAND),r1=STAND['nhk'],r2=STAND['nh'],q1=STAND['fhk'],q2=STAND['fh']); DB=dict(S1,**tail(S1),r1=S1['fhk'],r2=S1['fh'],q1=S1['nhk'],q2=S1['nh'])
G1=[('chain',[f'u{i}' for i in range(10)])]+G1[1:]+[('lin',['r1','r2','q1','q2'])]
d=[guided(st,S[1],DA,DB,G1,t)[0] for t in (.12,.28,.46,.64,.82)]
for i in range(1,9): d+= [S[i]]+([clean(between(S[i],S[i+1],.5),S[i],S[i+1])] if i>1 else [])
d+=[S[9]]+step(S[9],si,(.3,.62,.86)); C['down']=d
C['sniff']=[sniff.step(t) for t in (.1,.25,.42,.59,.75,.88)]+[pic('sniff')]
C['leap']=[guided(st,pic('leap'),leap.A,leap.L,leap.G,t)[0] for t in (.18,.38,.58,.76,.9)]
BO=at('bow',dict(t0=(240,286),t1=(192,240),t2=(200,170),t3=(284,130),rump=(228,310),back=(320,296),withers=(400,372),belly=(380,515),cb=(432,376),cf=(520,432),eye=(536,312),nose=(612,322),jaw=(590,398),top=(520,280),ear=(480,385),
 h1=(215,390),h2=(158,440),h3=(166,526),k1=(262,410),k2=(200,452),k3=(230,520),f1=(440,470),f2=(455,520),f3=(612,530),e1=(520,470),e2=(560,500),e3=(640,512)))
C['bow']=[guided(st,pic('bow'),leap.A,BO,[('leg' if g[0]=='chain' and g[1][0]!='t0' else g[0],g[1]) for g in leap.G],t)[0] for t in (.12,.28,.46,.64,.82)]+[pic('bow')]
def ground(f,g=541,y0=470):
    """no paw below the trail: where one reaches under it, that leg is taken in a little, column by column"""
    a=f[...,3]>.4; b=np.where(a.any(0),CH-1-a[::-1].argmax(0),0); e=np.maximum(b-g,0).astype(np.float32); e=cv2.GaussianBlur(cv2.dilate(e[None],np.ones((1,31))),(0,0),7)[0]
    x,y=np.meshgrid(np.arange(CW,dtype=np.float32),np.arange(CH,dtype=np.float32)); k=(g+e-y0)/(g-y0); return np.clip(cv2.remap(f,x,np.where(y>y0,y0+(y-y0)*k,y).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0),0,1)
for k in ('bow','sniff','down'): C[k]=[ground(f) for f in C[k]]
C['leap'][:2]=[ground(f) for f in C['leap'][:2]]      # the first two are drawn before she is off the ground
C['go']=step(st,wk(7),(.25,.72))
W=[wk(i) for i in range(14)]; w=[]
for i in range(14): w+=[W[i],clean(between(W[i],W[(i+1)%14],.5),W[i],W[(i+1)%14])]
C['walk']=w; pickle.dump({k:[(np.clip(f,0,1)*255+.5).astype(np.uint8) for f in v] for k,v in C.items()},open(OUT+'clips.pkl','wb'))
for k,v in C.items():
    n=7 if k in('down','walk') else len(v); im=[onbg(f)[60:560,60:760] for f in v]; im+=[im[0]*0]*((-len(im))%n); Image.fromarray(np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)])).resize((n*270,len(im)//n*193)).save(OUT+f'c_{k}.png')
print({k:len(v) for k,v in C.items()})
