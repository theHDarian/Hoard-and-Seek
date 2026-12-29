"""Court of small wonders. Extra guests and the Sovereign for the Council lab."""
from math import cos, sin
from pathlib import Path
from dragons import Dragon, PALETTES, SIDES, CREAM, GOLD, LEMON
from visitors import eyes, INK, IVORY, ROSE
from sculpt import Model, TAU
from performance import rehearse
from regalia import circle

TEAL = "197F7E"
CLOAK = "A82746"


class Sovereign(Dragon):
    """Reuse the Elder shoulder rig, including a rigid grip, for a gold-headed gavel."""
    def __init__(self):
        original = PALETTES["hunter"]
        try:
            PALETTES["hunter"] = ("399E8B","145268","C8E9B6","154054","85D5A9",
                                  "B76525","FFE66D","AD6524")
            super().__init__("hunter")
            self.name = "sovereign"
        finally:
            PALETTES["hunter"] = original

    def horns(self):
        self.joint("head")
        for s in SIDES:
            self.sweep([(s*.50,.37,-.10,.195),(s*.77,.66,-.13,.153),
                        (s*1.15,.71,-.02,.111),(s*1.34,.86,.03,.092),
                        (s*1.26,1.16,.07,.004)],GOLD,n=14,steps=5,extra=75)
            self.sweep([(s*.76,.61,-.11,.103),(s*.91,.902,-.12,.091),
                        (s*.74,1.11,-.054,.004)],LEMON,extra=64)
            self.sweep([(s*1.079,.7,-.04,.086),(s*1.185,.48,-.03,.083),
                        (s*1.443,.457,-.05,.054),(s*1.555,.604,0,.002)],GOLD)
            for i in range(2):
                self.sweep([(s*.618,.084-.14*i,.322,.121),(s*.889,.104-.137*i,.256,.13),
                            (s*1.208,-.025-.23*i,.19,.004)],CREAM)

    def whiskers(self):
        self.joint("moustache","head")
        self.joint("beard","head")
        self.sweep([(0,-.489,.67,.142),(0,-.72,.728,.117),
                    (0,-.838,.839,.005)],"EEF6CF")

    def insignia(self):
        self.joint("chest")
        for s in SIDES:
            self.sweep([(0,1.238,.61,.098),(s*.397,1.347,.47,.181),
                        (s*.62,1.484,.133,.215),(s*.54,1.5,-.266,.181)],CLOAK)
            self.sweep([(0,1.123,.62,.031),(s*.426,1.228,.478,.036),
                        (s*.7,1.391,.207,.026)],GOLD)
            self.sweep([(s*.5,1.49,-.032,.165),(s*.75,1.12,-.214,.24),
                        (s*1.04,.422,-.476,.278),(s*1.192,.276,-.675,.009)],CLOAK)
        self.oval((0,1.19,.702),(.21,.21,.083),GOLD,extra=132)
        self.oval((0,1.19,.776),(.121,.121,.05),"42E6E2",(0,0,45),power_x=.25,power_y=.25)
        self.joint("lens","chest",(-.944,1.76,.737))
        def h(x,y,z):
            return (-1.014+x,1.79+y,.79+z)
        for a,b in ((-.427,-.16),(.094,.491)):
            self.sweep([(*h(0,a,0),.065),(*h(0,b,0),.067)],"632735")
        self.oval(h(0,-.41,0),(.085,.071,.085),GOLD)
        self.oval(h(0,-.031,-.03),(.191,.203,.161),self.skin)
        for y in (-.15,-.03,.088):
            self.sweep([(*h(-.133,y,-.033),.063),(*h(-.092,y,.131),.082),
                        (*h(.026,y,.139),.067)],self.skin)
            self.sweep([(*h(.011,y,.143),.066),(*h(.119,y-.01,.108),.006)],CREAM)
        for x,w,r,c in [(0,.284,.198,"753532"),(0,.126,.207,GOLD),
                         (-.264,.068,.221,GOLD),(.264,.068,.221,GOLD)]:
            self.oval(h(x,.51,0),(w,r,r),c,(0,0,0),
                      n=18,power_y=.58,power_x=.34,extra=87)
        self.oval(h(0,.51,.22),(.068,.068,.038),TEAL,(0,0,45),power_y=.18,power_x=.18)


def guests():
    d=Model("snail")
    d.oval((0,.117,0),(.471,.11,.179),"FFD185")
    d.oval((-.13,.384,0),(.349,.351,.214),"D96939")
    d.sweep([(-.13+(.025+i*.0039)*cos(i*.208),.384+(.025+i*.0039)*sin(i*.208),
              .212-.000027*i*i,.029) for i in range(66)],"FFCD57",steps=1)
    d.oval((.25,.302,.16),(.161,.27,.141),"FFE38F")
    for s in SIDES:
        x=.25+s*.101
        d.sweep([(.25+s*.063,.46,.155,.042),(x,.661,.152,.039)],"FFE38F")
        d.oval((x,.713,.151),(.103,)*3,IVORY)
        d.oval((x,.711,.24),(.048,.06,.022),INK)
        d.oval((x-.015,.732,.262),(.013,)*3,IVORY)
    d.sweep([(.198,.397,.297,.012),(.25,.373,.301,.017),(.302,.397,.297,.012)],INK)
    yield d

    d=Model("ladybird")
    d.oval((0,.332,0),(.36,.306,.243),INK)
    for s in SIDES:
        d.oval((s*.203,.335,.105),(.199,.338,.181),"EB394A",(0,0,s*19))
        for x,y in ((.136,.437),(.291,.333),(.202,.198)):
            d.oval((s*x,y,.269),(.056,.064,.031),INK)
        d.sweep([(s*.121,.755,.063,.026),(s*.195,.885,.053,.019),(s*.267,.953,.07,.019)],INK)
        d.oval((s*.269,.951,.078),(.048,)*3,ROSE)
        d.oval((s*.175,.063,.05),(.101,.062,.109),INK)
    d.oval((0,.643,.066),(.294,.22,.194),INK)
    d.oval((0,.646,.147),(.239,.173,.165),"FFB998")
    eyes(d,.101,.674,.29)
    yield d

    for pirate in (False,True):
        d=Model("pirate" if pirate else "goblin")
        skin="FBB47F" if pirate else "7DBF51"
        for s in SIDES:
            d.oval((s*.11,.081,.024),(.098,.079,.147),INK)
            d.oval((s*.202,.311,.067),(.069,.127,.086),skin,(0,0,32*s))
            if not pirate:
                d.sweep([(s*.176,.591,0,.11),(s*.338,.61,.018,.107),
                         (s*.491,.769,.014,.004)],skin)
        d.oval((0,.281,0),(.209,.217,.159),CLOAK if pirate else "663A96")
        d.oval((0,.251,.006),(.22,.041,.158),GOLD)
        d.oval((0,.614,0),(.319,.267,.243),skin)
        eyes(d,.122,.637,.21)
        if pirate:
            d.oval((.119,.636,.25),(.091,.102,.027),INK)
            d.sweep([(-.281,.815,.151,.022),(.112,.643,.241,.025),(.291,.552,.113,.024)],INK)
            d.oval((0,.798,0),(.353,.081,.251),CLOAK)
            d.oval((0,.914,0),(.27,.195,.249),INK)
            d.sweep([(-.413,.992,.02,.027),(-.297,.853,.168,.081),(0,.884,.211,.126),
                     (.297,.853,.168,.081),(.413,.992,.02,.027)],INK)
            d.oval((0,.942,.332),(.063,.066,.033),LEMON,(0,0,45),power_x=.37,power_y=.37)
            d.oval((-.306,.522,.039),(.049,.076,.042),GOLD)
        else:
            for s in SIDES:
                d.sweep([(s*.126,.794,0,.119),(s*.21,.902,0,.073),(s*.17,1.029,0,.004)],"372440")
                d.sweep([(s*.11,.457,.201,.032),(s*.131,.541,.23,.004)],IVORY)
        d.oval((0,.507,.216),(.072,.045,.038),INK)
        yield d

    d=Model("keeper")
    d.oval((0,.415,0),(.335,.361,.206),"584799",power_x=.34,power_y=.38)
    for s in SIDES:
        d.oval((s*.145,.058,.042),(.105,.059,.099),INK)
        d.oval((s*.336,.352,.071),(.079,.108,.08),GOLD)
        d.sweep([(s*.259,.683,.042,.026),(s*.214,.911,.038,.032),
                 (s*.123,.987,.044,.039),(0,1.02,.044,.04)],GOLD)
    eyes(d,.151,.564,.205)
    circle(d,0,.312,.23,.117,.027,GOLD)
    d.oval((0,.354,.227),(.037,.046,.029),INK)
    d.oval((0,.293,.221),(.024,.059,.026),INK)
    yield d


if __name__=="__main__":
    pieces = [rehearse(Sovereign()), *guests()]
    with (Path(__file__).resolve().parents[1]/"Assets/Resources/Court.bytes").open("wb") as out:
        out.write(b"HSD1"+bytes([len(pieces)]))
        for piece in pieces:
            piece.save(out)
