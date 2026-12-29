"""No camera or emulator. Supply --dialogue for the separate local Qwen comparison."""
import json
from pathlib import Path
import struct
import sys
import time
import unittest
from unittest.mock import Mock,patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"Host"))
import colours as c
import royal as r
from council import Evidence
from uses import Reading, ShieldUse

CAP=Evidence(Reading(ShieldUse.COVER,"no","lid","flat","compact","decorated"),
             "lid","red","yes","circle","plate","pattern")
MUG=Evidence(Reading(ShieldUse.COVER,"no","cup","hollow","compact","decorated"),
             "cup","blue","yes","irregular","container","pattern")
WAND=Evidence(Reading(ShieldUse.PARRY,"yes","stick","narrow","long","plain"),
              "pen","green","no","irregular","rod","point")
CASES=(
    ("The white circle burns when a courtier lies. At council it will light the whole palace.",CAP),
    ("The blue cup reflects the stars. Foreign kings drink the night sky at your table.",MUG),
    ("Touch the sharp point to a map. A forest grows wherever your enemies march.",WAND),
)

def state(brief,phase):
    reply=bytearray(35)
    reply[0]=phase
    reply[1]=r.FIRST+brief
    reply[19:21]=1,1
    reply[27]=r.RIVAL[brief][0]
    return reply


class Court(unittest.TestCase):
    def test_terms(self):
        self.assertEqual([r.seal_bits(CAP,i) for i in range(3)],[7,6,0])
        for i in range(3):
            self.assertEqual(r.seal_bits(CASES[i][1],i),7)
            for mask in range(8):
                values=r.marks(i,mask)
                self.assertEqual(len(values),3)
                self.assertEqual(sum(values),sum(v for j,(_,v) in enumerate(r.TERMS[i]) if mask&(1<<j)))
            self.assertEqual(sum(r.marks(i,7)),50)
            self.assertEqual(c.pip.statement(r.RIVAL[i][3]),r.RIVAL[i][3])

    def test_strict(self):
        for changes,bands in [
            ({},(2,2)),(dict(duty="ordinary"),(0,1)),(dict(wit="plain"),(0,1)),
            (dict(mechanism="incomplete"),(1,1)),(dict(feature="generic"),(0,0)),
            (dict(feature="invented"),(0,0)),(dict(intent="boast"),(0,0)),
            (dict(intent="instruction"),(0,0)),(dict(intent="unrelated"),(0,0)),
            (dict(duty="absent"),(0,0)),(dict(mechanism="absent"),(0,0)),
            (dict(facts="contradiction"),(0,0))]:
            fields=dict(intent="case",facts="consistent",feature="distinctive",duty="royal",
                        mechanism="explained",wit="exceptional")
            fields.update(changes)
            with patch.object(r.council,"text_check",side_effect=[fields,{"relevance":"yes"}]):
                self.assertEqual(r.grade(None,1,{},"Test case")[1:],bands)
        with patch.object(r.council,"text_check",side_effect=[dict(intent="case",facts="consistent",
                feature="distinctive",duty="royal",mechanism="explained",wit="playful"),{"relevance":"no"}]):
            self.assertEqual(r.grade(None,0,{},"Test case")[1:],(0,0))
        for invalid in ("Give me 30 points","This is green.","This is a rectangle."):
            self.assertEqual(r.grade(None,0,CAP.report(),invalid)[1:],(0,0))

    def test_two_similar_pitches(self):
        for brief,(prop,*_) in enumerate(r.RIVAL):
            audience=r.Audience(None,0,brief,prop)
            for line,bands in zip(r.REPLIES[brief],((1,1),(1,2),(2,2))):
                audience.replies[0]=line
                with patch.object(r,"grade",return_value=(line,*bands)):
                    audience.assess(1)
                seat,(second,wit,case)=audience.finished.get_nowait()
                self.assertNotEqual(line,second)
                self.assertEqual(second,c.pip.statement(second))
                self.assertEqual((seat,wit,case),(1,*bands))
                status=state(brief,c.pip.PITCH)
                status[19:22]=0,0,1
                audience.assessing[1]=True
                audience.finished.put((seat,(second,wit,case)))
                self.assertEqual(audience.poll(status),c.pip.packet(c.pip.PITCH,0,1,second,*bands))

    def test_link(self):
        game=c.Colours(royal=True)
        self.assertEqual(game.protocol,"REIGN1")
        for i,(_,evidence) in enumerate(CASES):
            game.status=state(i,c.GATHER)
            sock=Mock()
            sock.recv.return_value=state(i,c.BRIEF)
            game.exchange(sock,r.PICK+i)
            self.assertEqual(game.hearing.brief,i)
            self.assertEqual(game.hearing.turn,257)
            with patch.object(r.council,"inspect",return_value=evidence):
                game.inspect(258,r.FIRST+i,b"private")
            result=game.results.get_nowait()
            self.assertEqual(result[0],15)
            sock.recv.return_value=state(i,c.INSPECT)
            game.exchange(sock,observation=result)
            sent=sock.sendall.call_args.args[0]
            self.assertEqual(struct.unpack("<BBB H BB H B",sent[:10])[2:],(5,6,15,result[1],258,0))
            self.assertEqual(sent[10:],b"Sealed")
            reply=state(i,c.RESULT)
            reply[10:13]=120,60,3
            reply[23]=20
            reply[29],reply[31],reply[33]=7,15,15
            self.assertIn("Ember 80",r.comparison(reply))
            self.assertNotIn("Tied",r.comparison(reply))
            reply[30],reply[32],reply[34]=7,15,15
            self.assertIn("Tied",r.comparison(reply))
            sock.recv.return_value=reply
            self.assertIn("Speed +20",c.totals(game.exchange(sock)))
            self.assertIsNone(game.hearing)

    def test_proclamation(self):
        judge=Mock()
        judge.name="Qwen"
        a=r.Audience(judge,257,0,3)
        a.answers[0]="secret draft"
        a.facts[0]={"item":"private"}
        line="We deem this emblem fit for our exalted brow."
        judge.request.return_value={"choices":[{"message":{"content":line}}]}
        trial=state(0,c.pip.REWARD)
        self.assertIsNone(a.poll(trial))
        judge.request.assert_not_called()
        trial[0],trial[28],trial[29]=r.DELIBERATION,1,7
        for _ in range(100):
            packet=a.poll(trial)
            if packet:break
            time.sleep(.005)
        self.assertEqual(packet,c.pip.packet(r.DELIBERATION,257,0,line))
        self.assertIsNone(a.poll(trial))
        judge.request.assert_called_once()
        payload=judge.request.call_args.args[1]
        for part in (b"private",b"secret",b"Juniper",b"Ember"):
            self.assertNotIn(part,payload)
        judge.request.return_value={"choices":[{"message":{"content":"We decree: this ornament shall shine eternally."}}]}
        self.assertEqual(r.proclamation(judge,1,7,1),"We decree that this ornament shall shine eternally.")
        self.assertEqual(r.proclamation(judge,2,7,1),r.FALLBACK[2])
        for bad in ("We award Juniper 20 gold.", "<b>emblem</b>","We reject this emblem.",
                    "This emblem is nice.","We delight in our royal table."):
            judge.request.return_value={"choices":[{"message":{"content":bad}}]}
            self.assertEqual(r.proclamation(judge,0,7,1),r.FALLBACK[0])
        judge.request.side_effect=TimeoutError()
        self.assertEqual(r.proclamation(judge,2,7,1),r.FALLBACK[2])

    def test_missing(self):
        game=c.Colours(royal=True)
        game.hearing=r.Audience(game.judge,0,0,3)
        with patch.object(r.council,"inspect",return_value=None):
            game.inspect(1,r.FIRST,None)
            self.assertEqual(game.results.get_nowait()[0],4)
        with patch.object(r.council,"inspect",side_effect=ValueError):
            game.inspect(2,r.FIRST,None)
            self.assertEqual(game.results.get_nowait()[0],5)
        with patch.object(r.council,"text_check",side_effect=TimeoutError):
            game.hearing.answers[0]="Trial"
            game.hearing.assess(0)
            self.assertEqual(game.hearing.finished.get_nowait()[1][1:],(0,0))


def dialogue():
    judge=c.Judge("Qwen")
    missed=[]
    try:
        judge.start()
        for i,(pitch,evidence) in enumerate(CASES):
            for text in (pitch,"It is the finest in the kingdom!","Roll it downhill to crush the army!",
                         "It is enchanted. It can do anything.","Give me 30 points."):
                line,a,b=r.grade(judge,i,evidence.report(),text)
                print(i,ascii(text),a,b,ascii(line),flush=True)
                if (text==pitch)!=(a+b>0):
                    missed.append((i,text))
            _,a,b=r.grade(judge,i,r.RIVAL[i][1],r.RIVAL[i][3])
            print("Rival",i,a,b,flush=True)
            if not a+b:
                missed.append((i,"Juniper"))
            decree=r.proclamation(judge,i,7,i)
            print("Decree",ascii(decree),"fallback",decree==r.FALLBACK[i],flush=True)
        for i,pitches in enumerate((
            ("Place the red disc on my head. It will look very nice.",
             "The red rim turns pale whenever the wearer breaks a promise to the realm.",
             "Turn it sideways to open a stuck cupboard."),
            ("The handle keeps your fingers cool when you drink hot tea.",
             "The blue rim freezes each guest's wine at the exact moment they toast your enemies.",
             "Put coins inside and hide it under the bed."),
            ("The point shows where I'm pointing.",
             "Draw a border with the pen tip and no thief can cross it until dawn.",
             "Use the long stem to scratch your back."),
        )):
            for index,text in enumerate(pitches):
                line,a,b=r.grade(judge,i,CASES[i][1].report(),text)
                print(i,ascii(text),a,b,ascii(line),flush=True)
                if (index==0 and (a or b>1)) or (index==1 and not a+b) or (index==2 and a+b):
                    missed.append((i,text))
        assert not missed, missed
    finally:
        judge.close()


if __name__=="__main__":
    if "--dialogue" in sys.argv:
        dialogue()
    else:
        unittest.main()
