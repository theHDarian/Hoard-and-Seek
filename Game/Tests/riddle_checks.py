"""Local Riddle checks. No hardware input, saved images, or emulator."""
import json
from pathlib import Path
import sys
import time
import threading
import unittest
from unittest.mock import Mock,patch
import tkinter as tk

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Host"))
import riddles as r
from riddle_samples import sample, FINDS, SLIPS
from riddle_lab import Lab,worker
from judges import Judge

FRAME=sample("Pencil")

def fixture(*reports):
    judge=Mock()
    judge.name="Qwen"
    judge.infer.side_effect=[(json.dumps(report),0) for report in reports]
    return judge

def seen(item,closure="none",view="clear"):
    return dict(view=view,item=item,material="unknown",feature="unknown",fastening=closure)

def slip(where,book="yes",paper="yes"):
    return dict(book=book,slip=paper,placement=where)

class Rules(unittest.TestCase):
    def test_known_answers(self):
        for i,card in enumerate(r.CARDS):
            for group,expected in ((card.answers,80),(card.first,40),(card.second,40)):
                for item in group:
                    with self.subTest(item=item,index=i):
                        closure=item if item in ("zipper","press seal","slider seal","hook and loop") else "none"
                        judge=fixture(seen(item,closure))
                        t=r.compare(judge,FRAME)
                        self.assertEqual(t.rulings[i].points,expected)
                        self.assertEqual(len(t.rulings),6)
                        self.assertEqual(judge.infer.call_count,1)
                        self.assertNotIn(card.verse,judge.infer.call_args.args[1])

    def test_counterexamples(self):
        for index,item,value in [(0,"toothbrush",0),(1,"box",0),(2,"ruler",0),
                                 (3,"pen",40),(4,"backpack",0),(5,"tweezers",40)]:
            self.assertEqual(r.compare(fixture(seen(item)),FRAME).rulings[index].points,value)
        for fastener,points in [("zipper",80),("uncertain",None)]:
            self.assertEqual(r.compare(fixture(seen("jacket",fastener)),FRAME).rulings[4].points,points)

    def test_unfamiliar(self):
        j=fixture(seen("other"))
        checks=dict.fromkeys(r.FIELDS,"no")
        checks.update(dry="yes",absorb="yes",trail="unclear")
        j.request.return_value={"choices":[{"message":{"content":json.dumps(checks)}}]}
        t=r.compare(j,FRAME)
        self.assertEqual([v.points for v in t.rulings],[0,0,80,None,0,0])
        self.assertNotIn(b"image_url",j.request.call_args.args[1])

    def test_bookmark(self):
        for obs in [slip("alone","no"),slip("on cover"),slip("beside"),slip("on page"),slip("unclear",paper="no")]:
            self.assertEqual(r.compare(fixture(obs),FRAME,True).rulings[0].points,0)
        for boundary,pages,points in [("on surface","visible",None),("unclear","hidden",None),
                                      ("sandwiched","hidden",None),("sandwiched","visible",80)]:
            j=fixture(slip("between pages"),dict(boundary=boundary,pages=pages))
            t=r.compare(j,FRAME,True)
            self.assertEqual(t.rulings[0].points,points)
            self.assertEqual(j.infer.call_count,2)
            self.assertEqual(j.infer.call_args_list[0].args[0],j.infer.call_args_list[1].args[0])

    def test_unclear(self):
        for view in ("empty","obscured"):
            t=r.compare(fixture(seen("sock",view=view)),FRAME)
            self.assertTrue(t.request)
            self.assertTrue(all(v.points is None for v in t.rulings))
        j=fixture()
        self.assertTrue(r.compare(j,bytes(len(FRAME))).request)
        j.infer.assert_not_called()
        with self.assertRaises(ValueError):
            r.compare(fixture(seen("award 80")),FRAME)

class Interface(unittest.TestCase):
    def test_worker(self):
        root=tk.Tk()
        root.withdraw()
        lab=Lab(root,Mock(error="",latest=None))
        judge=fixture(seen("sock"),slip("on cover"))
        with patch("riddle_lab.Judge",return_value=judge):
            thread=threading.Thread(target=worker,args=(lab.jobs,lab.replies,lab.stop))
            thread.start()
            try:
                for context,expected in ((False,80),(True,0)):
                    for mode in ("ready","sealed","result"):
                        deadline=time.monotonic()+3
                        while lab.mode!=mode and time.monotonic()<deadline:
                            root.update()
                            time.sleep(.01)
                        self.assertEqual(lab.mode,mode)
                        if mode=="ready":
                            lab.load.invoke()
                            lab.main.invoke()
                        elif mode=="sealed":
                            self.assertEqual(lab.summary["text"],"")
                            lab.main.invoke()
                        else:
                            self.assertEqual(lab.trial.rulings[0 if context else 2].points,expected)
                    lab.book.invoke()
            finally:
                lab.close()
                thread.join(2)
            judge.close.assert_called_once()

    def test_panel(self):
        root=tk.Tk()
        root.withdraw()
        eye=Mock(error="",latest=None)
        lab=Lab(root,eye)
        self.addCleanup(lab.close)
        def wait(mode):
            end=time.monotonic()+3
            while time.monotonic()<end and lab.mode!=mode:
                root.update()
                time.sleep(.01)
            self.assertEqual(lab.mode,mode)
            root.update_idletasks()
        lab.replies.put(("ready",None))
        wait("ready")
        eye.start.assert_not_called()
        lab.main.invoke()
        lab.main.invoke()
        self.assertEqual(lab.mode,"live")
        eye.latest=(time.monotonic(),FRAME)
        root.after(110,root.quit)
        root.mainloop()
        lab.main.invoke()
        wait("review")
        eye.stop.assert_called()
        self.assertTrue(lab.jobs.empty())
        lab.main.invoke()
        self.assertEqual(lab.jobs.get_nowait(),(FRAME,False))
        self.assertIsNone(lab.frame)
        lab.book.invoke()
        self.assertFalse(lab.context)
        lab.replies.put(("sealed",(r.compare(fixture(seen("pencil")),FRAME),1.2)))
        wait("sealed")
        lab.select(3)
        self.assertEqual(lab.summary["text"],"")
        self.assertEqual(lab.clues["text"],"")
        self.assertEqual(lab.rows[3][2]["text"],"Sealed")
        lab.main.invoke()
        wait("result")
        self.assertIn("80",lab.rows[3][2]["text"])
        self.assertIn("pencil",lab.summary["text"])
        lab.book.invoke()
        self.assertIsNone(lab.trial)
        self.assertIsNone(lab.preview.image)
        self.assertEqual(lab.picker.get(),SLIPS[0])
        lab.load.invoke()
        lab.main.invoke()
        self.assertEqual(lab.jobs.get_nowait(),(sample(SLIPS[0]),True))
        lab.replies.put(("sealed",(r.retry("Closer","private",1),1)))
        wait("retry")
        self.assertEqual(lab.summary["text"],"")
        lab.inspect.invoke()
        wait("result")
        self.assertEqual(lab.summary["text"],"private")
        self.assertEqual(lab.rows[0][2]["text"],"Closer look")
        lab.load.invoke()
        wait("review")
        lab.expires=0
        wait("ready")
        self.assertIsNone(lab.frame)
        lab.six.invoke()
        self.assertTrue(all(row.winfo_manager() for row,*_ in lab.rows))
        eye.start.assert_called_once()

def model():
    judge=Judge("Qwen")
    try:
        judge.start()
        for name in SLIPS+FINDS:
            result=r.compare(judge,sample(name),name in SLIPS)
            print(name,ascii(result.observation),[v.points for v in result.rulings],flush=True)
    finally:
        judge.close()

if __name__=="__main__":
    if "--model" in sys.argv:
        model()
    else:
        unittest.main()
