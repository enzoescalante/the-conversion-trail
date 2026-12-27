import os
from kit import *
import kit
from kit import _fin,_shade
def paint(c): return mat('pp'+c,*_shade(c),'metal',bump=.1,edge=.3)
def roof(w,d,zb,zt,over=.1,rows=6,m=None,endpiece=True):
    """a gable roof with its ridge along x: the front slope is what the walker sees"""
    y=d/2+over; m=m or SHING()
    shingles(-w/2,w/2,-y,zb,0,zt,m,rows); shingles(-w/2,w/2,y,zb,0,zt,m,rows)
    box(0,0,zt-.005,w+.03,.09,.05,m); box(0,-y-.01,zb-.05,w+.02,.035,.06,PALE('X'))
    for s in(-1,1):
        a=math.degrees(math.atan2(zt-zb,y)); ln=math.hypot(zt-zb,y)
        for f in(-1,1): box(s*(w/2+.005),f*y/2,(zb+zt)/2-.045,.035,ln,.055,PALE('Y'),rot=(-f*a if f<0 else -f*a,0,0)) if False else None
def oldroof(w,d,zb,zt,over=.08,rows=6):
    """a roof that has seen some weather: split shingles of every width, a ridge that sags, moss and a few fallen leaves"""
    y0=d/2+over; ms=[mat('sh'+c,*_shade(c),'wood',axis='Y',scale=.55,bump=.6,edge=.3) for c in('#8f6640','#7d5b3e','#a07548','#86704a','#74583f')]; moss=[mat('ms'+c,*_shade(c),'leaf',bump=.5,edge=.1) for c in('#77873a','#8f9a48')]
    sag=lambda x:-.045*(1-(2*x/w)**2)
    for f in(-1,1):
        ang=math.atan2(zt-zb,y0); dl=math.hypot(zt-zb,y0)/rows
        for r in range(rows):
            x=-w/2-random.uniform(0,.07)
            while x<w/2-.02:
                b=min(x+random.uniform(.07,.185),w/2+random.uniform(0,.025)); a=max(x,-w/2-random.uniform(0,.025)); x=b
                if b-a<.03: continue
                c=(r+.5)/rows; y=f*y0*(1-c); z=zb+(zt-zb)*c+sag((a+b)/2); L=dl*random.uniform(1.35,1.75); drop=random.uniform(-.018,.022)
                o=box((a+b)/2,y+f*drop*math.cos(ang),z-drop*math.sin(ang)-.01,b-a-random.uniform(.004,.013),L,random.uniform(.026,.042),random.choice(ms),wob=.007,bevel=.008); o.rotation_euler=(-f*(ang-R(8))+R(random.uniform(-2.2,2.2)),R(random.uniform(-1.5,1.5)),R(random.uniform(-2.4,2.4)))
    n=7
    for i in range(n): x=-w/2+w*(i+.5)/n; o=box(x,0,zt+sag(x)-.004,w/n+.012,.115,.04,random.choice(ms),wob=.007,bevel=.012); o.rotation_euler=(0,R(random.uniform(-2.5,2.5)+(-3.4*2*x/w)),0)
    for s in(-1,1):                                                             # boards that close the ends
        o=poly([(-y0+.05,zb+.0),(y0-.05,zb+.0),(0,zt-.05)],-.018,.018,PALE('Z')); o.rotation_euler=(0,0,R(90)); o.location=(s*(w/2-.05),0,0)
        for f in(-1,1): ln=math.hypot(zt-zb,y0); o=box(s*(w/2-.005),f*y0/2,(zb+zt)/2-.085,.05,ln,.085,PALE('Y'),bevel=.012); o.rotation_euler=(-f*math.atan2(zt-zb,y0),0,0)
    for f in(-1,1): box(0,f*(y0-.03),zb-.075,w-.06,.05,.075,PALE('X'))
    rnd=random.Random(4)
    for i in range(34):                                                         # moss keeps to the seams
        c=rnd.choice((.02,.17,.18,.34,.5)); x=rnd.choice((-.52,-.45,.2,.5))+rnd.gauss(0,.09)
        if abs(x)<w/2: ball(x,-y0*(1-c)-.02,zb+(zt-zb)*c+sag(x)+.045,rnd.uniform(.012,.03),rnd.choice(moss),s=(1.5,1,.5),sub=2)
def well():
    random.seed(8); st=STONE()
    # ring of stones, five courses
    Rr=.52
    for c in range(5):
        n=15; z=.02+c*.125
        for i in range(n):
            a=2*math.pi*(i+(.5 if c%2 else 0))/n; r=Rr+random.uniform(-.012,.012); box(r*math.sin(a),-r*math.cos(a),z,2*math.pi*Rr/n-.012,.17,.117,st,rot=(random.uniform(-2,2),random.uniform(-1.5,1.5),math.degrees(a)),bevel=.03,wob=.008)
    n=13
    for i in range(n): a=2*math.pi*i/n; box(Rr*1.02*math.sin(a),-Rr*1.02*math.cos(a),.645,2*math.pi*Rr*1.02/n-.01,.25,.085,mat('stonecap','#a08c66','#d0bd92','#f0e2ba','stone',bump=.3),rot=(0,0,math.degrees(a)),bevel=.025,wob=.006)
    cyl(0,0,.0,Rr-.055,.62,mat('mortar','#5b4c34','#77664a','#94825f','stone',bump=.3)); cyl(0,0,.622,.40,.004,flat('dark','#0f1410'))
    # posts, axle, crank, rope, bucket, all turned a little so the roof shows its end
    b=set(bpy.context.scene.objects)
    for s in(-1,1): box(s*.50,0,.6,.1,.1,1.12,PALE(),bevel=.018); box(s*.40,0,1.42,.06,.07,.3,PALE(),rot=(0,-s*45,0))
    cyl(0,0,1.2,.045,1.16,WOOD('Z'),rot=(0,90,0)); bpy.context.object.location.z=1.3
    for i in range(9): ring(-.09+i*.022,0,1.3,.055,.012,mat('rope','#8d6d3c','#c9a869','#ecd6a0','wood',bump=.4),rot=(0,90,0))
    tube([(.56,0,1.3),(.68,0,1.3)],.016,IRON()); tube([(.68,0,1.3),(.69,-.02,1.16)],.016,IRON()); tube([(.69,-.02,1.16),(.78,-.02,1.155)],.02,WOOD('X'))
    tube([(0,-.055,1.29),(0,-.06,1.1),(0,-.06,1.02)],.011,MATS['rope'])
    bz=.74; lathe(0,-.06,bz,[(0,.0),(.085,.0),(.115,.2),(.10,.2),(.08,.03),(0,.03)],WOOD())
    for zz,r in((.045,.094),(.155,.110)): ring(0,-.06,bz+zz,r,.008,IRON())
    tube([(-.108,-.06,bz+.19),(-.07,-.06,bz+.28),(0,-.06,bz+.31),(.07,-.06,bz+.28),(.108,-.06,bz+.19)],.007,IRON())
    oldroof(1.30,.80,1.70,2.16)
    group(b,rz=-24)
    shoot('well',2.26,1.6,elev=9)
def viewer():
    pg=paint('#2f5f4a'); ir=IRON(); st=STONE()
    box(0,0,0,.62,.5,.1,st,bevel=.03); box(0,.02,.1,.46,.38,.07,st,bevel=.025)
    lathe(0,0,.17,[(0,0),(.15,0),(.15,.03),(.1,.07),(.07,.13),(.06,.2),(.06,.62),(.085,.66),(.085,.7),(.065,.73),(.1,.8),(.1,.83),(0,.83)],pg)
    ring(0,0,.66,.066,.012,BRASS())
    b=set(bpy.context.scene.objects)
    # the head, turned a little so both the barrels and the eyepieces show
    lathe(0,0,0,[(0,-.03),(.09,-.03),(.12,.0),(.13,.05),(0,.05)],pg)
    for s in(-1,1):
        o=lathe(0,0,0,[(0,0),(.062,0),(.072,.02),(.08,.06),(.084,.2),(.1,.3),(.1,.36),(.112,.365),(.112,.41),(.096,.41),(.09,.38),(0,.38)],pg); o.rotation_euler=(R(90),0,0); o.location=(s*.105,.17,.18)
        ring(s*.105,-.235,.18,.102,.012,BRASS(),rot=(90,0,0))
        g=cyl(s*.105,-.225,.18,.09,.006,mat('lens','#33566e','#6f9db5','#cfe3ea','metal',rough=.1,bump=0,edge=0),rot=(90,0,0)); g.location.z=.18
        cyl(s*.105,.24,.18,.04,.1,ir,rot=(90,0,0)); bpy.context.object.location.z=.18
    box(0,.02,.08,.26,.26,.2,pg,bevel=.05); box(0,.0,.262,.16,.2,.03,pg,bevel=.012); lathe(0,.02,.29,[(0,0),(.03,0),(.018,.02),(.03,.05),(0,.075)],BRASS())
    box(0,-.115,.12,.1,.02,.11,BRASS(),bevel=.008)
    for s in(-1,1): tube([(s*.17,.1,.14),(s*.29,.12,.1),(s*.3,.16,.02)],.016,ir); ball(s*.3,.17,.0,.028,ir)
    group(b,rz=-38,loc=(0,0,1.02),s=1.08)
    box(0,-.21,.115,.2,.02,.05,BRASS(),bevel=.006)
    shoot('viewer',1.45,.95,elev=5)
def easel():
    W=WOOD
    # legs
    def leg(x0,y0,z0,x1,y1,z1,t=.05):
        a=Vector((x0,y0,z0)); b=Vector((x1,y1,z1)); d=b-a; o=box(0,0,0,t,t*.8,d.length,PALE(),bevel=.01); o.location=(a+b)/2; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); return o
    leg(-.5,-.2,0,-.10,.06,1.72); leg(.5,-.2,0,.10,.06,1.72); leg(0,.62,0,0,.08,1.6); box(0,.05,1.66,.34,.05,.06,W('X')); box(0,-.13,.40,.88,.035,.055,W('X'),rot=(-8,0,0))
    b=set(bpy.context.scene.objects)
    box(0,-.03,-.04,.98,.13,.045,W('X')); box(0,-.085,-.0,.98,.02,.035,W('X'))
    # the canvas: the park itself, from the trail's own backdrop
    w,h=.96,.68; fr=mat('frame','#5a3214','#8d5828','#c08a4c','wood',axis='X',edge=.6)
    me=bpy.data.meshes.new('cv'); me.from_pydata([(-w/2,-.045,.01),(w/2,-.045,.01),(w/2,-.045,h),(-w/2,-.045,h)],[],[(0,1,2,3)]); uv=me.uv_layers.new(); 
    for i,c in enumerate([(0,0),(1,0),(1,1),(0,1)]): uv.data[i].uv=c
    o=bpy.data.objects.new('cv',me); bpy.context.collection.objects.link(o); m=bpy.data.materials.new('cv'); m.use_nodes=True; nt=m.node_tree; t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(os.path.abspath(OUT+'/canvas.png')); nt.links.new(t.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=.8; me.materials.append(m)
    box(0,.0,.0,w+.02,.05,h+.01,CREAM(),bevel=.006); 
    box(0,-.02,h-.005,.2,.09,.06,W('X')); 
    group(b,loc=(0,-.09,.80)); bpy.context.object
    e=[x for x in bpy.data.objects if x.name.startswith('g')][-1]; e.rotation_euler=(R(-9),0,0)
    # stool with paints
    for sx in(-1,1):
        for sy in(-1,1): leg(.80+sx*.15,-.1+sy*.12,0,.80+sx*.1,-.1+sy*.08,.46,.036)
    cyl(.80,-.1,.45,.2,.045,W('X')); lathe(.72,-.14,.495,[(0,0),(.045,0),(.05,.1),(.045,.1),(.04,.02),(0,.02)],paint('#c9d6d8'))
    for i,(dx,c,l) in enumerate(((-.02,'#c9472f',.21),(.01,'#e2b23a',.25),(.03,'#3f6f8a',.19))):
        tube([(.72+dx*.5,-.14,.52),(.72+dx*2.2,-.15,.52+l)],.007,W('Z')); ball(.72+dx*2.35,-.15,.52+l+.012,.014,paint(c),(1,1,1.8),2)
    pal=poly([(math.cos(a)*.13*(1+.12*math.sin(2*a)),math.sin(a)*.085) for a in [2*math.pi*i/28 for i in range(28)]],-.008,.008,W('X'),.004); pal.rotation_euler=(R(-78),0,R(14)); pal.location=(.87,-.17,.53)
    for i,c in enumerate(['#c9472f','#e2b23a','#4d7f3f','#3f6f8a','#f4ead0']): a=.6+i*.62; ball(.87+math.cos(a)*.085,-.17+math.sin(a)*.045-.01,.55+math.sin(a)*.012,.017,paint(c),(1,1,.5),2)
    shoot('easel',1.82,1.62,cx=.22,elev=6)
def hives():
    def hive(x,y,s,c1,c2):
        b=set(bpy.context.scene.objects)
        for sx in(-1,1):
            for sy in(-1,1): box(sx*.2,sy*.18,0,.05,.05,.17,PALE())
        box(0,-.02,.16,.58,.56,.045,PALE('X')); z=.21
        for i,(h,c) in enumerate(((.24,c1),(.24,c2),(.16,c1))):
            m=mat('hv'+c,*_shade(c),'wood',axis='X',bump=.3); box(0,0,z,.52,.48,h-.008,m,bevel=.01); box(0,-.245,z+h*.52,.15,.02,.04,PALE('X'),bevel=.008); box(0,-.256,z+h*.55,.10,.004,.02,flat('dark','#1a130a'),bevel=0); z+=h
        box(0,-.246,.225,.3,.012,.028,flat('dark','#1a130a'),bevel=0); box(0,-.3,.2,.4,.13,.02,PALE('X'),rot=(10,0,0))
        poly([(-.31,z),(.31,z),(.31,z+.03),(0,z+.17),(-.31,z+.03)],-.26,.26,mat('hv'+c2,*_shade(c2),'wood',axis='X',bump=.3))
        a=math.degrees(math.atan2(.14,.31))
        for sx in(-1,1): box(sx*.165,0,z+.09,.37,.62,.028,mat('tin','#5f6d6a','#93a39c','#cfd8c8','metal',rough=.45,bump=.05,edge=.5),rot=(0,sx*a,0))
        return group(b,rz=0,loc=(x,y,0),s=s)
    hive(-.36,.05,1.0,'#bf9a52','#a9743a'); hive(.38,-.06,.9,'#71845f','#566d50')
    # a few bees
    for i,(x,z) in enumerate([(-.02,.62),(.05,.95),(-.75,.5),(.8,.72),(-.1,.32)]):
        ball(x,-.42,z,.017,flat('bee','#e7a820',rough=.6),(1.5,1,1),2); ball(x+.012,-.42,z,.0175,flat('dk','#2b1c08'),(.4,1.02,1.02),2)
        for s in(-1,1): ball(x-.004+s*.008,-.42,z+.022,.014,flat('wing','#fbf6e4',rough=.3),(.6,.3,1.1),2)
    shoot('hives',1.13,1.62,cz=.54,elev=7)
def clock():
    ir=paint('#23483b'); br=BRASS(); from mathutils import Matrix
    box(0,0,0,.62,.62,.12,STONE(),bevel=.03)
    lathe(0,0,.12,[(0,0),(.25,0),(.25,.05),(.2,.09),(.18,.16),(.2,.2),(.17,.26),(.14,.46),(.155,.5),(.155,.54),(.1,.6),(.075,.68),(.065,.8),(.062,1.72),(.09,1.76),(.09,1.8),(.065,1.84),(.075,1.92),(.13,1.99),(.13,2.03),(0,2.03)],ir)
    for z in(.665,1.9): ring(0,0,z,.1 if z<1 else .1,.016,br)
    for i in range(8): a=2*math.pi*i/8; box(.066*math.sin(a),-.066*math.cos(a),.95,.014,.014,.85,ir,rot=(0,0,math.degrees(a)),bevel=.004)
    for s in(-1,1):
        tube([(s*.06,0,1.72),(s*.2,0,1.78),(s*.26,0,1.93),(s*.17,0,2.0),(s*.12,0,1.92)],.014,ir); ball(s*.12,0,1.92,.024,br)
    zc=2.5; Rr=.41
    cyl(0,0,zc-.0,Rr,.2,ir,rot=(90,0,0)); bpy.context.object.location.z=zc
    ring(0,-.11,zc,Rr-.015,.035,ir,rot=(90,0,0)); ring(0,-.125,zc,Rr-.055,.012,br,rot=(90,0,0))
    f=cyl(0,-.105,zc,Rr-.05,.012,mat('dial','#c9b483','#dccb9c','#ecdfb8','metal',bump=.03,edge=0),rot=(90,0,0),verts=64); f.location.z=zc
    dk=flat('ink','#2a1c10',rough=.6)
    for i in range(12):
        a=2*math.pi*i/12; big=i%3==0; r=Rr-.105; o=box(0,0,0,.026 if big else .014,.008,.075 if big else .045,dk,bevel=.002); o.location=(r*math.sin(a),-.115,zc+r*math.cos(a)); o.rotation_euler=(0,a,0)
    for a,l,w in((R(-52),.17,.03),(R(48),.265,.02)): o=box(0,0,0,w,.008,l,dk,bevel=.004); o.location=(math.sin(a)*l*.42,-.124,zc+math.cos(a)*l*.42); o.rotation_euler=(0,a,0)
    ball(0,-.13,zc,.024,br,(1,.5,1))
    lathe(0,0,zc+Rr-.02,[(0,0),(.17,0),(.17,.03),(.1,.07),(.05,.1),(.035,.13),(.055,.17),(.055,.2),(.02,.25),(.012,.31),(0,.34)],ir); ball(0,0,zc+Rr+.33,.024,br)
    lathe(0,0,zc-Rr-.09,[(0,0),(.09,0),(.13,.05),(.13,.09),(0,.11)],ir)
    shoot('clock',3.27,1.0,elev=2)
def cart():
    W=WOOD; ir=IRON()
    # bed
    z=.52; w=1.35; d=.62
    box(0,0,z,w,d,.05,W('X'))
    for i in range(3):
        for s in(-1,1): box(0,s*d/2,z+.045+i*.105,w+.02,.03,.098,mat('cartg','#3a4a28','#5f713c','#8b9858','wood',axis='X',bump=.3),bevel=.01)
        for s in(-1,1): box(s*w/2,0,z+.045+i*.105,.03,d,.098,MATS['cartg'],bevel=.01)
    for s in(-1,1): box(s*(w/2-.06),-d/2-.02,z-.02,.07,.03,.4,PALE())
    box(0,-d/2-.022,z+.36,w+.08,.05,.04,PALE('X'))
    # handles and prop
    for s in(-1,1):
        o=box(0,0,0,.9,.05,.055,PALE('X')); o.location=(w/2+.27,s*.24,z+.05); o.rotation_euler=(0,R(-9),0); cyl(0,0,0,.032,.16,W('X'),rot=(0,81,0)); bpy.context.object.location=(w/2+.74,s*.24,z+.125)
    box(w/2-.12,-.2,0,.06,.06,.54,PALE()); box(w/2-.12,.2,0,.06,.06,.54,PALE())
    # wheel
    for s in(-1,1):
        cx,cy,cz,Rr=-.22,s*(d/2+.10),.37,.36
        ring(cx,cy,cz,Rr-.03,.032,W('X'),rot=(90,0,0)); ring(cx,cy,cz,Rr-.002,.014,ir,rot=(90,0,0))
        for i in range(10): a=2*math.pi*i/10; o=box(0,0,0,.034,.03,Rr-.08,PALE(),bevel=.006); o.location=(cx+math.sin(a)*(Rr-.03)/2,cy,cz+math.cos(a)*(Rr-.03)/2); o.rotation_euler=(0,a,0)
        cyl(cx,cy,cz,.07,.1,W('X'),rot=(90,0,0)); bpy.context.object.location.z=cz; cyl(cx,cy-.05,cz,.035,.03,ir,rot=(90,0,0)); bpy.context.object.location.z=cz
    shoot('cart',.95,2.36,cx=.3,cz=.47,elev=8)
def stand():
    random.seed(12); W=WOOD; P=PALE; G=GREEN
    w,d,h=1.5,.8,1.72
    for i in range(12): box(-w/2+.0625+i*.125,d/2,0,.12,.03,h,G(),bevel=.006)
    for s in(-1,1):
        for i in range(6): box(s*w/2,-d/2+.07+i*.13,0,.03,.125,h,G(),bevel=.006)
        box(s*(w/2-.01),-d/2,0,.09,.09,h,P(),bevel=.014)
    for i in range(12): box(-w/2+.0625+i*.125,-d/2+.0,.06,.12,.03,.70,G(),bevel=.006)
    box(0,-d/2-.01,0,w+.02,.06,.1,P('X')); box(0,-d/2-.07,.76,w+.1,.26,.05,W('X')); box(0,-d/2,h-.11,w,.07,.11,P('X'))
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,d/2-.06,1.2)); bpy.context.object.scale=(w-.1,.02,.9); bpy.context.object.data.materials.append(mat('inside','#3a2412','#5a3a1e','#7b5430','wood',axis='X'))
    # papers in rows on the counter and pegged on the line
    pc=[CREAM('X'),mat('news','#ab9b79','#cfc09c','#e6dabb','wood',axis='X',bump=.05,edge=.1)]; ink=flat('ink','#4a4034',rough=.9); red=paint('#a8442e')
    def paper(x,y,z,wd,hh,rx,rz=0,pic=True,top=red):
        b=set(bpy.context.scene.objects); box(0,0,0,wd,.012,hh,pc[1],bevel=.003); box(0,-.008,hh*.82,wd*.82,.003,hh*.1,ink if random.random()<.6 else top,bevel=0)
        for k in range(5): box(-wd*.21 if pic else 0,-.008,hh*(.1+.12*k),wd*(.36 if pic else .8),.003,hh*.035,flat('ln','#7d6f57',rough=1),bevel=0)
        if pic: box(wd*.22,-.008,hh*.36,wd*.36,.003,hh*.36,paint(random.choice(['#7c98a4','#8aa06a','#c49a5e'])),bevel=0); [box(wd*.22,-.008,hh*(.1+.12*k),wd*.36,.003,hh*.035,flat('ln','#8a7d66'),bevel=0) for k in range(2)]
        g=group(b,loc=(x,y,z)); g.rotation_euler=(R(rx),0,R(rz))
    for i in range(5): paper(-.56+i*.28,-d/2-.05,.83,.235,.30,-24,random.uniform(-2,2),i%2==0)
    for i in range(4): paper(-.5+i*.335,-d/2+.10,1.18,.25,.33,0,0,i%2==1)
    tube([(-w/2+.05,-d/2+.09,1.53),(0,-d/2+.09,1.505),(w/2-.05,-d/2+.09,1.53)],.006,IRON())
    for i in range(4): box(-.5+i*.335,-d/2+.085,1.47,.02,.02,.06,W())
    # bundles tied with string at the foot
    for x,y,n in((-.52,-d/2-.24,5),(.55,-d/2-.22,3)):
        for k in range(n): box(x+random.uniform(-.012,.012),y,.0+k*.045,.32,.24,.042,pc[1],bevel=.012,rot=(0,0,random.uniform(-4,4)))
        box(x,y,-.001,.022,.246,n*.045+.004,mat('rope','#8d6d3c','#c9a869','#ecd6a0','wood',bump=.4),bevel=.003)
    # striped awning
    n=11; aw=w+.34; ya,za=-d/2+.02,h+.02; yb,zb=-d/2-.52,h-.30; cr=mat('awc','#bda97a','#d8c79c','#e9dcb8','metal',bump=.1,edge=.05); rd=mat('awr','#74301f','#9c452e','#bd6a4c','metal',bump=.1,edge=.05)
    for i in range(n):
        x0=-aw/2+aw*i/n; x1=x0+aw/n; m=rd if i%2==0 else cr; K=8; v=[];f=[]
        for k in range(K+1):
            t=k/K; y=ya+(yb-ya)*t; z=za+(zb-za)*t+.05*math.sin(math.pi*t); v+=[(x0,y,z),(x1,y,z)]
        for k in range(K): f.append((2*k,2*k+1,2*k+3,2*k+2))
        # scalloped edge
        base=len(v); sc=8
        for q in range(sc+1): u=q/sc; v.append((x0+(x1-x0)*u,yb-.004,zb-.07-.045*math.sin(math.pi*u)))
        for q in range(sc+1): u=q/sc; v.append((x0+(x1-x0)*u,yb,zb))
        for q in range(sc): f.append((base+q,base+q+1,base+sc+1+q+1,base+sc+1+q))
        me=bpy.data.meshes.new('aw'); me.from_pydata(v,[],f); o=bpy.data.objects.new('aw',me); bpy.context.collection.objects.link(o); me.materials.append(m); md=o.modifiers.new('s','SOLIDIFY'); md.thickness=.012
        for p in me.polygons: p.use_smooth=True
    for s in(-1,1): tube([(s*(aw/2-.03),yb,zb-.02),(s*(w/2),-d/2,1.28)],.013,IRON())
    # roof and a name board with a paper's shape, no words
    shingles(-w/2-.12,w/2+.12,-d/2-.05,h+.0,.1,h+.40,SHING(),5); box(0,.1,h+.39,w+.26,.09,.05,SHING())
    for s in(-1,1): poly([(s*(w/2+.02)-.02,h),(s*(w/2+.02)+.02,h),(s*(w/2+.02)+.02,h+.34),(s*(w/2+.02)-.02,h+.34)],.0,.1,G())
    box(0,-d/2-.09,h+.12,.74,.05,.24,mat('sgn','#3a2010','#5e3819','#7d4e26','wood',axis='X')); box(0,-d/2-.12,h+.145,.68,.012,.19,mat('sgn2','#4a2a14','#6d411f','#8a5a2c','wood',axis='X'),bevel=.01)
    for i,(x,ww) in enumerate(((-.18,.16),(.02,.18),(.2,.12))): box(x,-d/2-.13,h+.215,ww,.006,.05,BRASS(),bevel=.012)
    box(0,-d/2-.13,h+.175,.5,.006,.014,BRASS(),bevel=.004)
    # lanterns at both ends
    for s in(-1,1):
        x=s*(w/2+.0); y=-d/2-.12; box(x,y+.05,1.30,.03,.1,.025,IRON()); box(x,y,1.12,.085,.085,.14,flat('glow','#ffb94f',emit=.9)); box(x,y,1.255,.115,.115,.02,IRON()); box(x,y,1.1,.105,.105,.02,IRON()); lathe(x,y,1.275,[(0,0),(.05,0),(.02,.04),(0,.05)],IRON())
        for a in(-1,1):
            for c in(-1,1): box(x+a*.043,y+c*.043,1.12,.012,.012,.14,IRON(),bevel=.002)
    shoot('stand',2.18,1.92,elev=6)
if __name__=='__main__':
    n=sys.argv[-1]; reset()
    import inspect
    orig=kit.shoot
    def s2(name,h,w=None,**k): orig(name,h,w,px=int(os.environ.get('PX','760')),spp=int(os.environ.get('SPP','40')),**k)
    globals()['shoot']=s2; globals()[n]()
