# Her leap, drawn from two pictures of her: gathered on her haunches and at full stretch.
import sys
from keys import *
from scipy.interpolate import PchipInterpolator as Pc
KD=dict(K); FL=lambda q:np.concatenate([[q['th'],q['ha'],q['w']],q['t'],q['h'],q['k'],q['f'],q['e'],q["ear"][:1]]).astype(float)
def UN(v): return dict(th=v[0],ha=v[1],w=v[2],t=v[3:6],h=v[6:8],k=v[8:10],f=v[10:12],e=v[12:14],ear=v[14:15])
def fix(a,ref):
    """the short way round for every angle"""
    a=a.copy(); i=np.r_[0:2,3:15]; a[i]=ref[i]+(a[i]-ref[i]+180)%360-180; return a
def track(ks):
    v=[FL(KD[n]) for n,_ in ks]
    for i in range(1,len(v)): v[i]=fix(v[i],v[i-1])
    return Pc([t for _,t in ks],np.array(v))
UP=track([('gather',0),('rear',.5),('push',1.13),('rise',1.8)]); KD['off']=UN(UP(1)); AIR=track([('rear',-.35),('off',0),('rise',.27),('top',.52),('fall',.78),('touch',1),('hind',1.12)]); DN=track([('fall',-1),('touch',0),('hind',.2),('soak',.45),('gather',1)])
def smooth(u): u=np.clip(u,0,1); return u*u*(3-2*u)
toe=lambda P,l:P[l+'2']+1.28*(P[l+'3']-P[l+'2'])
TOEH,TOEF=toe({k:np.array(v,float) for k,v in G.items()},'h'),toe({k:np.array(v,float) for k,v in G.items()},'f')
def raw(q,root,src):
    T={k:v+root for k,v in build(q).items()}; return skin(SL if src else SG,PL if src else PG,T)
def picture(v,w,root,src): q=UN(v); q['w']=w; return raw(q,root,src)
def joints(v,w): q=UN(v); q['w']=w; return build(q)
NU,NA,ND=9,16,9
def frames():
    o=[]; mixu=lambda t:float(smooth((t-.2)/.7)); mixa=lambda u:float(1-smooth((u-.72)/.28))
    r0=None
    for i in range(1,NU+1):       # her hind toes stay where they push
        t=i/NU; v,w=UP(t),mixu(t); J=joints(v,w); root=TOEH-toe(J,'h'); root[1]=min(root[1],TOEH[1]-toe(J,'k')[1]-0); o.append(('up',t,v,w,root,int(t>.56)))
    ru=o[-1][4]; J=joints(DN(0),0); rd=TOEF-toe(J,'f')
    for i in range(1,NA+1): u=i/(NA+1); v,w=AIR(u),mixa(u); o.append(('air',u,v,w,ru+(rd-ru)*u,int(u<.9)))
    for i in range(0,ND): t=i/ND; v=DN(t); o.append(('dn',t,v,0.,TOEF-toe(joints(v,0),'f'),0))
    return o
if __name__=='__main__':
    import pickle; F=frames(); out=[]
    if len(sys.argv)>1: F=F[int(sys.argv[1]):int(sys.argv[2])]
    for ph,t,v,w,root,src in F: out.append((ph,t,(np.clip(picture(v,w,root+O,src),0,1)*255+.5).astype(np.uint8)))
    pickle.dump(out,open('leap%s.pkl'%(sys.argv[1] if len(sys.argv)>1 else ''),'wb')); print(len(out),[(a,round(t,2),round(w,2),np.round(r).tolist()) for a,t,_,w,r,_s in F])
    ims=[onbg(f.astype(np.float32)/255) for _,_,f in out]; W,H=ims[0].size; n=6; m=-(-len(ims)//n); S=Image.new('RGB',(n*W//3,m*H//3))
    for i,im in enumerate(ims): d=ImageDraw.Draw(im); d.line((0,150+541,W,150+541),fill=(230,220,170)); d.text((8,8),f'{out[i][0]} {out[i][1]:.2f}',fill=(255,255,0),font_size=36); S.paste(im.resize((W//3,H//3),3),(i%n*(W//3),i//n*(H//3)))
    S.save('leap_%s.jpg'%(sys.argv[1] if len(sys.argv)>1 else ''),quality=88); print(S.size)
