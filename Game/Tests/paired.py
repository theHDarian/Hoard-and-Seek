"""Camera-free paired comparison on generated offerings."""
from prompt_trials import patterns, Judge, png
from hue_trials import offerings
from hybrid import hybrid
import statistics

if __name__=="__main__":
    j=Judge("Qwen")
    times=[[],[]]
    hits=[0,0]
    try:
        j.start()
        for label,rgb,target,expected in [*patterns(),*offerings()]:
            pic=png(rgb)
            a=j.evaluate(pic,target,revised=True)
            b=hybrid(j,pic,rgb,target,a)
            print(label,expected,a.grade,b.grade,b.detail,flush=True)
            for i,r in enumerate((a,b)):
                times[i].append(r.seconds)
                hits[i]+=r.grade==expected
        print("Revised and Hybrid exact",hits,len(times[0]),"median",[statistics.median(t[1:]) for t in times])
    finally:
        j.close()
