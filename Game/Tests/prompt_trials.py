"""Camera-free paired Qwen evaluation. All objects here are generated RGB test patterns."""
from vision import Judge, cases, png, original
import statistics


def patterns():
    yield from cases()
    white, dark, neutral = (232,232,233), (42,43,46), (145,145,145)
    red, yellow, blue, green = (204,48,42),(241,202,29),(35,75,181),(37,146,62)
    def render(fn, bg=neutral):
        return bytes(c for y in range(384) for x in range(384) for c in (fn(x,y) or bg))
    def remote(x,y):
        if 125<x<259 and 30<y<354:
            if (x-192)**2+(y-87)**2<15**2: return yellow
            if 135<y<302 and min((x-164)**2,(x-220)**2)+((y-135)%42-21)**2<13**2: return dark
            return white
    def mug(x,y):
        if 64<x<260 and 92<y<307: return red
        if x>=260 and 43**2<(x-260)**2+(y-192)**2<68**2: return red
    def bottle(x,y):
        if 162<x<222 and 35<y<60: return red
        if 162<x<222 and 60<=y<125 or 127<x<257 and 125<=y<341: return green
    def book(x,y):
        if 78<x<306 and 51<y<333:
            if x<91: return dark
            return yellow if y<147 else blue
    yield "remote button",render(remote),"YELLOW","absent"
    yield "red cup",render(mug,blue),"RED","strong"
    yield "cup background",render(mug,blue),"BLUE","absent"
    yield "bottle body",render(bottle),"GREEN","strong"
    yield "bottle cap",render(bottle),"RED","absent"
    yield "book panel",render(book),"YELLOW","partial"
    yield "book body",render(book),"BLUE","strong"
    yield "muted yellow",render(lambda x,y: (196,180,109) if 48<x<336 and 100<y<280 else None),"YELLOW","strong"
    yield "orange disc",render(lambda x,y: (225,126,23) if (x-192)**2+(y-192)**2<115**2 else None),"RED","absent"


def run():
    j=Judge("Qwen")
    counts=[0,0,0,0]
    times=[[],[],[]]
    try:
        j.start()
        j.evaluate(png(bytes((78,115,154))*384**2),"BLUE")
        for idx,(title,rgb,target,expected) in enumerate(patterns()):
            image=png(rgb)
            pair={}
            for v in ((0,1,2) if idx%2==0 else (2,1,0)):
                pair[v]=j.evaluate(image,target,refined=v==1,size_based=v==2)
                times[v].append(pair[v].seconds)
            results=[original(rgb,target),pair[0],pair[1],pair[2]]
            for k,r in enumerate(results):
                counts[k]+=int(r.grade==expected)
            print(title,expected,"|",*(r.grade for r in results),flush=True)
        print("Exact grades /",idx+1,counts,"median s",[round(statistics.median(t),3) for t in times])
    finally:
        j.close()


if __name__=="__main__":
    run()
