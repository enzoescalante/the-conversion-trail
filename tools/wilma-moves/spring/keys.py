from skin import *
GP,LP=params(MG),params(ML)
def key(base,w,**kw): q={k:(list(v) if isinstance(v,list) else v) for k,v in base.items()}; q.update(kw); q['w']=w; return q
K=[('gather',key(GP,0)),
 ('rear',key(GP,0,th=-44,ha=6,f=[62,112],e=[48,100],h=[120,20],k=[105,35],t=[120,135,150],ear=[112])),
 ('push',key(LP,1,th=-42,ha=-4,f=[14,62],e=[0,48],h=[114,99],k=[106,92],t=[165,195,220],ear=[165])),
 ('rise',key(LP,1,th=-30,ha=2,f=[-6,22],e=[-14,12],h=[143,136],k=[138,132],t=[190,215,240],ear=[180])),
 ('top',key(LP,1,th=-15)),
 ('fall',key(LP,1,th=0,ha=24,f=[34,44],e=[24,36],h=[136,152],k=[128,146],t=[196,228,262],ear=[186])),
 ('touch',key(GP,0,th=-6,ha=30,f=[74,58],e=[64,52],h=[98,96],k=[84,84],t=[164,190,212],ear=[136])),
 ('hind',key(GP,0,th=-14,ha=28,f=[108,52],e=[101,58],h=[94,46],k=[79,54],t=[150,168,188],ear=[108])),
 ('soak',key(GP,0,th=-22,ha=30,f=[116,45],e=[110,52],h=[114,25],k=[99,40],t=[132,147,173],ear=[92]))]
O=np.array([150,150.]); big=lambda im,dx=150,dy=150:cv2.copyMakeBorder(im,dy,60,dx,150,cv2.BORDER_CONSTANT,value=0)
SG=big(strip('down',9)); SL=big(still('leap')); sh=lambda P,o:{k:np.array(v,float)+o for k,v in P.items()}; PG,PL=dict(sh(G,O),_n='G',_o=O),dict(sh(L,O),_n='L',_o=O)
def draw(q,root):
    T={k:v+root for k,v in build(q).items()}; l=q["w"]>.5; return skin(SL if l else SG,PL if l else PG,T)
if __name__=='__main__':
    o=[]
    for n,q in K: im=draw(q,np.array([540,440.])); o.append(onbg(im).crop((100,60,1060,780)).resize((640,480),3)); ImageDraw.Draw(o[-1]).text((6,6),n,fill=(255,255,0))
    W=Image.new('RGB',(640*3,480*3)); [W.paste(m,(i%3*640,i//3*480)) for i,m in enumerate(o)]; W.save('keys.jpg',quality=88)
