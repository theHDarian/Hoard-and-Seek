"""Installed Appraisal with Qwen and SlimSAM. Use the lab runtime. No Eye access."""
import argparse
import pathlib
import queue
import sys
import threading
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "Host"))
import colours as c
from duel import gem
from play import adb, pico, get_avd, AVD
from colour_cutouts import cap


class TestVisit(c.Colours):
    def __init__(self, folder=None):
        super().__init__()
        self.folder = folder
        self.run_id = time.time_ns()
        self.pictures = []
        self.expected = None
        self.verified = False

    def inspect(self, request, index, crop):
        self.verified = crop == self.expected
        super().inspect(request, index, crop)

    def view(self, name):
        if not self.folder:
            return

        def snapshot():
            if get_avd() != AVD or self.package + "/" not in adb("shell", "dumpsys", "input").partition(
                    "FocusedWindows:")[2].partition("FocusRequests:")[0]:
                return
            # The PICO CLI declines to overwrite earlier captures.
            path = self.folder / f"podium-{self.run_id}-{name}.png"
            result = pico("capture", "screenshot", "--device", "emulator-5554", "--out", str(path))
            if result["tool_status"] != "SUCCESS":
                print("No screenshot for", name, flush=True)

        worker = threading.Thread(target=snapshot)
        self.pictures.append(worker)
        worker.start()

    def play(self, sock):
        def step(cmd=0, rgb=None):
            try:
                answer = self.results.get_nowait()
            except queue.Empty:
                answer = (0, 0, 0)
            prev = self.status
            s = self.exchange(sock, cmd, None if rgb is None else (0, rgb), answer)
            if not prev or prev[0] != s[0]:
                print(c.COLOURS[s[1]], c.PHASES[s[0]], list(s[6:13]), "cutout", s[14], flush=True)
            if s[0] != c.RESULT:
                assert s[10:13] == bytes(3), "early result"
            return s

        def hold(seconds, rgb=None):
            end = time.monotonic() + seconds
            while time.monotonic() < end:
                step(0, rgb)
                time.sleep(.07)

        def until(phase, timeout=18):
            end = time.monotonic() + timeout
            while time.monotonic() < end:
                s = step()
                if s[0] == phase:
                    return s
                time.sleep(.065)
            raise TimeoutError(c.PHASES[phase])

        assert step()[0] == c.GATHER
        hold(1.4)
        self.view("gather")
        hold(4 if self.folder else .6)
        for i in range(2):
            self.show_find = i == 0
            assert step(1)[0] == c.BRIEF
            hold(.26)
            assert not step()[14], "a prior portrait survived replay"
            hold(2.2 if i == 0 else .85)
            self.view("brief" + str(i))
            until(c.HUNT)
            hold(.68)
            assert step(1)[0] == c.FRAME
            if i == 0:
                hold(.3)
                bad = step(1, bytes(c.SIZE))
                assert bad[0] == c.FRAME and bad[13]
                hold(.35, gem(1))
                assert step(1, gem(1))[0] == c.REVIEW
                hold(.35)
                assert step(2)[0] == c.FRAME
            self.verified = False
            self.expected = cap() if not i else gem(i)
            hold(.8, self.expected)
            if i == 0:
                self.view("live")
                hold(3.2, self.expected)
            assert step(1, self.expected)[0] == c.REVIEW
            self.view("review" + str(i))
            hold(3 if self.folder else .6)
            assert step(1)[0] == c.INSPECT
            self.view("loupe" + str(i))
            until(c.WAIT)
            assert self.verified, "judge did not receive the reviewed square"
            until(c.REUNION)
            if i == 0:
                self.view("carry")
            else:
                hold(1.7)
                self.view("detail")
            assert until(c.PODIUM)[14] == int(self.show_find), "incorrect local cutout state"
            hold(.35 if i == 0 else 4.35)
            self.view("award" + str(i))
            result = until(c.RESULT)
            assert result[12] == 3 and 80 <= result[10] <= 100, "expected strong match"
            assert result[11] == (94, 93)[i]
            if i == 0:
                total = result[10]
                assert result[6:10] == bytes((total, 0, 94, 0))
            else:
                assert result[6:10] == bytes((total + result[10], 0, 187, 0))
            self.view("totals" + str(i))
            hold(3.3 if self.folder else .5)
            assert step()[6:13] == result[6:13], "repeated payout"
        for job in self.pictures:
            job.join()
        print("PASS: exact crops, cap cutout, opt-out, clearing, timed reveal and cumulative totals.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--views", type=pathlib.Path)
    args = parser.parse_args()
    game = TestVisit(args.views)
    try:
        game.load_cutouts()
        assert game.cutter is not None, "Run with the Shield Lab environment"
        game.judge.start()
        game.run(TestVisit.play)
    finally:
        game.judge.close()
