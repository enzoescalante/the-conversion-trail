# The other half of each backdrop: the same sky carried on (bent, so no cloud comes back the same), new buildings and a new line of trees.
# Its left edge meets the first half's right edge and its right edge meets the first half's left edge, so first, second, first ... runs on without a join.
import os,sys,math,random,numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates
R=os.environ['TRAIL_ART']; O=os.environ.get('OUT','out'); W=2688
rgb=lambda h:tuple(int(h[i:i+2],16) for i in(1,3,5))
S=os.environ.get('SKY_ART',R+'2x/')      # the first half of each sky, as it was before this change (commit c0cfbe1, public/img/2x/far.webp and far2.webp)
def load(k): return np.asarray(Image.open(S+k+'.webp').convert('RGB')).astype(np.float32)/255
def im(a): return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8))
def edges(a,b,cx,half=150):
    """over each join lay a piece of plain sky from the first half (centred on cx), so no brush stroke stops or turns back at the join"""
    p=a[:,cx-half:cx+half]; pl=np.stack([gaussian_filter(p[...,i],(14,40),mode='nearest') for i in range(3)],-1); hf=p-pl; w=np.sin(np.linspace(0,math.pi,2*half))**1.2
    for L,Rr in((a,b),(b,a)):
        j=np.concatenate([L[:,-half:],Rr[:,:half]],1); jl=np.stack([gaussian_filter(j[...,i],(14,40),mode='nearest') for i in range(3)],-1); yield L,Rr,j,jl+hf,w[None,:,None]
def sky(a,sky_y,slope,cx):
    """the first half turned round and stretched unevenly, and its clouds raised and lowered, down to sky_y; below that the colour just carries on down"""
    h=a.shape[0]; t=np.linspace(0,1,W); f=np.cumsum(np.interp(t,[0,.09,.2,.5,.8,.91,1],slope)); f=(f-f[0])/(f[-1]-f[0])*(W-1); src=(W-1)-f
    y=np.mgrid[0:h,0:W][0].astype(np.float32); win=np.sin(math.pi*t)**1.3; dy=(np.sin(t*2*math.pi*1.4+.6)*70+np.sin(t*2*math.pi*2.7)*26)*win; fy=np.clip((sky_y-y)/(sky_y*.55),0,1)
    b=np.stack([map_coordinates(a[...,i],[y+dy[None]*fy,np.broadcast_to(src,(h,W))],order=1,mode='reflect') for i in range(3)],-1); return b
def shape(fn,w,h,s=4):
    i=Image.new('RGBA',(w*s,h*s),(0,0,0,0)); d=ImageDraw.Draw(i); fn(d,s,w,h); return i.resize((w,h),Image.LANCZOS)
class D:
    def __init__(m,d,s): m.d=d; m.s=s
    def r(m,x,y,w,h,c): m.d.rectangle([x*m.s,y*m.s,(x+w)*m.s,(y+h)*m.s],fill=rgb(c)+(255,))
    def p(m,pts,c): m.d.polygon([(x*m.s,y*m.s) for x,y in pts],fill=rgb(c)+(255,))
    def e(m,x,y,rx,ry,c): m.d.ellipse([(x-rx)*m.s,(y-ry)*m.s,(x+rx)*m.s,(y+ry)*m.s],fill=rgb(c)+(255,))
def wins(q,x,y,n,dx,rows,dy,c,w=5,h=9):
    for r in range(rows):
        for i in range(n): q.r(x+i*dx,y+r*dy,w,h,c)
WALL,WALL2,ROSE,SLATE,WIN,TRIM='#d9cdbf','#c4b8b0','#b98f8c','#8f98b0','#a2a3ae','#efe6da'
def hall(d,s,w,h,wall=WALL,shade=WALL2,roof=SLATE,trim=TRIM,win=WIN):      # a county courthouse with a clock tower
    q=D(d,s); g=h; q.r(18,g-92,w-36,92,wall); q.r(w-70,g-92,52,92,shade); q.p([(8,g-92),(46,g-128),(w-46,g-128),(w-8,g-92)],roof); q.r(10,g-95,w-20,5,trim)
    wins(q,32,g-78,3,20,2,34,win); wins(q,w-82,g-78,3,20,2,34,win); c=w/2; q.p([(c-46,g-92),(c,g-124),(c+46,g-92)],trim); q.p([(c-34,g-95),(c,g-117),(c+34,g-95)],shade)
    for i in range(4): q.r(c-38+i*22.5,g-90,8,90,trim)
    q.r(c-20,g-190,40,72,wall); q.r(c+7,g-190,13,72,shade); q.r(c-24,g-194,48,5,trim); q.e(c,g-172,11,11,trim); q.e(c,g-172,8.5,8.5,'#8c8f9c'); q.r(c-.8,g-179,1.6,8,trim); q.r(c-.8,g-173,6,1.6,trim); q.r(c-12,g-150,9,20,win); q.r(c+2,g-150,9,20,win)
    q.r(c-15,g-214,30,21,wall); q.r(c+5,g-214,10,21,shade); q.r(c-9,g-210,7,15,win); q.r(c+2,g-210,7,15,win); q.p([(c-19,g-214),(c,g-250),(c+19,g-214)],roof); q.r(c-1,g-266,2,18,roof)
def church(d,s,w,h,wall='#e6dccf',shade='#cbbfb5',roof=SLATE,win=WIN):      # a white church with a steeple
    q=D(d,s); g=h; q.r(40,g-62,w-44,62,shade); q.p([(34,g-62),(52,g-96),(w-14,g-96),(w,g-62)],roof); wins(q,66,g-50,4,18,1,0,win,7,26); q.r(8,g-70,52,70,wall); q.p([(4,g-70),(34,g-104),(64,g-70)],wall); q.r(22,g-142,24,60,wall); q.r(38,g-142,8,60,shade)
    q.r(19,g-145,30,4,wall); q.r(25,g-164,18,20,wall); q.r(37,g-164,6,20,shade); q.r(30,g-160,8,14,win); q.p([(22,g-164),(34,g-232),(46,g-164)],roof); q.r(33.2,g-244,1.6,14,roof); q.r(30,g-239,8,1.6,roof); q.r(28,g-30,12,30,win); q.e(34,g-80,6,6,win)
def barn(d,s,w,h,wall='#b98078',shade='#a0706e',roof='#9b9aa8',trim='#e0d3c6'):      # a bank barn and its silos
    q=D(d,s); g=h; q.r(w-60,g-128,24,128,'#cfc6bf'); q.r(w-44,g-128,8,128,'#b4adad'); q.e(w-48,g-128,12,11,roof); q.r(w-32,g-104,20,104,'#c6bcb6'); q.e(w-22,g-104,10,9,roof)
    q.r(56,g-64,w-124,64,shade); q.p([(50,g-64),(66,g-104),(w-78,g-104),(w-62,g-64)],roof); q.p([(6,g),(6,g-60),(16,g-92),(38,g-110),(60,g-92),(70,g-60),(70,g)],wall); q.p([(2,g-58),(13,g-94),(38,g-114),(63,g-94),(74,g-58),(68,g-58),(59,g-90),(38,g-107),(17,g-90),(8,g-58)],roof); q.r(28,g-40,20,40,shade); q.r(32,g-86,12,14,trim)
def houses(d,s,w,h,cols=((WALL,ROSE),('#cbb3a8',SLATE),('#dccfc6','#a7938f'),('#c9a9a0',SLATE)),win=WIN):
    q=D(d,s); x=4; r=random.Random(3); i=0; g=h
    while x<w-40:
        ww=r.choice([38,44,52]); hh=r.choice([58,70,82]); a,b=cols[i%len(cols)]; q.r(x,g-hh,ww,hh,a)
        if i%2: q.p([(x-3,g-hh),(x+ww/2,g-hh-26),(x+ww+3,g-hh)],b)
        else: q.p([(x-3,g-hh),(x+4,g-hh-20),(x+ww-4,g-hh-20),(x+ww+3,g-hh)],b); 
        q.r(x+ww-13,g-hh-30,7,20,'#b7a29d'); wins(q,x+7,g-hh+9,3 if ww>40 else 2,14,2,26,win,6,10); x+=ww+r.choice([0,0,10]); i+=1
def georgian(d,s,w,h):      # a brick capitol with a white cupola
    wall,shade,roof,trim,win='#c9958a','#b5847f','#97879a','#f3e2cf','#e9cdb2'; q=D(d,s); g=h; q.r(10,g-66,w-20,66,shade); q.p([(4,g-66),(22,g-88),(w-22,g-88),(w-4,g-66)],roof); q.r(4,g-69,w-8,4,trim); wins(q,20,g-56,4,17,2,28,win,6,13); wins(q,w-76,g-56,4,17,2,28,win,6,13)
    c=w/2; q.r(c-52,g-80,104,80,wall); q.p([(c-58,g-80),(c-44,g-106),(c+44,g-106),(c+58,g-80)],roof); q.r(c-58,g-83,116,4,trim); q.p([(c-34,g-82),(c,g-104),(c+34,g-82)],trim); q.p([(c-26,g-84),(c,g-99),(c+26,g-84)],wall)
    for i in range(4): q.r(c-32+i*19.3,g-79,6,79,trim)
    wins(q,c-23,g-66,3,19.5,2,32,win,7,17); q.r(c-20,g-126,40,22,trim); q.r(c-14,g-156,28,31,trim); q.r(c+5,g-156,9,31,'#dcc6b8'); q.r(c-9,g-150,7,20,'#b9a0a6'); q.r(c+2,g-150,7,20,'#b9a0a6'); q.r(c-17,g-159,34,4,trim); q.e(c,g-159,13,17,'#a898b0'); q.r(c-3,g-184,6,10,trim); q.r(c-.8,g-198,1.6,16,roof)
def light(d,s,w,h):      # a lighthouse and the keeper's house, for the Delaware shore
    q=D(d,s); g=h; q.r(52,g-50,w-60,50,'#ead3c0'); q.p([(46,g-50),(62,g-80),(w-20,g-80),(w-4,g-50)],'#a58a98'); q.r(w-34,g-90,8,16,'#c9a59c'); wins(q,72,g-40,3,18,1,0,'#c3a4a2',7,14)
    q.p([(18,g),(25,g-164),(47,g-164),(54,g)],'#f4e4d3'); q.p([(38,g),(38,g-164),(47,g-164),(54,g)],'#dcc4b8')
    for a,b in((40,66),(96,122)):
        f=lambda y:7*y/164; q.p([(18+f(a),g-a),(18+f(b),g-b),(54-f(b),g-b),(54-f(a),g-a)],'#b98a90')
    q.r(20,g-170,32,6,'#8f7d92'); q.r(27,g-188,18,19,'#ffe9b0'); q.r(35,g-188,1.4,19,'#8f7d92'); q.p([(23,g-188),(36,g-204),(49,g-188)],'#8f7d92'); q.r(35,g-214,2,12,'#8f7d92')
def soften(i,r=1.1):
    a=np.asarray(i).astype(np.float32)/255; al=gaussian_filter(a[...,3],r); c=np.stack([gaussian_filter(a[...,k]*a[...,3],r) for k in range(3)],-1)/np.maximum(al,1e-3)[...,None]; return c,al
def put(b,c,al,x,y,air=None,k=0,low=None):
    """x: left, y: bottom. air: the colour of the distance, k how much of it; low: more of it toward the ground"""
    h,w=al.shape; y0=y-h; x0,x1=max(0,x),min(b.shape[1],x+w); c=c[:,x0-x:x1-x]; al=al[:,x0-x:x1-x]
    if air is not None:
        v=np.linspace(0,1,h)[:,None,None]; kk=k+(low[1]*np.clip((v-low[0])/(1-low[0]),0,1) if low else 0); c=c*(1-kk)+np.array(air,np.float32)/255*kk
    s=b[y0:y,x0:x1]; b[y0:y,x0:x1]=s*(1-al[...,None])+c*al[...,None]
def tree(b,k,x,y,h,air,kk,low,flip=False,sat=1,paint=2.2,wash=None):
    i=Image.open(O+'/tree%d@2.png'%k); 
    if flip: i=i.transpose(Image.FLIP_LEFT_RIGHT)
    w=round(i.width*h/i.height); a=np.asarray(i).astype(np.float32); a[...,:3]*=a[...,3:]/255; ch=[np.asarray(Image.fromarray(a[...,q]).resize((w,h),Image.BOX if h<i.height/2.5 else Image.LANCZOS)) for q in range(4)]; p=np.stack(ch,-1)/255
    al=np.clip(gaussian_filter(p[...,3],.9),0,1); c=np.stack([gaussian_filter(p[...,q],paint) for q in range(3)],-1)/np.maximum(gaussian_filter(p[...,3],paint),1e-3)[...,None]; g=(c@np.array([.3,.59,.11]))[...,None]; c=np.clip(g+(c-g)*sat,0,1)
    if wash: g=g[...,0]; q=np.stack([np.interp(g,[.15,.42,.72],[rgb(v)[n]/255 for v in wash]) for n in range(3)],-1); c=c*.25+q*.75
    put(b,c,al,round(x-w/2),y,air,kk,low)
def bush(b,x,y,w,h,col,air,kk,seed):
    """a rounded clump of undergrowth"""
    r=random.Random(seed); S=3; i=Image.new('RGBA',(w*S,h*S),(0,0,0,0)); d=ImageDraw.Draw(i); base=np.array(rgb(col))
    for j in range(46):
        t=j/46; u=r.uniform(-1,1); v=r.uniform(0,1)*(1-abs(u)**2.2); rx=w*S*r.uniform(.09,.17); cx=w*S*(.5+u*.36); cy=h*S*(1-.12-v*.62*(1-t*.2)); c=base*(.80+.34*v+.12*t-.10*u); d.ellipse([cx-rx,cy-rx*.8,cx+rx,cy+rx*.9],fill=tuple(int(max(0,min(255,q))) for q in c)+(255,))
    d.ellipse([w*S*.06,h*S*.62,w*S*.94,h*S*1.5],fill=tuple(int(q*.84) for q in base)+(255,)); c,al=soften(i.resize((w,h),Image.LANCZOS),1.6); put(b,c,al,round(x-w/2),y,air,kk,(.3,.35))
def joinup(a,b,cx,sky_y):
    fy=np.clip((sky_y-np.arange(a.shape[0]))/60,0,1)[:,None,None]
    for L,Rr,j,m,w in list(edges(a,b,cx)):
        n=j*(1-w*fy)+m*w*fy; hf=n.shape[1]//2; L[:,-hf:]=n[:,:hf]; Rr[:,:hf]=n[:,hf:]
def clear(b,a_y,g_y,x0,x1,drop,soft=70):
    """take the old skyline out between x0 and x1: the sky's own colour carries on down to the grass"""
    ref=np.stack([gaussian_filter1d(b[a_y-26:a_y,:,i].mean(0),60,mode='nearest') for i in range(3)],-1); v=(np.arange(a_y-26,g_y)-a_y+26)[:,None,None]/(g_y-a_y+26); f=ref[None]+v*np.array(drop,np.float32)/255
    n=gaussian_filter(np.random.default_rng(1).standard_normal(f.shape[:2]),(2,22)); f=f+(n/n.std()*.004)[...,None]; x=np.arange(W); w=np.clip(np.minimum((x-x0)/soft,(x1-x)/soft),0,1); w=w*w*(3-2*w); up=np.clip((np.arange(a_y-26,g_y)-a_y+26)/26,0,1); m=(w[None]*up[:,None])[...,None]; b[a_y-26:g_y]=b[a_y-26:g_y]*(1-m)+f*m
def morning():
    a=load('far'); G=871; b=sky(a,585,[1.3,1.1,.8,1.12,.76,1.0,1.25],1000); joinup(a,b,1430,560); clear(b,612,G,230,W-240,(10,4,-10)); r=random.Random(5)
    air=(203,214,226); low=(.35,.62); hz=(164,172,180)
    # far roofs and wooded rises
    for i,x in enumerate(range(260,W-240,150)): bush(b,x+r.randint(-30,30),G-60,260,r.randint(120,165),'#b9b49c',(205,212,218),.5,40+i)
    def bld(fn,w,h,x,y,k=.40,flip=False):
        i=shape(fn,w,h); i=i.transpose(Image.FLIP_LEFT_RIGHT) if flip else i; c,al=soften(i,.9); put(b,c,al,x,y,air,k,(.55,.35))
    bld(houses,250,120,300,G-108); bld(church,150,250,640,G-92,.40); bld(barn,190,140,888,G-112,.46); bld(hall,300,270,1190,G-84,.40); bld(houses,300,120,1585,G-106,.48,True); bld(barn,190,140,1985,G-104,.44,True); bld(houses,190,120,2275,G-108,.50)
    # the tree line: undergrowth, a hazy back row, then the near row, in the first half's own yellows and greens
    floor(b,G,170,W-150,92,(168,172,164))
    for i,x in enumerate(range(215,W-180,74)): bush(b,x+r.randint(-16,16),G,200,r.randint(120,150),['#a9ac84','#b5ad7d','#9fa98c'][i%3],hz,.42,300+i)
    warm=[('#76853a','#a8a43c','#d6c44c'),('#94863a','#cdaa3c','#efcc5c'),('#b4782c','#eca03c','#fbc164'),('#7e8a3e','#b4ae44','#dcc850')]
    ks=[0,8,2,8,4,0,3,2,8,7]; x=250; i=0
    while x<W-220: tree(b,ks[(i*7+2)%10],x,G+1,r.randint(156,196),hz,.42,(.25,.52),r.random()<.5,.8,4,warm[(i*3+1)%4]); x+=r.randint(88,120); i+=1
    x=205; i=0; gaps=[(700,40),(1340,60),(2080,30)]
    while x<W-180:
        h=r.randint(196,256)
        if any(abs(x-g)<p+95 for g,p in gaps): h=r.randint(142,166)
        tree(b,ks[i%10],x,G+3,h,hz,.20,(.30,.72),r.random()<.5,.95,3.6,warm[[0,1,3,2,0,2,1][i%7]]); x+=r.randint(112,164); i+=1
    haze(b,G,(162,172,182),110); return a,b
def floor(b,G,x0,x1,h,col,soft=90):
    x=np.arange(W); w=np.clip(np.minimum((x-x0)/soft,(x1-x)/soft),0,1); n=gaussian_filter1d(np.random.default_rng(8).standard_normal(W),26); t=h*(1+.16*n/n.std()); y=np.arange(G-2*h,G)[:,None]; m=(np.clip((y-(G-t[None]))/14,0,1)*w[None])[...,None]; b[G-2*h:G]=b[G-2*h:G]*(1-m)+np.array(col,np.float32)/255*m
def haze(b,G,col,h):
    v=np.clip(np.linspace(0,1,h),0,1)[:,None,None]**1.5*.55; b[G-h:G]=b[G-h:G]*(1-v)+np.array(col,np.float32)/255*v
def evening():
    a=load('far2'); G=1030; b=sky(a,740,[2.3,1.9,.66,.62,.66,1.6,2.0],1500); joinup(a,b,1160,700); clear(b,752,G,240,W-240,(-14,-30,-6)); r=random.Random(9)
    for i,x in enumerate(range(250,W-230,140)): bush(b,x+r.randint(-30,30),G-60,270,r.randint(140,170),'#cf9a80',(224,160,128),.45,80+i)
    air=(240,186,150)
    def bld(fn,w,h,x,y,k=.26,flip=False):
        i=shape(fn,w,h); i=i.transpose(Image.FLIP_LEFT_RIGHT) if flip else i; c,al=soften(i,.9); put(b,c,al,x,y,air,k,(.6,.3))
    ev=lambda d,s,w,h:church(d,s,w,h,'#f6e4d2','#dcc2b6','#a18aa0','#c5a3a2'); hs=lambda d,s,w,h:houses(d,s,w,h,(('#e2bfae','#a68896'),('#cc9d92','#96849a'),('#ecd3c0','#b08f94')),'#f5d9a8')
    bld(light,150,220,455,G-74,.18); bld(hs,220,120,760,G-88,.34); bld(georgian,360,205,1130,G-70,.20); bld(ev,150,250,1690,G-76,.24); bld(hs,260,120,1900,G-92,.36,True); bld(hs,200,120,2300,G-94,.40)
    hz=(142,140,132)
    floor(b,G,190,W-170,86,(116,118,92))
    for i,x in enumerate(range(225,W-200,96)): bush(b,x+r.randint(-26,26),G,r.randint(170,230),r.randint(86,128),['#767c50','#8f8447','#66744f','#a38a42'][i%4],hz,.22,120+i)
    line=[(9,250,230),(6,372,262),(9,655,196),(6,730,226),(6,812,250),(9,985,270),(9,1540,210),(6,1622,256),(9,1850,176),(6,1950,214),(5,2045,176),(9,2180,250),(6,2265,214),(6,2420,190),(9,2480,206)]
    for i,(k,x,h) in enumerate(line): tree(b,k,x,G+1,h,(132,126,112) if k==9 else (206,150,84),.44 if k==9 else .14,(.35,.40),i%2==1,.85 if k==9 else .95,2.2,('#b0701e','#e39a2c','#f8c052') if k==6 else None)
    for i,x in enumerate(range(235,W-205,168)): bush(b,x+r.randint(-40,40),G,r.randint(120,190),r.randint(52,84),['#7f8045','#64734d','#a08c40'][i%3],hz,.18,200+i)
    haze(b,G,(140,134,128),46); return a,b
if __name__=='__main__':
    for k,f in(('far',morning),('far2',evening)):
        if len(sys.argv)>1 and k not in sys.argv[1:]: continue
        a,b=f(); im(a).save(O+'/'+k+'a.png'); im(b).save(O+'/'+k+'b.png'); im(np.concatenate([a,b,a[:,:600]],1)).resize((1494*2,a.shape[0]//2),Image.LANCZOS).save(O+'/'+k+'-pan.png')
