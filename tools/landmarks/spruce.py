# A blue-green spruce, painted bough by bough: short needle strokes laid from the lowest tier up, light from the upper left like the other lawn trees.
import os,sys,math,random
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from scipy.ndimage import gaussian_filter
O=os.environ.get('OUT','out'); S=2; W,H=520*S,860*S; rnd=random.Random(12)
PAL=['#1d3529','#264735','#335c40','#46744a','#648f54','#93b05f','#c6cc7a']
P=[tuple(int(h[i:i+2],16) for i in(1,3,5)) for h in PAL]
def col(v):
    v=max(0,min(len(P)-1.001,v*(len(P)-1))); i=int(v); f=v-i; return tuple(round(P[i][k]*(1-f)+P[i+1][k]*f) for k in range(3))+(255,)
im=Image.new('RGBA',(W,H),(29,58,44,0)); d=ImageDraw.Draw(im); cx=W/2; base=H-10*S; top=16*S
# trunk
for i in range(260):
    x=cx+rnd.uniform(-15,15)*S; y0=rnd.uniform(H*.80,H*.95); u=(x-cx)/(15*S); v=.62-.34*u+rnd.uniform(-.14,.14); c=tuple(int(a+(b-a)*max(0,min(1,v))) for a,b in zip((58,34,18),(176,122,74)))
    d.line([(x,y0),(x+rnd.uniform(-2,2)*S,min(base,y0+rnd.uniform(40,120)*S))],fill=c+(255,),width=round(rnd.uniform(2,4.5)*S))
for s in(-1,1):
    for k in range(5): d.line([(cx+s*(8+k*2)*S,base-(30-k*4)*S),(cx+s*(16+k*4)*S,base)],fill=(92,58,32,255) if s>0 else (150,102,60,255),width=4*S)
def stroke(x,y,a,l,w,c):
    ca,sa=math.cos(a),math.sin(a); d.polygon([(x-sa*w*.3,y+ca*w*.3),(x+ca*l*.45-sa*w,y+sa*l*.45+ca*w),(x+ca*l,y+sa*l),(x+ca*l*.45+sa*w,y+sa*l*.45-ca*w),(x+sa*w*.3,y-ca*w*.3)],fill=c)
N=14; tiers=[]
for t in range(N):
    q=t/(N-1); y=top+34*S+(H*.80-top-34*S)*q**1.06; r=(14+232*q**.92)*S; tiers.append((q,y,r))
for q,y,r in reversed(tiers):
    nb=5+int(9*q)
    for back in(1,0):
        bs=[]
        for b in range(nb+(2 if back else 0)):
            u=-1+2*(b+.5)/(nb+(2 if back else 0))+rnd.uniform(-.09,.09); bs.append(max(-1,min(1,u)))
        bs.sort(key=lambda u:-abs(u))
        for u in bs:
            L=r*(abs(u)**.72)*rnd.uniform(.86,1.1)*(1 if not back else .92); sgn=1 if u>=0 else -1; drop=r*(.34+.24*(1-abs(u)))*rnd.uniform(.85,1.1); n=int(18+40*q*(.5+abs(u)*.7))
            y0=y-(10*S if back else 0)
            for i in range(n*3):
                k=(i/(n*3))**.8; bx=cx+sgn*L*k; by=y0+drop*(k**1.35)-r*.10*max(0,k-.72)/.28*(.6+.4*abs(u)); layer=i%3
                spread=(.20-.10*k)*r*.55+5*S; ox=rnd.uniform(-1,1)*spread*.55; oy=rnd.uniform(-.25,1)*spread*(1.0 if layer==0 else .62 if layer==1 else .22)
                a=math.pi/2-sgn*(.35+.75*k)+rnd.uniform(-.35,.35); l=rnd.uniform(15,28)*S*(.62+.5*q); w=rnd.uniform(2.5,4.3)*S*(.7+.4*q)
                lit=.50-.24*(bx-cx)/(r+1)+(.20 if layer==2 else 0)-(.24 if layer==0 else 0)-.36*max(0,oy)/spread-(.26 if back else 0)+.10*k+rnd.uniform(-.09,.09)
                if layer==0: stroke(bx+ox,by+oy,a,l*1.2,w*1.4,col(lit))
                else: stroke(bx+ox,by+oy,a,l,w,col(lit+.03))
# the leader
for i in range(60):
    k=i/60; y=top+k*60*S; s=1 if i%2 else -1; stroke(cx,y,math.pi/2-s*(.9-.3*k),(5+15*k)*S,1.8*S,col(.5-.15*s+rnd.uniform(-.1,.1)))
d.line([(cx,top-6*S),(cx,top+26*S)],fill=col(.35),width=3*S)
a=np.asarray(im).astype(np.float32)/255; al=a[...,3]; c=a[...,:3]*al[...,None]
B=gaussian_filter(al,1.7); c=np.stack([gaussian_filter(c[...,i],1.7) for i in range(3)],-1)/np.maximum(B,1e-3)[...,None]
from scipy.ndimage import median_filter
c=np.stack([median_filter(c[...,i],5) for i in range(3)],-1)
yy=np.mgrid[0:H,0:W][0]/H; c=c*(1.05-.20*yy[...,None]); n=gaussian_filter(np.random.default_rng(2).standard_normal(al.shape),1.6); c*=1+.045*(n/n.std())[...,None]
o=Image.fromarray((np.clip(np.dstack([c,B]),0,1)*255+.5).astype(np.uint8),'RGBA').resize((W//S,H//S),Image.LANCZOS); o=o.crop(o.getbbox()); o.save(O+'/tree9@2.png'); print(o.size)
