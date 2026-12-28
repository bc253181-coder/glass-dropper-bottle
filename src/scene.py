"""玻璃滴管瓶：建模、材质、打光、渲染（Blender 4.2，Cycles）。
用法: blender -b -P src/scene.py -- front|angle|open|video [--half] [--at 1,40]
--half 出 40% 小图；--at 只渲短片的指定帧。需要先运行 src/label.py。"""
import bpy,bmesh,sys,math,os
from mathutils import Vector
A=sys.argv[sys.argv.index("--")+1:]
mode=A[0]; half="--half" in A
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; pi=math.pi
# ---------- 几何（1 单位 = 1 cm）
def fillet(P,n=14):
    """P: (r,z,圆角半径)；返回带支撑点的折线"""
    out=[]
    for i,p in enumerate(P):
        v=Vector(p[:2]); q=p[2] if len(p)>2 else 0
        if q==0 or i in(0,len(P)-1): out.append(v); continue
        a=(Vector(P[i-1][:2])-v); b=(Vector(P[i+1][:2])-v)
        la,lb=a.length,b.length; a/=la; b/=lb
        h=math.acos(max(-1,min(1,a.dot(b))))/2
        t=min(q/math.tan(h),la*.499,lb*.499); q=t*math.tan(h)
        c=v+(a+b).normalized()*(q/math.sin(h))
        s=v+a*t-c; e=v+b*t-c
        a0=math.atan2(s.y,s.x); da=(math.atan2(e.y,e.x)-a0+pi)%(2*pi)-pi
        out+=[c+q*Vector((math.cos(a0+da*k/n),math.sin(a0+da*k/n))) for k in range(n+1)]
    r=[out[0]]
    for p in out[1:]:
        L=(p-r[-1]).length
        if L<1e-5: continue
        if L>.12:
            o=r[-1]; r+=[o.lerp(p,.025/L),o.lerp(p,1-.025/L)]
        r.append(p)
    return r
def lathe(name,P,mat,seg=192,rib=None,closed=False,parent=None):
    P=fillet(P); bm=bmesh.new(); rings=[]
    for p in P:
        if p.x<1e-6: rings.append([bm.verts.new((0,0,p.y))]); continue
        ring=[]
        for k in range(seg):
            t=2*pi*k/seg; r=p.x
            if rib and rib[0]<p.y<rib[1]: r+=rib[3]*(math.cos(rib[2]*t)-1)
            ring.append(bm.verts.new((r*math.cos(t),r*math.sin(t),p.y)))
        rings.append(ring)
    pairs=list(zip(rings,rings[1:]))
    if closed: pairs.append((rings[-1],rings[0]))
    for a,b in pairs:
        for k in range(seg):
            j=(k+1)%seg
            f=[a[k%len(a)],a[j%len(a)],b[j%len(b)],b[k%len(b)]]
            f=list(dict.fromkeys(f))
            if len(f)>2: bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    for f in bm.faces: f.smooth=True
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(mat); o.parent=parent
    return o
# ---------- 材质
def mat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; n.clear()
    return m,n,m.node_tree.links,n.new("ShaderNodeOutputMaterial")
def pbr(name,col,rough,metal=0,**k):
    m,n,l,o=mat(name); b=n.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value=(*col,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    for a,v in k.items(): b.inputs[a.replace("_"," ")].default_value=v
    l.new(b.outputs[0],o.inputs[0]); return m
def glass(name,ior,absorb=None,dens=0):
    m,n,l,o=mat(name); g=n.new("ShaderNodeBsdfGlass"); g.inputs["IOR"].default_value=ior; g.inputs["Roughness"].default_value=0
    t=n.new("ShaderNodeBsdfTransparent"); lp=n.new("ShaderNodeLightPath"); x=n.new("ShaderNodeMixShader")
    t.inputs[0].default_value=(.93,.93,.93,1)
    l.new(lp.outputs["Is Shadow Ray"],x.inputs[0]); l.new(g.outputs[0],x.inputs[1]); l.new(t.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0])
    if absorb:
        v=n.new("ShaderNodeVolumeAbsorption"); v.inputs[0].default_value=(*absorb,1); v.inputs[1].default_value=dens; l.new(v.outputs[0],o.inputs[1])
    return m
GL=glass("glass",1.5,(.80,.95,.90),.05)
LQ=glass("serum",1.455,(1,.50,.08),.74)
LQ2=glass("serum2",1.455,(1,.48,.08),2.8)
ALU=pbr("alu",(.80,.80,.79),.24,1)
RUB=pbr("rubber",(.018,.022,.021),.42)
BG=pbr("bg",(.085,.150,.135),.75)
PED=pbr("ped",(.13,.21,.19),.5)
# ---------- 瓶子
B=bpy.data.objects.new("bottle",None); S.collection.objects.link(B)
D=bpy.data.objects.new("dropper",None); S.collection.objects.link(D); D.parent=B
opened=mode=="open"
lathe("body",[(0,.10),(1.25,.06,.1),(1.35,0,.05),(1.72,0,.20),(1.72,6.35,.62),(.92,6.72,.22),(.92,7.95,.07),(.62,7.95,.07),(.62,6.55,.25),(1.45,6.12,.45),(1.45,.62,.42),(0,.55)],GL,parent=B)
e=.012; lv=5.35
if not opened:
    lathe("serum",[(0,.55-e),(1.45+e,.62-e,.42),(1.45+e,lv+.07),(1.36,lv,.08),(.44,lv,.06),(.36-e,lv+.05),(.36-e,1.75,.1),(.17-e,1.2),(.10+e,1.2),(.24+e,1.8,.1),(.24+e,4.3),(0,4.24)],LQ,parent=B)
else:
    lathe("serum",[(0,.55-e),(1.45+e,.62-e,.42),(1.45+e,lv-.23),(1.36,lv-.3,.08),(0,lv-.3)],LQ,parent=B)
    lathe("col",[(0,1.02),(.07,1.06,.03),(.165,1.2),(.10+e,1.22),(.24+e,1.8,.1),(.24+e,4.6),(0,4.54)],LQ2,parent=D)
    # 将落未落的一滴
    lathe("drop",[(0,.62),(.06,.625),(.12,.66),(.165,.72),(.18,.80),(.165,.89),(.125,.98),(.08,1.055),(0,1.06)],LQ2,parent=D)
lathe("pipette",[(.17,1.2,0),(.36,1.75,.1),(.36,8.3),(.24,8.3),(.24,1.8,.1),(.10,1.2)],GL,seg=96,closed=True,parent=D)
lathe("collar",[(.99,7.12),(1.08,7.12,.05),(1.08,7.22,.02),(1.08,8.62,.02),(1.08,8.72,.09),(.60,8.72,.03),(.60,8.3),(.99,8.3)],ALU,seg=480,rib=(7.235,8.605,60,.03),closed=True,parent=D)
lathe("bulb",[(0,8.4),(.66,8.4),(.66,8.86,.05),(.56,8.95,.06),(.60,9.35,.5),(.62,10.82,.5),(0,10.82)],RUB,parent=D)
if opened:
    D.location=(.45,0,8.0); D.rotation_euler=(0,math.radians(7),0)
# 丝印标签
m,n,l,o=mat("ink"); im=n.new("ShaderNodeTexImage"); im.image=bpy.data.images.load(R+"/build/label.png"); im.extension="CLIP"
p=n.new("ShaderNodeBsdfPrincipled"); p.inputs["Base Color"].default_value=(.012,.020,.018,1); p.inputs["Roughness"].default_value=1; p.inputs["Specular IOR Level"].default_value=0
t=n.new("ShaderNodeBsdfTransparent"); x=n.new("ShaderNodeMixShader")
l.new(im.outputs["Alpha"],x.inputs[0]); l.new(t.outputs[0],x.inputs[1]); l.new(p.outputs[0],x.inputs[2]); l.new(x.outputs[0],o.inputs[0])
bm=bmesh.new(); uv=bm.loops.layers.uv.new(); N=96; Rl=1.724; ar=4.46/Rl; Z=(1.05,5.15)
c=[[bm.verts.new((Rl*math.sin(-ar/2+ar*k/N),-Rl*math.cos(-ar/2+ar*k/N),z)) for z in Z] for k in range(N+1)]
for k in range(N):
    f=bm.faces.new((c[k][0],c[k+1][0],c[k+1][1],c[k][1])); f.smooth=True
    for lo,u in zip(f.loops,((k/N,0),((k+1)/N,0),((k+1)/N,1),(k/N,1))): lo[uv].uv=u
me=bpy.data.meshes.new("label"); bm.to_mesh(me); bm.free(); me.materials.append(m)
lb=bpy.data.objects.new("label",me); S.collection.objects.link(lb); lb.parent=B
# ---------- 台子和无缝背景
lathe("pedestal",[(0,-1.3),(4.6,-1.3),(4.6,0,.12),(0,0)],PED)
B.location.z=.003
bm=bmesh.new(); pr=fillet([(-60,-1.3),(26,-1.3,14),(26,70)],40)
v=[[bm.verts.new((x,p.x,p.y)) for x in(-90,90)] for p in pr]
for a,b in zip(v,v[1:]): bm.faces.new((a[0],a[1],b[1],b[0])).smooth=True
me=bpy.data.meshes.new("cyc"); bm.to_mesh(me); bm.free(); me.materials.append(BG)
S.collection.objects.link(bpy.data.objects.new("cyc",me))
# ---------- 灯
def area(name,loc,tgt,sx,sy,pw,col=(1,1,1)):
    L=bpy.data.lights.new(name,"AREA"); L.shape="RECTANGLE"; L.size=sx; L.size_y=sy; L.energy=pw; L.color=col
    o=bpy.data.objects.new(name,L); S.collection.objects.link(o); o.location=loc
    o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat("-Z","Y").to_euler(); o.visible_camera=False; return o
c0=(0,0,5)
area("stripL",(-15,-5,8),c0,3.5,20,5200,(1,.97,.93))
area("stripR",(14,3,8),c0,2.2,20,4200,(.93,.98,1))
area("top",(2,4,24),c0,12,12,5200)
bgl=area("bgglow",(0,4,15),(0,27,6),9,6,15000,(.95,1,.96)); bgl.visible_transmission=False; bgl.visible_glossy=False
w=bpy.data.worlds.new("w"); S.world=w; w.use_nodes=True; w.node_tree.nodes["Background"].inputs[0].default_value=(.5,.6,.58,1); w.node_tree.nodes["Background"].inputs[1].default_value=.22
# ---------- 相机
cam=bpy.data.cameras.new("c"); cam.lens=100; C=bpy.data.objects.new("c",cam); S.collection.objects.link(C); S.camera=C
def look(el,dist,tz):
    q=math.radians(el); C.location=(0,-dist*math.cos(q),tz+dist*math.sin(q))
    C.rotation_euler=(Vector((0,0,tz))-C.location).to_track_quat("-Z","Y").to_euler()
# ---------- 渲染
S.render.engine="CYCLES"; P=bpy.context.preferences.addons["cycles"].preferences
P.compute_device_type="OPTIX"; P.get_devices()
for d in P.devices: d.use=d.type=="OPTIX"
Y=S.cycles; Y.device="GPU"; Y.use_denoising=True; Y.denoiser="OPENIMAGEDENOISE"; Y.denoising_use_gpu=True
Y.max_bounces=24; Y.transmission_bounces=20; Y.transparent_max_bounces=24; Y.glossy_bounces=8; Y.sample_clamp_indirect=8
Y.caustics_refractive=False; Y.caustics_reflective=False
S.view_settings.view_transform="AgX"; S.view_settings.look="AgX - Medium High Contrast"; S.view_settings.exposure=0
S.render.image_settings.file_format="PNG"; S.render.use_persistent_data=True
S.render.resolution_percentage=40 if half else 100
if mode=="video":
    S.render.resolution_x,S.render.resolution_y=1080,1920; Y.samples=96; Y.adaptive_threshold=.04
    S.render.fps=30; S.frame_start,S.frame_end=1,150
    for f in range(1,151):
        t=(f-1)/150; B.rotation_euler=(0,0,2*pi*t-.6*math.sin(2*pi*t)); B.keyframe_insert("rotation_euler",frame=f)
        k=(1-math.cos(2*pi*t))/2; look(7+11*k,49-4*k,5.0); C.keyframe_insert("location",frame=f); C.keyframe_insert("rotation_euler",frame=f)
    if "--at" in A:
        for f in map(int,A[A.index("--at")+1].split(",")):
            S.frame_set(f); S.render.filepath=f"{R}/build/prev_v{f:03d}.png"; bpy.ops.render.render(write_still=True)
    else:
        S.render.use_overwrite=False; S.render.filepath=R+"/build/frames/f_####"; bpy.ops.render.render(animation=True)
else:
    S.render.resolution_x,S.render.resolution_y=1600,2000; Y.samples=128 if half else 400; Y.adaptive_threshold=.01
    if mode=="front": look(6,41,4.75)
    if mode=="angle": B.rotation_euler.z=math.radians(24); look(22,39,4.4)
    if mode=="open": look(8,66,8.9)
    S.render.filepath=f"{R}/{'build/prev_' if half else 'out/'}{mode}.png"; bpy.ops.render.render(write_still=True)
print("DONE")
