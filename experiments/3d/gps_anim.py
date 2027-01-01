from lib import *
import json
S=setup(int(sys.argv[2]),float(sys.argv[1]))
R=2.75; C=Vector((0,0,-2.3)); LAT,LON=17.4,78.5
def img(f,nc=False):
    i=bpy.data.images.load(f'{TEX}/package/example/img/{f}')
    if nc: i.colorspace_settings.name='Non-Color'
    return i
def globe(r,mat,n=256,m=128):
    vs=[];fs=[];uv=[]
    for j in range(m+1):
        la=math.radians(-90+180*j/m)
        for i in range(n+1):
            lo=math.radians(-180+360*i/n); vs.append((r*math.cos(la)*math.cos(lo),r*math.cos(la)*math.sin(lo),r*math.sin(la)))
    for j in range(m):
        for i in range(n):
            k=j*(n+1)+i; fs.append((k,k+1,k+n+2,k+n+1))
            uv+=[(i/n,j/m),((i+1)/n,j/m),((i+1)/n,(j+1)/m),(i/n,(j+1)/m)]
    o=mesh('globe',vs,fs,mat); l=o.data.uv_layers.new()
    for d,u in zip(l.data,uv): d.uv=u
    o.location=C; o.rotation_euler=(math.radians(8),0,math.radians(-90-LON)); return o
m,t,o=nodes('earth'); N=t.nodes.new; L=t.links.new
p=N('ShaderNodeBsdfPrincipled'); day=N('ShaderNodeTexImage'); day.image=img('earth-blue-marble.jpg'); wat=N('ShaderNodeTexImage'); wat.image=img('earth-water.png',True)
hgt=N('ShaderNodeTexImage'); hgt.image=img('earth-topology.png',True); b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=0.6; b.inputs['Distance'].default_value=0.06
mr=N('ShaderNodeMapRange'); mr.inputs['To Min'].default_value=0.85; mr.inputs['To Max'].default_value=0.45
L(day.outputs[0],p.inputs['Base Color']); L(wat.outputs[0],mr.inputs[0]); L(mr.outputs[0],p.inputs['Roughness']); L(hgt.outputs[0],b.inputs['Height']); L(b.outputs[0],p.inputs['Normal']); L(p.outputs[0],o.inputs[0])
earth=globe(R,m)
def rim(r,col,power,st):
    m,t,o=nodes('atm'); N=t.nodes.new; L=t.links.new
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=0.5; pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=power
    ml=N('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=st
    e=N('ShaderNodeEmission'); e.inputs[0].default_value=srgb(col); tr=N('ShaderNodeBsdfTransparent'); a=N('ShaderNodeAddShader')
    L(lw.outputs['Facing'],pw.inputs[0]); L(pw.outputs[0],ml.inputs[0]); L(ml.outputs[0],e.inputs[1]); L(e.outputs[0],a.inputs[0]); L(tr.outputs[0],a.inputs[1]); L(a.outputs[0],o.inputs[0]); return m
sphere(C,R*1.018,rim(R,'#4DA3FF',3,1.3),6)
# your spot
p_local=Vector((math.cos(math.radians(LAT))*math.cos(math.radians(LON)),math.cos(math.radians(LAT))*math.sin(math.radians(LON)),math.sin(math.radians(LAT))))
bpy.context.view_layer.update()
up=(earth.matrix_world.to_3x3()@p_local).normalized(); P=C+up*R
RED=emit('#FF3B30',4); sphere(P+up*0.2,0.085,RED,3); tube([P,P+up*0.2],0.012,emit('#FFFFFF',2))
e1=up.orthogonal().normalized(); e2=up.cross(e1)
for rr,s in ((0.13,3),(0.24,1.6),(0.37,0.8)):
    tube([C+(up*R+ (e1*math.cos(a)+e2*math.sin(a))*rr).normalized()*(R*1.004) for a in [i/60*math.tau for i in range(61)]],0.008,emit('#FFD23F',s))
# satellites
GOLD=pr('#D9A441',0.32,1.0,0.5,9); ALU=pr('#C9CDD3',0.3,1.0); DARK=pr('#1B1E24',0.5)
def panel():
    m,t,o=nodes('pv'); N=t.nodes.new; L=t.links.new
    p=N('ShaderNodeBsdfPrincipled'); tc=N('ShaderNodeTexCoord'); br=N('ShaderNodeTexBrick')
    br.inputs['Color1'].default_value=srgb('#16306B'); br.inputs['Color2'].default_value=srgb('#1D3F86'); br.inputs['Mortar'].default_value=srgb('#AAB4C8')
    br.inputs['Scale'].default_value=1; br.inputs['Mortar Size'].default_value=0.006; br.inputs['Brick Width'].default_value=0.09; br.inputs['Row Height'].default_value=0.09; br.offset=0
    p.inputs['Roughness'].default_value=0.18; p.inputs['Metallic'].default_value=0.6
    L(tc.outputs['Object'],br.inputs['Vector']); L(br.outputs['Color'],p.inputs['Base Color']); L(p.outputs[0],o.inputs[0]); return m
PV=panel()
def satellite(pos,s):
    parts=[cube((0,0,0),(0.34,0.34,0.46),GOLD,bev=0.025)]
    for sg in (-1,1):
        parts.append(cyl((sg*0.27,0,0),0.018,0.22,ALU,rot=(0,math.pi/2,0)))
        for k in range(2):
            x=sg*(0.56+k*0.42)
            parts+=[cube((x,0,0),(0.39,0.025,0.4),ALU,bev=0.006),cube((x,-0.016,0),(0.365,0.006,0.375),PV)]
    parts.append(cyl((0,0,-0.25),0.15,0.04,ALU))
    for i in range(12):
        a=i/12*math.tau; parts.append(cyl((0.1*math.cos(a),0.1*math.sin(a),-0.33),0.022,0.14,ALU if i%2 else DARK,n=16))
    parts.append(cyl((0.06,0,0.34),0.012,0.22,ALU,n=12))
    g=group('sat',parts); g.location=pos; g.scale=(s,s,s)
    d=(P-Vector(pos)).normalized(); g.rotation_euler=(-d).to_track_quat('Z','Y').to_euler(); g.rotation_euler.rotate_axis('Z',math.radians(random.uniform(-25,25)))
    return g

random.seed(2)
SATS=[Vector((-1.15,-1.4,2.05)),Vector((1.15,-0.6,2.75)),Vector((1.2,-2.0,0.95)),Vector((-1.35,-2.2,0.7))]
COLS=('#37D6FF','#FF5C8A','#43E08A','#FFC531')
def shell(col):
    m,t,o=nodes('s'); N=t.nodes.new; L=t.links.new
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=0.5; pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=3.5
    ml=N('ShaderNodeMath'); ml.operation='MULTIPLY_ADD'; ml.inputs[1].default_value=0.55; ml.inputs[2].default_value=0.012
    e=N('ShaderNodeEmission'); e.inputs[0].default_value=srgb(col); tr=N('ShaderNodeBsdfTransparent'); a=N('ShaderNodeAddShader')
    L(lw.outputs['Facing'],pw.inputs[0]); L(pw.outputs[0],ml.inputs[0]); L(ml.outputs[0],e.inputs[1]); L(e.outputs[0],a.inputs[0]); L(tr.outputs[0],a.inputs[1]); L(a.outputs[0],o.inputs[0]); return m
SAT=[];BEAM=[];WAVES=[];SHELL=[]
for k,(s,col) in enumerate(zip(SATS,COLS)):
    SAT.append(satellite(s,0.62))
    for c_ in SAT[-1].children: c_.visible_shadow=False
    d=(P-s).normalized()
    BEAM.append(tube([s+d*0.3,P],0.0045,emit(col,2.5)))
    e1=d.orthogonal().normalized(); e2=d.cross(e1); mat=emit(col,2.2)
    ws=[]
    for i in range(4):
        w=tube([(e1*math.cos(a)+e2*math.sin(a)) for a in [j/48*math.tau for j in range(49)]],0.006,mat); ws.append(w)
    WAVES.append(ws)
    o=sphere(s,(P-s).length,shell(col),7); o.visible_shadow=False; SHELL.append(o)
def circle(c,n,r,col,th):
    e1=n.orthogonal().normalized(); e2=n.cross(e1)
    return tube([c+(e1*math.cos(a)+e2*math.sin(a))*r for a in [i/160*math.tau for i in range(161)]],th,emit(col,3))
r1,r2=[(s-P).length for s in SATS[:2]]; dd=(SATS[1]-SATS[0]).length; n=(SATS[1]-SATS[0]).normalized(); a=(r1*r1-r2*r2+dd*dd)/(2*dd); cc=SATS[0]+n*a
RING=circle(cc,n,math.sqrt(r1*r1-a*a),'#FFFFFF',0.018)
pn=(SATS[1]-SATS[0]).cross(SATS[2]-SATS[0]).normalized(); Q=P-pn*2*(P-SATS[0]).dot(pn)
print('far point from earth centre, in earth radii:',(Q-C).length/R,'Q',tuple(Q)); assert (Q-C).length>R*1.3
DQ=sphere(Q,0.14,emit('#FFFFFF',3)); QL=tube([Q+Vector((0,0,0.01)),Q+(Q-C).normalized()*0.01],0.001,emit('#FFFFFF'))
halo=lambda c: circle(Vector((0,0,0)),Vector((0,-1,0)),0.32,'#FFD23F',0.014)
H1=halo(P); H2=halo(Q); H1.location=P+up*0.2; H2.location=Q
def kids(o): return [o]+list(o.children)
def show(o,on):
    for x in kids(o): x.hide_render=not on
TL=json.load(open(os.environ['TIMELINE'])); SP=TL['lines']
cam=camera(50)
from bpy_extras.object_utils import world_to_camera_view
MIDQ=(Q+C)*0.5
# per line: camera position, target, lens
SHOT=[((0,-12.5,0.9),(0,0,0.25),50),((0.6,-12.0,1.4),(0,-0.4,0.6),52),((-0.5,-11.0,0.9),(0,-0.9,0.15),56),
      ((-3.0,-23,2.5),(-0.6,-1,0.4),45),((1.0,-24,3.5),(0,-1,0.6),46),((None),None,40),((0.3,-12.5,1.2),(0,-1.0,0.25),50)]
# frame the far point and the spot together for line 6
mid=(P+Q)*0.5; view=(P-Q).cross(Vector((0,0,1))).normalized()
if view.y<0: view=-view
view=(view+Vector((0,-0.75,0.2))).normalized()
SHOT[5]=(tuple(mid+view*max(19,(P-Q).length*2.6)),tuple(mid),42)
def update(t):
    n=0
    while n+1<len(SP) and t>=SP[n+1][0]-0.3: n+=1
    a_=SHOT[max(0,n-1)]; b=SHOT[n]; x=ease(SP[n][0]-0.3,SP[n][0]+0.9,t); drift=ease(SP[n][0],SP[n][1]+0.3,t)
    pos=Vector(a_[0]).lerp(Vector(b[0]),x); tg=Vector(a_[1]).lerp(Vector(b[1]),x)
    aim(cam,pos,tg); cam.data.lens=lerp(a_[2],b[2],x)*(1+0.04*drift)
    if n>=6:
        z=ease(SP[6][0]+2.1,SP[6][1]+0.4,t); aim(cam,pos.lerp(Vector((0.3,-7.4,0.9)),z),tg.lerp(P,z))
    nsat=4 if n>=6 else 3
    for k in range(4):
        vis=k<nsat; s=SATS[k]; d=(P-s)
        show(SAT[k],vis)
        show(BEAM[k],vis and (n in (0,2,6) or (n==3 and k==0) or (n==4 and k<2) or n==5))
        e1=d.normalized().orthogonal().normalized()
        for i,w in enumerate(WAVES[k]):
            f=((t*0.45+i/4)%1.0); on=vis and (n in (1,2) or (n==6 and k==3))
            show(w,on); w.location=s+d*f
            sc=0.1+0.5*f if n==1 else 0.05+0.17*f; w.scale=(sc,sc,sc)
    # bubbles grow from their satellite as each line starts
    for k in range(4):
        start=SP[3+k][0] if k<3 else 1e9
        g=ease(start,start+1.0,t); on=g>0 and n in (3,4,5)
        SHELL[k].hide_render=not on; SHELL[k].scale=[max(g,1e-3)]*3
    show(RING, n in (4,5) and t>=SP[4][0]+1.0)
    two=n==5 and t>=SP[5][0]+1.4
    show(DQ,two); show(H1,two or n>=6); show(H2,two)
    p=1+0.15*math.sin(t*7); H1.scale=H2.scale=(p,p,p)
    if n>=6: H1.scale=(p*0.55,)*3
# sky and sun
nt=S.world.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
out=N('ShaderNodeOutputWorld'); env=N('ShaderNodeTexEnvironment'); env.image=img('night-sky.png'); bg=N('ShaderNodeBackground'); bg.inputs[1].default_value=0.7
L(env.outputs[0],bg.inputs[0]); L(bg.outputs[0],out.inputs[0])
def sun(d,e,col,ang=0.5):
    l=bpy.data.lights.new('s','SUN'); l.energy=e; l.color=col; l.angle=math.radians(ang); o=bpy.data.objects.new('s',l); bpy.context.collection.objects.link(o)
    o.rotation_euler=Vector(d).to_track_quat('Z','Y').to_euler()
sun((-0.75,-0.55,0.45),4.5,(1,0.95,0.88)); sun((0.9,0.1,0.3),0.6,(0.5,0.65,1))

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
