# Original characters for the games folder. Soft parts are sculpted: shapes are fused, smoothed and reduced.
# Run: python3 sculpt.py [name...]   Each part is its own node, so the games can move it. Front is -Y.
import bpy,sys,math,os
from mathutils import Vector as V,Matrix,Euler,Quaternion
from mathutils.kdtree import KDTree
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","models")
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
NAMED={"tint":"#e8553f","tint2":"#f7c948","skin":"#e2a177","hair":"#5b3825","pants":"#3b4a63"}
def E(c,r,col,rot=(0,0,0)):return("E",V(c),V(r if hasattr(r,"__len__") else(r,)*3),col,Euler([math.radians(a) for a in rot]).to_matrix())
def C(a,b,r0,r1,col):return("C",V(a),V(b),r0,r1,col)
def B(c,s,col,bev=.03,rot=(0,0,0)):return("B",V(c),V(s),col,bev,Euler([math.radians(a) for a in rot]).to_matrix())
def Y(a,b,r0,r1,col,n=14):return("Y",V(a),V(b),r0,r1,col,n)
def T(c,R,r,col,rot=(0,0,0)):return("T",V(c),R,r,col,Euler([math.radians(a) for a in rot]).to_matrix())
def colour(p):return{"E":3,"C":5,"B":3,"Y":5,"T":4}[p[0]]
def mat(c):
    m=bpy.data.materials.get(c)
    if m:return m
    m=bpy.data.materials.new(c);m.use_nodes=True;b=m.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=lin(NAMED.get(c,c if c[0]=="#" else "#ffffff"));b.inputs["Roughness"].default_value=.75;return m
def between(o,a,b):
    d=b-a;o.location=(a+b)/2;o.rotation_mode="QUATERNION";o.rotation_quaternion=V((0,0,1)).rotation_difference(d.normalized()) if d.length>1e-6 else Quaternion();return d.length
def make(p,hi):
    k=p[0]
    if k=="E":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24 if hi else 14,ring_count=14 if hi else 9);o=bpy.context.object;o.matrix_world=Matrix.Translation(p[1])@p[4].to_4x4()@Matrix.Diagonal((*p[2],1))
    elif k=="C":
        vs=[];
        bpy.ops.mesh.primitive_uv_sphere_add(segments=20 if hi else 12,ring_count=16 if hi else 8);o=bpy.context.object;L=(p[2]-p[1]).length;q=V((0,0,1)).rotation_difference((p[2]-p[1]).normalized())
        for v in o.data.vertices:
            z=v.co.z;r=p[4] if z>0 else p[3];w=q@V((v.co.x*r,v.co.y*r,z*r+(L if z>0 else 0)));v.co=p[1]+w
    elif k=="B":
        bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=p[2];o.rotation_euler=(0,0,0);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);o.matrix_world=Matrix.Translation(p[1])@p[5].to_4x4()
        if p[4]:m=o.modifiers.new("b","BEVEL");m.width=p[4];m.segments=2
    elif k=="Y":
        L=(p[2]-p[1]).length;bpy.ops.mesh.primitive_cone_add(vertices=p[6],radius1=p[3],radius2=p[4],depth=L);o=bpy.context.object;between(o,p[1],p[2])
        if min(p[3],p[4])>.05 and L>.05:m=o.modifiers.new("b","BEVEL");m.width=min(.03,L*.2);m.segments=2;m.limit_method="ANGLE"
    else:
        bpy.ops.mesh.primitive_torus_add(major_radius=p[2],minor_radius=p[3],major_segments=18,minor_segments=7);o=bpy.context.object;o.matrix_world=Matrix.Translation(p[1])@p[5].to_4x4()
    bpy.ops.object.select_all(action="DESELECT");o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target="MESH");bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);return o
def join(L):
    bpy.ops.object.select_all(action="DESELECT")
    for o in L:o.select_set(True)
    bpy.context.view_layer.objects.active=L[0]
    if len(L)>1:bpy.ops.object.join()
    return bpy.context.object
def inside(p,x):
    if p[0]=="E":q=p[4].inverted()@(x-p[1]);return V((q.x/p[2].x,q.y/p[2].y,q.z/p[2].z)).length
    a,b=p[1],p[2];d=b-a;t=max(0,min(1,(x-a).dot(d)/max(1e-9,d.length_squared)));return (x-(a+d*t)).length/(p[3]+(p[4]-p[3])*t)
def owner(L,x): # the last shape that covers a point gives it its colour, so tummies have clean edges
    best=None
    for p in L:
        k=inside(p,x)
        if k<1.045:best=(p,0)
        elif best is None or best[1] and k<best[1]:best=(p,k)
    return best[0]
def part(name,pivot,soft=(),hard=(),vox=.03,tris=700,parent=None,smooth=6):
    L=[]
    if soft:
        src=[make(p,True) for p in soft];o=join(src);m=o.modifiers.new("r","REMESH");m.mode="VOXEL";m.voxel_size=vox;m=o.modifiers.new("s","SMOOTH");m.factor=.5;m.iterations=smooth;bpy.ops.object.convert(target="MESH");t=sum(len(f.vertices)-2 for f in o.data.polygons)
        if t>tris:m=o.modifiers.new("d","DECIMATE");m.ratio=tris/t;bpy.ops.object.convert(target="MESH")
        cols=[];o.data.materials.clear()
        for f in o.data.polygons:
            c=owner(soft,f.center);c=c[colour(c)]
            if c not in cols:cols.append(c);o.data.materials.append(mat(c))
            f.material_index=cols.index(c)
        L.append(o)
    for p in hard:o=make(p,False);o.data.materials.clear();o.data.materials.append(mat(p[colour(p)]));L.append(o)
    o=join(L)
    for f in o.data.polygons:f.use_smooth=True
    try:bpy.ops.object.shade_smooth_by_angle(angle=math.radians(42))
    except Exception:pass
    o.name=name;o.data.name=name;pv=V(pivot);o.data.transform(Matrix.Translation(-pv));o.location=pv;PARTS[name]=o
    if parent:o.parent=PARTS[parent];o.matrix_parent_inverse=Matrix();o.location=pv-ABS[parent]
    ABS[name]=pv;return o
PARTS={};ABS={};R={}
def model(f):R[f.__name__]=f;return f
def eyes(x,y,z,r,w="#ffffff",k="#1b1f2a",kr=.55,both=True):
    L=[]
    for s in((-1,1) if both else(1,)):L+=[E((s*x,y,z),(r,r*.7,r),w),E((s*x*1.0,y-r*.52,z),(r*kr,r*.35,r*kr),k),E((s*x+r*.18,y-r*.82,z+r*.22),r*.16,"#ffffff")]
    return L
@model
def harold():
    F="#f3ecdf";H="#c9a77a";G="#e7dcc8"
    part("body",(0,0,.52),[E((0,0,.62),(.25,.22,.27),F),E((0,.02,.8),(.21,.19,.18),F),E((-.12,-.12,.68),.13,F),E((.13,-.1,.6),.13,F),E((0,.17,.56),.14,F)],[B((0,.23,.72),(.3,.17,.36),"tint",.05),B((0,.33,.64),(.2,.07,.16),"tint2",.03),Y((-.17,.23,.94),(.17,.23,.94),.055,.055,"#7c5a3a",10),T((0,.0,.55),.245,.028,"#5b4632")],.026,900)
    part("head",(0,-.02,.95),[E((0,-.03,1.1),(.18,.18,.19),F),E((0,-.2,1.03),(.105,.14,.1),G),E((0,-.17,.93),(.05,.04,.1),F)],eyes(.085,-.165,1.14,.052)+[E((0,-.325,1.055),(.035,.022,.025),"#6b4a44"),C((-.17,.0,1.14),(-.32,.04,1.08),.05,.022,G),C((.17,.0,1.14),(.32,.04,1.08),.05,.022,G),C((-.09,.04,1.27),(-.14,.13,1.4),.045,.035,H),C((-.14,.13,1.4),(-.17,.26,1.39),.035,.016,H),C((.09,.04,1.27),(.14,.13,1.4),.045,.035,H),C((.14,.13,1.4),(.17,.26,1.39),.035,.016,H),E((0,.0,1.22),(.185,.19,.1),"tint2"),T((0,0,1.2),.183,.02,"#d99a1c")],.022,900,"body")
    for s,n in((-1,"armL"),(1,"armR")):part(n,(s*.2,-.02,.82),[C((s*.2,-.02,.82),(s*.29,-.05,.58),.075,.062,F)],[Y((s*.297,-.055,.56),(s*.305,-.06,.45),.062,.055,"#4a3a35",10)],.022,260,"body")
    for s,n in((-1,"legL"),(1,"legR")):part(n,(s*.11,0,.45),[C((s*.11,0,.46),(s*.12,0,.18),.095,.068,F)],[Y((s*.12,0,.16),(s*.12,-.015,.0),.07,.08,"#4a3a35",10)],.022,260,"body")
    part("tail",(0,.21,.5),[E((0,.27,.52),(.05,.08,.05),F)],[],.02,120,"body")
@model
def penguin():
    N="tint";W="#fbfaf4";O="#ff9d2e"
    part("body",(0,0,.12),[E((0,0,.42),(.3,.27,.36),N),E((0,-.075,.38),(.235,.225,.3),W),E((0,0,.7),(.2,.19,.16),N)],[T((0,0,.665),.185,.045,"tint2"),B((.12,-.2,.57),(.08,.05,.18),"tint2",.02,(12,0,8))],.026,1000)
    part("head",(0,0,.7),[E((0,0,.88),(.23,.215,.21),N),E((-.085,-.095,.88),(.11,.13,.13),W),E((.085,-.095,.88),(.11,.13,.13),W)],eyes(.088,-.2,.915,.045)+[C((0,-.2,.85),(0,-.32,.825),.062,.018,O),E((-.15,-.165,.81),(.035,.02,.025),"#ffb3a8"),E((.15,-.165,.81),(.035,.02,.025),"#ffb3a8")],.024,900,"body")
    for s,n in((-1,"armL"),(1,"armR")):part(n,(s*.26,0,.6),[E((s*.31,0,.42),(.05,.1,.2),N,(0,s*-14,0))],[],.02,220,"body")
    for s,n in((-1,"legL"),(1,"legR")):part(n,(s*.12,0,.12),[E((s*.12,-.07,.045),(.095,.15,.045),O)],[],.02,200,"body")
@model
def gardener():
    S="skin"
    part("body",(0,0,.42),[E((0,0,.6),(.2,.16,.2),"tint"),E((0,0,.46),(.205,.17,.13),"#4d6fa8"),E((0,-.05,.58),(.15,.13,.12),"#4d6fa8")],[B((-.1,-.05,.71),(.05,.26,.04),"#4d6fa8",.01,(18,0,0)),B((.1,-.05,.71),(.05,.26,.04),"#4d6fa8",.01,(18,0,0)),E((-.09,-.165,.65),.022,"#f7c948"),E((.09,-.165,.65),.022,"#f7c948"),B((0,-.18,.55),(.13,.03,.09),"#3f5d90",.01)],.024,800)
    part("head",(0,0,.77),[E((0,0,.93),(.19,.18,.18),S),E((0,-.19,.91),(.045,.045,.04),S),E((0,.05,.95),(.2,.175,.17),"hair")],eyes(.075,-.155,.95,.036)+[Y((0,0,1.02),(0,0,1.045),.36,.35,"#e9c46a",20),Y((0,0,1.045),(0,.01,1.2),.2,.16,"#e9c46a",18),T((0,0,1.06),.2,.025,"tint"),C((-.05,-.18,.85),(.05,-.18,.85),.012,.012,"#a5553f")],.022,800,"body")
    for s,n in((-1,"armL"),(1,"armR")):part(n,(s*.19,0,.7),[C((s*.2,0,.7),(s*.27,-.02,.52),.06,.05,"tint"),E((s*.285,-.03,.46),.058,"#e8b45c")],[],.02,260,"body")
    for s,n in((-1,"legL"),(1,"legR")):part(n,(s*.1,0,.4),[C((s*.1,0,.4),(s*.1,0,.16),.085,.07,"#4d6fa8")],[E((s*.1,-.045,.07),(.085,.13,.075),"#3f8f5b"),Y((s*.1,0,.06),(s*.1,0,.2),.078,.082,"#3f8f5b",12)],.02,260,"body")
@model
def folk():
    S="skin"
    part("body",(0,0,.42),[E((0,0,.62),(.185,.145,.21),"tint"),E((0,0,.46),(.18,.145,.1),"pants")],[],.024,500)
    part("head",(0,0,.8),[E((0,0,.97),(.185,.175,.185),S),E((0,-.18,.95),(.035,.035,.03),S),E((-.185,.0,.96),(.03,.03,.045),S),E((.185,.0,.96),(.03,.03,.045),S),E((0,.045,1.02),(.2,.18,.165),"hair"),E((0,-.09,1.115),(.14,.09,.06),"hair")],eyes(.072,-.15,.985,.034)+[C((-.045,-.17,.885),(.045,-.17,.885),.011,.011,"#a5553f")],.022,850,"body")
    for s,n in((-1,"armL"),(1,"armR")):part(n,(s*.18,0,.74),[C((s*.19,0,.74),(s*.25,-.01,.57),.055,.048,"tint"),C((s*.255,-.015,.55),(s*.265,-.03,.48),.043,.046,S)],[],.02,240,"body")
    for s,n in((-1,"legL"),(1,"legR")):part(n,(s*.09,0,.42),[C((s*.09,0,.42),(s*.095,0,.12),.08,.062,"pants")],[E((s*.095,-.04,.045),(.07,.115,.05),"#33363f")],.02,240,"body")
def nib(col,belly,ear,horn=None,sz=1,teeth=2):
    part("body",(0,0,0),[E((0,0,.3),(.29,.26,.27),col),E((0,-.1,.24),(.2,.19,.18),belly),E((-.12,.02,.52),(.06,.05,.12) if ear=="long" else (.075,.04,.075),col,(0,-14,0)),E((.12,.02,.52),(.06,.05,.12) if ear=="long" else (.075,.04,.075),col,(0,14,0)),E((0,.2,.42),(.08,.08,.08),col)]+([E((-.12,0,.68),(.05,.04,.14),col,(0,-8,0)),E((.12,0,.68),(.05,.04,.14),col,(0,8,0))] if ear=="long" else []),eyes(.105,-.215,.38,.07)+[E((0,-.265,.225),(.12,.035,.055),"#4a1f33")]+[B(((i-(teeth-1)/2)*.055,-.298,.245),(.045,.02,.055),"#fffdf0",.008) for i in range(teeth)]+([Y((-.13,0,.5),(-.2,-.02,.68),.05,.005,horn,8),Y((.13,0,.5),(.2,-.02,.68),.05,.005,horn,8)] if horn else []),.026,700)
    for s,n in((-1,"legL"),(1,"legR")):part(n,(s*.12,0,.1),[E((s*.12,-.04,.045),(.085,.12,.05),belly)],[],.022,140,"body")
@model
def nibbler():nib("#8f6be8","#cbb6ff","round")
@model
def hopper():nib("#58b368","#c9f0b8","long",teeth=2)
@model
def chomper():nib("#e0653f","#ffc9a3","round","#fff0c9",teeth=4)
@model
def frosty():nib("#4fb3d9","#d7f5ff","long","#ffffff",teeth=3)
@model
def molegiant():
    M="#6d5566"
    part("body",(0,0,.1),[E((0,.05,.62),(.52,.5,.58),M),E((0,-.18,.5),(.36,.34,.42),"#a88c98"),E((0,-.38,.82),(.2,.24,.17),"#8a6e7d")],eyes(.2,-.33,1.0,.06)+[E((0,-.63,.85),(.09,.07,.075),"#ff7f9f"),E((0,-.5,.66),(.17,.06,.07),"#4a1f33"),B((-.045,-.565,.68),(.075,.03,.1),"#fffdf0",.012),B((.045,-.565,.68),(.075,.03,.1),"#fffdf0",.012),Y((0,.04,1.13),(0,.04,1.2),.3,.28,"#f2b632",18),E((0,.04,1.2),(.26,.26,.16),"#f2b632"),Y((0,-.22,1.22),(0,-.3,1.24),.08,.09,"#fff6c9",12)],.036,1500)
    for s,n in((-1,"armL"),(1,"armR")):part(n,(s*.46,-.05,.72),[C((s*.47,-.05,.72),(s*.62,-.2,.46),.14,.13,M),E((s*.64,-.28,.38),(.15,.17,.1),"#ff9db3")],[Y((s*(.56+i*.075),-.4,.36),(s*(.57+i*.08),-.55,.32),.035,.004,"#fff0d8",7) for i in range(3)],.03,420,"body")
    for s,n in((-1,"legL"),(1,"legR")):part(n,(s*.24,0,.14),[E((s*.24,-.09,.07),(.16,.24,.08),"#ff9db3")],[],.03,200,"body")
def bugLegs(col,xs,z,w,r=.022):
    for s,n in((-1,"legL"),(1,"legR")):part(n,(s*.1,0,z),[],[c for y in xs for c in(C((s*.1,y,z),(s*(w*.72),y-.02,z+.1),r,r,col),C((s*(w*.72),y-.02,z+.1),(s*w,y-.05,.0),r,r*.6,col))],parent="body")
@model
def ant():
    A="tint"
    part("body",(0,0,.2),[E((0,.3,.27),(.17,.23,.17),A),E((0,.02,.22),(.1,.13,.1),A),E((0,-.24,.27),(.16,.15,.15),A)],eyes(.085,-.35,.31,.05)+[C((-.06,-.34,.4),(-.13,-.5,.53),.014,.012,"#2a2230"),C((.06,-.34,.4),(.13,-.5,.53),.014,.012,"#2a2230"),E((-.13,-.5,.53),.028,"#2a2230"),E((.13,-.5,.53),.028,"#2a2230")],.022,620)
    bugLegs("#2a2230",(-.1,.03,.15),.2,.33)
@model
def beetle():
    part("body",(0,0,.2),[E((0,.08,.32),(.33,.38,.27),"tint"),E((0,-.33,.25),(.19,.15,.15),"#2c3040")],eyes(.1,-.44,.3,.055)+[C((0,-.27,.5),(0,.45,.45),.014,.014,"#2c3040"),C((-.05,-.47,.24),(-.08,-.62,.4),.035,.012,"#2c3040"),C((.05,-.47,.24),(.08,-.62,.4),.035,.012,"#2c3040"),E((-.17,.08,.53),(.07,.08,.035),"tint2"),E((.17,.08,.53),(.07,.08,.035),"tint2"),E((-.15,.3,.44),(.06,.07,.04),"tint2",(-30,0,0)),E((.15,.3,.44),(.06,.07,.04),"tint2",(-30,0,0))],.026,760)
    bugLegs("#2c3040",(-.2,.05,.28),.2,.46,.03)
@model
def wasp():
    part("body",(0,0,.5),[E((0,.24,.46),(.15,.26,.15),"#ffc53d",(18,0,0)),E((0,-.05,.54),(.14,.14,.13),"#ffc53d"),E((0,-.26,.55),(.14,.13,.13),"#3a2c33")],eyes(.08,-.36,.58,.055)+[T((0,.16,.485),.142,.035,"#3a2c33",(72,0,0)),T((0,.31,.435),.12,.032,"#3a2c33",(72,0,0)),Y((0,.46,.38),(0,.6,.33),.03,.003,"#3a2c33",7)],.022,620)
    for s,n in((-1,"wingL"),(1,"wingR")):part(n,(s*.07,-.02,.65),[],[E((s*.32,.05,.7),(.26,.12,.012),"#dff4ff",(0,s*-12,s*12))],parent="body")
@model
def snail():
    part("body",(0,0,.05),[C((0,-.32,.1),(0,.4,.06),.12,.05,"#f2c79a"),C((0,-.32,.14),(0,-.42,.36),.1,.1,"#f2c79a")],[C((-.05,-.42,.44),(-.09,-.46,.6),.02,.018,"#f2c79a"),C((.05,-.42,.44),(.09,-.46,.6),.02,.018,"#f2c79a"),E((-.09,-.46,.62),.045,"#ffffff"),E((.09,-.46,.62),.045,"#ffffff"),E((-.09,-.5,.62),.022,"#1b1f2a"),E((.09,-.5,.62),.022,"#1b1f2a"),E((0,.08,.4),(.17,.3,.3),"tint"),T((.15,.08,.4),.17,.045,"tint2",(0,90,0)),T((-.15,.08,.4),.17,.045,"tint2",(0,90,0)),E((.17,.08,.4),(.04,.09,.09),"tint2"),E((-.17,.08,.4),(.04,.09,.09),"tint2")],.026,420)
@model
def queen():
    part("body",(0,0,.4),[E((0,.6,.55),(.42,.55,.42),"#b5324a"),E((0,.02,.5),(.25,.28,.25),"#8b2340"),E((0,-.42,.62),(.34,.3,.31),"#b5324a")],eyes(.18,-.65,.7,.1)+[T((0,.45,.56),.4,.04,"#f2b632",(90,0,0)),T((0,.75,.55),.4,.04,"#f2b632",(90,0,0)),C((-.12,-.55,.88),(-.26,-.8,1.1),.026,.02,"#2a2230"),C((.12,-.55,.88),(.26,-.8,1.1),.026,.02,"#2a2230"),Y((0,-.38,.88),(0,-.38,.98),.2,.21,"#ffc93c",12)]+[Y((math.cos(a)*.18,-.38+math.sin(a)*.18,.97),(math.cos(a)*.22,-.38+math.sin(a)*.22,1.13),.05,.005,"#ffc93c",6) for a in[i*math.pi/3 for i in range(6)]]+[E((0,-.7,.52),(.13,.05,.045),"#4a1f33")],.036,1500)
    bugLegs("#2a2230",(-.15,.1,.35),.45,.8,.05)
@model
def tin():
    G="#cfd8df";D="#7f8d99"
    part("body",(0,0,.25),[],[B((0,0,.46),(.42,.34,.38),"tint",.07),B((0,-.175,.48),(.24,.03,.18),"#26323d",.02),E((-.055,-.195,.5),.02,"#7dffb0"),E((.0,-.195,.5),.02,"#ffd84d"),E((.055,-.195,.5),.02,"#ff7a6b"),Y((0,0,.63),(0,0,.7),.08,.08,D),Y((0,0,.2),(0,0,.28),.17,.17,D)])
    part("head",(0,0,.7),[],[B((0,0,.87),(.44,.34,.32),G,.09),B((0,-.165,.88),(.34,.04,.19),"#1e2a35",.03),E((-.085,-.19,.89),(.045,.015,.055),"#7de8ff"),E((.085,-.19,.89),(.045,.015,.055),"#7de8ff"),Y((0,0,1.02),(0,0,1.13),.015,.015,D,8),E((0,0,1.15),.04,"#ff7a6b"),Y((-.21,0,.87),(-.26,0,.87),.07,.06,D),Y((.21,0,.87),(.26,0,.87),.07,.06,D),Y((0,0,1.02),(0,.0,1.06),.2,.2,"#ffffff",16),E((0,0,1.1),(.2,.2,.1),"#ffffff")],parent="body")
    for s,n in((-1,"armL"),(1,"armR")):part(n,(s*.23,0,.58),[],[E((s*.24,0,.58),.06,D),Y((s*.25,0,.58),(s*.3,-.06,.4),.035,.035,G,10),T((s*.31,-.09,.35),.05,.02,D,(90,0,0))],parent="body")
    for s,n in((-1,"legL"),(1,"legR")):part(n,(s*.12,0,.1),[],[Y((s*.12-.045,0,.1),(s*.12+.045,0,.1),.1,.1,"#39434d",16),Y((s*.12-.05,0,.1),(s*.12+.05,0,.1),.045,.045,"tint2",10)],parent="body")
def foot(c="#5b6470"):return[Y((0,0,0),(0,0,.09),.42,.38,c,20)]
@model
def toaster():
    part("base",(0,0,0),[],foot());part("top",(0,0,.09),[],[B((0,0,.36),(.6,.44,.44),"tint",.12),B((0,0,.575),(.44,.09,.05),"#2b2f38",.01),B((0,.12,.575),(.44,.07,.05),"#2b2f38",.01),B((.32,0,.4),(.05,.12,.07),"#2b2f38",.02),E((-.13,-.215,.38),(.05,.03,.05),"#ffffff"),E((.13,-.215,.38),(.05,.03,.05),"#ffffff"),E((-.13,-.24,.38),(.025,.02,.03),"#1b1f2a"),E((.13,-.24,.38),(.025,.02,.03),"#1b1f2a"),B((0,-.225,.24),(.3,.03,.05),"tint2",.01)],parent="base")
    part("toast",(0,0,.5),[],[B((0,0,.58),(.34,.055,.28),"#d9964a",.05),B((0,-.03,.58),(.26,.02,.2),"#f3c987",.02)],parent="top")
@model
def shaker():
    part("base",(0,0,0),[],foot());part("top",(0,0,.09),[],[Y((0,0,.1),(0,0,.62),.27,.2,"#eaf6ff",12),Y((0,0,.1),(0,0,.42),.25,.215,"tint",12),Y((0,0,.62),(0,0,.74),.22,.2,"#aab5c2",16),E((0,0,.74),(.2,.2,.1),"#aab5c2")]+[E((math.cos(a)*.09,math.sin(a)*.09,.825),.02,"#2b2f38") for a in[i*1.256 for i in range(5)]]+[E((-.08,-.225,.5),(.04,.025,.04),"#1b1f2a"),E((.08,-.225,.5),(.04,.025,.04),"#1b1f2a")],parent="base")
@model
def teapot():
    part("base",(0,0,0),[],foot());part("top",(0,0,.09),[E((0,0,.4),(.34,.34,.3),"tint"),C((0,-.28,.36),(0,-.6,.62),.09,.055,"tint")],[T((0,.36,.42),.15,.035,"tint",(0,90,0)),Y((0,0,.66),(0,0,.71),.2,.17,"tint2",16),E((0,0,.75),.055,"tint2"),T((0,0,.4),.335,.022,"tint2"),E((-.14,-.29,.48),(.035,.03,.045),"#1b1f2a"),E((.14,-.29,.48),(.035,.03,.045),"#1b1f2a"),Y((0,-.58,.61),(0,-.63,.655),.06,.07,"tint2",12)],.028,900,"base")
@model
def fan():
    part("base",(0,0,0),[],foot());part("top",(0,0,.09),[],[Y((0,0,.09),(0,0,.45),.05,.05,"#8a96a3",10),Y((0,.12,.6),(0,-.02,.6),.14,.16,"tint",14),T((0,-.1,.6),.33,.022,"#aab5c2",(90,0,0)),T((0,-.1,.6),.2,.012,"#aab5c2",(90,0,0))],parent="base")
    part("spin",(0,-.09,.6),[],[E((0,-.1,.6),.065,"tint2")]+[B((math.cos(a)*.17,-.09,.6+math.sin(a)*.17),(.24,.02,.12),"#fff7e0",.02,(18,-math.degrees(a),0)) for a in(0,2.094,4.189)],parent="top")
@model
def jam():
    part("base",(0,0,0),[],foot());part("top",(0,0,.09),[],[Y((0,0,.09),(0,0,.54),.27,.27,"tint",18),Y((0,0,.54),(0,0,.6),.24,.24,"#eaf6ff",18),Y((0,0,.6),(0,0,.7),.27,.26,"tint2",18),B((0,-.26,.3),(.3,.04,.22),"#fff7e0",.02),E((-.06,-.285,.33),(.03,.015,.035),"#1b1f2a"),E((.06,-.285,.33),(.03,.015,.035),"#1b1f2a"),C((-.04,-.285,.255),(.04,-.285,.255),.01,.01,"#1b1f2a"),Y((.1,.05,.62),(.26,.14,1.02),.025,.025,"#c9a77a",8),E((.27,.145,1.05),(.07,.04,.09),"#c9a77a",(0,20,0))],parent="base")
@model
def mixer():
    part("base",(0,0,0),[],foot());part("top",(0,0,.09),[],[Y((0,0,.09),(0,0,.34),.28,.24,"tint",16),B((0,-.24,.2),(.24,.06,.09),"#26323d",.02),E((-.06,-.275,.2),.025,"#7dffb0"),E((.04,-.275,.2),.025,"#ffd84d"),Y((0,0,.34),(0,0,.78),.17,.25,"#d5f3ff",12),Y((0,0,.36),(0,0,.6),.165,.21,"tint2",12),Y((0,0,.78),(0,0,.86),.26,.24,"#26323d",16),T((0,.28,.56),.12,.03,"#26323d",(0,90,0))],parent="base")
@model
def boat():

    H="tint";D="#b9824f"
    vs=[];fs=[]
    import bmesh
    # hull: rounded cross-sections from stern to bow
    S=[(1.25,.5,.06),(.8,.62,.0),(.2,.66,-.02),(-.4,.6,.0),(-.95,.4,.1),(-1.35,.1,.3)];me=bpy.data.meshes.new("body");bm=bmesh.new();rings=[]
    for y,w,b in S:
        top=.42+max(0,-y)*.14;r=[bm.verts.new(p) for p in[(-w*.96,y,top),(-w,y,top-.1),(-w*.82,y,b+.02),(-w*.35,y,b-.12),(w*.35,y,b-.12),(w*.82,y,b+.02),(w,y,top-.1),(w*.96,y,top),(w*.84,y,top),(w*.8,y,b+.16),(-w*.8,y,b+.16),(-w*.84,y,top)]];rings.append(r)
    cols=[]
    for a,b in zip(rings,rings[1:]):
        for i in range(12):
            f=bm.faces.new((a[i],a[(i+1)%12],b[(i+1)%12],b[i]));f.material_index=1 if i in(7,11,0,6) else 2 if i==9 else 3 if i in(2,3,4) else 0
    f=bm.faces.new(rings[0]);f.material_index=0;bm.faces.new(rings[-1][::-1]).material_index=0;bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(me);bm.free();o=bpy.data.objects.new("body",me);bpy.context.collection.objects.link(o)
    for c in(H,"#fff4dc",D,"#3d4c5a"):me.materials.append(mat(c))
    PARTS["hull0"]=o
    X=[B((0,.25,.78),(.66,.62,.66),"#fff4dc",.05),B((0,.25,1.16),(.82,.8,.1),"tint2",.03),B((0,-.07,.88),(.46,.03,.28),"#7fc8e0",.01),B((-.335,.25,.88),(.03,.36,.28),"#7fc8e0",.01),B((.335,.25,.88),(.03,.36,.28),"#7fc8e0",.01),Y((0,.35,1.2),(0,.35,1.75),.028,.02,"#8a5a34",8),T((0,1.27,.36),.13,.045,"#ff7a3d",(90,0,0)),Y((-.3,-.72,.25),(-.3,-.72,.45),.12,.12,"#c9a77a",10),B((.28,-.65,.28),(.3,.26,.2),"#a86f3e",.02),E((0,-1.18,.68),(.07,.05,.07),"#ffe9a8"),Y((-.52,.62,.45),(-.62,.72,.6),.05,.05,"#5b6470",8),Y((.52,.62,.45),(.62,.72,.6),.05,.05,"#5b6470",8)]
    extra=[make(p,False) for p in X]
    for o2,p in zip(extra,X):o2.data.materials.clear();o2.data.materials.append(mat(p[colour(p)]))
    o=join([o]+extra)
    for f in o.data.polygons:f.use_smooth=True
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35));o.name="body"
# light copies for games that draw hundreds at once
LO="nibbler hopper chomper frosty ant beetle wasp snail folk".split()
if __name__=="__main__":
    want=sys.argv[1:] or list(R)
    for n in want:
        bpy.ops.wm.read_factory_settings(use_empty=True);PARTS.clear();ABS.clear();R[n]()
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,n+".glb"),export_format="GLB",export_apply=True,export_animations=False,export_texcoords=False,export_yup=True)
        if n in LO:
            for o in bpy.data.objects:
                if o.type=="MESH":m=o.modifiers.new("lo","DECIMATE");m.ratio=.3
            bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,n+"_lo.glb"),export_format="GLB",export_apply=True,export_animations=False,export_texcoords=False,export_yup=True)
            for o in bpy.data.objects:
                if o.type=="MESH":o.modifiers.clear()
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)),n+".blend"),compress=True)
        print("made",n,sum(sum(len(f.vertices)-2 for f in o.data.polygons) for o in bpy.data.objects if o.type=="MESH"),"tris",os.path.getsize(os.path.join(OUT,n+".glb")),flush=True)
