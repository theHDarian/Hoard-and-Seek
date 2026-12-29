"""Tabletop miniatures for the Collector's six-request lab. Same scale as knight.py."""
from pathlib import Path
from sculpt import Model
from dragons import SIDES, GOLD, CREAM

INK, IVORY, ROSE = "251C3D", "FFFAEE", "F87C88"


def eyes(d, dx, y, z, r=.061):
    for s in SIDES:
        x = s * dx
        d.oval((x,y,z), (r,r*1.26,r*.62), INK)
        d.oval((x-.014,y+.024,z+r*.56), (r*.32,)*3, IVORY, extra=190)


def visitors():
    d=Model("fairy")
    for s in SIDES:
        d.oval((s*.32,.578,-.13),(.162,.342,.055),"84F2ED",(0,0,-36*s),extra=112)
        d.oval((s*.309,.329,-.135),(.216,.103,.048),"51C1EF",(0,0,-29*s),extra=75)
        d.oval((s*.086,.17,0),(.053,.162,.058),"FFD8AB",(0,0,9*s))
        d.oval((s*.113,.052,.032),(.079,.055,.103),"932B86")
        d.oval((s*.187,.459,.065),(.057,.158,.058),"FFD8AB",(0,0,47*s))
    d.loft([(.227,0,.02,.02),(.255,0,.258,.21),(.29,0,.245,.194),
            (.48,0,.107,.09),(.585,0,.128,.109)],"E33B91")
    d.oval((0,.414,.012),(.165,.034,.127),GOLD)
    d.oval((0,.74,-.068),(.337,.324,.265),"8B347E")
    d.oval((0,.724,.048),(.292,.273,.263),"FFD5AD")
    for s in SIDES:
        d.oval((s*.164,.921,.159),(.19,.105,.108),"C94384",(0,0,-27*s))
        d.oval((s*.091,1.048,0),(.071,.191,.084),"49BB91",(0,0,-39*s))
        d.oval((s*.183,.653,.242),(.048,.023,.026),ROSE)
    d.oval((0,1.041,.136),(.092,)*3,GOLD,extra=136)
    eyes(d,.116,.731,.282)
    d.oval((0,.637,.298),(.027,.034,.016),INK)
    yield d

    for mouse in (True,False):
        d=Model("mouse" if mouse else "hamster")
        fur="8884BE" if mouse else "E79742"
        if mouse:
            d.sweep([(0,.18,-.14,.034),(-.36,.051,-.11,.029),(-.538,.2,0,.022),(-.48,.33,.03,.009)],ROSE)
        d.oval((0,.351,0),(.286 if mouse else .418,.334,.292),fur)
        d.oval((0,.331,.105),(.232 if mouse else .349,.27,.231),CREAM)
        for s in SIDES:
            r=.212 if mouse else .116
            d.oval((s*.291,.851,-.062),(r,r,.091),fur)
            d.oval((s*.291,.851,.004),(r*.72,r*.72,.051),ROSE)
            d.oval((s*.168,.069,.128),(.112,.067,.132),"FFB998")
            d.oval((s*.146,.326,.307),(.089,.105,.067),"FFB998")
        d.oval((0,.644,0),(.357 if mouse else .421,.315,.317),fur)
        for s in SIDES:
            d.oval((s*.104,.551,.214),(.13 if mouse else .196,.119,.137),CREAM)
            if not mouse:
                d.sweep([(s*.076,.674,.323,.019),(s*.147,.643,.301,.022),(s*.206,.68,.276,.014)],INK)
        d.oval((0,.606,.355),(.06,.042,.039),ROSE)
        if mouse:
            eyes(d,.155,.707,.283)
        yield d

    d=Model("frog")
    green="61CA65"
    for s in SIDES:
        d.oval((s*.275,.218,-.03),(.199,.228,.188),"269966")
        d.oval((s*.307,.064,.103),(.178,.058,.169),green)
    d.oval((0,.344,0),(.309,.291,.26),green)
    d.oval((0,.289,.101),(.252,.235,.191),"FFE8A0")
    d.oval((0,.61,0),(.437,.264,.323),green)
    for s in SIDES:
        d.oval((s*.24,.824,.057),(.187,.2,.202),green)
        d.oval((s*.24,.84,.169),(.148,.153,.128),IVORY)
        d.oval((s*.307,.614,.237),(.07,.041,.042),ROSE)
        d.oval((s*.19,.132,.26),(.077,.132,.082),green)
    eyes(d,.222,.825,.292,.087)
    d.sweep([(-.205,.605,.294,.009),(0,.544,.322,.018),(.205,.605,.294,.009)],INK)
    yield d

    d=Model("ant")
    d.oval((0,.264,-.14),(.227,.237,.249),"6F2044")
    d.oval((0,.369,.024),(.14,.174,.14),"B63744")
    for s in SIDES:
        for i in range(3):
            y=.177+.091*i
            d.sweep([(0,y,.031,.032),(s*.241,y+.057,.037,.033),
                     (s*(.259+i*.057),.051+i*.152,.13,.025)],INK)
        d.sweep([(s*.104,.829,0,.022),(s*.185,1.04,0,.019),(s*.3,1.07,0,.021)],INK)
        d.oval((s*.301,1.07,0),(.049,)*3,GOLD)
    d.oval((0,.68,.08),(.306,.296,.271),"E24C42")
    eyes(d,.114,.702,.334)
    d.oval((0,.576,.341),(.051,.028,.017),INK)
    yield d


if __name__=="__main__":
    models=list(visitors())
    path=Path(__file__).resolve().parents[1]/"Assets/Resources/Visitors.bytes"
    with path.open("wb") as out:
        out.write(b"HSD1"+bytes([len(models)]))
        for model in models:
            model.save(out)
