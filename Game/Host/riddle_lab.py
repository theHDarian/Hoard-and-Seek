"""Local, camera-off-by-default Riddle lab. All image data is transient."""
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk

from judges import Judge
from judging_lab import INK, PANEL, SELECTED, MINT, GOLD, PAPER, MUTED, GRADE
from play import Eye, Preview
from riddle_samples import FINDS, SLIPS, sample
from riddles import CARDS, BOOK, compare

def worker(jobs,replies,stop):
    judge=Judge("Qwen")
    try:
        judge.start(stop)
        replies.put(("ready",None))
        while not stop.is_set():
            job=jobs.get()
            if job is None or stop.is_set():
                break
            try:
                start=time.monotonic()
                trial=compare(judge,*job)
                replies.put(("sealed",(trial,time.monotonic()-start)))
            except Exception:
                replies.put(("error",None))
            finally:
                job=None
    except Exception:
        replies.put(("offline",None))
    finally:
        judge.close()

class Lab:
    def __init__(self,root,eye):
        self.root,self.eye=root,eye
        self.jobs,self.replies=queue.Queue(),queue.Queue()
        self.stop=threading.Event()
        self.context=False
        self.index=0
        self.held=False
        self.trial=self.frame=None
        self.compact=root.winfo_screenheight()<790 or root.winfo_screenwidth()<1030
        self.side=192 if self.compact else 384
        root.title("Hoard & Seek   /   The Collector's riddle lab")
        root.configure(bg=INK,padx=14,pady=10)
        root.resizable(False,False)
        root.protocol("WM_DELETE_WINDOW",self.close)
        root.bind("<KeyPress>",self.key)
        root.bind("<KeyRelease-space>",self.release)
        root.bind("<FocusOut>",self.release)

        def label(parent,text="",size=15,fg=PAPER,**kw):
            w=tk.Label(parent,text=text,font=("Segoe UI",-size,"bold"),fg=fg,
                       bg=parent["bg"],anchor="w",justify="left",**kw)
            w.pack(fill="x",pady=1)
            return w

        def button(parent,text,fn,primary=False):
            w=tk.Button(parent,text=text,command=fn,bg=GOLD if primary else PANEL,
                        fg=INK if primary else PAPER,relief="flat",bd=0,padx=10,pady=7,
                        activebackground=MINT,activeforeground=INK,takefocus=False,
                        font=("Segoe UI",-14,"bold"),disabledforeground="#748da1")
            w.pack(side="left",padx=(0,5))
            return w

        top=tk.Frame(root,bg=INK)
        top.pack(fill="x")
        self.six=button(top,"Six riddles",lambda:self.switch(False))
        self.book=button(top,"Receipt & book",lambda:self.switch(True))
        tk.Label(top,text="The Collector’s riddle lab",font=("Segoe UI",-21,"bold"),
                 bg=INK,fg=GOLD).pack(side="right")
        self.status=label(root,"",15,MINT)
        body=tk.Frame(root,bg=INK)
        body.pack(pady=6)
        left=tk.Frame(body,bg=INK)
        left.pack(side="left",anchor="n")
        self.preview=Preview(left,self.side)
        self.feed=label(left,"",14,MINT)
        self.summary=label(left,"",14,MUTED,wraplength=self.side,height=5 if self.compact else 3)
        right=tk.Frame(body,bg=INK)
        right.pack(side="left",anchor="n",padx=(14,0))
        self.rows=[]
        for i in range(6):
            row=tk.Frame(right,bg=PANEL,width=540,height=34 if self.compact else 41,cursor="hand2")
            row.pack(pady=(0,4))
            row.pack_propagate(False)
            name=tk.Label(row,font=("Segoe UI",-16,"bold"),fg=PAPER)
            mark=tk.Label(row,font=("Segoe UI",-15,"bold"))
            name.place(x=10,rely=.5,anchor="w")
            mark.place(relx=1,x=-12,rely=.5,anchor="e")
            for w in (row,name,mark):
                w.bind("<Button-1>",lambda e,n=i:self.select(n))
            self.rows.append((row,name,mark))
        detail=tk.Frame(right,bg=PANEL,padx=12,pady=6,width=540,height=166 if self.compact else 190)
        detail.pack(fill="x")
        detail.pack_propagate(False)
        self.title=label(detail,"",15,GOLD)
        self.verse=label(detail,"",16,PAPER,wraplength=509)
        self.clues=label(detail,"",14,MINT,wraplength=509)
        self.note=label(detail,"",14,MUTED,wraplength=509)
        bar=tk.Frame(root,bg=INK)
        bar.pack(fill="x",pady=5)
        self.main=button(bar,"Start PS3 Eye",self.advance,True)
        self.back=button(bar,"Retake",self.live)
        self.clear=button(bar,"Clear",self.reset)
        self.load=button(bar,"Try sample",self.draw)
        self.picker=ttk.Combobox(bar,values=FINDS,width=16,state="readonly",takefocus=False)
        self.picker.current(0)
        self.picker.pack(side="left")
        self.inspect=button(bar,"Inspect retry",self.reveal)
        self.picker.bind("<<ComboboxSelected>>",lambda e:root.focus_set())
        label(root,"Space   Next     /     X   Retake     /     C   Clear     /     1–6   Inspect a riddle",13)
        label(root,"PC only   ·   No photos saved   ·   No speed or hoard changes   ·   Switching experiments clears the view",13,MUTED)
        self.reset("loading","Loading local Qwen…")
        self.tick()

    def key(self,event):
        key=event.keysym.lower()
        if key=="space":
            if not self.held:
                self.held=True
                self.main.invoke()
        elif key in ("x","c"):
            (self.back if key=="x" else self.clear).invoke()
        elif key in ("1","2","3","4","5","6"):
            self.select(int(key)-1)
        else:
            return
        return "break"

    def release(self,event):
        self.held=False

    def select(self,index):
        cards=(BOOK,) if self.context else CARDS
        if index>=len(cards):
            return
        self.index=index
        show=self.mode=="result"
        for i,(row,name,mark) in enumerate(self.rows):
            color=SELECTED if i==index else PANEL
            for w in (row,name,mark):
                w.configure(bg=color)
            if i>=len(cards):
                row.pack_forget()
                continue
            if not row.winfo_manager():
                row.pack(before=self.title.master,pady=(0,4))
            name.configure(text=f"{i+1}    {cards[i].name}")
            if show:
                verdict=self.trial.rulings[i]
                score=verdict.grade
                if self.context:
                    score={80:"Inserted",0:"Not shown",None:"Closer look"}[verdict.points]
                elif verdict.points is not None:
                    score+=f"    {verdict.points}/80"
                mark.configure(text=score,fg=GRADE[verdict.points])
            else:
                mark.configure(text="Sealed" if self.mode=="sealed" else "",fg=MUTED)
        card=cards[index]
        level="Separate experiment" if self.context else ("Apprentice","Scholar","Master")[0 if index<3 else 1 if index<5 else 2]
        self.title.configure(text=level+"   ·   "+card.name)
        self.verse.configure(text=card.verse)
        if show:
            result=self.trial.rulings[index]
            pairs=zip(card.clues,result.facts)
            self.clues.configure(text="     /     ".join(f"{a}   {b}" for a,b in pairs))
            self.note.configure(text=result.note)
        else:
            self.clues.configure(text="")
            if self.mode=="sealed" and self.trial.rulings[index].points is None:
                self.note.configure(text="A clearer view of the same find would help. Retake or reveal the lab results.")
            else:
                self.note.configure(text="Try the slip alone, on the cover, then between pages. Show the page edge. Hide personal details." if self.context else
                                    "One image supplies all six rulings. Select any title to read its verse.")

    def stage(self,mode,message):
        self.mode=mode
        self.expires=time.monotonic()+(180 if mode=="result" else 60)
        self.status.configure(text=message)
        available=mode in ("ready","result","error")
        locked=mode in ("busy","loading","offline")
        actions={"live":"Freeze","review":"Confirm","sealed":"Reveal","retry":"Try again"}
        def enable(w,on):
            w.configure(state="normal" if on else "disabled")
        self.main.configure(text=actions.get(mode,"Start PS3 Eye" if available else "Offline" if mode=="offline" else "Please wait"))
        enable(self.main,not locked)
        enable(self.clear,not locked)
        enable(self.inspect,mode=="retry")
        enable(self.back,mode in ("review","result","sealed","retry") and not self.synthetic)
        enable(self.load,available or mode=="retry")
        self.picker.configure(state="readonly" if available or mode=="retry" else "disabled")
        for i,tab in enumerate((self.six,self.book)):
            enable(tab,not locked)
            tab.configure(bg=SELECTED if i==self.context else PANEL,fg=MINT if i==self.context else PAPER)
        self.select(self.index)

    def discard(self):
        self.eye.stop()
        self.frame=self.trial=None
        self.synthetic=False
        self.preview.show(None)
        self.preview.canvas.itemconfigure(self.preview.copy,text="Receipt & book" if self.context else "One find\nSix riddles")
        self.summary.configure(text="")
        self.feed.configure(text="Camera off")

    def reset(self,mode="ready",message="Start the Eye or try a drawing. Only confirmed images go to the local judge."):
        self.discard()
        self.stage(mode,message)

    def switch(self,context):
        if self.context==context:
            return
        self.context=context
        self.index=0
        self.picker.configure(values=SLIPS if context else FINDS)
        self.picker.current(0)
        self.reset()

    def draw(self):
        self.discard()
        self.synthetic=True
        self.frame=sample(self.picker.get())
        self.preview.show((time.monotonic(),self.frame))
        self.feed.configure(text="Drawing   ·   Camera off")
        self.stage("review","Confirm to inspect this drawing. No camera needed.")

    def live(self):
        self.discard()
        self.eye.start()
        self.feed.configure(text="PS3 Eye   ·   Live")
        self.stage("live","Show the page edge and slip. Freeze stops the camera." if self.context else
                   "Centre a find or its important detail. Freeze stops the camera. Live view closes in 60 s.")

    def advance(self):
        if self.mode=="retry" and self.synthetic:
            self.draw()
        elif self.mode in ("ready","error","result","retry"):
            self.live()
        elif self.mode=="live":
            if not self.frame or self.preview.tick is None or time.monotonic()-self.preview.tick>.45:
                self.status.configure(text="Wait for a fresh frame.")
                return
            self.eye.stop()
            self.feed.configure(text="Frozen   ·   Camera off")
            self.stage("review","Check this view before confirming. Retake or clear within 60 s.")
        elif self.mode=="review":
            self.jobs.put((self.frame,self.context))
            self.frame=None
            self.stage("busy","Inspecting locally… Camera off.")
        elif self.mode=="sealed":
            self.reveal()

    def reveal(self):
        self.summary.configure(text=self.trial.observation)
        self.stage("result","Select a title to inspect its clues. Results clear in 3 minutes.")

    def tick(self):
        if self.mode in ("live","review","result","sealed","retry") and time.monotonic()>self.expires:
            self.reset()
        if self.mode=="live":
            latest=self.eye.latest
            self.frame=latest[1] if self.preview.show(latest) else None
            if self.eye.error:
                self.reset("error",self.eye.error)
        try:
            kind,data=self.replies.get_nowait()
        except queue.Empty:
            pass
        else:
            if kind=="ready":
                self.reset()
            elif kind=="sealed":
                self.trial,seconds=data
                if self.trial.request:
                    self.stage("retry",self.trial.request+"   ·   No mark")
                else:
                    self.stage("sealed",f"Sealed in {seconds:.1f} s. Reveal when ready. This view clears in 60 s.")
            elif kind=="offline":
                self.reset("offline","Local Qwen unavailable. Close other game panels and reopen the lab.")
            else:
                self.reset("error","Inspection failed. No marks recorded. Try another view.")
        self.root.after(65,self.tick)

    def close(self):
        self.stop.set()
        self.jobs.put(None)
        self.discard()
        self.root.destroy()

if __name__=="__main__":
    window=tk.Tk()
    lab=Lab(window,Eye())
    threading.Thread(target=worker,args=(lab.jobs,lab.replies,lab.stop)).start()
    window.mainloop()
