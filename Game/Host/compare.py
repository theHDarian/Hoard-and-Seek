"""Side-by-side local PS3 Eye trial. Run with python -B Host/compare.py."""
from collections import Counter
import json
import os
import queue
import statistics
import threading
import time
import tkinter as tk

from hybrid import hybrid
from judges import Judge, CHECKS, png, original
from play import BASE, Eye, Preview

REPORT = BASE / "Evidence/hoard-hybrid.json"
NAMES = ("M1", "Revised", "Hybrid")
BG, CARD, GOLD, MINT, WHITE = "#102336", "#1a3547", "#ffce70", "#8be7c6", "#f4f0e6"


def grade(results):
    return results["Hybrid"].grade if "Hybrid" in results else "retry"


def elder(results, target, second):
    verdict=grade(results)
    if second:
        if verdict=="retry":
            return "Still a mystery, little dragon. No verdict this time."
        return "Aha! My golden lens has had its second look."
    answers={results[n].grade for n in NAMES[1:] if n in results}
    if verdict=="retry" or len(results)<len(NAMES):
        return "One more look, little dragon! Centre it in even light."
    if len(answers)>1:
        return "My lens is torn! Turn the same treasure a little for me."
    if verdict=="absent" and target=="YELLOW" and any(
            r.tone in ("beige","white","grey","clear","other") for r in results.values()):
        return "Is that a glint of gold? Tilt it towards the light for me."
    return {"strong":"A prize for my vault!","partial":"A little of what I seek. Worth a few coins!",
            "absent":"My lens sees another colour. Care to show me again?"}[verdict]


class Stats:
    def __init__(self):
        self.trials = 0
        self.scored = 0
        self.retries = 0
        self.followups = Counter()
        self.grades = {name:Counter() for name in NAMES}
        self.times = {name:[] for name in NAMES}

    def add(self,target,expected,results):
        self.trials+=1
        self.scored+=int(expected!="unsure")
        for name,r in results.items():
            outcome = ("match" if r.grade in ("strong","partial") else r.grade)
            counts = self.grades[name]
            counts[f"{target}/{expected}/{r.grade}"]+=1
            counts["correct"]+=int(outcome==expected)
            self.times[name].append(r.seconds)

    def summary(self):
        def stats(name):
            t=self.times[name]
            return {"counts":dict(self.grades[name]),"completed":len(t),
                    "median_s":round(statistics.median(t),3) if t else None,
                    "max_s":round(max(t),3) if t else None}
        return {"source":"PS3 Eye","trials":self.trials,"scored":self.scored,"exposure_retries":self.retries,
                "second_looks":dict(self.followups),
                "results":{n:stats(n) for n in NAMES}}

    def save(self):
        REPORT.parent.mkdir(parents=True,exist_ok=True)
        tmp=REPORT.with_suffix(".tmp")
        tmp.write_text(json.dumps(self.summary(),indent=2),encoding="utf-8")
        os.replace(tmp,REPORT)


def main():
    root=tk.Tk()
    root.title("Hoard & Seek  /  Judge comparison")
    root.configure(bg=BG,padx=18,pady=14)
    root.resizable(False,False)
    side=384 if root.winfo_screenheight()>=840 else 192
    left=tk.Frame(root,bg=BG)
    right=tk.Frame(root,bg=BG)
    left.grid(row=0,column=0,sticky="nw",padx=(0,20))
    right.grid(row=0,column=1,sticky="nw")

    def label(parent,text,size=11,colour=WHITE,**kwargs):
        w=tk.Label(parent,text=text,bg=BG,fg=colour,font=("Segoe UI",size,"bold"),
                   anchor="w",justify="left",**kwargs)
        w.pack(fill="x",pady=3)
        return w

    def button(parent,text,cmd,primary=False):
        return tk.Button(parent,text=text,font=("Segoe UI",11,"bold"),command=cmd,
                         relief="flat",bg=GOLD if primary else CARD,fg=BG if primary else WHITE,
                         disabledforeground="#7d8792",pady=6,padx=10)

    label(left,"Hoard & Seek",19,GOLD)
    feed=label(left,"PS3 Eye  /  Camera off",10,MINT)
    preview=Preview(left,side)
    outline=preview.canvas.create_rectangle(0,0,0,0,outline=MINT,width=2,dash=(6,3),state="hidden")
    def toggle_region():
        visible=preview.canvas.itemcget(outline,"state")=="normal"
        preview.canvas.itemconfigure(outline,state="hidden" if visible else "normal")
        region_button.configure(text="Show measured area" if visible else "Hide measured area")
    region_button=button(left,"Show measured area",toggle_region)
    region_button.configure(state="disabled",pady=3)
    region_button.pack(fill="x")
    label(left,"Only the frozen square is judged.\nNo uploads or image files.",10,WHITE)
    label(right,"The Treasure Hunter",17,GOLD)
    target=tk.StringVar(value="YELLOW")
    options=tk.Frame(right,bg=BG)
    options.pack(fill="x",pady=(2,6))
    choices=[]
    for colour in ("YELLOW","RED","BLUE","GREEN"):
        w=tk.Radiobutton(options,text=colour.title(),value=colour,variable=target,indicatoron=False,
                         font=("Segoe UI",10,"bold"),width=8,pady=5,bg=CARD,fg=WHITE,
                         selectcolor="#397365",activebackground="#397365",activeforeground=WHITE,
                         relief="flat",highlightthickness=0)
        w.pack(side="left",padx=(0,4),expand=True,fill="x")
        choices.append(w)
    status=label(right,"Preparing the local models…",11,MINT,wraplength=390,height=3)
    cards={}
    for name,caption in zip(NAMES,("M1  ·  Whole square","Revised  ·  Qwen without colour examples","Hybrid  ·  Revised + region colour check")):
        box=tk.Frame(right,bg=CARD,padx=10,pady=3)
        box.pack(fill="x",pady=3)
        h=label(box,caption,10,GOLD)
        h.configure(bg=CARD)
        result=label(box,"Waiting",11,WHITE,wraplength=382,height=2)
        result.configure(bg=CARD)
        cards[name]=result
    footer=label(right,"0 comparisons",10,MINT)
    actions=tk.Frame(root,bg=BG)
    actions.grid(row=1,columnspan=2,sticky="ew",pady=(10,0))

    eye=Eye()
    jobs=queue.Queue()
    events=queue.Queue()
    stop=threading.Event()
    stats=Stats()
    mode="loading"
    still=None
    expiry=0
    second=False
    first={}
    expectation=None

    def worker():
        judge=Judge("Qwen")
        try:
            if not CHECKS.exists():
                events.put(("error","Build Tests/Checks.csproj first."))
                return
            events.put(("info","Loading Qwen locally. The camera is off."))
            judge.start(stop)
            if stop.is_set():
                return
            events.put(("info","Warming up Qwen with a generated image."))
            judge.evaluate(png(bytes((76,130,215))*384**2),"BLUE",revised=True)
            events.put(("ready",None))
            while not stop.is_set():
                task=jobs.get()
                if task is None:
                    break
                rgb,colour,expected=task
                del task
                try:
                    results={"M1":original(rgb,colour)}
                    if results["M1"].grade=="retry":
                        events.put(("retry",None))
                        continue
                    picture=png(rgb)
                    events.put(("info","Reading the item with Qwen…"))
                    try:
                        base=judge.evaluate(picture,colour,revised=True)
                        results["Revised"]=base
                        if stop.is_set():
                            return
                        events.put(("info","Locating the item and measuring its colours…"))
                        results["Hybrid"]=hybrid(judge,picture,rgb,colour,base)
                    except Exception:
                        # Keep valid results on locator failure. Never log model responses.
                        pass
                    events.put(("result",(colour,expected,results)))
                finally:
                    rgb=picture=None
        except Exception as e:
            events.put(("error",f"Local test stopped ({type(e).__name__}). Check the files and GPU."))
        finally:
            judge.close()

    def clear():
        nonlocal still
        still=None
        preview.canvas.itemconfigure(outline,state="hidden")
        region_button.configure(state="disabled",text="Show measured area")
        preview.canvas.itemconfigure(preview.photo,image="")
        preview.canvas.itemconfigure(preview.copy,text="Camera off")
        preview.image=preview.tick=None

    def change(stage,text):
        nonlocal mode
        mode=stage
        root.title(f"Hoard & Seek  /  Hybrid comparison  /  {stage.title()}  /  {stats.trials} tested")
        status.configure(text=text)
        for widget in choices:
            widget.configure(state="disabled" if second or stage in ("busy","loading","result") else "normal")
        for widget in actions.winfo_children():
            widget.destroy()
        def action(text,cmd,primary=False):
            w=button(actions,text,cmd,primary)
            w.pack(side="left",padx=(0,6),fill="x",expand=True)
        if stage=="ready":
            action("Start camera",start,True)
        if stage=="result":
            if not second:
                action("Second look",lambda:start(True),True)
            action("Next test",start,True)
            action("Clear image",reset)
        if stage=="live":
            action("Freeze square",freeze,True)
            action("Camera off",reset)
        if stage=="review" and second:
            action("Offer second view",lambda:submit(expectation),True)
            action("Retake",lambda:start(True))
            action("Cancel",reset)
        elif stage=="review":
            action("Should match",lambda:submit("match"),True)
            action("Should miss",lambda:submit("absent"))
            action("Unsure",lambda:submit("unsure"))
            action("Poor image",lambda:submit("retry"))
            action("Retake",start)
        action("Close",close)

    def reset():
        nonlocal second,first
        second=False
        first={}
        eye.stop()
        clear()
        feed.configure(text="PS3 Eye  /  Camera off")
        change("ready","Choose a target colour. Start the camera and frame one item.")

    def start(again=False):
        nonlocal expiry,second,first
        second=again
        if not again:
            first={}
        clear()
        for card in cards.values():
            card.configure(text="Waiting")
        eye.start()
        expiry=time.monotonic()+60
        feed.configure(text="PS3 Eye  /  Waiting for image")
        change("live","Same item, same colour. Tilt it in even light and freeze again." if second else
               "Centre one item, then freeze the square. The camera stops automatically after 60 seconds.")

    def freeze():
        nonlocal still,expiry
        # Freeze exactly the displayed image, even if FFmpeg delivered another since refresh.
        if still is None or preview.tick is None or time.monotonic()-preview.tick>.45:
            status.configure(text="No fresh frame. Wait for the camera and try again.")
            return
        eye.stop()
        expiry=time.monotonic()+60
        feed.configure(text="Frozen  /  Camera off")
        change("review","Check the new angle. Only this view will be judged again." if second else
               "Unsure compares without scoring. Poor image means you expect a retry. Qwen sees neither your choice nor the target.")

    def submit(expected):
        nonlocal still,expectation
        expectation=expected
        jobs.put((still,target.get(),expected))
        still=None
        change("busy","Comparing locally…")

    def close():
        stop.set()
        jobs.put(None)
        eye.stop()
        clear()
        root.destroy()

    def refresh():
        nonlocal still,first
        if mode in ("live","review") and time.monotonic()>expiry:
            reset()
        if mode=="live":
            # Read a single immutable snapshot so the displayed and submitted frames agree.
            current=eye.latest
            if preview.show(current):
                still=current[1]
                feed.configure(text="PS3 Eye  /  Live")
            else:
                still=None
                feed.configure(text="No fresh image")
                if eye.error:
                    status.configure(text=eye.error)
        while not events.empty():
            name,value=events.get_nowait()
            if name=="info":
                status.configure(text=value)
            elif name=="ready":
                reset()
            elif name=="error":
                clear()
                change("error",value)
            elif name in ("retry","result"):
                feed.configure(text=("Second view" if second else "First view")+"  /  Camera off")
                if name=="retry":
                    stats.retries+=1
                    if second:
                        stats.followups[grade(first)+"->retry"]+=1
                    change("result","Exposure failed. No verdict." if second else "Too dark or bright for my lens! Try a second look in even light.")
                else:
                    colour,expected,results=value
                    measured=results.get("Hybrid")
                    if measured and measured.region:
                        preview.canvas.coords(outline,*(v*side/384 for v in measured.region))
                        region_button.configure(state="normal")
                    if second:
                        stats.followups[grade(first)+"->"+grade(results)]+=1
                    else:
                        stats.add(colour,expected,results)
                        first=results
                    for key,card in cards.items():
                        r=results.get(key)
                        prior=(first[key].grade.title() if key in first else "Retry")+" → " if second else ""
                        card.configure(text=f"{prior}{r.grade.title()}   {r.seconds:.2f}s\n{r.detail}" if r
                                       else "No valid result. Retry.")
                    footer.configure(text=("First   " + "  ".join(
                        f"{key} {stats.grades[key]['correct']}/{stats.scored}" for key in NAMES))
                        if stats.scored else "No scored trials yet")
                    verdict="Unsure (unscored)" if expected=="unsure" else f"Expected {expected}"
                    change("result",f"{colour.title()}  •  {verdict}\n{elder(results,colour,second)}")
                try:
                    stats.save()
                except OSError:
                    status.configure(text="Results available here only. Could not write aggregate counts.")
        root.after(65,refresh)

    root.protocol("WM_DELETE_WINDOW",close)
    clear()
    change("loading","Starting Qwen…")
    thread=threading.Thread(target=worker)
    thread.start()
    try:
        refresh()
        root.mainloop()
    finally:
        stop.set()
        jobs.put(None)
        eye.stop()
        thread.join()


if __name__=="__main__":
    main()
