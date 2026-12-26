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
    def test_hold_and_clear(self):
        root=tk.Tk()
        root.withdraw()
        eye=Mock(latest=None,error="")
        model=Mock(name="Qwen")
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
                action=["Start camera","Freeze square","Should match","Next test","Close"][n]
                canvas=next(w for w in widgets(root) if isinstance(w,tk.Canvas))
                image=canvas.itemcget(1,"image")
                if action not in buttons or (n==1 and not image):
                    if attempts>90:
                        raise AssertionError(action)
                    root.after(25,step,n,attempts+1)
                    return
                if n==0:
                    eye.latest=(time.monotonic(),bytes((215,20,15))*384**2)
                if n==1:
                    frame=image
                    eye.latest=None
                if n in (2,3):
                    self.assertTrue(frame)
                    self.assertEqual(frame,image)
                if n==4:
                    self.assertFalse(image)
                buttons[action].invoke()
                if n<4:
                    root.after(100,step,n+1)
            except Exception as exc:
                errors.append(exc)
                root.destroy()
        root.after(70,step)
        with patch.object(tk,"Tk",return_value=root),patch.object(compare,"Eye",return_value=eye), \
                patch.object(compare,"Judge",return_value=model),patch.object(compare.Stats,"save"), \
                patch.object(compare,"original",return_value=model.evaluate.return_value):
            compare.main()
        if errors:
            raise errors[0]


if __name__=="__main__":
    unittest.main()
