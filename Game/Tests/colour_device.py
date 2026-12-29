"""Installed Appraisal and Tiny Knight with Qwen and SlimSAM. Use the lab runtime. No Eye access."""
import argparse
import pathlib
import queue
import sys
import threading
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "Host"))
import colours as c
from duel import COLORS, gem
from play import adb, pico, get_avd, AVD
from colour_cutouts import cap


def shield_trials(game):
    """Compare the same generated shapes as the earlier, stricter Collector study."""
    from interpretation import items
    examples = [("cap", cap(), "COVER")]
    for name, pixels, (shield, _) in items():
        expected = {"strong": "COVER", "partial": "CATCH", "absent": "PARRY", "retry": "UNKNOWN"}
        examples.append((name, pixels, expected[shield]))
    hits = 0
    for index, (name, pixels, expected) in enumerate(examples):
        game.inspect(index, c.SHIELD, pixels)
        flag, use, request, other = game.results.get_nowait()
        assert (flag, request, other) == (1, index, 0)
        hits += use.name == expected
        print(name, use.name, "expected", expected, flush=True)
    print(f"{hits}/{len(examples)} shield uses as expected", flush=True)


def pair_trials(game):
    """Compare both observers on simple solids. Don't print model content or pixels."""
    from PIL import Image, ImageDraw
    hits = 0
    for i, (hue, shape) in enumerate(c.PAIRS):
        tile = Image.new("RGB", (384, 384), "#898f96")
        draw = ImageDraw.Draw(tile)
        if shape == "ROUND":
            draw.ellipse((57, 57, 327, 327), fill=COLORS[c.COLOURS.index(hue)])
        else:
            draw.rectangle((52, 92, 332, 292), fill=COLORS[c.COLOURS.index(hue)])
        start = time.monotonic()
        game.inspect(i, len(c.SINGLES) + i, tile.tobytes())
        primary, _, request, secondary = game.results.get_nowait()
        assert request == i
        hits += (primary, secondary) == (3, 3)
        print(hue, shape, "grades", primary, secondary, round(time.monotonic()-start, 2), "s", flush=True)
    print(f"{hits}/{len(c.PAIRS)} generated pairs earned both strong grades", flush=True)


class TestVisit(c.Colours):
    def __init__(self, folder=None, shapes=False, pairs=False, knight=False):
        super().__init__(knight)
        self.shapes = shapes
        self.pairs = pairs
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
                answer = c.NO_OBSERVATION
            prev = self.status
            s = self.exchange(sock, cmd, None if rgb is None else (0, rgb), answer)
            if not prev or prev[0] != s[0]:
                print("Shield" if self.knight else c.PROMPTS[s[1]], self.phases[s[0]], list(s[6:13]), "cutout", s[14],
                      "attributes", list(s[15:]) if s[0] == c.RESULT else "sealed", flush=True)
            if s[0] != c.RESULT:
                assert s[10:13] == bytes(3) and s[15:] == bytes(4), "early result"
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
            raise TimeoutError(self.phases[phase])

        assert step()[0] == c.GATHER
        hold(1.4)
        self.view("gather")
        hold(4 if self.folder else .6)
        friend = (74, 51, 53, 73) if self.pairs else (54, 91) if self.shapes else (94, 93)
        first = len(c.SINGLES) if self.pairs else len(c.COLOURS) if self.shapes else 0
        # A red disc, the same blue square on two successive hunts, then a red disc.
        marks = ((40, 40, 40, 20), (0, 40, 0, 40), (40, 0, 40, 0), (0, 0, 40, 20))
        if self.knight:
            finds = dict(c.collector.samples())
            shields = (cap(), finds["ring"], finds["upright rod"])
            friend = (91, 94, 93)
        total = 0
        print("Synthetic run", self.run_id, flush=True)
        for i in range(len(friend)):
            self.show_find = i == 0
            start = step(c.SELECT_FIRST + first if first and i == 0 and not self.knight else 1)
            assert start[:2] == bytes((c.BRIEF, c.SHIELD if self.knight else first + i))
            hold(.26)
            assert not step()[14], "a prior portrait survived replay"
            hold(4.4 if self.knight else 2.2 if first or i == 0 else .85)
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
                if self.shapes or self.pairs or self.knight:
                    # A blank, midtone square passes exposure but has no outline.
                    # Check a genuine retry through the running Unity link.
                    self.expected = bytes((117, 141, 158)) * (384**2)
                    self.show_find = False
                    hold(.45, self.expected)
                    assert step(1, self.expected)[0] == c.REVIEW
                    assert step(1)[0] == c.INSPECT
                    retried = until(c.FRAME)
                    assert self.verified and retried[13] and retried[2] < 30
                    self.show_find = True
            self.verified = False
            self.expected = shields[i] if self.knight else cap() if i in (0, 3) else gem(1)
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
            elif i == 1:
                hold(1.7)
                self.view("detail")
            assert until(c.PODIUM)[14] == int(self.show_find), "incorrect local cutout state"
            # Wait for the cheering pose after each seat's verdict.
            if self.knight:
                hold(1.06)
                self.view("duck" + str(i))
                hold(2.7)
            else:
                hold(1.9 if self.pairs or i == 0 else 6.1)
            self.view("award" + str(i))
            if (self.pairs or self.knight) and self.folder:
                hold(6.5 if self.knight else 5.4)
                self.view("friend" + str(i))
            result = until(c.RESULT)
            if self.knight:
                match = 80 if i == 0 else 40
                assert result[12] == (3 if i == 0 else 2) and result[15:] == bytes(4)
                assert match <= result[10] <= match + 20
            elif self.pairs:
                assert result[15:] == bytes(marks[i]), "wrong colour or shape contribution"
                match = sum(marks[i][:2])
                assert result[12] == (3, 2, 2, 1)[i]
                assert match <= result[10] <= match + (20 if match else 0)
            else:
                assert result[12] == 3 and 80 <= result[10] <= 100, "expected strong match"
                assert result[15:] == bytes(4), "stale pair breakdown"
            assert result[11] == friend[i]
            total += result[10]
            assert int.from_bytes(result[6:8], "little") == total
            assert int.from_bytes(result[8:10], "little") == sum(friend[:i+1])
            self.view("totals" + str(i))
            hold(3.3 if self.folder else .5)
            assert step()[6:13] == result[6:13], "repeated payout"
        for job in self.pictures:
            job.join()
        print("PASS: exact crops, cap cutout, opt-out, clearing, timed reveal and cumulative totals.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--views", type=pathlib.Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--shapes", action="store_true", help="Choose round and then auto-advance to rectangular")
    mode.add_argument("--pairs", action="store_true", help="Test two, shape-only, colour-only and zero matches")
    mode.add_argument("--knight", action="store_true", help="Try cover, a lance trap and a parry")
    args = parser.parse_args()
    game = TestVisit(args.views, args.shapes, args.pairs, args.knight)
    try:
        game.load_cutouts()
        assert game.cutter is not None, "Run with the Shield Lab environment"
        game.warm_up()
        if args.knight:
            shield_trials(game)
        if args.shapes:
            from shape_trials import run
            run(game.judge)
        if args.pairs:
            pair_trials(game)
        game.run(TestVisit.play)
    finally:
        game.judge.close()
