from lib import *
import json
S=setup(int(sys.argv[2]),float(sys.argv[1])); random.seed(7)
S.view_settings.exposure=-0.9
nt=S.world.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
out=N('ShaderNodeOutputWorld'); env=N('ShaderNodeTexEnvironment'); env.image=bpy.data.images.load(f'{TEX}/qwantani_dusk_2_puresky_2k.hdr')
tc=N('ShaderNodeTexCoord'); mp=N('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(float(os.environ.get('SKY','110'))))
bg=N('ShaderNodeBackground'); bg.inputs[1].default_value=0.9; L(tc.outputs['Generated'],mp.inputs[0]); L(mp.outputs[0],env.inputs[0]); L(env.outputs[0],bg.inputs[0]); L(bg.outputs[0],out.inputs[0])
# sea
bpy.ops.mesh.primitive_plane_add(size=2); sea=bpy.context.object
oc=sea.modifiers.new('o','OCEAN'); oc.geometry_mode='GENERATE'; oc.resolution=14; oc.spatial_size=60; oc.repeat_x=oc.repeat_y=7; oc.wave_scale=1.1; oc.choppiness=0.8; oc.wind_velocity=14
sea.location=(-210,-210,-1.9); obj(pr('#06222E',0.12),sea)
WHITE=pr('#E4E4E0',0.38,0,0.04,3,0.3); BLACK=pr('#141517',0.45,0.2); SOOT=pr('#4B4845',0.6); STEEL=pr('#7D8087',0.35,1.0,0.2,6); HULL=pr('#1C2026',0.55,0.4,0.3,2); DECK=pr('#34373C',0.75,0.1,0.35,1.4); PAINT=pr('#D8D3C4',0.6); YEL=pr('#D9A21B',0.5)
# barge
cube((0,0,-1.05),(17,15,1.5),HULL,bev=0.25); cube((0,0,-0.27),(16.6,14.6,0.08),DECK)
def ring(r,w,z,mat,n=96):
    vs=[];fs=[]
    for i in range(n):
        a=i/n*math.tau; vs+=[((r-w/2)*math.cos(a),(r-w/2)*math.sin(a),z),((r+w/2)*math.cos(a),(r+w/2)*math.sin(a),z)]
    for i in range(n):
        j=(i+1)%n; fs.append((2*i,2*i+1,2*j+1,2*j))
    return mesh('ring',vs,fs,mat,False)
ring(5.2,0.35,-0.22,PAINT); ring(3.6,0.14,-0.22,PAINT)
for a in (45,135): cube((0,0,-0.215),(9.6,0.34,0.004),PAINT,rot=(0,0,math.radians(a)))
for x in (-8.1,8.1):
    for y in [-6+1.5*i for i in range(9)]: cube((x,y,0.15),(0.08,0.08,0.75),STEEL)
    cube((x,0,0.5),(0.07,12.1,0.07),YEL)
    for y in (-6.4,6.4): cube((x*0.94,y,0.15),(0.9,1.3,0.8),YEL,bev=0.08); sphere((x,y,0.75),0.1,emit('#FF6A4D',14),2)
# booster
H0=0.0; R=0.62; LEGS=[]
P=[]
def add(o): P.append(o); return o
add(cyl((0,0,1.0+1.0),R,2.0,SOOT,n=96)); add(cyl((0,0,5.4),R,4.8,WHITE,n=96)); add(cyl((0,0,8.3),R*1.01,1.0,BLACK,n=96)); add(cyl((0,0,8.85),R*0.86,0.12,STEEL,n=96))
for z in (1.05,3.0,5.2,7.8): add(cyl((0,0,z),R*1.012,0.05,STEEL,n=96))
add(cyl((0,0,0.85),R*0.98,0.3,BLACK,n=96))
for i in range(9):
    a=i/8*math.tau; rr=0 if i==8 else R*0.66
    bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=0.17,radius2=0.08,depth=0.36,location=(rr*math.cos(a),rr*math.sin(a),0.55),end_fill_type='NOTHING'); o=add(obj(STEEL)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=0.02
for k in range(4):
    a=math.radians(45+90*k); d=Vector((math.cos(a),math.sin(a),0)); side=Vector((-d.y,d.x,0))
    t1=add(tube([d*R*0.96+Vector((0,0,2.6)),d],0.1,BLACK)); t2=add(tube([d*R*0.96+Vector((0,0,1.1)),d],0.055,STEEL))
    pad=add(cyl((0,0,0),0.24,0.09,STEEL)); LEGS.append((d,t1,t2,pad))
    c=d*(R+0.34)+Vector((0,0,7.95))
    for j in range(-3,4):
        add(cube(c+side*(j*0.095),(0.6,0.02,0.055),STEEL,rot=(0,0,a)))
        add(cube(c+d*(j*0.095),(0.02,0.6,0.055),STEEL,rot=(0,0,a)))
rk=group('rocket',P)
for o_ in P:
    if o_.type=='CURVE': o_.visible_shadow=True
def legs(k):
    for d,t1,t2,pad in LEGS:
        hinge=d*R*1.02+Vector((0,0,1.1)); dv=d*(2.6-R*1.02)+Vector((0,0,-1.25)); out=dv.dot(d); up_=dv.z
        ang=math.atan2(up_,out); ang=lerp(math.radians(87),ang,k); foot=hinge+d*(math.cos(ang)*dv.length)+Vector((0,0,math.sin(ang)*dv.length))
        for t_ in (t1,t2): t_.data.splines[0].points[1].co=(*foot,1)
        pad.location=foot
# plume: volume flame, brightest on the axis, broken up by noise
def volume(name,loc,size,build):
    o=cube(loc,size,emit('#000000')); m=bpy.data.materials.new(name); m.use_nodes=True; t=m.node_tree; t.nodes.clear()
    build(t,t.nodes.new('ShaderNodeOutputMaterial')); o.data.materials.clear(); o.data.materials.append(m); return o
def mth(t,op,a,b=None):
    n=t.nodes.new('ShaderNodeMath'); n.operation=op
    for i,v in enumerate((a,b) if b is not None else (a,)):
        if isinstance(v,(int,float)): n.inputs[i].default_value=v
        else: t.links.new(v,n.inputs[i])
    return n.outputs[0]
def flame(t,out):
    N=t.nodes.new; L=t.links.new
    tc=N('ShaderNodeTexCoord'); sx=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'],sx.inputs[0])
    x=mth(t,'SUBTRACT',sx.outputs[0],0.5); y=mth(t,'SUBTRACT',sx.outputs[1],0.5); down=mth(t,'SUBTRACT',1.0,sx.outputs[2])
    rad=mth(t,'SQRT',mth(t,'ADD',mth(t,'MULTIPLY',x,x),mth(t,'MULTIPLY',y,y)))
    width=mth(t,'ADD',0.15,mth(t,'MULTIPLY',down,0.27))
    mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(7,7,4); L(tc.outputs['Generated'],mp.inputs[0]); nz=N('ShaderNodeTexNoise'); nz.inputs['Detail'].default_value=5; nz.inputs['Scale'].default_value=1; L(mp.outputs[0],nz.inputs['Vector'])
    q=mth(t,'ADD',mth(t,'DIVIDE',rad,width),mth(t,'MULTIPLY',mth(t,'SUBTRACT',nz.outputs['Fac'],0.5),1.6))
    body=mth(t,'MAXIMUM',mth(t,'SUBTRACT',1.0,q),0.0)
    dens=mth(t,'MULTIPLY',body,mth(t,'POWER',mth(t,'MAXIMUM',mth(t,'SUBTRACT',1.0,down),0.0),0.6))
    rp=N('ShaderNodeValToRGB'); cr=rp.color_ramp; cr.elements[0].position=0; cr.elements[0].color=srgb('#C2300A'); cr.elements[1].position=0.3; cr.elements[1].color=srgb('#FF8A1E'); e=cr.elements.new(0.7); e.color=srgb('#FFF1C4'); L(body,rp.inputs[0])
    em=N('ShaderNodeEmission'); L(rp.outputs[0],em.inputs[0]); L(mth(t,'MULTIPLY',dens,28.0),em.inputs[1]); L(em.outputs[0],out.inputs['Volume'])
top=0.5; bot=-2.82
FL=volume('flame',(0,0,(top+bot)/2),(2.2,2.2,top-bot),flame)
def smoke(t,out):
    N=t.nodes.new; L=t.links.new
    tc=N('ShaderNodeTexCoord'); g=N('ShaderNodeVectorMath'); g.operation='SUBTRACT'; g.inputs[1].default_value=(0.5,0.5,0); L(tc.outputs['Generated'],g.inputs[0])
    sc=N('ShaderNodeVectorMath'); sc.operation='MULTIPLY'; sc.inputs[1].default_value=(2,2,1.15); L(g.outputs[0],sc.inputs[0]); ln=N('ShaderNodeVectorMath'); ln.operation='LENGTH'; L(sc.outputs[0],ln.inputs[0])
    go=N('ShaderNodeNewGeometry'); nz=N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=0.75; nz.inputs['Detail'].default_value=7; nz.inputs['Roughness'].default_value=0.65; L(go.outputs['Position'],nz.inputs['Vector'])
    d=mth(t,'ADD',mth(t,'SUBTRACT',1.0,ln.outputs['Value']),mth(t,'MULTIPLY',mth(t,'SUBTRACT',nz.outputs['Fac'],0.56),6.0))
    d=mth(t,'MULTIPLY',mth(t,'MINIMUM',mth(t,'MAXIMUM',d,0.0),1.0),2.2)
    v=N('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(0.82,0.76,0.72,1); L(d,v.inputs['Density']); v.inputs['Anisotropy'].default_value=0.4; L(v.outputs[0],out.inputs['Volume'])
SM=volume('smoke',(0,0,1.15),(13,11,2.8),smoke)
LT=[]
for z,e,c,r in ((0.7,900,(1,0.48,0.16),0.5),(H0-0.2,500,(1,0.6,0.25),0.3)):
    l=bpy.data.lights.new('fl','POINT'); l.energy=e; l.color=c; l.shadow_soft_size=r; o=bpy.data.objects.new('fl',l); bpy.context.collection.objects.link(o); o.location=(0,0,z); LT.append((o,e))
S.cycles.volume_step_rate=1.5; S.cycles.volume_max_steps=160; S.cycles.volume_bounces=1
cam=camera(48)
TL=json.load(open(os.environ['TIMELINE'])); SP=TL['lines']
IGN=SP[2][0]+0.5; DOWN=SP[5][1]-0.15; TOUCH=-0.05
def alt(t):
    if t<IGN: return lerp(52,34,t/IGN)
    x=min(1,(t-IGN)/(DOWN-IGN)); return TOUCH+(34-TOUCH)*(1-x)**2.15
def shot(n,h):
    return [((9,-36,h+7),(0,0,h+4.6),50),((5,-10,h+10),(0,0,h+7.4),52),((5,-13,h-0.6),(0,0,h+0.9),45),
            ((9,-31,h+3.5),(0,0,h+3.2),50),((12,-40,h+9),(0,0,h*0.6+3.4),46),((7.5,-28,5.0),(0,0,4.8),48),((6,-23,3.6),(0,0,4.4),52)][n]
def update(t):
    h=alt(t); rk.location=(0,0,h); legs(ease(SP[5][0],SP[5][0]+1.4,t))
    on=IGN<=t<DOWN; p=ease(IGN,IGN+0.4,t)
    ln=min(h+0.72,4.6)*(0.92+0.08*math.sin(t*43))*max(0.15,p)
    FL.hide_render=not on; FL.scale=(1,1,max(0.05,ln)/3.32); FL.location=(0,0,h+0.5-ln/2)
    near=ease(7.0,1.5,h) if False else max(0,min(1,(7-h)/5))
    fade=1-ease(DOWN+0.2,DOWN+3.0,t)
    k=near*(0.35+0.65*fade); SM.hide_render=not(on or t>=DOWN) or k<=0.02 or (t>=DOWN and fade<=0.02)
    g=max(0.05,k*(1+0.35*ease(DOWN,DOWN+3,t))); SM.scale=(g,g,g); SM.location=(0,0,-0.25+1.4*g)
    (low,el),(high,eh)=LT
    low.data.energy=el*near if on else 0; high.data.energy=eh*p if on else 0; high.location=(0,0,h-0.2); low.location=(0,0,max(0.4,h-1.5))
    n=0
    while n+1<len(SP) and t>=SP[n+1][0]-0.3: n+=1
    a=shot(max(0,n-1),h); b=shot(n,h); x=ease(SP[n][0]-0.3,SP[n][0]+0.9,t); d_=1+0.05*(1-ease(SP[n][0],SP[n][1]+0.3,t))
    tg=Vector(a[1]).lerp(Vector(b[1]),x); pos=Vector(a[0]).lerp(Vector(b[0]),x)
    aim(cam,tg+(pos-tg)*d_,tg); cam.data.lens=lerp(a[2],b[2],x)
S.render.resolution_x,S.render.resolution_y=720,1280; S.render.resolution_percentage=100
S.render.use_persistent_data=True; S.cycles.adaptive_threshold=0.05
def run_frames(out,scale,samples,only):
    S.cycles.samples=samples; S.render.resolution_percentage=int(scale*100); S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=93
    for i in (only if only else range(int(TL['render_end']*12)+1)):
        p=f'{out}/{i:04d}.jpg'
        if os.path.exists(p): continue
        update(i/12); bpy.context.view_layer.update()
        S.render.filepath=p+'.tmp.jpg'; bpy.ops.render.render(write_still=True); os.rename(p+'.tmp.jpg',p)
        print('F',i,flush=True)
os.makedirs(sys.argv[3],exist_ok=True)
run_frames(sys.argv[3],float(sys.argv[1]),int(sys.argv[2]),[int(a) for a in sys.argv[4:]])
