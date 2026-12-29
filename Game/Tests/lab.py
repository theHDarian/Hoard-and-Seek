"""Synthetic-only checks for the six-guest lab. Run with the Shield Lab Python."""
import json
import pathlib
import sys
import time
import threading
import tempfile
import tkinter as tk
import unittest
from unittest.mock import Mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "Host"))
from collector import ShieldUse
from judges import Judge, png
from judging_lab import Lab, worker
from lab_link import Cabinet, packet
from lab_samples import NAMES, sample
import uses as u
import phone_objects


def report(**changes):
    data = dict(view="whole",kind="lid",surface="flat",length="compact",ornament="decorated")
    return json.dumps({**data, **changes}), .5


def shape(body="filled"):
    return json.dumps(dict(shape="broad", body=body, tip="no")), .5


class Contracts(unittest.TestCase):
    def test_reference_reports_changes_without_prescribing_scores(self):
        for label, marks in phone_objects.BASELINE.items():
            self.assertEqual(phone_objects.changes(label,u.TITLES,marks),[])
        improved = (80,40,40,80,40,40)
        self.assertEqual(phone_objects.changes("red-cap",u.TITLES,improved),
                         ["Knight's shield 40 -> 80"])

    def test_phone_inputs(self):
        path = phone_objects.archive()
        if path is None:
            self.skipTest("Optional phone archive absent")
        labels = []
        for label, pixels in phone_objects.squares(path):
            labels.append(label)
            self.assertEqual(len(pixels),384*384*3)
        self.assertEqual(tuple(labels),phone_objects.CASES)

    def test_unapproved_archive_is_rejected_before_decode(self):
        with tempfile.TemporaryDirectory() as folder:
            path = pathlib.Path(folder) / "example_irl_objects.zip"
            path.write_bytes(b"unrelated file")
            with self.assertRaisesRegex(ValueError,"Unapproved"):
                next(phone_objects.squares(path))

    def test_same_reviewed_square(self):
        judge = Mock()
        crop = sample("Printed cap")
        judge.infer.side_effect = [shape("open"),shape(),report()]
        features, results = u.compare(judge,crop)
        self.assertEqual(features.cover, ShieldUse.COVER)
        self.assertEqual([r.points for r in results], [80,40,40,80,40,40])
        for call in judge.infer.call_args_list:
            self.assertEqual(call.args[0],png(crop))
            self.assertNotIn("knight", call.args[1].lower())

    def test_printed_mark_is_not_a_wand_handle(self):
        judge = Mock()
        judge.infer.side_effect = [(shape()[0].replace('"no"', '"yes"'),.1),report(kind="other")]
        features, results = u.compare(judge,sample("Printed cap"))
        self.assertEqual(features.shaft, "unknown")
        self.assertEqual(results[1].points,40)

    def test_six_uses(self):
        cover, loop, thin = ShieldUse.COVER, ShieldUse.CATCH, ShieldUse.PARRY
        for reading, expected in (
            ((thin,"yes","stick","narrow","long","plain"),[40,80,40,0,80,0]),
            ((loop,"no","ring","narrow","compact","plain"),[40,40,40,80,40,40]),
            ((cover,"no","cup","hollow","compact","plain"),[80,0,80,80,40,80]),
            ((cover,"no","cloth","folded","compact","plain"),[80,0,40,40,40,80]),
            ((cover,"no","board","flat","long","plain"),[80,40,40,40,80,40]),
        ):
            rules = [rule(u.Reading(*reading)) for rule in u.RULES]
            self.assertEqual([r.points for r in rules],expected)
            for i, result in enumerate(rules):
                data = packet(i, "result", result.points, result.line)
                self.assertEqual(data[:4],bytes([i,4,expected[i],len(result.line)]))
                self.assertEqual(data[4:].decode(),result.line)

    def test_invalid_input(self):
        judge = Mock()
        self.assertRaises(ValueError,u.compare,judge,b"bad")
        self.assertTrue(all(r == u.RETRY for r in u.compare(judge,bytes(384*384*3))[1]))
        judge.infer.assert_not_called()
        for bad in [report(points=80),report(kind="magic"),('[]',.1),
                    ('{"view":"whole",'+report()[0][1:],.3)]:
            judge.infer.side_effect = [shape(),bad]
            self.assertRaises(ValueError,u.compare,judge,sample("Pencil"))
        for view in ("empty","clipped"):
            judge.infer.side_effect = [shape(),report(view=view)]
            self.assertEqual(u.compare(judge,sample("Ruler")), (None,(u.RETRY,)*6))
        for index,points,line in [(6,0,"bad"),(-1,40,"bad"),(2,90,"bad"),(3,40,"<b>"),(1,40,"a"*91)]:
            self.assertRaises(ValueError, packet, index, "result", points, line)

    def test_panel(self):
        root = tk.Tk()
        root.withdraw()
        eye = Mock(latest=None,error="")
        link = Mock(connection="Test companion")
        lab = Lab(root,eye,link)
        try:
            lab.replies.put(("ready",None))
            lab.tick()
            eye.start.assert_not_called()
            lab.load.invoke()
            self.assertEqual(lab.mode,"review")
            lab.clear.invoke()
            self.assertTrue(lab.jobs.empty())
            lab.main.invoke()
            eye.start.assert_called_once()
            first = sample("Pencil")
            eye.latest = time.monotonic()-1,first
            lab.tick()
            lab.main.invoke()
            self.assertEqual(lab.mode,"live")
            eye.latest = time.monotonic(),first
            lab.tick()
            eye.stop.reset_mock()
            lab.main.invoke()
            eye.stop.assert_called_once()
            lab.back.invoke()
            self.assertTrue(lab.jobs.empty())
            second = sample("Printed cap")
            eye.latest = time.monotonic(),second
            lab.tick()
            lab.main.invoke()
            self.assertEqual(lab.mode,"review")
            eye.latest = time.monotonic(),first
            lab.tick()
            lab.main.invoke()
            lab.main.invoke()
            self.assertEqual(lab.jobs.get_nowait(),second)
            self.assertTrue(lab.jobs.empty())
            self.assertIsNone(lab.frame)
            judge = Mock()
            judge.infer.side_effect = [shape(),report()]
            obs,results = u.compare(judge,second)
            lab.replies.put(("result",(obs,results,2.0)))
            lab.tick()
            root.update_idletasks()
            self.assertLessEqual(root.winfo_reqheight(),root.winfo_screenheight()-45)
            self.assertLessEqual(root.winfo_reqwidth(),root.winfo_screenwidth()-30)
            for n, (_,_,mark,line) in enumerate(lab.rows):
                self.assertIn(str(results[n].points), mark.cget("text"))
                self.assertLess(line.winfo_reqwidth(), lab.width-18)
                lab.pin(n)
                self.assertEqual(link.card,packet(n,"result",results[n].points,results[n].line))
            lab.next_card = 0
            lab.tick()
            self.assertEqual(lab.index,5)
            lab.tour()
            lab.next_card = 0
            lab.tick()
            self.assertEqual(lab.index,0)
            lab.expires = 0
            lab.tick()
            self.assertIsNone(lab.preview.image)
            self.assertIsNone(lab.rulings)
            self.assertEqual(lab.mode, "ready")
            lab.main.invoke()
            eye.error = "No camera"
            lab.tick()
            self.assertEqual(lab.mode, "error")
            self.assertIsNone(lab.preview.image)
            eye.error = ""
            lab.load.invoke()
            lab.expires = 0
            lab.tick()
            self.assertTrue(lab.jobs.empty())
            self.assertEqual(lab.mode,"ready")
        finally:
            lab.close()


def trial():
    judge = Judge("Qwen")
    try:
        judge.start()
        for name in NAMES:
            start = time.monotonic()
            features, results = u.compare(judge,sample(name))
            print(name, features, [r.points for r in results],round(time.monotonic()-start,2),flush=True)
        phone_objects.run(judge)
    finally:
        judge.close()


def combined_trial():
    # Use the real workers and buttons but replace the camera so this test can never open it.
    root = tk.Tk()
    root.withdraw()
    eye = Mock(latest=None,error="")
    link = Cabinet()
    lab = Lab(root,eye,link)
    threads = [threading.Thread(target=link.start),
               threading.Thread(target=worker,args=(lab.jobs,lab.replies,lab.stop))]
    for thread in threads:
        thread.start()

    def wait_for(condition, timeout=150):
        end = time.monotonic()+timeout
        while not condition():
            root.update()
            if lab.mode in ("offline","error") or "offline" in link.connection or time.monotonic()>end:
                raise RuntimeError(f"Lab not ready ({lab.mode}, {link.connection})")
            time.sleep(.05)

    try:
        wait_for(lambda: lab.mode == "ready" and link.displayed == link.card)
        lab.pin(3)
        lab.picker.current(NAMES.index("Gold ring"))
        lab.load.invoke()
        assert lab.mode == "review" and lab.jobs.empty()
        lab.main.invoke()
        wait_for(lambda: lab.mode == "result" and link.displayed == link.card,45)
        assert lab.rulings[3].points == 80
        print("Real judge and PICO", [r.points for r in lab.rulings],flush=True)
        for i in range(6):
            lab.pin(i)
            wait_for(lambda: link.displayed == link.card,5)
            assert link.displayed[4:].decode() == lab.rulings[i].line
        lab.clear.invoke()
        wait_for(lambda: link.displayed == link.card,5)
        eye.start.assert_not_called()
        assert lab.preview.image is None and lab.rulings is None
        print("PASS: generated ring, six matching card receipts and clear.",flush=True)
    finally:
        lab.close()
        for thread in threads:
            thread.join()


if __name__=="__main__":
    if "--combined" in sys.argv:
        combined_trial()
    elif "--vision" in sys.argv:
        trial()
    else:
        unittest.main()
