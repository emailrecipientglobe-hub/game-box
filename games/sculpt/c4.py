from clay import *
import cairocffi as cr
cs,sn,PI=math.cos,math.sin,math.pi
def leafpic(kind,N=256,seed=3):
    r=np.random.RandomState(seed);sf=cr.ImageSurface(cr.FORMAT_ARGB32,N,N);c=cr.Context(sf);c.scale(N,N)
    def leaf(x,y,a,L,w,v,tip=.55):
        c.save();c.translate(x,y);c.rotate(a);g=cr.LinearGradient(0,-w/2,0,w/2);g.add_color_stop_rgb(0,*(min(1,v*1.18),)*3);g.add_color_stop_rgb(.5,v,v,v);g.add_color_stop_rgb(.52,v*.86,v*.86,v*.86);g.add_color_stop_rgb(1,v*.78,v*.78,v*.78);c.set_source(g);c.move_to(0,0);c.curve_to(L*.25,-w*.75,L*tip+.25*L,-w*.6,L,0);c.curve_to(L*tip+.25*L,w*.6,L*.25,w*.75,0,0);c.fill();c.set_source_rgba(1,1,1,.25);c.set_line_width(.004);c.move_to(L*.06,0);c.line_to(L*.9,0);c.stroke();c.restore()
    if kind in("oak","blossom"):
        n=46 if kind=="oak" else 40
        for i in range(n):
            q=1-i/n;R=.46*math.sqrt(q)*(.75+.25*r.rand());a=r.rand()*2*PI;L=(.2 if kind=="oak" else .15)*(.8+.4*r.rand());R=min(R,.485-L*.55);x,y=.5+cs(a)*R*.95,.5+sn(a)*R*.95;v=.55+.4*(1-q)+.08*r.rand()
            if kind=="oak":leaf(x-cs(a)*L*.4,y-sn(a)*L*.4,a+r.randn()*.6,L,L*.52,v)
            else:
                for k in range(5):b=k*1.2566+a;leaf(x,y,b,L*.55,L*.42,min(1,v+.12),.7)
                c.set_source_rgb(.95,.8,.45);c.arc(x,y,L*.1,0,7);c.fill()
    elif kind=="frond": # one palm leaf along x
        for i in range(34):
            t=i/33;x=.04+t*.9;L=.44*math.sin(min(1,t*1.35+.22)*PI*.62)**.7*(1-.75*t**3);v=.62+.3*r.rand()
            for s in(-1,1):leaf(x,.5,s*(1.15-.55*t),L,.05,v*(1 if s<0 else .86),.4)
        c.set_source_rgb(.75,.72,.5);c.set_line_width(.022);c.move_to(0,.5);c.line_to(.97,.5);c.stroke()
    elif kind=="pine": # a branch along x full of needles
        for br in range(9):
            t=br/8;x0=.03+t*.62;s=1 if br%2 else -1;Lb=.36*(1-t*.55);a=s*(.95-.25*t);ex,ey=x0+cs(a)*Lb,.5+sn(a)*Lb
            for k in range(30):
                u=k/29;x,y=x0+(ex-x0)*u,.5+(ey-.5)*u
                for z in(-1,1):leaf(x,y,a+z*.75+r.randn()*.12,.085*(1.1-u*.4),.016,.5+.42*r.rand())
        for k in range(70):
            x=.02+k/69*.88
            for z in(-1,1):leaf(x,.5,z*.8+r.randn()*.12,.1*(1.1-x*.5),.018,.55+.42*r.rand())
    im=np.frombuffer(bytes(sf.get_data()),np.uint8).reshape(N,N,4).astype(np.float32);al=im[...,3:]/255;rgb=np.where(al>0,im[...,2::-1]/np.maximum(al,1e-3),0);k=al[...,0]>.3
    for _ in range(12): # colour under the clear part, so edges stay clean
        acc=np.zeros_like(rgb);n=np.zeros((N,N,1),np.float32)
        for d in((0,1),(0,-1),(1,0),(-1,0)):q=np.roll(k,d,(0,1))[...,None];acc+=np.roll(rgb,d,(0,1))*q;n+=q
        w=(~k)&(n[...,0]>0);rgb[w]=(acc/np.maximum(n,1))[w];k|=w
    rgb[~k]=170;return np.concatenate([rgb.clip(0,255),al*255],2).astype(np.uint8)
def quads(L_,mat,col,img): # L_: centre, right, up, normal(s), colour
    V=[];N=[];U=[];C_=[];F_=[]
    for c,rt,up,nf,cf in L_:
        n=len(V)
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)):p=c+rt*a+up*b;V.append(p);N.append(nf(p));U.append((a*.5+.5,.5-b*.5));C_.append(cf(p))
        F_+=[(n,n+1,n+2),(n,n+2,n+3)]
    N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9;return dict(V=np.array(V,np.float32),N=N.astype(np.float32),uv=np.array(U),C=np.array(C_),F=np.array(F_),mat=mat,col=col,img=img)
def fluff(m,blobs,col,n=230,size=.5,kind="oak",seed=1,inner="#4c8a34",mat="leaf"):
    r=np.random.RandomState(seed);B=[(np.array(c,float),np.array(q,float) if hasattr(q,"__len__") else np.full(3,q,float)) for c,q in blobs];zl=min((c-q)[2] for c,q in B);zh=max((c+q)[2] for c,q in B);A=np.array([q[0]*q[2] for c,q in B]);L_=[];tr=0
    while len(L_)<n and tr<n*20:
        tr+=1;c,q=B[r.choice(len(B),p=A/A.sum())];d=r.randn(3);d/=np.linalg.norm(d)
        if d[2]<-.75:continue
        p=c+d*q*(.86+.16*r.rand())
        if any((((p-c2)/q2)**2).sum()<.72 for c2,q2 in B if c2 is not c):continue
        f=d+r.randn(3)*.45;f/=np.linalg.norm(f);u=np.array([0,0,1.])+r.randn(3)*.7;rt=np.cross(u,f);rt/=np.linalg.norm(rt);up=np.cross(f,rt);s=size*(.75+.5*r.rand())/2;hue=r.randn(3)*.05+r.randn()*.05
        L_.append((p,rt*s,up*s,lambda x,c=c,q=q:(x-c)/q/np.linalg.norm((x-c)/q)*1.0+np.array([0,0,.25]),lambda x,hue=hue,c=c,q=q:np.clip((.62+.38*np.clip((x[2]-zl)/(zh-zl),0,1)**.8)*(.78+.22*np.clip((x[2]-c[2])/q[2]*.5+.5,0,1))+hue,0,1)))
    m.extra=getattr(m,"extra",[])+[quads(L_,mat,col,leafpic(kind))]
    m.add([E(c,q*.8,inner,k=.3) for c,q in B],"leafcore","none",.2,1,tris=160,hide=False,ao=0)
def tree(n,tr,scale=5,tex=256):m=Model(n,scale,tex,rigid=True);m.bone("t",(0,0,0));return m
def roots(r,h,col,n=5,o=0):return [W((cs(a+o)*r*.3,sn(a+o)*r*.3,h),(cs(a+o)*r*.75,sn(a+o)*r*.75,h*.25),(cs(a+o)*r*1.9,sn(a+o)*r*1.9,-.03),r*.42,r*.16,col) for a in[i*2*PI/n for i in range(n)]]
def bark(m,ps,tris=420):m.add(ps+[Z((0,0,-.05),(0,0,-1),k=.01)],"bark","wood",.14,.95,tris=tris,amp=9,cm=2.2,frq=2.2,res=110)
BK="#8a5f3d"
@model
def s_oak():
    m=tree("s_oak",0);bark(m,[C((0,0,0),(.05,.03,1.5),.24,.16,BK),W((.04,.02,1.3),(.1,.05,2.1),(.0,.0,3.0),.16,.08,BK),W((.03,.0,1.5),(-.35,.1,2.0),(-.75,.1,2.6),.1,.05,BK),W((.05,.0,1.7),(.4,-.1,2.1),(.75,-.15,2.7),.09,.05,BK)]+roots(.26,.4,BK));fluff(m,[((0,0,3.9),(1.05,1.0,.95)),((-.72,.15,3.1),(.8,.78,.62)),((.75,-.2,3.2),(.8,.78,.66)),((.1,.75,3.1),(.75,.7,.6)),((-.05,-.78,3.05),(.78,.72,.6))],"#6fb544",260,.8);return m
@model
def s_tree():
    m=tree("s_tree",0);bark(m,[C((0,0,0),(-.04,.0,1.7),.2,.13,"#9a7350"),C((-.04,0,1.6),(.0,.0,3.2),.13,.07,"#9a7350"),W((-.03,.0,1.6),(.3,.1,2.0),(.5,.1,2.6),.08,.04,"#9a7350")]+roots(.22,.35,"#9a7350"),360);fluff(m,[((0,0,2.75),(.98,.95,.75)),((.05,.0,3.65),(.82,.8,.75)),((0,.0,4.4),(.55,.55,.55))],"#85c74f",210,.72,seed=4);return m
@model
def s_autumn():
    m=tree("s_autumn",0);bark(m,[C((0,0,0),(.06,.0,1.7),.2,.13,"#7a4f36"),C((.06,0,1.6),(.0,.0,3.4),.13,.06,"#7a4f36"),W((.05,.0,1.7),(-.3,.1,2.2),(-.6,.1,2.7),.08,.04,"#7a4f36")]+roots(.22,.35,"#7a4f36"),360);fluff(m,[((0,0,4.0),(.85,.8,.85)),((-.5,.1,3.0),(.68,.68,.6)),((.5,-.1,3.1),(.7,.66,.62))],"#f0872f",220,.72,seed=6,inner="#c4641f");return m
@model
def s_blossom():
    m=tree("s_blossom",0);bark(m,[W((0,0,0),(.2,.0,1.0),(-.05,.0,1.9),.2,.12,"#6b4638"),W((-.03,.0,1.7),(-.5,.1,2.1),(-.95,.15,2.7),.1,.04,"#6b4638"),W((-.03,.0,1.8),(.3,-.1,2.3),(.8,-.1,2.8),.1,.04,"#6b4638"),C((-.05,0,1.8),(0,0,3.2),.1,.05,"#6b4638")]+roots(.22,.35,"#6b4638"),420);fluff(m,[((0,0,3.7),(.95,.9,.75)),((-.9,.15,3.0),(.75,.72,.52)),((.85,-.12,3.1),(.8,.75,.55)),((.1,.7,3.05),(.65,.6,.5))],"#ffb3cd",240,.68,"blossom",7,"#dd86a4");return m
@model
def s_bush():
    m=tree("s_bush",0,1.6);m.add([C((0,0,0),(0,0,.3),.08,.05,BK)],"bark",tris=30);fluff(m,[((0,0,.62),(.72,.66,.62)),((-.55,.1,.42),(.5,.46,.42)),((.55,-.05,.45),(.52,.48,.44)),((.05,-.45,.4),(.5,.42,.4))],"#69b047",110,.52,seed=9);return m
@model
def s_pine():
    m=tree("s_pine",0,6);bark(m,[C((0,0,0),(0,0,6.3),.2,.03,"#7a5439")]+roots(.2,.35,"#7a5439"),260);r=np.random.RandomState(2);L_=[];K=15
    for i in range(K):
        t=i/(K-1);z=1.0+t*5.45;R=1.4*(1-t)**.8+.22;n=int(12-6*t)
        for k in range(n):
            a=k*2*PI/n+i*.7+r.randn()*.12;d=np.array([cs(a),sn(a),0]);s=R*(.9+.2*r.rand());tilt=-.42+.5*t;f=np.array([d[0]*cs(tilt),d[1]*cs(tilt),sn(tilt)]);rt=np.cross([0,0,1.],d);u=np.cross(f,rt);roll=r.randn()*.25;w=rt*cs(roll)+u*sn(roll);c=np.array([0,0,z])+f*s*.5
            L_.append((c,f*s*.5,w*s*.46,lambda x,z=z:np.array([x[0],x[1],.55]),lambda x,z=z,R=R,h=r.randn(3)*.03+r.randn()*.05:np.clip((.62+.38*min(1,math.hypot(x[0],x[1])/(R*.9)))*(.7+.3*t)+h,0,1)))
    for a in(0,PI/2):f=np.array([0,0,1.]);rt=np.array([cs(a),sn(a),0]);L_.append((np.array([0,0,6.55]),f*.5,rt*.28,lambda x:np.array([x[0],x[1],.6]),lambda x:np.array([.95,1,.95])))
    m.extra=[quads(L_,"leaf","#4fa564",leafpic("pine"))];m.add([Y((0,0,.95),(0,0,6.2),.42,.02,"#2f6b45",.01)],"leafcore",tris=60,hide=False,ao=0);return m
@model
def s_palm():
    m=tree("s_palm",0,6);tk=W((0,0,0),(.1,0,2.6),(.62,0,4.75),.2,.115,"#b08a5e");m.add([tk,E((0,0,.0),(.3,.3,.2),"#b08a5e")]+[dent(T((.2*t*(1-t)+.62*t*t,0,4.75*t+.45*t*(1-t)),.2-.08*t,.016,rt=(0,2+14*t,0)),.03,.05) for t in[i/17 for i in range(18)]],"bark","wood",.1,.9,tris=420,amp=3,cm=1.6);m.add([E((.62+cs(a)*.17,sn(a)*.17,4.62),(.13,.13,.15),"#7a4a2a") for a in(0,2.1,4.2)],"bark","wood",.01,.7,tris=160)
    r=np.random.RandomState(5);V=[];N=[];U=[];C_=[];F_=[]
    for i in range(13):
        a=i*2.4;up=.95 if i>8 else .45+.2*r.rand();LL=2.0+.35*r.rand();p=np.array([.62,0,4.78]);d=np.array([cs(a),sn(a),0]);sd=np.array([-sn(a),cs(a),0]);ang=up;v0=len(V);S_=7
        for k in range(S_+1):
            t=k/S_;w=.5*(.55+.45*math.sin(min(1,t+.2)*PI))
            for e in(-1,1):V.append(p+sd*e*w+np.array([0,0,-abs(e)*w*.35]));N.append(np.array([d[0]*.3,d[1]*.3,1.])+sd*e*.35);U.append((t,.5-e*.5));h=.8+.2*t;C_.append([h,h,h])
            p=p+(d*cs(ang)+np.array([0,0,1.])*sn(ang))*LL/S_;ang-=.34+.05*i/13
        for k in range(S_):q=v0+k*2;F_+=[(q,q+1,q+3),(q,q+3,q+2)]
    N=np.array(N);N/=np.linalg.norm(N,axis=1,keepdims=True);m.extra=[dict(V=np.array(V,np.float32),N=N.astype(np.float32),uv=np.array(U),C=np.array(C_),F=np.array(F_),mat="leaf",col="#7cc957",img=leafpic("frond"))];return m
@model
def s_dead():
    c="#8d7f72";m=tree("s_dead",0,4.4,512);bark(m,[W((0,0,0),(.16,.05,1.1),(-.02,.0,2.0),.22,.13,c),W((0,0,1.7),(-.1,.0,2.9),(.3,.05,4.0),.13,.02,c),W((.0,.0,1.3),(-.6,.1,1.7),(-.95,.1,2.9),.1,.018,c),W((-.55,.08,1.8),(-.9,-.1,2.0),(-1.15,-.3,2.2),.05,.012,c),W((.03,.0,1.6),(.6,-.1,1.9),(1.0,-.2,2.9),.09,.016,c),W((.6,-.1,2.0),(.9,.1,2.1),(1.15,.35,2.3),.045,.012,c),W((-.03,.0,2.4),(-.35,-.2,2.9),(-.45,-.35,3.5),.06,.012,c)]+roots(.26,.4,c),620);return m
def rock(n,sd,col="#a2a39d",moss=True,w=(.72,.62,.62)):
    r=np.random.RandomState(sd);m=Model(n,1.2,512,rigid=True);m.bone("t",(0,0,0));c=[]
    for i in range(16):
        d=r.randn(3);d[2]=abs(d[2])*.8+.05;d/=np.linalg.norm(d);c.append(Z(d*np.array([.62,.55,.42])*(.82+.25*r.rand())+[0,0,.05],d,k=.05))
    ps=[E((0,0,.1),w,col)]+c+[Z((0,0,-.12),(0,0,-1),k=.02)]
    if moss:ps+=[paint(E((.05,.0,.72),(.75,.6,.27)),.14,.012,"#7fae4c")]
    m.add(ps,"rock","stone",.04,.95,tris=260,amp=1.1,cm=1.4,frq=1.2);return m
@model
def s_rock():return rock("s_rock",3)
@model
def s_rock2():return rock("s_rock2",11)
@model
def s_berg():
    r=np.random.RandomState(8);m=Model("s_berg",1.6,512,rigid=True);m.bone("t",(0,0,0));c=[]
    for i in range(11):d=r.randn(3);d[2]=abs(d[2])*.7+.1;d/=np.linalg.norm(d);c.append(Z(d*np.array([.75,.7,.8])*(.78+.25*r.rand()),d,k=.03))
    m.add([E((0,0,.1),(.9,.85,.95),"#e9f8ff")]+c+[Z((0,0,-.15),(0,0,-1),k=.02),paint(E((0,0,-.1),(1.2,1.2,.34)),.25,col="#8fd6f0"),paint(E((0,0,1.0),(.8,.8,.36)),.12,.02,"#ffffff")],"rock","stone",.03,.35,tris=1500,amp=.6,cm=.6);return m
def bld(n,scale=4,tex=1024):m=Model(n,scale,tex,rigid=True);m.bone("t",(0,0,0));return m
WL="#f6ead2";TB="#7a5236"
def wall(m,ps,col=WL,**q):m.add(ps,"wall","stone",.02,.9,amp=.25,cm=.6,tris=q.pop("tris",500),**q)
def timber(m,L_,tris=600):m.add([C(a,b,.0,.0) if False else S(2,(np.array(a)+np.array(b))/2,[t/2,t/2,np.linalg.norm(np.array(b)-np.array(a))/2+t/2,.02],zto(np.array(b,float)-np.array(a,float)),TB,ext=np.linalg.norm(np.array(b,float)-np.array(a,float))) for a,b,t in L_],"wood","wood",.004,.8,tris=tris,amp=2.5,cm=1.3)
def window(m,x,y,z,w=.5,h=.6,ax="y",lit=False,box=True):
    d=lambda a,b,c:(x+a,y+b,z+c) if ax=="y" else (x+b*(-1 if x<0 else 1)*-1,y+a,z+c);sz=lambda a,b,c:(a,b,c) if ax=="y" else (b,a,c)
    m.add([B(d(0,0,0),sz(w,.08,h),"#ffe2a0" if lit else "#7fb9cf",.02)],rough=.08,metal=.15,tris=60);m.add([B(d(s*w/2,-.03,0),sz(.07,.12,h+.1),"#fffaf0",.015) for s in(-1,1)]+[B(d(0,-.03,s*h/2),sz(w+.14,.13,.07),"#fffaf0",.015) for s in(-1,1)]+[B(d(0,-.03,0),sz(.04,.09,h),"#fffaf0",.01),B(d(0,-.03,0),sz(w,.09,.04),"#fffaf0",.01)],"paint","wood",.002,.6,tris=260)
    if box:m.add([B(d(0,-.12,-h/2-.1),sz(w+.1,.18,.14),TB,.02)],"wood","wood",.002,.8,tris=60);m.add([E(d((i-2)*w*.2,-.13+.03*(i%2),-h/2+.02),(.075,.075,.075),("#ff6f82","#ffd35a","#ffffff","#ff9ec2","#ffb03f")[i]) for i in range(5)]+[E(d(0,-.13,-h/2-.03),sz(w*.55,.1,.06),"#5ba046")],"paint","clay",.01,.9,tris=240,amp=3)
def roof(m,c,w,d,h,z,col,ov=.25,ax="y"): # gable roof with rows of shingles
    a=math.atan2(h,w/2);L_=math.hypot(w/2,h)+ov;ps=[]
    for s in(-1,1):
        mx_,mz=s*(w/4+ov*cs(a)/2),z+h/2-ov*sn(a)/2;rt=(0,s*math.degrees(a),0);R_=rot(rt);ce=np.array([mx_,0,mz])
        if ax=="x":ce=np.array([0,mx_,mz]);R_=rot((0,0,90))@R_;ce[1]=-mx_ if False else mx_*1;R_=rot((-s*math.degrees(a),0,0))@np.array([[0,1,0],[1,0,0],[0,0,1.]])
        ce=ce+np.array([c[0],c[1],0]);n=int(L_/.21)
        for i in range(n):
            t=(i+.5)/n-.5;off=np.array([s*0+L_*t*(1 if s>0 else -1),0,.05+.012*(0)]);p=ce+R_@off
            tl=R_@rot((0,(6 if s>0 else -6),0));ps.append(S(2,p,[L_/n/2+.035,d/2+ov*.8,.035,.02],tl,col,ext=max(L_,d)))
    m.add(ps+[paint(S(2,(c[0]+(.0),c[1],z+h),[9,.012,9,.001],np.eye(3),col),.02,-.02)][:0],"roof","wood",.004,.8,tris=1100,res=120,amp=2.2,cm=1.6)
@model
def s_house():
    m=bld("s_house");m.add([B((0,0,.12),(2.9,3.1,.34),"#a9a59a",.05)],"paint","stone",.01,.9,tris=160);wall(m,[B((0,0,1.15),(2.6,2.8,2.0),r=.03),Z((0,0,2.15),(0,0,1))]);wall(m,[B((0,0,2.4),(2.6,2.75,2.6),r=.02),Z((0,0,2.1),(0,0,-1)),Z((0,0,3.5),(cs(.72)*-0+sn(.84),0,cs(.84)),k=.005),Z((0,0,3.5),(-sn(.84),0,cs(.84)),k=.005)],tris=160);roof(m,(0,0),2.7,2.9,1.5,2.1,"#d9573f")
    timber(m,[((s*1.3,q*1.4,.3),(s*1.3,q*1.4,2.15),.16) for s in(-1,1) for q in(-1,1)]+[((-1.3,-1.42,2.12),(1.3,-1.42,2.12),.15),((-1.3,1.42,2.12),(1.3,1.42,2.12),.15),((0,-1.4,2.15),(0,-1.4,3.35),.13),((-.62,-1.4,2.15),(-.1,-1.4,2.9),.1),((.62,-1.4,2.15),(.1,-1.4,2.9),.1),((-1.32,-1.4,2.12),(-1.32,1.4,2.12),.14),((1.32,-1.4,2.12),(1.32,1.4,2.12),.14)])
    m.add([B((.0,-1.42,.98),(.72,.1,1.4),"#3f8f9a",.03)]+[dent(B((x,-1.48,.98),(.012,.2,1.3),r=.003),-.02,.02) for x in(-.18,0,.18)],"door","wood",.01,.6,tris=120);timber(m,[((-.42,-1.44,.3),(-.42,-1.44,1.72),.11),((.42,-1.44,.3),(.42,-1.44,1.72),.11),((-.5,-1.44,1.74),(.5,-1.44,1.74),.13)],160);m.add([E((.25,-1.5,.95),.045,"#ffd35a")],metal=.8,rough=.25,tris=50);m.add([B((0,-1.75,.1),(1.0,.5,.2),"#b9b4a8",.04)],"paint","stone",.01,.9,tris=60)
    for x in(-.87,.87):window(m,x,-1.42,1.25,.42,.6)
    window(m,-1.32,0,1.25,.6,.65,"x");window(m,1.32,0,1.25,.6,.65,"x");window(m,0,-1.4,2.6-.02,.0+.34,.36,box=False) if False else None
    m.add([B((.75,.5,3.2),(.42,.42,1.3),"#b5644a",.03)]+[dent(B((.75,.5,z),(1,1,.02),r=.003),-.02,.02) for z in(2.75,2.95,3.15,3.35,3.55)]+[B((.75,.5,3.88),(.54,.54,.14),"#a9a59a",.03)],"paint","stone",.005,.9,tris=200);return m
@model
def s_house2():
    m=bld("s_house2");m.add([B((0,0,.75),(2.6,3.3,1.5),"#b3aea2",.05)]+[dent(T((0,0,0),.1,.01),0,.1)],"paint","stone",.01,.92,tris=260,amp=1.6,cm=1.6,frq=1.6);wall(m,[B((0,0,2.2),(2.85,3.55,1.4),"#f3d9a8",r=.03)],"#f3d9a8");wall(m,[B((0,0,3.4),(2.8,3.5,2.6),r=.02,col="#f3d9a8"),Z((0,0,2.85),(0,0,-1)),Z((0,0,4.35),(sn(.8),0,cs(.8)),k=.005),Z((0,0,4.35),(-sn(.8),0,cs(.8)),k=.005)],tris=160);roof(m,(0,0),2.95,3.65,1.55,2.85,"#4f7fae")
    timber(m,[((s*1.43,q*1.78,1.5),(s*1.43,q*1.78,2.9),.17) for s in(-1,1) for q in(-1,1)]+[((-1.43,q*1.79,z),(1.43,q*1.79,z),.17) for q in(-1,1) for z in(1.55,2.88)]+[((s*1.44,-1.78,z),(s*1.44,1.78,z),.17) for s in(-1,1) for z in(1.55,2.88)]+[((-1.3,-1.79,1.65),(-.75,-1.79,2.8),.12),((1.3,-1.79,1.65),(.75,-1.79,2.8),.12),((0,-1.79,2.9),(0,-1.79,4.2),.13)])
    m.add([B((-.5,-1.66,.72),(.8,.1,1.4),"#c25b42",.03),dent(E((-.5,-1.72,.95),(.18,.1,.18)),-.02,.02)],"door","wood",.01,.6,tris=120);timber(m,[((-.96,-1.68,.05),(-.96,-1.68,1.45),.11),((-.04,-1.68,.05),(-.04,-1.68,1.45),.11)],100);window(m,.65,-1.66,.8,.55,.55)
    for x in(-.62,.62):window(m,x,-1.8,2.25,.5,.62)
    window(m,-1.44,.0,2.25,.6,.6,"x");window(m,1.44,0,2.25,.6,.6,"x");m.add([B((-.8,.8,4.0),(.45,.45,1.4),"#a9a59a",.04)],"paint","stone",.01,.92,tris=90);return m
@model
def s_windmill():
    m=bld("s_windmill",6);m.add([Y((0,0,0),(0,0,5.2),1.75,1.15,"#f4ecdc",.06),paint(Y((0,0,0),(0,0,.9),3,3),.04,.05,"#b3aea2")],"paint","stone",.02,.9,tris=900,amp=.5,cm=1);m.add([Y((0,0,5.15),(0,0,5.35),1.4,1.4,TB,.05)],"wood","wood",.01,.8,tris=160);m.add([E((0,0,5.3),(1.25,1.25,1.35),"#c9503c"),Z((0,0,5.3),(0,0,-1),k=.01)]+[dent(T((0,0,5.3+1.35*sn(t)),1.25*cs(t),.012),-.03,.05) for t in(.2,.42,.64,.86,1.08,1.3)],"roof","wood",.02,.8,tris=500)
    m.add([C((0,-1.0,5.35),(0,-1.6,5.4),.16,.13,TB)],"wood","wood",.01,.8,tris=80);m.add([E((0,-1.68,5.4),(.2,.12,.2),"#ffd35a")],metal=.6,rough=.3,tris=100)
    for i in range(4):
        a=i*PI/2+.5;d=np.array([cs(a),0,sn(a)]);n=np.array([-sn(a),0,cs(a)]);c=np.array([0,-1.62,5.4]);R_=np.stack([d,np.array([0,1,0]),n],1);m.add([S(2,c+d*1.2,[1.15,.04,.05,.01],R_,TB,ext=1.3)]+[S(2,c+d*(.7+k*.34)+n*.32,[.025,.03,.32,.008],R_,TB,ext=.4) for k in range(5)],"wood","wood",.004,.8,tris=260);m.add([S(2,c+d*1.4+n*.34+np.array([0,.03,0]),[.86,.014,.27,.01],R_,"#fff6e4",ext=1)],"paint","cloth",.002,.9,tris=40)
    m.add([B((0,-1.66,.95),(.85,.2,1.7),"#8a5a3a",.05)],"door","wood",.01,.7,tris=90);window(m,0,-1.42,3.1,.5,.6);return m
@model
def s_church():
    m=bld("s_church",6);wall(m,[B((0,.5,1.5),(3,3.9,3.0),"#f7f0e2",r=.03)],tris=300);wall(m,[B((0,.5,3.6),(3,3.85,2.8),"#f7f0e2",r=.02),Z((0,0,2.95),(0,0,-1)),Z((0,0,4.7),(sn(.87),0,cs(.87)),k=.005),Z((0,0,4.7),(-sn(.87),0,cs(.87)),k=.005)],tris=120);roof(m,(0,.5),3.1,4.0,1.85,2.95,"#51688a");wall(m,[B((0,-1.6,2.4),(1.45,1.4,4.8),"#f7f0e2",r=.03)],tris=200)
    m.add([Y((0,-1.6,4.8),(0,-1.6,7.1),1.12,.03,"#51688a",.01)]+[dent(T((0,-1.6,4.8+t*2.3),1.12*(1-t),.012),-.03,.05) for t in(.12,.26,.4,.54,.68)],"roof","wood",.01,.8,tris=300);m.add([E((0,-1.6,7.15),.1,"#ffd35a"),C((0,-1.6,7.2),(0,-1.6,7.5),.03,.02,"#ffd35a")],metal=.8,rough=.25,tris=120);m.add([B((0,-2.31,.9),(.8,.1,1.6),"#8a4a34",.05)],"door","wood",.01,.7,tris=80);m.add([E((0,-2.29,3.5),(.36,.08,.36),"#ffe9a8")],rough=.1,tris=100);m.add([T((0,-2.31,3.5),.38,.06,"#fffaf0",(90,0,0))],"paint","wood",.01,.6,tris=160)
    for y in(-.6,.6,1.7):window(m,-1.52,y,1.7,.45,.95,"x",True,False);window(m,1.52,y,1.7,.45,.95,"x",True,False)
    return m
@model
def s_barrel():
    m=bld("s_barrel",1.2,512);m.add([W((0,0,.0),(0,0,.6),(0,0,1.2),.36,.36,"#a8713f")][:0]+[E((0,0,.6),(.47,.47,1.05),"#a8713f"),Z((0,0,1.16),(0,0,1),k=.02),Z((0,0,.03),(0,0,-1),k=.02),cut(Y((0,0,1.1),(0,0,1.4),.33,.33),.01)]+[dent(B((cs(a)*.47,sn(a)*.47,.6),(.04,.012,1.2),r=.003,rt=(0,0,math.degrees(a))),-.014,.018) for a in[i*PI/7 for i in range(14)]],"paint","wood",.02,.75,tris=420,amp=2,cm=1.5);m.add([T((0,0,z),r,.026,"#5c666e") for z,r in((.22,.44),(.98,.44),(.45,.468),(.75,.468))],k=.002,metal=.7,rough=.45,tris=420,ao=0);return m
@model
def s_crate():
    m=bld("s_crate",1.3,512);m.add([B((0,0,.65),(1.2,1.2,1.2),"#c08a52",.02)]+[dent(B((0,0,z),(3,3,.016),r=.003),-.02,.02) for z in(.25,.45,.65,.85,1.05)],"paint","wood",.01,.8,tris=200,amp=2,cm=1.4,hide=False);e=.6;m.add([B((s*e,q*e,.65),(.16,.16,1.3),"#9c6a3a",.02) for s in(-1,1) for q in(-1,1)]+[B((0,q*e,z),(1.2,.16,.16),"#9c6a3a",.02) for q in(-1,1) for z in(.08,1.22)]+[B((s*e,0,z),(.16,1.2,.16),"#9c6a3a",.02) for s in(-1,1) for z in(.08,1.22)],"paint","wood",.002,.8,tris=560,amp=2,cm=1.4);return m
@model
def s_tent():
    m=bld("s_tent",2.4,512);q=[Z((0,0,2.4),(cs(a)*.88,sn(a)*.88,.47),k=.05) for a in[i*PI/3 for i in range(6)]];m.add([Y((0,0,0),(0,0,2.45),1.5,1.4,"#ffffff",.02)]+q+[cut(W((0,-1.6,0),(0,-1.5,.3),(0,-.75,1.45),.42,.02),.06)]+[dent(C((0,0,2.45),(cs(a)*1.4,sn(a)*1.4,0),.01,.02),.02,.03) for a in[i*PI/3+PI/6 for i in range(6)]],"tint","cloth",.03,.9,tris=620,frq=.5);m.add([C((0,0,2.3),(0,0,2.75),.03,.02,TB),B((.16,0,2.66),(.3,.02,.16),"#ff6b5a",.006)],k=.002,rough=.8,tris=90);return m
@model
def s_light():
    m=bld("s_light",7);m.add([Y((0,0,0),(0,0,5.6),1.15,.72,"#fbf6ec",.05)]+[paint(Y((0,0,z),(0,0,z+.9),3,3),.02,col="#e2503f") for z in(.7,2.5,4.3)],"paint","stone",.02,.7,tris=700,amp=.4,cm=.7);m.add([Y((0,0,5.55),(0,0,5.75),1.05,1.05,"#39434d",.03)]+ringof2(12,lambda a:C((cs(a)*.98,sn(a)*.98,5.7),(cs(a)*.98,sn(a)*.98,6.15),.02,.02,"#39434d"))+[T((0,0,6.15),.98,.025,"#39434d")],k=.002,metal=.5,rough=.4,tris=600);m.add([Y((0,0,5.7),(0,0,6.7),.55,.55,"#ffedb0",.03)],"lamp",rough=.05,tris=120);m.add([Y((0,0,6.65),(0,0,7.3),.78,.08,"#e2503f",.03),E((0,0,7.35),.1,"#ffd35a")],"paint","metal",.01,.3,tris=220);m.add([B((0,-1.08,.75),(.6,.2,1.2),"#7a5236",.05)],"door","wood",.01,.7,tris=60);window(m,0,-.98,2.9,.36,.5,box=False);return m
def ringof2(n,f):return [f(i*2*PI/n) for i in range(n)]
# flowers and mushrooms for the grass
@model
def s_shroom():
    m=Model("s_shroom",.5,256,rigid=True);m.bone("t",(0,0,0));m.add([W((0,0,0),(.02,0,.1),(0,0,.22),.07,.05,"#fff4df")],"paint","clay",.02,.8,tris=60);m.add([E((0,0,.24),(.2,.2,.16),"#e8453f"),Z((0,0,.2),(0,0,-1),k=.03)]+[paint(E((cs(a)*r,sn(a)*r,.26+.12*(1-r*4)),(.04,.04,.06)),.01,.004,"#ffffff") for a,r in((0,.0),(.6,.13),(2.1,.14),(3.5,.12),(5,.15))],"paint","skin",.02,.35,tris=160);return m
if __name__=="__main__":run(sys.argv[1:])
