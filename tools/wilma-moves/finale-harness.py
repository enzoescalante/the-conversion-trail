"""Puts the same harness on Wilma in the ending's painting, where she faces us. Reads TRAIL_IMG/finale2.webp and TRAIL_IMG/2x/finale2.webp (in the history of this repository),
writes finale3.webp beside each. Run it after make_moves.py, because harness.py reads her moves when it starts:   python finale-harness.py"""
import harness as H,numpy as np,cv2; from PIL import Image,ImageDraw,ImageFilter
R=H.I; X,Y,W2,H2=889,558,765,723; W,G=1530,1446; Z=W/1110   # the part of the large painting she sits in, worked on at twice its size; points below are on a 1110 wide grid
two=np.asarray(Image.open(R+'2x/finale2.webp').convert('RGB')).astype(np.float32); one=np.asarray(Image.open(R+'finale2.webp').convert('RGB')).astype(np.float32)
c=cv2.resize(two[Y:Y+H2,X:X+W2],(W,G),interpolation=cv2.INTER_CUBIC).clip(0,255); H.rs=np.random.RandomState(5); S=lambda p:[tuple(np.array(q,float)*Z) for q in p]
def mask(fn): im=Image.new('L',(W,G),0); fn(ImageDraw.Draw(im)); return np.asarray(im.filter(ImageFilter.GaussianBlur(.9))).astype(np.float32)/255
poly=lambda p:mask(lambda q:q.polygon(S(p),fill=255)); line=lambda p,w:mask(lambda q:q.line(S(p),fill=255,width=int(round(w*Z)),joint='curve'))
# her body: a hand-placed outline, then the fur's own edge
o=poly([(520,120),(700,275),(860,215),(900,290),(918,400),(890,560),(840,640),(640,700),(500,760),(380,800),(300,700),(150,640),(215,530),(300,395),(420,270),(480,180)])>.5
m=np.full((G,W),cv2.GC_BGD,np.uint8); m[cv2.dilate(o.astype(np.uint8),np.ones((61,61)))>0]=cv2.GC_PR_BGD; m[o]=cv2.GC_PR_FGD; m[cv2.erode(o.astype(np.uint8),np.ones((71,71)))>0]=cv2.GC_FGD
cv2.grabCut(cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_RGB2BGR),m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); al=((m==1)|(m==3)).astype(np.uint8); al=cv2.morphologyEx(al,cv2.MORPH_CLOSE,np.ones((25,25)))
al=cv2.GaussianBlur(np.maximum(al,(poly([(478,190),(424,262),(368,320),(318,380),(276,440),(232,520),(420,560),(560,300)])>.5)).astype(np.float32),(0,0),2.2)   # with the sunlit hairs along her back
r,g,b=[c[...,i] for i in range(3)]; yy,xx=np.mgrid[0:G,0:W]/np.float32(Z); keep=((r>125)&(r-g>55)&(r-b>55)&(yy<300)&(yy>90)&(xx>470)).astype(np.float32); keep=np.maximum(cv2.morphologyEx(keep,cv2.MORPH_CLOSE,np.ones((15,15))),mask(lambda q:q.ellipse([*S([(736,302)])[0],*S([(829,396)])[0]],fill=255)))
lum=cv2.GaussianBlur(c.mean(2),(0,0),16); lit=np.clip(.64+.0040*lum,.6,1.06)*np.array([1.03,.98,.9],np.float32)[:,None,None]; L=np.zeros((G,W,4),np.float32)
def cloth(m,col,edge=9,depth=.42):
    global L; L=H.over(L,H.paint(m,col,edge=edge,depth=depth))
def pipe(p,w,o=.85,col=H.CREAM):
    global L; m=line(p,w)*o; L=H.over(L,np.dstack([np.ones((G,W,3),np.float32)*np.array(col,np.float32),m*255*(L[...,3]>40)]))
def band(p,w): p=H.cat(p); t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]; q=np.c_[-t[:,1],t[:,0]]; w=np.interp(np.linspace(0,1,len(p)),np.linspace(0,1,len(np.atleast_1d(w))),np.atleast_1d(w))[:,None]; return p,q,w,np.vstack([p+q*w/2,(p-q*w/2)[::-1]])
# the girth strap, behind her foreleg
p,q,w,B=band([(335,400),(378,490),(425,575),(480,668)],50); cloth(poly(B),H.RED); pipe(p+q*15,4); pipe(p-q*15,4)
en=cv2.GaussianBlur(line([(455,560),(500,720)],70),(0,0),26); L[...,:3]*=(1-.6*en.clip(0,1))[...,None]; leg=cv2.GaussianBlur(poly([(452,560),(478,640),(494,760),(700,760),(700,500),(520,500)]),(0,0),1.5); L[...,3]*=1-leg
i=int(len(p)*.36); t=p[i+1]-p[i]; t/=np.hypot(*t); n=np.array([-t[1],t[0]]); sq=lambda a,b_:[p[i]+n*x+t*y for x,y in [(-a,-b_),(a,-b_),(a,b_),(-a,b_)]]; cloth(poly(sq(31,30)),(66,68,76),edge=6,depth=.6); cloth(poly(sq(19,10)),(112,115,125),edge=4)
# the chest strap, under her tag
p,q,w,B=band([(395,318),(470,392),(590,446),(720,466),(840,450),(945,405)],[56,62,66,62,54]); cloth(poly(B),H.RED); pipe(p+q*(w/2-11),4.2); pipe(p-q*(w/2-11),4.2)
# the back panel along her back
P,q,_,_=band([(462,205),(425,262),(372,318),(322,378),(280,440),(250,492)],1); u=np.linspace(.03,.97,len(P)); th=(104*np.sin(u*np.pi)**.42)[:,None]; q=-q if q[len(q)//2][0]<0 else q
cloth(poly(np.vstack([P-q*26,(P+q*th)[::-1]])),H.RED,edge=16,depth=.36); pipe((P+q*(th-10))[4:-4],4)
la=L[...,3]/255*np.clip(al*1.2-.1,0,1)*(1-keep.clip(0,1)); sh=np.roll(cv2.GaussianBlur(la,(0,0),9),7,0); base=c*(1-.45*np.clip(sh-la*.3,0,1)*al)[...,None]; out=L[...,:3]*lit.transpose(1,2,0)*la[...,None]+base*(1-la[...,None]); out=np.dstack([out,np.full((G,W),255,np.float32)])
# a few of her sunlit hairs over the panel's edge, then the handle, the ring and the paw
k=[int(len(P)*f) for f in (.24,.31,.47,.63,.70)]; hp=H.cat([P[k[0]]+q[k[0]]*14,P[k[1]]-q[k[1]]*18,P[k[2]]-q[k[2]]*30,P[k[3]]-q[k[3]]*18,P[k[4]]+q[k[4]]*14])
T=H.paint(line(hp,17),H.DEEP,edge=6,depth=.5); T=H.over(T,np.dstack([np.ones((G,W,3),np.float32)*np.array((236,140,112),np.float32),line(hp,3.4)*190])); z=P[int(len(P)*.86)]-q[int(len(P)*.86)]*8
T=H.over(T,H.paint(mask(lambda d:d.ellipse([*S([z-17])[0],*S([z+17])[0]],outline=255,width=int(7*Z))),(224,214,200),edge=3,depth=.7)); i=int(len(P)*.47); pc=P[i]+q[i]*52; up=-q[i]; tt=np.array([-up[1],up[0]])
T=H.over(T,H.paint(mask(lambda d:d.ellipse([*S([pc-30])[0],*S([pc+30])[0]],fill=255)),H.CREAM,edge=5,depth=.25))
def paw(d):
    for x,y,s in [(0,-7,12.4),(-15,6,6),(-5.8,16,6.2),(5.8,16,6.2),(15,6,6)]: v=pc+tt*x+up*y; d.ellipse([*S([v-s])[0],*S([v+s])[0]],fill=255)
T=H.over(T,np.dstack([np.ones((G,W,3),np.float32)*np.array(H.DEEP,np.float32),mask(paw)*245])); out=H.over(out,T)[...,:3].clip(0,255)
# only where the harness lies does the painting change
d=(abs(out-c).max(2)>2).astype(np.float32); d=cv2.GaussianBlur(cv2.dilate(d,np.ones((3,3))),(0,0),1.2); d2=cv2.resize(d,(W2,H2),interpolation=cv2.INTER_AREA)[...,None]; t=two.copy(); s=t[Y:Y+H2,X:X+W2]; s[:]=s*(1-d2)+cv2.resize(out.astype(np.float32),(W2,H2),interpolation=cv2.INTER_AREA)*d2
I2=Image.fromarray(t.round().clip(0,255).astype(np.uint8)); I2.save(R+'2x/finale3.webp',quality=84,method=6); f=np.zeros(t.shape[:2],np.float32); f[Y:Y+H2,X:X+W2]=d2[...,0]; f=cv2.resize(f,(one.shape[1],one.shape[0]),interpolation=cv2.INTER_AREA)[...,None]
Image.fromarray((np.asarray(I2.resize((one.shape[1],one.shape[0]),Image.LANCZOS))*f+one*(1-f)).round().clip(0,255).astype(np.uint8)).save(R+'finale3.webp',quality=88,method=6)
