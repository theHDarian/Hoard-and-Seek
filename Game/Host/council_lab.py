"""Desktop Council Laboratory. One local judge, one confirmed view, repeatable hearings."""
import argparse
from dataclasses import dataclass
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk

import council as c
from hearing import clean, defend, Verdict
from council_link import CouncilLink, PublicCard
from judges import Judge
from lab_samples import NAMES, sample
from play import Eye, Preview

INK, CARD, SELECT = "#0c1c30", "#162e44", "#245465"
GOLD, IVORY, SEA, GREY, CORAL = "#ffd276", "#fff3d6", "#82ead1", "#b7cddc", "#ffa88c"
MODES = c.MODES
GUIDE = {
    c.GREAT: ("Win them over", "A fitting object is worth up to 20. An inventive use and a convincing explanation can each add 30.\n\nGive the council a reason to believe your story."),
    c.ROYAL: ("The royal ledger", "Two requirements are worth 40 together. The final flourish adds 10.\n\nImagination and argument can each add 15. A story cannot change the visible marks.")
}
EXAMPLES = (
    "Hold it sideways. The knight can turn a single arrow away from the castle gate.",
    "The fairy traces its outline in the air. Each turn of the edge draws another spark.",
    "Lash it to two reeds and the mouse has a raft with a dry seat in the middle.",
    "A loop of moss will fasten it between his eyes. He can bow without losing it.",
    "Let the ants follow the edge in single file and use a thread for a handrail.",
    "Tuck a leaf against the edge. It keeps the hamster from rolling out of bed.",
    "Lean it against a garden wall. The snail can shelter underneath until the sun returns.",
    "Balance it on a twig. The curved side sends each raindrop past the ladybird.",
    "Drag a twig across the ridges and each one clicks like a tiny castanet.",
    "The painted mark records the last eclipse. Only the fastest dragon saw it twice.",
    "Line up the two edges with the horizon. The pirate can sight the island between them.",
    "The door knows this mark. Only the last visitor to leave the library carries it.",
    "Roll the round cap down the hill like a giant wheel. The toy soldiers will scatter!",
    "Beat on its flat face. The mountain will think its breakfast gong is ringing.",
    "Serve tea in its hollow. The moon will stay to watch her reflection in the cup.",
    "The second colour marks the fill line, so every visiting dragon gets an equal share.",
    "The red circle is the seal of the first dragon king. Each heir wears it at dawn.",
    "The pointed end traces a path across the night sky to guide our sailors home."
)


@dataclass(frozen=True)
class Attempt:
    text: str
    verdict: Verdict


def worker(jobs, events, stop):
    judge = Judge("Qwen")
    try:
        judge.start(stop)
        events.put(("ready",None))
        while not stop.is_set():
            job = jobs.get()
            if not job or stop.is_set():
                return
            kind, args = job
            try:
                if kind=="inspect":
                    events.put(("offer",c.evaluate(judge,*args)))
                else:
                    events.put(("heard",defend(judge,*args)))
            except Exception:
                events.put(("failure",kind))
            finally:
                job = args = None
    except Exception:
        events.put(("offline",None))
    finally:
        judge.close()


def label(parent, text="", size=15, colour=IVORY, bold=False, **props):
    return tk.Label(parent, text=text, font=("Segoe UI",-size,"bold" if bold else "normal"),
                    anchor="w", justify="left", fg=colour, bg=parent["bg"], **props)


def button(parent, text, command, primary=False, **props):
    return tk.Button(parent,text=text,command=command,fg=INK if primary else IVORY,
                     bg=GOLD if primary else "#294962", activebackground=SEA,activeforeground=INK,
                     disabledforeground="#8195a5",relief="flat",bd=0,padx=9,pady=4,
                     font=("Segoe UI",-14,"bold"),takefocus=False,**props)


def requirements(index):
    if index>=15:
        return "   ·   ".join(f"{k} {v}" for k,v in c.REQUIREMENTS[index-15])
    if index>=12:
        return "Object 20   ·   Imagination 30   ·   Argument 30"
    return "An appeal can recover lost match points."


class Audience:
    """A separate local seat for a second screen. No draft, preview or observation input."""
    def __init__(self,root):
        top = self.top = tk.Toplevel(root)
        top.title("Hoard & Seek   /   Audience")
        top.configure(bg=INK,padx=28,pady=26)
        top.minsize(600,480)
        top.protocol("WM_DELETE_WINDOW",top.withdraw)
        top.withdraw()
        self.title = label(top,size=21,colour=SEA,bold=True)
        self.title.pack(fill="x")
        self.brief = label(top,size=19,colour=GOLD,wraplength=530)
        self.brief.pack(fill="x",pady=(5,16))
        self.words = label(top,size=22,wraplength=530,height=9)
        self.words.pack(fill="x")
        self.reply = label(top,size=19,colour=GOLD,bold=True,wraplength=530,height=3)
        self.reply.pack(fill="x")
        label(top,"Local audience   /   Submitted text only",14,GREY).pack(fill="x")

    def show(self, card):
        req = c.REQUESTS[card.index]
        self.title.configure(text=f"{req.mode}   ·   {req.name}")
        self.brief.configure(text=req.prompt)
        self.words.configure(text="Ember\n“"+card.statement+"”" if card.statement else "Waiting for a defence…")
        score = f"    {card.match}/80" if card.match is not None else ""
        self.reply.configure(text=card.line+score)


class Council:
    def __init__(self,root,eye,link=None):
        self.root,self.eye,self.link = root,eye,link
        self.jobs,self.events = queue.Queue(),queue.Queue()
        self.stop = threading.Event()
        self.mode = "loading"
        self.index = 6
        self.offer = self.frame = self.started = self.captured = None
        self.history,self.drafts = {},{}
        self.is_sample = self.held = False
        self.pending = ""
        self.public = None
        self.audience = Audience(root)
        self.build()
        self.reset("loading","Warming up local Qwen. The camera is off.")
        self.tick()

    def build(self):
        root = self.root
        root.configure(bg=INK)
        root.geometry("+12+22")
        root.resizable(False,False)
        root.protocol("WM_DELETE_WINDOW",self.close)
        root.bind("<KeyPress>", self.key)
        root.bind("<KeyRelease-space>", self.release)
        root.bind("<FocusOut>",self.release)

        compact = root.winfo_screenheight()<760 or root.winfo_screenwidth()<1190
        self.side = 192 if compact else 384
        self.left_width = 268 if compact else 388
        right_width = min(475,max(375,root.winfo_screenwidth()-self.left_width-350))
        height = 536 if compact else 584
        wrap = right_width-34

        mast = tk.Frame(root,bg=INK)
        mast.pack(fill="x",padx=15,pady=(8,6))
        label(mast,"Council Laboratory",25,GOLD,True).pack(side="left")
        self.connection = label(mast,"PC only",14,SEA,True)
        button(mast,"Audience window",self.show_public).pack(side="right")
        self.connection.pack(side="right",padx=14)
        body = tk.Frame(root,bg=INK)
        body.pack(padx=14)
        def column(width,padding):
            frame = tk.Frame(body,bg=CARD,width=width,height=height)
            frame.pack(side="left",padx=padding)
            frame.pack_propagate(False)
            return frame

        left = column(self.left_width,0)
        mid = column(246,10)
        right = column(right_width,0)
        self.preview = Preview(left,self.side)
        self.preview.canvas.itemconfigure(self.preview.copy,font=("Segoe UI",-17,"bold"))
        self.feed = label(left,size=14,colour=SEA,bold=True)
        self.feed.pack(fill="x",padx=10,pady=(4,0))
        self.traits = label(left,size=13,colour=GREY,wraplength=self.left_width-20)
        self.traits.pack(fill="x",padx=10,pady=(1,4))
        controls = tk.Frame(left,bg=CARD)
        controls.pack(side="bottom",fill="x",padx=7,pady=8)
        self.main = button(controls,"Start PS3 Eye",self.advance,True)
        self.clear = button(controls,"Clear",self.reset)
        self.back = button(controls,"Retake",self.retake)
        for w in (self.main,self.back,self.clear):
            w.pack(side="left",expand=True,fill="x",padx=1)
        samples = tk.Frame(left,bg=CARD)
        samples.pack(side="bottom",fill="x",padx=8)
        self.load = button(samples,"Try sample",self.use_sample)
        self.load.pack(side="right")
        self.picker = ttk.Combobox(samples,values=NAMES,font=("Segoe UI",-14),
                                   width=11,state="readonly",takefocus=False)
        self.picker.current(0)
        self.picker.pack(side="left",fill="x",expand=True,padx=(0,4))
        self.picker.bind("<<ComboboxSelected>>",lambda event:root.focus_set())
        if compact:
            label(left,"Space    Start / freeze / confirm\nX    Retake      C    Clear",14,GREY).pack(side="bottom",padx=5,pady=14)

        self.tabs = {}
        for mode in MODES:
            btn = button(mid,mode,lambda m=mode:self.choose_mode(m))
            btn.configure(anchor="w",pady=4)
            btn.pack(fill="x",padx=6,pady=(4,0))
            self.tabs[mode] = btn
        header = tk.Frame(mid,bg=CARD)
        header.pack(fill="x",padx=11,pady=(9,4))
        label(header,"REQUEST",12,SEA,True).pack(side="left")
        label(header,"MATCH",12,SEA,True).pack(side="right")
        self.rows = []
        for i,req in enumerate(c.REQUESTS):
            row = tk.Frame(mid,bg=CARD,height=31 if compact else 35,cursor="hand2")
            name = label(row,req.name,15)
            name.pack(side="left",padx=(9,0))
            mark = label(row,"",14,SEA,True)
            mark.pack(side="right",padx=9)
            row.pack_propagate(False)
            for widget in (row,name,mark):
                widget.bind("<Button-1>",lambda event,n=i:self.choose(n))
            self.rows.append((row,name,mark))
        self.guide = tk.Frame(mid,bg=INK)
        self.guide_title = label(self.guide,size=15,colour=GOLD,bold=True)
        self.guide_title.pack(fill="x",padx=12,pady=(10,2))
        self.guide_text = label(self.guide,size=14,colour=IVORY,wraplength=196)
        self.guide_text.pack(fill="x",padx=12,pady=(1,12))

        def text(size=15,colour=IVORY,bold=False,lines=1,gap=0):
            w = label(right,size=size,colour=colour,bold=bold,wraplength=wrap,height=lines)
            w.pack(fill="x",padx=13,pady=(gap,0))
            return w
        self.title = text(21,GOLD,True,gap=7)
        self.brief = text(15,IVORY,True,2)
        self.criteria = text(14,SEA,True,2)
        self.initial = text(15,IVORY,False,2)
        tk.Frame(right,bg=SELECT,height=1).pack(fill="x",padx=14,pady=4)
        sub = tk.Frame(right,bg=CARD)
        sub.pack(fill="x",padx=12)
        label(sub,"Ember’s defence",16,GOLD,True).pack(side="left")
        self.counter = label(sub,size=13,colour=GREY)
        self.counter.pack(side="right")
        self.editor = tk.Text(right,width=28,height=3 if compact else 5,wrap="word",
                              bg=INK,fg=IVORY,insertbackground=GOLD,font=("Segoe UI",-16),
                              bd=0,padx=8,pady=6,highlightbackground=SELECT,highlightcolor=SEA,
                              highlightthickness=1,undo=False,exportselection=False)
        self.editor.pack(fill="x",padx=13,pady=(3,0))
        self.editor.bind("<<Modified>>",self.edited)
        self.editor.bind("<Control-Return>",self.submit_key)
        action = tk.Frame(right,bg=CARD)
        action.pack(fill="x",padx=13,pady=(6,0))
        self.present = button(action,"Present to council",self.submit,True)
        self.present.pack(side="left")
        self.example = button(action,"Example",self.fill_example)
        self.example.pack(side="right")
        self.private = text(13,GREY,False,1,2)
        self.score = text(16,SEA,True,1,5)
        self.reply = text(15,GOLD,True,2)
        self.explain = text(13,IVORY,False,2)
        self.earlier = text(13,GREY,False,1)
        self.status = label(root,"",14,IVORY,True)
        self.status.pack(fill="x",padx=16,pady=(7,2))
        label(root,"Space   Start / freeze / confirm     ·     X   Retake     ·     C   Clear     ·     Ctrl + Enter   Present     ·     Photos stay on this PC",
              13,GREY).pack(fill="x",padx=16,pady=(0,7))

    def key(self,event):
        if event.widget is self.editor or event.widget is self.picker:
            return
        key = event.keysym.lower()
        if key=="space":
            if not self.held:
                self.held=True
                self.main.invoke()
        elif key in ("x","c"):
            (self.back if key=="x" else self.clear).invoke()
        else:
            return
        return "break"

    def submit_key(self,event):
        if event.widget is self.editor:
            self.present.invoke()
        return "break"

    def release(self,event):
        self.held=False

    def show_public(self):
        self.audience.top.deiconify()
        self.audience.top.lift()

    def write_draft(self,value):
        self.editor.configure(state="normal")
        self.editor.delete("1.0","end")
        self.editor.insert("1.0",value)
        self.editor.edit_modified(False)

    def draft(self):
        return self.editor.get("1.0","end-1c")

    def edited(self,event):
        if self.editor.edit_modified():
            self.editor.edit_modified(False)
            if self.mode=="locked":
                self.expires = time.monotonic()+600
                self.allow_text()

    def allow_text(self):
        active = self.mode=="locked" and self.offer.rulings[self.index].points not in (80,None)
        self.editor.configure(state="normal" if active else "disabled")
        self.example.configure(state="normal" if active else "disabled")
        text = self.draft()
        self.counter.configure(text=f"{len(text)} / {c.MAX_PLEA}",fg=CORAL if len(text)>c.MAX_PLEA else GREY)
        self.present.configure(state="normal" if active and text.strip() and len(text)<=c.MAX_PLEA else "disabled")

    def fill_example(self):
        self.write_draft(EXAMPLES[self.index])
        self.allow_text()
        self.editor.focus_set()

    def choose_mode(self,mode):
        self.choose(next(i for i,r in enumerate(c.REQUESTS) if r.mode==mode))

    def choose(self,index):
        if self.mode in ("hearing","busy"):
            return
        self.drafts[self.index] = self.draft()
        self.index = index
        self.write_draft(self.drafts.get(index,""))
        self.root.focus_set()
        if self.mode=="locked":
            self.expires=time.monotonic()+600
        self.render()

    def menu(self):
        mode = c.REQUESTS[self.index].mode
        self.guide.pack_forget()
        for name,btn in self.tabs.items():
            btn.configure(bg=GOLD if mode==name else "#294962",fg=INK if mode==name else IVORY,
                          state="disabled" if self.mode in ("hearing","busy") else "normal")
        for i,(row,name,mark) in enumerate(self.rows):
            if c.REQUESTS[i].mode!=mode:
                row.pack_forget()
                continue
            row.pack(fill="x",padx=5)
            for w in (row,name,mark):
                w.configure(bg=SELECT if i==self.index else CARD)
            name.configure(fg=GOLD if i==self.index else IVORY)
            val = ""
            if self.offer:
                before = self.offer.rulings[i].points
                val = "Retry" if before is None else str(before)
                if self.history.get(i):
                    val += f" → {self.history[i][-1].verdict.after}"
            mark.configure(text=val)
        if mode in GUIDE:
            title,detail=GUIDE[mode]
            self.guide_title.configure(text=title)
            self.guide_text.configure(text=detail)
            self.guide.pack(fill="x",padx=10,pady=14)

    def broadcast(self,card):
        self.public = card
        self.audience.show(card)
        self.page = 0
        self.flip()

    def flip(self):
        if self.link:
            self.link.card = self.public.packet(self.page)
        self.page += 1
        self.next_page = time.monotonic()+3.5

    def render(self):
        self.menu()
        self.allow_text()
        i = self.index
        req = c.REQUESTS[i]
        self.title.configure(text=req.name)
        self.brief.configure(text=req.prompt)
        self.criteria.configure(text=requirements(i))
        self.initial.configure(text=req.question)
        self.score.configure(text="")
        self.reply.configure(text="")
        self.explain.configure(text="")
        self.earlier.configure(text="")
        self.private.configure(text="Present shares your words with the local audience.")
        if not self.offer:
            hints = {"loading":(6,"Opening the book..."),"live":(1,"Show the whole object."),
                     "review":(2,"Check the square on your PC."),"busy":(3,"Consulting the council..."),
                     "offline":(5,"The council is away."),"error":(5,"Another look, please.")}
            phase,caption = hints.get(self.mode,(0,req.prompt))
            self.broadcast(PublicCard(i,phase,caption))
            self.reply.configure(text="One offering, eighteen requests")
            self.explain.configure(text="Choose a request, then try a sample or open the Eye. Compare any request on the same frozen find.")
            return
        base=self.offer.rulings[i]
        self.initial.configure(text=base.line)
        self.criteria.configure(text=c.scorecard(self.offer,i))
        self.score.configure(text="Another look" if base.points is None else f"Opening mark    {base.points} / 80")
        if self.mode=="hearing":
            self.broadcast(PublicCard(i,3,"The council is listening...",None,self.pending))
            self.reply.configure(text="The council is listening…")
            return
        attempts=self.history.get(i,[])
        if not attempts:
            if base.points==80:
                self.reply.configure(text="Full marks. No appeal needed.")
            elif base.points is None:
                self.reply.configure(text="Try a clearer view.")
            else:
                self.reply.configure(text="Make your case in a sentence or two.")
                self.explain.configure(text="Invent a story around something visible. Compare another argument later without stacking points.")
            self.broadcast(PublicCard(i,4,base.line,base.points))
            return
        last=attempts[-1]
        v=last.verdict
        self.score.configure(text=f"Match   {v.before} → {v.after} / 80       +{v.bonus} speed     = {v.total}")
        self.reply.configure(text=v.response)
        self.explain.configure(text=f"Imagination +{v.imagination}    Argument +{v.argument}\n{v.reason}")
        previous = f"Previous trial {attempts[-2].verdict.after}/80.  " if len(attempts)>1 else ""
        self.earlier.configure(text=previous+"Try again from the opening mark.")
        self.broadcast(PublicCard(i,4,v.response,v.after,last.text))

    def stage(self,mode,status):
        self.mode=mode
        self.root.title("Hoard & Seek   /   Council Laboratory   /   "+mode.title())
        self.status.configure(text=status)
        self.expires = time.monotonic()+(600 if mode=="locked" else 60)
        actions = {"ready":"Start PS3 Eye","error":"Start PS3 Eye","live":"Freeze",
                   "review":"Confirm","locked":"Start PS3 Eye"}
        self.main.configure(text=actions.get(mode,"Offline" if mode=="offline" else "Working…"),
                            state="normal" if mode in actions else "disabled")
        self.back.configure(state="normal" if mode=="review" and not self.is_sample else "disabled")
        self.clear.configure(state="normal" if mode in ("review","locked","error","live") else "disabled")
        self.load.configure(state="normal" if mode in ("ready","error","locked") else "disabled")
        self.render()

    def discard(self):
        self.eye.stop()
        self.frame=self.offer=self.started=self.captured=None
        self.history.clear()
        self.drafts.clear()
        self.pending=""
        self.write_draft("")
        self.is_sample=False
        self.preview.show(None)
        self.preview.canvas.itemconfigure(self.preview.copy,text="One treasure\nThree hearings")
        self.feed.configure(text="Camera off")
        self.traits.configure(text="12 appeals · 3 absurd briefs · 3 commissions")

    def reset(self,mode="ready",message="Choose a case. Start the Eye or try a generated sample. No photos or statements are saved."):
        self.discard()
        self.stage(mode,message)

    def use_sample(self):
        self.discard()
        name=self.picker.get()
        self.is_sample=True
        self.frame=sample(name)
        self.preview.show((time.monotonic(),self.frame))
        self.feed.configure(text=name+"   ·   Camera off")
        self.stage("review","Confirm this sample to compare all requests. Samples have no speed points.")

    def live(self,started=None):
        self.discard()
        self.started = time.monotonic() if started is None else started
        self.eye.start()
        self.stage("live","Centre your find. Freeze stops the Eye. Retakes keep the first start time. Camera closes after 60 s.")

    def retake(self):
        if self.mode=="review" and not self.is_sample:
            self.live(self.started)

    def advance(self):
        if self.mode in ("ready","locked","error"):
            self.live()
        elif self.mode=="live":
            if self.frame is None or self.preview.tick is None or time.monotonic()-self.preview.tick>.45:
                self.status.configure(text="Waiting for a fresh frame.")
                return
            self.captured = time.monotonic()-self.started
            self.eye.stop()
            self.feed.configure(text=f"Frozen at {self.captured:.1f} s   ·   Camera off")
            self.stage("review","Review privately. Confirm once for all requests or retake. This view expires in 60 s.")
        elif self.mode=="review":
            self.jobs.put(("inspect",(self.frame,self.captured)))
            self.frame=None
            self.stage("busy","Reading the same square for all requests. Nothing has been submitted to the audience.")

    def submit(self):
        if self.mode!="locked" or self.offer.rulings[self.index].points in (None,80):
            return
        try:
            self.pending=clean(self.draft())
        except ValueError as err:
            self.status.configure(text=str(err))
            return
        self.stage("hearing","Your defence is on the local audience screen. The original evidence and capture time are locked.")
        self.jobs.put(("defend",(self.offer,self.index,self.pending)))

    def result(self,kind,value):
        if kind=="ready":
            self.reset()
        elif kind=="offer" and value is not None:
            self.offer=value
            e=value.evidence
            self.traits.configure(text=e.summary()+"\n"+e.reading.summary())
            self.feed.configure(text=f"Locked   ·   {value.speed} speed available" if value.captured is not None else "Locked sample   ·   Untimed")
            self.stage("locked","Switch requests freely. Only Present shares your text. The view clears after ten idle minutes.")
        elif kind=="heard":
            trials = self.history.setdefault(self.index,[])
            trials.append(Attempt(self.pending,value))
            del trials[:-2]
            self.pending=""
            self.stage("locked","The latest case replaces the previous trial. Original evidence and time are unchanged.")
        elif kind=="failure" and value=="defend":
            self.pending=""
            self.stage("locked","No new verdict. Previous marks stand. Check the local model and try again.")
        elif kind=="offline":
            self.reset("offline","Qwen unavailable. Close any other judge panel and reopen the Council Laboratory.")
        else:
            self.reset("error","No clear view. Show one whole object." if kind=="offer" else
                       "Observation failed. No marks awarded. Try another view.")

    def tick(self):
        now=time.monotonic()
        if self.mode in ("review","live","locked") and now>self.expires:
            self.reset()
        if self.mode=="live":
            frame=self.eye.latest
            self.frame=frame[1] if self.preview.show(frame) else None
            self.feed.configure(text=f"Live   ·   {now-self.started:.1f} s")
            if self.frame is None:
                self.preview.canvas.itemconfigure(self.preview.copy,text="Waiting for the Eye")
            if self.eye.error:
                self.reset("error",self.eye.error)
        if self.link:
            self.connection.configure(text=self.link.connection)
            if self.public.statement and now>=self.next_page:
                self.flip()
        try:
            event=self.events.get_nowait()
        except queue.Empty:
            pass
        else:
            self.result(*event)
        self.timer = self.root.after(65,self.tick)

    def close(self):
        self.root.after_cancel(self.timer)
        self.stop.set()
        self.jobs.put(None)
        if self.link:
            self.link.stop.set()
        self.discard()
        self.root.destroy()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--pc-only",action="store_true",help="Skip the PICO companion")
    args=parser.parse_args()
    link=None if args.pc_only else CouncilLink()
    root=tk.Tk()
    lab=Council(root,Eye(),link)
    if link:
        threading.Thread(target=link.start).start()
    threading.Thread(target=worker,args=(lab.jobs,lab.events,lab.stop)).start()
    root.mainloop()


if __name__=="__main__":
    main()
