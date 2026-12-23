# Battle World: turns free CC0 models into light, matching battle units with three detail levels.
# Sources: KayKit Adventurers + Skeletons (Kay Lousberg, CC0), Quaternius (CC0). Duck, chicken, cannon, catapult, tower and spears are ours.
# Run: KAY=<folder with the KayKit repos> RAW=<folder with unpacked Quaternius GLBs> python3 units.py [names]
import bpy,math,os,sys,glob,colorsys
import numpy as np
from mathutils import Vector as V,Quaternion as Q,Matrix
from meshkit import Mesh,TEAM,lin,rad,HERE,OUT
KAY=os.environ.get("KAY","/home/claude/bw/src");RAW=os.environ.get("RAW","/home/claude/bw/raw")
A=KAY+"/KayKit-Character-Pack-Adventures-1.0/addons/kaykit_character_pack_adventures/";S=KAY+"/KayKit-Character-Pack-Skeletons-1.0/addons/kaykit_character_pack_skeletons/"
def ls(x):return x*12.92 if x<=.0031308 else 1.055*x**(1/2.4)-.055
imgs={}
def pix(im):
    if im.name not in imgs:a=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(a);imgs[im.name]=a.reshape(im.size[1],im.size[0],4)
    return imgs[im.name]
def facecol(o,p,names={}):
    m=o.material_slots[p.material_index].material if o.material_slots else None
    if m and m.name.split(".")[0] in names:h=names[m.name.split(".")[0]];return[int(h[i:i+2],16)/255 for i in(1,3,5)]
    if m and m.node_tree:
        t=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'),None);b=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None);uv=o.data.uv_layers.active
        if t and uv and t.image:T=pix(t.image);u=np.mean([uv.data[i].uv[:] for i in p.loop_indices],0);return[float(x) for x in T[int((u[1]%1)*T.shape[0])%T.shape[0],int((u[0]%1)*T.shape[1])%T.shape[1],:3]]
        if b:return[ls(x) for x in b.inputs['Base Color'].default_value[:3]]
    return[.6,.6,.6]
def hsv(c):h,s,v=colorsys.rgb_to_hsv(*c);return h*360,s,v
def paint(o,team,names={},tone=None):
    """Colours each face from its texture, and marks the faces that take the team colour."""
    me=o.data;C=[];K=[]
    for p in me.polygons:
        c=facecol(o,p,names)
        if tone:c=tone(o.name,c)
        k=team(o.name,*hsv(c),p) if team else 0
        if k:l=min(1,.3*c[0]+.59*c[1]+.11*c[2]);l=.55+.55*l;c=[l,l,l]
        C.append(c);K.append(k)
    while me.color_attributes:me.color_attributes.remove(me.color_attributes[0])
    while me.uv_layers:me.uv_layers.remove(me.uv_layers[0])
    a=me.color_attributes.new("Col","FLOAT_COLOR","CORNER");u=me.uv_layers.new(name="mask")
    for p,c,k in zip(me.polygons,C,K):
        q=[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]
        for i in p.loop_indices:a.data[i].color=(*q,1);u.data[i].uv=(k,0)
    me.materials.clear();me.materials.append(bpy.data.materials.get("Unit") or bpy.data.materials.new("Unit"))
def obj(M,name="part"):
    me=bpy.data.meshes.new(name);me.from_pydata(M.v,[],M.f);me.validate();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
    for c in M.mats:m=bpy.data.materials.new("X"+c);m.use_nodes=True;m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=lin("#d0d0d0" if c==TEAM else c);me.materials.append(m)
    for i,p in enumerate(me.polygons):p.material_index=M.m[i]
    bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode="OBJECT")
    T=[M.mats.index(TEAM)] if TEAM in M.mats else [];tm=[M.m[i] in T for i in range(len(M.m))];paint(o,lambda n,h,s,v,p:1 if tm[p.index] else 0);return o
def bind(o,arm,bone):
    """Rigidly attaches a mesh to one bone, keeping where it is now."""
    M=o.matrix_world.copy();o.parent=None;o.matrix_world=Matrix();o.data.transform(M);o.vertex_groups.clear();g=o.vertex_groups.new(name=bone);g.add(range(len(o.data.vertices)),1,"REPLACE")
def finish(k,parts,arm,clips,tris,fps=24):
    bpy.ops.object.select_all(action='DESELECT')
    for o in parts:
        for m in list(o.modifiers):o.modifiers.remove(m)
        if o.parent:M=o.matrix_world.copy();o.parent=None;o.data.transform(M)
        o.matrix_world=Matrix();o.select_set(True)
    bpy.context.view_layer.objects.active=parts[0]
    if len(parts)>1:bpy.ops.object.join()
    o=parts[0];o.name="L0";bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.mesh.remove_doubles(threshold=.0004);bpy.ops.mesh.delete_loose();bpy.ops.object.mode_set(mode="OBJECT")
    n=sum(len(p.vertices)-2 for p in o.data.polygons);L=[]
    for i,t in enumerate(tris):
        q=o if i==0 else src.copy()
        if i==0:src=o.copy();src.data=o.data.copy()
        else:q.data=src.data.copy();bpy.context.collection.objects.link(q)
        q.name=f"L{i}";bpy.ops.object.select_all(action='DESELECT');q.select_set(True);bpy.context.view_layer.objects.active=q
        if t<n:d=q.modifiers.new("d","DECIMATE");d.ratio=t/n;bpy.ops.object.modifier_apply(modifier="d")
        for v in q.data.vertices:
            pass
        bpy.ops.object.vertex_group_limit_total(group_select_mode='ALL',limit=2 if i==0 else 1);bpy.ops.object.vertex_group_normalize_all(group_select_mode='ALL',lock_active=False);bpy.ops.object.shade_flat()
        q.data.color_attributes.active_color=q.data.color_attributes["Col"];q.data.color_attributes.render_color_index=0;q.data.transform(arm.matrix_world.inverted());q.parent=arm;q.matrix_parent_inverse=Matrix();q.matrix_basis=Matrix();m=q.modifiers.new("Rig","ARMATURE");m.object=arm;L.append(q)
    # keep just the clips the game uses, with the game's names
    ad=arm.animation_data;ad.action=None;have={t.name:t for t in ad.nla_tracks};want={}
    for new,old in clips.items():
        t=have.get(old) or next((x for y,x in have.items() if y.split("|")[-1].endswith(old)),None)
        if not t:print("  NO CLIP",k,old,sorted(have)[:40]);continue
        want[new]=(t.strips[0].action,getattr(t.strips[0],"action_slot",None))
    for t in list(ad.nla_tracks):ad.nla_tracks.remove(t)
    for new,(a,sl) in want.items():
        t=ad.nla_tracks.new();t.name=new;st=t.strips.new(new,0,a)
        if sl:
            try:st.action_slot=sl
            except Exception:pass
        t.mute=True
    arm.data.pose_position="POSE"
    for b in arm.pose.bones:b.matrix_basis=Matrix()
    bpy.ops.object.select_all(action='DESELECT');arm.select_set(True)
    for q in L:q.select_set(True)
    for x in list(bpy.data.objects):
        if x not in L and x!=arm:bpy.data.objects.remove(x)
    bpy.context.scene.render.fps=fps;bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,k+".blend"),compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,k+".glb"),export_format="GLB",use_selection=True,export_yup=True,export_animations=True,export_animation_mode="NLA_TRACKS",export_force_sampling=True,export_vertex_color="ACTIVE",export_normals=False,export_materials="NONE",export_all_influences=False,export_active_vertex_color_when_no_material=True)
    print("UNIT",k,"from",n,"to",[sum(len(p.vertices)-2 for p in q.data.polygons) for q in L],"clips",list(want),"KB",os.path.getsize(os.path.join(OUT,k+".glb"))>>10)
def load(f):
    bpy.ops.wm.read_factory_settings(use_empty=True);imgs.clear();bpy.ops.import_scene.gltf(filepath=f,guess_original_bind_pose=RAW not in f);arm=next(o for o in bpy.data.objects if o.type=="ARMATURE");arm.data.pose_position="REST";bpy.context.view_layer.update();return arm
def meshes():return[o for o in bpy.data.objects if o.type=="MESH" and "Icosphere" not in o.name]
def relto(arm,o,bone):return(arm.matrix_world@arm.data.bones[bone].matrix_local).inverted()@o.matrix_world
def place(arm,o,bone,rel):o.matrix_world=arm.matrix_world@arm.data.bones[bone].matrix_local@rel
W=dict(Idle="Idle",Walk="Walking_A",Run="Running_A",Death="Death_A",Cheer="Cheer")
def grab(f):
    b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);n=[o for o in bpy.data.objects if o not in b];L=[o for o in n if o.type=="MESH"];bpy.context.view_layer.update();T=[(o,o.matrix_world.copy()) for o in L]
    for o,M in T:o.parent=None;o.data=o.data.copy();o.data.transform(M);o.matrix_world=Matrix()
    m=L[0]
    if len(L)>1:
        bpy.ops.object.select_all(action="DESELECT")
        for o in L:o.select_set(True)
        bpy.context.view_layer.objects.active=m;bpy.ops.object.join();n=[o for o in bpy.data.objects if o not in b]
    for o in n:
        if o!=m:bpy.data.objects.remove(o)
    return m
HAND=None
def kay(k,file,keep,team,clips,extra=None,tris=(1500,440,130),tone=None):
    global HAND
    arm=load(file);P=[]
    if "Knight" in file:HAND=(relto(arm,bpy.data.objects["1H_Sword"],"handslot.r"),relto(arm,bpy.data.objects["Rectangle_Shield"],"handslot.l"))
    for o in meshes():
        if not any(q==o.name or q.endswith("*") and o.name.startswith(q[:-1]) for q in keep):bpy.data.objects.remove(o);continue
        paint(o,team,tone=tone)
        if o.parent_type=="BONE":bind(o,arm,o.parent_bone)
        P.append(o)
    if extra:P+=extra(arm)
    finish(k,P,arm,{**W,**clips},tris)
def spear():
    M=Mesh();M.tube([((0,0,-.95),.035),((0,0,1.55),.03)],"b","#8a5a34",6);M.tube([((0,0,1.5),.05),((0,0,1.6),.085,.03),((0,0,1.98),.006)],"b","#c9d3da",4);M.tube([((0,0,1.3),.05),((0,0,1.5),.05)],"b",TEAM,6);return obj(M,"spear")
def withspear(arm):o=spear();place(arm,o,"handslot.r",HAND[0]);bind(o,arm,"handslot.r");return[o]
red=lambda n,h,s,v,p:1 if s>.45 and(h<18 or h>340) else 0
def knightT(n,h,s,v,p):return 1 if "Cape" in n or s>.5 and(h<14 or h>345) or "Rectangle" in n and s<.3 and v>.42 or "Badge" in n and s<.3 and v>.42 else 0
blue=lambda n,h,s,v,p:1 if s>.28 and 185<h<225 or "Cape" in n else 0
green=lambda n,h,s,v,p:1 if s>.5 and 100<h<170 else 0
violet=lambda n,h,s,v,p:1 if s>.28 and 228<h<262 and "Head" not in n or "Cape" in n and s>.4 else 0
bone=lambda n,h,s,v,p:1 if s>.42 and(h>320 or h<8) or "Cloak" in n else 0
def mix(a,b,t):return[x+(y-x)*t for x,y in zip(a,b)]
def rider(f,keep,clip,team,frame=0):
    """A soldier frozen in one pose, ready to sit on something."""
    b=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f);n=[o for o in bpy.data.objects if o not in b];ar=next(o for o in n if o.type=="ARMATURE");ar.data.pose_position="POSE"
    for t in ar.animation_data.nla_tracks:t.mute=t.name!=clip
    ar.animation_data.action=None;bpy.context.scene.frame_set(frame);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();out=[]
    for o in n:
        if o.type=="MESH" and any(q==o.name.split(".0")[0] or q.endswith("*") and o.name.startswith(q[:-1]) for q in keep):
            paint(o,team);bpy.context.view_layer.update();e=o.evaluated_get(bpy.context.evaluated_depsgraph_get());me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=bpy.context.evaluated_depsgraph_get());me.transform(o.matrix_world);q=bpy.data.objects.new("rider",me);bpy.context.collection.objects.link(q);out.append(q)
    for o in n:bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for q in out:q.select_set(True)
    bpy.context.view_layer.objects.active=out[0];bpy.ops.object.join();o=out[0];m=o.modifiers.new("d","DECIMATE");m.ratio=.42;bpy.ops.object.modifier_apply(modifier="d");return o
def raw(k,clips,team=None,names={},keep=None,extra=None,tris=(1500,440,130),tone=None,fix=None):
    arm=load(f"{RAW}/{k[1]}.glb");P=[]
    for o in meshes():
        if keep and not any(q==o.name for q in keep):bpy.data.objects.remove(o);continue
        paint(o,team,names,tone)
        if o.parent_type=="BONE":bind(o,arm,o.parent_bone)
        elif not o.vertex_groups:bind(o,arm,arm.data.bones[0].name)
        P.append(o)
    if extra:P+=extra(arm)
    finish(k[0],P,arm,clips,tris)
def size(P):c=[o.matrix_world@v.co for o in P for v in o.data.vertices];return[(min(p[i] for p in c),max(p[i] for p in c)) for i in range(3)]
def flagpole(M,x,y,z,h=1.1,s=1):
    M.tube([((x,y,z),.03*s),((x,y,z+h),.025*s)],"b","#7c4f2a",5);M.add([V((x,y,z+h)),V((x,y+.75*s,z+h-.2*s)),V((x,y,z+h-.45*s)),V((x+.02,y,z+h)),V((x+.02,y+.75*s,z+h-.2*s)),V((x+.02,y,z+h-.45*s))],[[0,1,2],[5,4,3]],TEAM,"b")
def bx(M,x,y,z,w,d,h,c):vs=[V((x+a*w/2,y+b*d/2,z+q*h)) for q in(0,1) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];M.add(vs,[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],c,"b")
# ---- our own small rigs ----
def rig(k,M,B,poses,tris):
    bpy.ops.wm.read_factory_settings(use_empty=True);o=obj(M,"L0")
    for b in B:g=o.vertex_groups.new(name=b);g.add([i for i,q in enumerate(M.b) if q==b],1,"REPLACE")
    ar=bpy.data.armatures.new("Rig");R=bpy.data.objects.new("Rig",ar);bpy.context.collection.objects.link(R);bpy.context.view_layer.objects.active=R;bpy.ops.object.mode_set(mode="EDIT")
    for n,(h,p) in B.items():
        e=ar.edit_bones.new(n);e.head=h;e.tail=V(h)+V((0,0,.2))
        if p:e.parent=ar.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT");rest={n:ar.bones[n].matrix_local.to_quaternion() for n in B};pb=R.pose.bones;R.animation_data_create();AX=dict(x=V((1,0,0)),y=V((0,1,0)),z=V((0,0,1)))
    for c,(sec,fn) in poses.items():
        a=bpy.data.actions.new(c);R.animation_data.action=a;n=round(sec*24)
        for f in range(n+1):
            P=fn(f/n)
            for b in pb:
                b.rotation_mode="QUATERNION";q=Q();r=P.get(b.name,{})
                for ax in "xyz":
                    if ax in r:q=Q(AX[ax],rad(r[ax]))@q
                b.rotation_quaternion=rest[b.name].inverted()@q@rest[b.name];b.location=rest[b.name].inverted()@V(r.get("t",(0,0,0)));b.keyframe_insert("rotation_quaternion",frame=f);b.keyframe_insert("location",frame=f)
        t=R.animation_data.nla_tracks.new();t.name=c;st=t.strips.new(c,0,a)
        try:st.action_slot=a.slots[0]
        except Exception:pass
        t.mute=True;R.animation_data.action=None
    finish(k,[o],R,{c:c for c in poses},tris)
sn=lambda t:math.sin(2*math.pi*t)
def bird(k,body,dark,beak,comb,helm):
    M=Mesh();M.ball((0,.02,.46),.30,"body",body,9,6,(.86,1.18,.86));M.tube([((0,.28,.52),.17),((0,.52,.66),.09),((0,.60,.76),.02)],"body",dark,6)
    M.tube([((0,-.20,.56),.13),((0,-.27,.82),.10),((0,-.28,.95),.10)],"head",body,7);M.ball((0,-.30,1.0),.155,"head",body,8,5)
    if k=="duck":M.tube([((0,-.42,.98),.075,.045),((0,-.62,.955),.085,.022),((0,-.66,.95),.03,.012)],"head",beak,6)
    else:M.tube([((0,-.42,1.0),.05),((0,-.56,.98),.008)],"head",beak,5);M.ball((0,-.42,.90),.045,"head",comb,5,4)
    for s in(1,-1):
        M.ball((s*.105,-.40,1.045),.034,"head","#1c1a22",5,4);M.tube([((s*.20,-.12,.56),.10,.05),((s*.29,.10,.50),.15,.05),((s*.24,.40,.46),.03,.02)],"wing"+"LR"[s<0],dark,6);M.tube([((s*.12,.03,.28),.045),((s*.12,.0,.05),.035)],"leg"+"LR"[s<0],beak,5);M.tube([((s*.12,.04,.03),.05,.02),((s*.12,-.17,.03),.10,.02)],"leg"+"LR"[s<0],beak,4)
    if helm:M.ball((0,-.29,1.06),.172,"head","#aab4c0",9,5,(1,1,.88));M.tube([((0,-.29,1.0),.19),((0,-.29,1.045),.19)],"head",TEAM,9,V((0,1,0)));M.tube([((0,-.29,1.19),.025),((0,-.29,1.30),.012)],"head",TEAM,5)
    else:
        for i in range(3):M.ball((0,-.36+i*.09,1.17-abs(i-1)*.02),.062,"head",comb,5,4,(.5,1,1.2))
    M.tube([((0,-.16,.64),.215,.15),((0,-.12,.55),.245,.17)],"body",TEAM,9,V((0,0,1)))
    B={"body":((0,0,.35),None),"head":((0,-.2,.62),"body"),"wingL":((.2,-.1,.58),"body"),"wingR":((-.2,-.1,.58),"body"),"legL":((.12,.03,.3),"body"),"legR":((-.12,.03,.3),"body")}
    def walk(a):return lambda t:{"body":dict(y=sn(t)*a*.35,t=(0,0,abs(sn(t))*.05)),"legL":dict(x=sn(t)*a),"legR":dict(x=-sn(t)*a),"head":dict(x=sn(2*t)*6),"wingL":dict(y=-abs(sn(t))*a*.7),"wingR":dict(y=abs(sn(t))*a*.7)}
    att=lambda t:{"head":dict(x=-30*max(0,1-t*4)*(t*4 if t<.25 else 0)+(70*math.sin(math.pi*(t-.2)/.8) if t>.2 else -25*t*5)),"body":dict(x=18*math.sin(math.pi*t),t=(0,-.12*math.sin(math.pi*t),0)),"wingL":dict(y=-60*math.sin(math.pi*t)),"wingR":dict(y=60*math.sin(math.pi*t))}
    die=lambda t:{"body":dict(y=180*min(1,t*1.6),t=(0,0,.35*math.sin(math.pi*min(1,t*1.6))-.02)),"legL":dict(x=sn(t*4)*30*(1-t)),"legR":dict(x=-sn(t*4)*30*(1-t)),"wingL":dict(y=-50*t),"wingR":dict(y=50*t),"head":dict(x=-25*t)}
    rig(k,M,B,{"Idle":(1.6,lambda t:{"head":dict(z=sn(t)*16,x=sn(2*t)*4),"body":dict(t=(0,0,.01*sn(t)))}),"Walk":(.5,walk(26)),"Run":(.34,walk(40)),"Attack":(.6,att),"Death":(.9,die),"Cheer":(.6,lambda t:{"body":dict(t=(0,0,.22*abs(sn(t/2)))),"wingL":dict(y=-70-30*sn(t)),"wingR":dict(y=70+30*sn(t))})},(700,300,110))
def wheel(M,x,y,z,r,b,w=.07):
    n=12
    for s in range(n):
        a,c=2*math.pi*s/n,2*math.pi*(s+1)/n;M.tube([((x,y+math.cos(a)*r,z+math.sin(a)*r),w,.05),((x,y+math.cos(c)*r,z+math.sin(c)*r),w,.05)],b,"#6b4326",4,V((1,0,0)),caps=False)
    for s in range(3):a=math.pi*s/3;d=V((0,math.cos(a)*r,math.sin(a)*r));M.tube([(V((x,y,z))-d,.03),(V((x,y,z))+d,.03)],b,"#8a5a34",4)
    M.tube([((x-.1,y,z),.1),((x+.1,y,z),.1)],b,"#565d66",7)
def cannon():
    M=Mesh();M.tube([((0,.55,.62),.20),((0,.4,.66),.23),((0,-.2,.76),.19),((0,-1.0,.90),.155),((0,-1.08,.914),.20),((0,-1.22,.94),.19)],"gun",None,10,band=["#454c57","#59626e","#454c57","#e3b341","#454c57"]);M.ball((0,.62,.61),.10,"gun","#454c57",6,4);M.tube([((0,-1.215,.94),.12),((0,-1.235,.943),.12)],"gun","#15171c",9)
    for s in(1,-1):M.tube([((s*.27,-.35,.58),.055,.13),((s*.27,.45,.42),.055,.12),((s*.16,1.35,.10),.05,.09)],"base","#8a5a34",4);wheel(M,s*.5,-.05,.52,.50,"wheel")
    M.tube([((-.5,-.05,.52),.05),((.5,-.05,.52),.05)],"base","#565d66",6);bx2=[((-.3,.5,.35),(.3,.5,.35))];M.tube([(bx2[0][0],.06),(bx2[0][1],.06)],"base","#8a5a34",4);M.tube([((0,.05,.70),.235),((0,-.14,.735),.215)],"gun",TEAM,10);M.tube([((.33,1.0,.2),.025),((.33,1.0,1.75),.022)],"base","#7c4f2a",5);M.add([V((.33,1.0,1.75)),V((.33,1.62,1.55)),V((.33,1.0,1.33)),V((.35,1.0,1.75)),V((.35,1.62,1.55)),V((.35,1.0,1.33))],[[0,1,2],[5,4,3]],TEAM,"base")
    B={"base":((0,0,.4),None),"gun":((0,.05,.70),"base"),"wheel":((0,-.05,.52),"base")}
    roll=lambda t:{"wheel":dict(x=-360/4*t*4/3),"base":dict(t=(0,0,.015*abs(sn(2*t))))}
    fire=lambda t:{"base":dict(t=(0,.55*math.exp(-t*5)*min(1,t*14),.05*math.sin(math.pi*min(1,t*4)))),"gun":dict(x=9*math.exp(-t*6)*min(1,t*14)),"wheel":dict(x=50*math.exp(-t*5)*min(1,t*14))}
    rig("cannon",M,B,{"Idle":(1,lambda t:{}),"Walk":(1.0,roll),"Run":(.7,roll),"Attack":(.9,fire),"Death":(.8,lambda t:{"base":dict(y=74*min(1,t*1.5)**2,t=(0,0,.1*math.sin(math.pi*min(1,t*1.5))-.05*t)),"gun":dict(z=30*t,x=-20*t)})},(1100,420,130))
def catapult():
    M=Mesh();w="#8a5a34";d="#6b4326"
    for s in(1,-1):
        M.tube([((s*.62,-1.35,.55),.09),((s*.62,1.35,.55),.09)],"base",w,4);M.tube([((s*.62,-.75,.55),.075),((s*.55,-.02,1.85),.065)],"base",d,4);M.tube([((s*.62,.70,.55),.075),((s*.55,.0,1.85),.065)],"base",d,4)
        for y in(-1.0,1.0):wheel(M,s*.82,y,.42,.40,"wheel"+("F" if y<0 else "B"),.06)
    for y in(-1.25,0,1.25):M.tube([((-.7,y,.55),.075),((.7,y,.55),.075)],"base",w,4)
    M.tube([((-.68,0,1.85),.10),((.68,0,1.85),.10)],"base",TEAM,6);M.tube([((0,.05,.62),.085),((0,1.05,.95),.08),((0,1.85,1.22),.07)],"arm",w,5);M.tube([((0,1.85,1.18),.16),((0,2.02,1.30),.33),((0,2.10,1.42),.35)],"arm",d,8);M.tube([((-.5,.05,.62),.12),((.5,.05,.62),.12)],"arm","#c9a26a",6);M.ball((0,2.06,1.44),.22,"arm","#7d8690",7,5)
    M.tube([((.62,-1.3,.6),.03),((.62,-1.3,2.1),.025)],"base","#7c4f2a",5);M.add([V((.62,-1.3,2.1)),V((.62,-.55,1.88)),V((.62,-1.3,1.6)),V((.64,-1.3,2.1)),V((.64,-.55,1.88)),V((.64,-1.3,1.6))],[[0,1,2],[5,4,3]],TEAM,"base")
    B={"base":((0,0,.5),None),"arm":((0,.05,.62),"base"),"wheelF":((0,-1.0,.42),"base"),"wheelB":((0,1.0,.42),"base")};roll=lambda t:{"wheelF":dict(x=-120*t),"wheelB":dict(x=-120*t),"base":dict(t=(0,0,.02*abs(sn(2*t))))}
    fire=lambda t:{"arm":dict(x=(-10*t/.2 if t<.2 else 98*min(1,(t-.2)/.14) if t<.45 else 98*(1-(t-.45)/.55))),"base":dict(x=(4*math.sin(math.pi*(t-.3)/.3) if .3<t<.6 else 0))}
    rig("catapult",M,B,{"Idle":(1,lambda t:{}),"Walk":(1.2,roll),"Run":(.8,roll),"Attack":(1.3,fire),"Death":(.9,lambda t:{"base":dict(y=-68*min(1,t*1.5)**2,t=(0,0,-.1*t)),"arm":dict(x=60*t)})},(1300,460,150))
QA=dict(Idle="Idle",Walk="Walk",Run="Run",Attack="Punch",Death="Death")
def howdah(arm):
    P=meshes();X,Y,Z=size([o for o in P if o.name=="Triceratops"]);cx=0;cy=Y[0]+(Y[1]-Y[0])*.50;h=Z[1]-Z[0];b=min(arm.data.bones,key=lambda q:((arm.matrix_world@q.head_local)-V((0,cy,Z[0]+h*.62))).length).name;s=h/2.6;top=Z[0]+h*.80;M=Mesh();w="#8a5a34"
    bx(M,0,cy,top-.42*s,1.75*s,2.0*s,.5*s,TEAM);bx(M,0,cy,top+.05*s,1.5*s,1.7*s,.12*s,"#6b4326")
    for x in(-1,1):
        bx(M,x*.70*s,cy,top+.12*s,.1*s,1.7*s,.72*s,w)
        for y in(-.62,0,.62):bx(M,x*.70*s,cy+y*s,top+.84*s,.12*s,.34*s,.22*s,"#e3b341")
        M.tube([((x*.92*s,cy,top-.55*s),.38*s),((x*.99*s,cy,top-.55*s),.34*s)],"b","#e3b341",9,V((0,0,1)));M.tube([((x*.98*s,cy,top-.55*s),.28*s),((x*1.03*s,cy,top-.55*s),.24*s)],"b",TEAM,9,V((0,0,1)))
    for y in(-1,1):
        bx(M,0,cy+y*.80*s,top+.12*s,1.5*s,.1*s,.72*s,w)
        for x in(-.35,.35):bx(M,x*s,cy+y*.80*s,top+.84*s,.36*s,.12*s,.22*s,"#e3b341")
    flagpole(M,.6*s,cy+.7*s,top+.5*s,1.7*s,1.2*s);o=obj(M,"tower");r=rider(A+"Characters/gltf/Rogue_Hooded.glb",["Rogue_*","2H_Crossbow"],"2H_Ranged_Aiming",green);k=1.25*s/ (max(v.co.z for v in r.data.vertices) or 1)*1.05;r.data.transform(Matrix.Translation(V((0,cy,top+.15*s)))@Matrix.Scale(k,4));r.matrix_world=Matrix();o.matrix_world=Matrix();bind(o,arm,b);bind(r,arm,b);return[o,r]
def stagrider(arm):
    P=meshes();X,Y,Z=size([o for o in P if o.name=="Stag"]);L=Y[1]-Y[0];bones=arm.data.bones;H=lambda q:arm.matrix_world@q.head_local;sh=max((v for o in P if o.name=="Stag" for v in [o.matrix_world@x.co for x in o.data.vertices] if abs(v.x-(X[0]+X[1])/2)<L*.08 and Y[0]+L*.40<v.y<Y[0]+L*.68),key=lambda v:v.z);b=min(bones,key=lambda q:(H(q)-sh).length).name;h=sh.z
    r=rider(A+"Characters/gltf/Knight.glb",["Knight_*"],"Sit_Chair_Idle",knightT);zz=[v.co.z for v in r.data.vertices];k=h*.98/(max(zz)-min(zz));hip=min(zz)+(max(zz)-min(zz))*.27;r.data.transform(Matrix.Translation(V((0,sh.y+.02*L,h)))@Matrix.Scale(k,4)@Matrix.Translation(V((0,0,-hip))))
    M=Mesh();y0=sh.y;w=(X[1]-X[0]);bw=max(abs(v.x) for o in P if o.name=="Stag" for v in [o.matrix_world@x.co for x in o.data.vertices] if Y[0]+L*.35<v.y<Y[0]+L*.7 and v.z>h*.6)*1.12
    vs=[];n=5
    for i in range(n+1):
        y=y0-L*.20+L*.48*i/n
        for x,z in((-bw*1.12,h*.50),(-bw*1.1,h*.80),(-bw*.55,h*1.03),(bw*.55,h*1.03),(bw*1.1,h*.80),(bw*1.12,h*.50)):vs.append(V((x,y,z-(.03*h if i in(0,n) else 0))))
    fs=[[i*6+j,i*6+j+1,i*6+j+7,i*6+j+6] for i in range(n) for j in range(5)];fs+=[f[::-1] for f in fs];M.add(vs,fs,TEAM,"b");lx=-bw*1.35;M.tube([((lx,y0+L*.28,h*1.12),.02*h,.02*h),((lx,y0-L*.10,h*1.16),.055*h,.055*h),((lx,y0-L*.14,h*1.165),.03*h,.03*h),((lx,y0-L*1.05,h*1.25),.006*h,.006*h)],"b",None,6,band=["#d8dde2","#e3b341",TEAM]);o=obj(M,"cloth");o.matrix_world=r.matrix_world=Matrix();bind(o,arm,b);bind(r,arm,b);return[o,r]
def rexarmor(arm):
    P=meshes();X,Y,Z=size(P);h=Z[1]-Z[0];M=Mesh();c=V((0,Y[0]+(Y[1]-Y[0])*.42,Z[0]+h*.72));return[]
gl=A+"Characters/gltf/";sg=S+"Characters/gltf/"
def blade(arm):
    o=grab(S+"Assets/gltf/Skeleton_Blade.gltf");q=grab(S+"Assets/gltf/Skeleton_Shield_Small_A.gltf");paint(o,None);paint(q,lambda n,h,s,v,p:1 if s>.35 and(h>320 or h<12) else 0);place(arm,o,"handslot.r",HAND[0]);place(arm,q,"handslot.l",HAND[1]);bind(o,arm,"handslot.r");bind(q,arm,"handslot.l");return[o,q]
lighter=lambda f:lambda n,c:mix(c,(1,1,1),f)
U={
"sword":lambda:kay("sword",gl+"Knight.glb",["Knight_*","1H_Sword","Rectangle_Shield"],knightT,dict(Attack="1H_Melee_Attack_Slice_Diagonal"),tone=lighter(.10)),
"spear":lambda:kay("spear",gl+"Rogue.glb",["Rogue_*"],green,dict(Attack="1H_Melee_Attack_Stab"),withspear),
"bow":lambda:kay("bow",gl+"Rogue_Hooded.glb",["Rogue_*","2H_Crossbow"],green,dict(Idle="2H_Ranged_Aiming",Attack="2H_Ranged_Shoot",Death="Death_B")),
"axe":lambda:kay("axe",gl+"Barbarian.glb",["Barbarian_Arm*","Barbarian_Body","Barbarian_Cape","Barbarian_Hat","Barbarian_Head","Barbarian_Leg*","2H_Axe"],blue,dict(Idle="2H_Melee_Idle",Run="Running_B",Attack="2H_Melee_Attack_Chop",Death="Death_B")),
"mage":lambda:kay("mage",gl+"Mage.glb",["Mage_*","2H_Staff"],violet,dict(Attack="Spellcast_Shoot")),
"skeleton":lambda:kay("skeleton",sg+"Skeleton_Warrior.glb",["Skeleton_*"],bone,dict(Walk="Walking_D_Skeletons",Attack="1H_Melee_Attack_Chop",Death="Death_C_Skeletons"),blade),
"giant":lambda:raw(("giant","orc_brute"),dict(Idle="Idle",Walk="Walk",Run="Run",Attack="Weapon",Death="Death",Cheer="Yes"),lambda n,h,s,v,p:1 if s>.35 and 200<h<290 else 0,tone=lambda n,c:mix(c,(.80,.52,.36),.55) if hsv(c)[1]>.3 and(hsv(c)[0]<25 or hsv(c)[0]>330) and "Weapon" not in n else c,tris=(1900,560,170)),
"trike":lambda:raw(("trike","triceratops"),dict(Idle="Idle",Walk="Walk",Run="Run",Attack="Attack",Death="Death"),extra=howdah,tris=(2300,700,220),tone=lambda n,c:mix(c,(.62,.68,.74),.55)),
"trex":lambda:raw(("trex","trex"),dict(Idle="Idle",Walk="Walk",Run="Run",Attack="Attack",Death="Death"),lambda n,h,s,v,p:1 if s>.4 and 280<h<345 or 50<h<72 and .15<s<.4 and v>.4 else 0,tone=lambda n,c:mix(c,(.40,.62,.36),.6) if hsv(c)[1]<.12 and .15<hsv(c)[2]<.5 else c,tris=(1800,560,170)),
"dragon":lambda:raw(("dragon","dragon"),dict(Idle="Flying_Idle",Walk="Fast_Flying",Run="Fast_Flying",Attack="Headbutt",Death="Death"),lambda n,h,s,v,p:1 if 270<h<335 and s>.3 else 0,tone=lambda n,c:mix(c,(.20,.17,.22),.72) if hsv(c)[1]>.6 and hsv(c)[0]<25 else c,tris=(2200,640,190)),
"stag":lambda:raw(("stag","stag"),dict(Idle="Idle",Walk="Walk",Run="Gallop",Attack="Attack_Headbutt",Death="Death"),extra=stagrider,tris=(2500,760,240),tone=lambda n,c:mix(c,(.93,.83,.66),.35) if "Horn" not in n else mix(c,(.85,.76,.6),.75)),
"wolf":lambda:raw(("wolf","wolf"),dict(Idle="Idle",Walk="Walk",Run="Gallop",Attack="Attack",Death="Death"),lambda n,h,s,v,p:0,extra=lambda arm:collar(arm),tris=(1200,400,120)),
"tank":lambda:tank(),
"trooper":lambda:raw(("trooper","soldier"),dict(Idle="Idle_Shoot",Walk="Run_Gun",Run="Run_Gun",Attack="Idle_Shoot",Death="Death",Cheer="Yes"),lambda n,h,s,v,p:1 if "ShoulderPad" in n or "Head" in n and 60<h<95 and s>.2 and v>.2 else 0,keep=["Body","Head","AK","ShoulderPad.L","ShoulderPad.R"],tris=(1700,480,140)),
"mech":lambda:raw(("mech","mech"),dict(Idle="Idle",Walk="Walk",Run="Run",Attack="Shoot_Big",Death="Death",Cheer="Dance"),lambda n,h,s,v,p:1 if s>.25 and(80<h<200 or h<30 and s>.6) else 0,tris=(2000,620,190)),
"zombie":lambda:raw(("zombie","zombie_grunt"),dict(Idle="Idle",Walk="Walk",Run="Run",Attack="Attack",Death="Death"),lambda n,h,s,v,p:1 if 280<h<345 and s>.3 or 240<h<280 and s>.3 else 0,tris=(1400,440,130)),
"goblin":lambda:raw(("goblin","goblin"),dict(Idle="Idle",Walk="Walk",Run="Run",Attack="Attack",Death="Death"),lambda n,h,s,v,p:1 if s<.2 and v<.42 or 260<h<300 else 0,tris=(1300,420,120)),
"duck":lambda:bird("duck","#fbf6ea","#e6dcc6","#f59b2f","#e2453a",True),"chicken":lambda:bird("chicken","#fdfbf5","#ead9bd","#f2b233","#e2362f",False),"cannon":cannon,"catapult":catapult}
def collar(arm):
    P=meshes();o=P[0];hb=next((b for b in arm.data.bones if "neck" in b.name.lower()),None) or next(b for b in arm.data.bones if "head" in b.name.lower());W=arm.matrix_world;h=W@hb.head_local;t=W@hb.tail_local;c=h.lerp(t,.5);d=(t-h).normalized();vs=[o.matrix_world@v.co for v in o.data.vertices];D=max(o.dimensions);near=[((v-c)-d*((v-c).dot(d))).length for v in vs if abs((v-c).dot(d))<.06*D and (v-c).length<.3*D];r=(max(near) if near else .12*D)*1.03;M=Mesh();M.tube([(c-d*r*.4,r),(c+d*r*.35,r*.98)],"b",TEAM,10);q=obj(M,"collar");bind(q,arm,hb.name);return[q]
def tank():
    arm=load(RAW+"/tank_heavy.glb");P=[]
    for o in meshes():
        base=dict(Tank_body=(.42,.47,.36),Tank_Gun=(.33,.36,.32),Tank_Turret=(.48,.53,.40)).get(o.name,(.26,.25,.27));paint(o,(lambda n,h,s,v,p:1 if n=="Tank_Turret" else 0),tone=lambda n,c,b=base:b)
        if o.parent_type=="BONE":bind(o,arm,o.parent_bone)
        elif not o.vertex_groups:bind(o,arm,arm.data.bones[0].name)
        P.append(o)
    print("  tank bones",[b.name for b in arm.data.bones][:12]);finish("tank",P,arm,dict(Walk="Tank_Forward",Run="Tank_Forward",Idle="Tank_Forward"),(1800,560,170))
if __name__=="__main__":
    N=sys.argv[1:] or list(U)
    if "sword" not in N:N=["sword"]+N
    for k in N:
        try:U[k]()
        except Exception as e:
            import traceback;print("FAILED",k);traceback.print_exc()
