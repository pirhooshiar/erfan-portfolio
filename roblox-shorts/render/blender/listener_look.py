"""The Listener, first look: python3 listener_look.py 1|2 720x1280 OUTDIR (1 = face, 2 = hallway with a kid)"""
import bpy,math,random,sys
from mathutils import Vector as V
random.seed(4); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; C=bpy.context
def mat(n,c,r=.5,em=0,sss=0,bump=0,c2=None):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=next(x for x in t.nodes if x.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    if em: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=em
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.2,.08,.06)
    if bump:
        tc=t.nodes.new('ShaderNodeTexCoord'); n1=t.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=4.5; n1.inputs['Detail'].default_value=9
        mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,1.6); t.links.new(tc.outputs['Object'],mp.inputs[0]); t.links.new(mp.outputs[0],n1.inputs['Vector'])
        bp=t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.05; t.links.new(n1.outputs[0],bp.inputs['Height']); t.links.new(bp.outputs[0],b.inputs['Normal'])
        cr=t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.68; cr.color_ramp.elements[0].color=(*c2,1); cr.color_ramp.elements[1].color=(*c,1); t.links.new(n1.outputs[0],cr.inputs[0]); t.links.new(cr.outputs[0],b.inputs['Base Color'])
    return m
skin=mat('skin',(.50,.52,.50),.38,sss=.25,bump=.35,c2=(.20,.21,.24)); black=mat('black',(.004,.002,.003),.3); gum=mat('gum',(.16,.02,.03),.2); tooth=mat('tooth',(.86,.82,.68),.18); eyew=mat('eye',(.95,.95,.88),.08,em=.5); pup=mat('pup',(0,0,0),.05)
# body: metaballs, so limbs melt into each other with no seams
mb=bpy.data.metaballs.new('b'); mb.resolution=.045; mb.render_resolution=.045; mb.threshold=.35; bo=bpy.data.objects.new('b',mb); sc.collection.objects.link(bo)
def ball(p,r,s=(1,1,1)):
    e=mb.elements.new(type='ELLIPSOID'); e.co=p; e.radius=r*1.55; e.size_x,e.size_y,e.size_z=s
def limb(pts,r0,r1,n=16):
    pts=[V(p) for p in pts]; N=n*(len(pts)-1)
    for i in range(N+1):
        u=i/n; k=min(int(u),len(pts)-2); f=u-k; ball(pts[k].lerp(pts[k+1],f),r0+(r1-r0)*i/N)
H=V((0,-.22,4.55))
ball(H+V((0,.02,.16)),.50,(.76,.92,1.3)); ball(H+V((0,-.03,-.22)),.42,(.86,.85,1.0))
for s in(-1,1): ball(H+V((s*.24,-.25,.0)),.14); ball(H+V((s*.17,-.34,.30)),.13,(1.4,.7,.6))
limb([H+V((0,.12,-.45)),(0,.10,3.55),(0,.12,3.1)],.13,.17); limb([(0,.12,3.2),(0,.05,2.5),(0,.05,1.9)],.33,.20)
for s in(-1,1):
    limb([(s*.2,.1,3.28),(s*.62,.1,3.2),(s*.86,0,2.2),(s*.72,-.35,1.25)],.15,.085)
    for f in range(4):
        a=(f-1.5)*.13; limb([(s*.72+a,-.36,1.2),(s*.72+a*1.7,-.42,.88),(s*.72+a*1.5,-.36,.52)],.062,.050,16)
    limb([(s*.14,.05,1.9),(s*.26,-.02,1.0),(s*.24,.08,.08)],.16,.09)
    limb([(s*.24,.02,.06),(s*.26,-.3,.05)],.09,.06,8)
C.view_layer.objects.active=bo; bo.select_set(True); bpy.ops.object.convert(target='MESH'); bo=C.object; bo.data.materials.append(skin); bpy.ops.object.shade_smooth()
def ico(p,s,m,seg=4,rot=(0,0,0)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=seg,radius=1,location=p,rotation=rot); o=C.object; o.scale=s; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
# ears: big ribbed bowls
for s in(-1,1):
    vs,fs=[],[];n,k=28,9
    for j in range(k+1):
        for i in range(n):
            a=2*math.pi*i/n; r=j/k; x=math.cos(a)*r*.34; up=max(0,math.sin(a)); x*=1-.55*up**2; z=math.sin(a)*r*((1.25+.10*math.sin(a*23)*r) if math.sin(a)>0 else .40); d=.24*(1-r**2)-.05*math.cos(r*16)*(.3+r*.6)*.5
            vs.append((x,d,z))
    for j in range(k):
        for i in range(n): fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    me=bpy.data.meshes.new('ear'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('ear',me); sc.collection.objects.link(o); me.materials.append(skin)
    o.location=H+V((s*.56,.10,.16)); o.rotation_euler=(.12,s*.42,s*.50); C.view_layer.objects.active=o
    m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.05; m=o.modifiers.new('u','SUBSURF'); m.levels=m.render_levels=2
    for q in me.polygons:q.use_smooth=True
# ray to the surface of the head
dg=C.evaluated_depsgraph_get()
def surf(x,z):
    ok,p,n,_=bo.ray_cast(V((x,-4,z)),V((0,1,0))); return (p,n) if ok else (V((x,-.5,z)),V((0,-1,0)))
# the smile: a wide arc of long thin teeth, corners up by the eyes
W=.40
def arc(u): return u*W, H.z-.34+.40*abs(u)**2.0
def lip(u): return .125*(1-abs(u)**3)+.006
vs=[];fs=[];n=60
for i in range(n+1):
    u=-1+2*i/n; x,z=arc(u); h=lip(u)
    for t in(-1,-.5,0,.5,1):
        p,_n=surf(x,z+t*h); vs.append(p+V((0,-.012,0)))
for i in range(n):
    for j in range(4): a=i*5+j; fs.append((a,a+1,a+6,a+5))
me=bpy.data.meshes.new('m'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); me.materials.append(black)
nT=17
for row in(1,-1):
    for i in range(nT):
        k=.5 if row<0 else 0; u=-.86+1.72*(i+k)/(nT-.5); x,z=arc(u); h=lip(u); L=h*random.uniform(.93,1.03); w=W*1.72/nT*(1-.35*abs(u)**3)*random.uniform(.90,.98)
        p,nn=surf(x,z+row*L*.5); bpy.ops.mesh.primitive_cube_add(size=1,location=p+V((0,-.012+random.uniform(-.008,.004),0))); o=C.object; o.scale=(w,.05,L); o.rotation_euler=(0,random.uniform(-.06,.06)-.0,math.atan2(nn.x,-nn.y)); bpy.ops.object.transform_apply(location=False,rotation=False); m=o.modifiers.new('b','BEVEL'); m.width=.016; m.segments=3; o.data.materials.append(tooth); bpy.ops.object.shade_smooth()
for row in(1,-1):  # one smooth lip, no beads
    cu=bpy.data.curves.new('l','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.021; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); sp.points.add(48)
    for i in range(49):
        u=-1+i/24; x,z=arc(u); q=surf(x,z+row*lip(u))[0]; sp.points[i].co=(q.x,q.y-.018,q.z,1); sp.points[i].radius=1-.6*abs(u)**4
    o=bpy.data.objects.new('l',cu); sc.collection.objects.link(o); cu.materials.append(gum)
# eyes: deep dark sockets, small round staring eyes
for s in(-1,1):
    p,_n=surf(s*.185,H.z+.17); ico(p+V((0,.015,0)),(.135,.05,.150),black,4); ico(p+V((0,-.035,0)),(.074,.05,.078),eyew,4); ico(p+V((0,-.083,0)),(.019,.008,.021),pup,3)
# a block kid and a hallway so the size reads
def box(p,s,m,bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1,location=p); o=C.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False); b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; o.data.materials.append(m); return o
wall=mat('wall',(.10,.16,.34),.8); floor=mat('floor',(.16,.10,.09),.45); door=mat('door',(.30,.06,.07),.6); trim=mat('trim',(.35,.38,.5),.6)
box((0,-2,-.05),(6,16,.1),floor,.001); box((-2.1,-2,3),(.2,16,6),wall,.001); box((2.1,-2,3),(.2,16,6),wall,.001); box((0,2.6,3),(4.4,.2,6),wall,.001); box((0,2.45,1.6),(1.5,.1,3.2),door)
for y in(-4,-1,1.5):
    for s in(-1,1): box((s*1.97,y,2.3),(.06,.9,1.2),trim)
def spot(p,t,e,ang,c,b=.6,size=.1):
    l=bpy.data.lights.new('l','SPOT'); l.energy=e; l.spot_size=ang; l.spot_blend=b; l.color=c; l.shadow_soft_size=size; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o); return o
def area(p,t,e,s,c):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=s; l.color=c; o=bpy.data.objects.new('a',l); o.location=p; o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
spot((.95,-2.2,1.35),(0,-.2,4.1),620,.95,(1,.93,.78)); area((-1.6,1.9,5.4),(0,0,4),110,1.2,(.25,.45,1)); area((1.6,1.9,3.4),(0,0,3),70,1.2,(.55,.25,1)); area((0,-5,5.8),(0,0,2),45,4,(.35,.5,1))
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.02,.05,1)
sc.render.engine='BLENDER_EEVEE' if 'BLENDER_EEVEE' in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties['engine'].enum_items] else 'BLENDER_EEVEE_NEXT'
sc.eevee.taa_render_samples=24; sc.view_settings.view_transform='AgX' ; sc.render.image_settings.file_format='JPEG'; sc.render.resolution_x,sc.render.resolution_y=int(sys.argv[-2].split('x')[0]),int(sys.argv[-2].split('x')[1])
cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
def shot(p,t,lens,out,roll=0):
    co.location=p; q=(V(t)-V(p)).to_track_quat('-Z','Y'); co.rotation_euler=q.to_euler(); co.rotation_euler.rotate_axis('Z',roll); cam.lens=lens; sc.render.filepath=out; bpy.ops.render.render(write_still=True)
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import cast
kid=cast.make(sc,'max',('smile',)); kid.pose(dict(aR=(78,4,0),aL=(12,8,0))); kid.place(.42,-2.9,180,scale=.34)
C.view_layer.update(); hp=kid.hand('R'); box((hp.x,hp.y+.12,hp.z),(.12,.34,.12),mat('fl',(.9,.7,.1),.4),.02)
d=sys.argv[-1]; k=sys.argv[-3]
if k=='1': shot((.0,-3.1,4.1),(0,0,4.42),50,d+'/m1.jpg',.05)
else: shot((-.25,-7.6,1.25),(.05,0,2.5),32,d+'/m2.jpg')
