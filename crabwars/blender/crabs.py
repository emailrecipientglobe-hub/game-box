# Crab Wars: builds, rigs and animates every crab. Run: python3 crabs.py  (needs the bpy module)
import bpy,math,os
from mathutils import Vector as V,Quaternion as Q,Matrix
HERE=os.path.dirname(os.path.abspath(__file__));OUT=os.path.join(HERE,"..","models")
rad=math.radians
def lin(h):
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]+[1]
class Mesh:
    """Collects rigid parts; every vertex belongs to exactly one bone."""
    def __init__(s):s.v=[];s.f=[];s.m=[];s.b=[];s.mats=[]
    def mat(s,c):
        if c not in s.mats:s.mats.append(c)
        return s.mats.index(c)
    def add(s,vs,fs,cols,bone):
        o=len(s.v);s.v+=vs;s.b+=[bone]*len(vs)
        for i,f in enumerate(fs):s.f.append([o+k for k in f]);s.m.append(s.mat(cols[i] if isinstance(cols,list) else cols))
    def tube(s,pts,bone,col,n=5,up=V((0,0,1)),caps=True,band=None):
        """pts: (position, width, height). band: colour per segment."""
        vs=[];fs=[];cs=[]
        P=[V(p[0]) for p in pts]
        for i,p in enumerate(pts):
            d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized();a=d.cross(up)
            if a.length<1e-3:a=d.cross(V((0,1,0)))
            a.normalize();b=a.cross(d);w=p[1];h=p[2] if len(p)>2 else w
            for k in range(n):
                t=2*math.pi*(k+.5)/n;vs.append(P[i]+a*math.cos(t)*w+b*math.sin(t)*h)
        for i in range(len(pts)-1):
            for k in range(n):fs.append([i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k]);cs.append(band[i%len(band)] if band else col)
        if caps:
            e=(len(pts)-1)*n;fs.append(list(range(n))[::-1]);cs.append(band[0] if band else col);fs.append([e+k for k in range(n)]);cs.append(band[(len(pts)-2)%len(band)] if band else col)
        s.add(vs,fs,cs,bone)
    def ball(s,c,r,bone,col,n=8,m=5,sc=(1,1,1)):
        vs=[V(c)+V((0,0,r*sc[2]))];fs=[]
        for j in range(1,m):
            a=math.pi*j/m
            for k in range(n):
                t=2*math.pi*k/n;vs.append(V(c)+V((math.sin(a)*math.cos(t)*r*sc[0],math.sin(a)*math.sin(t)*r*sc[1],math.cos(a)*r*sc[2])))
        vs.append(V(c)-V((0,0,r*sc[2])));L=len(vs)-1
        for k in range(n):fs.append([0,1+k,1+(k+1)%n])
        for j in range(m-2):
            for k in range(n):a=1+j*n;fs.append([a+k,a+n+k,a+n+(k+1)%n,a+(k+1)%n])
        a=1+(m-2)*n
        for k in range(n):fs.append([a+k,L,a+(k+1)%n])
        s.add(vs,fs,col,bone)
TEAM="team"
def shell(M,z,hx,hy,top,bot,col,belly,shade,n=16,front=1.0,spots=None,bumps=False):
    """Domed carapace: wide at the front, narrow at the back, with a crisp rim."""
    rings=[(.34,.97),(.52,.84),(.8,.5),(1,.04)];vs=[V((0,.02,z+top))];fs=[];cs=[]
    def out(t,r):
        c,s=math.cos(t),math.sin(t);k=(abs(c)**2.6+abs(s)**2.6)**(-1/2.6);y=s*k;w=1-.26*max(0,y)-.10*max(0,-y)*front
        return V((c*k*w*hx*r,y*hy*r,0))
    for r,h in rings:
        for k in range(n):vs.append(out(2*math.pi*k/n,r)+V((0,0,z+top*h)))
    for r,h in((.86,-.55),(.5,-1)):
        for k in range(n):vs.append(out(2*math.pi*k/n,r)+V((0,0,z+bot*h)))
    vs.append(V((0,0,z-bot)));
    for k in range(n):fs.append([0,1+k,1+(k+1)%n]);cs.append(col)
    for j in range(5):
        for k in range(n):
            a=1+j*n;fs.append([a+k,a+n+k,a+n+(k+1)%n,a+(k+1)%n])
            cs.append(TEAM if j==0 else (shade if spots and (k*5+j*3)%7 in(0,3) and j==1 else col) if j<3 else belly)
    a=1+5*n
    for k in range(n):fs.append([a+k,len(vs)-1,a+(k+1)%n]);cs.append(belly)
    M.add(vs,fs,cs,"body")
    if bumps:
        for k in range(15):
            t=k*2.4;r=.25+.62*(k/15);p=out(t,r);h=top*(1-r*r*.62);M.tube([(p+V((0,0,z+h-.03)),.05,.05),(p*1.05+V((0,0,z+h+.11)),.006,.006)],"body",shade if k%2 else col,4)
def eyes(M,x,y,z,h,r):
    for s in(1,-1):
        M.tube([((s*x,y,z),r*.5),((s*x*1.08,y-.02,z+h),r*.45)],"body","#2a2630",5);M.ball((s*x*1.1,y-.03,z+h+r*.8),r,"body","#17141c",7,5,(.82,.82,1.25));M.ball((s*x*1.1+r*.3,y-.03-r*.62,z+h+r*1.35),r*.3,"body","#ffffff",4,3)
def leg(M,B,i,s,hip,knee,ank,tip,w,cols,joint,seg=None):
    n=f"leg{'L' if s>0 else 'R'}{i}";a,b,c=n+"a",n+"b",n+"c";h,k,q,t=map(V,(hip,knee,ank,tip));B[a]=(h,k,"body");B[b]=(k,q,a);B[c]=(q,t,b)
    if seg:
        def ln(p,r,w0,w1,m):return[(p.lerp(r,j/m),w0+(w1-w0)*j/m) for j in range(m+1)]
        M.tube(ln(h,k,w,w*.86,seg[0]),a,None,6,band=cols);M.tube(ln(k,q,w*.84,w*.6,seg[1]),b,None,6,band=cols);M.tube(ln(q,t,w*.58,w*.1,seg[2]),c,None,6,band=cols[::-1])
        M.ball(k,w*1.02,b,joint,6,4);M.ball(q,w*.74,c,joint,6,4)
    else:
        M.tube([(h,w*.7,w*.8),(h.lerp(k,.55),w*.98,w*1.25),(k,w*.62,w*.7)],a,cols[0]);M.tube([(k.lerp(q,-.05),w*.62,w*.7),(k.lerp(q,.5),w*.78,w*.95),(q,w*.5,w*.55)],b,cols[1]);M.tube([(q.lerp(t,-.05),w*.5,w*.58),(q.lerp(t,.4),w*.46,w*.56),(t,w*.07,w*.07)],c,cols[2])
def claw(M,B,s,sh,el,wr,k,col,dark,tipc,fat=1,cuff=True):
    """Upper arm, forearm, palm with fixed finger, and a moving thumb."""
    n="claw"+("L" if s>0 else "R");sh,el,wr=map(V,(sh,el,wr));d=(V((-s*.20,-1,-.46))).normalized();L=.52*k;side=V((s,0,0))
    pe=wr+d*L*.55;B[n+"a"]=(sh,el,"body");B[n+"b"]=(el,wr,n+"a");B[n+"c"]=(wr,wr+d*L,n+"b");th=wr+d*L*.42+V((-s*.13*k*fat,0,.03*k));B[n+"d"]=(th,th+d*L*.5,n+"c")
    M.tube([(sh,.07*k,.07*k),(sh.lerp(el,.5),.095*k,.1*k),(el,.075*k,.08*k)],n+"a",col);M.tube([(el.lerp(wr,-.06),.075*k,.08*k),(el.lerp(wr,.55),.11*k,.12*k),(wr,.08*k,.085*k)],n+"b",col,6)
    if cuff:M.tube([(wr-d*.03*k,.1*k*fat,.115*k),(wr+d*.05*k,.125*k*fat,.145*k)],n+"c",TEAM,7,caps=False)
    M.tube([(wr,.08*k,.1*k),(wr+d*L*.2,.17*k*fat,.21*k),(wr+d*L*.45,.185*k*fat,.225*k),(wr+d*L*.66+side*.05*k,.12*k*fat,.15*k),(wr+d*L*.9+side*.045*k+V((0,0,-.02*k)),.066*k,.075*k),(wr+d*L*1.16+V((-s*.03*k,0,-.02*k)),.012*k,.014*k)],n+"c",None,7,band=[col,col,col,col,tipc])
    M.tube([(th,.06*k,.08*k),(th+d*L*.24+V((-s*.05*k,0,.0)),.07*k,.085*k),(th+d*L*.5+V((-s*.035*k,0,-.01*k)),.045*k,.055*k),(th+d*L*.72+V((s*.045*k,0,-.02*k)),.01*k,.012*k)],n+"d",None,6,band=[col,col,tipc])
def spiral(M,c,R):
    """Coiled snail shell lying back over the crab."""
    N=34;turns=2.75;n=9;rows=[];ax=V((0,.80,.60)).normalized();u=V((1,0,0));w=ax.cross(u)
    for i in range(N+1):
        t=i/N;g=(1-t)**1.12*.93+.07;a=t*turns*2*math.pi+2.0;rr=R*.60*g;cc=V(c)+(u*math.cos(a)+w*math.sin(a))*R*.46*g+ax*(R*1.02*(1-g));e=(u*math.cos(a)+w*math.sin(a));row=[]
        for k in range(n):q=2*math.pi*k/n;row.append(cc+e*math.cos(q)*rr+ax*math.sin(q)*rr*.94)
        rows.append(row)
    vs=[v for r in rows for v in r];fs=[];cs=[]
    for i in range(N):
        for k in range(n):fs.append([i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k]);cs.append(TEAM if k==1 and i<N-6 else "#e2b584" if k in(0,2,4) else "#f8e2c0")
    fs.append(list(range(n))[::-1]);cs.append("#7d4a33");fs.append([N*n+k for k in range(n)]);cs.append("#e2b584");M.add(vs,fs,cs,"shell")
def build(k):
    M=Mesh();B={"body":(V((0,0,.3)),V((0,0,.6)),None)};P=dict(swing=20,lift=26,claw=1)
    ang=[36,10,-16,-44]
    def legs(hx,hy,z,L,kz,w,cols,joint,out=.80,ang=ang,seg=None):
        for i,a in enumerate(ang):
            for s in(1,-1):
                d=V((s*math.cos(rad(a)),-math.sin(rad(a)),0));h=V((d.x*hx*out,d.y*hy*out,z));K=h+d*L[0]+V((0,0,kz-z));A=K+d*L[1]+V((0,0,-(kz)*.52));T=A+d*L[2];T.z=0;leg(M,B,i,s,h,K,A,T,w,cols,joint,seg)
    if k=="common":
        c,d="#e8392c","#b9241f";shell(M,.42,.54,.40,.21,.17,c,"#f3c98f",d);eyes(M,.17,-.30,.52,.10,.062);legs(.54,.40,.38,(.26,.24,.10),.60,.072,(c,c,d),d)
        for s in(1,-1):claw(M,B,s,(s*.36,-.26,.38),(s*.56,-.46,.42),(s*.46,-.68,.38),.92,c,d,"#b9241f")
    if k=="ghost":
        c,d="#f6d585","#dcae58";shell(M,.40,.43,.30,.15,.14,c,"#fff0c9",d,front=.3);eyes(M,.13,-.22,.47,.17,.068);legs(.43,.30,.36,(.28,.25,.11),.60,.052,(c,c,d),d)
        for s in(1,-1):claw(M,B,s,(s*.28,-.19,.35),(s*.46,-.36,.38),(s*.38,-.54,.34),.66,c,d,"#fff3d6")
        P.update(swing=30,lift=32)
    if k=="stone":
        c,d="#5b6078","#3d4157";shell(M,.50,.68,.50,.27,.22,c,"#a08d86",d,spots=1);eyes(M,.20,-.38,.62,.10,.066);legs(.68,.50,.44,(.27,.25,.10),.68,.10,(c,c,d),d)
        for s in(1,-1):claw(M,B,s,(s*.46,-.32,.46),(s*.80,-.56,.54),(s*.70,-.88,.50),1.55,c,d,"#3d4157",1.18)
        P.update(swing=16,lift=20)
    if k=="hermit":
        c,d="#f47a24","#c9531a";shell(M,.40,.42,.36,.17,.15,c,"#f9b06a",d);eyes(M,.13,-.31,.50,.13,.06);legs(.42,.36,.34,(.26,.22,.09),.54,.068,(c,c,d),d)
        for s in(1,-1):claw(M,B,s,(s*.28,-.26,.35),(s*.46,-.46,.38),(s*.38,-.66,.34),.84,c,d,"#c9531a",1.1)
        B["shell"]=(V((0,.2,.5)),V((0,.6,.9)),"body");spiral(M,(0,.20,.70),.62)
    if k=="coconut":
        c,d="#7a4bd0","#5733a6";shell(M,.60,.74,.56,.34,.26,c,"#b49be6","#9b7bea",spots=1);eyes(M,.22,-.42,.77,.12,.078);legs(.74,.56,.52,(.34,.30,.12),.86,.108,(c,"#8a5fe0",d),d)
        for s in(1,-1):claw(M,B,s,(s*.52,-.36,.54),(s*.88,-.64,.64),(s*.74,-.98,.58),1.62,c,d,"#5733a6",1.12)
        P.update(swing=17,lift=22)
    if k=="spider":
        o,w="#f0752a","#fbe0b4";shell(M,3.7,.95,1.0,.62,.48,o,w,"#d9551c",front=1.6,bumps=True);eyes(M,.24,-.86,4.0,.24,.13)
        B["body"]=(V((0,0,3.4)),V((0,0,4.0)),None);A2=[44,15,-18,-50]
        for i,a in enumerate(A2):
            for s in(1,-1):
                q=V((s*math.cos(rad(a)),-math.sin(rad(a)),0));h=q*.78+V((0,0,3.62));K=h+q*1.75+V((0,0,1.45));T0=K+q*1.35+V((0,0,-2.7));T=T0+q*.42;T.z=0;leg(M,B,i,s,h,K,T0,T,.175,(o,w),o,(4,5,4))
        for s in(1,-1):
            claw(M,B,s,(s*.55,-.72,3.6),(s*1.05,-1.75,3.95),(s*.72,-2.55,3.05),1.75,o,"#d9551c",w,.62);
        P.update(swing=13,lift=13)
    # ---- mesh and armature ----
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(k);me.from_pydata(M.v,[],M.f);me.validate();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o)
    for c in M.mats:
        m=bpy.data.materials.new("Team" if c==TEAM else "C"+c);m.use_nodes=True;b=m.node_tree.nodes["Principled BSDF"];b.inputs["Base Color"].default_value=lin("#e8392c" if c==TEAM else c);b.inputs["Roughness"].default_value=.55;me.materials.append(m)
    for i,p in enumerate(me.polygons):p.material_index=M.m[i]
    for b in B:g=o.vertex_groups.new(name=b);g.add([i for i,q in enumerate(M.b) if q==b],1,"REPLACE")
    bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode="OBJECT");bpy.ops.object.shade_smooth_by_angle(angle=rad(38))
    ar=bpy.data.armatures.new("Rig");R=bpy.data.objects.new("Rig",ar);bpy.context.collection.objects.link(R);bpy.context.view_layer.objects.active=R;bpy.ops.object.mode_set(mode="EDIT")
    for n,(h,t,p) in B.items():
        e=ar.edit_bones.new(n);e.head=h;e.tail=t
        if p:e.parent=ar.edit_bones[p]
    bpy.ops.object.mode_set(mode="OBJECT");o.parent=R;md=o.modifiers.new("Rig","ARMATURE");md.object=R
    # ---- animation: rotations are given round model axes ----
    pb=R.pose.bones;rest={n:ar.bones[n].matrix_local.to_quaternion() for n in B};fps=20;bpy.context.scene.render.fps=fps
    X,Y,Z=V((1,0,0)),V((0,1,0)),V((0,0,1));big=k=="spider";H=B["body"][0].z
    def rot(n,*r):
        q=Q()
        for ax,a in r:q=Q(ax,rad(a))@q
        pb[n].rotation_quaternion=rest[n].inverted()@q@rest[n]
    def move(n,v):pb[n].location=rest[n].inverted()@V(v)
    def pose(c,t):
        """c: clip, t: 0..1"""
        for b in pb:b.rotation_mode="QUATERNION";b.rotation_quaternion=Q();b.location=(0,0,0)
        W=2*math.pi*t;sn=math.sin;amp=.6 if big else 1
        for i in range(4):
            for s,S in((1,"L"),(-1,"R")):
                a=ang[i];ax=V((-math.sin(rad(a)),-s*math.cos(rad(a)),0)).normalized();n=f"leg{S}{i}";ph=W+(math.pi if (i+(s<0))%2 else 0)
                if c=="Walk":sw=math.cos(ph)*P["swing"];up=max(0,sn(ph));rot(n+"a",(ax,P["lift"]*up),(Z,s*sw));rot(n+"b",(ax,-P["lift"]*.55*up))
                if c=="Idle":rot(n+"a",(ax,1.5*sn(W+i)))
                if c=="Attack":k2=sn(math.pi*min(1,t*1.4));rot(n+"a",(Z,s*(7 if i<2 else -7)*k2*amp))
                if c=="Defeat":e=min(1,t*1.7);f=min(1,max(0,t*2-.6));rot(n+"a",(ax,58*f+sn(t*40+i)*9*(1-t)));rot(n+"b",(ax,-62*f));rot(n+"c",(ax,-34*f))
        for s,S in((1,"L"),(-1,"R")):
            n="claw"+S;off=0 if s>0 else math.pi
            if c=="Idle":rot(n+"a",(X,-3*sn(W+off)));rot(n+"d",(Z,s*10*max(0,sn(W*2+off))))
            if c=="Walk":rot(n+"a",(X,-5+4*sn(W*2)),(Z,s*4*sn(W+off)))
            if c=="Attack":
                lead=1 if s>0 else .55;w=min(1,t/.35);hit=0 if t<.35 else math.sin(math.pi*(t-.35)/.65)
                rot(n+"a",(X,-34*w*(1-hit)*lead if t<.35 else -34*(1-min(1,(t-.35)/.2))*lead+26*hit*lead),(Z,s*(16*w*(1-hit)-12*hit)));rot(n+"d",(Z,s*(26*w if t<.45 else 26*max(0,1-(t-.45)/.12))))
            if c=="Gather":g=max(0,sn(W+off));rot(n+"a",(X,30*g),(Z,-s*8*g));rot(n+"b",(X,10*g));rot(n+"d",(Z,s*20*max(0,sn(W+off+1.2))))
            if c=="Defeat":f=min(1,t*2);rot(n+"a",(X,-52*f+sn(t*34)*10*(1-t)),(Z,s*24*f));rot(n+"d",(Z,s*22*f))
        S=H if big else .42;z0={"stone":.62,"coconut":.78}.get(k,.42)
        if c=="Idle":move("body",(0,0,.018*S/.42*sn(W)));
        if c=="Walk":move("body",(0,0,.022*S/.42*abs(sn(W))));rot("body",(Y,2.6*sn(W)*amp))
        if c=="Attack":h=0 if t<.35 else math.sin(math.pi*(t-.35)/.65);move("body",(0,(.07*min(1,t/.35)*(1-h)-.30*h)*(2.2 if big else 1),0));rot("body",(X,-7*min(1,t/.35)*(1-h)+9*h))
        if c=="Gather":rot("body",(X,8+3*sn(W*2)));move("body",(0,-.03,-.04+.015*sn(W*2)))
        if c=="Defeat":
            e=min(1,t*1.9);e=e*e*(3-2*e)
            if big:move("body",(0,0,-(H-.75)*min(1,t*1.25)**2));rot("body",(X,-14*e),(Y,20*e))
            else:move("body",(0,0,.75*math.sin(math.pi*e)*(1-.0)+.17*e*(z0/.42)));rot("body",(Y,180*e))
        if "shell" in B and c in("Walk","Idle"):rot("shell",(Y,2*sn(W+.6)))
    R.animation_data_create()
    for c,sec in(("Idle",2.4),("Walk",.7 if not big else 1.5),("Attack",.7 if not big else 1.2),("Gather",1.0),("Defeat",1.1 if not big else 2.4)):
        act=bpy.data.actions.new(c);R.animation_data.action=act;n=round(sec*fps)
        for f in range(n+1):
            pose(c,f/n)
            for b in pb:b.keyframe_insert("rotation_quaternion",frame=f)
            for b in("body",):pb[b].keyframe_insert("location",frame=f)
        tr=R.animation_data.nla_tracks.new();tr.name=c;st=tr.strips.new(c,0,act);
        try:st.action_slot=act.slots[0]
        except Exception:pass
        tr.mute=True;R.animation_data.action=None
    for b in pb:b.rotation_quaternion=Q();b.location=(0,0,0)
    tris=sum(len(p.vertices)-2 for p in me.polygons);print("CRAB",k,"tris",tris,"bones",len(B),"size",[round(x,2) for x in o.dimensions])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,k+".blend"),compress=True)
    bpy.ops.object.select_all(action="SELECT");bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,k+".glb"),export_format="GLB",export_yup=True,export_animations=True,export_animation_mode="NLA_TRACKS",export_texcoords=False,export_optimize_animation_size=True)
if __name__=="__main__":
    for k in("common","ghost","stone","hermit","coconut","spider"):build(k)
