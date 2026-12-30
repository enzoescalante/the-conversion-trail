# lays the pictures of the leap on one sheet and writes where each lies and where it stands
import pickle,json,os; from leap import *
SC=.75; F=frames(); A=[]
for i in (0,8,16,24): A+=pickle.load(open(f'leap{i}.pkl','rb'))
it=[]
for (ph,t,v,w,root,src),(p2,t2,f) in zip(F,A):
    assert ph==p2 and abs(t-t2)<1e-9; im=f.astype(np.float32)/255; a=im[...,3]; ys,xs=np.where(a>.02); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1
    w2,h2=round((x1-x0)*SC),round((y1-y0)*SC); p=cv2.resize(im[y0:y1,x0:x1],(w2,h2),interpolation=cv2.INTER_AREA); al=p[...,3:]; c=np.where(al>1e-3,p[...,:3]/np.maximum(al,1e-3),0); q=(np.clip(np.concatenate([c,al],-1),0,1)*255+.5).astype(np.uint8)
    J=joints(v,w); h=J['hdl']+root; m=J['mth']+root; g=lambda z:int(round(float(z)))
    it.append((q,[g(x0-150-560),g(y0-150-544),int(x1-x0),int(y1-y0),g(h[0]-560),g(h[1]-544),g(v[0]-4),g(m[0]-560),g(m[1]-544),g(root[0]-400),g(root[1]-270)]))
x=y=row=W=0; pos=[]
for q,_ in it:
    h,w=q.shape[:2]
    if x+w>4090: x=0; y+=row+2; row=0
    pos.append((x,y)); x+=w+2; row=max(row,h); W=max(W,x)
H=y+row; S=np.zeros((H,W,4),np.uint8); L=[]
for (q,d),(x,y) in zip(it,pos): h,w=q.shape[:2]; S[y:y+h,x:x+w]=q; L.append([x,y,w,h]+d)
out=os.environ.get('TRAIL','.')+'/public/img/wilma13-leap.webp'; Image.fromarray(S).save(out,quality=78,method=6,alpha_quality=82); print((W,H),os.path.getsize(out)//1024,'KB',len(L)); json.dump(L,open('leapmv.json','w'),separators=(',',':'))
