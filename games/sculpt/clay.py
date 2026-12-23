# Sculpting tool for Game Box models. Shapes melt together like clay; every group (skin, shirt, shoe) is its own surface.
# Front is -Y, up is Z.
import ctypes as ct,numpy as np,math,os,io,json,struct,sys
import xatlas,fast_simplification as fs
from skimage.measure import marching_cubes
from PIL import Image,ImageFilter
HERE=os.path.dirname(os.path.abspath(__file__));L=ct.CDLL(HERE+"/core.bin")
OUT="/home/claude/game-box/games/models"
class P(ct.Structure):_fields_=[("t",ct.c_int),("op",ct.c_int),("g",ct.c_int),("bone",ct.c_int),("c",ct.c_float*3),("m",ct.c_float*9),("d",ct.c_float*8),("k",ct.c_float),("col",ct.c_float*3),("soft",ct.c_float),("em",ct.c_float)]
class G_(ct.Structure):_fields_=[("a",ct.c_int),("b",ct.c_int),("tex",ct.c_int)]+[(n,ct.c_float) for n in("amp","frq","cm","rough","metal","ao")]
fp=np.ctypeslib.ndpointer(np.float32,flags="C");ip=np.ctypeslib.ndpointer(np.int32,flags="C");F=ct.c_float;I=ct.c_int;Lg=ct.c_long;PP=ct.POINTER(P);GP=ct.POINTER(G_)
L.grid.argtypes=[PP,GP,fp,F,I,I,I,fp];L.dist_all.argtypes=[PP,GP,I,I,fp,Lg,fp];L.project.argtypes=[PP,GP,fp,Lg,fp,I,F];L.weights.argtypes=[PP,GP,fp,Lg,I,F,fp];L.shade.argtypes=[PP,GP,I,I,fp,fp,Lg,F,F,fp];L.raster.argtypes=[fp,fp,fp,ip,ip,I,I,fp,fp,fp,ip]
def lin(h):
    if not isinstance(h,str):return h
    c=[int(h[i:i+2],16)/255 for i in(1,3,5)];return[x/12.92 if x<=.04045 else((x+.055)/1.055)**2.4 for x in c]
def rot(r):
    a,b,c=[math.radians(x) for x in r];X=np.array([[1,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]]);Y=np.array([[math.cos(b),0,math.sin(b)],[0,1,0],[-math.sin(b),0,math.cos(b)]]);Z=np.array([[math.cos(c),-math.sin(c),0],[math.sin(c),math.cos(c),0],[0,0,1]]);return Z@Y@X
def zto(v):
    v=np.array(v,float);v/=np.linalg.norm(v)+1e-12;a=np.array([1,0,0]) if abs(v[0])<.9 else np.array([0,1,0]);x=np.cross(a,v);x/=np.linalg.norm(x);return np.stack([x,np.cross(v,x),v],1)
def S(t,c,d,R=np.eye(3),col="#ffffff",k=None,op=0,soft=.004,em=0,bone=None,ext=None):return dict(t=t,c=np.array(c,float),d=list(d),R=np.array(R),col=col,k=k,op=op,soft=soft,em=em,bone=bone,ext=ext)
def E(c,r,col="#ffffff",rt=(0,0,0),**q):r=r if hasattr(r,"__len__") else(r,)*3;return S(0,c,r,rot(rt),col,ext=max(r),**q)
def C(a,b,r0,r1,col="#ffffff",**q):a=np.array(a,float);b=np.array(b,float);return S(1,a,[*(b-a),r0,r1],np.eye(3),col,ext=np.linalg.norm(b-a)+max(r0,r1),**q)
def B(c,s,col="#ffffff",r=.02,rt=(0,0,0),**q):return S(2,c,[x/2 for x in s]+[min(r,min(s)/2*.98)],rot(rt),col,ext=np.linalg.norm(s)/2,**q)
def T(c,R,r,col="#ffffff",rt=(0,0,0),**q):return S(3,c,[R,r],rot(rt),col,ext=R+r,**q)
def Y(a,b,r0,r1,col="#ffffff",r=.01,**q):a=np.array(a,float);b=np.array(b,float);h=np.linalg.norm(b-a)/2;return S(4,(a+b)/2,[r0,r1,h,min(r,h*.9,max(.0005,min(r0,r1)*.9) if min(r0,r1)>.002 else .0005)],zto(b-a),col,ext=math.hypot(h,max(r0,r1)),**q)
def Z(c,n,**q):return S(5,c,[],zto(n),op=3,ext=0,**q) # keeps the side the arrow points away from
def W(a,b,c,r0,r1,col="#ffffff",**q):a,b,c=[np.array(x,float) for x in(a,b,c)];return S(6,a,[*(b-a),*(c-a),r0,r1],np.eye(3),col,ext=max(np.linalg.norm(b-a),np.linalg.norm(c-a))+max(r0,r1),**q) # bent tube
def paint(p,soft=.006,em=0,col=None):q=dict(p);q["op"]=2;q["soft"]=soft;q["em"]=em;q["col"]=col if col is not None else q["col"];return q
def dent(p,em,soft=.01):return paint(p,soft,em,(-1,-1,-1))
def cut(p,k=.01):q=dict(p);q["op"]=1;q["k"]=k;return q
def keep(p,k=.01):q=dict(p);q["op"]=3;q["k"]=k;return q
def grow(ps,o,col=None): # the same shapes a little fatter: for clothes over a body
    R=[]
    for p in ps:
        if p["op"]==2:continue
        q=dict(p);d=list(p["d"]);s=o if p["op"]!=1 else -o
        if p["t"] in(0,):d=[x+s for x in d]
        elif p["t"]==1:d[3]+=s;d[4]+=s
        elif p["t"]==2:d=[x+s for x in d[:3]]+[max(.004,d[3]+s)]
        elif p["t"]==3:d[1]+=s
        elif p["t"]==4:d=[d[0]+s,d[1]+s,d[2]+s,max(.004,d[3]+s)]
        elif p["t"]==6:d[6]+=s;d[7]+=s
        q["d"]=d;q["ext"]=(p["ext"] or 0)+abs(o)
        if col is not None:q["col"]=col
        R.append(q)
    return R
def mir(ps): # left to right copy; bones ending in L become R
    R=[];M=np.diag([-1.,1,1])
    for p in ps:
        q=dict(p);q["c"]=M@p["c"];d=list(p["d"])
        if p["t"]==1:d[0]=-d[0]
        elif p["t"]==6:d[0]=-d[0];d[3]=-d[3]
        q["d"]=d
        if p["t"] in(0,2,3,4,5):q["R"]=M@p["R"]@np.diag([-1.,1,1])
        b=p.get("bone")
        if b and b[-1] in"LR":q["bone"]=b[:-1]+{"L":"R","R":"L"}[b[-1]]
        R.append(q)
    return R
both=lambda ps:list(ps)+mir(ps)
TEX=dict(none=(0,0,1,0),fur=(1,.006,90,.16),cloth=(2,.006,150,.05),wood=(3,.004,20,.17),clay=(4,.004,40,.07),skin=(4,.0012,60,.03),stone=(4,.02,22,.16),knit=(5,.006,34,.10),scale=(6,.006,26,.12),metal=(7,.0012,40,.05),bump=(8,.005,40,.06))
class Model:
    def __init__(s,name,scale=1,tex=1024,rigid=False):s.name=name;s.scale=scale;s.tex=tex;s.rigid=rigid;s.bones=[];s.par=[];s.piv=[];s.groups=[]
    def bone(s,n,piv,parent=None):s.bones.append(n);s.piv.append(np.array(piv,float));s.par.append(s.bones.index(parent) if parent else -1);return s
    # mat: "paint" keeps its painted colours; any other name can be recoloured in the game
    def add(s,ps,mat="paint",tex="none",k=.05,rough=.75,metal=0,bone=None,tris=900,amp=1,frq=1,cm=1,res=84,ao=1,hide=True,only='',part=None):
        t=TEX[tex];s.groups.append(dict(ps=ps,mat=mat,tex=t[0],amp=t[1]*amp*s.scale,frq=t[2]*frq/s.scale,cm=t[3]*cm,rough=rough,metal=metal,bone=bone,tris=tris,k=k,res=res,ao=ao,hide=hide,only=only,part=part));return s
    def zoom(s,bone,f,about=None): # make one part bigger, around its joint
        o=np.array(about if about is not None else s.piv[s.bones.index(bone)],float)
        for g in s.groups:
            if g["bone"]!=bone:continue
            g["k"]*=f;g["ps"]=[{**p,"c":o+(p["c"]-o)*f,"d":[x*f for x in p["d"]],"ext":(p["ext"] or 0)*f,"k":None if p["k"] is None else p["k"]*f,"soft":p["soft"]*f} for p in g["ps"]]
        return s
    def eye(s,x,y,z,r,iris="#3a5fa8",bone="head",look=(0,0),dep=.62,ir=.66,rx=1,tris=420,white="#fdfcf8",**q):
        s.add(eye(x,y,z,r,iris,bone,look,dep,white,ir=ir,rx=rx),rough=.07,bone=bone,tris=tris,only="hi",**q);s.add([E((x,y,z),(r*rx,r*dep,r),white)],bone=bone,tris=40,only="lo",ao=0);s.add([E((x+look[0]*r,y-r*dep*.42,z+look[1]*r),(r*ir*.86*rx,r*dep*.72,r*ir*.95),"#1d1822")],bone=bone,tris=40,only="lo",ao=0);s.add([E((x+look[0]*r+r*.2*rx,y-r*dep*1.05,z+look[1]*r+r*.25),r*.17,"#ffffff")],bone=bone,tris=8,only="lo",ao=0)
    def pack(s):
        A=[];Gs=[]
        for gi,g in enumerate(s.groups):
            a=len(A)
            for p in g["ps"]:
                q=P();q.t=p["t"];q.op=p["op"];q.g=gi;b=p.get("bone") or g["bone"] or s.bones[0];q.bone=s.bones.index(b);q.c[:]=p["c"].astype(np.float32);q.m[:]=p["R"].T.astype(np.float32).ravel();d=(p["d"]+[0]*8)[:8];q.d[:]=[float(x) for x in d];q.k=g["k"] if p["k"] is None else p["k"];q.col[:]=lin(p["col"]);q.soft=max(1e-4,p["soft"]);q.em=p["em"];A.append(q)
            z=G_();z.a=a;z.b=len(A);z.tex=g["tex"];z.amp=g["amp"];z.frq=g["frq"];z.cm=g["cm"];z.rough=g["rough"];z.metal=g["metal"];z.ao=g["ao"];Gs.append(z)
        s.PA=(P*len(A))(*A);s.GA=(G_*len(Gs))(*Gs);s.n=len(Gs)
    def mesh(s,mul=1,lo=False):
        s.kept=getattr(s,'kept',None) or s.groups;s.groups=[g for g in s.kept if g['only'] in('','lo' if lo else 'hi')];s.pack();V=[];Nn=[];Fc=[];Gi=[];n0=0
        for gi,g in enumerate(s.groups):
            lo=np.full(3,1e9);hi=-lo
            for p in g["ps"]:
                if p["op"]!=0:continue
                e=p["ext"];lo=np.minimum(lo,p["c"]-e);hi=np.maximum(hi,p["c"]+e)
            # first a rough look to find the true size, then a fine one
            v=max(hi-lo)/36;gp=ct.byref(s.GA[gi])
            for ps in range(2):
                o=(lo-2*v).astype(np.float32);m=[int(x)+5 for x in (hi-lo)/v];buf=np.zeros(m[0]*m[1]*m[2],np.float32);L.grid(s.PA,gp,o,v,*m,buf);f=buf.reshape(m)
                if ps==0:
                    w=np.argwhere(f<v*1.8)
                    if not len(w):break
                    lo=o+(w.min(0)-1)*v;hi=o+(w.max(0)+1)*v;v=max(hi-lo)/g["res"]
            if f.min()>=0 or f.max()<=0:print("empty group",s.name,gi,g["mat"]);continue
            vs,fc,_,_=marching_cubes(f,0);vs=(vs*v+o).astype(np.float32);fc=fc[:,::-1].astype(np.int32)
            t=max(12,int(g["tris"]*mul)) if g["only"]!="lo" else g["tris"]
            if len(fc)>t:vs,fc=fs.simplify(vs,fc,target_count=t,agg=4)
            if len(fc)>t*1.35:vs,fc=fs.simplify(vs,fc,target_count=t,agg=8)
            vs=np.ascontiguousarray(vs,np.float32);nr=np.zeros_like(vs);L.project(s.PA,gp,vs,len(vs),nr,3,v*2)
            if g["hide"]: # nobody sees what is under the clothes
                d=np.zeros(len(vs),np.float32);L.dist_all(s.PA,s.GA,s.n,gi,vs,len(vs),d);fc=fc[~(d[fc]<-.02*s.scale).all(1)]
            if not len(fc):continue
            # facing out
            a,b,c=vs[fc[:,0]],vs[fc[:,1]],vs[fc[:,2]];fl=(np.cross(b-a,c-a)*(nr[fc].sum(1))).sum(1)<0;fc[fl]=fc[fl][:,::-1]
            u,iv=np.unique(fc,return_inverse=True);V.append(vs[u]);Nn.append(nr[u]);Fc.append(iv.reshape(-1,3)+n0);Gi.append(np.full(len(fc),gi));n0+=len(u)
        return np.concatenate(V),np.concatenate(Nn),np.concatenate(Fc).astype(np.int32),np.concatenate(Gi).astype(np.int32)
    def weights(s,V,Fc,Gi,soft):
        nb=len(s.bones);W_=np.zeros((len(V),nb),np.float32);vg=np.zeros(len(V),int);vg[Fc[:,0]]=Gi;vg[Fc[:,1]]=Gi;vg[Fc[:,2]]=Gi
        for gi in range(s.n):
            i=np.where(vg==gi)[0]
            if len(i):w=np.zeros((len(i),nb),np.float32);L.weights(s.PA,ct.byref(s.GA[gi]),np.ascontiguousarray(V[i]),len(i),nb,soft,w);W_[i]=w
        return W_,vg
    def shade(s,gi,p,n,eps):
        o=np.zeros((len(p),9),np.float32);L.shade(s.PA,s.GA,s.n,gi,np.ascontiguousarray(p,np.float32),np.ascontiguousarray(n,np.float32),len(p),s.scale,eps,o);return o
    def save(s,name=None,soft=.03):
        V,Nn,Fc,Gi=s.mesh();N=s.tex
        at=xatlas.Atlas();at.add_mesh(V,Fc.astype(np.uint32),Nn);po=xatlas.PackOptions();po.padding=max(3,N//200);po.resolution=N;po.bilinear=True;co=xatlas.ChartOptions();co.max_iterations=2;at.generate(co,po);vm,ix,uv=at[0];ix=ix.astype(np.int32)
        V=V[vm];Nn=Nn[vm];uv=np.ascontiguousarray(uv,np.float32);uv=uv*(np.array([at.width,at.height])/max(at.width,at.height)).astype(np.float32);Fc=ix
        op=np.zeros((N*N,3),np.float32);on=np.zeros_like(op);tb=np.zeros((N*N,6),np.float32);og=np.full(N*N,-1,np.int32);V=np.ascontiguousarray(V);Nn=np.ascontiguousarray(Nn);L.raster(uv,V,Nn,np.ascontiguousarray(Fc),Gi,len(Fc),N,op,on,tb,og)
        col=np.zeros((N*N,3),np.float32);orm=np.zeros((N*N,3),np.float32);nm=np.zeros((N*N,3),np.float32);nm[:]=(.5,.5,1);eps=s.scale*1.3/N
        for gi in range(s.n):
            i=np.where(og==gi)[0]
            if not len(i):continue
            p=np.ascontiguousarray(op[i]);q=np.zeros_like(p);L.project(s.PA,ct.byref(s.GA[gi]),p,len(p),q,2,.03*s.scale);n=on[i];n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
            o=s.shade(gi,p,q,max(eps,.0012*s.scale));col[i]=o[:,:3];orm[i]=o[:,3:6]
            t=tb[i,:3];b=-tb[i,3:];t=t-n*(t*n).sum(1,keepdims=True);b=b-n*(b*n).sum(1,keepdims=True);sc=1/np.maximum(np.linalg.norm(t,axis=1),np.linalg.norm(b,axis=1)).clip(1e-9);t*=sc[:,None];b*=sc[:,None];m=o[:,6:9]
            tt=(t*t).sum(1);bb=(b*b).sum(1);tbx=(t*b).sum(1);mt=(m*t).sum(1);mb=(m*b).sum(1);D=(tt*bb-tbx**2).clip(1e-6);x=(mt*bb-mb*tbx)/D;y=(mb*tt-mt*tbx)/D;z=(m*n).sum(1).clip(.15);l=np.sqrt(x*x+y*y+z*z)+1e-9;nm[i]=np.stack([x/l,y/l,z/l],1).clip(-1,1)*.5+.5
        ok=og>=0
        def fill(a): # spread colours past the edges so no seams show
            im=a.reshape(N,N,3).copy();k=ok.reshape(N,N).copy()
            for _ in range(6):
                acc=np.zeros_like(im);cn=np.zeros((N,N,1),np.float32)
                for dy,dx in((0,1),(0,-1),(1,0),(-1,0),(1,1),(-1,-1),(1,-1),(-1,1)):r=np.roll(im,(dy,dx),(0,1));q=np.roll(k,(dy,dx),(0,1))[...,None];acc+=r*q;cn+=q
                w=(~k)&(cn[...,0]>0);im[w]=(acc/np.maximum(cn,1))[w];k|=w
            return im
        col=fill(np.where(col<=.0031308,col*12.92,1.055*np.maximum(col,1e-9)**(1/2.4)-.055));mean=col[ok.reshape(N,N)].mean(0);W_,_=s.weights(V,Fc,Gi,soft*s.scale)
        glb(os.path.join(OUT,(name or s.name)+".glb"),s,V,Nn,uv,Fc,Gi,W_,[col,fill(nm),fill(orm)]);return len(Fc)
    def lo(s,tris=650,name=None):
        tot=sum(g["tris"] for g in (getattr(s,"kept",None) or s.groups) if g["only"]!="hi");V,Nn,Fc,Gi=s.mesh(tris/tot,True);W_,vg=s.weights(V,Fc,Gi,.02*s.scale);C_=np.zeros((len(V),3),np.float32)
        for gi in range(s.n):
            i=np.where(vg==gi)[0]
            if len(i):o=s.shade(gi,V[i],Nn[i],.004*s.scale);C_[i]=o[:,:3]*(.45+.55*o[:,3:4])
        glb(os.path.join(OUT,(name or s.name+"_lo")+".glb"),s,V,Nn,None,Fc,Gi,W_,None,C_,rigid=True);return len(Fc)
def webp(a,q):b=io.BytesIO();Image.fromarray((a.clip(0,1)*255+.5).astype(np.uint8)).save(b,"WEBP",quality=q,method=5);return b.getvalue()
def glb(path,s,V,Nn,uv,Fc,Gi,W_,imgs,cols=None,rigid=None):
    extra=getattr(s,'extra',[])
    rigid=s.rigid if rigid is None else rigid;cv=lambda a:np.stack([a[:,0],a[:,2],-a[:,1]],1).astype(np.float32);V=cv(V);Nn=cv(Nn);pv=[np.array([p[0],p[2],-p[1]],np.float32) for p in s.piv];bl=bytearray();bv=[];ac=[]
    def put(a,tp,ct_,tg=None,mm=False):
        while len(bl)%4:bl.append(0)
        v=dict(buffer=0,byteOffset=len(bl),byteLength=a.nbytes)
        if tg:v["target"]=tg
        bl.extend(a.tobytes());bv.append(v);q=dict(bufferView=len(bv)-1,componentType=ct_,count=len(a) if tp!="SCALAR" else a.size,type=tp)
        if ct_ in(5121,5123) and tp!="SCALAR" and tg!="j":q["normalized"]=True
        if mm:q["min"]=[float(x) for x in a.min(0)];q["max"]=[float(x) for x in a.max(0)]
        ac.append(q);return len(ac)-1
    j=dict(asset=dict(version="2.0",generator="Game Box clay"),scene=0,buffers=[],materials=[]);tx={}
    if imgs:
        j["images"]=[];j["textures"]=[];j["samplers"]=[dict(magFilter=9729,minFilter=9987)]
        for im,q in zip(imgs,(84,66,55)):
            d=webp(im,q)
            while len(bl)%4:bl.append(0)
            bv.append(dict(buffer=0,byteOffset=len(bl),byteLength=len(d)));bl.extend(d);j["images"].append(dict(bufferView=len(bv)-1,mimeType="image/webp"));k=len(j["images"])-1;j["textures"].append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=k))))
        j["extensionsUsed"]=["EXT_texture_webp"]
    mats=[]
    def mt(n):
        if n not in mats:
            mats.append(n);m=dict(name=n,pbrMetallicRoughness=dict(baseColorFactor=[1,1,1,1],roughnessFactor=1,metallicFactor=1 if imgs else 0))
            if imgs:m["pbrMetallicRoughness"].update(baseColorTexture=dict(index=0),metallicRoughnessTexture=dict(index=2));m["normalTexture"]=dict(index=1);m["occlusionTexture"]=dict(index=2)
            j["materials"].append(m)
        return mats.index(n)
    names=np.array([mt(g["mat"]) for g in s.groups]);fm=names[Gi];dom=W_.argmax(1);kids=lambda i:[k for k,p in enumerate(s.par) if p==i]
    def prim(sel,off):
        pr=[]
        for m in np.unique(fm[sel]):
            f=Fc[sel][fm[sel]==m];u,iv=np.unique(f,return_inverse=True);iv=iv.reshape(-1);a=dict(POSITION=put(V[u]-off,"VEC3",5126,34962,True),NORMAL=put((np.concatenate([Nn[u],np.zeros((len(u),1),np.float32)],1)*127).round().astype(np.int8),"VEC4" ,5120,34962))
            ac[a["NORMAL"]].update(type="VEC3",normalized=True);bv[ac[a["NORMAL"]]["bufferView"]]["byteStride"]=4
            if uv is not None:a["TEXCOORD_0"]=put((uv[u].clip(0,1)*65535).round().astype(np.uint16),"VEC2",5123,34962)
            if s.groups[0]["part"]:
                nm_=[];[nm_.append(g["part"]) for g in s.groups if g["part"] not in nm_];s.partnames=nm_;vg=np.zeros(len(V),int);vg[Fc[:,0]]=Gi;vg[Fc[:,1]]=Gi;vg[Fc[:,2]]=Gi;pi=np.array([nm_.index(g["part"]) for g in s.groups]);a["TEXCOORD_1"]=put(np.stack([pi[vg[u]]+.5,np.zeros(len(u))],1).astype(np.float32),"VEC2",5126,34962)
            if cols is not None:c=np.concatenate([(cols[u].clip(0,1)*255).round(),np.full((len(u),1),255)],1).astype(np.uint8);a["COLOR_0"]=put(c,"VEC4",5121,34962)
            if not rigid:
                w=W_[u];o=np.argsort(-w,1)[:,:4];q=np.take_along_axis(w,o,1)
                if o.shape[1]<4:pad=4-o.shape[1];o=np.pad(o,((0,0),(0,pad)));q=np.pad(q,((0,0),(0,pad)))
                q/=q.sum(1,keepdims=True);q=(q*255).round();q[:,0]+=255-q.sum(1);a["JOINTS_0"]=put(o.astype(np.uint8),"VEC4",5121,"j");bv[-1]["target"]=34962;a["WEIGHTS_0"]=put(q.astype(np.uint8),"VEC4",5121,34962)
            pr.append(dict(attributes=a,indices=put(iv.astype(np.uint16),"SCALAR",5123,34963),material=int(m)))
        return pr
    nodes=[dict(name=n) for n in s.bones]
    for i,n in enumerate(nodes):
        t=pv[i]-(pv[s.par[i]] if s.par[i]>=0 else 0);n["translation"]=[float(x) for x in t]
        if kids(i):n["children"]=kids(i)
    roots=[i for i,p in enumerate(s.par) if p<0];j["meshes"]=[]
    if rigid:
        fd=np.array([np.bincount(dom[f],minlength=len(nodes)).argmax() for f in Fc])
        for i in range(len(nodes)):
            sel=np.where(fd==i)[0]
            if len(sel):j["meshes"].append(dict(name=s.bones[i],primitives=prim(sel,pv[i])));nodes[i]["mesh"]=len(j["meshes"])-1
        j["scenes"]=[dict(nodes=roots)]
    else:
        ib=np.stack([np.array([1,0,0,0,0,1,0,0,0,0,1,0,*(-p),1],np.float32) for p in pv]);j["meshes"].append(dict(name="skin",primitives=prim(np.arange(len(Fc)),0)));j["skins"]=[dict(joints=list(range(len(nodes))),inverseBindMatrices=put(ib,"MAT4",5126))];nodes.append(dict(name="skinmesh",mesh=0,skin=0));j["scenes"]=[dict(nodes=roots+[len(nodes)-1])]
    for x in extra:
        off=pv[0];pp=cv(x["V"]);nn=cv(x["N"]);a=dict(POSITION=put(pp-off,"VEC3",5126,34962,True),NORMAL=put(nn,"VEC3",5126,34962),COLOR_0=put(np.concatenate([(x["C"].clip(0,1)*255).round(),np.full((len(pp),1),255)],1).astype(np.uint8),"VEC4",5121,34962))
        md=dict(name=x["mat"],doubleSided=bool(x.get("img") is not None),pbrMetallicRoughness=dict(baseColorFactor=[*lin(x["col"]),1],roughnessFactor=.8,metallicFactor=0))
        if x.get("img") is not None:
            a["TEXCOORD_0"]=put(x["uv"].astype(np.float32),"VEC2",5126,34962);b=io.BytesIO();Image.fromarray(x["img"]).save(b,"WEBP",quality=86,method=5);d=b.getvalue()
            while len(bl)%4:bl.append(0)
            bv.append(dict(buffer=0,byteOffset=len(bl),byteLength=len(d)));bl.extend(d);j.setdefault("images",[]).append(dict(bufferView=len(bv)-1,mimeType="image/webp"));j.setdefault("samplers",[dict(magFilter=9729,minFilter=9987)]);j.setdefault("textures",[]).append(dict(sampler=0,extensions=dict(EXT_texture_webp=dict(source=len(j["images"])-1))));j["extensionsUsed"]=["EXT_texture_webp"];md["pbrMetallicRoughness"]["baseColorTexture"]=dict(index=len(j["textures"])-1);md.update(alphaMode="MASK",alphaCutoff=.45)
        j["materials"].append(md);j["meshes"].append(dict(name=x["mat"],primitives=[dict(attributes=a,indices=put(x["F"].reshape(-1).astype(np.uint32 if len(pp)>65535 else np.uint16),"SCALAR",5125 if len(pp)>65535 else 5123,34963),material=len(j["materials"])-1)]));nodes.append(dict(name=x["mat"],mesh=len(j["meshes"])-1,translation=[float(q) for q in off]));j["scenes"][0]["nodes"].append(len(nodes)-1)
    j["nodes"]=nodes;j["bufferViews"]=bv;j["accessors"]=ac
    while len(bl)%4:bl.append(0)
    j["buffers"]=[dict(byteLength=len(bl))];js=json.dumps(j,separators=(",",":")).encode();js+=b" "*(-len(js)%4);open(path,"wb").write(struct.pack("<4sII",b"glTF",2,28+len(js)+len(bl))+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(bl),b"BIN\0")+bytes(bl))
R={}
def model(f):R[f.__name__]=f;return f
def eye(x,y,z,r,iris="#3a5fa8",bone="head",look=(0,0),dep=.62,white="#fdfcf8",dark="#15131c",ir=.66,rx=1): # a big glossy eye, painted: iris, pupil, two shines
    i=lin(iris);li=tuple(min(1,c*1.9+.05) for c in i);X=x+look[0]*r;Zz=z+look[1]*r;yy=y-r*dep;q=[E((x,y,z),(r*rx,r*dep,r),white,bone=bone)]
    q+=[paint(E((X,yy,Zz),(r*ir*rx,r*.9,r*ir)),.10*r,col=tuple(c*.35 for c in i)),paint(E((X,yy,Zz),(r*ir*.88*rx,r*.9,r*ir*.88)),.12*r,col=i),paint(E((X,yy,Zz-r*.28),(r*ir*.62*rx,r*.9,r*ir*.42)),.35*r,col=li),paint(E((X,yy,Zz),(r*ir*.52*rx,r*.9,r*ir*.55)),.08*r,col=dark),paint(E((X+r*.2*rx,yy,Zz+r*.27),(r*.17*rx,r*.9,r*.19)),.05*r,col="#ffffff"),paint(E((X-r*.2*rx,yy,Zz-r*.25),(r*.085*rx,r*.9,r*.085)),.05*r,col="#ffffff")]
    return q
def run(names):
    import time
    for n in names or R:
        t=time.time();m=R[n]();ms=m if isinstance(m,(list,tuple)) else [m];a=[]
        for q in ms:
            a.append(q.save())
            if getattr(q,"lotris",0):a.append(q.lo(q.lotris))
        print(n,a,getattr(ms[0],"partnames",""),"%.1fs"%(time.time()-t),os.path.getsize(f"{OUT}/{ms[0].name}.glb")//1024,"KB",flush=True)
