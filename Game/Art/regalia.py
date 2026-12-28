"""Small stage, treasure tokens and reveal pieces."""
from math import sin, cos, pi
from sculpt import Model, TAU, blend, tint, clamp
from dragons import CREAM, LEMON, GOLD, SIDES, WHITE

BRONZE="A6532B"
WOOD="5A2D32"
BLUE="347EDD"
RED="ED384B"
MOSS="32AD64"
AQUA="58E3CB"


def token(d,y,r,col,extra=0,h=.053,z=0,x=0):
    d.loft([(y-h,z,r*.94,r*.94,x),(y-h*.72,z,r,r,x),(y+h*.62,z,r,r,x),
            (y+h,z,r*.96,r*.96,x),(y+h+.001,z,0,0,x)],col,n=24 if r>1 else 14,steps=1)
    if extra:
        for i in range(len(d.points)-1,len(d.points)-1-(24 if r>1 else 14)*5,-1):
            d.points[i]=(*d.points[i][:-1],extra)


def circle(d,x,y,z,r,w,c):
    d.sweep([(x+r*cos(i*TAU/28),y+r*sin(i*TAU/28),z,w) for i in range(29)],c,n=9,steps=1,extra=140)


def charms():
    """An Elder stamps a visible trait onto a medallion. No object scan."""
    inlays={"red":"F24449","blue":"4E91FF","green":"42D77D","yellow":"FFDA41",
            "white":"FFF7E3","grey":"9AA2AE","black":"28243B","brown":"AD674E",
            "orange":"FF8A25","pink":"FB87B6","purple":"BC7BFF","beige":"E5CE98",
            "teal":"22BBB5","clear":"B5E0ED","other":"B4B4D8"}
    for mark in (*inlays,"slim","open","handle","solid"):
        d=Model("seal"+mark)
        colour=inlays.get(mark,"86F6E7")
        d.oval((0,.51,0),(.47,.47,.11),"332348",n=15,m=6,power_x=.71)
        d.oval((0,.51,.079),(.421,.421,.064),"332758" if mark not in inlays else "17314D",n=16,m=7)
        circle(d,0,.51,.072,.454,.057,GOLD)
        for s in SIDES:
            for t in SIDES:
                d.oval((s*.312,.51+t*.312,.132),(.055,.055,.021),LEMON,(0,0,45),6,4,.3,.3,190)
        if mark=="open":
            circle(d,0,.51,.168,.237,.059,colour)
        elif mark in ("slim","handle"):
            d.sweep([(-.144,.26,.153,.05),(.125,.744,.153,.055)],colour,n=7,steps=1)
            if mark=="handle":d.oval((.09,.666,.161),(.164,.164,.041),colour,n=10,m=6)
        else:
            # Gem-cut front face, contrasting underlay and a single facet glint.
            d.oval((0,.51,.146),(.238,.238,.044),LEMON,(0,0,45),8,5,.16,.16,118)
            d.oval((0,.51,.179),(.218,.218,.098),colour,(0,0,45),8,5,.39,.34,105)
            d.oval((-.085,.604,.269),(.044,.019,.012),WHITE,(0,0,44),6,4,extra=236)
        d.oval((0,.977,.116),(.081,.081,.061),LEMON,(0,0,45),7,5,.31,.36,148)
        yield d


def platform(name,c):
    d=Model(name)
    # Fluted wood, gilt piping, inset velvet and a soft painted contact pool.
    for y,r,k,h,e in [(-.32,1.447,WOOD,.07,0),(-.264,1.512,BRONZE,.038,50),
                       (-.185,1.496,c,.078,0),(-.084,1.555,GOLD,.05,122),
                       (-.045,1.515,"733731",.026,0)]:
        token(d,y,r,k,e,h)
    d.surface(44,12,lambda u,t:(1.482*t*sin(TAU*u),-.015,1.482*t*cos(TAU*u)),
              lambda u,t,p:blend("221E32",tint(c,1.4),clamp((t-.26)*1.7)),flip=True)
    d.sweep([(1.34*sin(i*TAU/48),-.006,1.34*cos(i*TAU/48),.01) for i in range(49)],
            GOLD,n=6,steps=1,up=(0,1,0))
    for i in range(-5,6):
        a=i*.278
        d.oval((1.502*sin(a),-.184,1.502*cos(a)),(.044,.044,.012),LEMON,(0,i*15.93,45),
               n=8,m=5,power_y=.18,power_x=.22,extra=100)
    return d


def parcel():
    d=Model("parcel")
    for pos,r,c in [((0,.399,0),(.531,.388,.446),"7D448F"),((0,.712,0),(.577,.105,.471),"AC64AD"),
                    ((0,.409,0),(.103,.417,.487),GOLD),((0,.409,0),(.58,.418,.087),GOLD)]:
        d.oval(pos,r,c,n=16,m=10,power_y=.22,power_x=.18)
    for s in SIDES:
        d.sweep([(0,.862,0,.067),(s*.255,1.036,0,.057),(s*.36,.929,0,.048),
                 (s*.21,.852,0,.036),(0,.86,0,.039)],LEMON,extra=146)
    d.oval((0,.871,0),(.104,.13,.139),GOLD,extra=170)
    d.oval((0,.533,.487),(.189,.202,.04),LEMON,n=12,m=7,extra=120)
    d.oval((0,.533,.514),(.148,.161,.043),RED,n=12,m=7,extra=60)
    d.oval((0,.533,.56),(.064,.064,.019),CREAM,(0,0,45),8,5,.22,.25)
    return d


def treasures():
    d=Model("apple")
    d.loft([(.025,0,.035,.05),(.074,0,.292,.29),(.46,0,.475,.469),
            (.774,0,.411,.42),(.826,0,.242,.233),(.752,0,.01,.01)],RED,n=17,steps=3)
    d.sweep([(0,.65,0,.054),(.051,.956,0,.042),(.173,1.081,0,.027)],WOOD,n=7)
    d.oval((-.115,.981,0),(.223,.107,.066),MOSS,(5,4,-18))
    d.oval((-.242,.602,.391),(.051,.099,.021),"FFBCBB",(0,-26,-23),10,7,extra=235)
    yield d
    d=Model("mug")
    token(d,.443,.398,BLUE,h=.429)
    token(d,.421,.407,RED,h=.121)
    token(d,.869,.405,CREAM,h=.039)
    token(d,.91,.329,"522032",h=.004)
    circle(d,.462,.458,-.049,.255,.076,BLUE)
    yield d
    d=Model("book")
    for z,col in ((-.101,MOSS),(0,"FFE8C0"),(.119,MOSS)):
        d.oval((0,.55,z),(.409,.521,.081),col,n=18,m=10,power_y=.18,power_x=.23)
    d.oval((-.333,.556,.014),(.088,.526,.213),BLUE,power_y=.2,power_x=.29)
    d.oval((.053,.593,.215),(.164,.166,.021),LEMON,(0,0,45),9,7,.3,.2)
    yield d
    d=Model("crown")
    token(d,.222,.47,GOLD,h=.154)
    token(d,.225,.48,MOSS,h=.058)
    for i in range(6):
        a=TAU*i/6
        d.sweep([(sin(a)*r,y,cos(a)*r,w) for r,y,w in ((.286,.344,.184),(.338,.531,.164),(.517,.926,.01))],
                GOLD,n=8,extra=101)
        d.oval((.52*sin(a),.91,.52*cos(a)),(.08,)*3,LEMON,n=9,m=6,extra=196)
    yield d
    d=Model("rod")
    d.sweep([(-.345,.036,0,.043),(-.08,.553,0,.078),(.31,1.255,0,.042)],AQUA,extra=128)
    d.oval((.31,1.258,0),(.072,.084,.066),GOLD,extra=161)
    yield d
    d=Model("ring")
    circle(d,0,.526,0,.429,.091,GOLD)
    yield d
    for suffix,colour in (("",AQUA),("red",RED),("blue",BLUE),("green","37CA65"),("yellow","FFE442")):
        d=Model("tablet"+suffix)
        d.oval((0,.51,0),(.52,.364,.074),GOLD,n=24,m=14,power_y=.13,power_x=.14)
        d.oval((0,.51,.047),(.46,.305,.062),colour,n=24,m=14,power_y=.13,power_x=.14,extra=101)
        yield d
        for name in (("disc",) if suffix else ("disc","paddle")):
            d=Model(name+suffix)
            y=.528 if name=="disc" else .817
            if name=="paddle":d.sweep([(0,.01,0,.097),(0,.62,0,.069)],GOLD)
            r=.443 if name=="disc" else .39
            d.oval((0,y,0),(r,r,.093),colour,n=21,m=13,extra=101)
            circle(d,0,y,0,r,.047,GOLD)
            d.oval((-.126,y+.119,.092),(.058,.118,.019),WHITE,(0,0,-31),8,7,extra=241)
            yield d


def props():
    for name,c in (("rose","9D3746"),("laurel","0D675F"),("dais","414275")):
        yield platform(name,c)
    yield parcel()
    yield from treasures()
    yield from charms()
    d=Model("coin")
    for y,r,c in ((0,.29,"F2A332"),(.062,.239,LEMON),(.082,.187,GOLD)):
        token(d,y,r,c,164,.059 if y==0 else .014)
    d.oval((0,.107,0),(.089,.013,.1),"FFF7BF",(0,45,0),8,6,.24,.22,extra=232)
    yield d
    d=Model("hoard")
    for x,y,z in ((0,0,0),(-.26,0,-.37),(.13,.104,-.336),(-.263,.06,.246)):
        token(d,y+.055,.28,GOLD,143,.052,z,x)
        token(d,y+.11,.212,LEMON,143,.013,z,x)
    yield d
    d=Model("glint")
    d.loft([(-.59,0,.001,.001),(-.145,0,.081,.056),(0,0,.323,.072),
            (.145,0,.081,.056),(.59,0,.001,.001)],"FFED98",n=6,steps=1)
    yield d
