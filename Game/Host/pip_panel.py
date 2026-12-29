"""Private drafting and spectator reactions for the Collector and Sovereign."""
import queue
import time
import tkinter as tk
import royal

from pip_defence import QUESTION, PITCH, REWARD, LIMIT, statement

INK, TILE, SEA, GOLD, CREAM = "#13273D","#203D56","#85E4CE","#FFD16B","#FFF2CC"


class Panel:
    def __init__(self,window,game):
        self.game=game
        self.body=body=tk.Frame(window,bg=INK)
        self.last=None
        self.locked=True

        def label(text,colour=CREAM,size=16,**kw):
            widget=tk.Label(body,text=text,bg=INK,fg=colour,font=("Segoe UI",-size,"bold"),
                            wraplength=348,justify="center",**kw)
            widget.pack(fill="x",pady=2)
            return widget

        def button(frame,text,action,primary=False):
            widget=tk.Button(frame,text=text,bg=GOLD if primary else TILE,
                             fg=INK if primary else CREAM,activebackground=SEA,activeforeground=INK,
                             font=("Segoe UI",-14,"bold"),relief="flat",bd=0,pady=8,padx=7,
                             takefocus=False,command=action)
            widget.pack(side="left",padx=2,fill="x",expand=True)
            return widget

        self.ledger=label("",SEA)
        self.who=label("",GOLD,19)
        self.question=label("",height=3)
        self.editor=tk.Text(body,width=37,height=4,font=("Segoe UI",-16),wrap="word",
                            fg=CREAM,bg=TILE,padx=10,pady=8,insertbackground=GOLD,bd=0,
                            highlightcolor=GOLD,highlightbackground=TILE,highlightthickness=1,
                            exportselection=False,undo=False)
        self.editor.pack(fill="x",pady=4)
        self.editor.bind("<Control-Return>",self.submit)
        self.hint=label("",SEA,14,height=2)
        self.actions=actions=tk.Frame(body,bg=INK)
        actions.pack(fill="x",pady=(4,10))
        self.present=button(actions,"Present   Ctrl + Enter",self.submit,True)
        self.skip=button(actions,"Decline",self.decline)
        self.result=tk.Label(body,bg=TILE,fg=SEA,font=("Segoe UI",-14,"bold"),pady=10)
        self.reaction_title=label("Ember’s reaction",GOLD)
        self.reactions=tk.Frame(body,bg=INK)
        self.reactions.pack(fill="x",pady=4)
        for key,name in enumerate(("Laugh","Proud","Puzzled","Sulk"),5):
            button(self.reactions,name,lambda k=key:self.react(k))
        label("Camera off    ·    Only presented words appear in PICO",SEA,13)

    def react(self,key):
        if self.last:
            self.game.commands.put((self.last[0],key))

    def lock(self):
        self.locked=True
        self.editor.configure(state="disabled")
        self.present.configure(state="disabled")
        self.skip.configure(state="disabled")

    def submit(self,event=None):
        if not self.locked:
            try:
                text=statement(self.editor.get("1.0","end-1c"))
                self.current.drafts.put_nowait(text)
                self.lock()
            except (ValueError,queue.Full):
                self.hint.configure(text="Use 1–96 characters without angle brackets.",fg=GOLD)
                self.invalid=True
        return "break"

    def decline(self):
        if not self.locked:
            self.lock()
            self.react(3)

    def write(self,text):
        self.editor.configure(state="normal")
        self.editor.delete("1.0","end")
        self.editor.insert("1.0",text)
        self.editor.configure(state="disabled")

    def hide(self):
        self.lock()
        self.write("")
        self.current=self.last=None
        self.question.configure(text="")
        self.hint.configure(text="")
        self.result.configure(text="")
        self.body.pack_forget()

    def update(self,state):
        hearing=self.game.hearing
        if not hearing:
            return
        phase,seat=state[0],state[21]
        court=self.game.royal
        mine=state[6]+256*state[7]+state[25]+state[23]
        other=state[8]+256*state[9]+state[26]+state[24]
        self.ledger.configure(text=f"Ember   {mine}       ·       Juniper   {other}")
        if court:
            self.ledger.configure(text=royal.ledger(hearing.brief,state[29+seat]))
        tag=(phase,seat,state[22],hearing.turn)
        if self.last!=tag:
            self.current=hearing
            self.last=tag
            self.lock()
            self.invalid=False
            self.who.configure(text="Juniper's turn" if seat else "Your turn   ·   Ember")
            waiting="Awaiting the Sovereign…" if court else "Consulting the book…"
            self.question.configure(text=(hearing.prompt[seat] or hearing.default) if state[22] else waiting)
            self.write(hearing.answers[seat])
            self.hint.configure(fg=SEA,text="Juniper is thinking…" if seat else "Preparing your question…")
            self.actions.pack_forget()
            self.result.pack_forget()
            if phase==QUESTION and not seat:
                self.actions.pack(fill="x",pady=(4,10),before=self.reaction_title)
            else:
                self.result.configure(text="The physical marks are sealed." if court else "Match and speed gold are locked in.")
                self.result.pack(fill="x",pady=(4,10),before=self.reaction_title)
            if phase==QUESTION and not seat and state[22]:
                self.locked=False
                self.editor.configure(state="normal")
                self.editor.focus_set()
                self.skip.configure(state="normal")
            elif phase==PITCH:
                self.hint.configure(text="The Sovereign is listening…" if court else "The Collector is listening…")
            elif phase==REWARD:
                gold=state[23+seat]
                self.who.configure(text=("Juniper" if seat else "Ember")+f"   ·   +{gold} bonus gold")
                self.hint.configure(text=hearing.replies[seat] or "The original award stands.",fg=GOLD)
                bands=hearing.bands[seat]
                if court:
                    if not hearing.replies[seat]:
                        self.hint.configure(text="The Sovereign judges the object alone.")
                    self.who.configure(text=("Juniper" if seat else "Ember")+f"   ·   {state[25+seat]} gold")
                    self.result.configure(text=f"Imagination +{state[31+seat]}    ·    Argument +{state[33+seat]}")
                elif bands and gold==5*sum(bands):
                    idea,logic=bands
                    self.result.configure(text=f"Imagination +{5*idea}    ·    Argument +{5*logic}")
        if not self.locked:
            text=self.editor.get("1.0","end-1c")
            n=len(text.encode("utf-16-le"))//2
            valid=bool(text.strip()) and n<=LIMIT and not ("<" in text or ">" in text)
            self.present.configure(state="normal" if valid else "disabled")
            if valid or not self.invalid:
                self.invalid=False
                left=max(0,int(90-time.monotonic()+hearing.began[seat])) if hearing.began[seat] else 90
                note=("30 pitch gold\nUse a feature of your find for a royal duty." if court else
                      "20 bonus gold\nDeclining keeps your match and speed gold.")
                self.hint.configure(fg=SEA if n<=LIMIT else GOLD,text=f"{n}/{LIMIT}   ·   {left}s   ·   Up to {note}")
