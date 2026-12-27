"""Run the actual two-seat service with generated inputs, never a webcam.
Build Game/Room first. Add --vision for local Qwen and --practice to test index-only transport.
"""
import argparse
from contextlib import contextmanager
from pathlib import Path
import subprocess
import sys
import time
from room import call

ROOM=Path(__file__).resolve().parents[1]/"Room"
sys.path.insert(0,str(ROOM.parent/"Host"))
import duel


@contextmanager
def host(vision,practice=False):
    args=["dotnet","bin/Debug/net10.0/Council.dll","--test"]
    if vision:args.append("--vision")
    if practice:args.append("--practice")
    with subprocess.Popen(args,cwd=ROOM,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as p:
        try:
            url=p.stdout.readline().strip()
            if not url.startswith("http://127.0.0.1:"):raise RuntimeError("Room failed to start")
            duel.PORT=int(url.split(":")[-1])
            if practice:assert p.stdout.readline().strip()=="http://127.0.0.1:38497"
            yield
        finally:
            if p.poll() is None:
                p.stdin.write("stop\n")
                p.stdin.flush()
                p.wait(timeout=20)


def wait_for(client,phase,timeout=20):
    limit=time.monotonic()+timeout
    while time.monotonic()<limit:
        s=client.send()
        if s["phase"]==phase:return s
        time.sleep(.1)
    raise AssertionError(phase)


def test(vision,practice):
    with host(vision,practice):
        game=duel.Duel(festival=True)
        a=game.client
        b=duel.Client(game.code)
        assert a.state["length"]==4
        if vision:
            end=time.monotonic()+300
            while a.vision=="loading" and time.monotonic()<end:
                time.sleep(.5)
                a.send()
            assert a.vision=="ready",a.vision
        call("create",port=duel.PORT,format="unknown",status=400)
        if practice:call("photo",a.auth,frame=bytes(duel.SIZE),port=duel.PORT,status=403)
        old=[0,0]
        for i,(prompt,j,k,expected) in enumerate([
                ("Red",0,1,(80,40)),("Shield",2,1,(80,40)),
                ("Blue",1,3,(80,0)),("Wand",0,2,(80,40))],1):
            a.send("ready",round=i-1)
            brief=b.send("ready",round=i-1)
            assert brief["prompt"]==prompt and brief["turn"]==i and brief["length"]==4
            assert wait_for(a,"hunt")["title"]==brief["title"] and b.send()["criteria"]==brief["criteria"]
            if i==2 and vision and not practice:
                a.send("photo",bytes(duel.SIZE),round=i)
                assert a.state["notice"] and not b.send()["notice"]
            if vision and not practice:a.send("photo",game.selection[j],round=i)
            else:a.send("swatch" if vision else "sample",item=j,round=i)
            hidden=b.send()["players"][0]
            assert hidden["locked"] and not hidden["pending"] and not hidden["offering"]
            assert hidden["bank"]==old[0]
            b.send("sample",item=k,round=i)
            first=wait_for(a,"reveal")["players"]
            assert first[0]["shown"] and first[0]["offering"]["line"] and not first[1]["offering"]
            assert [p["bank"] for p in first]==old
            result=wait_for(a,"award")
            assert result["players"]==b.send()["players"]
            offers=[p["offering"] for p in result["players"]]
            assert tuple(o["match"] for o in offers)==expected,offers
            assert result["final"]==(i==4)
            old=[v+o["gold"] for v,o in zip(old,offers)]
            assert [p["bank"] for p in result["players"]]==old
            print(prompt,[o["status"] for o in offers],old,flush=True)
        a.send("ready",round=4)
        assert [p["bank"] for p in b.send()["players"]]==old
        assert b.send("ready",round=4)["prompt"]=="Green"
        assert [p["bank"] for p in a.send()["players"]]==[0,0]
        print("PASS mixed match and rematch",flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--vision",action="store_true")
    parser.add_argument("--practice",action="store_true")
    options=parser.parse_args()
    test(options.vision,options.practice)
