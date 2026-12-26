"""Side-by-side local PS3 Eye trial. Run with python -B Host/compare.py."""
from collections import Counter
import json
import os
import queue
import statistics
import threading
import time
import tkinter as tk

from judges import Judge, CHECKS, png, original
from play import BASE, Eye, Preview

REPORT = BASE / "Evidence/hoard-qwen-layouts.json"
NAMES = ("M1", "Qwen", "Revised", "Size")
BG, CARD, GOLD, MINT, WHITE = "#102336", "#1a3547", "#ffce70", "#8be7c6", "#f4f0e6"


class Stats:
    def __init__(self):
        self.trials = 0
        self.retries = 0
        self.grades = {name:Counter() for name in NAMES}
        self.times = {name:[] for name in NAMES}

    def add(self,target,expected,results):
        self.trials+=1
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
        return {"source":"PS3 Eye","trials":self.trials,"exposure_retries":self.retries,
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
    label(left,"Only the frozen square is judged.\nNo uploads or image files.",10,WHITE)
    label(right,"Qwen  ·  Prompt comparison",17,GOLD)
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
    for name,caption in zip(NAMES,("M1  ·  Colour coverage","Qwen  ·  Original","Qwen  ·  Revised (strict)","Qwen  ·  Size-based")):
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
            judge.evaluate(png(bytes((76,130,215))*384**2),"BLUE")
            events.put(("ready",None))
            reverse=False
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
                    variants=NAMES[1:]
                    for variant in (reversed(variants) if reverse else variants):
                        if stop.is_set():
                            return
                        events.put(("info",f"Testing {variant if variant!='Qwen' else 'Original'}…"))
                        try:
                            results[variant]=judge.evaluate(picture,colour,refined=variant=="Revised",
                                                           size_based=variant=="Size")
                        except Exception:
                            # Never log HTTP bodies or object descriptions.
                            pass
                    reverse=not reverse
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
        preview.canvas.itemconfigure(preview.photo,image="")
        preview.canvas.itemconfigure(preview.copy,text="Camera off")
        preview.image=preview.tick=None

    def change(stage,text):
        nonlocal mode
        mode=stage
        root.title(f"Hoard & Seek  /  Judges  /  {stage.title()}  /  {stats.trials} tested")
        status.configure(text=text)
        for widget in choices:
            widget.configure(state="disabled" if stage in ("busy","loading","result") else "normal")
        for widget in actions.winfo_children():
            widget.destroy()
        def action(text,cmd,primary=False):
            w=button(actions,text,cmd,primary)
            w.pack(side="left",padx=(0,6),fill="x",expand=True)
        if stage=="ready":
            action("Start camera",start,True)
        if stage=="result":
            action("Next test",start,True)
            action("Clear image",reset)
        if stage=="live":
            action("Freeze square",freeze,True)
            action("Camera off",reset)
        if stage=="review":
            action("Should match",lambda:submit("match"),True)
            action("Should miss",lambda:submit("absent"))
            action("Unclear",lambda:submit("retry"))
            action("Retake",start)
        action("Close",close)

    def reset():
        eye.stop()
        clear()
        feed.configure(text="PS3 Eye  /  Camera off")
        change("ready","Choose a target colour. Start the camera and frame one item.")

    def start():
        nonlocal expiry
        clear()
        for card in cards.values():
            card.configure(text="Waiting")
        eye.start()
        expiry=time.monotonic()+60
        feed.configure(text="PS3 Eye  /  Waiting for image")
        change("live","Centre one item, then freeze the square. The camera stops automatically after 60 seconds.")

    def freeze():
        nonlocal still,expiry
        # Freeze exactly the displayed image, even if FFmpeg delivered another since refresh.
        if still is None or preview.tick is None or time.monotonic()-preview.tick>.45:
            status.configure(text="No fresh frame. Wait for the camera and try again.")
            return
        eye.stop()
        expiry=time.monotonic()+60
        feed.configure(text="Frozen  /  Camera off")
        change("review","Choose the expected verdict. Qwen sees neither your choice nor the target. The image stays until the next test.")

    def submit(expected):
        nonlocal still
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
        nonlocal still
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
                feed.configure(text="Submitted square  /  Camera off")
                if name=="retry":
                    stats.retries+=1
                    change("result","Frame too dark or bright. All prompts skipped. Try again.")
                else:
                    colour,expected,results=value
                    stats.add(colour,expected,results)
                    for key,card in cards.items():
                        r=results.get(key)
                        card.configure(text=f"{r.grade.title()}   {r.seconds:.2f}s\n{r.detail}" if r
                                       else "No valid result. Retry.")
                    footer.configure(text="Correct   " + "    ".join(
                        f"{key} {stats.grades[key]['correct']}/{stats.trials}" for key in NAMES))
                    change("result",f"Trial {stats.trials}  •  {colour.title()}  •  Expected {expected}\nNext test clears this picture and opens the camera.")
                try:
                    stats.save()
                except OSError:
                    status.configure(text="Results available here only. Could not write aggregate counts.")
        root.after(65,refresh)

    root.protocol("WM_DELETE_WINDOW",close)
    clear()
    change("loading","Starting both models…")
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
