"""Deterministic Android session. No camera or personal data. Run against installed APK."""
import pathlib
import sys
import time
import statistics
import argparse

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]/"Host"))
from play import Play, READY, HUNT, REVIEW, INSPECT, AWARD, PHASES, SIZE


def sample(colour):
    # A synthetic two-tone disc and a small glint on a neutral background.
    data = bytearray()
    for y in range(384):
        for x in range(384):
            r = (x-191)**2+(y-184)**2
            if (x-145)**2+(y-113)**2 < 27**2:
                rgb = (255,238,221)
            elif r < 146**2:
                rgb = colour if x+y < 491 else tuple(v*2//3 for v in colour)
            else:
                rgb = (237,224,204)
            data.extend(rgb)
    return bytes(data)


def run(game, sock):
    red = (10, sample((218,35,43)))
    blue = (10, sample((34,84,207)))
    black = (10, bytes(SIZE))
    old = (1100, red[1])
    timings = []
    def step(key=0, pic=None):
        t = time.monotonic()
        reply = game.exchange(sock, key, pic)
        if pic and pic[0] == 10 and reply[0] == HUNT:
            timings.append(1000*(time.monotonic()-t))
        return reply
    def until(phase, pic=None, limit=5, notice=False):
        end = time.monotonic() + limit
        while time.monotonic() < end:
            s = step(0,pic)
            if s[0] == phase and (not notice or s[6]):
                print(f"{PHASES[s[0]]} round={s[1]} gold={s[2]+256*s[3]} points={s[4]} coverage={s[5]} notice={s[6]}", flush=True)
                return s
            time.sleep(.05)
        raise RuntimeError(f"Expected {PHASES[phase]}. Last reply {list(s)}")
    def pause(seconds, pic=None):
        end=time.monotonic()+seconds
        while time.monotonic()<end:
            step(0,pic)
            time.sleep(.08)
    until(READY)
    pause(2)
    step(1)
    until(HUNT,old)
    pause(.5,old)
    step(1,old)
    until(HUNT,old,notice=True)
    pause(.5,black)
    step(1,black)
    pause(1.5,black)
    assert step(0,black)[6] and game.status[0]==HUNT
    pause(.6,blue)
    step(1,blue)
    until(REVIEW,blue)
    pause(.6)
    step(2)
    until(HUNT,red)
    pause(.8,red)
    step(1,red)
    until(REVIEW,red)
    pause(.7)
    step(1)
    until(INSPECT)
    award=until(AWARD)
    assert 80 <= award[4] <= 100 and award[2]==award[4] and award[5]>=42
    pause(.45)
    step(1)
    until(HUNT,red)
    pause(.65,red)
    step(1,red)
    until(REVIEW,red)
    pause(.6)
    step(1)
    miss=until(AWARD)
    assert miss[2]==award[2] and miss[4]==0 and miss[5]<12
    pause(.6)
    step(1)
    until(HUNT,blue)
    pause(.6,blue)
    step(2)
    passed=until(AWARD)
    assert passed[2]==award[2] and passed[4]==0
    print("PASS   Stale frame, dark frame, retake, strong match, mismatch, pass and replay.", flush=True)
    print(f"{len(timings)} synthetic crops, median game round trip {statistics.median(timings):.0f} ms, "
          f"slowest {max(timings):.0f} ms. Excludes camera and display.",flush=True)
    if args.show:
        pause(.6)
        step(1)
        yellow=(10,sample((235,204,18)))
        until(HUNT,yellow)
        print("Synthetic preview ready",flush=True)
        pause(22,yellow)
        step(1,yellow)
        until(REVIEW,yellow)
        pause(3)
        step(1)
        until(AWARD)
        pause(14)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--show",action="store_true")
    args=parser.parse_args()
    Play(fixture=True).run(run)
