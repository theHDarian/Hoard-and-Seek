"""Compare local judges on generated controls. No access to the camera."""
import json
import pathlib
import statistics
import sys
import unittest
from unittest.mock import patch
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"Host"))
from judges import Judge, FILES, Result, decode, png, original, SIZE
from compare import Stats
from hybrid import bounds, hybrid, tone
from on_device import sample


def square(foreground, background):
    row = bytes(background)*96 + bytes(foreground)*192 + bytes(background)*96
    edge = bytes(background)*(384*96)
    return edge + row*192 + edge


def cases():
    yellow, grey = (241,210,28),(132,132,132)
    yield "yellow disc", sample(yellow), "YELLOW", "strong"
    yield "red disc", sample((218,35,43)), "RED", "strong"
    yield "blue disc", sample((34,84,207)), "BLUE", "strong"
    yield "green disc", sample((22,156,55)), "GREEN", "strong"
    yield "wrong colour", sample(yellow), "BLUE", "absent"
    yield "yellow on grey", square(yellow,grey), "YELLOW", "strong"
    yield "grey on yellow", square(grey,yellow), "YELLOW", "absent"
    yield "covered lens", bytes(SIZE), "YELLOW", "retry"


class Contracts(unittest.TestCase):
    def test_box(self):
        self.assertIsNone(bounds('{"bbox_2d":[0,0,0,0]}'))
        for box in ([0,0,1001,1000],[850,0,0,500],[0,0,500],[True,0,800,900]):
            self.assertRaises(ValueError,bounds,json.dumps(dict(bbox_2d=box)))

    def test_region(self):
        model=Judge("Qwen")
        grey=(140,140,140)
        navy=(39,55,130)
        with patch.object(model,"infer",return_value=('{"bbox_2d":[250,250,750,750]}',.1)):
            def check(fg,bg,grade):
                return hybrid(model,b"",square(fg,bg),"BLUE",Result(grade,.3,"")).grade
            self.assertEqual(check(grey,navy,"absent"),"absent")
            self.assertEqual(check(navy,grey,"absent"),"strong")
            self.assertEqual(check(navy,grey,"retry"),"retry")
            self.assertEqual(check((20,180,55),grey,"strong"),"retry")
            self.assertEqual(check(grey,navy,"partial"),"partial")
        self.assertIsNone(tone(40,145,145))
        self.assertIsNone(tone(230,125,35))

    def test_size(self):
        data=dict(object="jar",dominant="clear",secondary="red",layout="large_panels")
        self.assertEqual(decode(json.dumps(data),"RED",0,size_based=True).grade,"partial")
        data.update(layout="plain",dominant="teal",secondary="none")
        self.assertEqual(decode(json.dumps(data),"GREEN",0,size_based=True).grade,"absent")

    def test_unsure(self):
        stats=Stats()
        stats.add("GREEN","unsure",{"Revised":Result("absent",.8,"device")})
        self.assertEqual(stats.summary()["scored"],0)
        stats.add("YELLOW","absent",{"Revised":Result("absent",.9,"tool")})
        self.assertEqual((stats.trials,stats.scored,stats.grades["Revised"]["correct"]),(2,1,1))

    def test_body_layout(self):
        for layout,grade in [("plain","absent"),("small_details","absent"),("large_panels","partial")]:
            raw=json.dumps(dict(object="toy",dominant="white",layout=layout,secondary="yellow"))
            self.assertEqual(decode(raw,"YELLOW",0,True).grade,grade)
        self.assertRaises(ValueError,decode,"{}","BLUE",0,True)

    def test_summary_omits_descriptions(self):
        stats=Stats()
        stats.add("YELLOW","match",{"M1":Result("absent",.08,"0% coverage"),
                  "Hybrid":Result("partial",.9,"sensitive noun")})
        stats.add("BLUE","absent",{"Hybrid":Result("absent",.7,"sensitive noun")})
        summary=stats.summary()
        self.assertNotIn("sensitive noun",json.dumps(summary))
        self.assertEqual(summary["trials"],2)
        self.assertEqual(summary["results"]["Hybrid"]["counts"]["correct"],2)
        self.assertEqual(summary["results"]["Hybrid"]["median_s"],.8)
        self.assertEqual(summary["results"]["M1"]["counts"]["correct"],0)
        self.assertEqual(summary["results"]["Revised"]["completed"],0)

    def test_existing_scorer(self):
        self.assertEqual(original(bytes(SIZE),"RED").grade,"retry")
        self.assertEqual(original(sample((245,207,36)),"YELLOW").grade,"strong")
        self.assertEqual(original(sample((245,207,36)),"BLUE").grade,"absent")

    def test_grade(self):
        raw=json.dumps(dict(object="toy", dominant="yellow", secondary="blue"))
        self.assertEqual(decode(raw,"YELLOW",0).grade,"strong")
        self.assertEqual(decode(raw,"BLUE",0).grade,"partial")
        self.assertEqual(decode(raw,"RED",0).grade,"absent")
        self.assertEqual(decode(raw.replace("yellow","unclear"),"BLUE",0).grade,"retry")

    def test_validation(self):
        for data in [{},dict(object="a",dominant="green",secondary="none",points=100),
                     dict(object="a",dominant="fake",secondary="none")]:
            self.assertRaises(ValueError,decode,json.dumps(data),"GREEN",0)
        self.assertRaises(ValueError,png,b"x")

    def test_blind(self):
        model=Judge("Gemma")
        raw=json.dumps(dict(object="toy",dominant="yellow",secondary="none"))
        response={"choices":[{"message":{"content":raw}}]}
        with patch.object(model,"proc") as proc, patch.object(model,"request",return_value=response) as req:
            proc.poll.return_value=None
            for target in ("BLUE","YELLOW"):
                model.evaluate(b"synthetic",target)
            self.assertEqual(req.call_args_list[0],req.call_args_list[1])


def run():
    models = [Judge(n) for n in FILES]
    times = {j.name:[] for j in models}
    success = {n:0 for n in ("M1",*FILES)}
    try:
        for judge in models:
            judge.start()
            print(judge.name, "load %.2fs"%judge.load_seconds,flush=True)
        for idx,(title,rgb,target,truth) in enumerate(cases()):
            picture=png(rgb)
            results={"M1":original(rgb,target)}
            for judge in (models if idx%2==0 else models[::-1]):
                result=judge.evaluate(picture,target)
                results[judge.name]=result
                times[judge.name].append(result.seconds)
            print(title,truth,flush=True)
            for name in success:
                r=results[name]
                success[name]+=r.grade==truth
                print("  ",name, r.grade, r.detail, "%.2fs"%r.seconds,flush=True)
        print("Exact grades",success)
        for name,values in times.items():
            print(name, "first %.2fs, subsequent median %.2fs"%(values[0],statistics.median(values[1:])))
    finally:
        for judge in models:
            judge.close()


if __name__=="__main__":
    if sys.argv[1:]==["--models"]:
        run()
    else:
        unittest.main()
