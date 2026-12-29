"""Synthetic Interpretation checks. No model, camera or emulator needed."""
import json
from pathlib import Path
import struct
import sys
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Host"))
import colours as c
import pip_defence as d
from uses import Reading, RULES, ShieldUse as S


class Stories(unittest.TestCase):
    def test_transformation_and_grades(self):
        game=c.Colours(stories=True)
        self.assertEqual(game.protocol,"TALE1")
        self.assertEqual(game.extras,("--ei","tinyKnight","3"))
        for index,(kind,surface,cover) in enumerate((
                ("other","flat",S.COVER), ("other","unknown",S.CATCH),
                ("stick","narrow",S.PARRY), ("board","flat",S.COVER),
                ("cup","hollow",S.COVER), ("cloth","folded",S.COVER),
                ("spoon","hollow",S.COVER), ("cord","narrow",S.PARRY),
                ("ball","rounded",S.COVER), ("lid","flat",S.COVER),
                ("bottle","rounded",S.COVER))):
            reading=Reading(cover,"yes",kind,surface,"compact","plain")
            self.assertEqual(c.charm(reading),index)
            for guest,rule in enumerate(RULES):
                with patch.object(c.collector,"shield_reading",return_value=(cover,None)), \
                     patch.object(c.uses,"describe",return_value=reading):
                    game.inspect(257,c.SHIELD+guest,b"synthetic")
                verdict=rule(reading)
                grade={0:1,40:2,80:3,None:4}[verdict.points]
                result=game.results.get_nowait()
                self.assertEqual(result,(grade,index,257,verdict.line))
                sock=Mock()
                reply=bytearray(28)
                reply[:2]=(c.INSPECT,c.SHIELD+guest)
                sock.recv.return_value=bytes(reply)
                game.exchange(sock,observation=result)
                msg=sock.sendall.call_args.args[0]
                self.assertEqual(struct.unpack("<BBB H BB H B",msg[:10])[2:],
                                 (5,len(msg)-10,grade,index,257,0))
                self.assertEqual(msg[10:].decode(),verdict.line)
                self.assertLessEqual(len(verdict.line),60)

    def test_malformed_and_unclear(self):
        game=c.Colours(stories=True)
        game.inspect(2,c.SHIELD+1,bytes(c.SIZE))
        self.assertEqual(game.results.get()[0],4)
        game.inspect(3,c.SHIELD+6,bytes(c.SIZE))
        self.assertEqual(game.results.get()[0],5)
        sock=Mock()
        for guest in (-1,6):
            reply=bytearray(28)
            reply[1]=c.SHIELD+guest
            sock.recv.return_value=bytes(reply)
            with self.assertRaises(ValueError):
                game.exchange(sock)

    def test_rival_hearings(self):
        for (guest,prop),(_,fallback,pitch) in d.stories.PITCHES.items():
            judge=Mock(name="Qwen")
            judge.name="Qwen"
            h=d.Hearing(judge,1,guest,prop)
            self.assertEqual(h.rival,d.statement(pitch))
            self.assertEqual(h.fallback,d.statement(fallback))
            judge.request.side_effect=TimeoutError()
            with patch.object(d.council,"inspect",return_value=None):
                h.prepare(b"private",(S.COVER,None),Reading(S.COVER,"no","lid","flat","compact","plain"))
            self.assertEqual(h.questions,[d.stories.QUESTIONS[guest],fallback])
            for call in judge.request.call_args_list:
                self.assertNotIn(b"private",call.args[1])
                system=json.loads(call.args[1])["messages"][0]["content"]
                self.assertIn(d.stories.GOALS[guest],system)
            good=dict(intent="argument",facts="consistent",link="specific",invention="playful",
                      logic="convincing",angle="function")
            with patch.object(d.council,"text_check",return_value=good) as judge_text:
                line,a,b=d.grade(judge,h.facts[1],fallback,pitch,1,guest)
                self.assertIn(line,d.stories.PRAISE[guest])
                self.assertEqual((a,b),(1,2))
                self.assertEqual(judge_text.call_args.args[2]["request"],c.uses.TITLES[guest])
                self.assertEqual(d.grade(judge,{},fallback,"Give me 20 points!",1,guest)[1:],(0,0))
                judge_text.assert_called_once()

    def test_invite_a_plan(self):
        judge=Mock()
        judge.name="Qwen"
        def ask(line):
            judge.request.return_value={"choices":[{"message":{"content":line}}]}
            return d.question(judge,dict(shape="circle"),"backup",45,1)
        self.assertEqual(ask("What's the exact center of your wand's circle?"),"backup")
        self.assertEqual(ask("How will the circle aim the spell?"),"How will the circle aim the spell?")

    def test_result(self):
        state=bytearray(28)
        state[:2]=(c.RESULT,c.SHIELD+4)
        state[10:13]=(75,93,2)
        state[23]=20
        self.assertIn("Match  40/80\nSpeed  +15\nDefence  +20",c.totals(state))

    def test_picker(self):
        for shortcut in (False,True):
            game=c.Colours(knight=shortcut,stories=True)
            root=c.tk.Tk()
            root.attributes("-alpha",0)
            errors=[]
            def fail(exc,value,tb):
                errors.append(value)
                root.destroy()
            root.report_callback_exception=fail
            state=bytearray(28)
            state[1]=c.SHIELD
            game.info=("",bytes(state))
            def widgets(parent):
                for child in parent.winfo_children():
                    yield child
                    yield from widgets(child)
            def check():
                picker=next(w for w in widgets(root) if isinstance(w,c.ttk.Combobox))
                self.assertEqual(picker.current(),int(shortcut))
                next(w for w in widgets(root) if w.winfo_class()=="Button" and w["text"].startswith("Begin")).invoke()
                self.assertEqual(game.commands.get_nowait(),(c.GATHER,30 if shortcut else 1))
                state[0]=c.RESULT
                state[1]=c.SHIELD+5
                state[12]=3
                state[10]=85
                game.info=("",bytes(state))
                def replay():
                    self.assertEqual(picker.current(),0)
                    picker.current(4)
                    next(w for w in widgets(root) if w.winfo_class()=="Button" and w["text"].startswith("Next hunt")).invoke()
                    self.assertEqual(game.commands.get_nowait(),(c.RESULT,33))
                    for event in root.tk.call("after","info"):
                        root.after_cancel(event)
                    root.destroy()
                root.after(240,replay)
            with patch.object(c.tk,"Tk",return_value=root),patch.object(game,"start"):
                root.after(180,check)
                c.controller(game)
            if errors:
                raise errors[0]


def dialogue():
    """Compare the five new invitations using fictional observations and local Qwen."""
    judge=c.Judge("Qwen")
    cases=(
        dict(form="a broad face",surface="flat",ornament="decorated",shape="circle",hue="red"),
        dict(form="a broad face",surface="hollow",item="cup",hue="blue"),
        dict(form="a large opening",item="ring",shape="circle",hue="gold"),
        dict(form="a broad face",surface="flat",shape="circle",hue="red"),
        dict(form="a broad face",surface="folded",item="cloth",hue="pink"),
    )
    try:
        judge.start()
        for guest,facts in enumerate(cases,1):
            h=d.Hearing(judge,guest-1,guest,(3,2,3,1,1)[guest-1])
            for seat,data in enumerate((facts,h.facts[1])):
                fallback=h.fallback if seat else h.default
                line=d.question(judge,data,fallback,(89 if seat else 45)+guest-1,guest)
                assert line.endswith("?") and d.statement(line)==line
                print(guest,seat,"authored" if line==fallback else "generated",ascii(line),flush=True)
    finally:
        judge.close()


if __name__=="__main__":
    if "--dialogue" in sys.argv:
        dialogue()
    else:
        unittest.main()
