import sys,os,math,random
from common import *
TEX='/tmp/l3d/real_gr/tex'
def setup(samples,scale):
    S=reset(samples,transform='AgX',denoise=True); S.view_settings.look='AgX - Medium High Contrast'
    S.render.resolution_x,S.render.resolution_y=1080,1920; S.render.resolution_percentage=int(scale*100); return S
def pr(col,rough=0.4,metal_=0.0,bump=0.0,scale=40,coat=0.0):
    m,t,o=nodes('p'); p=t.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value=srgb(col); p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal_; p.inputs['Coat Weight'].default_value=coat
    if bump:
        tc=t.nodes.new('ShaderNodeTexCoord'); n=t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale
        b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=bump; b.inputs['Distance'].default_value=0.05
        t.links.new(tc.outputs['Object'],n.inputs['Vector']); t.links.new(n.outputs['Fac'],b.inputs['Height']); t.links.new(b.outputs[0],p.inputs['Normal'])
    t.links.new(p.outputs[0],o.inputs[0]); return m
def tube(pts,r,mat):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.use_fill_caps=True; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for p,v in zip(sp.points,pts): p.co=(*v,1)
    o=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); o.visible_shadow=False; return o
def group(name,parts):
    e=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(e)
    for p in parts: p.parent=e
    return e
