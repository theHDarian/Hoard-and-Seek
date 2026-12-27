"""Standalone Collector trial. No room, scoring, camera on launch or image files."""
import queue
import threading
import time
import tkinter as tk
from collector import BRIEFS, observe, samples, verdict
from judges import Judge
from play import Eye, Preview

INK="#102336"
CARD="#19384a"
MINT="#8be7c6"
GOLD="#ffce70"
CREAM="#fff4dc"


def worker(jobs,events,stop):
    judge=Judge("Qwen")
    try:
        judge.start(stop)
        events.put(("ready",None))
        while not stop.is_set():
            frame=jobs.get()
            if frame is None or stop.is_set():break
            try:
                events.put(("result",observe(judge,frame)))
            except Exception:
                events.put(("error",None))
            finally:frame=None
    except Exception:
        events.put(("offline",None))
    finally:judge.close()


def panel():
    root=tk.Tk()
    root.title("Hoard & Seek   /   Interpretation study")
    root.configure(bg=INK,padx=18,pady=14)
    root.resizable(False,False)
    def label(parent,words,size=11,colour=CREAM,**kw):
        w=tk.Label(parent,text=words,bg=parent["bg"],fg=colour,font=("Segoe UI",size,"bold"),
                   anchor="w",justify="left",**kw)
        w.pack(fill="x")
        return w
    label(root,"HOARD & SEEK     /     INTERPRETATION                                         M4     ·     LOCAL STUDY",10,MINT)
    label(root,"The Collector’s cabinet",21,GOLD)
    status=label(root,"Waking the Collector…    Camera off",11,wraplength=785,height=2)
    body=tk.Frame(root,bg=INK)
    body.pack()
    left=tk.Frame(body,bg=INK)
    left.pack(side="left",anchor="n")
    preview=Preview(left,384)
    feed=label(left,"",10,MINT)
    right=tk.Frame(body,bg=INK,width=395)
    right.pack(side="left",padx=(16,0),anchor="n")
    cards={}
    for brief,caption in (("shield","I     A tiny knight’s shield"),("wand","II    A fairy’s wand")):
        card=tk.Frame(right,bg=CARD,padx=14,pady=9,width=392,height=168)
        card.pack(pady=(5,7))
        card.pack_propagate(False)
        label(card,caption,14,GOLD)
        label(card,BRIEFS[brief].split(". ")[1],10,wraplength=358,height=2)
        cards[brief]=(label(card,"",11,MINT),label(card,"",11,wraplength=358,height=3))
    evidence=label(right,"",10,MINT,height=3,wraplength=384)
    buttons=tk.Frame(root,bg=INK)
    buttons.pack(fill="x",pady=(11,8))
    label(root,"Local Qwen   ·   Only a confirmed square is judged. No uploads, saved pictures or gold.",10,"#bfd2d9")
    jobs,events=queue.Queue(),queue.Queue()
    stop=threading.Event()
    eye=Eye()
    shapes=list(samples())
    mode="loading"
    still=None
    expiry=0
    idle=time.monotonic()+1800

    def action(name,fn,primary=False):
        def click():
            nonlocal idle
            idle=time.monotonic()+1800
            fn()
        tk.Button(buttons,text=name,command=click,bg=GOLD if primary else "#275265",
                  fg=INK if primary else CREAM,font=("Segoe UI",11,"bold"),relief="flat",
                  padx=10,pady=9).pack(side="left",expand=True,fill="x",padx=3)

    def stage(key,message):
        nonlocal mode,expiry
        mode=key
        expiry=time.monotonic()+60
        status.configure(text=message)
        for b in buttons.winfo_children():b.destroy()
        if key in ("ready","result"):
            action("Start PS3 Eye",live,True)
            for name,rgb in shapes:action(name.title(),lambda n=name,p=rgb:sample(n,p))
        if key=="live":action("Freeze square",freeze,True)
        if key=="review":action("Ask the Collector",offer,True)
        if key in ("review","result","live"):action("Clear",reset)
        action("Close",close)

    def clear():
        nonlocal still
        eye.stop()
        still=None
        preview.show(None)
        preview.canvas.itemconfigure(preview.copy,text="One treasure, two uses\n\nTry a sample below.")
        feed.configure(text="Camera off")
        evidence.configure(text="The Collector sees the outline once. Each brief uses the same evidence.")
        for grade,line in cards.values():
            grade.configure(text="Awaiting a treasure",fg=MINT)
            line.configure(text="")

    def reset():
        clear()
        stage("ready","Try a sample or show one safe object. Keep its full outline in view.")

    def sample(name,rgb):
        nonlocal still
        clear()
        still=rgb
        preview.show((time.monotonic(),rgb))
        feed.configure(text=name.title()+"   /   Camera off")
        stage("review","Inspect the sample, then try it against both requests.")

    def live():
        clear()
        eye.start()
        feed.configure(text="Live   /   PS3 Eye")
        stage("live","Centre the whole item against a plain background. Camera closes after 60 seconds.")

    def freeze():
        if still is None or preview.tick is None or time.monotonic()-preview.tick>.45:
            status.configure(text="Wait for a fresh image.")
            return
        eye.stop()
        feed.configure(text="Frozen   /   Camera off")
        stage("review","Confirm this square for both requests, or clear it. Review expires in 60 seconds.")

    def offer():
        nonlocal still
        jobs.put(still)
        still=None
        stage("busy","One moment. I know I’ve filed this shape somewhere…")

    def close():
        stop.set()
        jobs.put(None)
        clear()
        root.destroy()

    def tick():
        nonlocal still
        now=time.monotonic()
        if now>idle:
            close()
            return
        if mode in ("live","review") and now>expiry:reset()
        if mode=="live":
            frame=eye.latest
            still=frame[1] if preview.show(frame) else None
            if eye.error:
                message=eye.error
                reset()
                status.configure(text=message)
        while not events.empty():
            kind,payload=events.get()
            if kind=="ready":reset()
            if kind=="offline":stage("offline","Local Qwen unavailable. Check the PC model setup and relaunch.")
            if kind=="error":stage("result","No reliable observation. Try another view.")
            if kind=="result":
                seen,elapsed=payload
                for brief,(grade,line) in cards.items():
                    result,words=verdict(brief,seen)
                    grade.configure(text=result.title(),fg=MINT if result in ("strong","partial") else GOLD)
                    line.configure(text=words)
                evidence.configure(text=f"Shape   {seen.shape}     /     Centre   {seen.body}\nFree tip   {seen.tip}     /     {elapsed:.2f} s")
                stage("result","One offering, two verdicts. Select another item or clear the picture.")
        root.after(60,tick)

    root.protocol("WM_DELETE_WINDOW",close)
    clear()
    stage("loading","Waking the Collector…    Camera off")
    threading.Thread(target=worker,args=(jobs,events,stop)).start()
    tick()
    root.mainloop()


if __name__=="__main__":panel()
