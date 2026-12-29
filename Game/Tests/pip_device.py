"""Tiny Knight end to end. Uses drawings, real local Qwen and the installed emulator."""
import argparse
from pathlib import Path
import sys
import threading
import time
import tkinter as tk
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Host"))
import colours as c
import pip_defence as d
import pip_panel
from lab_device import screen
from lab_samples import sample
from play import AVD, adb, get_avd

class Drawing:
    """The controller can only request generated pixels in this test."""
    def __init__(self):
        self.pixels=sample("Printed cap")
        self.error=""
        self.active=False

    def start(self):
        self.active=True

    def stop(self):
        self.active=False

    @property
    def latest(self):
        return (time.monotonic(),self.pixels) if self.active else None

    def get(self):
        return (0,self.pixels) if self.active else None


def run(views, tour=None, royal=False):
    if get_avd()!=AVD or adb("shell","getprop","sys.boot_completed")!="1":
        raise RuntimeError("Expected the dedicated PICO emulator")
    game=c.Colours(royal=True) if royal else c.Colours(stories=True) if tour else c.Colours(True,True)
    if game.package in adb("shell","ps","-A"):
        raise RuntimeError("Close the previous hunt first")
    game.eye=Drawing()
    root=tk.Tk()
    root.attributes("-alpha",0)
    panel=None
    real_panel=pip_panel.Panel
    def create(*args):
        nonlocal panel
        panel=real_panel(*args)
        return panel

    runid=("royal-" if royal else "story-" if tour else "pip-")+str(time.time_ns())
    print(runid,flush=True)
    captures=[]
    errors=[]
    def capture(name):
        if not views:
            return
        def shot():
            try:
                screen(views,runid+"-"+name,game.package)
            except Exception as error:
                errors.append(error)
        captures.append(threading.Thread(target=shot))
        captures[-1].start()

    def driver():
        deadline=time.monotonic()+(750 if tour else 320)
        def ready(predicate):
            while not predicate():
                if time.monotonic()>deadline or game.info[0].startswith("Connection stopped"):
                    raise RuntimeError("Controller stalled: "+game.info[0])
                yield
        def wait(seconds):
            end=time.monotonic()+seconds
            yield from ready(lambda:time.monotonic()>=end)
        def phase(p,seat=None):
            def reached():
                s=game.info[1]
                return s and s[0]==p and (seat is None or (s[21]==seat and s[22] and
                    panel.last and panel.last[:3]==(p,seat,1)))
            yield from ready(reached)
            print(game.phases[p],seat if seat is not None else "",flush=True)
        def press(p,key=1):
            game.commands.put((p,key))

        yield from phase(c.GATHER)
        if tour:
            yield from tour(root,game,panel,ready,phase,press,wait,capture)
            for shot in captures:
                yield from ready(lambda:not shot.is_alive())
            return
        bank=[0,0]
        for turn in range(2):
            press(c.RESULT if turn else c.GATHER)
            yield from phase(c.BRIEF)
            yield from phase(c.HUNT)
            press(c.HUNT)
            yield from phase(c.FRAME)
            yield from wait(.8)
            press(c.FRAME)
            yield from phase(c.REVIEW)
            yield from wait(.25)
            assert not game.eye.active
            press(c.REVIEW)
            yield from phase(c.PODIUM)
            assert game.status[14], "Missing cap cutout"
            yield from phase(d.QUESTION,0)
            h=game.hearing
            assert h.turn==turn and not h.answers[0] and not game.eye.active
            base=list(game.status[25:27])
            assert 80<=base[0]<=100 and base[1]==(94 if turn else 91)
            assert game.status[23:25]==bytes(2)
            # All lines observed here come from the generated controls alone.
            print("Base",base,"question",ascii(h.prompt[0]),flush=True)
            if not turn:
                panel.editor.insert("1.0","He wears it like a turtle shell. When arrows come he ducks behind the red circle.")
                yield from wait(.4)
                assert not h.answers[0] and h.drafts.empty()
                capture("question")
                yield from wait(6 if views else .2)
                panel.present.invoke()
                yield from phase(d.PITCH,0)
                assert "turtle" in h.answers[0]
                yield from wait(.25)
                capture("pitch")
            else:
                panel.skip.invoke()
            yield from phase(d.REWARD,0)
            bonus=game.status[23]
            print("Ember bonus",bonus,ascii(h.replies[0]),flush=True)
            assert (bonus==0 if turn else 0<bonus<=20)
            if not turn:
                yield from wait(1.35)
                capture("reward")
            yield from phase(d.QUESTION,1)
            print("Juniper question",ascii(h.prompt[1]),flush=True)
            assert panel.editor["state"]=="disabled"
            if not turn:
                panel.reactions.winfo_children()[2].invoke()
            yield from phase(d.PITCH,1)
            assert h.answers[1]==h.rival
            panel.reactions.winfo_children()[0 if turn else 3].invoke()
            yield from wait(.15)
            capture("rival"+str(turn))
            yield from phase(d.REWARD,1)
            other=game.status[24]
            assert 0<=other<=20 and other%5==0 and bonus%5==0
            print("Juniper bonus",other,flush=True)
            if turn:
                yield from wait(1.65)
                capture("standings")
            yield from phase(c.RESULT)
            yield from wait(.35)
            result=game.status
            assert game.hearing is None and not panel.last and not panel.editor.get("1.0","end-1c")
            for i,extra in enumerate((bonus,other)):
                assert result[10+i]==base[i]+extra
                bank[i]+=base[i]+extra
                assert int.from_bytes(result[6+2*i:8+2*i],"little")==bank[i]
            print("Banks",bank,flush=True)
            yield from wait(.4)
            assert game.status[6:13]==result[6:13]
        for shot in captures:
            yield from ready(lambda:not shot.is_alive())
        print("PASS: two hearings, prior marks, public captions, decline, two ledgers and reset.",flush=True)

    actions=driver()
    def fail(exc,value,tb):
        errors.append(value)
        root.destroy()
    root.report_callback_exception=fail
    def step():
        try:
            next(actions)
        except StopIteration:
            root.destroy()
        except Exception as error:
            errors.append(error)
            root.destroy()
        else:
            root.after(45,step)

    with patch.object(c.tk,"Tk",return_value=root),patch.object(pip_panel,"Panel",create):
        root.after(150,step)
        c.controller(game)
    for job in captures:
        job.join()
    if errors:
        raise errors[0]


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--views",type=Path)
    run(parser.parse_args().views)
