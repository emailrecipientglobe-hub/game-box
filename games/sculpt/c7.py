from clay import *
cs,sn,PI=math.cos,math.sin,math.pi
# ---- the Puddle Jumpers: raincoat, wellies, and an animal inside
def jumper(name,F,F2,head,tail=None,tex="fur",hand=None):
    hand=hand or F;m=Model("pj_"+name,1.0);m.bone("body",(0,0,.36)).bone("head",(0,0,.74),"body")
    for s,a in((-1,"L"),(1,"R")):m.bone("arm"+a,(s*.17,0,.66),"body")
    for s,a in((-1,"L"),(1,"R")):m.bone("leg"+a,(s*.095,0,.34),"body")
    if tail:m.bone("tail",tail[0],"body")
    m.add([C((s*.095,0,.38),(s*.1,0,.2),.075,.066,F,bone="leg"+a) for s,a in((-1,"L"),(1,"R"))],"paint",tex,.02,.85,tris=240)
    ct=[Y((0,0,.31),(0,0,.66),.255,.15,"#ffffff",.03,bone="body"),E((0,0,.64),(.165,.14,.12),"#ffffff",bone="body")]
    sl=[C((-.15,0,.67),(-.27,-.02,.53),.068,.08,"#ffffff",bone="armL")]
    m.add(ct+both(sl)+[dent(C((0,-.3,.3),(0,-.16,.7),.006,.006),-.012,.012),dent(T((0,0,.335),.25,.008),-.008,.01)]+both([dent(B((-.13,-.21,.42),(.1,.1,.012),r=.004,rt=(-15,0,0)),-.01,.01)]),"tint","skin",.05,.3,tris=1500,res=110,amp=2.4)
    m.add([T((0,.0,.74),.125,.045,"#ffffff",rt=(-8,0,0)),E((0,.13,.72),(.13,.08,.09),"#ffffff")],"tint","skin",.03,.32,bone="body",tris=420)
    m.add([C((.0,-.205+.0*i,.44+i*.085),(.0,-.235+.028*i,.445+i*.085),.022,.022,"#ffd23f") for i in range(3)],k=.001,metal=.7,rough=.25,bone="body",tris=200)
    m.add(both([C((-.268,-.02,.535),(-.29,-.035,.49),.045,.045,hand,bone="armL"),E((-.298,-.045,.46),(.052,.048,.056),hand,bone="armL"),C((-.275,-.07,.475),(-.262,-.095,.45),.022,.018,hand,bone="armL",k=.02)]),"paint",tex,.02,.8,tris=420)
    for s,a in((-1,"L"),(1,"R")):x=s*.1;m.add([E((x,-.045,.062),(.082,.125,.068),"#ffffff"),C((x,.0,.08),(x,.0,.21),.076,.088,"#ffffff"),cut(E((x,.0,.24),(.072,.072,.055)),.008),dent(T((x,.0,.205),.088,.012),.008,.008)],"tint2","skin",.05,.16,bone="leg"+a,tris=520);m.add([E((x,-.045,.026),(.09,.134,.03),"#fff6e4"),Z((x,0,.03),(0,0,1),k=.004),Z((x,0,0),(0,0,-1),k=.004)],rough=.7,bone="leg"+a,tris=160)
    head(m,F,F2);
    if tail:m.add(tail[1],"paint",tex,.05,.9,bone="tail",tris=520,amp=1.4)
    m.lotris=0;return m
H=.95
def face(m,x,y,z,r,iris,nose=None,ny=0,nz=0,nr=(.034,.026,.026),mouth=True,look=.07):
    for s in(-1,1):m.eye(s*x,y,z,r,iris,look=(-s*look,-.02),ir=.8,dep=.62,rx=.86)
    if nose:m.add([E((0,ny,nz),nr,nose)],rough=.18,bone="head",tris=120)
    if mouth:m.add([W((-.04,ny+.028,nz-.05),(0,ny+.004,nz-.075),(.04,ny+.028,nz-.05),.0065,.0065,"#5a2a30")],rough=.5,bone="head",tris=80,ao=0)
def frogH(m,F,F2):
    m.add([E((0,0,H-.02),(.24,.2,.17),F),E((0,-.05,H-.08),(.225,.17,.11),F)]+both([E((-.125,-.05,H+.15),(.088,.088,.088),F,k=.04),paint(E((-.175,-.17,H-.05),(.045,.05,.026)),.045,col="#ff9f92")])+[paint(E((0,-.1,H-.17),(.2,.2,.08)),.03,col=F2),dent(W((-.17,-.16,H-.05),(0,-.29,H-.13),(.17,-.16,H-.05),.006,.006),-.012,.011),dent(E((-.03,-.215,H+.0),(.01,.02,.012)),-.01,.01),dent(E((.03,-.215,H+.0),(.01,.02,.012)),-.01,.01)],"paint","skin",.06,.32,bone="head",tris=1300,amp=2)
    for s in(-1,1):m.eye(s*.122,-.095,H+.165,.074,"#e08a1e",look=(-s*.06,0),ir=.78)
def ears(kind,F,I="#ffb3ac"):
    if kind=="round":return both([E((-.15,.02,H+.16),(.07,.04,.07),F,k=.03),paint(E((-.15,-.02,H+.16),(.042,.04,.042)),.012,-.008,I)])
    if kind=="point":return both([C((-.11,.02,H+.1),(-.165,.03,H+.29),.075,.014,F,k=.03),paint(C((-.115,-.035,H+.14),(-.16,-.01,H+.26),.036,.01),.012,-.006,I)])
    if kind=="tiny":return both([E((-.17,.01,H+.1),(.045,.03,.045),F,k=.03)])
def badgerH(m,F,F2):
    m.add([E((0,0,H),(.205,.19,.185),"#fbf7ee"),E((0,-.17,H-.05),(.095,.12,.08),"#fbf7ee",k=.06)]+ears("round","#3a3a44")+both([paint(W((-.05,-.24,H+.0),(-.1,-.2,H+.12),(-.13,.12,H+.17),.05,.075),.018,col="#3a3a44"),paint(E((-.125,-.17,H-.065),(.035,.05,.022)),.04,col="#ff9f92")])+[paint(E((0,.2,H),(.25,.13,.25)),.05,col="#8b8d98")],"paint","fur",.05,.88,bone="head",tris=1500,amp=.8);face(m,.085,-.135,H+.045,.056,"#4a2f1c","#2a2228",-.285,H-.025)
def otterH(m,F,F2):
    m.add([E((0,0,H),(.21,.19,.18),F),E((0,-.12,H-.06),(.135,.11,.085),F2,k=.06)]+ears("tiny",F)+both([paint(E((-.135,-.16,H-.04),(.035,.05,.022)),.04,col="#ff9f92")])+[paint(E((0,-.12,H-.13),(.15,.14,.09)),.04,col=F2)],"paint","fur",.05,.85,bone="head",tris=1500,amp=.7);face(m,.08,-.14,H+.045,.056,"#3a2416","#2a2228",-.235,H-.03,(.04,.026,.03));m.add([C((s*.07,-.215,H-.07+z),(s*.2,-.2,H-.06+z*2),.005,.002,"#fff8ee") for s in(-1,1) for z in(-.012,.014)],k=.001,bone="head",tris=80,ao=0)
    m.add([T((s*.085,-.09,H+.165),.055,.018,"#3f8fe0",(60,0,s*10)) for s in(-1,1)]+[W((s*.13,-.06,H+.16),(s*.2,.02,H+.12),(s*.17,.13,H+.09),.012,.012,"#2b4a6a") for s in(-1,1)],k=.004,rough=.3,bone="head",tris=500);m.add([E((s*.085,-.095,H+.17),(.05,.05,.02),"#bfeeff",(60,0,0)) for s in(-1,1)],k=.001,rough=.05,bone="head",tris=120)
def squirH(m,F,F2):
    m.add([E((0,0,H),(.2,.185,.18),F),E((0,-.12,H-.06),(.1,.1,.075),F2,k=.05),E((-.1,-.1,H-.07),(.07,.07,.06),F2),E((.1,-.1,H-.07),(.07,.07,.06),F2)]+ears("point",F)+both([paint(E((-.135,-.16,H-.05),(.035,.05,.022)),.04,col="#ff9f92"),W((-.16,.03,H+.27),(-.18,.03,H+.35),(-.2,.05,H+.38),.022,.005,F2,k=.01)]),"paint","fur",.05,.88,bone="head",tris=1500,amp=.8);face(m,.082,-.135,H+.03,.06,"#2f7a4a","#5b2f2a",-.215,H-.03,(.028,.022,.022));m.add([B((s*.018,-.213,H-.095),(.03,.02,.04),"#fffdf0",.006) for s in(-1,1)],k=.001,rough=.25,bone="head",tris=60);m.add([E((.13,-.06,H+.17),(.04,.03,.04),"#ff8fc0")]+[E((.13+cs(a)*.045,-.075,H+.17+sn(a)*.045),(.03,.016,.03),"#ffffff") for a in[i*1.2566 for i in range(5)]],k=.002,bone="head",tris=240,ao=0)
def foxH(m,F,F2):
    m.add([E((0,0,H),(.205,.185,.175),F),E((0,-.18,H-.055),(.075,.13,.062),F2,k=.06),E((-.1,-.09,H-.07),(.08,.08,.065),F2),E((.1,-.09,H-.07),(.08,.08,.065),F2)]+ears("point",F)+both([paint(C((-.15,.03,H+.24),(-.17,.03,H+.32),.05,.03),.02,col="#3a2a2c"),paint(E((-.145,-.15,H-.045),(.03,.05,.02)),.04,col="#ff9f92")]),"paint","fur",.05,.88,bone="head",tris=1500,amp=.8);face(m,.085,-.135,H+.04,.056,"#c2872a","#2a2228",-.31,H-.035)
def hipH(m,F,F2):
    m.add([E((0,.01,H+.03),(.195,.18,.165),F),E((0,-.14,H-.07),(.185,.14,.115),F,k=.08)]+ears("tiny",F)+both([dent(E((-.06,-.265,H-.02),(.016,.02,.02)),-.02,.012),paint(E((-.15,-.17,H-.045),(.04,.05,.025)),.04,col="#ff9fb4")])+[dent(W((-.14,-.2,H-.1),(0,-.33,H-.15),(.14,-.2,H-.1),.006,.006),-.012,.01)],"paint","skin",.05,.42,bone="head",tris=1400,amp=2);face(m,.09,-.11,H+.1,.056,"#5a3a7a",mouth=False);m.add([B((s*.05,-.268,H-.135),(.035,.02,.035),"#fffdf0",.008) for s in(-1,1)],k=.001,rough=.25,bone="head",tris=60)
@model
def pj_pip():return jumper("pip","#74c852","#e6f7c4",frogH,None,"skin")
@model
def pj_mabel():return jumper("mabel","#8b8d98","#fbf7ee",badgerH,((0,.2,.42),[E((0,.3,.42),(.07,.1,.07),"#8b8d98")]))
@model
def pj_otto():return jumper("otto","#8a5f42","#f3dcc0",otterH,((0,.2,.36),[W((0,.2,.36),(0,.5,.2),(0,.72,.34),.085,.03,"#8a5f42")]))
@model
def pj_june():return jumper("june","#d8743a","#fff0dc",squirH,((0,.2,.4),[W((0,.2,.38),(0,.6,.3),(0,.46,.85),.07,.16,"#d8743a"),W((0,.46,.8),(0,.42,1.08),(0,.6,1.02),.15,.05,"#d8743a"),paint(W((0,.5,.6),(0,.42,.9),(0,.55,1.05),.06,.06),.05,col="#f3a86a")]))
@model
def pj_flint():return jumper("flint","#ee7f35","#fff6ea",foxH,((0,.2,.38),[W((0,.2,.38),(0,.55,.28),(0,.7,.6),.06,.12,"#ee7f35"),E((0,.72,.72),(.085,.085,.11),"#fff6ea")]),hand="#3a2a2c")
@model
def pj_hugo():return jumper("hugo","#a99ac8","#d8cfee",hipH,((0,.2,.42),[E((0,.27,.44),(.03,.05,.03),"#a99ac8")]),"skin")
# ---- trouble
@model
def pj_grum(): # a puddle that got up on the wrong side
    m=Model("pj_grum",.8,512);m.bone("body",(0,0,0))
    for s,a in((-1,"L"),(1,"R")):m.bone("leg"+a,(s*.12,0,.08),"body")
    c="#5a78c8";m.add([E((0,0,.26),(.3,.27,.24),c),W((0,.02,.42),(.0,.04,.62),(.12,.0,.66),.12,.02,c),E((0,0,.14),(.33,.3,.12),c),paint(E((-.12,-.16,.42),(.05,.06,.03)),.03,col="#c8d8ff"),paint(E((0,-.1,.08),(.3,.3,.1)),.08,col="#8fa8ea")],"mist","skin",.08,.1,bone="body",tris=900,amp=2)
    for s in(-1,1):m.eye(s*.095,-.205,.31,.072,"#ffb52e","body",look=(-s*.1,-.05),ir=.66)
    m.add([W((s*.19,-.215,.42),(s*.1,-.285,.4),(s*.025,-.27,.345),.026,.02,"#26345e") for s in(-1,1)]+[W((-.07,-.275,.165),(0,-.3,.21),(.07,-.275,.165),.014,.014,"#26345e")],bone="body",tris=240);[m.add([E((s*.13,-.05,.035),(.085,.12,.05),"#ff9d2e")],rough=.4,bone="leg"+a,tris=120) for s,a in((-1,"L"),(1,"R"))];return m
@model
def pj_roll(): # thistle ball
    m=Model("pj_roll",1,512,rigid=True);m.bone("t",(0,0,0));L_=[(cs(i*2.4)*math.sqrt(1-(1-2*(i+.5)/46)**2),sn(i*2.4)*math.sqrt(1-(1-2*(i+.5)/46)**2),1-2*(i+.5)/46) for i in range(46)];m.add([E((0,0,0),.36,"#5d8f4f")]+[dent(E(tuple(x*.36 for x in p),.05),.02,.04) for p in L_],tex="scale",tris=420);m.add([C(tuple(x*.34 for x in p),tuple(x*.5 for x in p),.035,.004,"#e6f0c0" if i%3 else "#c86fd0") for i,p in enumerate(L_)],k=.001,rough=.5,tris=1100);return m
@model
def pj_baron(): # Baron Drizzle, a storm cloud with a top hat
    m=Model("pj_baron",2.4);m.bone("body",(0,0,0)).bone("armL",(-1.0,-.2,.9),"body").bone("armR",(1.0,-.2,.9),"body");c="#6a7296"
    m.add([E((0,0,1.0),(.95,.75,.75),c)]+[E((x,y,z),r,c) for x,y,z,r in((-.8,.05,.75,.5),(.8,.05,.75,.5),(-.5,.1,1.45,.45),(.45,.1,1.5,.5),(0,.2,1.65,.48),(-1.15,.1,.65,.32),(1.15,.1,.65,.32),(-.4,-.1,.45,.42),(.4,-.1,.45,.42),(0,.4,.9,.6))]+[paint(E((0,0,.2),(1.6,1.2,.5)),.4,col="#444a6e"),paint(E((-.4,-.5,1.7),(.4,.4,.2)),.3,col="#9aa2c4")],"mist","clay",.18,.95,bone="body",tris=3000,amp=5,cm=1.4,res=110)
    for s in(-1,1):m.eye(s*.3,-.72,1.12,.23,"#ffd23f","body",look=(-s*.1,-.05),ir=.6)
    m.add([W((s*.62,-.72,1.5),(s*.32,-.95,1.45),(s*.07,-.9,1.24),.09,.07,"#2c304c") for s in(-1,1)],tex="fur",bone="body",tris=260);m.add([W((s*.03,-.86,.82),(s*.4,-1.0,.62),(s*.72,-.82,.9),.12,.03,"#f0f2fa") for s in(-1,1)],tex="fur",k=.03,bone="body",tris=600,amp=2);m.add([E((0,-.93,.93),(.14,.12,.12),"#e88a9a")],tex="skin",rough=.3,bone="body",tris=200)
    m.add([Y((0,.12,2.0),(0,.12,2.07),.68,.66,"#2b2f4a",.03),Y((0,.12,2.05),(.05,.14,2.75),.42,.48,"#2b2f4a",.05),dent(E((.05,.14,2.78),(.38,.38,.05)),-.05,.05)],tex="cloth",k=.04,rough=.7,bone="body",tris=700);m.add([Y((0,.12,2.12),(.01,.12,2.27),.45,.455,"#e8453f",.02)],tex="cloth",bone="body",tris=200);m.add([Y((0,-.36,2.2),(0,-.41,2.2),.13,.13,"#ffd23f",.03),dent(E((.04,-.42,2.24),.02),-.02,.015),dent(E((-.04,-.42,2.16),.02),-.02,.015)],metal=.8,rough=.2,bone="body",tris=200)
    for s,a in((-1,"L"),(1,"R")):m.add([E((s*1.35,-.4,.85),(.24,.24,.24),"#ffffff"),C((s*1.25,-.55,.98),(s*1.18,-.66,1.08),.08,.07,"#ffffff"),T((s*1.3,-.28,.86),.18,.05,"#ffffff",(70,0,s*20))]+[C((s*1.35+i*.1,-.55,.83),(s*1.35+i*.1,-.66,.76),.075,.07,"#ffffff") for i in(-1,0,1)],tex="cloth",k=.04,rough=.85,bone="arm"+a,tris=520)
    return m
# ---- things to find and use
def pr(n,sc=1,tex=512):m=Model("pj_"+n,sc,tex,rigid=True);m.bone("t",(0,0,0));return m
@model
def pj_button():
    m=pr("button",.8,256);m.add([Y((0,.06,0),(0,-.06,0),.36,.36,"#ffc628",.05),dent(Y((0,-.2,0),(0,-.02,0),.25,.25),-.03,.02),dent(Y((0,.02,0),(0,.2,0),.25,.25),-.03,.02)]+[cut(Y((x,-.2,z),(x,.2,z),.045,.045),.012) for x in(-.09,.09) for z in(-.09,.09)],metal=.75,rough=.18,k=.01,tris=620);return m
@model
def pj_drop():m=pr("drop",.5,128);m.add([E((0,0,-.03),(.13,.13,.13),"#4fb8ff"),C((0,0,.03),(0,0,.2),.095,.012,"#4fb8ff"),paint(E((-.05,-.1,.0),(.03,.04,.045)),.015,col="#ffffff")],rough=.06,k=.05,tris=150);return m
@model
def pj_lamp(): # the goal: a sun on a post
    m=pr("lamp",2.4);m.add([Y((0,0,0),(0,0,.16),.6,.52,"#b9b4a8",.05),Y((0,0,.14),(0,0,.26),.42,.38,"#cfcabd",.04)],tex="stone",amp=.4,tris=200);m.add([C((0,0,.2),(0,0,1.9),.09,.07,"#8a5a34")]+[dent(W((cs(i*.8)*.09,sn(i*.8)*.09,.4+i*.18),(cs(i*.8+.4)*.11,sn(i*.8+.4)*.11,.5+i*.18),(cs(i*.8+.8)*.09,sn(i*.8+.8)*.09,.58+i*.18),.02,.02),.015,.02) for i in range(8)],tex="wood",tris=300);return m
@model
def pj_sun():
    m=pr("sun",1.6);m.add([E((0,0,0),(.55,.5,.55),"#ffc93c"),paint(E((-.3,-.42,-.08),(.1,.12,.06)),.08,col="#ff8f5a"),paint(E((.3,-.42,-.08),(.1,.12,.06)),.08,col="#ff8f5a")],tex="skin",rough=.3,tris=700);m.add([C((cs(a)*.55,0,sn(a)*.55),(cs(a)*(.86 if i%2 else .74),0,sn(a)*(.86 if i%2 else .74)),.12,.03,"#ff9d2e") for i,a in enumerate([j*PI/6 for j in range(12)])],k=.02,tris=700)
    for s in(-1,1):m.eye(s*.18,-.42,.1,.11,"#8a4a1c","t",look=(-s*.06,0),ir=.78,rx=.85)
    m.add([W((-.12,-.47,-.13),(0,-.56,-.26),(.12,-.47,-.13),.022,.022,"#8a3f2a")],tris=100);return m
@model
def pj_brolly(): # checkpoint umbrella
    m=pr("brolly",1.6);m.add([C((0,0,0),(0,0,1.5),.035,.03,"#8a5a34")],tex="wood",tris=80);m.add([E((0,0,1.02),(.75,.75,.55),"#ffffff"),Z((0,0,1.2),(0,0,-1),k=.02),cut(E((0,0,.96),(.72,.72,.54)),.01)]+[cut(E((cs(a)*.78,sn(a)*.78,1.14),(.3,.3,.14)),.03) for a in[i*PI/4+PI/8 for i in range(8)]],"tint","cloth",rough=.5,tris=900,hide=False);m.add([E((0,0,1.58),.05,"#ffd23f")],metal=.7,rough=.2,tris=60);return m
@model
def pj_cushion(): # bouncy daisy
    m=pr("cushion",1.4);m.add([E((cs(a)*.42,sn(a)*.42,.16),(.24,.15,.1),"#ffffff",(0,-10,math.degrees(a))) for a in[i*PI/5 for i in range(10)]],"tint","cloth",k=.02,rough=.7,tris=900);m.add([E((0,0,.2),(.36,.36,.17),"#ffd23f"),dent(E((0,0,.36),(.05,.05,.04)),-.03,.05)],tex="knit",rough=.8,tris=420);m.add([C((0,0,0),(0,0,.14),.12,.2,"#5ba046")],tris=80);return m
@model
def pj_stalk(): # a leaf you can stand on
    m=pr("stalk",1.6);m.add([W((0,0,-2.4),(.2,.1,-1.2),(0,0,-.06),.12,.09,"#5ba046")]+[W((.08,.05,-1.0),(.4,.0,-.8),(.6,.0,-1.0),.05,.02,"#5ba046")],tex="skin",tris=260);m.add([Y((0,0,-.14),(0,0,0),.86,.95,"#74c852",.05),cut(C((.0,-.5,0),(.0,-1.4,0),.02,.2),.04)]+[dent(C((0,0,.0),(cs(a)*.9,sn(a)*.9,.0),.012,.02),-.02,.03) for a in[i*PI/5 for i in range(10)]]+[dent(T((0,0,.0),.93,.03),.03,.03)],tex="skin",rough=.35,tris=700,amp=3);return m
@model
def pj_cloud():m=pr("cloud",2);m.add([E((0,0,-.3),(1.0,.8,.3),"#ffffff")]+[E((x,y,z),r,"#ffffff") for x,y,z,r in((-.7,0,-.3,.36),(.7,.05,-.32,.36),(.2,-.45,-.32,.38),(-.25,.42,-.32,.4),(-.35,-.4,-.35,.34),(.45,.4,-.33,.34))]+[Z((0,0,-.02),(0,0,1),k=.12),paint(E((0,0,-.65),(1.4,1.2,.25)),.2,col="#c8d8f0")],tex="clay",amp=3,rough=.95,k=.14,tris=700);return m
@model
def pj_cog():m=pr("cog",3);m.add([Y((0,0,-.4),(0,0,0),1.7,1.7,"#e0a03a",.06),dent(T((0,0,0),1.15,.12),-.06,.05),dent(E((0,0,0),(.35,.35,.1)),.06,.05)]+[B((cs(a)*1.78,sn(a)*1.78,-.2),(.5,.46,.38),"#e0a03a",.05,(0,0,math.degrees(a)),k=.06) for a in[i*PI/6 for i in range(12)]],tex="metal",metal=.45,rough=.32,tris=1300);return m
@model
def pj_biscuit():m=pr("biscuit",1.6,256);m.add([Y((0,0,-.28),(0,0,0),.92,.95,"#d99a55",.08)]+[cut(E((cs(a)*1.0,sn(a)*1.0,-.14),(.1,.1,.4)),.05) for a in[i*PI/9 for i in range(18)]]+[dent(E((cs(a)*r,sn(a)*r,0),.05),-.05,.03) for r,n in((.3,4),(.62,8)) for a in[i*2*PI/n+r for i in range(n)]],tex="clay",amp=2.4,cm=2,rough=.9,tris=700);return m
@model
def pj_shop(): # button stall on the board
    m=pr("shop",2.4,1024);m.add([B((0,.1,.45),(1.8,1.0,.8),"#e8a15c",.05)]+[dent(B((x,0,.4),(.014,3,2),r=.003),-.014,.016) for x in(-.6,-.3,0,.3,.6)],tex="wood",tris=260);m.add([B((0,.05,.9),(2.0,1.2,.1),"#fff6e6",.04)],tex="wood",tris=80);m.add([C((s*.85,q,.9),(s*.85,q,2.0),.05,.05,"#fff6e6") for s in(-1,1) for q in(-.3,.5)],k=.001,tris=160)
    for i in range(8):m.add([B((-.98+i*.28,.05,2.1),(.28,1.5,.08),"#ff5f6d" if i%2 else "#ffffff",.03,(14,0,0)),E((-.98+i*.28,-.68,1.9),(.14,.04,.09),"#ff5f6d" if i%2 else "#ffffff")],tex="cloth",k=.02,tris=120)
    m.add([Y((0,-.42,.55),(0,-.5,.55),.3,.3,"#ffc628",.03)]+[cut(Y((x,-.7,.55+z),(x,0,.55+z),.04,.04),.01) for x in(-.08,.08) for z in(-.08,.08)],metal=.7,rough=.2,tris=420);return m
@model
def pj_duck(): # a lost duckling in a tiny sou'wester
    m=Model("pj_duck",.6,512);m.bone("body",(0,0,0)).bone("head",(0,-.04,.3),"body")
    for s,a in((-1,"L"),(1,"R")):m.bone("leg"+a,(s*.06,0,.1),"body")
    y="#ffd84a";m.add([E((0,.02,.2),(.16,.19,.14),y),C((0,.15,.24),(0,.25,.32),.06,.02,y)]+both([E((-.15,.03,.21),(.04,.11,.075),"#ffc935",(15,0,0),k=.02)]),"paint","fur",.05,.9,bone="body",tris=600,amp=1)
    m.add([E((0,-.07,.42),(.135,.13,.125),y)]+both([paint(E((-.09,-.16,.39),(.03,.04,.02)),.03,col="#ff9f7a")]),"paint","fur",.04,.9,bone="head",tris=520,amp=.8)
    m.add([E((0,-.22,.395),(.055,.07,.02),"#ff8f2e"),E((0,-.2,.375),(.04,.05,.016),"#e8701e")],bone="head",rough=.35,tris=140)
    for s in(-1,1):m.eye(s*.06,-.165,.45,.034,"#3a2416","head",look=(-s*.05,0),ir=.86)
    m.add([E((0,-.05,.5),(.14,.14,.09),"#ffffff"),Z((0,0,.485),(0,0,-1),k=.01),E((0,-.03,.49),(.2,.21,.022),"#ffffff"),C((0,.12,.485),(0,.22,.45),.09,.06,"#ffffff",k=.05)],"tint","skin",.03,.3,bone="head",tris=420)
    for s,a in((-1,"L"),(1,"R")):m.add([C((s*.06,0,.1),(s*.065,0,.03),.016,.016,"#ff8f2e"),E((s*.065,-.035,.015),(.045,.06,.014),"#ff8f2e")],rough=.4,bone="leg"+a,tris=110)
    m.lotris=0;return m
@model
def pj_crate(): # breakable parcel
    m=pr("crate",1);m.add([B((0,0,.5),(.96,.96,.96),"#d9a066",.05)]+[dent(B((x,0,.5),(.014,2,2),r=.003),-.014,.016) for x in(-.22,.22)],tex="wood",tris=200);m.add([B((0,0,.5),(.2,1.0,1.0),"#e8453f",.03),B((0,0,.5),(1.0,.2,1.0),"#e8453f",.03),E((-.16,0,1.04),(.16,.09,.07),"#e8453f",(0,20,0)),E((.16,0,1.04),(.16,.09,.07),"#e8453f",(0,-20,0)),E((0,0,1.02),(.07,.07,.06),"#e8453f")],tex="cloth",k=.01,tris=460);return m
if __name__=="__main__":run(sys.argv[1:])
