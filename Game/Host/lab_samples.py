"""Non-photographic controls. Generated in memory, never taken from the camera."""
from PIL import Image, ImageDraw

NAMES = ("Printed cap", "Pencil", "Teacup", "Gold ring", "Ruler", "Striped sock")


def sample(name):
    image = Image.new("RGB", (384, 384), "#a3b5bc")
    draw = ImageDraw.Draw(image)
    if name == "Printed cap":
        draw.ellipse((55,55,331,331),fill="#8e1329")
        draw.ellipse((60,58,326,324),fill="#cf2732",outline="#fc6667",width=7)
        draw.ellipse((109,107,277,275),outline="#fff4d4",width=11)
        draw.polygon([(193,69),(174,96),(211,96)],fill="#ffd763")
    elif name == "Pencil":
        draw.rectangle((171,76,213,338),fill="#e58429")
        draw.rectangle((181,76,200,338),fill="#ffd44c")
        draw.polygon([(171,76),(192,26),(213,76)],fill="#ffdcab")
        draw.polygon([(185,43),(192,26),(199,43)],fill="#323338")
        draw.rectangle((171,306,213,319),fill="#677483")
        draw.rectangle((171,320,213,346),fill="#da5452")
    elif name == "Teacup":
        draw.ellipse((220,132,349,260),outline="#174f8c",width=22)
        draw.ellipse((103,268,236,308),fill="#163971")
        draw.pieslice((46,-24,292,296),0,180,fill="#2273ac")
        draw.ellipse((46,83,292,181),fill="#123052",outline="#fefbe8",width=9)
        draw.arc((64,103,274,169),194,342,fill="#2f6891",width=9)
        draw.arc((56,132,282,225),0,180,fill="#ffc952",width=6)
    elif name == "Gold ring":
        draw.ellipse((61,61,323,323),outline="#90500e",width=46)
        draw.ellipse((63,59,321,317),outline="#f4aa21",width=38)
        draw.arc((69,64,315,310),173,327,fill="#ffed85",width=9)
    elif name == "Ruler":
        draw.rounded_rectangle((30,150,354,234),5,fill="#fcc946",outline="#964913",width=4)
        for i in range(31):
            draw.line((42+i*10,152,42+i*10,174 if i%5 else 193),fill="#442415",width=3)
    elif name == "Striped sock":
        pink, toe = "#d34c7b", "#ffacbd"
        draw.rectangle((167,50,282,248),fill=pink)
        draw.line((220,234,104,295),fill=pink,width=107)
        draw.ellipse((173,184,282,293),fill=pink)
        draw.ellipse((49,240,158,349),fill=toe)
        draw.pieslice((171,181,282,293),268,80,fill=toe)
        draw.rounded_rectangle((158,38,291,93),9,fill=toe)
        for x in range(167,291,11):
            draw.line((x,43,x,88),fill="#dc6d8b",width=3)
        for y in (113,143):
            draw.rectangle((167,y,282,y+14),fill="#fff1d8")
        for x,y in ((209,187),(169,244),(123,272)):
            draw.ellipse((x-8,y-8,x+8,y+8),fill="#fff1d8")
    else:
        raise ValueError("Unknown sample")
    return image.tobytes()
