"""Camera-free tour with the real Windows picker, Qwen, segmentation and PICO player."""
import argparse
from pathlib import Path
from tkinter import ttk

from pip_device import run, sample, c, d

CASES = (
    ("Pencil", "The fairy draws a star with the pencil tip. It flies wherever she points!"),
    ("Teacup", "The mouse sits in the cup and ties a sail to the handle to catch the wind."),
    ("Gold ring", "Slip the ring over his eyes so it stays in place through every royal hop."),
    ("Ruler", "March along the ruler. The lines tell each ant where to stand."),
    ("Striped sock", "The hamster crawls inside the sock and the cuff keeps his toes warm."),
    ("Printed cap", "He ducks behind the red disc like a turtle hiding in its shell."),
)


CONTRASTS = (
    ("Printed cap", "Aim the circle at the sky. A round spell shoots through the centre like a cannon!"),
    ("Printed cap", "Flip the cap over. Its rim keeps the mouse dry as the little boat floats across."),
    ("Pencil", "The frog balances it between his eyes. Its golden point makes a royal spike."),
    ("Printed cap", "Roll the cap across the stream like a wheel with the ants riding inside the rim."),
    ("Pencil", "Tie a leaf to each end of the pencil and the hamster has a hammock."),
    ("Gold ring", "Hook the ring over the enemy's lance and let the horse pull Pip out of danger!"),
)


def tour(root,game,panel,ready,phase,press,wait,capture,cases=CASES):
    def widgets(parent):
        for child in parent.winfo_children():
            yield child
            yield from widgets(child)

    yield from wait(.32)
    picker=next(w for w in widgets(root) if isinstance(w,ttk.Combobox))
    assert len(picker["values"])==7
    bank=[0,0]
    last=-2
    for turn,(drawing,pitch) in enumerate(cases):
        guest=(turn+1)%6
        game.eye.pixels=sample(drawing)
        assert not picker.instate(["disabled"]) and picker.current()==0
        if turn==1:
            picker.current(guest+1)
        # Invoke the real panel so automatic selection and the manual override both run.
        next(w for w in widgets(root) if w.winfo_class()=="Button" and
             w["text"].startswith("Begin" if not turn else "Next hunt")).invoke()
        yield from phase(c.BRIEF)
        assert game.status[1]==c.SHIELD+guest, (guest, game.status[1])
        # Act returns the new phase immediately. Changed clears the old portrait
        # on the next Unity Update, before rendering the first briefing frame.
        yield from ready(lambda:not game.status[14] or game.status[0]!=c.BRIEF)
        assert game.status[0]==c.BRIEF, "Previous portrait survived the briefing"
        print(c.uses.TITLES[guest],drawing,flush=True)
        if turn==0:
            yield from wait(2.0)
            capture("brief")
        yield from phase(c.HUNT)
        press(c.HUNT)
        yield from phase(c.FRAME)
        yield from wait(.85)
        press(c.FRAME)
        yield from phase(c.REVIEW)
        yield from wait(.32)
        assert not game.eye.active
        press(c.REVIEW)
        yield from phase(c.INSPECT)
        yield from ready(lambda:game.status[0]!=c.INSPECT)
        assert game.status[0]==c.WAIT, "Generated control needs retake"
        yield from phase(c.PODIUM)
        h=game.hearing
        assert h.guest==guest and not game.eye.active
        print("Cutout",game.status[14],"rival",game.status[27],flush=True)
        yield from wait(3.25 if cases is CONTRASTS else 1.9)
        capture("guest"+str(guest))
        if turn in (0,1,4):
            yield from wait(6.45)
            capture("rival"+str(guest))
        yield from ready(lambda:game.status[0] in (d.QUESTION,c.RESULT))
        asked=game.status[0]==d.QUESTION
        if asked:
            assert turn>last+1
            last=turn
            yield from phase(d.QUESTION,0)
            base=list(game.status[25:27])
            print("Question",ascii(h.prompt[0]),flush=True)
            panel.editor.insert("1.0",pitch)
            yield from wait(.45)
            assert panel.present["state"]=="normal"
            panel.present.invoke()
            yield from phase(d.PITCH,0)
            assert h.answers[0]==pitch
            capture("defence"+str(guest))
            yield from phase(d.REWARD,0)
            yield from phase(d.QUESTION,1)
            print("Rival",ascii(h.prompt[1]),flush=True)
            panel.reactions.winfo_children()[0].invoke()
            yield from phase(d.PITCH,1)
            assert h.answers[1]==h.rival
            yield from phase(d.REWARD,1)
        yield from phase(c.RESULT)
        yield from wait(.44)
        state=game.status
        assert state[12] in (1,2,3) and not panel.last and game.hearing is None
        assert not panel.editor.get("1.0","end-1c")
        for i in range(2):
            bonus=state[23+i]
            assert bonus in range(0,21,5)
            if asked:
                assert state[10+i]==base[i]+bonus
            else:
                assert bonus==0
            bank[i]+=state[10+i]
            assert int.from_bytes(state[6+2*i:8+2*i],"little")==bank[i]
        print("Grade",state[12],"bonus",list(state[23:25]),"banks",bank,flush=True)
    print("PASS six performances, rotation, cooldown, totals and reset",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--views",type=Path)
    parser.add_argument("--contrasts",action="store_true")
    args=parser.parse_args()
    from functools import partial
    run(args.views,partial(tour,cases=CONTRASTS if args.contrasts else CASES))
