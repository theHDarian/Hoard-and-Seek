"""Gold-trimmed miniature stand-ins, centred for rotation about the prop."""
from pathlib import Path
from sculpt import Model
from regalia import circle, GOLD, AQUA, BLUE, CREAM, LEMON


def props():
    d=Model("quill")
    d.sweep([(-.50,0,0,.018),(-.42,0,0,.052),(.33,0,0,.054),(.46,0,0,.038)],AQUA)
    for x in (-.39,.36):
        d.oval((x,0,0),(.033,.069,.069),GOLD)
    d.oval((.459,0,0),(.071,)*3,LEMON,extra=198)
    yield d

    d=Model("quilt")
    for y,c in ((-.085,"8C4087"),(.035,"EE6884")):
        d.oval((0,y,0),(.49,.124,.333),c,power_x=.45,power_y=.67)
    for x in (-.30,-.10,.10,.30):
        d.oval((x,.014,.33),(.04,.04,.025),GOLD,(0,0,45),power_y=.3,power_x=.3)
    yield d

    d=Model("scoop")
    d.sweep([(-.47,0,0,.061),(-.32,0,0,.047),(.16,0,0,.032)],GOLD)
    d.oval((-.46,0,.024),(.049,.044,.046),AQUA)
    d.oval((.26,0,0),(.239,.167,.068),"9DCBEF")
    d.oval((.26,0,.039),(.202,.138,.051),BLUE)
    yield d

    d=Model("twine")
    d.sweep([(-.5,.03,0,.039),(-.26,-.031,0,.039),(0,-.054,0,.04),
             (.33,-.005,0,.04),(.5,.027,0,.039)],"F45B82")
    for x in (-.467,.467):
        d.oval((x,.02,0),(.055,)*3,GOLD)
    yield d

    d=Model("marble")
    d.oval((0,0,0),(.45,)*3,BLUE,n=22,m=13)
    circle(d,0,0,0,.441,.026,GOLD)
    d.oval((-.142,.189,.366),(.077,.096,.04),CREAM,(-24,-19,0))
    yield d

    d=Model("stopper")
    d.oval((0,0,0),(.468,.468,.11),"E84954",power_y=1,n=24,m=16)
    for r in (.22,.443):
        circle(d,0,0,.08,r,.025,GOLD)
    yield d

    d=Model("flask")
    d.loft([(-.49,0,.19,.19),(-.41,0,.246,.246),(.096,0,.23,.23),
            (.274,0,.11,.11),(.401,0,.113,.113)],AQUA)
    d.oval((0,-.107,0),(.25,.154,.25),BLUE,power_y=.22)
    d.oval((0,.408,0),(.148,.074,.148),GOLD,power_y=.27)
    yield d


if __name__=="__main__":
    models=list(props())
    path=Path(__file__).resolve().parents[1]/"Assets/Resources/Conjure.bytes"
    with path.open("wb") as out:
        out.write(b"HSD1"+bytes([len(models)]))
        for model in models:
            model.save(out)
