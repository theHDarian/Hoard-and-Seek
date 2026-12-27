"""Generated controls only. Compare actual room and panel calls under simulated light."""
from vision import Judge, png, square
from room_judge import inspect
from play import COLOURS
from hybrid import hybrid


def trials():
    for name,colour,target in [
        ("red", (208,46,40), "RED"),("navy",(45,65,126),"BLUE"),
        ("green",(29,145,62),"GREEN"),("sage",(164,184,158),"GREEN"),
        ("yellow",(232,203,42),"YELLOW"),("muted",(196,180,109),"YELLOW"),
        ("neutral",(205,205,205),"YELLOW"),("orange",(228,126,23),"YELLOW")]:
        rgb=square(colour,(136,136,136))
        for light,gains in [("base",(1,1,1)),("dim",(.42,.42,.42)),("cool",(.36,.42,.53))]:
            sample=bytearray(rgb)
            for i,gain in enumerate(gains):
                sample[i::3]=rgb[i::3].translate(bytes(round(c*gain) for c in range(256)))
            yield name,light,bytes(sample),target


if __name__=="__main__":
    judge=Judge("Qwen")
    same=total=0
    try:
        judge.start()
        print("object light room-tone room-grade revised hybrid")
        for name,light,rgb,target in trials():
            _,grade,tone=inspect(judge,rgb,COLOURS.index(target))
            picture=png(rgb)
            base=judge.evaluate(picture,target,revised=True)
            extra=hybrid(judge,picture,rgb,target,base)
            same+=(grade,tone)==(base.grade,base.tone)
            total+=1
            print(name,light,tone,grade,base.grade,extra.grade,flush=True)
        print("Room and Revised agree on grade and dominant colour",same,"of",total)
    finally:
        judge.close()
