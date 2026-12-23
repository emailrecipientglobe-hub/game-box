# repeating surfaces: red+green = bumps, blue = light and dark. The games give them their colour.
import numpy as np,cv2,math,cairocffi as cr
N=512;OUT="/home/claude/game-box/games/tex/";rs=np.random.RandomState(5)
def fn(b,lo=0,hi=1e9,sx=1,sy=1): # noise that repeats
    f=np.fft.fftfreq(N)*N;fx,fy=np.meshgrid(f*sx,f*sy);r=np.sqrt(fx*fx+fy*fy)+1e-6;s=np.where((r>=lo)&(r<=hi),r**(-b/2),0);s[0,0]=0;x=np.fft.ifft2(s*np.exp(2j*np.pi*rs.rand(N,N))).real;x-=x.mean();return x/x.std()
def nz(x):return (x-x.min())/(x.max()-x.min())
def blur(x,s):p=int(s*4)+2;return cv2.GaussianBlur(np.pad(x,p,mode="wrap").astype(np.float32),(0,0),s)[p:-p,p:-p]
def save(n,h,alb,st):
    gx=(np.roll(h,-1,1)-np.roll(h,1,1))*st;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*st;l=np.sqrt(gx*gx+gy*gy+1);a=alb/alb.mean()*.5;im=np.stack([-gx/l*.5+.5,gy/l*.5+.5,a.clip(0,1)],2);im=(im*255+.5).clip(0,255).astype(np.uint8)
    from PIL import Image;Image.fromarray(im).save(OUT+n+".webp",quality=84,method=6);cv2.imwrite(f"/tmp/sf_{n}.png",im[...,::-1])
def strokes(n,ln,w,ang,spread,curve=0,lo=.25,hi=1):
    sf=cr.ImageSurface(cr.FORMAT_ARGB32,N,N);c=cr.Context(sf);c.set_source_rgb(.18,.18,.18);c.paint();c.set_line_cap(cr.LINE_CAP_ROUND)
    for i in range(n):
        t=i/n;x,y=rs.rand(2)*N;a=ang+rs.randn()*spread;L=ln*(.6+.8*rs.rand());v=lo+(hi-lo)*(t**.8)*(.6+.4*rs.rand());dx,dy=math.cos(a)*L,math.sin(a)*L;k=rs.randn()*curve*L
        for ox in(-N,0,N):
            for oy in(-N,0,N):
                if not(-L<x+ox<N+L and -L<y+oy<N+L):continue
                g=cr.LinearGradient(x+ox,y+oy,x+ox+dx,y+oy+dy);g.add_color_stop_rgb(0,v*.45,v*.45,v*.45);g.add_color_stop_rgb(1,v,v,v);c.set_source(g);c.set_line_width(w*(.7+.6*rs.rand()));c.move_to(x+ox,y+oy);c.curve_to(x+ox+dx*.4+dy/L*k,y+oy+dy*.4-dx/L*k,x+ox+dx*.7+dy/L*k,y+oy+dy*.7-dx/L*k,x+ox+dx,y+oy+dy);c.stroke()
    return np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(N,N,4)[...,0]/255.
def vor(n,jit=.9): # cells that repeat
    g=int(n);P=np.array([[(i+.5+jit*(rs.rand()-.5))/g*N,(j+.5+jit*(rs.rand()-.5))/g*N,k] for k,(i,j) in enumerate((i,j) for i in range(g) for j in range(g))]);Q=np.concatenate([P+[a*N,b*N,0] for a in(-1,0,1) for b in(-1,0,1)]);yy,xx=np.mgrid[0:N,0:N];d1=np.full((N,N),1e9);d2=d1.copy();I=np.zeros((N,N),int)
    for x,y,k in Q:
        if x<-N/g*2 or y<-N/g*2 or x>N+N/g*2 or y>N+N/g*2:continue
        d=np.hypot(xx-x,yy-y);m=d<d1;d2=np.where(m,d1,np.minimum(d2,d));I=np.where(m,int(k),I);d1=np.where(m,d,d1)
    return d1,d2,I
lg=nz(fn(2.6,1,8))
g=strokes(5200,34,3.4,-math.pi/2,.75,.25);save("grass",blur(g,.7),(.35+.75*g)*(.86+.28*lg),3.2)
f=nz(fn(1.6,3,200));p=(nz(fn(0.2,18,40))>.72).astype(float);p=blur(p,2);save("dirt",f*.6+p*.5,(.62+.42*f+.16*p)*(.9+.2*lg),7)
yy,xx=np.mgrid[0:N,0:N]/N;w=fn(3,1,5)*.35;s=np.sin((yy*11+w)*2*np.pi)*.5+.5;f=rs.rand(N,N);save("sand",s*.55+blur(f,.6)*.16,(.86+.12*s+.12*(f-.5))*(.95+.1*lg),7)
r=1-np.abs(fn(2.2,2,90))/2.2;r=r.clip(0,1);r2=nz(fn(1.7,4,200));d1,d2,I=vor(5,1);cr_=blur(((d2-d1)<3.5).astype(float),1.3);fac=rs.rand(25)[I];h=blur(fac,3)*.8+r*.35+r2*.5-cr_*.5;save("rock",h,.62+.22*fac*.6+.35*r2+.1*r-.3*cr_,6)
h=blur(nz(fn(2.4,2,40)),1.5);save("snow",h,.93+.09*h+.05*(rs.rand(N,N)>.985),6)
h=np.zeros((N,N));a=np.zeros((N,N));gr=nz(fn(1.5,2,200,sx=9,sy=1));gr2=np.sin((fn(3,1,20,6,1)*1.3+yy*9)*6)*.5+.5
for k in range(4): # four boards, each cut somewhere
    y0,y1=k*N//4,(k+1)*N//4;c1=rs.randint(N);c2=(c1+N//2+rs.randint(-60,60))%N;G=np.roll(gr*.6+gr2*.4,(rs.randint(N),rs.randint(N)),(0,1))[y0:y1];xs=np.arange(N);t=((xs-c1)%N)<((c2-c1)%N);tone=np.where(t,.9+.22*rs.rand(),.9+.22*rs.rand());dy=np.minimum(np.arange(y1-y0),y1-y0-1-np.arange(y1-y0));dx=np.minimum(np.abs((xs-c1+N//2)%N-N//2),np.abs((xs-c2+N//2)%N-N//2));e=np.minimum((dy/6.).clip(0,1)[:,None],(dx/5.).clip(0,1)[None]);e=np.sin(e*np.pi/2);h[y0:y1]=e*1.2+G*.28;a[y0:y1]=(tone[None]*(.72+.4*G))*(.35+.65*e)
save("wood",h,a,3.2);save("grain",gr*.6+gr2*.3,.8+.3*(gr*.6+gr2*.4),3)
def tiles(n,gap,bev,var,pol):
    s=N//n;yy,xx=np.mgrid[0:N,0:N];d=np.minimum(np.minimum(xx%s,s-1-xx%s),np.minimum(yy%s,s-1-yy%s));e=((d-gap)/bev).clip(0,1);e=np.sin(e*np.pi/2);t=rs.rand(n,n)[yy//s,xx//s];q=nz(fn(2.4,2,60));return e+q*pol,(.88+var*t+.08*q)*(.5+.5*(d>gap)*(.75+.25*e))
save("tile",*tiles(4,2,5,.16,.05),3.4)
h=np.zeros((N,N));a=np.zeros((N,N));q=nz(fn(1.6,3,160));R_=8;bh=N//R_;bw=N//4;yy,xx=np.mgrid[0:N,0:N];row=yy//bh;x2=(xx+(row%2)*bw//2)%N;d=np.minimum(np.minimum(x2%bw,bw-1-x2%bw),np.minimum(yy%bh,bh-1-yy%bh));e=np.sin(((d-3)/7.).clip(0,1)*np.pi/2);t=rs.rand(R_,4)[row,x2//bw];save("brick",e*1.3+q*.5,(.74+.36*t+.22*q)*(.62+.38*e)+(1-e)*.12,3.4)
d1,d2,I=vor(6,.8);e=((d2-d1-5)/22).clip(0,1);e=np.sin(e*np.pi/2);t=rs.rand(36)[I];save("cobble",e*1.6+q*.35,(.72+.34*t+.2*q)*(.45+.55*e),4)
q=nz(fn(2.2,3,60));q2=nz(fn(1.2,30,250));save("plaster",q*.5+q2*.22,.93+.09*q+.05*q2,3)
s=np.sin(xx*2*np.pi/8)*np.sin(yy*2*np.pi/8);s2=np.where((xx//8+yy//8)%2,np.abs(np.sin(xx*np.pi/8)),np.abs(np.sin(yy*np.pi/8)));save("cloth",s2*.8+q*.8,.84+.2*s2+.1*q,2.4)
q=nz(fn(2.0,2,120));save("felt",blur(rs.rand(N,N),.8)*.7+q*.3,.86+.12*q+.22*(blur(rs.rand(N,N),.7)-.5),5)
# roof shingles
s=64;row=yy//s;x2=(xx+(row%2)*32)%N;cxs=(x2%64)-32;y=(yy%s);edge=50+np.sqrt((32**2-cxs**2).clip(0))*.4;inn=y<edge;hh=np.where(inn,.5+y/64.,.0+y/64.*.2);t=rs.rand(8,8)[row,x2//64];save("roof",blur(hh,1.1)*3+q*.2,(.7+.35*t+.15*q)*np.where(inn,.72+.5*y/64.,.45)*(1-.35*(np.abs(cxs)>30)),1.6)

# leaves for the block world, and the rings inside a log
import cairocffi as cr
sf=cr.ImageSurface(cr.FORMAT_ARGB32,N,N);c=cr.Context(sf);c.set_source_rgb(.22,.22,.22);c.paint()
for i in range(620):
    x,y=rs.rand(2)*N;a=rs.rand()*6.28;L_=44*(.7+.5*rs.rand());v=.4+.6*(i/620)*(.75+.25*rs.rand())
    for ox in(-N,0,N):
        for oy in(-N,0,N):
            if not(-L_<x+ox<N+L_ and -L_<y+oy<N+L_):continue
            c.save();c.translate(x+ox,y+oy);c.rotate(a);g_=cr.LinearGradient(0,-L_*.3,0,L_*.3);g_.add_color_stop_rgb(0,*(min(1,v*1.1),)*3);g_.add_color_stop_rgb(.5,v*.95,v*.95,v*.95);g_.add_color_stop_rgb(.53,v*.72,v*.72,v*.72);g_.add_color_stop_rgb(1,v*.82,v*.82,v*.82);c.set_source(g_);c.move_to(0,0);c.curve_to(L_*.3,-L_*.38,L_*.75,-L_*.28,L_,0);c.curve_to(L_*.75,L_*.28,L_*.3,L_*.38,0,0);c.fill();c.restore()
g=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(N,N,4)[...,0]/255.;save("leaves",blur(g,.8),.3+.8*g,4)
yy,xx=np.mgrid[0:N,0:N]/N*2;q=fn(2.6,1,14)*.012;d=np.hypot((xx%1)-.5,(yy%1)-.5)+q;s=np.sin(d*2*np.pi*13)*.5+.5;ed=np.clip((np.maximum(np.abs((xx%1)-.5),np.abs((yy%1)-.5))-.42)/.03,0,1);save("rings",s*.5*(1-ed)+ed,(.86+.2*s)*(1-ed)+ed*.5,3)
