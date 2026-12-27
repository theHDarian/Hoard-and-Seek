"""One in-memory RGB square per request from the room host. No capture or disk output."""
import json
import sys
from judges import Judge, SIZE, png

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
                target=("RED","BLUE","GREEN","YELLOW")[tag[0]]
                r=judge.evaluate(png(frame),target,revised=True)
                # Never share the model's free-form text. Map to basic illustrations.
                noun=r.detail.split(" · ")[0].lower()
                allowed="cup mug glass book bottle jar box bag package sponge ball cable can controller device toy pen lid".split()
                label=next((w for w in noun.split() if w in allowed),"treasure")
                print(json.dumps([label,r.grade,r.tone]),flush=True)
            except Exception:
                print("[]",flush=True)
            finally:
                frame=None
    finally:
        judge.close()
