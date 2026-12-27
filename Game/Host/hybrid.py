"""Local second pass. Locate the offering without revealing the target or first answer."""
import colorsys
import json
import time
from judges import Result, SIZE, COLOURS

LOCATE = """Locate the single foreground item presented near the centre, excluding hands
and background. Return bbox_2d as a tight bounding box around the whole item,
including its lid or panels, in [left, top, right, bottom] order on a 0 to 1000
scale relative to the image. If no distinct item is visible use [0,0,0,0]."""
BOX = {"type":"object","additionalProperties":False,"required":["bbox_2d"],
       "properties":{"bbox_2d":{"type":"array","minItems":4,"maxItems":4,
                                "items":{"type":"integer"}}}}


def bounds(raw):
    data=json.loads(raw)
    if not isinstance(data,dict) or set(data)!={"bbox_2d"}:
        raise ValueError("Missing box")
    box=data["bbox_2d"]
    if (not isinstance(box,list) or len(box)!=4 or
            any(type(n) is not int or not 0<=n<=1000 for n in box)):
        raise ValueError("Invalid coordinates")
    l,t,r,b=[round(n*384/1000) for n in box]
    if r<l or b<t:
        raise ValueError("Reversed box")
    if min(r-l,b-t)<24:
        return None
    return l,t,r,b


def tone(r,g,b):
    # Average small blocks first to reduce sensor grain. Leave gaps at hue boundaries.
    if max(r,g,b)<36 or max(r,g,b)-min(r,g,b)<12:
        return None
    h,s,_=colorsys.rgb_to_hsv(r,g,b)
    if s<.095:
        return None
    h*=360
    if h>=342 or h<=13: return "red"
    if 42<=h<=70: return "yellow"
    if 80<=h<=159: return "green"
    if 199<=h<=250: return "blue"
    return None


def inset(box):
    l,t,r,b=box
    dx,dy=(r-l)//16,(b-t)//16
    left,top=l+dx,t+dy
    return left,top,left+3*((r-dx-left)//3),top+3*((b-dy-top)//3)


def coverage(rgb,box):
    l,t,r,b=inset(box)
    counts=dict.fromkeys((c.lower() for c in COLOURS),0)
    total=0
    for y in range(t,b,3):
        for x in range(l,r,3):
            i=(384*y+x)*3
            block=rgb[i:i+9]+rgb[i+1152:i+1161]+rgb[i+2304:i+2313]
            colour=tone(*(sum(block[k::3])/9 for k in range(3)))
            if colour:
                counts[colour]+=1
            total+=1
    return {c:n/total for c,n in counts.items()}


def hybrid(judge,picture,rgb,target,base):
    if len(rgb)!=SIZE or target not in COLOURS:
        raise ValueError("Invalid offering")
    start=time.perf_counter()
    raw,_=judge.infer(picture,LOCATE,BOX)
    box=bounds(raw)
    grade=base.grade
    if box is None or grade=="retry":
        grade="retry"
        detail="No clear item · centre it closer"
    else:
        shares=coverage(rgb,box)
        part=shares[target.lower()]
        # Preserve the semantic answer on weak evidence. Flag direct contradictions.
        if part>=.50:
            grade="strong"
        elif part>=.22 and grade=="absent":
            grade="partial"
        elif grade=="strong" and part<.05 and max(shares.values())>=.60:
            grade="retry"
        if grade=="retry":
            reason="conflicting colours"
        elif grade!=base.grade:
            reason="pixels changed grade"
        elif part>=.22 and grade in ("strong","partial"):
            reason="both see colour"
        else:
            reason="kept Qwen grade"
        detail=f"{target.lower()} {part:.1%} of area · {reason}"
    return Result(grade,base.seconds+time.perf_counter()-start,detail,base.tone,
                  inset(box) if box and base.grade!="retry" else None)
