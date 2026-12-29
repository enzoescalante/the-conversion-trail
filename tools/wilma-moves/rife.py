# RIFE v4.6 (MIT) on the CPU: the picture halfway, or any share of the way, between two pictures with a clear background.
# RIFE is asked where every point moves and which picture to trust there; the painted pixels themselves are then moved at full quality, with their clear edge.
import os, numpy as np, ncnn, cv2
M=os.environ.get('RIFE_MODEL','rife-ncnn-vulkan/models/rife-v4.6/flownet')
class Warp(ncnn.Layer):
    def __init__(s): ncnn.Layer.__init__(s); s.one_blob_only=False
    def forward(s,b,t,opt):
        im=np.array(b[0]); fl=np.array(b[1]); h,w=im.shape[-2:]; y,x=np.mgrid[0:h,0:w].astype(np.float32)
        o=np.stack([cv2.remap(np.ascontiguousarray(c),x+fl[0],y+fl[1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for c in im]).astype(np.float32)
        t[0].clone_from(ncnn.Mat(np.ascontiguousarray(o)),opt.blob_allocator)
        return 0
_keep=[]
def _mk(): l=Warp(); _keep.append(l); return l
def _rm(l): pass
net=None
def _net():
    global net
    if net is None:
        net=ncnn.Net(); net.opt.use_vulkan_compute=False; net.opt.num_threads=4; net.opt.use_fp16_storage=False; net.opt.use_fp16_packed=False; net.opt.use_fp16_arithmetic=False; net.opt.use_packing_layout=True
        net.register_custom_layer('rife.Warp',_mk,_rm); assert net.load_param(M+'.param')==0; assert net.load_model(M+'.bin')==0
    return net
def flow(a,b,t,bg=(.62,.66,.60),scale=1.0):
    """a, b: premultiplied RGBA float, same size"""
    h,w=a.shape[:2]; H,W=int(np.ceil(h*scale/32)*32),int(np.ceil(w*scale/32)*32)
    def pre(p):
        c=p[...,:3]+(1-p[...,3:])*np.array(bg,np.float32); c=cv2.resize(c,(W,H),interpolation=cv2.INTER_AREA if scale<1 else cv2.INTER_LINEAR); return np.ascontiguousarray(c.transpose(2,0,1).astype(np.float32))
    ex=_net().create_extractor(); ex.set_light_mode(False); arr=[pre(a),pre(b),np.full((1,H,W),t,np.float32)]; mats=[ncnn.Mat(q) for q in arr]; [ex.input(f'in{i}',q) for i,q in enumerate(mats)]   # arr stays alive: a Mat only points at it
    r,f=ex.extract('328'); assert r==0; f=np.array(f).copy(); r,m=ex.extract('333'); assert r==0; m=np.array(m).copy()[0]; f=np.stack([cv2.resize(c,(w,h),interpolation=cv2.INTER_LINEAR) for c in f]); f[0::2]*=w/W; f[1::2]*=h/H
    return f,cv2.resize(m,(w,h),interpolation=cv2.INTER_LINEAR)
def warp(p,fx,fy):
    h,w=p.shape[:2]; y,x=np.mgrid[0:h,0:w].astype(np.float32); return np.clip(cv2.remap(p,x+fx,y+fy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=0),0,1)
def between(a,b,t=.5,sharp=1.0,**k):
    f,m=flow(a,b,t,**k)
    if sharp!=1: m=np.clip((m-.5)*sharp+.5,0,1)
    m=m[...,None]; return warp(a,f[0],f[1])*m+warp(b,f[2],f[3])*(1-m)
def load(path):
    from PIL import Image
    a=np.asarray(Image.open(path).convert('RGBA')).astype(np.float32)/255; a=a.copy(); a[...,:3]*=a[...,3:]; return a
def unpre(p):
    p=np.clip(p,0,1); al=p[...,3:]; c=np.where(al>1e-3,p[...,:3]/np.maximum(al,1e-3),0); return (np.clip(np.concatenate([c,al],-1),0,1)*255+.5).astype(np.uint8)
