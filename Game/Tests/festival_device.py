"""Installed PICO vs Edge, with the local Qwen server and generated squares.

Run after building the room and installing the Festival APK. Supply Playwright
Core in NODE_PATH. No personal camera, invitation in console, or image files.
"""
import argparse
import json
from pathlib import Path
import subprocess
import time

from festival import host, duel


def play(game, peer, friend):
    client=game.client
    scores=[]
    prior=(0,0)
    phase=None

    def step(key=0,rgb=None):
        nonlocal phase
        if friend.poll() is not None and friend.returncode:
            raise RuntimeError("Browser seat stopped")
        reply=game.step(peer,key,(0,rgb) if rgb else None)
        if reply[0]!=phase:
            phase=reply[0]
            print("PICO",reply[4],duel.PHASES[phase],reply[2:4],reply[5:],flush=True)
        if phase==6:
            assert reply[5:]==prior, "Bank paid before ceremony ended"
        return reply

    def hold(seconds,rgb=None):
        until=time.monotonic()+seconds
        while time.monotonic()<until:
            step(0,rgb)
            time.sleep(.08)

    def expect(phase,shown=None,timeout=24):
        end=time.monotonic()+timeout
        while time.monotonic()<end:
            r=step()
            if r[0]==phase and (shown is None or shown==r[2:4]):return r
            time.sleep(.08)
        raise TimeoutError(duel.PHASES[phase])

    def send(line):
        friend.stdin.write(line+"\n")
        friend.stdin.flush()

    send(json.dumps({"port":38497 if client.practice else duel.PORT,"code":game.code,
                     "practice":client.practice}))
    expect(0)
    hold(1.5)
    for i,(prompt,choice,guest) in enumerate([
            ("Red",0,40),("Shield",2,40),("Blue",1,0),("Wand",0,40)],1):
        assert step(1)[1]==1
        expect(5,(0,0),40)
        expect(duel.HUNT,(0,0))
        assert client.state["prompt"]==prompt and client.state["turn"]==i
        item=game.selection[choice]
        if i==1:
            black=bytes(duel.SIZE)
            hold(.6,black)
            assert step(1,black)[0]==duel.HUNT
            hold(.6,game.gems[1])
            assert step(1,game.gems[1])[0]==duel.REVIEW
            hold(.65)
            assert step(2)[0]==duel.HUNT
        hold(2.5 if i==2 else .85,item)
        assert step(1,item)[0]==duel.REVIEW
        game.review_expected=item
        # A frame arriving while reviewing may never replace the chosen still.
        hold(2.5 if i==2 else .75,game.selection[(choice+1)%4])
        assert step(1)[1]==3
        assert expect(7,(0,0))[5:]==prior
        hold(.85)
        send("sealed "+str(i))
        expect(6,(1,0))
        expect(6,(1,1))
        award=expect(duel.AWARD,(1,1))
        players=client.state["players"]
        offers=[p["offering"] for p in players]
        assert tuple(o["match"] for o in offers)==(80,guest)
        assert all(o["line"] for o in offers)
        assert offers[0]["icon"].startswith("seal")
        assert not offers[1]["icon"].startswith("seal")
        assert award[5:]==tuple(p["bank"] for p in players)
        assert award[5:]==tuple(b+o["gold"] for b,o in zip(prior,offers))
        assert client.state["final"]==(i==4)
        prior=award[5:]
        scores.append(list(prior))
        hold(1.3 if i<4 else 3)
    assert step(1)[1]==1
    assert expect(5,(0,0))[5:]==(0,0)
    assert client.state["prompt"]=="Green"
    hold(1)
    friend.stdin.close()
    assert friend.wait(timeout=12)==0
    assert json.loads(friend.stdout.read())==scores
    print("PASS PICO, Qwen and Edge. Four matching payouts, reload and rematch.",scores,flush=True)


def run(practice=False):
    with host(True,practice):
        game=duel.Duel(festival=True)
        game.fixture=True
        end=time.monotonic()+300
        while game.client.vision=="loading" and time.monotonic()<end:
            time.sleep(.5)
            game.client.send()
        assert game.client.vision=="ready"
        print("Local judge ready. Connecting to the installed client.",flush=True)
        def connected(game,peer):
            with subprocess.Popen(["node",str(Path(__file__).with_name("festival_friend.cjs"))],
                                  stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as friend:
                try:
                    play(game,peer,friend)
                finally:
                    friend.stdin.close()
                    try:friend.wait(timeout=8)
                    except subprocess.TimeoutExpired:friend.terminate()
        game.run(connected)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--practice",action="store_true")
    run(parser.parse_args().practice)
