"""Additional generated shapes for testing near colours and prominent parts."""
from prompt_trials import Judge, png, original


def offerings():
    def draw(shape):
        return bytes(c for y in range(384) for x in range(384)
                     for c in (shape(x,y) or (172,171,174)))

    def watch(x,y):
        radius=(x-192)**2+(y-192)**2
        if radius < 12**2: return (241,195,26)
        if radius < 78**2: return (240,240,240)
        if radius < 88**2 or (140<x<244 and 24<y<360): return (38,41,48)

    def pencil(x,y):
        if 75<=x<336 and 168<y<216: return (241,129,24)
        if 36<=x<75 and abs(y-192)<(x-36)*.6: return (49,47,46) if x<46 else (203,172,143)

    def bag(x,y):
        if 69<x<315 and 123<y<330: return (179,45,41) if y<242 else (22,79,171)
        if y<=123 and 62**2<(x-192)**2+(y-123)**2<78**2: return (93,58,41)

    def shirt(x,y):
        if 145<x<239 and y<88: return None
        if (100<x<284 and 60<y<334) or (45<x<339 and 68<y<156): return (34,144,139)

    def balloon(x,y):
        if ((x-192)/104)**2+((y-146)/121)**2<1: return (244,224,134)
        if y>=266 and abs(x-192)<2: return (68,68,68)

    yield "watch dot",draw(watch),"YELLOW","absent"
    yield "orange pencil",draw(pencil),"YELLOW","absent"
    yield "two-tone bag",draw(bag),"BLUE","partial"
    yield "teal shirt",draw(shirt),"GREEN","absent"
    yield "pale balloon",draw(balloon),"YELLOW","strong"


if __name__=="__main__":
    judge=Judge("Qwen")
    try:
        judge.start()
        for title,frame,target,expected in offerings():
            image=png(frame)
            grades=[original(frame,target).grade]
            for i in range(3):
                grades.append(judge.evaluate(image,target,refined=i==1,size_based=i==2).grade)
            print(title,expected,"|",*grades,flush=True)
    finally:
        judge.close()
