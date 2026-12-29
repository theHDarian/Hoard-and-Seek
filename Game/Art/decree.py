"""Small ceremonial props for the Sovereign, in the same HSD1 palette as the court."""
from pathlib import Path
from math import sin,cos
from sculpt import Model,TAU
from regalia import GOLD,LEMON,CREAM,WOOD,RED,BLUE,MOSS,WHITE,token,circle,treasures


def props():
    d=Model("writ")
    d.oval((0,0,0),(.42,.494,.03),"FFE4A8",power_x=.12,power_y=.12,n=24,m=14)
    for s in (-1,1):
        d.oval((0,.49*s,0),(.48,.066,.066),"D4833F",power_x=.23,power_y=.7)
        d.oval((0,.495*s,.041),(.43,.049,.043),CREAM,power_x=.2,power_y=.7)
        for end in (-1,1):
            d.oval((.47*end,.49*s,0),(.046,.087,.087),GOLD)
        d.oval((.34*s,0,.032),(.008,.405,.008),GOLD)
    for y,w in [(.36,.176),(.25,.234),(.177,.256),(.104,.197),(.031,.237)]:
        d.oval((0,y,.034),(w,.014,.007),WOOD,power_x=.4)
    for s in (-1,1):
        d.oval((.073*s,-.293,.047),(.052,.134,.017),"902444",(0,0,22*s),power_y=.25)
    d.oval((0,-.19,.068),(.138,.138,.05),RED)
    circle(d,0,-.19,.109,.108,.012,GOLD)
    d.oval((0,-.19,.124),(.051,.067,.014),LEMON,(0,0,45),power_y=.2,power_x=.2)
    yield d

    d=Model("circlet")
    for y,r,c,w in [(0,.49,"842151",.109),(-.085,.50,GOLD,.021),(.085,.50,GOLD,.023)]:
        token(d,y,r,c,h=w)
    for i in range(8):
        a=TAU*i/8
        x,z=.49*sin(a),.49*cos(a)
        d.oval((x,.121,z),(.097,.119,.036),GOLD,(0,i*45,45),power_y=.3,power_x=.3)
        d.oval((x*1.065,.12,z*1.065),(.055,.07,.03),"48FFDC",(0,i*45,45),extra=140)
    yield d

    d=Model("teardrop")
    d.loft([(-.47,0,.01,.01),(-.34,0,.238,.238),(-.082,0,.236,.236),
            (.18,0,.121,.121),(.48,0,.007,.007)],"4EDBFF",n=12)
    d.oval((-.103,-.194,.207),(.046,.096,.037),CREAM,extra=200)
    yield d

    # Keep the motifs in Juniper's pitches legible when the cutout becomes a prop.
    for d in treasures():
        if d.name=="mug":
            d.name="starcup"
            for angle in (-.72,0,.72):
                x,z=.399*sin(angle),.399*cos(angle)
                for i in range(5):
                    a=TAU*i/5
                    dx=.128*sin(a)
                    d.sweep([(x,.691,z,.055),
                             (x+dx*cos(angle),.691+.128*cos(a),z-dx*sin(angle),.003)],
                            WHITE,n=6,steps=1,extra=165)
            yield d
        elif d.name=="crown":
            d.name="heartcrown"
            for s in (-1,1):
                d.oval((.056*s,.284,.492),(.082,.14,.036),RED,(0,0,-36*s))
            d.oval((-.065,.361,.523),(.025,.015,.01),CREAM)
            yield d
            break

    d=Model("fernbook")
    for z,col in ((-.101,MOSS),(0,"FFE8C0"),(.119,MOSS)):
        d.oval((0,.55,z),(.409,.521,.081),col,n=18,m=10,power_y=.18,power_x=.23)
    d.oval((-.333,.556,.014),(.088,.526,.213),BLUE,power_y=.2,power_x=.29)
    d.sweep([(.062,.244,.214,.021),(.062,.874,.214,.009)],GOLD)
    for i in range(3):
        for s in (-1,1):
            d.oval((.062+s*(.099-.014*i),.404+i*.148,.215),
                   (.049,.142-.014*i,.019),LEMON,(0,0,-50*s))
    d.oval((.062,.824,.214),(.054,.108,.02),LEMON)
    yield d


if __name__=="__main__":
    parts=list(props())
    with (Path(__file__).resolve().parents[1]/"Assets/Resources/Decree.bytes").open("wb") as out:
        out.write(b"HSD1"+bytes([len(parts)]))
        for model in parts:
            model.save(out)
