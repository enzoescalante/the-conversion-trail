# Three sheets no wider or taller than a phone's graphics chip can hold (4096). Each picture is trimmed; the list says where it lies and where it stands from her paws.
import pickle,json,numpy as np,sys,os; from PIL import Image
W=os.environ.get('OUT','out')+'/'
C=pickle.load(open(W+'clips.pkl','rb')); [C.update({k:C[k][:-1]}) for k in ('tilt','bark','happy','sniff','bow')]; OX,GR=560,544; OUT=os.environ.get('TRAIL_IMG','public/img/')
def pack(names,scale,file,q,maxw=4090,aq=80):
    it=[]
    for n in names:
        for i,f in enumerate(C[n]):
            im=f.astype(np.float32)/255
            a=im[...,3]; ys,xs=np.where(a>.02); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
            p=Image.fromarray(np.dstack([im[...,j] for j in range(4)]).__mul__(255).astype(np.uint8)[y0:y1,x0:x1],'RGBA')   # premultiplied while it is resized
            w,h=max(1,round((x1-x0)*scale)),max(1,round((y1-y0)*scale)); p=np.asarray(Image.merge('RGBA',[c.resize((w,h),Image.LANCZOS) for c in p.split()])).astype(np.float32)
            al=p[...,3:]; c=np.where(al>0,p[...,:3]*255/np.maximum(al,1),0); c=np.clip(c,0,255)
            it.append((n,i,np.dstack([c,al]).round().astype(np.uint8),(x0-OX),(y0-GR),x1-x0,y1-y0))
    x=y=row=0; pos=[]; W=0
    for t in it:
        h,w=t[2].shape[:2]
        if x+w>maxw: x=0; y+=row+2; row=0
        pos.append((x,y)); x+=w+2; row=max(row,h); W=max(W,x)
    H=y+row; S=np.zeros((H,W,4),np.uint8); m={n:[] for n in names}
    for t,(x,y) in zip(it,pos):
        h,w=t[2].shape[:2]; S[y:y+h,x:x+w]=t[2]; m[t[0]].append([x,y,w,h,int(t[3]),int(t[4]),int(t[5]),int(t[6])])
    Image.fromarray(S).save(OUT+file,quality=q,method=6,alpha_quality=aq); import os; print(file,(W,H),os.path.getsize(OUT+file)//1024,'KB'); return m
M={}
M.update(pack(['walk'],1,'wilma12-walk.webp',int(sys.argv[1]) if len(sys.argv)>1 else 78))
q=int(sys.argv[2]) if len(sys.argv)>2 else 76
M.update({k:v for k,v in pack(['down','go','tilt','bark'],.75,'wilma12-down.webp',q).items()}); M.update(pack(['happy','sniff','bow','leap'],.75,'wilma12-play.webp',q))
json.dump(M,open(W+'moves.json','w'),separators=(',',':')); print(len(json.dumps(M)))
