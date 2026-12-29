"""Puts the same harness on Wilma in the start page's painting. Reads TRAIL_IMG/hero3.webp and TRAIL_IMG/2x/hero3.webp (in the history of this repository), writes hero4.webp
beside each. Run it after make_moves.py, because harness.py reads her moves when it starts:   python hero-harness.py"""
import harness as H,numpy as np,cv2; from PIL import Image
R=H.I; x0,y0,w,h=4,170,500,582   # the part of the mirrored painting she sits in; harness.py works on her facing right
load=lambda f:np.asarray(Image.open(R+f).convert('RGB'))[:,::-1].astype(np.float32); one=load('hero3.webp'); two=load('2x/hero3.webp'); c=one[y0:y0+h,x0:x0+w]
# her outline: dark and hardly any color, then the collar
m=np.full((h,w),cv2.GC_PR_BGD,np.uint8); lum=c.mean(2); sat=c.max(2)-c.min(2); m[(lum<105)&(sat<30)]=cv2.GC_PR_FGD; m[(lum<85)&(sat<16)]=cv2.GC_FGD; m[(sat>70)&(lum>110)]=cv2.GC_PR_BGD
cv2.grabCut(cv2.cvtColor(c.astype(np.uint8),cv2.COLOR_RGB2BGR),m,None,np.zeros((1,65)),np.zeros((1,65)),6,cv2.GC_INIT_WITH_MASK); f=((m==1)|(m==3)).astype(np.uint8)
f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((25,25))); n,l,s,_=cv2.connectedComponentsWithStats(f); f=cv2.morphologyEx((l==1+np.argmax(s[1:,4])).astype(np.uint8),cv2.MORPH_OPEN,np.ones((7,7)))
r,g,b=[c[...,i] for i in range(3)]; yy,xx=np.mgrid[0:h,0:w]; f|=((r>140)&(r-g>45)&(r-b>45)&(yy>140)&(yy<222)&(xx>236)&(xx<372)).astype(np.uint8); f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,np.ones((15,15)))
k=('S','hero'); a=np.dstack([c,cv2.GaussianBlur(f*255.,(0,0),.8)]).astype(np.float32); H.FR[k]=a; H.P[k]=H.even(H.raw(k))
out,ref,p=H.put(a,k,two[2*y0:2*(y0+h),2*x0:2*(x0+w)]); o=out[p:p+2*h,p:p+2*w]; q=ref[p:p+2*h,p:p+2*w]
# only where the harness lies does the painting change
d=(abs(o[...,:3]-q[...,:3]).max(2)>1.5)|(o[...,3]-q[...,3]>3); m=cv2.GaussianBlur(cv2.dilate(d.astype(np.float32),np.ones((3,3))),(0,0),.8); al=(o[...,3]/255*m)[...,None]
t=two.copy(); s=t[2*y0:2*(y0+h),2*x0:2*(x0+w)]; s[:]=s*(1-al)+o[...,:3]*al; T=Image.fromarray(t[:,::-1].clip(0,255).round().astype(np.uint8)); T.save(R+'2x/hero4.webp',quality=84,method=6)
full=np.zeros(one.shape[:2],np.float32); full[y0:y0+h,x0:x0+w]=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA); full=full[:,::-1][...,None]
O=np.asarray(T.resize((one.shape[1],one.shape[0]),Image.LANCZOS))*full+one[:,::-1]*(1-full); Image.fromarray(O.clip(0,255).round().astype(np.uint8)).save(R+'hero4.webp',quality=88,method=6)
