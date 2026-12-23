# Battle World: buildings, trees and rocks. KayKit Medieval Hexagon Pack and Quaternius (both CC0), plus simple pieces of our own.
import bpy,math,os,sys
import units as U
from units import *
H=KAY+"/KayKit-Medieval-Hexagon-Pack-1.0/addons/kaykit_medieval_hexagon_pack/Assets/gltf/"
def find(n):
    for r,d,f in os.walk(H):
        if n+".gltf" in f:return os.path.join(r,n+".gltf")
def out(k,P,h,tris,team=None,base=True):
    bpy.ops.object.select_all(action='DESELECT')
    for o in P:o.select_set(True)
    bpy.context.view_layer.objects.active=P[0]
    if len(P)>1:bpy.ops.object.join()
    o=P[0];o.data.transform(o.matrix_world);o.matrix_world=Matrix();c=[v.co for v in o.data.vertices];z0=min(v.z for v in c);s=h/(max(v.z for v in c)-z0);x=(min(v.x for v in c)+max(v.x for v in c))/2;y=(min(v.y for v in c)+max(v.y for v in c))/2
    o.data.transform(Matrix.Scale(s,4)@Matrix.Translation(V((-x,-y,-z0))));bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.mesh.remove_doubles(threshold=.0005);bpy.ops.object.mode_set(mode="OBJECT");n=sum(len(p.vertices)-2 for p in o.data.polygons);L=[]
    for i,t in enumerate(tris):
        q=o.copy();q.data=o.data.copy();q.name=f"L{i}";bpy.context.collection.objects.link(q);bpy.ops.object.select_all(action='DESELECT');q.select_set(True);bpy.context.view_layer.objects.active=q
        if t<n:d=q.modifiers.new("d","DECIMATE");d.ratio=t/n;bpy.ops.object.modifier_apply(modifier="d")
        bpy.ops.object.shade_flat();q.data.color_attributes.active_color=q.data.color_attributes["Col"];L.append(q)
    bpy.ops.object.select_all(action='DESELECT')
    for q in L:q.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,k+".glb"),export_format="GLB",use_selection=True,export_yup=True,export_animations=False,export_vertex_color="ACTIVE",export_normals=False,export_materials="NONE",export_active_vertex_color_when_no_material=True);print("PROP",k,"from",n,"to",[sum(len(p.vertices)-2 for p in q.data.polygons) for q in L],"size",[round(v,2) for v in o.dimensions],"KB",os.path.getsize(os.path.join(OUT,k+".glb"))>>10)
def new():bpy.ops.wm.read_factory_settings(use_empty=True);imgs.clear()
def fresh(n,c):h,s,v=hsv(c);return mix(c,(.46,.70,.31),.8) if 45<h<75 and s>.45 else c
def kit(k,src,h,tris=(900,260),tone=fresh,drop=None):
    new();o=grab(find(src));paint(o,lambda n,hh,s,v,p:1 if s>.56 and v>.5 and(hh<7 or hh>350) else 0,tone=tone);out(k,[o],h,tris)
def quat(k,src,h,tris=(500,150),tone=None):
    new();bpy.ops.import_scene.gltf(filepath=f"{RAW}/{src}.glb");P=meshes()
    print("MATS",k,[m.name for o in P for m in o.data.materials])
    for o in P:paint(o,None,dict(grass="#6fae45",leafsGreen="#5a9c46",leafsDark="#3f7d49",woodBark="#a87449",woodBarkDark="#875a39",woodInner="#d3a673",dirt="#98a1aa",dirtDark="#7e8790",stone="#98a1aa",leafsFall="#e2893a",woodBirch="#d9cbb5",metalRed="#d8432f",metal="#9aa5b0",stoneDark="#808993",wood="#a87449",woodDark="#875a39"),tone=tone);M=o.matrix_world.copy();o.parent=None;o.data.transform(M);o.matrix_world=Matrix()
    out(k,P,h,tris)
def own(k,fn,h,tris=(600,180)):new();M=Mesh();fn(M);out(k,[obj(M)],h,tris)
def dead(M):
    M.tube([((0,0,-.1),.20),((.05,0,.9),.15),((-.05,.05,1.7),.10),((.1,0,2.5),.03)],"b","#4a3a35",6)
    for a,z,l in((.4,1.0,.9),(2.6,1.3,.8),(4.4,1.6,.7),(1.6,1.9,.5),(5.6,.8,.6)):d=V((math.cos(a),math.sin(a),0));M.tube([((0,0,z),.08),(d*l*.6+V((0,0,z+.35)),.05),(d*l+V((0,0,z+.85)),.012)],"b","#4a3a35",5);M.tube([(d*l*.6+V((0,0,z+.35)),.035),(d*l*.9+V((.2,.1,z+.4)),.01)],"b","#4a3a35",4)
def wall(M):
    bx(M,0,0,0,4,1.0,.35,"#8f959c");bx(M,0,0,.35,4,.82,2.0,"#a9b0b6");bx(M,0,0,2.35,4,1.0,.22,"#8f959c")
    for x in(-1.6,-.53,.53,1.6):bx(M,x,-.38,2.57,.62,.22,.48,"#a9b0b6");bx(M,x,.38,2.57,.62,.22,.48,"#a9b0b6")
    for i,(x,z) in enumerate(((-1.2,.6),(.3,.9),(1.3,1.5),(-.6,1.7),(-1.5,1.3),(.9,.5))):bx(M,x,-.42,z,.62,.05,.26,"#959ca3" if i%2 else "#bcc2c7");bx(M,-x,.42,z,.62,.05,.26,"#959ca3" if i%2 else "#bcc2c7")
def palis(M):
    for i in range(9):x=-1.8+i*.45;h=1.9+.18*((i*5)%3);M.tube([((x,0,-.1),.21),((x,0,h),.20),((x,0,h+.42),.01)],"b","#8a5a34" if i%2 else "#7a4d2c",6)
    bx(M,0,-.2,.6,4,.12,.18,"#6b4326");bx(M,0,-.2,1.4,4,.12,.18,"#6b4326")
def tnt(M):M.tube([((0,0,0),.32),((0,0,.15),.38),((0,0,.8),.38),((0,0,.95),.32)],"b",None,9,V((0,1,0)),band=["#7a2f26","#d8432f","#7a2f26"]);M.tube([((0,0,.95),.05),((.08,0,1.2),.02)],"b","#e8c987",4)
def bridge(M):
    bx(M,0,0,-.2,3.6,8,.45,"#9a6a3e")
    for i in range(10):bx(M,0,-3.6+i*.8,.25,3.5,.68,.12,"#b07d4c" if i%2 else "#a06f42")
    for s in(1,-1):
        for i in range(5):bx(M,s*1.72,-3.8+i*1.9,.25,.24,.24,1.15,"#7a4d2c")
        bx(M,s*1.72,0,1.2,.16,8,.16,"#8a5a34");bx(M,s*1.5,0,-1.6,.4,.6,1.5,"#7d8690")
def ruin(M):
    for i in range(5):M.tube([((i*.16-.1,0,i*.95),.82-.03*i),((i*.16+.02,0,i*.95+.9),.80-.03*i)],"b",["#8ea0b5","#7f91a8"][i%2],8)
    bx(M,.95,0,4.75,1.9,1.0,.7,"#94a6bb");bx(M,2.0,.0,4.7,.5,.7,.6,"#b07d5a")
def tuft(M):
    for i in range(6):a=i*1.05;d=V((math.cos(a),math.sin(a),0))*.16;M.tube([(d*.5,.05,.02),(d*1.2+V((0,0,.32)),.055,.02),(d*2+V((0,0,.50+.08*(i%2))),.01,.01)],"b","#ffffff",4)
def shard(M):M.ball((0,0,0),.5,"b","#ffffff",5,4,(1,.8,.7))
def curly(M):
    M.tube([((0,0,-.2),.36),((.3,0,.7),.30),((.95,.05,1.45),.26),((1.7,0,1.9),.22),((2.2,0,2.6),.14)],"b","#a9765a",7);o=len(M.v);M.ball((2.3,0,3.2),1.5,"b","#7fb05a",9,6,(1.25,1,.72));M.ball((1.2,.35,2.7),.8,"b","#6f9f4e",7,5,(1.2,1,.7))
g=lambda f,c=(.75,.85,.55):lambda n,x:mix(x,c,f)
P={
"castle":lambda:kit("castle","building_castle_red",11,(2200,500)),"tower":lambda:kit("tower","building_tower_A_red",7.5,(900,240)),"watch":lambda:kit("watch","building_tower_B_red",7,(900,240)),"house":lambda:kit("house","building_home_A_red",4,(800,200)),"house2":lambda:kit("house2","building_home_B_red",4.8,(800,200)),"church":lambda:kit("church","building_church_red",7.5,(1000,240)),"windmill":lambda:kit("windmill","building_windmill_red",7.5,(1000,240)),"barracks":lambda:kit("barracks","building_barracks_red",4.6,(900,220)),"tent":lambda:kit("tent","tent",2.6,(400,120)),"well":lambda:kit("well","building_well_red",2.4,(500,140)),"crate":lambda:kit("crate","crate_A_big",1.3,(200,60)),"hill":lambda:kit("hill","hills_A",5,(600,200)),"hill2":lambda:kit("hill2","hills_C",5,(600,200)),"mount":lambda:kit("mount","mountain_A",20,(700,260)),"mount2":lambda:kit("mount2","mountain_B",20,(700,260)),"mount3":lambda:kit("mount3","mountain_C",20,(700,260)),
"tree":lambda:kit("tree","tree_single_A",5,(260,90)),"tree2":lambda:kit("tree2","tree_single_B",5.4,(260,90)),"palm":lambda:quat("palm","tree_palm",6),"oak":lambda:quat("oak","tree_oak",5.2,(420,120)),"pine":lambda:quat("pine","tree_pine_tall",7,(300,90)),"autumn":lambda:quat("autumn","tree_autumn",5.2,(420,120)),"rock":lambda:quat("rock","rock_large",2,(240,80)),"rock2":lambda:quat("rock2","rock_tall",4,(240,80)),"cactus":lambda:quat("cactus","cactus",2.8,(300,90)),"bush":lambda:quat("bush","bush_large",1.4,(260,80)),"column":lambda:quat("column","column_broken",3,(300,90)),"barrel":lambda:quat("barrel","barrel",1.2,(200,60)),"obelisk":lambda:quat("obelisk","obelisk",5,(260,80)),
"dead":lambda:own("dead",dead,4.2),"wall":lambda:own("wall",wall,3.05),"palisade":lambda:own("palisade",palis,2.5),"tnt":lambda:own("tnt",tnt,1.25,(120,60)),"bridge":lambda:own("bridge",bridge,3.0),"ruin":lambda:own("ruin",ruin,6),"tuft":lambda:own("tuft",tuft,.55,(60,24)),"shard":lambda:own("shard",shard,.7,(40,20)),"curly":lambda:own("curly",curly,5.4,(500,150))}
for k in(sys.argv[1:] or P):
    try:P[k]()
    except Exception as e:
        import traceback;print("FAILED",k);traceback.print_exc()
