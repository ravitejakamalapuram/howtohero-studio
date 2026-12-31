import bpy, sys, os, math, random
from mathutils import Vector
W,H=720,1280
def reset(samples, transform='Standard', denoise=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S=bpy.context.scene; S.render.engine='CYCLES'; c=S.cycles
    c.samples=samples; c.use_denoising=denoise; c.transparent_max_bounces=64; c.use_adaptive_sampling=True
    S.render.resolution_x,S.render.resolution_y=W,H
    S.view_settings.view_transform=transform
    S.render.image_settings.file_format='PNG'
    S.world=bpy.data.worlds.new('w'); S.world.use_nodes=True
    return S
def srgb(h):
    h=h.lstrip('#'); f=lambda v: v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4
    return tuple(f(int(h[i:i+2],16)/255) for i in (0,2,4))+(1,)
def nodes(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear()
    return m,t,t.nodes.new('ShaderNodeOutputMaterial')
def emit(col, s=1.0):
    m,t,o=nodes('e'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=srgb(col); e.inputs[1].default_value=s
    t.links.new(e.outputs[0],o.inputs[0]); return m
def pbr(col, rough=0.6):
    m,t,o=nodes('p'); p=t.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value=srgb(col); p.inputs['Roughness'].default_value=rough
    t.links.new(p.outputs[0],o.inputs[0]); return m
def obj(mat, o=None, smooth=True):
    o=o or bpy.context.object
    o.data.materials.clear(); o.data.materials.append(mat)
    if smooth and o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
    return o
def mesh(name, verts, faces, mat, smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata(verts,[],faces); me.update()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    return obj(mat,o,smooth)
def sphere(loc,r,mat,sub=3):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=r,location=loc); return obj(mat)
def cyl(loc,r,d,mat,n=48,rot=(0,0,0),bev=0):
    bpy.ops.mesh.primitive_cylinder_add(vertices=n,radius=r,depth=d,location=loc,rotation=rot); o=obj(mat,smooth=False)
    if bev:
        m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3
    return o
def cube(loc,size,mat,rot=(0,0,0),bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); obj(mat,o,False)
    if bev:
        m=o.modifiers.new('b','BEVEL'); m.width=bev; m.segments=3
    return o
def camera(lens=50):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('cam',c)
    bpy.context.collection.objects.link(o); bpy.context.scene.camera=o; return o
def aim(cam,pos,target):
    cam.location=pos; cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def ease(a,b,t):
    x=min(1,max(0,(t-a)/(b-a))); return x*x*(3-2*x)
def lerp(a,b,x): return a+(b-a)*x
def run(name, update, fps, secs=10):
    os.makedirs(f'out/{name}',exist_ok=True); S=bpy.context.scene
    frames=range(int(secs*fps))
    if len(sys.argv)>1: frames=[int(float(x)*fps) for x in sys.argv[1:]]
    for f in frames:
        update(f/fps); S.render.filepath=os.path.abspath(f'out/{name}/{f:04d}.png')
        bpy.ops.render.render(write_still=True)
