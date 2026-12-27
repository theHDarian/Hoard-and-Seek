"""Two-seat integration with the installed PICO client. Uses only generated images."""
import argparse
import pathlib
import sys
import time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"Host"))
from duel import Client,Duel,HUNT,REVIEW,AWARD,PHASES
from play import SIZE


def run(game,peer):
    friend=None if args.browser else Client(game.code)
    if args.browser:
        port=38497 if game.client.practice else 38496
        print(f"Browser invitation http://127.0.0.1:{port}/#"+game.code,flush=True)
    me=game.client
    assert me.vision=="ready"
    last=None
    def step(key=0,rgb=None):
        nonlocal last
        reply=game.step(peer,key,(0,rgb) if rgb else None)
        if reply[0]!=last:
            print("Unity",PHASES[reply[0]],"round",reply[4],"visible",reply[2:4],"banks",reply[5:],flush=True)
            last=reply[0]
        return reply
    def until(phase,limit=18):
        end=time.monotonic()+limit
        while time.monotonic()<end:
            if step()[0]==phase:return
            time.sleep(.08)
        raise TimeoutError(PHASES[phase])
    def hold(t,rgb=None):
        end=time.monotonic()+t
        while time.monotonic()<end:
            step(0,rgb)
            time.sleep(.08)
    until(0)
    hold(1.5)
    assert step(1)[1]==1
    if friend:friend.send("ready",round=0)
    until(HUNT,240 if args.browser else 15)
    assert me.state["prompt"]=="Red"
    if friend:assert friend.send()["prompt"]=="Red"
    black=bytes(SIZE)
    hold(.6,black)
    assert step(1,black)[0]==HUNT
    hold(.55,game.gems[1])
    assert step(1,game.gems[1])[0]==REVIEW
    hold(.55)
    assert step(2)[0]==HUNT
    red=game.gems[0]
    hold(.65,red)
    assert step(1,red)[0]==REVIEW
    game.review_expected=red
    hold(.65)
    assert step(1)[1]==3
    print("Confirmed square identical. Waiting for the second seat.",flush=True)
    if friend:
        until(7)
        hidden=friend.send()["players"][0]
        assert hidden["locked"] and not hidden["offering"] and hidden["bank"]==0
        friend.send("sample",round=1,item=1)
    until(6,45)
    assert game.reply[2:4]==(1,0)
    until(AWARD)
    both=me.state["players"]
    assert game.reply[2:4]==(1,1)
    assert game.reply[5:]==tuple(p["bank"] for p in both)
    assert both[0]["offering"]["match"]==80
    if friend:
        assert both==friend.send()["players"]
        assert both[1]["offering"]["match"]==40
        banks=game.reply[5:]
        hold(.65)
        step(1)
        friend.send("ready",round=1)
        until(HUNT)
        assert me.state["prompt"]==friend.send()["prompt"]=="Blue"
        hold(.6)
        step(2)
        friend.send("pass",round=2)
        until(AWARD)
        assert game.reply[5:]==banks
    print("PASS Unity and room ledger",game.reply[5:],flush=True)
    hold(2)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--browser",action="store_true")
    args=parser.parse_args()
    game=Duel()
    game.fixture=True
    game.run(run)
