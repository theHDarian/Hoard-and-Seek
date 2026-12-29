"""Synthetic lab controls, all generated in memory."""
from PIL import Image, ImageDraw
from lab_samples import sample as existing

FINDS=("Striped sock","Pencil","Comb","Book","Zip","Binder clip","Ruler","Printed cap")
SLIPS=("Slip alone","On cover","Between pages","Book alone")

def sample(name):
    if name not in FINDS+SLIPS:
        raise ValueError("Unknown sample")
    if name in ("Striped sock","Pencil","Ruler","Printed cap"):
        return existing(name)
    im=Image.new("RGB",(384,384),"#a0b6bf")
    d=ImageDraw.Draw(im)
    if name=="Comb":
        d.rounded_rectangle((19,119,365,151),10,"#582442")
        for x in range(26,361,10):
            d.polygon([(x,141),(x+7,141),(x+5,253),(x+2,253)],"#582442")
        d.line((33,128,347,128),"#c66592",4)
    elif name=="Zip":
        d.rectangle((60,14,324,370),"#204c70")
        for s in (-1,1):
            for y in range(26,365,13):
                x=191+s*(10+max(0,156-y)//2)
                d.rounded_rectangle((x-10,y,x+10,y+9),2,"#fce99d",outline="#7f4626")
        d.rounded_rectangle((165,138,219,191),9,"#d8dfdc",outline="#525860",width=5)
        d.rounded_rectangle((176,163,208,247),7,"#bfc9cc",outline="#535960",width=5)
        d.rectangle((185,212,199,237),"#243142")
    elif name=="Binder clip":
        d.polygon([(64,180),(320,180),(310,319),(74,319)],"#161922")
        for a,b in ((76,308),(104,280)):
            path=[(a,177),(a,148),(138,124),(151,52),(169,36),(215,36),(233,52),(246,124),(b,148),(b,177)]
            d.line(path,"#3b4044",14,joint="curve")
            d.line(path,"#e1e7f4",8,joint="curve")
        for x in (58,249):
            d.rounded_rectangle((x,170,x+77,191),8,"#2e3240")
            d.line((x+6,176,x+71,176),"#8199ae",3)
    else:
        def slip(y):
            d.rectangle((194,y,271,y+135),"#fffaf3",outline="#796f63")
            for j in range(10):
                d.line((203,y+15+9*j,255-j%3*8,y+15+9*j),"#605347",2)
            for x in range(205,260,4):
                d.line((x,y+111,x,y+126),"#292420",2)
        if name=="Slip alone":
            slip(104)
        else:
            d.rectangle((38,70,345,284),"#602431")
            d.rectangle((51,90,335,276),"#f6e6bf")
            for y in range(226,276,5):
                d.line((54,y,335,y),"#af9779")
            if name=="Between pages":
                slip(247)
                d.line((187,246,279,246),"#56352a",3)
            d.rounded_rectangle((38,43,345,226),6,"#923240")
            d.rectangle((44,47,68,279),"#6b1633")
            d.rectangle((84,59,325,209),outline="#fcbd58",width=3)
            for y in (101,114,127):
                d.line((131,y,267,y),"#fcbd58",4)
            if name=="On cover":
                slip(64)
    return im.tobytes()
