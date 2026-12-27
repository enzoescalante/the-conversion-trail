# Shared kit for the trail's landmarks: painted-look materials, simple parts, light, camera, render.
import bpy, math, random, sys, os
from mathutils import Vector
R=math.radians
OUT=os.environ.get('OUT','out')
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
MATS={}
def _hex(h):
    h=h.lstrip('#'); c=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple((x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for x in c)+(1,)
def mat(name,dark,mid,light,kind='wood',rough=.7,bump=.45,scale=1.0,axis='Z',metal=0,edge=.35,emit=0):
    """dark/mid/light hex: painted value steps. kind sets the brush pattern."""
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links; N.clear()
    out=N.new('ShaderNodeOutputMaterial'); b=N.new('ShaderNodeBsdfPrincipled'); L.new(b.outputs[0],out.inputs[0])
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'],mp.inputs[0])
    oi=N.new('ShaderNodeObjectInfo'); addv=N.new('ShaderNodeVectorMath'); addv.operation='ADD'
    L.new(mp.outputs[0],addv.inputs[0]); mul=N.new('ShaderNodeVectorMath'); mul.operation='SCALE'; 
    comb=N.new('ShaderNodeCombineXYZ'); 
    for i in range(3): L.new(oi.outputs['Random'],comb.inputs[i])
    L.new(comb.outputs[0],mul.inputs[0]); mul.inputs['Scale'].default_value=37.0; L.new(mul.outputs[0],addv.inputs[1])
    s=scale
    if kind=='wood':
        st={'X':(1.6*s,26*s,26*s),'Y':(26*s,1.6*s,26*s),'Z':(26*s,26*s,1.6*s)}[axis]; mp.inputs['Scale'].default_value=st
    elif kind=='stone': mp.inputs['Scale'].default_value=(5*s,)*3
    elif kind=='leaf': mp.inputs['Scale'].default_value=(9*s,)*3
    else: mp.inputs['Scale'].default_value=(3*s,)*3
    n=N.new('ShaderNodeTexNoise'); n.inputs['Detail'].default_value=7; n.inputs['Roughness'].default_value=.62; n.inputs['Scale'].default_value=1.0; L.new(addv.outputs[0],n.inputs['Vector'])
    if kind in('wood',): n.inputs['Distortion'].default_value=.6
    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Detail'].default_value=3; n2.inputs['Scale'].default_value=2.2*s; L.new(tc.outputs['Object'],n2.inputs['Vector'])
    ramp=N.new('ShaderNodeValToRGB'); e=ramp.color_ramp.elements; e[0].position=.36; e[0].color=_hex(dark); e[1].position=.66; e[1].color=_hex(light); k=ramp.color_ramp.elements.new(.5); k.color=_hex(mid)
    L.new(n.outputs['Fac'],ramp.inputs[0])
    # broad warm/cool patches, like glazes
    hsv=N.new('ShaderNodeHueSaturation'); L.new(ramp.outputs[0],hsv.inputs['Color']); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.3; mr.inputs[2].default_value=.7; mr.inputs[3].default_value=.80; mr.inputs[4].default_value=1.18; L.new(n2.outputs['Fac'],mr.inputs[0]); L.new(mr.outputs[0],hsv.inputs['Value'])
    # each piece a touch lighter or darker
    mr3=N.new('ShaderNodeMapRange'); mr3.inputs[3].default_value=.86; mr3.inputs[4].default_value=1.12; L.new(oi.outputs['Random'],mr3.inputs[0]); hsv2=N.new('ShaderNodeHueSaturation'); L.new(hsv.outputs[0],hsv2.inputs['Color']); L.new(mr3.outputs[0],hsv2.inputs['Value'])
    # painted edges: light on the edge, dark in the corners
    bev=N.new('ShaderNodeBevel'); bev.samples=6; bev.inputs['Radius'].default_value=.022; geo=N.new('ShaderNodeNewGeometry'); dot=N.new('ShaderNodeVectorMath'); dot.operation='DOT_PRODUCT'; L.new(bev.outputs[0],dot.inputs[0]); L.new(geo.outputs['Normal'],dot.inputs[1])
    em=N.new('ShaderNodeMapRange'); em.inputs[1].default_value=.995; em.inputs[2].default_value=.86; em.inputs[3].default_value=0; em.inputs[4].default_value=1; L.new(dot.outputs['Value'],em.inputs[0])
    em2=N.new('ShaderNodeMath'); em2.operation='MULTIPLY'; em2.inputs[1].default_value=edge; L.new(em.outputs[0],em2.inputs[0])
    mix=N.new('ShaderNodeMix'); mix.data_type='RGBA'; L.new(em2.outputs[0],mix.inputs[0]); L.new(hsv2.outputs[0],mix.inputs[6]); lt=_hex(light); mix.inputs[7].default_value=tuple(min(1,x*1.25+.05) for x in lt[:3])+(1,)
    ao=N.new('ShaderNodeAmbientOcclusion'); ao.samples=8; ao.inputs['Distance'].default_value=.16; aor=N.new('ShaderNodeMapRange'); aor.inputs[1].default_value=.25; aor.inputs[2].default_value=.95; aor.inputs[3].default_value=.38; aor.inputs[4].default_value=1; L.new(ao.outputs['AO'],aor.inputs[0])
    mm=N.new('ShaderNodeMix'); mm.data_type='RGBA'; mm.blend_type='MULTIPLY'; mm.inputs[0].default_value=1; L.new(mix.outputs[2],mm.inputs[6]); cc=N.new('ShaderNodeCombineColor'); 
    for i,p in enumerate((1.0,.96,.92)):
        q=N.new('ShaderNodeMath'); q.operation='POWER'; q.inputs[1].default_value=2-p if i else 1; L.new(aor.outputs[0],q.inputs[0]); L.new(q.outputs[0],cc.inputs[i])
    L.new(cc.outputs[0],mm.inputs[7]); L.new(mm.outputs[2],b.inputs['Base Color'])
    if emit: L.new(mm.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if bump:
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; L.new(n.outputs['Fac'],bp.inputs['Height']); L.new(bev.outputs[0],bp.inputs['Normal']); L.new(bp.outputs[0],b.inputs['Normal'])
    MATS[name]=m; return m
def flat(name,hexc,emit=0,rough=.5,metal=0,alpha=1):
    if name in MATS: return MATS[name]
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=_hex(hexc); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Alpha'].default_value=alpha
    if emit: b.inputs['Emission Color'].default_value=_hex(hexc); b.inputs['Emission Strength'].default_value=emit
    MATS[name]=m; return m
# the trail's palette
def WOOD(ax='Z'): return mat('wood'+ax,'#6e4320','#a9713a','#d9a663','wood',axis=ax)
def PALE(ax='Z'): return mat('pale'+ax,'#7d5830','#b08a58','#dcbd88','wood',axis=ax)
def DARKW(ax='Z'): return mat('darkw'+ax,'#3a2010','#5e3819','#8a5a2c','wood',axis=ax)
def GREEN(ax='Z'): return mat('green'+ax,'#333d20','#5c6a38','#8d9456','wood',axis=ax,bump=.18)
def IRON(): return mat('iron','#1f1d18','#39352a','#6a6048','metal',rough=.42,bump=.08,metal=.35,edge=.55)
def PGREEN(): return mat('pgreen','#17382a','#2b5a41','#5b8c66','metal',rough=.4,bump=.06,edge=.5)
def BRASS(): return mat('brass','#7a5416','#c2912f','#f3d675','metal',rough=.32,bump=.05,metal=.5,edge=.5)
def STONE(): return mat('stone','#8d7a58','#bda981','#e4d4ab','stone',rough=.85,bump=.35)
def SHING(): return mat('shing','#5a3a22','#8f6640','#bd8d58','wood',axis='Y',scale=.55,bump=.5)
def RED(ax='Z'): return mat('red'+ax,'#7a2a1c','#b8472f','#e0785a','wood',axis=ax,bump=.12)
def CREAM(ax='Z'): return mat('cream'+ax,'#cbb585','#efe0b8','#fff5d8','wood',axis=ax,bump=.1)
def _fin(o,m,bevel,seg=3,smooth=True):
    if m: o.data.materials.clear(); o.data.materials.append(m)
    if bevel:
        md=o.modifiers.new('b','BEVEL'); md.width=bevel; md.segments=seg; md.limit_method='ANGLE'; md.angle_limit=R(35)
    if smooth:
        for p in o.data.polygons: p.use_smooth=True
        md=o.modifiers.new('wn','WEIGHTED_NORMAL'); md.keep_sharp=True
    return o
def box(x,y,z,w,d,h,m,rot=(0,0,0),bevel=.012,wob=0):
    """centre x,y; z is the bottom"""
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,y,z+h/2)); o=bpy.context.object; o.scale=(w,d,h); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.rotation_euler=[R(a) for a in rot]
    if wob:
        for v in o.data.vertices: v.co+=Vector([random.uniform(-wob,wob) for _ in range(3)])
    return _fin(o,m,bevel)
def cyl(x,y,z,r,h,m,r2=None,rot=(0,0,0),verts=48,bevel=.01):
    bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r,radius2=r if r2 is None else r2,depth=h,location=(x,y,z+h/2)); o=bpy.context.object; o.rotation_euler=[R(a) for a in rot]; return _fin(o,m,bevel)
def ball(x,y,z,r,m,s=(1,1,1),sub=4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=(x,y,z)); o=bpy.context.object; o.scale=s; return _fin(o,m,0)
def ring(x,y,z,R1,r,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R1,minor_radius=r,major_segments=72,minor_segments=16,location=(x,y,z)); o=bpy.context.object; o.rotation_euler=[R(a) for a in rot]; return _fin(o,m,0)
def lathe(x,y,z,prof,m,seg=64):
    """prof: (radius, height) pairs from the bottom"""
    v=[];f=[];n=len(prof)
    for r,h in prof:
        for i in range(seg): a=2*math.pi*i/seg; v.append((r*math.cos(a),r*math.sin(a),h))
    for j in range(n-1):
        for i in range(seg): k=(i+1)%seg; f.append((j*seg+i,j*seg+k,(j+1)*seg+k,(j+1)*seg+i))
    me=bpy.data.meshes.new('l'); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('l',me); o.location=(x,y,z); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active=o; return _fin(o,m,.004,2)
def poly(pts,y0,y1,m,bevel=.01):
    """a flat outline in x,z pushed from y0 to y1"""
    n=len(pts); v=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]; f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
    me=bpy.data.meshes.new('p'); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new('p',me); bpy.context.collection.objects.link(o)
    import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
    return _fin(o,m,bevel)
def tube(pts,r,m,cyc=False):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1); s.use_cyclic_u=cyc
    for p,c in zip(s.bezier_points,pts): p.co=c; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(o); cu.materials.append(m); cu.use_fill_caps=True; return o
def shingles(x0,x1,yb,zb,yt,zt,m,rows=6,wide=.13,thick=.034,over=1.4):
    """rows of shingles on a slope from (yb,zb) at the eave to (yt,zt) at the ridge"""
    ang=math.atan2(zt-zb,yt-yb); ln=math.hypot(zt-zb,yt-yb); dl=ln/rows
    for r in range(rows):
        c=(r+.5)/rows; y=yb+(yt-yb)*c; z=zb+(zt-zb)*c; x=x0-(wide*.5 if r%2 else 0)
        while x<x1-.01:
            w=wide*random.uniform(.8,1.2); a=max(x,x0); b=min(x+w,x1)
            if b-a>.02:
                bpy.ops.mesh.primitive_cube_add(size=1,location=((a+b)/2,y-math.sin(ang)*(-.5+0)*thick*0,z+thick*.7)); o=bpy.context.object; o.scale=(b-a-.005,dl*over,thick); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
                o.rotation_euler=(ang-R(7)+R(random.uniform(-1.2,1.2)),0,R(random.uniform(-1,1))); _fin(o,m,.006,2)
            x+=w
def leafclump(x,y,z,r,cols,n=70,size=.07,flat_=.8,seed=1):
    rnd=random.Random(seed); mats=[mat('lf'+c,*_shade(c),'leaf',bump=.1,edge=.15) for c in cols]
    for i in range(n):
        u=rnd.random()*2*math.pi; v=math.acos(rnd.uniform(-.25,1)); rr=r*rnd.uniform(.72,1.02); p=Vector((math.sin(v)*math.cos(u),math.sin(v)*math.sin(u),math.cos(v)*flat_))*rr
        s=size*rnd.uniform(.7,1.25); me=bpy.data.meshes.new('lf'); me.from_pydata([(0,0,0),(-.45*s,0,.55*s),(0,.12*s,.6*s),(.45*s,0,.55*s),(0,0,1.25*s)],[],[(0,2,1),(0,3,2),(1,2,4),(2,3,4)]); o=bpy.data.objects.new('lf',me); bpy.context.collection.objects.link(o)
        o.location=Vector((x,y,z))+p; d=(p.normalized()+Vector((rnd.uniform(-.5,.5),rnd.uniform(-.7,.1),rnd.uniform(-.2,.6)))).normalized(); o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y'); me.materials.append(mats[rnd.randrange(len(mats))])
def _shade(c):
    h=c.lstrip('#'); r=[int(h[i:i+2],16) for i in (0,2,4)]; f=lambda k:'#'+''.join('%02x'%max(0,min(255,int(v*k))) for v in r); return f(.62),c,f(1.3)
def flower(x,y,z,r,col,mid='#e8a92c',face=(0,-1,.35),petals=9):
    q=Vector(face).normalized().to_track_quat('Z','Y'); m=mat('pt'+col,*_shade(col),'leaf',bump=.05,edge=.1)
    for i in range(petals):
        a=2*math.pi*i/petals; me=bpy.data.meshes.new('pe'); w=r*.36; me.from_pydata([(0,0,0),(-w,r*.55,.06*r),(0,r*.55,.14*r),(w,r*.55,.06*r),(0,r,0)],[],[(0,2,1),(0,3,2),(1,2,4),(2,3,4)]); o=bpy.data.objects.new('pe',me); bpy.context.collection.objects.link(o); me.materials.append(m)
        from mathutils import Quaternion
        o.rotation_mode='QUATERNION'; o.rotation_quaternion=q@Quaternion((0,0,1),a); o.location=(x,y,z)
    b=ball(x+face[0]*.02,y+face[1]*r*.12,z+.0,r*.26,mat('mid'+mid,*_shade(mid),'leaf',bump=.3),sub=2)
def turf(w,d=.35,n=90,seed=3,x=0,y=-.05):
    """a few blades and leaves where it meets the lawn"""
    rnd=random.Random(seed); ms=[mat('gr'+c,*_shade(c),'leaf',bump=0,edge=0) for c in('#6f8a2c','#8fa53a','#59742a','#b0b548')]
    for i in range(n):
        px=x+rnd.uniform(-w/2,w/2); py=y+rnd.uniform(-d/2,d/2); h=rnd.uniform(.05,.13); b=.008; l=rnd.uniform(-.05,.05)
        me=bpy.data.meshes.new('gb'); me.from_pydata([(-b,0,0),(b,0,0),(l*.5+b*.7,-.01,h*.6),(l*.5-b*.7,-.01,h*.6),(l,-.02,h)],[],[(0,1,2,3),(3,2,4)]); o=bpy.data.objects.new('gb',me); o.location=(px,py,0); bpy.context.collection.objects.link(o); me.materials.append(ms[rnd.randrange(4)])
def group(objs_before,rz=0,loc=(0,0,0),s=1):
    new=[o for o in bpy.context.scene.objects if o not in objs_before]; e=bpy.data.objects.new('g',None); bpy.context.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.rotation_euler=(0,0,R(rz)); e.location=loc; e.scale=(s,)*3; return e
def shoot(name,h,w=None,cz=None,px=900,spp=96,elev=7,cx=0):
    """h: height of the thing in metres, framed with a little room"""
    sc=bpy.context.scene; w=w or h; cz=h/2 if cz is None else cz
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); bpy.context.collection.objects.link(co); sc.camera=co; cam.lens=135; D=16*max(h,w)/1.9; cam.sensor_width=36
    tgt=Vector((cx,0,cz)); co.location=tgt+Vector((0,-D*math.cos(R(elev)),D*math.sin(R(elev)))); co.rotation_euler=(tgt-co.location).to_track_quat('-Z','Y').to_euler()
    fw=w*1.12; fh=h*1.12; W=int(px*fw/fh) if fh>=fw else px; H=px if fh>=fw else int(px*fh/fw); cam.sensor_fit='HORIZONTAL'; cam.lens=36*D/fw
    def sun(rot,e,col,ang):
        l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=col; l.angle=R(ang); o=bpy.data.objects.new('s',l); o.rotation_euler=[R(a) for a in rot]; bpy.context.collection.objects.link(o)
    sun((50,0,-44),3.3,(1,.80,.54),5); sun((60,0,55),.7,(.72,.82,1),40); sun((-40,10,-150),1.6,(1,.78,.5),10)
    wd=bpy.data.worlds.new('w'); sc.world=wd; wd.use_nodes=True; nt=wd.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-1; nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs[2],mr.inputs[0]); nt.links.new(mr.outputs[0],rp.inputs[0]); e=rp.color_ramp.elements; e[0].color=(.20,.25,.07,1); e[0].position=.4; e[1].color=(.62,.74,.95,1); e[1].position=.75; k=e.new(.52); k.color=(.75,.68,.48,1); nt.links.new(rp.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.55
    # catches shadow and bounce, unseen
    bpy.ops.mesh.primitive_plane_add(size=60); g=bpy.context.object; g.data.materials.append(flat('lawn','#8aa03c',rough=1)); g.visible_camera=False
    r=sc.render; r.engine='CYCLES'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5; sc.cycles.device='CPU'; r.film_transparent=True; r.resolution_x=W; r.resolution_y=H; r.image_settings.file_format='PNG'; r.image_settings.color_mode='RGBA'; sc.view_settings.view_transform='Standard'; sc.view_settings.look='None'; sc.view_settings.exposure=0; r.filepath=f'{OUT}/{name}.raw.png'; r.threads_mode='FIXED'; r.threads=int(os.environ.get('TH','4'))
    bpy.ops.render.render(write_still=True); print('DONE',name,W,H)
