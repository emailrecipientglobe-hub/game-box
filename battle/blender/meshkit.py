# Small helper for building low-poly parts, shared with Crab Wars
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
