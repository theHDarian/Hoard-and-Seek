"""Exercise three commissions through the real panel with generated pictures, local Qwen and Unity."""
import argparse
from functools import partial
from pathlib import Path
from tkinter import ttk

from pip_device import run, sample, c, d
from royal_checks import CASES
import royal as r


def tour(root,game,panel,ready,phase,press,wait,capture,contrasts=False):
    def widgets(parent):
        for child in parent.winfo_children():
            yield child
            yield from widgets(child)
    yield from wait(.3)
    picker=next(w for w in widgets(root) if isinstance(w,ttk.Combobox))
    assert len(picker["values"])==4
    banks=[0,0]
    samples=("Pencil","Gold ring","Printed cap") if contrasts else ("Printed cap","Teacup","Pencil")
    for turn,drawing in enumerate(samples):
        game.eye.pixels=sample(drawing)
        assert not picker.instate(["disabled"]) and picker.current()==0
        if turn==1:
            picker.current(turn+1)
        next(w for w in widgets(root) if w.winfo_class()=="Button" and
             w["text"].startswith("Begin" if not turn else "Next hunt")).invoke()
        yield from phase(c.BRIEF)
        assert game.status[1]==r.FIRST+turn
        h=game.hearing
        assert h.turn==turn and h.brief==turn
        print(r.TITLES[turn],drawing,flush=True)
        if not turn:
            yield from wait(2)
            capture("brief")
        yield from phase(c.HUNT)
        assert 41<=game.status[2]<=45
        press(c.HUNT)
        yield from phase(c.FRAME)
        yield from wait(.85)
        press(c.FRAME)
        yield from phase(c.REVIEW)
        yield from wait(.25)
        assert not game.eye.active
        press(c.REVIEW)
        yield from phase(c.INSPECT)
        yield from ready(lambda:game.status[0]!=c.INSPECT)
        assert game.status[0]==c.WAIT, "Generated control needs retake"
        assert not any(game.status[28:]),"Marks leaked before the hearing"
        yield from phase(c.PODIUM)
        print("Portrait",game.status[14],flush=True)
        scores=[]
        for seat in (0,1):
            yield from phase(d.QUESTION,seat)
            mask=game.status[29+seat]
            physical=sum(r.marks(turn,mask))
            print("Question",ascii(h.prompt[seat]),"physical",r.marks(turn,mask),flush=True)
            if not seat:
                assert not game.status[30]
                if turn==1:
                    panel.skip.invoke()
                else:
                    pitch="It is enchanted. It can do anything." if contrasts else CASES[turn][0]
                    panel.editor.insert("1.0",pitch)
                    yield from wait(.46)
                    assert not h.answers[0] and panel.present["state"]=="normal"
                    panel.present.invoke()
                    yield from phase(d.PITCH,0)
                    assert h.answers[0]==pitch
            else:
                assert panel.editor["state"]=="disabled"
                yield from phase(d.PITCH,1)
                assert h.answers[1]==h.rival
                panel.reactions.winfo_children()[2].invoke()
            yield from phase(d.REWARD,seat)
            state=game.status
            assert state[29+seat]==mask and state[28]==0
            wit,logic=state[31+seat],state[33+seat]
            assert wit in (0,5,15) and logic in (0,5,15)
            if not seat and turn==1:
                assert wit==logic==0
            merit=physical+wit+logic
            speed=state[25+seat]-merit
            assert 0<=speed<=20 and (merit or not speed)
            scores.append((merit,speed))
            print("Merit, speed",scores[-1],"pitch",wit,logic,ascii(h.replies[seat]),flush=True)
            yield from wait(1.75)
            capture(("rival" if seat else "trial")+str(turn))
        yield from phase(r.DELIBERATION)
        winner=game.status[28]-1
        assert winner in (0,1) and scores[winner]==max(scores)
        assert not any(game.status[23:25])
        yield from phase(r.PROCLAMATION)
        print("Favourite",winner,ascii(h.line),"generated",h.line not in (*r.FALLBACK,None),flush=True)
        assert game.status[23+winner]==20 and game.status[24-winner]==0
        yield from wait(1.54)
        capture("decree"+str(turn))
        yield from phase(c.RESULT)
        yield from wait(.45)
        result=game.status
        assert game.hearing is None and not panel.last and not panel.editor.get("1.0","end-1c")
        assert result[28]==winner+1 and result[12] in (1,2,3)
        for i in (0,1):
            gold=sum(scores[i])+(20 if i==winner else 0)
            assert result[10+i]==gold and 0<=gold<=120
            banks[i]+=gold
            assert int.from_bytes(result[6+2*i:8+2*i],"little")==banks[i]
        print("Banks",banks,flush=True)
        if turn==2:
            capture("totals")
            yield from wait(4)
            assert game.status[6:13]==result[6:13]
    print("PASS: three decrees, six trials, pitch, decline, election, banks and replay",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--views",type=Path)
    parser.add_argument("--contrasts",action="store_true")
    args=parser.parse_args()
    run(args.views,partial(tour,contrasts=args.contrasts),royal=True)
