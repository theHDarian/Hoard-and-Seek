"""Extra HSD1 props for the standalone shield briefing. Run with python -B Art/knight.py."""
from pathlib import Path
from sculpt import Model, blend
from dragons import SIDES, GOLD, LEMON, CREAM


def props():
    steel,edge,navy="A2C9E9","E3F3F9","1B2542"
    d=Model("knight")
    # Boots, surcoat, cloak and the small free hand waiting for a shield.
    d.loft([(.07,-.08,.3,.08),(.12,-.08,.30,.065),(.49,-.05,.16,.06)],"B82A53")
    d.oval((0,.304,0),(.185,.211,.14),"2964BD",power_y=.6)
    d.oval((0,.243,0),(.19,.03,.151),GOLD)
    for s in SIDES:
        d.oval((s*.108,.09,.032),(.09,.096,.146),navy,power_y=.6)
        d.oval((s*.191,.40,0),(.096,.091,.139),steel)
        d.oval((s*.248,.32,.052),(.068,.093,.067),navy)
        d.oval((s*.267,.272,.087),(.085,.087,.088),edge)
    d.oval((0,.401,.015),(.24,.052,.187),"D92955")
    d.oval((0,.388,.205),(.044,.052,.024),LEMON,(0,0,45),power_x=.3,power_y=.3)
    # Oversized closed helm with a swept scarlet feather and brass rivets.
    d.oval((0,.69,0),(.332,.302,.302),steel,n=28,m=16,power_y=.73)
    d.oval((0,.679,.19),(.343,.137,.153),navy,n=26,power_y=.5)
    for s in SIDES:
        d.oval((s*.099,.673,.343),(.031,.063,.014),CREAM,extra=240)
        d.oval((s*.32,.697,.079),(.053,.063,.056),GOLD,extra=150)
    d.oval((0,.811,.118),(.369,.034,.257),edge,extra=91)
    d.oval((0,.482,.087),(.286,.029,.203),GOLD)
    d.sweep([(0,.814,.349,.019),(0,.917,.275,.031),(0,.973,.117,.032),(0,.99,0,.04)],GOLD)
    d.oval((0,1,0),(.072,.07,.079),GOLD)
    d.sweep([(0,1,0,.034),(.04,1.132,-.03,.073),(.197,1.157,-.121,.092),
             (.32,1.054,-.154,.051),(.422,1.063,-.178,.002)],"F02D4D")
    yield d
    for name,shade in (("mist","87DCCB"),("cloud","FFF4D2")):
        d=Model(name)
        d.oval((0,0,0),(.54,.5,.5),lambda u,t,p:blend(shade,CREAM,t*.54),n=12,m=8)
        yield d


if __name__=="__main__":
    parts=list(props())
    with (Path(__file__).resolve().parents[1]/"Assets/Resources/Errand.bytes").open("wb") as out:
        out.write(b"HSD1"+bytes([len(parts)]))
        for model in parts:
            model.save(out)
