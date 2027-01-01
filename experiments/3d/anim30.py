import sys, os, math, random
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
# usage: blender -b -P jet_real.py -- SCALE SAMPLES OUT.png   (or python with the bpy module, without --)
ARGS=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else sys.argv[1:]
from common import *
SCALE=float(ARGS[0]); SAMPLES=int(ARGS[1]); OUT=os.path.abspath(ARGS[2])
HDRI=os.path.join(HERE,'studio.hdr')
if not os.path.exists(HDRI):
    import subprocess; subprocess.run(['curl','-sSfL','-o',HDRI,'https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/studio_small_08_2k.hdr'],check=True)
S=reset(SAMPLES,transform='AgX',denoise=True)
S.view_settings.look='AgX - Medium High Contrast'
S.render.resolution_x,S.render.resolution_y=1080,1920; S.render.resolution_percentage=int(SCALE*100)
random.seed(5)
# world: studio HDRI for light and reflections, dark gradient behind
nt=S.world.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
out=N('ShaderNodeOutputWorld'); env=N('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(HDRI)
tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(100))
L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],env.inputs[0])
bg1=N('ShaderNodeBackground'); bg1.inputs[1].default_value=0.7; L(env.outputs[0],bg1.inputs[0])
sx=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Window'],sx.inputs[0]); rp=N('ShaderNodeValToRGB')
rp.color_ramp.elements[0].color=srgb('#05070D'); rp.color_ramp.elements[1].color=srgb('#222B45'); L(sx.outputs['Y'],rp.inputs[0])
bg2=N('ShaderNodeBackground'); L(rp.outputs[0],bg2.inputs[0])
lp=N('ShaderNodeLightPath'); mx=N('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'],mx.inputs[0]); L(bg1.outputs[0],mx.inputs[1]); L(bg2.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0])
def metal(col,rough,var=0.12,scale=6,aniso=0.0,metallic=1.0,coat=0.0):
    m,t,o=nodes('m'); p=t.nodes.new('ShaderNodeBsdfPrincipled')
    p.inputs['Base Color'].default_value=srgb(col); p.inputs['Metallic'].default_value=metallic
    p.inputs['Coat Weight'].default_value=coat
    g=t.nodes.new('ShaderNodeNewGeometry'); nz=t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=8
    mr=t.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0.3; mr.inputs['From Max'].default_value=0.7
    mr.inputs['To Min'].default_value=max(0.02,rough-var); mr.inputs['To Max'].default_value=rough+var
    b=t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value=0.08; b.inputs['Distance'].default_value=0.02
    n2=t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=90
    t.links.new(g.outputs['Position'],nz.inputs['Vector']); t.links.new(g.outputs['Position'],n2.inputs['Vector'])
    t.links.new(nz.outputs['Fac'],mr.inputs[0]); t.links.new(mr.outputs[0],p.inputs['Roughness'])
    t.links.new(n2.outputs['Fac'],b.inputs['Height']); t.links.new(b.outputs[0],p.inputs['Normal']); t.links.new(p.outputs[0],o.inputs[0])
    return m
TI=metal('#C4C7CD',0.30,0.06,3); STEEL=metal('#8E939B',0.36,scale=3); DARK=metal('#4A4F58',0.45); ALU=metal('#C9CCD1',0.42)
WHITE=metal('#E6E8EC',0.28,0.08,2,metallic=0.0,coat=0.6); RED=metal('#B3101B',0.35,0.08,metallic=0.0,coat=0.4)
BRONZE=metal('#B4763F',0.38,scale=4); HOT=metal('#A88660',0.33,0.18,2); BLUEHOT=metal('#6E6A8C',0.32,0.2,2.5); BLACK=metal('#15171B',0.5,metallic=0.0)
GOLD=metal('#C9A050',0.3); BRAID=metal('#77797D',0.55,0.2,60)
CUT=(math.radians(-90-68),math.radians(-90+68))  # wedge facing the camera
def revolve(prof,mat,th=0.06,cut=True,n=120,rim=RED,a0=None,a1=None):
    if a0 is None: a0,a1=(CUT[1],CUT[0]+math.tau) if cut else (0,math.tau)
    closed=(a1-a0)>=math.tau-1e-6; m=len(prof); vs=[];fs=[]
    for i in range(n+1):
        a=lerp(a0,a1,i/n)
        for r,z in prof: vs.append((r*math.cos(a),r*math.sin(a),z))
    for i in range(n):
        for j in range(m-1):
            k=i*m+j; fs.append((k,k+m,k+m+1,k+1))
    o=mesh('r',vs,fs,mat)
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=th; s.offset=0; s.use_even_offset=True
    if not closed: o.data.materials.append(rim); s.material_offset_rim=1
    return o
def torus(z,R,r,mat,cut=True):
    a0,a1=(CUT[1],CUT[0]+math.tau) if cut else (0,math.tau)
    return tube([(R*math.cos(lerp(a0,a1,i/90)),R*math.sin(lerp(a0,a1,i/90)),z) for i in range(91)],r,mat)
def tube(pts,r,mat,smooth=False):
    cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.use_fill_caps=True
    sp=cu.splines.new('BEZIER' if smooth else 'POLY')
    if smooth:
        sp.bezier_points.add(len(pts)-1)
        for p,v in zip(sp.bezier_points,pts): p.co=v; p.handle_left_type=p.handle_right_type='AUTO'
    else:
        sp.points.add(len(pts)-1)
        for p,v in zip(sp.points,pts): p.co=(*v,1)
    o=bpy.data.objects.new('t',cu); bpy.context.collection.objects.link(o); cu.materials.append(mat); return o
def bolts(z,R,k,mat,r=0.022):
    a0,a1=(CUT[1],CUT[0]+math.tau)
    for i in range(k):
        a=lerp(a0,a1,(i+.5)/k); cyl((R*math.cos(a),R*math.sin(a),z),r,0.09,mat,n=6)
# twisted airfoil blade, one mesh, instanced round the shaft
def blade_mesh(r0,r1,c0,c1,tw0,tw1,thick,mat,sweep=0.0):
    ns,nc=14,12; vs=[];fs=[]
    for i in range(ns+1):
        s=i/ns; r=lerp(r0,r1,s); c=lerp(c0,c1,s)*(1-0.12*s**6); tw=math.radians(lerp(tw0,tw1,s**0.85))
        ring=[]
        for side in (1,-1):
            for j in range(nc+1):
                if side==-1 and j in (0,nc): continue
                u=j/nc if side==1 else 1-j/nc
                x=(u-0.5)*c; camb=0.09*c*4*u*(1-u); th=thick*c*2.6*math.sqrt(max(u,0))*(1-u)
                y=camb+side*th*0.5
                ring.append((x,y))
        for x,y in ring:
            tang=x*math.cos(tw)-y*math.sin(tw); axial=x*math.sin(tw)+y*math.cos(tw)
            ang=tang/r+sweep*s*s
            vs.append((r*math.cos(ang),r*math.sin(ang),axial))
    m=len(vs)//(ns+1)
    for i in range(ns):
        for j in range(m):
            a=i*m+j; b=i*m+(j+1)%m; fs.append((a,b,b+m,a+m))
    fs.append(tuple(range(m))[::-1]); fs.append(tuple(range(ns*m,(ns+1)*m)))
    me=bpy.data.meshes.new('bl'); me.from_pydata(vs,[],fs); me.update(); me.materials.append(mat)
    for p in me.polygons: p.use_smooth=len(p.vertices)==4
    return me
SPIN=[]
def spinner(speed):
    e=bpy.data.objects.new('spin',None); bpy.context.collection.objects.link(e); SPIN.append((e,speed)); return e
def stage(z,r0,r1,k,c0,c1,tw0,tw1,mat,thick=0.07,sweep=0.0,hub=None,phase=0.0):
    me=blade_mesh(r0,r1,c0,c1,tw0,tw1,thick,mat,sweep)
    rotor=spinner(1.0 if z>2.5 else 1.3) if hub is not False else None
    for i in range(k):
        o=bpy.data.objects.new('b',me); bpy.context.collection.objects.link(o); o.location=(0,0,z); o.rotation_euler=(0,0,i/k*math.tau+phase)
        if rotor: o.parent=rotor
    if hub is not False:
        h=c0*0.55
        revolve([(r0*0.62,z-h/2),(r0+0.015,z-h*0.42),(r0+0.015,z+h*0.42),(r0*0.62,z+h/2)],hub or mat,th=0.05,cut=False,n=96)
# --- nacelle, fan, spinner
revolve([(1.93,2.9),(1.96,3.6),(2.02,4.05),(2.12,4.28),(2.27,4.33),(2.40,4.18),(2.48,3.7),(2.47,2.6),(2.36,1.4),(2.12,0.4)],WHITE,th=0.07)
revolve([(2.03,4.04),(2.12,4.29),(2.27,4.345),(2.41,4.17)],ALU,th=0.085)
revolve([(1.94,3.0),(1.92,2.6),(1.90,1.6),(1.93,0.9),(2.07,0.35)],DARK,th=0.05)
for z,R in ((3.05,1.99),(1.9,1.97)): torus(z,R,0.045,STEEL); bolts(z,R+0.05,46,STEEL)
stage(3.45,0.52,1.87,22,0.55,0.78,28,62,TI,0.045,sweep=0.16,hub=STEEL)
revolve([(0.001,4.62),(0.12,4.45),(0.27,4.18),(0.41,3.86),(0.52,3.6)],BLACK,th=0.03,cut=False,n=96)
tube([(0.02*i*math.cos(i*0.55),0.02*i*math.sin(i*0.55),4.6-0.031*i) for i in range(2,20)],0.012,WHITE)
stage(2.75,1.12,1.90,40,0.22,0.24,-30,-22,ALU,hub=False)  # outlet guide vanes
# --- core casing and shaft
core=[(1.16,2.95),(1.22,2.6),(1.14,1.7),(0.98,0.7),(0.93,0.35),(1.08,0.05),(1.10,-0.9),(0.93,-1.2),(1.00,-1.9),(1.10,-2.5)]
revolve(core,STEEL,th=0.06)
revolve([(1.16,2.94),(1.24,3.03),(1.14,3.08),(1.08,2.98)],ALU,th=0.03,cut=False)
def rc(z):
    for (r1,z1),(r2,z2) in zip(core,core[1:]):
        if z2<=z<=z1: return lerp(r2,r1,(z-z2)/(z1-z2))
    return core[-1][0]
for z in (2.6,1.7,0.7,0.05,-0.9,-1.9,-2.45): torus(z,rc(z)+0.04,0.035,ALU); bolts(z,rc(z)+0.09,30,STEEL,0.018)
revolve([(0.16,3.2),(0.16,-3.4)],DARK,th=0.08,cut=False)
# low pressure then high pressure compressor, stators between rotors
for i,z in enumerate((2.55,2.20,1.85)):
    stage(z,0.55,rc(z)-0.08,34+i*3,0.2,0.17,30,55,TI,hub=STEEL)
    stage(z-0.17,0.62,rc(z-.17)-0.05,44,0.11,0.12,-35,-25,DARK,hub=False)
for i in range(8):
    z=1.48-i*0.158; r0=0.46+i*0.022
    stage(z,r0,rc(z)-0.09,40+i*3,0.11,0.09,35,55,ALU if i%2 else GOLD if i>5 else TI,hub=ALU,phase=i*.07)
    stage(z-0.08,r0+0.04,rc(z-.08)-0.05,52+i*3,0.06,0.065,-35,-28,STEEL,hub=False)
# --- combustor: annular liner with cooling holes, fuel nozzles, flame
outer=[(0.72,0.22),(0.92,0.08),(0.98,-0.3),(0.95,-0.75),(0.80,-0.98)]
inner=[(0.62,0.22),(0.45,0.05),(0.43,-0.45),(0.50,-0.80),(0.66,-0.98)]
revolve(outer,BRONZE,th=0.035); revolve(inner,BRONZE,th=0.035,cut=False)
for k,(r,z) in enumerate(((0.47,-0.02),(0.455,-0.22),(0.46,-0.42),(0.485,-0.6))):
    for i in range(44):
        a=(i+k*0.5)/44*math.tau; sphere((r*math.cos(a)*0.985,r*math.sin(a)*0.985,z),0.022,BLACK,1)
for i in range(16):
    a=i/16*math.tau+0.1
    if not (CUT[0]<((a+math.pi)%math.tau-math.pi)<CUT[1]):
        tube([(1.18*math.cos(a),1.18*math.sin(a),0.42),(0.92*math.cos(a),0.92*math.sin(a),0.34),(0.70*math.cos(a),0.70*math.sin(a),0.12)],0.028,GOLD,True)
    cyl((0.68*math.cos(a),0.68*math.sin(a),0.12),0.045,0.16,GOLD)
def fire():
    m,t,o=nodes('f'); N=t.nodes.new; L=t.links.new
    g=N('ShaderNodeNewGeometry'); mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(5,5,2.4); L(g.outputs['Position'],mp.inputs[0])
    nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.5; nz.inputs['Detail'].default_value=6; nz.inputs['Distortion'].default_value=1.2; L(mp.outputs[0],nz.inputs['Vector'])
    mr=N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0.48; mr.inputs['From Max'].default_value=0.68; L(nz.outputs['Fac'],mr.inputs[0])
    rp=N('ShaderNodeValToRGB'); cr=rp.color_ramp; cr.elements[0].color=srgb('#FF3A00'); cr.elements[1].color=srgb('#FFF0B0'); e=cr.elements.new(0.45); e.color=srgb('#FF8A10'); L(mr.outputs[0],rp.inputs[0])
    st=N('ShaderNodeMath'); st.operation='MULTIPLY'; st.inputs[1].default_value=15; L(mr.outputs[0],st.inputs[0])
    em=N('ShaderNodeEmission'); L(rp.outputs[0],em.inputs[0]); L(st.outputs[0],em.inputs[1]); L(em.outputs[0],o.inputs['Volume']); return m
F=fire()
FMAP=[n for n in F.node_tree.nodes if n.type=='MAPPING'][0]
ring=[(0.50,-0.02),(0.60,0.04),(0.86,-0.15),(0.90,-0.45),(0.82,-0.85),(0.62,-0.92),(0.50,-0.6),(0.48,-0.25),(0.50,-0.02)]
o=revolve(ring,F,th=0,cut=False,n=96); o.modifiers.clear()
for a in (-2.3,-1.57,-0.85):
    l=bpy.data.lights.new('f','POINT'); l.energy=18; l.color=(1,.38,.08); l.shadow_soft_size=.15
    ob=bpy.data.objects.new('f',l); bpy.context.collection.objects.link(ob); ob.location=(.7*math.cos(a),.7*math.sin(a),-.4)
# --- turbines, exhaust
stage(-1.22,0.55,0.86,62,0.16,0.14,-45,-60,HOT,0.11,hub=DARK)
for i,(z,r1) in enumerate(((-1.52,0.90),(-1.90,0.94),(-2.27,1.02))):
    stage(z,0.48-i*.02,r1,54-i*4,0.17,0.15,-30,-55,HOT if i<2 else BLUEHOT,0.09,hub=DARK,phase=i*.05)
    stage(z+0.19,0.55,r1-0.01,40,0.1,0.1,38,30,BRONZE,0.09,hub=False)
revolve([(1.10,-2.5),(1.05,-2.9),(0.92,-3.45),(0.84,-3.75)],BLUEHOT,th=0.045)
revolve([(0.46,-2.45),(0.45,-2.75),(0.30,-3.35),(0.10,-3.95),(0.001,-4.12)],HOT,th=0.03,cut=False,n=96)
# --- external plumbing
for k in range(11):
    a=CUT[1]+0.25+k*0.34+random.uniform(-.08,.08)
    pts=[]
    for j,z in enumerate((2.5,1.6,0.7,-0.2,-1.1,-2.0)):
        aa=a+random.uniform(-.16,.16); R=rc(z)+random.uniform(.1,.2); pts.append((R*math.cos(aa),R*math.sin(aa),z))
    tube(pts,random.uniform(.016,.038),random.choice([STEEL,ALU,GOLD,BRAID,BRAID]),True)
# pylon stub
cube((0,1.9,1.0),(0.3,1.3,1.7),DARK,bev=.08)
# --- tilt so the fan faces the viewer, light, camera
root=bpy.data.objects.new('root',None); bpy.context.collection.objects.link(root)
for o in list(bpy.context.scene.collection.objects)+list(bpy.context.collection.objects):
    if o is not root and o.parent is None: o.parent=root
root.rotation_euler=(math.radians(24),math.radians(-30),math.radians(16))
def area(pos,e,size,col):
    l=bpy.data.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=col
    o=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(o); aim(o,pos,(0,0,0))
area((-6,-7,5),450,3,(1,.93,.85)); area((7,3,2),600,2,(.55,.7,1)); area((-4,5,-4),300,2,(1,.55,.3)); area((1.5,-9,-1.5),260,4,(.92,.95,1))
for pos,e in (((0.4,-1.9,1.5),45),((0.2,-2.1,-1.7),30),((1.3,-1.4,0.3),20)):
    l=bpy.data.lights.new('in','AREA'); l.energy=e; l.size=0.8; o=bpy.data.objects.new('in',l); bpy.context.collection.objects.link(o); o.parent=root; aim(o,pos,(0,0,pos[2]))
bpy.context.view_layer.update()
cam=camera(87); tgt=Vector((-0.1,0,0.42))
aim(cam,(0,-28,1.6),tgt)
cam.data.dof.use_dof=True; cam.data.dof.focus_distance=26.8; cam.data.dof.aperture_fstop=0.35
prefs=bpy.context.preferences.addons['cycles'].preferences
try:
    prefs.compute_device_type='METAL'; prefs.get_devices()
    for d in prefs.devices: d.use=d.type=='METAL'
    if any(d.use for d in prefs.devices): S.cycles.device='GPU'
except TypeError: pass
print('DEVICE',S.cycles.device,[d.name for d in prefs.devices if d.use])
import time; t0=time.time()
# ---- animation ----
S.render.resolution_x,S.render.resolution_y=720,1280; S.render.resolution_percentage=100
S.render.use_persistent_data=True; S.cycles.adaptive_threshold=0.05; S.cycles.volume_step_rate=2.0
S.cycles.volume_max_steps=128; cam.data.dof.use_dof=False
blue=None
def em(col,st):
    m,t,o=nodes('e'); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=srgb(col); e.inputs[1].default_value=st; t.links.new(e.outputs[0],o.inputs[0]); return m
BLUE=em('#1E9BFF',2); HOTAIR=em('#FF6A00',3)
def flow_r(z):
    if z>2.95: return 1.45
    if z<-2.5: return lerp(0.8,0.62,min(1,(-2.5-z)/1.5))
    return max(0.55,rc(z)-0.13)
parts=[]
for i in range(130):
    me=bpy.data.meshes.new('p'); o=sphere((0,0,0),1,BLUE,2); o.parent=root; parts.append((o,random.random(),random.uniform(-2.45,-0.70),random.uniform(.75,1.0)))
    o.data.materials.clear(); o.data.materials.append(BLUE); o.material_slots[0].link='OBJECT'
# one light follows the stage being explained
l=bpy.data.lights.new('spot','AREA'); l.size=0.9; spot=bpy.data.objects.new('spot',l); bpy.context.collection.objects.link(spot); spot.parent=root
# bypass air: the large stream that goes round the core, seen on both sides of the cut
WHITE_AIR=em('#8FE3FF',1.6); WHITE_HI=em('#BFF2FF',5)
bypass=[]
for i in range(150):
    o=sphere((0,0,0),1,WHITE_AIR,2); o.parent=root; o.material_slots[0].link='OBJECT'; o.material_slots[0].material=WHITE_AIR
    side=random.choice((-1,1)); bypass.append((o,random.random(),math.radians(-90+side*random.uniform(52,84)),random.uniform(1.38,1.8)))
l=bpy.data.lights.new('spot','AREA'); l.size=0.9; spot=bpy.data.objects.new('spot',l); bpy.context.collection.objects.link(spot); spot.parent=root
import json
TL=json.load(open(os.environ['TIMELINE'])); SP=TL['lines']
# per spoken line: (local z in view, lens, follow weight, spot energy, spot colour)
SHOT=[(0.3,87,0,0,(1,1,1)),(3.2,122,1,90,(.45,.75,1)),(1.4,152,1,120,(.45,.75,1)),(-0.4,165,1,100,(1,.62,.3)),
      (-1.7,128,1,170,(1,.62,.3)),(0.6,90,.35,60,(.45,.75,1)),(0.3,82,0,0,(1,1,1))]
from bpy_extras.object_utils import world_to_camera_view
PTS={'fan':(0,-0.3,3.45),'turbine':(0,-0.9,-1.9),'mid':(0,-0.9,0.6)}
home=Vector(tgt)
def update(t):
    for e,sp in SPIN: e.rotation_euler=(0,0,math.radians(t*48*sp))
    FMAP.inputs['Location'].default_value=(0,0,t*9)
    n=0
    while n+1<len(SP) and t>=SP[n+1][0]-0.35: n+=1
    a=SHOT[max(0,n-1)]; b=SHOT[n]; x=ease(SP[n][0]-0.35,SP[n][0]+0.7,t)
    z=lerp(a[0],b[0],x); w=lerp(a[2],b[2],x); cam.data.lens=lerp(a[1],b[1],x)*(1+0.03*ease(SP[n][0],SP[n][1],t))
    look=root.rotation_euler.to_matrix()@Vector((0,-0.35,z))
    aim(cam,(0,-28,1.6),home.lerp(look,w))
    aim(spot,(0.3,-2.0,z),(0,0,z)); l.energy=lerp(a[3],b[3],x); l.color=b[4]
    for o,ph,a_,q in parts:
        u=(ph+t*0.17)%1.0; pz=lerp(5.3,-4.9,u); r=flow_r(pz)*q
        o.location=(r*math.cos(a_),r*math.sin(a_),pz)
        o.scale=(0.028,0.028,0.085 if pz<-0.9 else 0.06)
        o.material_slots[0].material=HOTAIR if pz<-0.3 else BLUE
    hi=n>=5
    for o,ph,a_,r in bypass:
        pz=lerp(5.4,-5.2,(ph+t*(0.30 if hi else 0.22))%1.0)
        rr=r if pz>-0.2 else r*lerp(1,0.8,min(1,(-0.2-pz)/3))
        o.location=(rr*math.cos(a_),rr*math.sin(a_),pz); o.scale=(0.017,0.017,0.36 if hi else 0.2)
        o.material_slots[0].material=WHITE_HI if hi else WHITE_AIR
    bpy.context.view_layer.update()
    return {k:list(world_to_camera_view(S,cam,root.matrix_world@Vector(v)))[:2] for k,v in PTS.items()}
os.makedirs(OUT,exist_ok=True)
for f in [int(x) for x in ARGS[3:]] or range(int(TL['render_end']*12)+1):
    p=f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p): continue
    t0=time.time(); pts=update(f/12); json.dump(pts,open(f'{OUT}/{f:04d}.json','w'))
    S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
    S.render.filepath=p+'.part.jpg'; bpy.ops.render.render(write_still=True); os.replace(p+'.part.jpg',p); print('FRAME',f,round(time.time()-t0,1),flush=True)
