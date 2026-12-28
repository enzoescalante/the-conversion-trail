# The five trees at twice the size (Real-ESRGAN), with a clean edge.
import os,sys,numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from sr import load,up4
from PIL import Image
from scipy.ndimage import gaussian_filter,distance_transform_edt
R=os.environ['TRAIL_ART']; O=os.environ.get('OUT','out'); P=load(O+'/m.pth')
def up(k):
    a=np.asarray(Image.open(R+k+'.webp').convert('RGBA')).astype(np.float32)/255; a=np.pad(a,((8,8),(8,8),(0,0)))
    c,al=a[...,:3],a[...,3]; bad=al<.85; i=distance_transform_edt(bad,return_distances=False,return_indices=True); c=c[i[0],i[1]]
    o=up4(c,P); A=up4(np.repeat(al[...,None],3,-1),P).mean(-1); h,w=al.shape
    f=lambda z,s:np.asarray(Image.fromarray((np.clip(z,0,1)*255+.5).astype(np.uint8)).resize((w*s,h*s),Image.LANCZOS)).astype(np.float32)/255
    o=f(o,2); A=f(A,2)
    n=gaussian_filter(np.random.default_rng(4).standard_normal(A.shape),.8); o=np.clip(o*(1+.035*(n/n.std())[...,None]),0,1)   # a little of the canvas grain back
    A=np.clip((A-.08)/.84,0,1); o=np.clip(o+(o-gaussian_filter(o,(1.2,1.2,0)))*.35,0,1)
    im=Image.fromarray((np.dstack([o,A])*255+.5).astype(np.uint8),'RGBA').crop((16,16,16+(w-16)*2,16+(h-16)*2)); im.save(O+'/'+k+'@2.png'); print(k,im.size,flush=True)
if __name__=='__main__':
    for i in range(5): up('tree%d'%i)
