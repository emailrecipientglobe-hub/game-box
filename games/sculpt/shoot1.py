from shots import *
HU=["#e8624a","#3b8fd8","#f0b32e","#5fae5a","#8f6ad0","#2fae9f","#e87aa8"]
lan=[]
for i,c in enumerate(HU):
    d=lambda k:"#"+"".join("%02x"%int(int(c[j:j+2],16)*k) for j in(1,3,5))
    lan+=[(f"h{i}",dict(m="l_house",c=dict(tint=c),pitch=52,px=150,h=1.75,cy=.42,sh=.35)),(f"s{i}",dict(m="l_shop",c=dict(tint=c),pitch=52,px=300,h=3.1,cy=.5,sh=.35)),(f"c{i}",dict(m="l_car",c=dict(tint=c),pitch=90,px=96,h=1.05,cy=.2,sh=.3)),(f"p{i}",dict(m="l_carp",c=dict(tint=c),pitch=90,px=96,h=1.05,cy=.2,sh=.3))]
gm=dict(dir="../gb/games/models/")
lan+=[("oak",dict(m="s_oak",pitch=52,px=200,h=5.6,cy=2.4,sh=.3,**gm)),("tree",dict(m="s_tree",pitch=52,px=200,h=5.6,cy=2.4,sh=.3,**gm)),("pine",dict(m="s_pine",pitch=52,px=200,h=6.6,cy=2.9,sh=.3,**gm)),("bush",dict(m="s_bush",pitch=52,px=110,h=2,cy=.5,sh=.3,**gm)),("rock",dict(m="s_rock",pitch=52,px=120,h=1.7,cy=.25,sh=.3,**gm)),("rock2",dict(m="s_rock2",pitch=52,px=120,h=1.7,cy=.25,sh=.3,**gm)),("box",dict(m="f_box",pitch=48,px=64,h=.85,cy=0,sh=.3,gy=-.23,**gm))]
COL=dict(dig="#ff8a4c",stamp="#4f8df7",oven="#ff5f6d",join="#a56bff",split="#28c0a0",cross="#ffc23d")
bo=[]
for k,c in COL.items():bo.append((k,dict(m="b_"+k,c=dict(tint=c),pitch=72 if k in("stamp","oven") else 90,px=144,h=1.32,cy=.2,sh=.4)))
bo+=[("arrow",dict(m="b_split",pitch=90,px=8,h=1)),("drill",dict(m="b_drill",pitch=90,px=80,h=.62,cy=.3)),("press",dict(m="b_press",pitch=72,px=90,h=.7,cy=.42,sh=.3,gy=.2)),("arms",dict(m="b_arms",pitch=90,px=110,h=.86,cy=.35)),("hub",dict(m="b_hub",pitch=90,px=420,h=3.5,cy=.3,sh=.45))]
IT="copper sand rubber crystal gear lens wheel gem lamp cart goggles robot scope sub clock disco astro diver rocket".split()
P_=dict(gear=78,wheel=62,lens=70,goggles=20,cart=40,sub=35,sand=40)
bo+=[(i,dict(m="i_"+i,pitch=P_.get(i,25),yaw=-28 if i in("cart","sub","robot","astro","diver","clock","scope") else 0,px=120,h=1.12,cy=0,sh=0)) for i in IT]
AN="hen duck pig cow sheep cat mouse goat dog horse bee owl fox hedge rabbit frog snail crow swan bull pony moth mole stork".split()
SZ=dict(horse=1.55,pony=1.7,cow=1.35,bull=1.4,goat=1.4,swan=1.5,stork=1.5,rabbit=1.45,snail=1.0,hedge=1.05,mouse=1.15,mole=1.05,frog=1.0,hen=1.15,duck=1.1,crow=1.1,owl=1.15,bee=1.2,moth=1.2)
di=[("a_"+a,dict(m="a_"+a,yaw=-32,pitch=14,px=230,h=SZ.get(a,1.3),cy=SZ.get(a,1.3)*.41,sh=0)) for a in AN]
di+=[("barn",dict(m="l_barn",yaw=-24,pitch=9,px=360,h=4.7,cy=1.9,sh=0)),("fence",dict(m="l_fence",pitch=8,px=110,h=1.1,cy=.42,ar=1.65))]+[(n,dict(m="s_"+n,pitch=4,px=300,h=h,cy=h*.47,ar=.8,**gm)) for n,h in(("oak",5.8),("tree",5.6))]
for f,c in dict(n="#fffaf0",gold="#ffcf3f",sun="#ff9a3d",big="#7ed0ff",twin="#c59bff").items():
    for k in range(1,7):di.append((f"d{f}{k}",dict(m=f"die{k}",c=dict(tint=c),pitch=74,px=130,h=1.42,cy=0,sh=0)))
WG=[["#f3ead2","#ffd98a"],["#ff9a5c","#ffe08a"],["#6fd6e0","#d8fff4"],["#ff9ac4","#ffe3f0"],["#9ad86a","#f1ffc8"],["#a98cf0","#ffd23f"],["#4a5aa8","#9fe0ff"],["#ffd23f","#ff5f6d"]]
gl=[]
for i,(a,b) in enumerate(WG):
    for k in range(6):
        import math;w=math.sin(k/5*math.pi-math.pi/2)*.62-.08;gl.append((f"m{i}{k}",dict(m="g_moth",c=dict(wing=a,tip=b),yaw=-42,pitch=8,px=150 if i==0 else 120,h=1.5,cy=.05,pose=dict(wL=[0,.15,-w],wR=[0,-.15,w]))))
for k in(0,1):gl.append((f"fly{k}",dict(m="g_fly",yaw=-58,pitch=8,px=110,h=1.15,cy=.05,pose=dict(wL=[0,0,.5-k],wR=[0,0,-.5+k]))))
gl+=[("crawl",dict(m="g_crawl",yaw=-62,pitch=10,px=110,h=1.2,cy=.26)),("b1",dict(m="g_b1",yaw=-60,pitch=8,px=360,h=2.7,cy=.85)),("b2",dict(m="g_b2",yaw=-60,pitch=8,px=360,h=2.7,cy=.85)),("lamp0",dict(m="g_lamp0",yaw=20,pitch=5,px=230,h=2.3,cy=1.08)),("lamp1",dict(m="g_lamp1",yaw=20,pitch=5,px=230,h=2.3,cy=1.08)),("shroom",dict(m="g_shroom",yaw=0,pitch=12,px=140,h=1.25,cy=.42)),("thorn",dict(m="g_thorn",yaw=0,pitch=8,px=130,h=1.15,cy=.42))]
gl+=[(n,dict(m="s_"+n,pitch=4,px=420,h=h,cy=h*.47,ar=.8,**gm)) for n,h in(("oak",5.8),("tree",5.6),("pine",7.2),("blossom",5.2),("dead",4.7))]
import sys
A={"lanes":lan,"boltbelt":bo,"dicey":di,"glowmoth":gl};run({k:v for k,v in A.items() if len(sys.argv)<2 or k in sys.argv[1:]})
