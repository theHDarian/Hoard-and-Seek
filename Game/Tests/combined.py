"""Generated controls only, including a covered lens and mixed colours."""
from prompt_trials import patterns, Judge, png
from hue_trials import offerings

import statistics

if __name__=="__main__":
    judge=Judge("Qwen")
    try:
        judge.start()
        times=[]
        hits=0
        for label,frame,target,expected in [*patterns(),*offerings()]:
            r=judge.evaluate(png(frame),target,combined=True)
            print(label,expected,r.grade,r.detail,flush=True)
            times.append(r.seconds)
            hits+=r.grade==expected
        print(hits,len(times),statistics.median(times[1:]))
    finally:
        judge.close()
