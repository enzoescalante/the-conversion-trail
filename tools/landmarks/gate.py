# The gateway on the footbridge, put together from the trail's own painted sign, lamp and branch, at twice the size it is drawn.
import os,numpy as np
from PIL import Image,ImageFilter
R=os.environ['TRAIL_ART']; O=os.environ.get('OUT','out')
sg=Image.open(R+'sign.webp').convert('RGBA'); lamp=Image.open(R+'lamp.webp').convert('RGBA'); br=Image.open(R+'branch.webp').convert('RGBA')
W,H=1030,736; c=Image.new('RGBA',(W,H)); cx=W//2
post=sg.crop((192,378,324,640)); cap=sg.crop((192,0,324,72)); board=sg.crop((0,77,520,344))
def shade(i,k):
    a=np.asarray(i).astype(np.float32).copy(); a[...,:3]=np.clip(a[...,:3]*k,0,255); return Image.fromarray(a.astype(np.uint8),'RGBA')
def pole(h,w,flip=False):
    """a post of any height: the painted one, laid end over end so the grain runs on"""
    p=post.resize((w,round(post.height*w/post.width)),Image.LANCZOS); o=Image.new('RGBA',(w,h)); y=0; k=0
    while y<h: o.paste(p.transpose(Image.FLIP_TOP_BOTTOM) if k%2 else p,(0,y)); y+=p.height-1; k+=1
    k=cap.resize((w,round(cap.height*w/cap.width)),Image.LANCZOS); o.paste(Image.new('RGBA',(w,k.height)),(0,0)); o.paste(k,(0,0)); return o.transpose(Image.FLIP_LEFT_RIGHT) if flip else o
def drop(i,x,y,dy=7,a=.42,r=6):
    s=Image.new('RGBA',c.size); m=i.getchannel('A').point(lambda v:int(v*a)); s.paste((34,18,6,255),(x+3,y+dy),m); s=s.filter(ImageFilter.GaussianBlur(r)); k=np.asarray(s).astype(np.float32).copy(); k[...,3]*=np.asarray(c.getchannel('A')).astype(np.float32)/255; c.alpha_composite(Image.fromarray(k.astype(np.uint8),'RGBA')); c.alpha_composite(i,(x,y))
# the long beam behind, then the posts, then braces
beam=pole(1000,50).rotate(90,expand=True).crop((60,0,1000,50)); beam=Image.alpha_composite(beam,Image.new('RGBA',beam.size)); beam=shade(beam,.92); c.alpha_composite(beam,(cx-470,92))
for s in(-1,1):
    b=pole(330,26).crop((0,60,26,290)).rotate(s*45,expand=True,resample=Image.BICUBIC); c.alpha_composite(shade(b,.8),(cx+s*258-b.width//2,112))
for s in(-1,1): p=pole(H-40,58,s>0); drop(p,cx+s*330-29,34)
# lanterns under the ends of the beam
h0=lamp.crop((0,0,lamp.width,190)); head=h0.resize((68,round(190*68/144)),Image.LANCZOS)
from PIL import ImageDraw
for s in(-1,1):
    d=ImageDraw.Draw(c); x=cx+s*428; d.line([(x,138),(x,160)],fill=(44,38,30,255),width=5); drop(head,x-34,154)
# the board: the marker's own two planks, the upper for the words and the lower for the date
b=board.resize((500,round(267*500/520)),Image.LANCZOS); drop(b,cx-250,6,9,.5,8)
# a little autumn over the corners
for s,x,w,y in((-1,64,240,44),(1,W-304,240,36)):
    t=br.resize((w,round(br.height*w/br.width)),Image.LANCZOS); t=t if s<0 else t.transpose(Image.FLIP_LEFT_RIGHT); q=Image.new('RGBA',c.size); q.paste(t,(x,y)); c.alpha_composite(q)
c.save(O+'/gate@2.png')
# the plate that turns over: blank here, one face for each side of the creek
def plate(name,tint,sat):
    p=board.crop((0,0,520,136)); q=Image.new('RGBA',(520,150)); q.paste(board.crop((0,0,520,75)),(0,0)); q.paste(board.crop((0,192,520,267)),(0,75)); a=np.asarray(q).astype(np.float32).copy()
    # the bolts come off
    for y0,y1 in((12,54),(98,138)): a[y0:y1,238:284]=a[y0:y1,180:226]
    g=(a[...,:3]@np.array([.3,.59,.11]))[...,None]; line=np.clip((g-105)/60,0,1); col=np.array(tint,np.float32)*(g/48); a[...,:3]=np.clip(a[...,:3]*line+(1-line)*(a[...,:3]*(1-sat)+col*sat),0,255); Image.fromarray(a.astype(np.uint8),'RGBA').resize((440,127),Image.LANCZOS).save(O+'/'+name+'@2.png')
plate('platea',(46,74,96),.85); plate('plateb',(38,92,54),.85)
D=R
for n,k,q in(('gate','gate',86),('platea','plate-pa',86),('plateb','plate-de',86)): Image.open(O+'/'+n+'@2.png').save(D+k+'.webp',quality=q,method=6); print(k,os.path.getsize(D+k+'.webp')//1024)
