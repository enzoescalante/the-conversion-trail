from kit import *
import sys,os
def build():
    random.seed(4)
    W,P,G,D=WOOD,PALE,GREEN,DARKW
    # post and braces
    box(0,0,0,.13,.13,.95,P(),bevel=.018); box(0,0,.0,.24,.22,.05,P('X'))
    for s in(-1,1): box(s*.17,0,.72,.06,.08,.34,P(),rot=(0,s*42,0))
    box(0,0,.93,.72,.46,.055,W('X'))
    z=.985; w,d,h=.62,.36,.62
    # box: boards at the back and sides, frame, shelf, books, glass door
    box(0,d/2-.02,z,w,.03,h,G())
    for s in(-1,1):
        for i in range(3): box(s*(w/2-.015),-d/2+.06+i*.115,z,.03,.11,h,G())
    box(0,0,z,w,d,.03,W('X')); box(0,.02,z+.30,w-.05,d-.07,.022,P('X'))
    cols=['#a83b2b','#3d6a7d','#d29a35','#5c7a3a','#7b4a6b','#c96b2e','#34506b','#e3cf9a','#8a3a2a','#4f7f73']
    for sh,z0,hm in((0,z+.03,.23),(1,z+.322,.25)):
        x=-w/2+.05; i=sh*3
        while x<w/2-.07:
            t=random.uniform(.028,.05); bh=hm*random.uniform(.74,.98); c=cols[i%len(cols)]; lean=0
            if random.random()<.12: lean=9
            box(x+t/2,-.02+random.uniform(-.01,.01),z0,t-.004,.2,bh,mat('bk'+c,*__import__('kit')._shade(c),'metal',bump=.05,edge=.3),rot=(0,lean,0),bevel=.005)
            box(x+t/2,-.122,z0+bh*.72,t-.008,.004,.012,BRASS(),rot=(0,lean,0),bevel=.001) if i%3 else None
            x+=t+(.012 if lean else 0)+.001; i+=1
    # front frame and door
    f=-d/2
    for s in(-1,1): box(s*(w/2-.025),f,z-.002,.07,.05,h+.01,P())
    box(0,f+.004,z,w-.06,.045,.055,P('X')); box(0,f+.004,z+h-.055,w-.06,.045,.06,P('X'))
    box(0,f-.012,z+.05,.022,.02,h-.1,P()); box(0,f-.012,z+.30,w-.12,.02,.022,P('X'))
    ball(w/2-.05,f-.045,z+.31,.016,BRASS())
    for zz in(.12,.5): box(-w/2+.012,f-.028,z+zz,.05,.012,.03,IRON(),bevel=.004)
    # gable and roof
    rz=z+h; hh=.26; ov=.10
    poly([(-w/2-.01,rz),(w/2+.01,rz),(0,rz+hh)],f+.01,d/2,G())
    for s in(-1,1):
        a=math.degrees(math.atan2(hh,w/2)); ln=math.hypot(hh+.06,w/2+ov)
        for r in range(6):
            t=(r+.5)/6; cx=s*((w/2+ov)*(1-t)); cz=rz-.055+ (hh+.075)*t; n=5
            for j in range(n):
                yy=-d/2-.07+(d+.14)*(j+.5)/n+(.03 if r%2 else 0)
                bpy.ops.mesh.primitive_cube_add(size=1,location=(cx,yy,cz+.015)); o=bpy.context.object; o.scale=(ln/6*1.4,(d+.14)/n-.006,.022); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.rotation_euler=(0,R(s*(a-4)),0); __import__('kit')._fin(o,SHING(),.005,2)
        box(s*(w/4+ov/2),f-.055,rz+hh/2-.055,ln+.03,.03,.055,P('X'),rot=(0,s*a,0))
    box(0,0,rz+hh+.005,.07,d+.16,.035,W('Y'))
    # a small brass paw plate on the gable
    cyl(0,f-.0,rz+.06,.058,.012,BRASS(),rot=(90,0,0)); dk=flat('dk','#5a3a10',rough=.6); y=f-.012; zc=rz+.062
    ball(0,y,zc-.008,.02,dk,(1.1,.3,.85),3)
    for px,pz in((-.028,.008),(-.011,.026),(.011,.026),(.028,.008)): ball(px,y,zc+pz,.0085,dk,(1,.4,1.2),2)
if __name__=='__main__':
    reset(); build(); shoot('library',2.02,1.15,px=int(sys.argv[-1]) if sys.argv[-1].isdigit() else 900,spp=int(os.environ.get('SPP','64')))
