"""One in-memory RGB square per request from the room host. No capture or disk output."""
import json
import sys
from judges import Judge, SIZE, png
from play import COLOURS
from collector import observe


def inspect(judge,frame,index):
    if index==4:
        # The observer never receives the story, player, clock or target.
        seen,_=observe(judge,frame)
        return seen.shape,seen.body,seen.tip
    r=judge.evaluate(png(frame),COLOURS[index],revised=True)
    # Never share the model's free-form text. Map to basic illustrations.
    noun=r.detail.split(" · ")[0].lower()
    allowed="cup mug glass book bottle jar box bag package sponge ball cable can controller device toy pen lid".split()
    label=next((w for w in noun.split() if w in allowed),"treasure")
    return label,r.grade,r.tone


if __name__=="__main__":
    judge=Judge("Qwen")
    try:
        judge.start()
        judge.evaluate(png(bytes((45,80,190))*384**2),"BLUE",revised=True)
        print("ready",flush=True)
        while tag:=sys.stdin.buffer.read(1):
            frame=sys.stdin.buffer.read(SIZE)
            if len(frame)!=SIZE:
                break
            try:
                print(json.dumps(inspect(judge,frame,tag[0])),flush=True)
            except Exception:
                print("[]",flush=True)
            finally:
                frame=None
    finally:
        judge.close()
