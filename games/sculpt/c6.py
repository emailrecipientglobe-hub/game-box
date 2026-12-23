from clay import *
import clay
cs,sn,PI=math.cos,math.sin,math.pi
OUT2="/home/claude/g20/spr";os.makedirs(OUT2,exist_ok=True);clay.OUT=OUT2
def nm(n,sc=1,tex=512):m=Model(n,sc,tex,rigid=True);m.bone("t",(0,0,0));return m
# ---- Little Lanes
@model
def l_house():
    m=nm("l_house",1);m.add([B((0,0,.28),(.86,.8,.56),"#fff4e0",.05)],tex="stone",amp=.2,tris=120);m.add([B((0,0,.72),(1.0,1.02,.52),"#ffffff",.03),Z((0,0,.98),(0,-.72,.70),k=.03),Z((0,0,.98),(0,.72,.70),k=.03)]+[dent(B((0,y,.75),(3,.012,2),r=.002),-.012,.02) for y in(-.42,-.3,-.18,.18,.3,.42)],"tint","wood",.02,.7,tris=300,amp=1.4);m.add([B((0,-.405,.2),(.2,.04,.36),"#8a5636",.03)],tris=60);m.add([B((s*.27,-.405,.3),(.17,.03,.17),"#8fd3ea",.02) for s in(-1,1)],k=.001,rough=.1,tris=80);m.add([B((s*.27,-.415,.2),(.24,.05,.03),"#ffffff",.01) for s in(-1,1)]+[B((.28,.18,.98),(.15,.15,.32),"#c9765a",.02)],k=.001,tris=120);return m
@model
def l_shop():
    m=nm("l_shop",2);m.add([B((0,0,.42),(1.76,1.7,.84),"#fff4e0",.06)],tex="stone",amp=.2,tris=120);m.add([B((0,0,.9),(1.86,1.8,.16),r=.06)],"tint",tris=160,rough=.5);m.add([B((0,.03,.985),(1.62,1.5,.05),"#fff8ec",.03)],tex="wood",tris=80,amp=1.5)
    for i in range(8):m.add([B((-.79+i*.226,-.98,.72),(.226,.42,.05),"#ffffff",.02,(24,0,0)),E((-.79+i*.226,-1.165,.63),(.113,.03,.07),"#ffffff",k=.01)],"tint" if i%2==0 else "paint","cloth",tris=70)
    m.add([B((0,-.86,.3),(.42,.05,.56),"#8a5636",.03)],tris=60);m.add([B((s*.55,-.86,.36),(.5,.04,.34),"#8fd3ea",.03) for s in(-1,1)],k=.001,rough=.08,tris=80);m.add([C((-.6,.55,1.0),(-.6,.55,1.32),.05,.05,"#aab7c2")],metal=.6,rough=.3,tris=60);return m
def car(n,pin):
    m=nm(n,.9);m.add([B((0,0,.17),(.46,.86,.2),r=.09),B((0,.05,.3),(.4,.48,.2),r=.09,k=.05)],"tint","metal",.05,.16,tris=420,cm=.5);m.add([B((0,-.2,.315),(.33,.09,.12),"#cfefff",.03,(30,0,0)),B((0,.29,.315),(.32,.06,.1),"#a9dcf2",.03,(-28,0,0)),B((.195,.05,.32),(.03,.3,.09),"#a9dcf2",.02),B((-.195,.05,.32),(.03,.3,.09),"#a9dcf2",.02)],k=.002,rough=.05,tris=160);m.add([Y((s*.2,y,.09),(s*.255,y,.09),.09,.09,"#2b3038",.02) for s in(-1,1) for y in(-.26,.27)],k=.002,rough=.9,tris=200);m.add([E((s*.15,-.425,.19),(.05,.02,.035),"#fff7cf") for s in(-1,1)],k=.002,rough=.1,tris=60)
    if pin:m.add([B((0,.06,.47),(.28,.32,.2),"#d9a765",.015),paint(B((0,.06,.47),(.07,1,1)),.004,col="#fff3d8")],tris=60)
    return m
@model
def l_car():return car("l_car",0)
@model
def l_carp():return car("l_carp",1)
# ---- Bolt & Belt machines, seen from above
def base(m):m.add([B((0,0,.12),(.96,.96,.24),r=.12),dent(B((0,0,.24),(.76,.76,.03),r=.08),-.03,.02)]+[dent(E((a*.4,b*.4,.24),.035),.02,.014) for a in(-1,1) for b in(-1,1)],"tint","metal",.02,.28,metal=.15,tris=420,cm=.6)
def arrow(m,x=.43,a=0):R_=rot((0,0,a));p=R_@np.array([x,0,.23]);m.add([B(p,(.12,.3,.06),"#ffffff",.02,(0,0,a))],rough=.3,tris=40)
@model
def b_dig():
    m=nm("b_dig",1);base(m);m.add([T((0,0,.25),.3,.045,"#e8eef2"),Y((0,0,.1),(0,0,.24),.27,.27,"#26304a")],metal=.4,rough=.3,tris=320);return m
@model
def b_drill():
    m=nm("b_drill",1);m.add([Y((0,0,.24),(0,0,.42),.09,.05,"#ffd9b0",.02)]+[E((cs(a)*.13,sn(a)*.13,.27),(.12,.06,.05),"#ffe9d2",(0,14,math.degrees(a))) for a in(0,2.094,4.189)],k=.03,metal=.5,rough=.25,tris=360);return m
@model
def b_stamp():
    m=nm("b_stamp",1);base(m);m.add([B((0,-.16,.27),(.56,.2,.08),"#24458f",.02)]+[C((s*.24,.17,.2),(s*.24,.17,.58),.04,.04,"#dfe8f6") for s in(-1,1)]+[B((0,.17,.58),(.62,.2,.12),"#ffffff",.04)],k=.002,metal=.4,rough=.3,tris=420);return m
@model
def b_press():m=nm("b_press",1);m.add([B((0,0,.4),(.5,.26,.16),"#e8f0ff",.04),C((0,0,.4),(0,0,.62),.06,.06,"#c5d6ff"),paint(B((0,0,.33),(1,1,.03)),.004,col="#ffd23f")],k=.002,metal=.5,rough=.25,tris=200);return m
@model
def b_oven():
    m=nm("b_oven",1);base(m);m.add([E((0,.02,.26),(.36,.34,.3),"#c9785a"),cut(E((0,-.3,.24),(.2,.24,.18)),.03)]+[dent(T((0,.02,z),r,.008),-.015,.016) for z,r in((.33,.34),(.43,.29),(.51,.2))],tex="stone",amp=.3,tris=520);m.add([C((.12,.16,.45),(.12,.16,.7),.08,.07,"#8a5a4a")],tris=100);m.add([E((0,-.2,.22),(.15,.1,.1),"#ff9a2e"),paint(E((0,-.24,.24),(.07,.1,.06)),.05,col="#ffe98a")],rough=.6,tris=100);return m
@model
def b_join():m=nm("b_join",1);base(m);m.add([Y((0,0,.2),(0,0,.3),.33,.33,"#5b2fa8",.02)],rough=.4,tris=160);return m
@model
def b_arms():m=nm("b_arms",1);m.add([Y((0,0,.28),(0,0,.42),.11,.09,"#ffd23f",.02)]+[C((0,0,.36),(cs(a)*.26,sn(a)*.26,.36),.05,.04,"#f0e4ff",k=.02) for a in[i*PI/2+.785 for i in range(4)]]+[E((cs(a)*.28,sn(a)*.28,.35),.065,"#ffffff") for a in[i*PI/2+.785 for i in range(4)]],metal=.4,rough=.25,tris=420);return m
@model
def b_split():
    m=nm("b_split",1);base(m);m.add([Y((0,0,.2),(0,0,.32),.17,.12,"#0f6b58",.03)],rough=.3,tris=140)
    for a in(0,90,180,270):R_=rot((0,0,a));m.add([C(R_@np.array([.2,-.13,.27]),R_@np.array([.38,0,.27]),.035,.035,"#e8fff8"),C(R_@np.array([.2,.13,.27]),R_@np.array([.38,0,.27]),.035,.035,"#e8fff8")],k=.01,rough=.3,tris=70)
    return m
@model
def b_cross():m=nm("b_cross",1);base(m);m.add([B((0,0,.25),(.98,.4,.07),"#4a5578",.02),dent(B((0,.15,.29),(2,.04,.05)),.02,.01),dent(B((0,-.15,.29),(2,.04,.05)),.02,.01)],k=.001,metal=.3,rough=.5,tris=160);m.add([B((0,0,.36),(.4,.98,.07),"#fff3d0",.02),dent(B((.15,0,.4),(.04,2,.05)),.02,.01),dent(B((-.15,0,.4),(.04,2,.05)),.02,.01)],k=.001,rough=.4,tris=160);return m
@model
def b_hub():
    m=nm("b_hub",3,1024);m.add([B((0,0,.3),(2.9,2.9,.6),"#ff5470",.3),dent(B((0,0,.6),(2.4,2.4,.1),r=.25),-.06,.03)]+[paint(T((0,0,.62),1.36,.05),.02,.02,"#ffd0d8")][:0]+[dent(E((a*1.25,b*1.25,.6),.09),.05,.04) for a in(-1,1) for b in(-1,1)],tex="metal",rough=.25,cm=.6,tris=700);m.add([B((0,0,.57),(2.36,2.36,.06),"#fff6e8",.05)],tex="wood",amp=.6,cm=.4,rough=.7,tris=100)
    for a in(0,90,180,270):
        for o in(-.5,.5):R_=rot((0,0,a));m.add([B(R_@np.array([o*1.0,-1.44,.3]),(.5,.12,.4) if a%180==0 else (.12,.5,.4),"#33405f",.03)],rough=.7,tris=40)
    return m
@model
def l_barn():
    m=nm("l_barn",4,1024);m.add([B((0,0,1.1),(2.6,3.2,2.2),"#d2453a",.03)]+[dent(B((x*.26,0,1),(.02,9,3),r=.004),-.02,.02) for x in range(-5,6)],tex="wood",amp=1.5,tris=300);m.add([B((0,0,2.9),(2.6,3.15,2.0),"#d2453a",.02),Z((0,0,2.15),(0,0,-1)),Z((.95,0,3.0),(cs(.42)*.9,0,.45),k=.01),Z((-.95,0,3.0),(-cs(.42)*.9,0,.45),k=.01),Z((0,0,3.55),(.42,0,.9),k=.01),Z((0,0,3.55),(-.42,0,.9),k=.01)],tex="wood",amp=1.5,tris=260)
    for s in(-1,1):m.add([S(2,(s*1.16,0,2.62),[.08,1.8,.55,.02],rot((0,s*-26,0)),"#5a4a4a",ext=2),S(2,(s*.52,0,3.36),[.62,1.8,.07,.02],rot((0,s*25,0)),"#5a4a4a",ext=2)],tex="wood",k=.01,tris=160)
    W1="#fff6e6";m.add([B((0,-1.63,.8),(1.3,.08,1.6),"#b8382f",.02)]+[B((x,-1.68,.8),(.1,.06,1.7),W1,.01) for x in(-.68,0,.68)]+[B((0,-1.68,z),(1.46,.06,.1),W1,.01) for z in(.05,1.62)]+[S(2,(s*.34,-1.68,.83),[.045,.03,.82,.01],rot((0,s*q*24,0)),W1,ext=1) for s in(-1,1) for q in(-1,1)],k=.002,tex="wood",tris=520);m.add([B((0,-1.62,2.75),(.6,.1,.6),"#4a332c",.02),T((0,-1.66,2.75),.0,.0)][:1]+[B((x,-1.66,2.75),(.08,.08,.76),W1,.01) for x in(-.34,.34)]+[B((0,-1.66,z),(.76,.08,.08),W1,.01) for z in(2.41,3.09)],k=.002,tex="wood",tris=260);return m
@model
def l_fence():m=nm("l_fence",1.4);m.add([B((x,0,.4),(.12,.1,.85),"#fffaf0",.04) for x in(-.7,0,.7)]+[B((0,-.04,z),(1.75,.06,.12),"#fffaf0",.02) for z in(.28,.58)],tex="wood",k=.002,tris=360);return m
# toys on the belts
def it(n,f,**k):
    def g():m=nm("i_"+n,1);f(m);return m
    g.__name__="i_"+n;R[g.__name__]=g
def rk(col,sd,met=0,rg=.6,k=.03):
    def f(m):
        r=np.random.RandomState(sd);c=[]
        for i in range(12):d=r.randn(3);d/=np.linalg.norm(d);c.append(Z(d*.36*(.82+.25*r.rand()),d,k=k))
        m.add([E((0,0,0),.42,col)]+c,tex="stone",amp=.4,rough=rg,metal=met,tris=200)
    return f
it("copper",rk("#ef8445",3,.55,.3));it("rubber",rk("#76839f",9,0,.9))
it("sand",lambda m:m.add([E((0,0,-.2),(.46,.44,.42),"#f3d888"),Z((0,0,-.22),(0,0,-1),k=.04)]+[dent(E((.1,-.1,.18),(.12,.1,.06)),.04,.08)],tex="clay",amp=1.5,tris=240))
def cry(m):
    for x,h,a in((0,.8,0),(-.2,.5,-22),(.21,.56,20)):
        R_=rot((0,a,0));m.add([S(4,np.array([x,0,-.3])+R_@np.array([0,0,h*.35]),[.13,.13,h*.36,.004],R_,"#b98cff",ext=h)]+[Z(np.array([x,0,-.3])+R_@np.array([cs(q)*.11,sn(q)*.11,h*.3]),R_@np.array([cs(q),sn(q),0]),k=.006) for q in[i*PI/3 for i in range(6)]]+[Z(np.array([x,0,-.3])+R_@np.array([0,0,h*.72]),R_@np.array([cs(q)*.75,sn(q)*.75,.65]),k=.006) for q in[i*PI/3 for i in range(6)]],rough=.06,tris=80)
it("crystal",cry);it("gem",lambda m:m.add([E((0,0,0),(.6,.6,.6),"#ff6fcf")]+[Z((cs(a)*.36,sn(a)*.36,.0),(cs(a)*.8,sn(a)*.8,-.62),k=.004) for a in[i*PI/4 for i in range(8)]]+[Z((cs(a)*.36,sn(a)*.36,.0),(cs(a)*.75,sn(a)*.75,.7),k=.004) for a in[i*PI/4 for i in range(8)]]+[Z((0,0,.2),(0,0,1),k=.004)],rough=.05,tris=160))
it("gear",lambda m:m.add([Y((0,0,-.1),(0,0,.1),.33,.33,"#ffb040",.02),cut(Y((0,0,-.2),(0,0,.2),.12,.12),.01),dent(T((0,0,.1),.22,.03),-.03,.03)]+[B((cs(a)*.36,sn(a)*.36,0),(.16,.13,.19),"#ffb040",.03,(0,0,math.degrees(a)),k=.03) for a in[i*PI/4 for i in range(8)]],metal=.75,rough=.25,tris=520))
it("lens",lambda m:(m.add([T((0,0,0),.34,.06,"#5b6c86")],metal=.7,rough=.25,tris=300),m.add([E((0,0,0),(.33,.33,.12),"#bfeeff"),paint(E((-.1,.1,.12),(.1,.06,.06),rt=(0,0,40)),.02,col="#ffffff")],rough=.04,tris=200)))
it("wheel",lambda m:(m.add([T((0,0,0),.29,.14,"#343a4c")]+[dent(T((0,0,z),.41,.012),-.02,.02) for z in(-.05,.05)],rough=.9,tris=420),m.add([Y((0,0,-.1),(0,0,.1),.19,.19,"#e8edf2",.03),dent(E((0,0,.1),.06),.03,.04)]+[dent(E((cs(a)*.12,sn(a)*.12,.1),.03),-.03,.02) for a in[i*1.2566 for i in range(5)]],metal=.6,rough=.3,tris=260)))
def fc(m,z,y,s=.1,x=.12,b="t"):
    for q in(-1,1):m.eye(q*x,y,z,s,"#3a5fa8","t",ir=.7)
def lamp(m):m.add([E((0,0,.12),(.3,.3,.3),"#ffe873")],rough=.08,tris=260);m.add([Y((0,0,-.34),(0,0,-.12),.13,.16,"#aab7c8",.03)]+[dent(T((0,0,z),.155,.014),.012,.014) for z in(-.3,-.23,-.16)],metal=.8,rough=.25,tris=260);m.add([W((-.08,-.22,.0),(0,-.24,.25),(.08,-.22,.0),.016,.016,"#ff9a3d")],tris=60)
it("lamp",lamp)
def cart(m):m.add([B((0,0,.05),(.5,.74,.3),"#ff5f52",.1),cut(B((0,.03,.2),(.36,.5,.2),r=.06),.02)],rough=.2,tris=360);m.add([Y((s*.24,y,-.16),(s*.36,y,-.16),.14,.14,"#343a4c",.03) for s in(-1,1) for y in(-.24,.24)],k=.001,rough=.8,tris=360);m.add([T((0,-.12,.26),.1,.025,"#ffe066",(60,0,0))],tris=120)
it("cart",cart)
it("goggles",lambda m:(m.add([T((s*.19,-.05,0),.15,.055,"#3fc7ae",(90,0,0)) for s in(-1,1)]+[C((-.05,-.06,0),(.05,-.06,0),.04,.04,"#3fc7ae"),W((-.34,-.03,0),(0,.62,0),(.34,-.03,0),.05,.05,"#6b4a3a")],k=.02,rough=.35,tris=620),m.add([E((s*.19,-.05,0),(.14,.05,.14),"#bfeeff") for s in(-1,1)],k=.001,rough=.04,tris=200)))
def rob(c,hat=None,vis="#22304a"):
    def f(m):
        m.add([B((0,0,-.2),(.42,.32,.34),c,.09)],rough=.25,metal=.15,tris=200);m.add([B((0,0,.18),(.46,.38,.36),"#e9eef4",.12)],rough=.25,metal=.2,tris=220);m.add([B((0,-.17,.19),(.34,.08,.2),vis,.06)],rough=.06,tris=120);m.add([E((s*.08,-.215,.2),(.035,.02,.045),"#8df0ff") for s in(-1,1)],k=.001,tris=80);m.add(both([C((-.22,0,-.12),(-.32,-.06,-.28),.055,.05,c),C((-.1,0,-.36),(-.1,-.03,-.42),.08,.08,"#5b6880")]),rough=.4,tris=260)
        if hat=="glass":m.add([T((0,0,-.0),.26,.035,"#ffb040")],metal=.6,rough=.3,tris=200)
        elif hat=="tank":m.add([C((s*.12,.22,-.32),(s*.12,.22,.0),.08,.08,"#ffd23f") for s in(-1,1)],k=.001,rough=.2,tris=200);m.add([T((0,-.05,.19),.25,.04,"#ffd23f",(90,0,0))],metal=.5,rough=.3,tris=200)
        else:m.add([C((0,0,.36),(0,0,.46),.015,.015,"#8a97a8"),E((0,0,.48),.045,"#ff5f6d")],k=.001,rough=.2,tris=80)
    return f
it("robot",rob("#5da2f5"));it("astro",rob("#f4f7ff","glass","#e0a030"));it("diver",rob("#ff7d4d","tank"))
it("scope",lambda m:(m.add([C((.1,.2,-.05),(-.12,-.24,.12),.12,.16,"#a56bff"),paint(T((-.1,-.2,.1),.15,.03,rt=(65,0,28)),.01,.01,"#ffd23f")],rough=.25,tris=280),m.add([E((-.135,-.33,.155),(.13,.04,.13),"#bfeeff",(-18,0,-25))],rough=.04,tris=120),m.add([C((0,0,0),(cs(a)*.28,sn(a)*.28,-.42),.03,.025,"#8a6a4a") for a in(.5,2.6,4.7)],k=.01,tris=160)))
it("sub",lambda m:(m.add([E((0,0,-.05),(.25,.46,.24),"#ffd02e"),B((0,.02,.2),(.18,.24,.2),"#ffd02e",.06),W((0,.4,-.05),(0,.52,-.05),(0,.54,.12),.07,.03,"#ffd02e"),C((0,.05,.3),(0,.05,.42),.03,.03,"#ffd02e")],rough=.2,tris=520),m.add([T((-.235,y,-.02),.075,.02,"#ff7a3d",(0,90,0)) for y in(-.2,.05)]+[T((.235,y,-.02),.075,.02,"#ff7a3d",(0,90,0)) for y in(-.2,.05)],k=.001,tris=300),m.add([E((s*.235,y,-.02),(.03,.07,.07),"#9fe6ff") for s in(-1,1) for y in(-.2,.05)],k=.001,rough=.05,tris=200)))
it("clock",lambda m:(m.add([Y((0,.08,0),(0,-.08,0),.34,.34,"#ff8a3d",.04)]+[E((s*.2,0,.34),(.12,.1,.09),"#ffd23f",(0,s*30,0),k=.01) for s in(-1,1)]+[C((s*.18,0,-.28),(s*.26,0,-.42),.04,.035,"#ff8a3d") for s in(-1,1)],rough=.25,tris=420),m.add([Y((0,-.07,0),(0,-.1,0),.27,.27,"#fffaf0",.01),paint(C((0,-.1,0),(0,-.1,.18),.02,.02),.004,col="#33405f"),paint(C((0,-.1,0),(.12,-.1,-.03),.02,.02),.004,col="#33405f"),paint(E((0,-.1,0),.035),.004,col="#ff5470")],rough=.3,tris=160)))
it("disco",lambda m:(m.add([E((0,0,0),.36,"#f2f5fb")]+[dent(T((0,0,.36*sn(a)),.36*cs(a),.008),-.014,.012) for a in(-1,-.66,-.33,0,.33,.66,1)]+[dent(W((0,0,.36),(cs(a)*.72,sn(a)*.72,0),(0,0,-.36),.007,.007),-.014,.012) for a in[i*PI/6 for i in range(12)]]+[paint(E((cs(i*2.4)*.32*cs(i*.4-1),sn(i*2.4)*.32*cs(i*.4-1),.36*sn(i*.4-1)),.07),.01,col=("#ff8fd8","#8fd8ff","#ffe27a","#b9a2ff")[i%4]) for i in range(12)],metal=.7,rough=.12,tris=420),m.add([C((0,0,.36),(0,0,.46),.05,.04,"#8a97a8")],metal=.7,rough=.3,tris=40)))
it("rocket",lambda m:(m.add([E((0,0,.05),(.2,.2,.46),"#f6f8fc"),Z((0,0,-.32),(0,0,-1),k=.02),paint(E((0,0,.5),(.3,.3,.24)),.01,col="#ff4766"),paint(Y((0,0,-.2),(0,0,-.14),.4,.4),.01,col="#ff4766")],rough=.15,tris=320),m.add([W((cs(a)*.14,sn(a)*.14,-.1),(cs(a)*.36,sn(a)*.36,-.2),(cs(a)*.32,sn(a)*.32,-.44),.05,.035,"#ff4766") for a in(-PI/2-2.09,-PI/2,-PI/2+2.09)],k=.03,rough=.2,tris=300),m.add([E((0,-.19,.12),(.09,.04,.09),"#8fe0ff")],rough=.05,tris=100),m.add([E((0,0,-.4),(.1,.1,.14),"#ffb02e")],tris=80)))
# ---- farm animals for Dicey Harvest
def quad(n,c,belly=None,leg=None,bz=.42,br=(.24,.34,.23),hz=.72,hy=-.36,hr=(.19,.18,.18),sn_=(.12,.1,.09),snc=None,tex="fur",amp=1,ears="round",earc=None,tail="thin",iris="#3a2416",hoof="#4a3a35",ex=None,es=.062,ex_=.085,nose="#5b3a35",lh=.0,neck=True):
    m=nm("a_"+n,1);leg=leg or c;belly=belly or c;earc=earc or c
    b=[E((0,.06,bz),br,c),paint(E((0,-.02,bz-br[2]*.9),(br[0]*.8,br[1]*.9,br[2]*.7)),.06,col=belly)]+[C((s*br[0]*.62,y,bz-.05),(s*br[0]*.66,y,.08),.075,.06,leg) for s in(-1,1) for y in(-.12,.26)]
    if neck:b+=[C((0,-.14,bz+.08),(0,hy+.06,hz-.06),.14,.13,c)]
    if tail=="thin":b+=[W((0,.38,bz+.1),(0,.52,bz+.05),(0,.5,bz-.18),.03,.02,c),E((0,.5,bz-.2),(.045,.045,.07),nose or "#4a3a35")]
    if tail=="curl":b+=[T((0,.42,bz+.08),.055,.02,c,(0,90,0))]
    if tail=="puff":b+=[E((0,.4,bz+.08),(.09,.09,.09),belly)]
    if tail=="long":b+=[W((0,.36,bz+.05),(.05,.66,bz+.1),(.04,.62,bz+.42),.055,.035,c)]
    if tail=="bush":b+=[W((0,.34,bz),(.0,.66,bz-.02),(.0,.72,bz+.3),.07,.1,c),paint(E((0,.72,bz+.36),(.14,.14,.11)),.04,col="#fffaf0")]
    m.add(b,"paint",tex,.09,.85,tris=1100,amp=amp,cm=1)
    if hoof:m.add([Y((s*br[0]*.66,y,0),(s*br[0]*.66,y,.09),.072,.064,hoof,.015) for s in(-1,1) for y in(-.12,.26)],k=.001,rough=.5,tris=240)
    h=[E((0,hy,hz),hr,c),E((0,hy-hr[1]*.72,hz-hr[2]*.42),sn_,snc or c,k=.06)]+[paint(E((s*hr[0]*.72,hy-hr[1]*.72,hz-hr[2]*.38),(.04,.06,.026)),.04,col="#ff9f92") for s in(-1,1)]
    X,Yy,Zz=hr[0],hy,hz
    if ears=="round":h+=[E((s*X*.72,Yy+.03,Zz+hr[2]*.86),(.075,.04,.075),earc,k=.03) for s in(-1,1)]+[paint(E((s*X*.72,Yy-.01,Zz+hr[2]*.86),(.045,.04,.045)),.012,-.008,"#ffb3ac") for s in(-1,1)]
    if ears=="flop":h+=[W((s*X*.7,Yy+.02,Zz+hr[2]*.6),(s*X*1.7,Yy+.0,Zz+hr[2]*.7),(s*X*1.6,Yy-.0,Zz-hr[2]*.3),.055,.045,earc,k=.03) for s in(-1,1)]
    if ears=="side":h+=[W((s*X*.8,Yy+.03,Zz+hr[2]*.45),(s*X*1.35,Yy+.03,Zz+hr[2]*.6),(s*X*1.75,Yy+.03,Zz+hr[2]*.25),.05,.026,earc,k=.03) for s in(-1,1)]
    if ears=="point":h+=[C((s*X*.62,Yy+.02,Zz+hr[2]*.6),(s*X*.86,Yy+.03,Zz+hr[2]*1.55),.075,.014,earc,k=.03) for s in(-1,1)]+[paint(C((s*X*.64,Yy-.04,Zz+hr[2]*.85),(s*X*.82,Yy-.01,Zz+hr[2]*1.35),.035,.01),.012,-.006,"#ffb3ac") for s in(-1,1)]
    if ears=="long":h+=[W((s*X*.45,Yy+.03,Zz+hr[2]*.7),(s*X*.6,Yy+.04,Zz+hr[2]*2),(s*X*.95,Yy+.0,Zz+hr[2]*2.9),.055,.04,earc,k=.03) for s in(-1,1)]+[paint(W((s*X*.46,Yy-.03,Zz+hr[2]*1.1),(s*X*.6,Yy-.02,Zz+hr[2]*2),(s*X*.92,Yy-.05,Zz+hr[2]*2.7),.03,.02),.012,-.006,"#ffb3ac") for s in(-1,1)]
    m.add(h,"paint",tex,.06,.85,tris=900,amp=amp*.7,cm=1)
    for s in(-1,1):m.eye(s*ex_,hy-hr[1]*.72,hz+hr[2]*.2+lh,es,iris,"t",look=(-s*.06,0),ir=.76,dep=.6)
    if nose:m.add([E((0,hy-hr[1]*.72-sn_[1]*.92,hz-hr[2]*.42+sn_[2]*.42),(.034,.022,.024),nose)],rough=.2,tris=80)
    if ex:ex(m,hy,hz,hr)
    return m
def an(n,**k):
    def g():return quad(n,**k)
    g.__name__="a_"+n;R[g.__name__]=g
def pigx(m,hy,hz,hr):m.add([Y((0,hy-.2,hz-.07),(0,hy-.27,hz-.065),.085,.082,"#ff8fa6",.02),dent(E((-.03,hy-.27,hz-.06),(.016,.02,.024)),-.02,.01),dent(E((.03,hy-.27,hz-.06),(.016,.02,.024)),-.02,.01)],tex="skin",rough=.4,tris=200)
an("pig",c="#ffa9bb",belly="#ffc4cf",tex="skin",ears="side",tail="curl",hoof="#c9727f",nose=None,ex=pigx,br=(.27,.36,.26))
def spots(L_,col):return lambda m,hy,hz,hr:m.add(grow([E((0,.06,.42),(.25,.35,.24))],.006)+[keep(E(c,r),.02) for c,r in L_[:1]],"paint","fur",tris=80)
def cowx(horn="#f3e6cc",sp="#3a3336",big=1,ring=False):
    def f(m,hy,hz,hr):
        if sp:m.groups[0]["ps"]+=[paint(E(c,r),.02,col=sp) for c,r in(((-.24,.1,.5),(.14,.13,.13)),((.22,.28,.46),(.13,.12,.14)),((.1,.0,.66),(.12,.1,.08)))];m.groups[2]["ps"]+=[paint(E((-.12,hy-.1,hz+.08),(.1,.14,.13)),.02,col=sp)]
        m.add([W((s*.1,hy+.02,hz+.15),(s*.24,hy+.0,hz+.2),(s*.24*big,hy-.02,hz+.15+.18*big),.035,.008,horn) for s in(-1,1)],k=.001,rough=.4,tris=200);m.add([E((0,hy-.215,hz-.095),(.115,.075,.075),"#ffb9b0"),dent(E((-.045,hy-.29,hz-.085),(.018,.02,.022)),-.02,.012),dent(E((.045,hy-.29,hz-.085),(.018,.02,.022)),-.02,.012)],tex="skin",rough=.45,tris=200)
        if ring:m.add([T((0,hy-.3,hz-.14),.035,.01,"#ffd23f",(90,0,0))],metal=.9,rough=.2,tris=120)
    return f
an("cow",c="#fbf7f0",belly="#ffffff",tex="fur",amp=.6,ears="side",nose=None,ex=cowx(),br=(.27,.38,.26));an("bull",c="#8a4a38",belly="#a8624c",ears="side",nose=None,ex=cowx("#f6ead0",None,1.5,True),br=(.3,.38,.3),amp=.7)
def wool(m,hy,hz,hr):
    r=np.random.RandomState(3);m.add([E((cs(i*2.4)*math.sqrt(max(0,1-(1-2*i/33)**2))*.27,.07+(1-2*i/33)*.36,.46+sn(i*2.4)*math.sqrt(max(0,1-(1-2*i/33)**2))*.25),.1+.02*r.rand(),"#fffaf0",k=.03) for i in range(34)],tex="clay",amp=1.6,rough=.95,tris=1300);m.add([E((x,hy+.02,hz+.15+z),.085,"#fffaf0",k=.03) for x,z in((-.09,0),(.09,0),(0,.05),(0,-.02))],tex="clay",amp=1.6,rough=.95,tris=300)
an("sheep",c="#5a4b4b",leg="#4a3d3d",tex="fur",amp=.5,ears="side",tail=None,nose="#2a2222",ex=wool,iris="#c2872a")
def goatx(m,hy,hz,hr):m.add([W((s*.07,hy+.04,hz+.14),(s*.12,hy+.08,hz+.36),(s*.16,hy+.26,hz+.36),.036,.01,"#b98f5c") for s in(-1,1)],tex="wood",tris=260);m.add([W((0,hy-.2,hz-.13),(0,hy-.24,hz-.24),(0,hy-.2,hz-.3),.04,.008,"#fffaf0")],tex="fur",tris=80)
an("goat",c="#e6dccb",belly="#fffaf0",ears="side",tail="puff",nose="#7a5a52",ex=goatx,iris="#c2a02a")
def catx(m,hy,hz,hr):m.groups[0]["ps"]+=[paint(T((0,y,.42),.25,.022,rt=(90,0,0)),.02,col="#d9772e") for y in(-.05,.1,.25)];m.groups[1]["ps"]+=[paint(C((x,hy-.05,hz+.12),(x*.8,hy+.05,hz+.2),.014,.01),.012,col="#d9772e") for x in(-.05,0,.05)];m.add([C((s*.08,hy-.2,hz-.07+z),(s*.24,hy-.19,hz-.06+z*2),.005,.002,"#fff8ee") for s in(-1,1) for z in(-.012,.012)],k=.001,tris=80)
an("cat",c="#f4a050",belly="#fff0dc",ears="point",tail="long",hoof=None,nose="#ff8fa0",ex=catx,iris="#5fae4a",br=(.2,.3,.2),bz=.38,hz=.68)
an("mouse",c="#aab0c0",belly="#e8ebf2",ears="round",tail="long",hoof=None,nose="#ff8fa0",br=(.23,.28,.24),bz=.3,hz=.5,hr=(.2,.19,.18),sn_=(.09,.11,.08),es=.06,ex=lambda m,hy,hz,hr:m.add([E((s*.18,hy+.05,hz+.2),(.14,.04,.14),"#aab0c0") for s in(-1,1)]+[paint(E((s*.18,hy+.0,hz+.2),(.095,.04,.095)),.015,-.01,"#ffb3bd") for s in(-1,1)],tex="fur",tris=300))
def dogx(m,hy,hz,hr):m.groups[0]["ps"]+=[paint(E((0,-.16,.42),(.17,.16,.22)),.04,col="#fffaf0")];m.groups[1]["ps"]+=[paint(E((0,hy-.16,hz+.04),(.05,.12,.2)),.03,col="#fffaf0")];m.add([T((0,hy+.14,hz-.2),.14,.03,"#e8453f",(35,0,0))],tris=200);m.add([W((-.03,hy-.25,hz-.13),(0,hy-.3,hz-.17),(.0,hy-.27,hz-.22),.03,.03,"#ff7f95")],tris=60)
an("dog",c="#4d423e",belly="#fffaf0",snc="#fffaf0",ears="flop",tail="bush",hoof=None,nose="#1f1a1c",ex=dogx,iris="#5fa8d8",amp=1.4)
an("fox",c="#ee7f35",belly="#fff3e2",snc="#fffaf0",leg="#4a332c",ears="point",tail="bush",hoof=None,nose="#231c1e",iris="#5fae4a",br=(.2,.31,.2),bz=.4,sn_=(.085,.13,.07))
def mane(c2,uni=False):
    def f(m,hy,hz,hr):
        m.add([W((0,hy+.08+i*.055,hz+.2-i*.07),(.1*(-1)**i,hy+.2+i*.05,hz+.22-i*.07),(.12*(-1)**i,hy+.2+i*.06,hz+.02-i*.07),.06,.02,c2 if not uni else ("#ff8fd0","#a98cf0","#7fd6f0")[i%3]) for i in range(7)]+[W((0,hy-.02,hz+.2),(.05,hy-.16,hz+.2),(.03,hy-.19,hz+.08),.05,.015,c2 if not uni else "#ff8fd0")],tex="fur",k=.03,rough=.6,tris=700);m.add([W((0,.38,.5),(0,.62,.5),(.03,.6,.12),.06,.06,c2 if not uni else "#a98cf0")],tex="fur",rough=.6,tris=200)
        if uni:m.add([C((0,hy-.08,hz+.16),(0,hy-.16,hz+.46),.045,.006,"#ffe27a")]+[dent(T((0,hy-.08-.08*t,hz+.16+.3*t),.044*(1-t)+.004,.006,rt=(15,12,0)),-.008,.01) for t in(.15,.35,.55,.75)],metal=.4,rough=.2,tris=160)
    return f
hq=dict(bz=.52,br=(.22,.36,.22),hz=.9,hy=-.4,hr=(.15,.16,.18),sn_=(.105,.15,.1),es=.055,ex_=.095,tail=None,ears="point",nose=None)
an("horse",c="#a96c42",belly="#c98f62",snc="#6b4430",ex=mane("#3a2822"),**hq);an("pony",c="#fdf3ff",belly="#ffffff",snc="#ffd9ec",hoof="#c9a2e8",iris="#8a4fd0",ex=mane("",True),**hq)
an("rabbit",c="#ece2d4",belly="#ffffff",ears="long",tail="puff",hoof=None,nose="#ff8fa0",br=(.22,.27,.24),bz=.32,hz=.6,hy=-.24,sn_=(.09,.07,.075),iris="#7a3f4a")
def hedg(m,hy,hz,hr):m.add([C((cs(a)*sn(p)*.2,.1+cs(p)*-.0+sn(a)*sn(p)*.26,.36+cs(p)*.2),(cs(a)*sn(p)*.36,.16+sn(a)*sn(p)*.42,.38+cs(p)*.38),.04,.004,"#6b4a36") for p in(.25,.7,1.1,1.5) for a in[i*2*PI/max(3,int(15*sn(p)))+p for i in range(max(3,int(15*sn(p))))] if not(sn(a)*sn(p)<-.62)],tex="wood",k=.012,tris=1700,res=110)
an("hedge",c="#d9b48f",belly="#f3dcc0",ears="round",tail=None,hoof=None,nose="#2a2022",br=(.25,.3,.24),bz=.28,hz=.4,hy=-.28,hr=(.17,.17,.15),sn_=(.07,.12,.065),ex=hedg)
def molex(m,hy,hz,hr):m.add([W((s*.2+i*.03,-.24,.16),(s*.2+i*.03,-.34,.17),(s*.2+i*.035,-.4,.08),.02,.004,"#fff3dc") for s in(-1,1) for i in(-1,0,1)],k=.001,tris=200);m.add([E((s*.2,-.2,.17),(.09,.1,.06),"#ff9db3") for s in(-1,1)],tex="skin",tris=160);m.add([E((0,hy-.26,hz-.07),(.05,.04,.045),"#ff7f9f")],rough=.2,tris=100)
an("mole",c="#6d6272",belly="#8f8496",ears=None,tail=None,hoof=None,nose=None,br=(.27,.3,.28),bz=.3,hz=.48,hy=-.2,hr=(.19,.19,.18),sn_=(.09,.13,.08),es=.042,ex=molex)
def bird(n,c,belly=None,beak="#ff9d2e",bk="small",wing=None,crest=None,neck=0,legs="#f0902e",iris="#3a2416",tail=True,ex=None,sz=1,es=.062):
    def g():
        m=nm("a_"+n,1);be=belly or c;w=wing or c;hz=.62+neck;hy=-.12-neck*.18;b=[E((0,.06,.34),(.25,.3,.25),c),E((0,hy,hz),(.18,.175,.175),c),paint(E((0,-.18,.3),(.2,.2,.22)),.05,col=be)]+([W((0,-.08,.42),(0,-.02+.0,.6+neck*.4),(0,hy,hz),.12,.1,c)] if neck else [])
        if tail:b+=[W((x,.28,.4),(x*1.6,.44,.5),(x*2.4,.5,.62),.06,.025,w,k=.03) for x in(-.05,0,.05)]
        b+=[paint(E((s*.13,hy-.13,hz-.05),(.04,.06,.026)),.04,col="#ff9f92") for s in(-1,1)];m.add(b,"paint","fur",.1,.85,tris=1100,amp=.7,cm=.8);m.add([E((s*.245,.08,.36),(.05,.2,.14),w,(18,0,0)) for s in(-1,1)]+[dent(W((s*.3,.0+i*.09,.42),(s*.31,.1+i*.07,.36),(s*.29,.14+i*.06,.26),.008,.006),-.012,.014) for s in(-1,1) for i in range(3)],"paint","fur",.02,.85,tris=360,amp=.6)
        if bk=="small":m.add([C((0,hy-.15,hz-.01),(0,hy-.27,hz-.035),.045,.008,beak)],rough=.35,tris=90)
        if bk=="flat":m.add([W((0,hy-.14,hz-.03),(0,hy-.24,hz-.02),(0,hy-.31,hz-.045),.045,.045,beak),E((0,hy-.29,hz-.05),(.075,.06,.022),beak)],rough=.35,tris=180)
        if bk=="long":m.add([C((0,hy-.14,hz-.01),(0,hy-.52,hz-.12),.045,.008,beak)],rough=.35,tris=100)
        for s in(-1,1) if es>.001 else ():m.eye(s*.085,hy-.115,hz+.045,es,iris,"t",look=(-s*.06,0),ir=.76,dep=.6)
        if crest:m.add([E((0,hy-.06+i*.07,hz+.19-abs(i-.6)*.03),(.03,.05,.065),crest,k=.02) for i in(0,1,2)]+[E((0,hy-.17,hz-.1),(.03,.03,.05),crest)],tex="skin",rough=.5,tris=200)
        if legs:m.add([q for s in(-1,1) for q in[C((s*.1,.05,.14),(s*.1,.02,.03),.025,.022,legs)]+[C((s*.1,.02,.025),(s*.1+a,-.1,.02),.022,.014,legs) for a in(-.05,0,.05)]],k=.015,rough=.5,tris=260)
        if ex:ex(m,hy,hz)
        return m
    g.__name__="a_"+n;R[g.__name__]=g
bird("hen","#fbf6ec",crest="#e8392f",wing="#e9dfcc");bird("duck","#ffd63d",bk="flat",wing="#f2bf24");bird("crow","#454a60",belly="#5a607a",wing="#333748",beak="#2a2c38",legs="#2a2c38",iris="#c2872a")
bird("owl","#8f78bb",belly="#e2d8f2",wing="#6f5a9c",es=.0001,tail=False,ex=lambda m,hy,hz:(m.add([E((s*.085,hy-.1,hz+.02),(.1,.07,.1),"#f3ecff") for s in(-1,1)],k=.01,tex="fur",tris=200),[m.eye(s*.085,hy-.14,hz+.03,.075,"#e0a020","t",ir=.8) for s in(-1,1)],m.add([C((s*.11,hy,hz+.12),(s*.18,hy-.02,hz+.28),.05,.008,"#6f5a9c") for s in(-1,1)],k=.001,tex="fur",tris=100)))
bird("swan","#ffffff",neck=.32,bk="flat",beak="#ff8a3d",wing="#eef2f8",ex=lambda m,hy,hz:m.add([E((0,hy-.17,hz+.0),(.045,.03,.03),"#2a2630")],tris=50));bird("stork","#ffffff",neck=.34,bk="long",beak="#ff6f4d",wing="#3a3f52",legs="#ff6f4d")
def frogm():
    m=nm("a_frog",1);G="#7cc95a";m.add([E((0,.06,.26),(.29,.29,.22),G),E((0,-.1,.4),(.27,.22,.17),G),paint(E((0,-.24,.22),(.2,.16,.16)),.04,col="#e4f6c0")]+both([E((-.15,-.12,.57),(.1,.1,.1),G,k=.04),E((-.28,.1,.14),(.11,.2,.13),G),C((-.18,-.2,.2),(-.22,-.3,.04),.055,.05,G),E((-.24,-.36,.03),(.09,.08,.03),G),E((-.36,-.04,.03),(.12,.09,.03),G),paint(E((-.2,-.29,.38),(.045,.05,.028)),.04,col="#ff9f92")])+[dent(W((-.17,-.29,.4),(0,-.38,.3),(.17,-.29,.4),.006,.006),-.012,.012)],tex="skin",rough=.3,k=.07,tris=1300,amp=2)
    for s in(-1,1):m.eye(s*.15,-.18,.59,.08,"#d9962a","t",ir=.75)
    return m
R["a_frog"]=frogm
def beem(n,c,k,glow):
    def g():
        m=nm("a_"+n,1);m.add([E((0,.18,.4),(.2,.28,.2),c)]+[paint(T((0,.18+d,.4),.19,.035,rt=(90,0,0)),.01,.004,k) for d in(-.08,.06,.2)]+([paint(E((0,.44,.38),(.16,.12,.16)),.04,col=glow)] if glow else []),tex="fur",amp=.8,tris=520);m.add([E((0,-.16,.46),(.2,.19,.19),c if not glow else k)]+[paint(E((s*.13,-.32,.4),(.04,.05,.026)),.04,col="#ff9f92") for s in(-1,1)],tex="fur",amp=.6,tris=420)
        for s in(-1,1):m.eye(s*.085,-.29,.49,.066,"#3a2416","t",ir=.76)
        m.add([W((s*.06,-.18,.62),(s*.08,-.26,.76),(s*.17,-.34,.74),.013,.01,"#33262e") for s in(-1,1)]+[E((s*.175,-.345,.74),.028,"#33262e") for s in(-1,1)]+[C((s*.12,y,.26),(s*.17,y,.12),.018,.012,"#33262e") for s in(-1,1) for y in(-.05,.08,.2)],k=.005,tris=300);m.add([E((s*.24,.12,.66),(.2,.12,.02),"#eaf7ff",(0,-s*32,s*18)) for s in(-1,1)]+[E((s*.2,.28,.6),(.14,.09,.018),"#eaf7ff",(0,-s*26,s*38)) for s in(-1,1)],k=.002,rough=.1,tris=200);return m
    g.__name__="a_"+n;R[g.__name__]=g
beem("bee","#ffc83a","#33262e",None);beem("moth","#8a6f5c","#4a3a4a","#fff27a")
def snl():
    m=nm("a_snail",1);S_="#f4cfa2";m.add([W((0,-.3,.09),(0,.05,.05),(0,.44,.03),.11,.03,S_),W((0,-.26,.12),(0,-.4,.14),(0,-.38,.34),.1,.12,S_)]+[W((s*.05,-.37,.42),(s*.07,-.39,.52),(s*.1,-.42,.6),.026,.022,S_) for s in(-1,1)]+[paint(E((s*.08,-.48,.33),(.035,.04,.02)),.03,col="#ff9f92") for s in(-1,1)],tex="skin",rough=.35,tris=700);m.add([E((0,.1,.36),(.17,.28,.28),"#c79ae6")]+[dent(W((s*.17,.1+cs(a)*r,.36+sn(a)*r),(s*.17,.1+cs(a+.4)*r*.97,.36+sn(a+.4)*r*.97),(s*.17,.1+cs(a+.8)*r*.93,.36+sn(a+.8)*r*.93),.014,.014),-.02,.024) for s in(-1,1) for a,r in[(i*.8,.23*math.exp(-i*.1)) for i in range(16)]],rough=.2,tris=520)
    for s in(-1,1):m.eye(s*.1,-.425,.62,.066,"#2f7a4a","t",ir=.7,dep=.8)
    return m
R["a_snail"]=snl
# dice
def die(k):
    def g():
        m=nm("die%d"%k,1,256);P_={1:[(0,0)],2:[(-1,-1),(1,1)],3:[(-1,-1),(0,0),(1,1)],4:[(-1,-1),(1,1),(-1,1),(1,-1)],5:[(-1,-1),(1,1),(-1,1),(1,-1),(0,0)],6:[(-1,-1),(1,1),(-1,1),(1,-1),(-1,0),(1,0)]}[k];r=.15 if k==1 else .1;m.add([B((0,0,0),(1,1,1),"#ffffff",.2)]+[dent(E((x*.25,y*.25,.52),(r,r,.08)),-.05,.03) for x,y in P_],"tint","clay",.02,.22,tris=1500,amp=.3,cm=.5);m.add([Y((x*.25,y*.25,.40),(x*.25,y*.25,.482),r*.95,r*.95,"#d9483b" if k==1 else "#3d2f26",.004) for x,y in P_],k=.001,rough=.4,tris=170*len(P_),hide=False);return m
    g.__name__="die%d"%k;R[g.__name__]=g
for k in range(1,7):die(k)
# ---- Glowmoth
@model
def g_moth():
    m=Model("g_moth",1,512,rigid=True);m.bone("t",(0,0,0)).bone("wL",(-.06,.06,.1),"t").bone("wR",(.06,.06,.1),"t")
    m.add([E((0,.1,-.16),(.13,.13,.2),"#6b5444"),paint(T((0,.1,-.2),.13,.02),.012,col="#8f7460"),paint(T((0,.1,-.28),.1,.02),.012,col="#8f7460")],tex="fur",tris=360,bone="t");m.add([E((0,0,.13),(.2,.19,.18),"#fdf5e6"),paint(E((-.13,-.14,.07),(.035,.05,.02)),.035,col="#ffb09a"),paint(E((.13,-.14,.07),(.035,.05,.02)),.035,col="#ffb09a")],tex="fur",amp=.7,tris=420,bone="t");m.add([E((cs(a)*.12,.03+sn(a)*.1,-.04+.01*(i%2)),.075,"#fffaf0",k=.03) for i,a in enumerate([j*PI/5 for j in range(10)])],tex="fur",amp=2,tris=420,bone="t")
    for s in(-1,1):m.eye(s*.085,-.135,.15,.072,"#3a2a5a","t",look=(-s*.05,0),ir=.8,rx=.85)
    m.add([q for s in(-1,1) for q in[W((s*.06,-.02,.29),(s*.08,-.08,.46),(s*.2,-.12,.5),.014,.01,"#6b5444")]+[C((s*(.07+.03*i),-.05-.02*i,.38+.03*i),(s*(.02+.03*i),-.08-.02*i,.42+.03*i),.008,.004,"#6b5444") for i in range(4)]],k=.004,tris=300,bone="t");m.add([E((s*.21,-.125,.5),.035,"#ffffff") for s in(-1,1)],"tip",k=.001,rough=.3,tris=80,bone="t")
    for s,b in((-1,"wL"),(1,"wR")):
        m.add([E((s*.36,.1,.26),(.32,.028,.24),"#ffffff",(0,-s*24,0)),E((s*.3,.12,-.12),(.23,.026,.19),"#ffffff",(0,s*20,0))]+[dent(C((s*.06,.07,.08),(s*x,.07,z),.007,.005),-.008,.01) for x,z in((.6,.42),(.64,.24),(.5,.08),(.45,-.2),(.28,-.28))]+[paint(E((s*.36,.1,.26),(.27,.2,.19),rt=(0,-s*24,0)),.08,col="#f0f0f0")][:0],"wing","fur",.05,.85,tris=420,bone=b,amp=.5);m.add([E((s*.42,.09,.28),(.1,.04,.1),"#ffffff"),E((s*.33,.11,-.13),(.065,.038,.065),"#ffffff")],"tip","fur",.002,.8,tris=160,bone=b)
        m.add([E((s*.42,.085,.28),(.045,.045,.045),"#5a4636")],tris=60,bone=b)
    return m
@model
def g_crawl():
    m=nm("g_crawl",1);c="#5a4c94";m.add([E((0,.06,.24),(.3,.36,.26),c),Z((0,0,.13),(0,0,-1),k=.03),dent(C((0,-.25,.45),(0,.4,.35),.008,.008),-.02,.02)]+[paint(E(p,r),.02,.01,"#a88cf0") for p,r in(((-.17,.0,.42),.06),((.17,.0,.42),.06),((-.17,.2,.38),.05),((.17,.2,.38),.05))],rough=.25,tex="skin",tris=600);m.add([E((0,-.33,.2),(.18,.16,.16),"#3d3466")],rough=.35,tris=300)
    for s in(-1,1):m.eye(s*.085,-.42,.25,.066,"#ffb52e","t",ir=.75)
    m.add([W((s*.2,y,.16),(s*.42,y,.2),(s*.44,y-.04,.0),.03,.018,"#2c2648") for s in(-1,1) for y in(-.12,.08,.26)]+[W((s*.05,-.42,.3),(s*.1,-.54,.44),(s*.2,-.6,.4),.014,.01,"#2c2648") for s in(-1,1)],k=.005,tris=400);return m
@model
def g_fly():
    m=Model("g_fly",1,512,rigid=True);m.bone("t",(0,0,0)).bone("wL",(-.08,.05,.14),"t").bone("wR",(.08,.05,.14),"t");m.add([E((0,.1,0),(.2,.28,.2),"#5a4c94")]+[paint(T((0,.12+d,0),.19,.03,rt=(90,0,0)),.012,.005,"#ff7f9f") for d in(0,.13)],tex="fur",tris=420,bone="t");m.add([C((0,.34,-.03),(0,.52,-.1),.04,.004,"#ff5f7a")],rough=.3,tris=60,bone="t");m.add([E((0,-.16,.04),(.17,.16,.16),"#3d3466")],tex="fur",tris=300,bone="t")
    for s in(-1,1):m.eye(s*.08,-.26,.08,.07,"#ffb52e","t",ir=.75);m.add([W((s*.13,-.26,.16),(s*.07,-.32,.16),(s*.02,-.31,.12),.014,.012,"#1f1a33")],tris=60,bone="t");m.add([E((s*.3,.08,.24),(.26,.1,.018),"#cfd0ff",(0,-s*28,s*16))],rough=.15,tris=80,bone="wL" if s<0 else "wR")
    return m
def snuff(n,c,sp,crown):
    m=nm(n,1.6,1024);m.add([E((0,.12,.62),(.62,.72,.6),c),Z((0,0,.3),(0,0,-1),k=.06),dent(C((0,-.5,1.0),(0,.8,.9),.014,.014),-.04,.04)]+[paint(E(p,r),.03,.015,sp) for p,r in(((-.35,-.1,1.02),.12),((.35,-.1,1.02),.12),((-.42,.35,.9),.1),((.42,.35,.9),.1),((-.55,.1,.7),.08),((.55,.1,.7),.08))]+[dent(E((cs(i*2.4)*.4,.12+sn(i*2.4)*.45,1.1),(.05,.05,.05)),.02,.04) for i in range(9)],tex="skin",rough=.3,tris=1300,amp=2);m.add([E((0,-.62,.52),(.36,.3,.32),"#2c2648")],rough=.35,tris=500)
    for s in(-1,1):m.eye(s*.17,-.82,.62,.13,"#ff8f2e","t",look=(-s*.1,-.05),ir=.7)
    m.add([W((s*.3,-.82,.8),(s*.17,-.92,.78),(s*.03,-.9,.68),.04,.035,"#1a1630") for s in(-1,1)],tris=160);m.add([W((s*.12,-.84,.36),(s*.34,-1.08,.34),(s*.1,-1.2,.42),.07,.012,"#efe2c8") for s in(-1,1)]+[W((0,-.78,.82),(0,-1.0,1.1),(0,-1.06,1.42),.09,.012,"#efe2c8")],tex="wood",rough=.4,tris=420);m.add([W((s*.4,y,.38),(s*.86,y,.5),(s*.88,y-.08,.02),.08,.045,"#1f1a33") for s in(-1,1) for y in(-.25,.15,.55)],k=.005,rough=.5,tris=500)
    if crown:m.add([Y((0,-.35,1.16),(0,-.35,1.3),.24,.26,"#ffcf3f",.02),cut(Y((0,-.35,1.24),(0,-.35,1.4),.2,.23),.01)]+[C((cs(a)*.24,-.35+sn(a)*.24,1.28),(cs(a)*.27,-.35+sn(a)*.27,1.48),.05,.012,"#ffcf3f") for a in[i*PI/3 for i in range(6)]],k=.03,metal=.9,rough=.2,tris=700)
    return m
@model
def g_b1():return snuff("g_b1","#6a4fa8","#c79bff",True)
@model
def g_b2():return snuff("g_b2","#36406e","#8ff0ff",False)
def lampm(n,on):
    m=nm(n,1.4);W_="#4a4058";m.add([Y((0,0,0),(0,0,.1),.24,.2,W_,.03),C((0,0,.08),(0,0,1.2),.05,.045,W_),T((0,0,.35),.055,.025,W_),T((0,0,1.0),.055,.025,W_),W((0,0,1.15),(.0,-.0,1.25),(.0,0,1.3),.05,.05,W_),Y((0,0,1.27),(0,0,1.33),.2,.22,W_,.02),Y((0,0,1.78),(0,0,2.04),.3,.05,W_,.02),E((0,0,2.08),.05,W_)]+[C((cs(a)*.19,sn(a)*.19,1.3),(cs(a)*.23,sn(a)*.23,1.8),.018,.018,W_) for a in[i*PI/2+.785 for i in range(4)]],k=.02,metal=.55,rough=.45,tris=900);m.add([Y((0,0,1.33),(0,0,1.78),.16,.2,"#ffd98a" if on else "#57607a",.03)]+([paint(E((0,-.16,1.52),(.07,.1,.14)),.06,col="#fff8d8"),paint(E((0,.16,1.52),(.07,.1,.14)),.06,col="#fff8d8")] if on else []),rough=.1,tris=160);return m
@model
def g_lamp0():return lampm("g_lamp0",0)
@model
def g_lamp1():return lampm("g_lamp1",1)
@model
def g_shroom():m=nm("g_shroom",.8);m.add([W((0,0,0),(.03,0,.2),(0,0,.42),.13,.1,"#f7ebd4")],tex="clay",tris=140);m.add([E((0,0,.42),(.56,.5,.34),"#ff5f72"),Z((0,0,.36),(0,0,-1),k=.06)]+[paint(E((cs(a)*r,sn(a)*r*.9,.42+.3*math.sqrt(max(0,1-(r/.56)**2))),(.09,.09,.06)),.014,.01,"#fff6ea") for a,r in((0,0),(.4,.34),(1.6,.36),(2.8,.34),(3.9,.36),(5.1,.34))],rough=.3,tex="skin",tris=420);return m
@model
def g_thorn():
    m=nm("g_thorn",.9);m.add([W((x,.0,-.05),(x*1.3,-.04*(-1)**i,h*.5),(x*1.15+.03*(-1)**i,0,h),.1,.008,"#a8355c") for i,(x,h) in enumerate(((-.36,.62),(-.13,.85),(.12,.7),(.36,.9)))]+[W((x,0,.2),(x+.12*s,-.03,.24),(x+.17*s,-.04,.34),.035,.004,"#d9557a") for x,s in((-.36,1),(-.13,-1),(.12,1),(.36,-1))]+[E((x,.02,.0),(.16,.12,.1),"#7a2748") for x in(-.4,-.13,.13,.4)],tex="wood",k=.03,rough=.5,tris=700);return m
if __name__=="__main__":run(sys.argv[1:])
