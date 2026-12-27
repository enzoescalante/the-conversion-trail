# Real-ESRGAN general x4v3 (BSD-3) in plain numpy: 34 small convolutions, then a pixel shuffle.
import zipfile,pickle,io,numpy as np
def load(path):
    z=zipfile.ZipFile(path); root=z.namelist()[0].split('/')[0]
    class U(pickle.Unpickler):       # only the few names a weights file needs; nothing else can run
        def find_class(self,mod,name):
            if (mod,name)==('collections','OrderedDict'):
                from collections import OrderedDict; return OrderedDict
            if (mod,name)==('torch._utils','_rebuild_tensor_v2'): return lambda s,off,size,stride,*a: np.lib.stride_tricks.as_strided(s[off:],size,[k*s.itemsize for k in stride]).copy()
            if mod=='torch' and name in('FloatStorage','HalfStorage'): return {'FloatStorage':np.float32,'HalfStorage':np.float16}[name]
            raise pickle.UnpicklingError(mod+'.'+name)
        def persistent_load(self,p): return np.frombuffer(z.read(f'{root}/data/{p[2]}'),dtype=p[1])
    d=U(io.BytesIO(z.read(f'{root}/data.pkl'))).load(); return d.get('params',d.get('params_ema',d))
def conv(x,w,b):
    c,h,wd=x.shape; p=np.pad(x,((0,0),(1,1),(1,1)),mode='edge'); o=np.empty((9*c,h*wd),np.float32)
    k=0
    for ci in range(c):
        for i in range(3):
            for j in range(3): o[k]=p[ci,i:i+h,j:j+wd].ravel(); k+=1
    return (w.reshape(w.shape[0],-1).astype(np.float32)@o+b[:,None]).reshape(-1,h,wd)
def up4(img,P):
    """img float32 HxWx3 in 0..1"""
    x=img.transpose(2,0,1).astype(np.float32); base=x; ks=sorted({int(k.split('.')[1]) for k in P})
    for k in ks:
        w=P[f'body.{k}.weight']
        if w.ndim==1: x=np.where(x>0,x,x*w[:,None,None])
        else: x=conv(x,w,P[f'body.{k}.bias'])
    c,h,w=x.shape; x=x.reshape(3,4,4,h,w).transpose(0,3,1,4,2).reshape(3,h*4,w*4)
    return np.clip(x+np.repeat(np.repeat(base,4,1),4,2),0,1).transpose(1,2,0)
