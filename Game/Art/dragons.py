"""Original models for the festival. See the project turnaround and pose sheets."""
from math import sin, cos, pi, sqrt
from sculpt import Model, add, sub, mul, mix, tint, blend, TAU, ZERO, ONE, clamp, cat

INK="261C32"
CREAM="FFF4D6"
GOLD="FFBA32"
LEMON="FFDF6E"
CLOVE="723A2A"
PUPIL="1B1525"
HAIR="FFF3E8"
WHITE="FFFFFF"
SIDES=(-1,1)

# scales, shade, muzzle, crest, wing, horn base, horn tip, iris
PALETTES={
    "juniper":("54B477","276459","FFDA78","116472","FF924B","D45524","FFAD4A","9C5725"),
    "ember":  ("EA6055","8E304B","FFD594","692E58","FFAE45","FFAC62","FFE5A6","358785"),
    "hunter": ("F7982D","A6492C","FFE7AB","A32F36","EB573D","503139","935544","377A59"),
    "collector":("9150B5","54286B","DB9EDD","692C8A","BD71D5","DC9E62","FFE5B5","15818D")
}


class Dragon(Model):
    def __init__(self,name):
        super().__init__(name)
        self.c=name=="collector"
        self.f=name=="hunter"
        self.old=self.c or self.f
        self.ember=name=="ember"
        self.skin,self.shade,self.belly,self.crest,self.web,self.base_horn,self.tip,self.iris=PALETTES[name]
        self.fur="F9E8FF" if self.c else HAIR
        self.head=(0,2.46 if self.f else 2.36 if self.c else 2.39,.18)
        self.shoulder=(.44 if not self.c else .57,1.46,.1)
        self.torso()
        self.hindquarters()
        self.forelegs()
        self.wings()
        self.base=self.head
        self.joint("head","chest")
        self.skull()
        self.horns()
        self.muzzle()
        self.eyes()
        if self.old:self.whiskers()
        self.base=ZERO
        if self.f:self.insignia()
        if self.c:self.library()
        self.tail()

    def torso(self):
        c=self.c
        self.joint("chest","root",(0,.45,0))
        wide=1.39 if c else 1.06 if self.f else 1
        self.loft([(.16,-.14,.01,.05),(.21,-.13,.29*wide,.32),(.48,-.13,.57*wide,.56*wide),
            (.88,-.08,.63*wide,.586*wide),(1.24,-.02,.56*wide,.5*wide),
            (1.55,0,.46*wide,.396*wide),(1.92,.005,.347*wide,.33*wide),(2.3,.035,.45,.42)],
            lambda u,t,p:blend(self.shade,self.skin,clamp(.4+sin(t*3)*.65)),n=22)
        # Overlapping chevrons, curved around the chest.
        sections=[(.25,.10,.174),(.45,.32,.4),(.80,.43,.51),(1.14,.41,.51),
                  (1.44,.335,.425),(1.70,.286,.361),(2.03,.305,.364),(2.23,.208,.323)]
        for i in range(len(sections)-1):
            def panel(u,t):
                x=2*u-1
                y,w,z=cat(sections,(i+t*1.04)/(len(sections)-1))
                return x*w*wide,y+(.125-.064*(i>4))*abs(x)**1.31,z*wide-.168*x*x*wide+.028
            self.surface(14,4,panel,lambda u,t,p:blend(tint(self.belly,.79),self.belly,
                         clamp(.25+2.5*t)*(1-.15*(2*u-1)**2)))

    def hindquarters(self):
        self.joint("root")
        for s in SIDES:
            x=s*(.68 if self.c else .515)
            col=blend(self.shade,self.skin,.77)
            self.joint("foot"+str(s),"root",(x,.52,-.18))
            self.oval((x,.49,-.18),(.365,.475,.446),col,(24,0,-s*13),16,10)
            self.oval((x,.24,.07),(.267,.216,.315),col)
            self.oval((x,.177,.314),(.35,.184,.39),self.skin,power_y=.8)
            for i in (-1,0,1):
                xx=x+.184*i
                z=.51-.05*abs(i)
                self.oval((xx,.15,z),(.145,.16,.2),self.skin,n=10,m=7)
                self.sweep([(xx,.165,z+.072,.055),(xx,.151,z+.128,.102),
                            (xx+.016*i,.12,z+.20,.081),(xx+.029*i,.04,z+.264,.003)],
                           self.belly if not self.old else CREAM,n=9,steps=2,up=(0,1,0))
            if self.c:
                for a,b in [(0,.085),(.155,.049)]:
                    self.oval((x+s*(.16-a),.752+a*.6,.145), (b,b*1.43,.032),"C184CE",(40,s*18,s*14),9,6)

    def forelegs(self):
        self.elbow=(.706 if self.c else .601,1.075,.324)
        self.hand=(.49,.868,.755)
        for s in SIDES:
            def mirror(v):return v[0]*s,v[1],v[2]
            a,b,d=map(mirror,(self.shoulder,self.elbow,self.hand))
            for label,p,q,r in [("upper",a,b,.176),("lower",b,d,.187)]:
                self.joint(label+str(s),"chest",p)
                size=r*(1.21 if self.old else 1)
                length=sqrt(sum(v*v for v in sub(q,p)))
                # A canonical downward rest segment. Only its length stretches.
                end=[(length+.146,.01),(length+.092,.82),(length,.98)]
                if self.f and s==-1 and label=="lower":
                    # A full rounded cap would stretch through the knuckles
                    # as the forearm reaches towards the viewer.
                    end=[(length+.018,.01),(length-.018,.58),(length-.086,.91)]
                profile=end+[(length*.35,1.055),(0,.94),(-.101,.63),(-.136,.008)]
                self.loft([(p[1]-dy,p[2],size*r,size*r,p[0]) for dy,r in profile],
                          lambda u,t,pt:blend(self.shade,self.skin,.55+.45*sin(t*pi)),n=12,steps=2)
            self.joint("paw"+str(s),"chest",d)
            if self.f and s==-1:
                # The gripping paw is sculpted on the loupe below.
                continue
            self.oval(d,(.245,.193,.218),self.skin,n=13,m=8)
            for k in (-1,0,1):
                x,y,z=d[0]+k*.123,d[1]+.034,d[2]+.136-abs(k)*.03
                self.oval((x,y,z),(.099,.112,.097),self.skin,n=9,m=6)
                self.sweep([(x,y+.045,z,.045),(x,y+.025,z+.064,.078),
                       (x+.014*k,y-.032,z+.119,.057),(x+.021*k,y-.111,z+.153,.002)],
                       CREAM if self.old else self.belly,n=8,steps=2,up=(0,1,0))

    def wings(self):
        for s in SIDES:
            root=(s*.31,1.44,-.34)
            self.joint("wing"+str(s),"chest",root)
            def pt(x,y,z):return (s*x,y,z)
            knuckle=pt(1.131,1.905,-.48)
            points=[pt(.39,1.03,-.39),pt(.908,.86,-.61),pt(1.54,1.04,-.65),pt(2.13,1.44,-.72)]
            if self.old:
                knuckle=pt(1.33,2.19 if self.f else 2.01,-.51)
                points=[pt(.57,1.06,-.36),pt(1.034,.879,-.64),pt(1.73,1.137,-.695),pt(2.36,1.59,-.76)]
            def rib(i,t):
                x,y,z=mix(knuckle,points[i],t)
                return x+s*(.122 if i else -.20)*sin(pi*t),y+(.227 if i==3 else .02)*sin(pi*t),z+.09*sin(pi*t)
            for i in range(3):
                def membrane(u,t):
                    x,y,z=mix(rib(i,t),rib(i+1,t),u)
                    return x,y+sin(u*pi)*t*t*.211,z+.099*sin(u*pi)*sin(t*pi)
                self.surface(7,8,membrane,lambda u,t,p:blend(tint(self.web,.61),self.web,
                       clamp(.23+t*.74+sin(u*pi)*.18)),flip=s>0,loop=False,extra=25)
            for i in range(1,4):
                self.sweep([(*rib(i,t),(.072 if i==3 else .038)*(1-t*.89))
                           for t in (0,.25,.5,.75,1)],self.crest if i==3 else blend(self.shade,self.web,.41),n=8)
            self.sweep([(*root,.128),(*mix(root,knuckle,.39),.111),
                        (knuckle[0]-.16*s,knuckle[1]-.45,-.475,.087),(*knuckle,.078),(*rib(3,.12),.056)],
                       self.crest,n=10,steps=4)

    def tail(self):
        self.joint("tail","root",(0,.57,-.48))
        if self.c:
            path=[(0,.60,-.38,.4),(.65,.55,-.75,.322),(1.29,.42,-.65,.297),
                  (1.74,.76,-.59,.245),(1.69,1.10,-.51,.186),(1.45,1.18,-.44,.133),
                  (1.34,1.04,-.41,.09),(1.41,.976,-.41,.004)]
        else:
            path=[(0,.60,-.36,.39),(.28,.42,-.79,.316),(.819,.30,-.94,.249),
                  (1.345,.275,-.84,.198),(1.67,.485,-.63,.152),(1.78,.807,-.445,.108),
                  (1.74,.99,-.397,.002)]
        self.sweep(path,lambda u,t,p:self.belly if .315<u<.684 else self.skin,n=16,steps=4,up=(0,1,0))
        if not self.c:
            for a,l in ((.54,.2),(.67,.21),(.81,.396),(.88,.442)):
                x,y,z,r=cat(path,a)
                self.sweep([(x,y+r*.54,z,r*.63),(x-.08,y+r+l*.29,z,.092),
                            (x-l*.69,y+r+l*.74,z,.002)],self.crest,n=9,steps=3)

    def skull(self):
        self.loft([(-.63,.005,.10,.11),(-.554,.06,.51,.444),(-.35,.09,.78,.609),
                   (-.12,.041,.86,.648),(.13,.011,.8,.646),(.413,-.025,.717,.536),
                   (.622,-.068,.462,.34),(.698,-.08,.04,.054)],
                   lambda u,t,p:blend(self.shade,self.skin,.39+.61*clamp(t*1.78)),n=26,steps=3)
        for s in SIDES:
            self.oval((s*.565,-.205,.335),(.312,.263,.343),self.skin,(0,s*18,0),15,10)
            for i,(y,width) in enumerate(((.0,1.069),(-.264,1.016),(-.474,.866))):
                self.sweep([(s*.57,y,.028,.174),(s*.795,y-.048,-.012,.211),
                            (s*width,y-.132-.069*i,-.126,.007)],
                           blend(self.shade,self.crest,.72),steps=4)
            for x,y,z,r in ((.682,-.115,.64,.041),(.741,-.187,.613,.031),(.641,-.2,.673,.028)):
                self.oval((s*x,y,z),(r,r*.83,.018),LEMON if not self.c else "E39CE3",
                          (-8,s*28,0),9,6,extra=42)
        if self.c:return
        self.joint("tuft","head",(0,.55,-.04))
        h=1.13 if self.ember else 1.02
        for i in SIDES:
            self.sweep([(i*.089,.55,-.172,.116),(i*.18,.72,-.286,.131),
                        (i*.314,.84,-.419,.003)],self.crest)
        self.sweep([(0,.396,.517,.012,.014),(0,.648,.347,.195,.116),
                    (0,.853,.062,.19,.196),(0,h,-.37,.005,.004)],
                   lambda u,t,p:blend(self.crest,tint(self.crest,1.35),t),n=12,steps=4)
        for y,z in ((.52,-.426),(.231,-.535),(-.035,-.568),(-.293,-.489)):
            self.sweep([(0,y,z,.13),(.01,y+.09,z-.16,.16),(0,y+.139,z-.393,.008)],
                       self.crest,up=(0,1,0))

    def horns(self):
        self.joint("head")
        for s in SIDES:
            if self.c:
                path=[(.524,.319,-.03,.241),(.845,.304,-.061,.299),(1.13,.486,-.083,.253),
                      (1.177,.763,-.031,.194),(1.006,.982,.022,.126),(.768,1.012,.13,.011)]
            elif self.f:
                path=[(.555,.397,-.105,.208),(.806,.696,-.144,.207),(1.106,.788,-.103,.165),
                      (1.278,.623,-.014,.14),(1.449,.547,.069,.093),(1.664,.627,.126,.005)]
            elif self.ember:
                path=[(.568,.354,-.091,.217),(.756,.631,-.088,.248),(.995,.704,-.001,.19),
                      (1.196,.579,.119,.146),(1.36,.669,.179,.09),(1.412,.906,.16,.004)]
            else:
                path=[(.564,.328,-.074,.242),(.766,.596,-.071,.256),(1.022,.696,-.047,.225),
                      (1.25,.566,.019,.19),(1.362,.315,.115,.176),(1.277,.122,.191,.133),
                      (1.089,.127,.231,.086),(1.049,.307,.213,.004)]
            path=[(s*x,y,z,r) for x,y,z,r in path]
            def horn_colour(u,t,p):
                wave=(1+cos(t*TAU*8))*.5
                return tint(blend(self.base_horn,self.tip,.15+.78*t),.88+.22*wave**.45)
            self.sweep(path,horn_colour,n=9 if self.f else 13,steps=7)
            if self.f:
                for t in (.3,.51,.71):
                    x,y,z,w=cat(path,t)
                    self.sweep([(x,y,z,w*.73),(x+s*.06,y+w*.73,z,.078),
                                (x+s*.098,y+w*1.47,z,.002)],self.base_horn)
        if self.c:
            self.joint("tuft","head",(.14,.626,0))
            def place(x,y,z):return x+.14+.40*y,.604+y-.4*x,z
            for y,k in ((0,.223),(.06,.195)):
                self.oval(place(0,y,0),(k,.053,k),GOLD,(0,0,-22),18,6,extra=170)
            for i in range(5):
                a=i*TAU/5
                vec=(sin(a),cos(a))
                self.sweep([(*place(vec[0]*r,y,vec[1]*r),w) for y,r,w in
                           ((.04,.117,.101),(.145,.148,.063),(.30,.244,.012))],GOLD,steps=3,extra=140)
                self.oval(place(.244*vec[0],.3,.244*vec[1]),(.056,)*3,LEMON,n=10,m=7,extra=180)
            self.oval(place(0,.128,.198),(.051,.063,.033),"DF3451",(0,0,-22),10,6,extra=210)

    def muzzle(self):
        self.joint("head")
        muzzle=self.belly if not self.c else "DC96CC"
        self.joint("snout","head",(0,-.169,.598))
        self.loft([(-.602,.496,.255,.137),(-.54,.513,.544,.315),(-.39,.596,.728,.428),
                   (-.232,.592,.711,.455),(-.155,.576,.56,.378),(-.131,.587,.079,.085)],
                  muzzle,n=26,steps=3,power_x=.88)
        self.joint("head")
        self.loft([(-.353,.788,.296,.251),(-.282,.795,.453,.298),(-.116,.804,.422,.303),
                   (-.026,.783,.356,.218),(.016,.731,.185,.127),(.015,.729,.029,.076)],
                  lambda u,t,p:blend(self.skin,tint(self.skin,1.17),.18+.68*t),n=22,power_x=.83)
        for s in SIDES:
            self.oval((s*.262,-.117,1.07),(.032,.071,.019),self.shade,(-24,s*21,-s*36),10,7)
            self.oval((s*.258,-.124,1.082),(.021,.056,.013),INK,(-24,s*21,-s*36),9,6)
        self.joint("jaw","head",(0,-.33,.38))
        self.oval((0,-.469,.695),(.60,.185,.363),muzzle,(0,0,0),22,11,power_x=.87)
        for name in ("smile","pout","laugh"):
            self.joint(name,"head",(0,-.361,.699))
            sad=name=="pout"
            laugh=name=="laugh"
            def top(x):return -.34+(-.107 if sad else .112)*x*x+(.015*cos(6*x) if sad else -.012*cos(7*x))
            def z(x):return 1.131-.137*x*x-.101*x**4
            def p(u,t):
                x=2*u-1
                lower=top(x)-(.43 if laugh else .018)*(max(0,1-x*x)**.59)
                return (.615*x,lower+(top(x)-lower)*t,z(x)-(.05*(1-t)**1.6 if laugh else 0)*(1-x*x))
            if laugh:
                self.surface(22,8,p,lambda u,t,v:blend("702034","38182A",t),loop=False)
                def tongue(u,t):
                    x=2*u-1
                    a,b,c=p(.5+x*.302,t*.41*sqrt(max(0,1-x*x)))
                    return a,b,c+.022
                self.surface(12,5,tongue,lambda u,t,v:blend("D54B54","FF8B79",t),loop=False)
                # Roll the lip into the chin, following the same curve as
                # the mouth lining. The closed jaw folds away during laughs.
                def chin(u,t):
                    x,y,z=p(u,0)
                    a=pi*t
                    w=sin(pi*u)
                    return x*(1-.14*t*t),y+.025-(.044+.064*w)*sin(a)+.19*t**3,z+.048*cos(a)-.43*t*t
                self.surface(22,12,chin,muzzle,flip=True,loop=False)
            self.sweep([(.615*x,top(x),z(x)+.004,.018 if not sad else .021)
                       for x in [i/10 for i in range(-10,11)]],CLOVE if not laugh else INK,n=6,steps=1)
            for s in SIDES:
                x=.53*s
                if not sad:
                    self.sweep([(.615*x,top(x)+.006,z(x)+.012,.055),
                           (.615*x,top(x)-.04,z(x)+.025,.042),
                           (.615*x-s*.02,top(x)-.107,z(x)+.026,.002)],CREAM,n=8,steps=2)
                    self.sweep([(s*.58,-.192,.902,.002),(s*.614,-.226,.893,.023),
                                (s*.643,-.26,.859,.003)],CLOVE,n=6,steps=2)

    def eyes(self):
        for s in SIDES:
            x=s*.324
            y=.164
            # Upper dark orbital line with a warm ivory globe.
            self.joint("eye"+str(s),"head",(x,y,.578))
            self.oval((x,y+.017,.538),(.304,.33,.18),INK,(0,14*s,-s*8),20,13)
            self.oval((x,y,.558),(.297,.31,.192),CREAM,(0,14*s,-s*8),22,14,
                      power_y=.92,extra=58)
            self.joint("pupil"+str(s),"eye"+str(s),(x,y,.691))
            self.oval((x-.043*s,y,.727),(.159,.201,.054),PUPIL,(0,s*8,0),16,11)
            self.oval((x-.045*s,y-.014,.737),(.149,.18,.051),
                      lambda u,t,p:blend(tint(self.iris,1.46),tint(self.iris,.45),t),n=16,m=10,extra=70)
            self.oval((x-.041*s,y+.024,.757),(.105,.143,.045),PUPIL,n=16,m=9)
            self.oval((x-.054*s-.046,y+.092,.803),(.044,.047,.013),WHITE,n=10,m=7,extra=255)
            self.oval((x-.041*s+.052,y-.059,.796),(.017,.018,.011),CREAM,n=8,m=5,extra=245)
            self.joint("lid"+str(s),"head",(x,y,.55))
            self.sweep([(s*.081,.08,.692,.008),(s*.191,.169,.71,.044),
                        (s*.411,.188,.657,.051),(s*.604,.075,.554,.005)],INK,steps=4)
            self.joint("brow"+str(s),"head",(x,.482,.565))
            if self.c:
                self.sweep([(s*.089,.395,.621,.007),(s*.19,.551,.58,.11),
                            (s*.445,.616,.521,.153),(s*.657,.546,.433,.114),
                            (s*.854,.342,.344,.001)],self.fur,n=11,steps=4)
                self.sweep([(s*.181,.537,.565,.05),(s*.49,.579,.588,.086),
                            (s*.756,.394,.539,.004)],"F7E4F3",n=8)
            else:
                self.sweep([(s*.076,.39,.659,.027),(s*.17,.493,.674,.078,.059),
                            (s*.373,.544,.593,.081,.055),(s*.571,.476,.478,.052),
                            (s*.694,.324,.362,.005)],"321C2A" if self.f else "211D2C",n=9,steps=4)
        if self.c:
            self.joint("specs","head",(0,.024,.84))
            for s in SIDES:
                self.sweep([(s*.296+.229*cos(t*TAU/24),.062+.176*sin(t*TAU/24),.92-.05*s*cos(t*TAU/24),.032)
                            for t in range(25)],GOLD,n=7,steps=1,extra=165)
                self.sweep([(s*.516,.065,.863,.021),(s*.742,.051,.48,.016),
                            (s*.883,.06,.074,.017)],GOLD,n=7,extra=140)
                self.sweep([(s*.418,.176,.906,.01),(s*.472,.134,.899,.019),
                            (s*.489,.093,.894,.004)],WHITE,n=6,extra=240)
            self.sweep([(-.081,.079,.983,.027),(0,.11,.992,.024),(.081,.079,.983,.027)],GOLD,n=7,extra=170)

    def whiskers(self):
        self.joint("moustache","head",(0,-.201,.834))
        for s in SIDES:
            if self.c:
                line=[(.296,-.194,1.045,.014),(.537,-.129,.932,.117),
                      (.744,-.308,.83,.158),(.929,-.455,.73,.192),(1.152,-.385,.62,.122),
                      (1.206,-.181,.59,.061),(1.091,-.05,.618,.004)]
            else:
                line=[(.01,-.275,1.106,.018),(.286,-.211,1.128,.083),
                      (.484,-.221,1.026,.101),(.761,-.351,.861,.139),
                      (.901,-.314,.799,.135),(1.017,-.168,.783,.077),(.95,-.04,.78,.003)]
            points=[(s*x,y,z,r) for x,y,z,r in line]
            self.sweep(points,lambda u,t,p:blend(tint(self.fur,.83),self.fur,.6+.4*cos(TAU*u)),n=11,steps=4)
            self.sweep([(x,y+r*.38,z+r*.78,r*.32) for x,y,z,r in points],self.fur,n=7)
        self.joint("beard","head",(0,-.558,.702))
        for s in [1,-1,0]:
            end=-1.287 if self.c else -.986
            x=.241*s
            self.sweep([(x*.413,-.509,.814,.124),(x*.84,-.663,.842,.176 if s else .202),
                        (x*1.268,end+.232+.15*abs(s),.784,.12),
                        (x*1.32+.065,end+.225*abs(s),.9,.003)],
                       self.fur if s==0 else tint(self.fur,.94),steps=4,n=10)

    def insignia(self):
        self.joint("chest")
        self.sweep([(-.636,.727,-.073,.086),(-.543,.844,.275,.151),(-.341,1.018,.52,.16),
                    (0,1.214,.577,.168),(.361,1.415,.407,.156),(.541,1.58,.126,.121),
                    (.479,1.568,-.226,.121)],"334FA6",steps=4,n=11)
        for i,shade in enumerate(("CD3433","FF912C","5EAB55")):
            x=-.141+.21*i
            y=1.068+.113*i
            z=.684-max(0,i-1)*.088
            self.oval((x,y,z),(.08,.114,.042),shade,(0,0,14),10,7,power_y=.45)
            self.oval((x,y,z+.031),(.024,.108,.022),CREAM,(0,0,14),8,6,power_y=.45)
            for r,k,col in ((.111,0,GOLD),(.082,.026,LEMON),(.057,.043,GOLD)):
                self.oval((x+.024,y-.118,z+k),(r,r,.026),col,n=12,m=8,extra=151)
        self.joint("lens","chest",(-.944,1.76,.737))
        # Hand, wood and brass share one rigid transform even mid-lift.
        # Local y runs up the handle. Wood ends at the two edges of the fist.
        def grip(x,y,z):
            return (-.924+x+.304*y,1.79+y,.76+z+.136*y)
        for a,b in ((-.425,-.255),(.046,.243)):
            self.sweep([(*grip(0,a,0),.066),(*grip(0,b,0),.066)],CLOVE,n=10)
        for y in (-.425,.19):
            self.oval(grip(0,y,0),(.088,.052,.087),GOLD,(7,0,-17),12,8,extra=145)
        self.oval(grip(-.118,-.103,-.046),(.17,.203,.17),self.skin,(7,0,-17),14,9)
        self.oval(grip(.065,-.047,-.076),(.088,.125,.091),self.skin,(0,0,32),11,8)
        for y in (-.225,-.103,.019):
            self.sweep([(*grip(-.194,y,-.003),.056),(*grip(-.157,y,.091),.085),
                        (*grip(-.066,y,.144),.079),(*grip(.042,y,.111),.064)],self.skin,n=10)
            self.sweep([(*grip(-.028,y,.142),.047),(*grip(.047,y,.149),.061),
                        (*grip(.133,y-.021,.048),.003)],CREAM,n=9)
        for r,w,col,dz in ((.329,.055,GOLD,0),(.272,.021,"793833",0),(.32,.019,LEMON,.064)):
            self.sweep([(-.785+r*cos(t*TAU/28),2.292+r*sin(t*TAU/28),.806+dz,w)
                       for t in range(29)],col,n=9,steps=1,extra=155)
        self.sweep([(-1.02,2.306,.85,.006),(-.969,2.425,.85,.035),(-.865,2.49,.852,.007)],
                   "FFFDDD",extra=255)

    def library(self):
        self.joint("tome","root",(0,.29,.91))
        for y,col,h in ((.364,"F6D398",.179),(.167,"982B37",.053),(.562,"AB3443",.053)):
            self.oval((0,y,1.021),(.896,h,.502),col,n=24,m=11,power_y=.244,power_x=.174)
        self.oval((-.822,.354,1.016),(.149,.233,.526),"953141",n=13,m=10,power_y=.604,power_x=.268)
        for x in (-.706,.69):
            self.oval((x,.364,1.018),(.082,.249,.529),GOLD,n=18,m=10,power_y=.21,power_x=.2,extra=145)
        for dy in (0,.077,-.064):
            self.sweep([(-.56,.33+dy,1.52,.006),(.548,.335+dy,1.52,.007)],"D49150",n=6)
        self.sweep([(.362,.46,1.476,.07,.027),(.372,.424,1.543,.082,.018),(.34,.093,1.596,.087,.016)],
                   "E04B4B",up=(0,0,1),n=8)
        self.joint("page","tome",(0,.615,.995))
        for s in SIDES:
            self.oval((s*.378,.614,1.019),(.379,.043,.414),CREAM,(0,0,s*8),n=16,m=7,power_y=.532,power_x=.245)
