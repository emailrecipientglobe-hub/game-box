# Crab Wars: sand buildings, the shrine and beach scenery. Run: python3 buildings.py
import bpy,math,os,random
from mathutils import Vector as V,noise
from crabs import Mesh,TEAM,lin,OUT,HERE,rad
S1,S2,S3,S4="#eab566","#d99c4b","#bf8038","#f7cf8a";DARK="#5a351c";WOOD,WD="#a8703f","#7c4f2a";PINK,CORAL,SHELL="#f7a8b8","#f2746b","#fff0dc";R1,R2,R3="#8a6250","#74503f","#a37a62"
pi=math.pi
def cyl(M,x,y,z,r0,r1,h,c,n=12,top=None,rings=1):
    band=c if isinstance(c,list) else [c]*rings;rings=len(band);M.tube([((x,y,z+h*i/rings),r0+(r1-r0)*i/rings) for i in range(rings+1)],"b",None,n,V((0,1,0)),band=band)
    if top:M.tube([((x,y,z+h-.01),r1*.97),((x,y,z+h+.012),r1*.9)],"b",top,n,V((0,1,0)))
def box(M,x,y,z,w,d,h,c,yaw=0,taper=1):
    vs=[];ca,sa=math.cos(yaw),math.sin(yaw)
    for q,t in((0,1),(h,taper)):
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):px,py=a*w/2*t,b*d/2*t;vs.append(V((x+px*ca-py*sa,y+px*sa+py*ca,z+q)))
    M.add(vs,[[3,2,1,0],[4,5,6,7],[0,1,5,4],[1,2,6,5],[2,3,7,6],[3,0,4,7]],c,"b")
def crown(M,x,y,z,r,n,c,w=.32,h=.3,d=.2):
    for i in range(n):a=2*pi*i/n;box(M,x+math.cos(a)*r,y+math.sin(a)*r,z,d,w,h,c,a,.86)
def flag(M,x,y,z,h=1.5,s=1):
    M.tube([((x,y,z),.035*s),((x,y,z+h),.028*s)],"b",WD,5);M.ball((x,y,z+h),.07*s,"b",S4,6,4)
    vs=[];N=5
    for i in range(N+1):
        t=i/N;w=math.sin(t*5)*.10*s*t;hh=.62*s*(1-t*.42)
        for q in(0,1):
            for e in(-.012,.012):vs.append(V((x+t*1.05*s,y+w+e,z+h-.08-hh*q-t*.10*s)))
    fs=[]
    for i in range(N):a=i*4;fs+=[[a,a+4,a+6,a+2],[a+3,a+7,a+5,a+1],[a,a+1,a+5,a+4],[a+2,a+6,a+7,a+3]]
    fs+=[[0,2,3,1],[N*4,N*4+1,N*4+3,N*4+2]];M.add(vs,fs,TEAM,"b")
def door(M,x,y,z,w,h,yaw=0,c=DARK):
    """Dark arch facing -y (rotated by yaw)."""
    n=7;pts=[(-w/2,0)]+[(-math.cos(pi*i/n)*w/2,h-w/2+math.sin(pi*i/n)*w/2) for i in range(n+1)]+[(w/2,0)];ca,sa=math.cos(yaw),math.sin(yaw);vs=[]
    for dy in(-.02,.12):
        for a,b in pts:vs.append(V((x+a*ca-dy*sa,y+a*sa+dy*ca,z+b)))
    k=len(pts);M.add(vs,[list(range(k))]+[[i,i+k,(i+1)%k+k,(i+1)%k] for i in range(k)],c,"b")
def scallop(M,x,y,z,s,yaw,c=PINK,lean=.5):
    ca,sa=math.cos(yaw),math.sin(yaw);vs=[V((0,0,0))];n=8
    for e in(0,1):
        for i in range(n+1):
            a=pi*(.08+.84*i/n);r=s*(1 if i%2 else .92)*(1 if e else .55);dy=(.18*s if e==0 else .0)+(0 if i%2 else .05*s);vs.append(V((math.cos(a)*r,-dy,math.sin(a)*r)))
    vs.append(V((0,.1*s,.1*s)));L=len(vs)-1;out=[]
    for v in vs:y1=v.y*math.cos(lean)+v.z*math.sin(lean);z1=v.z*math.cos(lean)-v.y*math.sin(lean);out.append(V((x+v.x*ca-y1*sa,y+v.x*sa+y1*ca,z+z1)))
    fs=[];cs=[]
    for i in range(n):fs+=[[0,1+i,2+i],[1+i,n+2+i,n+3+i,2+i],[L,n+3+i,n+2+i]];q=c if i%2 else SHELL;cs+=[q,q,c]
    fs+=[[0,L,n+2],[0,n+2,1],[0,2*n+2,L],[0,n+1,2*n+2]];cs+=[c]*4;M.add(out,fs,cs,"b")
def cone_shell(M,x,y,z,s,yaw,c="#ffd9a8",d="#e99a6c"):
    a=V((math.cos(yaw),math.sin(yaw),.18));p=V((x,y,z+.18*s));M.tube([(p-a*.55*s,.02*s),(p-a*.3*s,.13*s),(p,.24*s),(p+a*.22*s,.22*s),(p+a*.5*s,.02*s)],"b",None,7,band=[c,d,c,SHELL])
def rough(M,k,s=1.7,start=0):
    for i in range(start,len(M.v)):v=M.v[i];M.v[i]=v+noise.noise_vector(v*s)*k
def rock(M,x,y,z,r,sc,seed,cols=(R1,R2,R3),n=8,m=6):
    o=len(M.v);M.ball((x,y,z),r,"b",cols[0],n,m,sc)
    for i in range(o,len(M.v)):v=M.v[i];q=noise.noise_vector(v*(1.1/r)+V((seed*3.1,seed,0)));M.v[i]=v+q*r*.42
def castle():
    M=Mesh();n=6
    for i in range(24):pass
    M.tube([((0,0,-.2),4.3),((0,0,.12),3.95),((0,0,.32),3.5)],"b",S1,20,V((0,1,0)));rough(M,.16,.9)
    for i in range(n):
        a=2*pi*(i+.5)/n-pi/2;b=a+2*pi/n;x,y=math.cos(a)*3.1,math.sin(a)*3.1;x2,y2=math.cos(b)*3.1,math.sin(b)*3.1
        cyl(M,x,y,.2,.68,.54,1.75,[S3,S2,S2],10);cyl(M,x,y,1.95,.64,.66,.24,S4,10);crown(M,x,y,2.17,.53,6,S1,.26,.26,.17)
        mx,my=(x+x2)/2,(y+y2)/2;yw=math.atan2(y2-y,x2-x);box(M,mx,my,.2,2.5,.46,1.25,S2,yw,.96);box(M,mx,my,1.45,2.4,.56,.16,S4,yw)
        if i!=5:
            for j in(-.75,-.25,.25,.75):box(M,mx+math.cos(yw)*j,my+math.sin(yw)*j,1.6,.3,.46,.24,S1,yw,.9)
    for s in(1,-1):cyl(M,s*.72,-2.78,.2,.5,.42,2.15,[S2,S1,S2],9);cyl(M,s*.72,-2.78,2.35,.5,.52,.2,S4,9);crown(M,s*.72,-2.78,2.54,.4,5,S1,.24,.24,.15)
    door(M,0,-2.98,.2,.86,1.3);scallop(M,0,-3.05,1.62,.42,0,PINK,.15)
    cyl(M,0,0,.2,1.95,1.62,1.9,[S3,S2,S1],14);cyl(M,0,0,2.1,1.78,1.8,.26,S4,14);crown(M,0,0,2.35,1.6,11,S1,.42,.32,.24)
    cyl(M,0,0,2.2,1.22,.98,1.6,[S2,S1],12);cyl(M,0,0,3.8,1.12,1.14,.24,S4,12);crown(M,0,0,4.03,.98,8,S1,.38,.3,.2)
    M.tube([((0,0,3.9),.62),((0,0,4.5),.55),((0,0,5.35),.03)],"b",None,10,V((0,1,0)),band=[S2,CORAL])
    for i in range(6):a=i*pi/3+.3;door(M,math.sin(a)*1.10,-math.cos(a)*1.10,2.75,.26,.5,a)
    for i in range(5):a=i*1.9+.5;(scallop if i%2 else cone_shell)(M,math.cos(a)*3.9,math.sin(a)*3.9,.12,.34,a+pi/2)
    flag(M,0,0,5.2,1.7,1.45);return M
def barracks():
    M=Mesh();M.tube([((0,0,-.2),2.3),((0,0,.1),2.05),((0,0,.24),1.7)],"b",S1,16,V((0,1,0)));rough(M,.13,1.1)
    cyl(M,0,.15,.1,1.42,1.18,1.0,[S3,S2],13);cyl(M,0,.15,1.1,1.36,1.38,.18,S4,13);cyl(M,0,.15,1.25,1.12,.9,.8,[S2,S1],12);cyl(M,0,.15,2.05,1.04,1.06,.16,S4,12);crown(M,0,.15,2.2,.9,7,S1,.36,.26,.2)
    door(M,0,-1.24,.12,.9,.86)
    for s in(1,-1):cyl(M,s*1.45,-.55,.1,.52,.4,1.05,[S3,S2],9);cyl(M,s*1.45,-.55,1.15,.5,.5,.14,S4,9);M.tube([((s*1.45,-.55,1.28),.4),((s*1.45,-.55,1.85),.02)],"b",TEAM,9,V((0,1,0)))
    for s in(1,-1):M.tube([((s*.12,-1.2,1.52),.07),((s*.38,-1.24,1.70),.12),((s*.34,-1.27,1.98),.08),((s*.14,-1.28,2.08),.01)],"b",CORAL,6)
    flag(M,0,.15,2.2,1.4,1);return M
def wall():
    M=Mesh();M.tube([((-1.35,0,-.1),.62,.34),((1.35,0,-.1),.62,.34)],"b",S1,8);rough(M,.08,1.6);box(M,0,0,0,2.5,.62,1.08,S2,0,.95);box(M,0,0,1.06,2.52,.74,.16,S4)
    for j in(-.95,-.32,.32,.95):box(M,j,0,1.2,.38,.62,.3,S1,0,.88)
    for s in(1,-1):cyl(M,s*1.2,0,0,.44,.37,1.4,[S3,S2],8);cyl(M,s*1.2,0,1.4,.43,.43,.14,TEAM,8)
    return M
def tower():
    M=Mesh();M.tube([((0,0,-.2),1.5),((0,0,.1),1.3),((0,0,.22),1.05)],"b",S1,14,V((0,1,0)));rough(M,.10,1.2)
    cyl(M,0,0,.1,.96,.8,1.05,[S3,S2],11);cyl(M,0,0,1.15,.94,.95,.15,S4,11);cyl(M,0,0,1.28,.76,.62,1.0,[S2,S1],10);cyl(M,0,0,2.28,.84,.92,.18,S4,11);crown(M,0,0,2.44,.8,7,S1,.34,.26,.18)
    door(M,0,-.93,.12,.46,.7);door(M,0,-.72,1.55,.24,.42);M.tube([((.18,.1,2.4),.045),((.1,.05,3.85),.04)],"b",SHELL,6)
    n=8;c=V((.1,.05,3.98));vs=[c];fs=[];cs=[]
    for r,h in((.7,-.18),(1.28,-.62)):
        for i in range(n):a=2*pi*i/n;vs.append(c+V((math.cos(a)*r,math.sin(a)*r,h)))
    for i in range(n):
        q=TEAM if i%2 else SHELL;fs+=[[0,1+i,1+(i+1)%n],[1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n]];cs+=[q,q]
    vs.append(c+V((0,0,-.3)));fs+=[[2*n+1,1+n+(i+1)%n,1+n+i] for i in range(n)];cs+=[SHELL]*n;M.add(vs,fs,cs,"b")
    for i in range(3):M.ball((-.35+i*.22,-.32,2.56+(.16 if i==1 else 0)),.14,"b",DARK,6,4)
    return M
def storage():
    M=Mesh();M.tube([((0,0,-.2),2.1),((0,0,.1),1.85),((0,0,.24),1.5)],"b",S1,16,V((0,1,0)));rough(M,.12,1.2)
    for i in range(9):
        a=2*pi*i/9-pi/2+pi/9
        if i==8:continue
        cyl(M,math.cos(a)*1.4,math.sin(a)*1.4,.1,.46,.38,.72+.1*(i%2),[S3,S2],8);cyl(M,math.cos(a)*1.4,math.sin(a)*1.4,.82+.1*(i%2),.42,.42,.1,S4,8)
    rnd=random.Random(4)
    M.ball((0,.05,.35),1.05,"b",PINK,9,5,(1,1,.62))
    for i in range(15):
        a=i*2.4;r=.25+.065*i;(scallop if i%3 else cone_shell)(M,math.cos(a)*r*.85,math.sin(a)*r*.85,1.0-r*r*.42,.36,a,rnd.choice([PINK,CORAL,"#ffd28a","#c9a4e6"]))
    scallop(M,0,.75,.75,1.25,0,CORAL,.25);flag(M,1.25,.75,.7,1.5,.8);return M
def collector():
    M=Mesh();M.tube([((0,0,-.2),1.75),((0,0,.08),1.5),((0,0,.18),1.2)],"b",S1,14,V((0,1,0)));rough(M,.12,1.3)
    cyl(M,-.1,.25,.12,.66,.92,1.35,[TEAM,TEAM,SHELL,TEAM],14);M.tube([((-.1,.25,1.45),1.0),((-.1,.25,1.58),1.0)],"b",SHELL,14,V((0,1,0)))
    pts=[(V((-.1+math.cos(pi*i/8)*.98,.25,1.5+math.sin(pi*i/8)*.85)),.05) for i in range(9)];M.tube(pts,"b",SHELL,5,V((0,1,0)))
    for i in range(6):a=i*1.05;scallop(M,-.1+math.cos(a)*.42,.25+math.sin(a)*.42,1.5,.34,a,[PINK,CORAL,"#ffd28a"][i%3],.4)
    M.tube([((.95,-.55,.0),.06),((1.25,.1,1.55),.055)],"b",WOOD,6);M.tube([((1.18,.1,1.6),.06),((1.42,.1,1.6),.06)],"b",TEAM,6);M.tube([((1.0,-.45,.28),.30,.05),((.86,-.75,-.12),.24,.05)],"b","#5aa9cf",6)
    for i in range(4):cone_shell(M,-.9+i*.45,-.95,.1,.34,i*1.3)
    return M
def shrine():
    M=Mesh();n=9
    for i in range(n):
        a=2*pi*i/n+.17;x,y=math.cos(a)*5.3,math.sin(a)*5.3;h=2.3+.7*((i*5)%3);o=len(M.v);M.tube([((x,y,-.4),.72,.5),((x*.99,y*.99,h*.55),.6,.42),((x*.95,y*.95,h),.40,.3)],"b",None,6,V((-x,-y,0)).normalized(),band=[R2,R1]);rough(M,.17,1.1,o)
        M.tube([((x*.90,y*.90,h*.62),.17),((x*.855,y*.855,h*.62),.05)],"b","glow",6);(scallop if i%2 else cone_shell)(M,x*1.13,y*1.13,.05,.44,a+pi/2,CORAL)
        b=a+pi/n;bx,by=math.cos(b)*4.75,math.sin(b)*4.75;rock(M,bx,by,.05,.55,(1.2,1,.6),i,(R3,R1,R2),7,5)
        for j in range(3):c=b+(j-1)*.09;M.tube([((math.cos(c)*5.35,math.sin(c)*5.35,0),.08),((math.cos(c)*5.5,math.sin(c)*5.5,.5+.25*(j==1)),.06),((math.cos(c+.03)*5.75,math.sin(c+.03)*5.75,.8+.3*(j==1)),.03)],"b",[CORAL,PINK][i%2],5)
    return M
def palm(k):
    M=Mesh();lean=(1.5,-1.0)[k];H=(6.2,4.9)[k];pts=[]
    for i in range(8):t=i/7;pts.append(((lean*t*t,.3*t*t*(1-2*k),H*t-.2),.30-.14*t+.035*(i%2)))
    M.tube(pts,"b",None,7,V((0,1,0)),band=[WOOD,"#96613a"]);c=V((lean,.3*(1-2*k),H-.1))
    for i in range(8):
        a=2*pi*i/8+.3*k;d=V((math.cos(a),math.sin(a),0));L=2.5-(i%3)*.25;s=V((-d.y,d.x,0));vs=[];N=6
        for j in range(N+1):
            t=j/N;p=c+d*L*t+V((0,0,.75*math.sin(t*2.1)-1.75*t*t));w=.44*math.sin(pi*min(1,.16+t*.86))*(1 if j%2 else .82);vs+=[p+s*w+V((0,0,-w*.55)),p,p-s*w+V((0,0,-w*.55)),p+V((0,0,-.05))]
        fs=[];cs=[];G=["#3f9d4b","#57b85a"][i%2]
        for j in range(N):
            b=j*4;fs+=[[b,b+4,b+5,b+1],[b+1,b+5,b+6,b+2],[b+3,b+7,b+4,b],[b+2,b+6,b+7,b+3]];cs+=[G,"#2f8242","#2a7239","#2a7239"]
        M.add(vs,fs,cs,"b")
    for i in range(3):a=i*2.1;M.ball(c+V((math.cos(a)*.26,math.sin(a)*.26,-.22)),.2,"b","#5f3a22",7,5)
    return M
def simple(f):
    M=Mesh();f(M);return M
def rocks(k):
    M=Mesh()
    if k==0:rock(M,0,0,.35,1.1,(1.15,.95,.95),1,(R1,));rock(M,.95,.5,.15,.6,(1,1,.9),5,(R3,));rock(M,-.8,-.55,.1,.5,(1,1.1,.8),7,(R2,))
    if k==1:
        for i,(x,y,h,r) in enumerate([(0,0,3.6,1.15),(1.15,.35,2.6,.9),(-1.05,.25,2.9,.95),(.45,-.9,1.7,.8)]):
            o=len(M.v);M.tube([((x,y,-.5),r*1.1),((x,y,h*.45),r),((x*1.02,y,h*.85),r*.82),((x,y,h),r*.5)],"b",None,7,V((0,1,0)),band=[R2,[R1,R3][i%2],[R3,R1][i%2]]);rough(M,.34,.8,o)
    if k==2:rock(M,0,0,.2,.62,(1.2,.9,.8),11,(R3,));rock(M,.55,-.2,.05,.34,(1,1,.8),13,(R1,))
    return M
def fern(M):
    for i in range(9):
        a=i*2.4;d=V((math.cos(a),math.sin(a),0));L=.65+.2*(i%3);M.tube([((d.x*.05,d.y*.05,-.05),.05,.02),((d.x*L*.45,d.y*L*.45,.52+.12*(i%2)),.12,.02),((d.x*L,d.y*L,.42),.01,.01)],"b",["#3f9d4b","#66c062","#2f8242"][i%3],4)
def bush(M):
    for i,(x,y,z,r) in enumerate([(0,0,.4,.62),(.55,.2,.28,.42),(-.5,.15,.3,.45),(.1,-.5,.25,.4)]):rock(M,x,y,z,r,(1,1,.85),i,(["#4fae55","#3f9d4b","#66c062"][i%3],),7,5)
    for i in range(5):M.ball((math.cos(i*1.3)*.55,math.sin(i*1.3)*.5,.62),.09,"b",[PINK,"#ffd35c"][i%2],5,4)
def coral(M):
    for i in range(6):a=i*1.05;d=V((math.cos(a),math.sin(a),0));M.tube([((0,0,-.1),.13),((d.x*.25,d.y*.25,.4),.10),((d.x*.38,d.y*.38,.85+.1*(i%3)),.05)],"b",[CORAL,PINK,"#c98be0"][i%3],5)
def star(M):
    vs=[V((0,0,.14))];n=10
    for i in range(n):a=2*pi*i/n;r=.5 if i%2==0 else .2;vs.append(V((math.cos(a)*r,math.sin(a)*r,.03)))
    vs.append(V((0,0,-.05)));M.add(vs,[[0,1+i,1+(i+1)%n] for i in range(n)]+[[n+1,1+(i+1)%n,1+i] for i in range(n)],"#f2894b","b")
def bed(M):
    M.ball((0,0,0),1.35,"b",S3,12,6,(1,1,.62));rough(M,.16,1.4)
    for i in range(16):a=i*2.4;r=.2+.075*i;z=.78*math.sqrt(max(0,1-(r/1.45)**2));(scallop if i%3 else cone_shell)(M,math.cos(a)*r,math.sin(a)*r,z,.40-.008*i,a+pi/2,[PINK,CORAL,"#ffd28a","#c9a4e6"][i%4])
def coco(M):M.ball((0,0,0),.26,"b","#6b4226",8,6)
def wood(M):M.tube([((-1.2,0,.12),.16),((-.2,.1,.2),.2),((1.1,-.05,.14),.12)],"b",WOOD,6);M.tube([((.1,.05,.2),.08),((.5,.5,.5),.05)],"b",WD,5)
P={"castle":castle,"barracks":barracks,"wall":wall,"tower":tower,"storage":storage,"collector":collector,"shrine":shrine,"palm1":lambda:palm(0),"palm2":lambda:palm(1),"rock1":lambda:rocks(0),"rock2":lambda:rocks(1),"rock3":lambda:rocks(2),"fern":lambda:simple(fern),"bush":lambda:simple(bush),"coral":lambda:simple(coral),"star":lambda:simple(star),"bed":lambda:simple(bed),"coconut_shot":lambda:simple(coco),"driftwood":lambda:simple(wood),"scallop":lambda:simple(lambda M:scallop(M,0,0,.05,.36,0,PINK,.9)),"conch":lambda:simple(lambda M:cone_shell(M,0,0,0,.5,.6))}
def export(k,M):
    bpy.ops.wm.read_factory_settings(use_empty=True);me=bpy.data.meshes.new(k);me.from_pydata(M.v,[],M.f);me.validate();o=bpy.data.objects.new(k,me);bpy.context.collection.objects.link(o)
    for c in M.mats:
        m=bpy.data.materials.new("Team" if c==TEAM else "Glow" if c=="glow" else "C"+c);m.use_nodes=True;m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value=lin({TEAM:"#e8392c","glow":"#7ff0e0"}.get(c,c));me.materials.append(m)
    for i,p in enumerate(me.polygons):p.material_index=M.m[i]
    bpy.context.view_layer.objects.active=o;o.select_set(True)
    if not k.startswith("palm"):bpy.ops.object.mode_set(mode="EDIT");bpy.ops.mesh.select_all(action="SELECT");bpy.ops.mesh.normals_make_consistent(inside=False);bpy.ops.object.mode_set(mode="OBJECT")
    bpy.ops.object.shade_smooth_by_angle(angle=rad(12 if k.startswith("rock") or k in("shrine","bush") else 34))
    if k in("castle","barracks","wall","tower","storage","collector","shrine"):bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE,k+".blend"),compress=True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT,k+".glb"),export_format="GLB",export_yup=True,export_animations=False,export_texcoords=False);print("PIECE",k,sum(len(p.vertices)-2 for p in me.polygons),[round(x,1) for x in o.dimensions])
if __name__=="__main__":
    for k,f in P.items():export(k,f())
