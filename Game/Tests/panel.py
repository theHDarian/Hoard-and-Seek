"""Drive a hidden panel with a fake camera and judge. No network, camera or disk results."""
import pathlib
import sys
import time
import tkinter as tk
import unittest
from unittest.mock import patch, Mock
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"Host"))
import compare
from judges import Result


class Panel(unittest.TestCase):
    def test_second_look_cues(self):
        results={n:Result("absent",.8,"can",tone="beige") for n in compare.NAMES}
        self.assertIn("light",compare.elder(results,"YELLOW",False))
        results["Revised"]=Result("strong",.8,"lid")
        self.assertIn("Turn",compare.elder(results,"YELLOW",False))
        self.assertIn("second look",compare.elder(results,"YELLOW",True))
        self.assertIn("No verdict",compare.elder({},"YELLOW",True))

    def test_hold_and_clear(self):
        root=tk.Tk()
        root.withdraw()
        eye=Mock(latest=None,error="")
        model=Mock(name="Qwen")
        model.infer.return_value=('{"bbox_2d":[50,50,950,950]}',.75)
        model.evaluate.return_value=Result("strong",.8,"cup · red")
        def widgets(w):
            for child in w.winfo_children():
                yield child
                yield from widgets(child)
        errors=[]
        frame=None
        def step(n=0,attempts=0):
            nonlocal frame
            try:
                buttons={w.cget("text"):w for w in widgets(root) if isinstance(w,tk.Button)}
                action=["Start camera","Freeze square","Should match","Second look","Freeze square","Offer second view","Next test","Close"][n]
                canvas=next(w for w in widgets(root) if isinstance(w,tk.Canvas))
                image=canvas.itemcget(1,"image")
                if action not in buttons or (n in (1,4) and not image):
                    if attempts>90:
                        raise AssertionError(action)
                    root.after(25,step,n,attempts+1)
                    return
                if n in (0,3):
                    eye.latest=(time.monotonic(),bytes((235,205,32))*384**2)
                if n in (1,4):
                    frame=image
                    eye.latest=None
                if n in (2,3,5,6):
                    self.assertTrue(frame)
                    self.assertEqual(frame,image)
                if n==6:
                    self.assertNotIn("Second look",buttons)
                    buttons["Show measured area"].invoke()
                    self.assertIn("Hide measured area",[w.cget("text") for w in buttons.values()])
                    self.assertTrue(all(str(w.cget("state"))=="disabled" for w in widgets(root) if isinstance(w,tk.Radiobutton)))
                if n==7:
                    self.assertFalse(image)
                    self.assertEqual(str(buttons["Show measured area"].cget("state")),"disabled")
                buttons[action].invoke()
                if n<7:
                    root.after(100,step,n+1)
            except Exception as exc:
                errors.append(exc)
                root.destroy()
        root.after(70,step)
        stats=compare.Stats()
        with patch.object(tk,"Tk",return_value=root),patch.object(compare,"Eye",return_value=eye), \
                patch.object(compare,"Judge",return_value=model),patch.object(stats,"save"), \
                patch.object(compare,"Stats",return_value=stats), \
                patch.object(compare,"original",return_value=model.evaluate.return_value):
            compare.main()
        if errors:
            raise errors[0]
        self.assertEqual((stats.trials,stats.scored),(1,1))
        self.assertEqual(stats.summary()["second_looks"],{"strong->strong":1})


if __name__=="__main__":
    unittest.main()
