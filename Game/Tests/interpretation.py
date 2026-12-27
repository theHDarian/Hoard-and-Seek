"""Camera-free trial for the Collector. Run with --vision for local Qwen."""
import statistics
import sys
import time
import tkinter as tk
import unittest
from unittest.mock import Mock,patch
from vision import Judge, square, sample, SIZE
from hue_trials import offerings
from prompt_trials import patterns
from collector import BRIEFS, Observation, observe, verdict, samples
import interpret


def items():
    yield "disc",sample((56,137,189)),("strong","absent")
    yield "tile",square((206,88,38),(156,156,156)),("strong","absent")
    for label,rgb,_,_ in offerings():
        if label=="orange pencil":yield label,rgb,("absent","strong")
        if label=="two-tone bag":yield label,rgb,("strong","absent")
    for label,rgb,_,_ in patterns():
        if label=="book body":yield label,rgb,("strong","absent")
    expected={"upright rod":("absent","strong"),"ring":("partial","absent"),"paddle":("strong","partial")}
    for name,rgb in samples():yield name,rgb,expected[name]
    yield "empty",bytes([188])*SIZE,("retry","retry")


class Contracts(unittest.TestCase):
    def test_panel(self):
        root=tk.Tk()
        root.withdraw()
        model,eye=Mock(),Mock(latest=None,error="")
        model.infer.return_value=('{"shape":"broad","body":"filled","tip":"yes"}',.5)
        errors=[]
        def widgets(parent):
            for child in parent.winfo_children():
                yield child
                yield from widgets(child)
        steps=["Paddle","Ask the Collector","Clear","Start PS3 Eye","Freeze square",
               "Ask the Collector","Clear","Close"]
        def drive(i=0,tries=0):
            try:
                btn={w["text"]:w for w in widgets(root) if isinstance(w,tk.Button)}
                canvas=next(w for w in widgets(root) if isinstance(w,tk.Canvas))
                image=canvas.itemcget(1,"image")
                if steps[i] not in btn or (i==4 and not image):
                    self.assertLess(tries,120,steps[i])
                    return root.after(30,drive,i,tries+1)
                if i in (0,1,2,3):eye.start.assert_not_called()
                if i in (0,3,7):self.assertFalse(image)
                if i in (1,5):
                    self.assertTrue(image)
                    self.assertEqual(model.infer.call_count,int(i==5))
                if i in (2,6):
                    words=[w["text"] for w in widgets(root) if isinstance(w,tk.Label)]
                    self.assertIn("Strong",words)
                    self.assertIn("Partial",words)
                    self.assertTrue(image)
                if i==3:eye.latest=(time.monotonic(),bytes((83,134,224))*384**2)
                btn[steps[i]].invoke()
                if i<7:root.after(85,drive,i+1)
            except Exception as exc:
                errors.append(exc)
                root.destroy()
        root.after(80,drive)
        with patch.object(tk,"Tk",return_value=root),patch.object(interpret,"Judge",return_value=model), \
             patch.object(interpret,"Eye",return_value=eye):
            interpret.panel()
        if errors:raise errors[0]
        self.assertEqual(model.infer.call_count,2)
        eye.start.assert_called_once()

    def test_different_uses(self):
        for shape,body,tip,pair in [
            ("broad","filled","no",("strong","absent")),
            ("slender","filled","yes",("absent","strong")),
            ("broad","open","no",("partial","absent")),
            ("broad","filled","yes",("strong","partial")),
            ("unclear","filled","yes",("retry","retry")),
            ("broad","unknown","no",("retry","absent"))]:
            seen=Observation(shape,body,tip)
            self.assertEqual(tuple(verdict(b,seen)[0] for b in BRIEFS),pair)

    def test_strict_schema(self):
        judge=Mock()
        good='{"shape":"broad","body":"filled","tip":"yes"}'
        for raw in ["[]","{}",good.replace("broad","strong"),good[:-1]+',"gold":100}',
                    good[:-1]+',"tip":"no"}']:
            judge.infer.return_value=raw,.1
            with self.assertRaises(ValueError):observe(judge,bytes(SIZE))
        judge.infer.return_value=good,.1
        self.assertEqual(observe(judge,bytes(SIZE))[0],Observation("broad","filled","yes"))


def trial():
    judge=Judge("Qwen")
    times=[]
    scores=[0,0]
    try:
        judge.start()
        for name,rgb,expected in items():
            seen,t=observe(judge,rgb)
            times.append(t)
            grades=tuple(verdict(b,seen)[0] for b in BRIEFS)
            print(name,seen,grades,"expected",expected,flush=True)
            for i,g in enumerate(grades):scores[i]+=int(g==expected[i])
        print("Shield and wand",scores,"out of",len(times),"median seconds",statistics.median(times[1:]))
    finally:judge.close()


if __name__=="__main__":
    if "--vision" in sys.argv:trial()
    else:unittest.main()
