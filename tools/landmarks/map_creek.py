import os
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
R=os.environ.get('TRAIL_ART','before/public/img/')
OUT=os.environ.get('TRAIL_OUT','out')
# The creek, painted into the map along the line the bridge crosses. It takes its colors from the pond that is already in the picture,
# and its brush strokes are soft noise pulled long in the direction the water runs.
def bez(a,b,c,d,t): t=t[:,None]; return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t*t*c+t**3*d
p=[np.array(q,float) for q in((772,-12),(748,120),(786,262),(752,484))]; C=bez(*p,np.linspace(0,1,1600))
def noise(shape,sx,sy,seed):
    n=gaussian_filter(np.random.default_rng(seed).standard_normal(shape),(sy,sx),mode='wrap'); return n/n.std()
S=4                                                                              # noise is drawn once at 4 dots a unit, so both sizes match
NU=300; NS=512*S
broad,fine,glint,edge=noise((NS,NU),16,90,1),noise((NS,NU),5,46,2),noise((NS,NU),3.2,60,3),noise((NS,NU),7,9,4)
def samp(z,u,y): return z[np.clip((y+12)*S,0,NS-1).astype(int),np.clip((u+1.5)/3*NU,0,NU-1).astype(int)]
def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def creek(img,k):
    H,W=img.shape[:2]; yy,xx=np.mgrid[0:H,0:W]; X=(xx+.5)/k; Y=(yy+.5)/k; cx=np.interp(Y[:,0],C[:,1],C[:,0])[:,None]
    pond=img[int(330*k):int(430*k),int(120*k):int(230*k)].reshape(-1,3); pond=pond[pond[:,2]>pond[:,0]*1.35]; lum=pond.sum(1); q=lambda a,b:pond[(lum>=np.quantile(lum,a))&(lum<=np.quantile(lum,b))].mean(0)
    deep,mid,light=q(.02,.2),q(.4,.6),q(.86,.99)
    wob=5.5*np.sin(Y/41.+.6)+2.2*np.sin(Y/17.+2); half=23.5+2.6*np.sin(Y/33.+1.4)+1.2*np.sin(Y/12.); d=X-cx-wob; u=d/half
    e=np.abs(u)+samp(edge,u,Y)*.035
    t=.5+.17*samp(broad,u,Y)+.10*samp(fine,u,Y)-.42*ss(.45,1.0,np.abs(u)); t=np.clip(t,0,1)[...,None]
    w=np.where(t<.5,deep+(mid-deep)*t*2,mid+(light-mid)*(t-.5)*2)
    g=ss(1.25,2.3,samp(glint,u,Y))*(1-ss(.55,.9,np.abs(u))); w=w+(np.array([.86,.93,.95])-w)*(.5*g)[...,None]
    out=img*(1-.34*np.clip(1-np.abs(e-1.06)/.30,0,1)[...,None])                  # the bank falls into shade
    lip=np.clip(1-np.abs(e-1.05)/.085,0,1)*(.55+.2*samp(edge,u*1.3,Y)); lip=np.clip(lip,0,.8)[...,None]; out=out*(1-lip)+np.array([.50,.41,.22])*lip
    a=(1-ss(.955,1.03,e))[...,None]; return out*(1-a)+w*a
for f,k,q,n in((R+'map.webp',1,86,'map.webp'),(R+'2x/map.webp',2,86,'map-creek.webp')):
    a=np.asarray(Image.open(f).convert('RGB')).astype(np.float32)/255; o=creek(a,a.shape[1]/1100); Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8)).save(os.path.join(OUT,n),quality=q,method=6)
