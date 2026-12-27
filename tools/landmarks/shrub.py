import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sr import *; from PIL import Image; from scipy.ndimage import gaussian_filter,distance_transform_edt
R=os.environ.get('TRAIL_ART','before/public/img/'); P=load('out/m.pth')
def go(k,grass):
    a=np.asarray(Image.open(R+k+'.webp').convert('RGBA')).astype(np.float32)/255; c=a[...,:3]; al=a[...,3]; pad=6; c=np.pad(c,((pad,pad),(pad,pad),(0,0)),mode='edge'); al=np.pad(al,pad)
    # the pink rim: colour taken from the leaves just inside it
    d=distance_transform_edt(al>.5); pink=(c[...,0]>c[...,1]*1.02)&(c[...,2]>c[...,1]*.42)&(d<9); bad=pink|(d<2.2); i=distance_transform_edt(bad,return_distances=False,return_indices=True); c=c[i[0],i[1]]; 
    al=np.clip((gaussian_filter((d>1.2).astype(np.float32),.8)-.2)/.6,0,1)
    o=up4(c,P); A=up4(np.repeat(al[...,None],3,-1),P).mean(-1); H,W=al.shape; rs=lambda z:np.asarray(Image.fromarray((np.clip(z,0,1)*255+.5).astype(np.uint8)).resize((W*2+W//4,H*2+H//4),Image.LANCZOS)).astype(np.float32)/255
    o=rs(o); A=rs(A); n_=np.random.default_rng(3).standard_normal(A.shape); n_=gaussian_filter(n_,.9); o=np.clip(o*(1+.045*(n_/n_.std())[...,None]),0,1); g=(o@np.array([.3,.59,.11]))[...,None]; o=np.clip(g+(o-g)*1.02,0,1); o=np.clip((o-.5)*1.12+.5-.01,0,1); h=o.shape[0]; yy=(np.mgrid[0:h,0:o.shape[1]][0])/h; o*=(1-.30*np.clip((yy-.72)/.28,0,1))[...,None]; wv=gaussian_filter(np.random.default_rng(9).standard_normal(o.shape[1]),5,mode='wrap'); wv=wv/wv.std()*5; A*=np.clip((h-pad*2-9-wv[None]-yy*h)/7,0,1)
    im=Image.fromarray((np.clip(np.dstack([o,A]),0,1)*255+.5).astype(np.uint8),'RGBA'); im=im.crop(im.getbbox()); H=im.height
    for x,w,f in grass:
        t=Image.open(R+'grass.webp').convert('RGBA'); t=t.resize((w,round(t.height*w/t.width)),Image.LANCZOS); t=t.transpose(Image.FLIP_LEFT_RIGHT) if f else t; im.alpha_composite(t,(x,H-t.height))
    im.save('out/'+k+'.webp',quality=86,method=6); print(im.size)
go('shrub0',[(8,60,False),(262,64,True),(120,54,True),(60,44,True),(190,50,False)]); go('shrub1',[(250,60,False),(14,64,True),(180,50,False),(80,46,False),(128,42,True)])
