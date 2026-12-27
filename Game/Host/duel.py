"""Private Windows relay for the Unity seat. The browser is a separate room client."""
import argparse
import http.client
import json
import queue
import pathlib
import struct
import subprocess
import threading
import time
import uuid
import webbrowser
from play import BASE, Play, Preview, read_all, SIZE, prepare, HUNT, READY, REVIEW, AWARD
from collector import samples

PORT=38496
PHASES=("Ready","Find","Review","Under the lens","Results","Get ready","Reveal","Sealed","Waiting")
COLORS=((218,35,43),(34,84,207),(22,156,55),(241,210,28))


def gem(index):
    # A camera-free image still goes through review, upload and local inference.
    row=bytes((140,140,140))*64+bytes(COLORS[index])*256+bytes((140,140,140))*64
    edge=bytes((140,140,140))*384*64
    return edge+row*256+edge


def light_hint(rgb):
    # Sample the middle half. This advice never vetoes or edits an offering.
    dim=0
    for y in range(100,288,8):
        for x in range(100,288,8):
            i=3*(y*384+x)
            dim+=max(rgb[i:i+3])<90
    return "Dim centre. Try even light before capture." if dim>=432 else ""


def feedback(item,prompt):
    if not item:return "Watch the council table in PICO."
    colour=item["colour"]
    status=item["status"]
    if not colour:
        if not item.get("label"):return status
        return f"{item['label']} · {status}\nMatch {item['match']} + speed {item['speed']} = {item['gold']} gold"
    if status=="Partial":colour+=" with "+prompt.lower()
    return f"Judge saw {colour} · {status}\nMatch {item['match']} + speed {item['speed']} = {item['gold']} gold"


class Client:
    def __init__(self,code=None,festival=False):
        self.auth={}
        if code:self.send("join",code=code)
        else:self.send("create",format="festival" if festival else "classic")

    def send(self,action="view",frame=None,**fields):
        payload=json.dumps(dict(action=action,id=str(uuid.uuid4()),**self.auth,**fields))
        headers={"X-Council":"1","Content-Type":"application/json"}
        if frame is not None:
            if len(frame)!=SIZE or action!="photo":
                raise ValueError("Invalid crop")
            headers.update({"Content-Type":"application/octet-stream","X-Move":payload})
        # Retry a lost response with the same round and submission ID.
        for attempt in range(2):
            con=http.client.HTTPConnection("127.0.0.1",PORT,timeout=4)
            try:
                con.request("POST","/room",frame if frame is not None else payload,headers)
                res=con.getresponse()
                if res.status!=200:
                    raise RuntimeError("Room unavailable. Check code, free seat and Qwen status.")
                data=json.loads(res.read(16384))
                break
            except (OSError,http.client.HTTPException):
                if attempt or not self.auth:
                    raise RuntimeError("Start the local room host first.") from None
            finally:
                con.close()
        self.state=data["state"]
        self.vision=data["vision"]
        self.practice=data.get("practice",False)
        if data["key"]:
            self.auth=dict(code=self.state["code"],token=data["key"])
        return self.state


class Duel(Play):
    protocol="ROOM1"
    extras=("--ei","council","1")

    def __init__(self,code=None,festival=False):
        super().__init__()
        self.client=Client(code,festival)
        self.code=self.client.state["code"]
        self.camera=False
        self.index=0
        self.gems=[gem(i) for i in range(4)]
        self.shapes=[rgb for _,rgb in samples(include_disc=True)]
        self.reply=(0,0,0,0,0,0,0)
        self.picture=None
        self.review_at=0
        self.last_poll=0

    @property
    def selection(self):
        return self.shapes if self.client.state.get("interpret") else self.gems

    def step(self,sock,cmd=0,frame=None):
        c=self.client
        if time.monotonic()-self.last_poll>=.2:
            c.send()
            self.last_poll=time.monotonic()
        snapshot=dict(c.state,sample=not self.camera)
        snapshot["players"]=[dict(p,shown=p["offering"] is not None) for p in c.state["players"]]
        raw=json.dumps(snapshot,ensure_ascii=True).encode()
        if len(raw)>4096:raise ValueError("Oversized room snapshot")
        age,rgb=frame or (0,b"")
        if len(rgb) not in (0,SIZE):raise ValueError("Bad frame")
        sock.sendall(struct.pack("<BBBHH",cmd,self.reply[0],int(bool(rgb)),age,len(raw))+raw+rgb)
        before=self.reply[0]
        self.reply=struct.unpack("<BBBBiii",read_all(sock,16))
        if self.reply[0]==REVIEW and before!=REVIEW:self.review_at=time.monotonic()
        phase,post,_,_,number,_,_=self.reply
        if post:
            square=read_all(sock,SIZE) if post==3 else None
            if post==3 and self.fixture and square!=self.review_expected:
                raise AssertionError("Unity did not return the frozen fixture")
            if post==3 and c.practice:
                # Use the frozen square, even if a different sample is now selected.
                if square not in self.selection:raise ValueError("Practice requires a generated square")
                c.send("swatch",item=self.selection.index(square),round=number)
            else:
                c.send(("", "ready","pass","photo")[post],square,round=number)
            self.last_poll=time.monotonic()
        return self.reply

    def loop(self,sock):
        start=time.monotonic()
        while not self.stop.is_set() and time.monotonic()-start<1800:
            t=time.monotonic()
            phase=self.reply[0]
            cmd=0
            try:
                expected,key=self.commands.get_nowait()
                if expected==phase:
                    if key==5 and phase in (READY,AWARD):
                        self.camera=not self.client.practice and not self.camera
                    elif key==6 and phase==HUNT and not self.camera:
                        self.index=(self.index+1)%4
                    else:cmd=key
            except queue.Empty:pass
            frame=None
            if phase==HUNT and self.camera:
                if self.eye.proc is None and not self.eye.error:self.eye.start()
                frame=self.eye.get()
            elif phase==HUNT:
                frame=(0,self.selection[self.index])
            if frame:self.picture=(t-frame[0]*.001,frame[1])
            result=self.step(sock,cmd,frame)
            if result[0]==AWARD and phase!=AWARD:
                self.camera=False
            if result[0]!=HUNT:
                if self.eye.proc is not None or self.eye.error:self.eye.stop()
                self.picture=None
            self.info=(self.client.state,result,self.camera,self.client.vision)
            self.stop.wait(max(.005,.08-(time.monotonic()-t)))


def start_host():
    def online():
        con=http.client.HTTPConnection("127.0.0.1",PORT,timeout=2)
        try:
            con.request("GET","/")
            page=con.getresponse().read(16384)
            if b"Hoard &amp; Seek" in page and b"gala.js" not in page:
                raise RuntimeError("Close the old room console and relaunch for the Festival.")
            return b"Hoard &amp; Seek" in page
        except OSError:return False
        finally:con.close()
    if online():return
    directory=pathlib.Path(__file__).resolve().parents[1]
    proc=subprocess.Popen(["cmd.exe","/d","/c","Play Two Dragons.cmd"],cwd=directory,
                          creationflags=subprocess.CREATE_NEW_CONSOLE)
    for _ in range(90):
        if online():return
        if proc.poll() is not None:break
        time.sleep(1)
    raise RuntimeError("Could not start the room. Check the room console.")


def panel(code=None,start=False,festival=True):
    import tkinter as tk
    root=tk.Tk()
    root.title("Hoard & Seek   /   PICO seat")
    root.configure(bg="#102336",padx=15,pady=14)
    root.resizable(False,False)
    root.geometry("+16+45")
    def words(size,fg):
        w=tk.Label(root,bg="#102336",fg=fg,font=("Segoe UI",size,"bold"),
                   anchor="w",justify="left",wraplength=340)
        w.pack(fill="x",pady=4)
        return w
    title=words(16,"#ffce70")
    title.configure(text="Connecting to PICO…")
    room=words(11,"#8be7c6")
    preview=Preview(root,192)
    note=words(11,"white")
    note.configure(height=4,text="Sample first. Camera stays off unless selected before you ready up.")
    game=None
    stopped=threading.Event()
    failure=queue.Queue()
    def send(key):
        if game and len(game.info)==4:
            game.commands.put((game.info[1][0],key))
    def button(title,cmd):
        w=tk.Button(root,text=title,command=cmd,bg="#244658",fg="white",relief="flat",
                    font=("Segoe UI",11,"bold"),width=34,pady=5,state="disabled")
        w.pack(fill="x",pady=3)
        return w
    primary=button("Ready up",lambda:send(1))
    primary.configure(bg="#ffce70",fg="#102336")
    secondary=button("Pass",lambda:send(2))
    source=button("Use PS3 Eye next hunt",lambda:send(5))
    friend=button("Open browser seat",lambda:webbrowser.open_new_tab(
        f"http://127.0.0.1:{38497 if game.client.practice else PORT}/#{game.code}"))
    centre=button("Centre table",lambda:send(4))
    buttons=(primary,secondary,source,friend,centre)
    def worker():
        nonlocal game
        try:
            if start:start_host()
            prepare(BASE/"Builds/HoardFestival.apk",minimum=4)
            if stopped.is_set():return
            game=Duel(code,festival)
            if stopped.is_set():return
            game.run()
            failure.put("Session ended. Relaunch to play.")
        except Exception as e:
            failure.put(str(e) if isinstance(e,RuntimeError) else "Connection failed. Check PICO and room host.")
    def update():
        if not failure.empty():
            title.configure(text="Session closed")
            note.configure(text=failure.get())
            preview.show(None)
            for w in buttons:w.configure(state="disabled")
            return
        if game and len(game.info)==4:
            s,reply,camera,vision=game.info
            phase=reply[0]
            me=s["players"][s["seat"]]
            other=s["players"][1-s["seat"]]
            practice=game.client.practice
            picture=game.picture if phase==HUNT else None
            live=preview.show(picture)
            preview.canvas.itemconfigure(preview.copy,text="" if live else
                "Check the still in PICO" if phase==REVIEW else "Camera off")
            head=PHASES[phase]
            if s.get("length"):head+=f"   {s['turn']}/{s['length']}" if s["turn"] else "   /   Festival"
            if phase in (HUNT,REVIEW,5):head+=f"  {s['prompt']}  {(s['left']+999)//1000}s"
            if phase==AWARD and s.get("final"):
                head="A tie!" if me["bank"]==other["bank"] else "You win!" if me["bank"]>other["bank"] else "Friend wins!"
            title.configure(text=head)
            room.configure(text=f"Room {s['code']}   /   You {me['bank']}   /   Friend {other['bank']}")
            joined=other["joined"]
            message="Ready up here and in the browser." if joined else "Open the browser seat and choose Join."
            if practice and not joined:message="Enter this room code on the guest device."
            if phase==HUNT:
                hint=light_hint(picture[1]) if live and camera else ""
                message=s["notice"] or (game.eye.error if camera else "") or hint or s["criteria"]
            if phase==5:message=s["title"]+". "+s["criteria"]
            if phase==REVIEW:
                remaining=max(0,min((s["left"]+999)//1000,15-int(time.monotonic()-game.review_at)))
                offer="Confirm the sample. No photo is sent." if practice else "Only this still goes to the PC judge."
                message=f"Review ends in {remaining}s. "+offer
            if phase in (3,6,7,8):message="Watch the council table in PICO."
            if phase==6:message=next(p["offering"]["line"] for p in reversed(s["players"]) if p["offering"])
            if phase==AWARD:message=feedback(me["offering"],s["prompt"])+("\nRematch for a fresh hoard." if s.get("final") else "\nNext · "+s["next"])
            if vision!="ready":message="Local Qwen "+vision+". Wait for the judge before starting."
            note.configure(text=message if phase in (AWARD,6) else ("PS3 Eye" if camera else "Sample")+"  /  "+message)
            primary.configure(text={0:"Ready up",1:"Capture",2:"Offer it",4:"Rematch" if s.get("final") else "Next round"}.get(phase,"Wait"),
                state="normal" if vision=="ready" and (phase in (0,2,4) or phase==HUNT and live) else "disabled")
            secondary.configure(text="Retake" if phase==REVIEW else "Pass",
                state="normal" if phase in (1,2) else "disabled")
            swap=phase==HUNT and not camera
            source.configure(text="Swap sample" if swap else "Guest practice · Camera off" if practice else "Use samples" if camera else "Use PS3 Eye next hunt",
                command=lambda:send(6 if swap else 5),state="normal" if swap or (not practice and phase in (READY,AWARD)) else "disabled")
            friend.configure(state="disabled" if joined else "normal")
            centre.configure(state="normal")
        root.after(80,update)
    def close():
        stopped.set()
        if game:game.stop.set()
        root.destroy()
    root.protocol("WM_DELETE_WINDOW",close)
    threading.Thread(target=worker).start()
    update()
    root.mainloop()


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--start",action="store_true",help="start the room service if needed")
    parser.add_argument("--join",help="join the open seat of an existing browser room")
    parser.add_argument("--classic",action="store_true",help="endless colour-only Appraisal")
    args=parser.parse_args()
    panel(args.join.upper() if args.join else None,args.start,not args.classic)
