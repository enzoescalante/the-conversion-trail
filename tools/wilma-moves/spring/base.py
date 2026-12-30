import json,re,numpy as np,cv2; from PIL import Image, ImageDraw
import os; R=os.environ.get('TRAIL','.')+'/'; IMG=R+'public/img/'; CW,CH,OX,GR=960,576,560,544; MID=409.5-481/2
s=open(R+'index.html').read(); i=s.index('var MV={'); j=s.index('};\n',i); MV=json.loads(s[i+7:j+1]); SH=dict(walk='wilma12-walk',down='wilma12-down',go='wilma12-down',tilt='wilma12-down',bark='wilma12-down',happy='wilma12-play',sniff='wilma12-play',bow='wilma12-play',leap='wilma12-play'); _c={}
def load(p):
    if p not in _c: a=np.asarray(Image.open(IMG+p+'.webp').convert('RGBA')).astype(np.float32)/255; a=a.copy(); a[...,:3]*=a[...,3:]; _c[p]=a
    return _c[p]
def aff(im,sx,sy,x,y): return np.clip(cv2.warpAffine(im,np.array([[sx,0,x+(sx-1)/2],[0,sy,y+(sy-1)/2]],np.float32),(CW,CH),flags=cv2.INTER_CUBIC),0,1)
def strip(k,i): f=MV[k][i]; a=load(SH[k])[f[1]:f[1]+f[3],f[0]:f[0]+f[2]]; return aff(a,f[6]/f[2],f[7]/f[3],OX+f[4],GR+f[5])
def still(k): a=load('wilma12-'+k); h,w=a.shape[:2]; return aff(a,1,1,OX-(w/2+MID),GR-h)
def onbg(p,bg=(.47,.59,.31)): return Image.fromarray((np.clip(p[...,:3]+(1-p[...,3:])*np.array(bg,np.float32),0,1)*255).astype(np.uint8))
def grid(p,pts=None,box=(60,40,960,576),z=2):
    im=onbg(p).crop(box); im=im.resize((im.width*z,im.height*z),3); d=ImageDraw.Draw(im)
    for x in range(box[0]//50*50,box[2],50): d.line(((x-box[0])*z,0,(x-box[0])*z,im.height),fill=(255,255,255) if x%100==0 else (150,180,120)); d.text(((x-box[0])*z+2,2),str(x),fill=(255,255,0))
    for y in range(box[1]//50*50,box[3],50): d.line((0,(y-box[1])*z,im.width,(y-box[1])*z),fill=(255,255,255) if y%100==0 else (150,180,120)); d.text((2,(y-box[1])*z+2),str(y),fill=(255,255,0))
    for n,(x,y) in (pts or {}).items(): X,Y=(x-box[0])*z,(y-box[1])*z; d.ellipse((X-4,Y-4,X+4,Y+4),fill=(0,255,255)); d.text((X+6,Y-6),n,fill=(0,255,255))
    return im
