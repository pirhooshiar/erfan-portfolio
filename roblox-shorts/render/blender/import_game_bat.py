"""Import the in-game Shadow Bat mesh (the same 3D model the Roblox game uses) for the renders.
Splits the wings off as WingL / WingR with origins at the shoulders so the renderer can flap them.
Usage: bpyenv/bin/python blender/import_game_bat.py -- <game_bat_source.glb> assets/shadow_bat.glb
(The source .glb is the image-to-3D model the game mesh was uploaded from; not kept in the repo.)"""
import bpy, bmesh, sys, math
from mathutils import Vector
src, out = sys.argv[-2], sys.argv[-1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
meshes=[o for o in bpy.data.objects if o.type=='MESH']
for o in bpy.data.objects: o.select_set(o in meshes)
bpy.context.view_layer.objects.active=meshes[0]
if len(meshes)>1: bpy.ops.object.join()
body=bpy.context.view_layer.objects.active
bpy.ops.object.parent_clear(type='CLEAR_KEEP_TRANSFORM'); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
for o in list(bpy.data.objects):
    if o.type!='MESH': bpy.data.objects.remove(o)
body.name="Body"
def is_wing(f, side):
    c=f.calc_center_median()
    return (side*c.x>0.56 and c.z<0.2) or (side*c.x>0.38 and -0.47<c.z<-0.17)
for side,name in ((1,"WingL"),(-1,"WingR")):
    bm=bmesh.new(); bm.from_mesh(body.data)
    for f in bm.faces: f.select=is_wing(f,side)
    bm.to_mesh(body.data); bm.free()
    bpy.context.view_layer.objects.active=body; body.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.separate(type='SELECTED'); bpy.ops.object.mode_set(mode='OBJECT')
    w=[o for o in bpy.context.selected_objects if o!=body][0]; w.name=name
    bpy.context.scene.cursor.location=(side*0.42,0,-0.25)
    for o in bpy.data.objects: o.select_set(o==w)
    bpy.context.view_layer.objects.active=w
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    w.select_set(False)
root=bpy.data.objects.new("shadow_bat",None); bpy.context.scene.collection.objects.link(root)
for o in bpy.data.objects:
    if o.type=='MESH': o.parent=root
# shrink textures to keep the file small
for im in bpy.data.images:
    if im.size[0]>1024: im.scale(1024,1024)
bpy.ops.export_scene.gltf(filepath=out, export_format='GLB', export_image_format='JPEG', export_jpeg_quality=85)
for o in bpy.data.objects: print("OBJ", o.name, o.type, len(o.data.polygons) if o.type=='MESH' else '', tuple(round(v,2) for v in o.location))
