"""PC controls for Appraisal, Interpretation and Royal Commission. Frames stay in RAM on this computer."""
import argparse
import queue
import struct
import threading
import time
import tkinter as tk
from tkinter import ttk

import collector
import outlines
import uses
import royal as court
import pip_defence as pip
from judges import Judge, png
from play import BASE, COLOURS, Play, SIZE, prepare, read_all, Preview

GATHER, BRIEF, DEPART, HUNT, FRAME, REVIEW, INSPECT, WAIT, REUNION, PODIUM, RESULT = range(11)
PHASES = ("Appraisal", "The Treasure Hunter", "Get ready", "Hunt", "PS3 Eye", "Check your find",
          "Inspection", "Waiting", "Juniper returns", "Appraisal", "Hoard totals")
TONES = ("other", "red", "blue", "green", "yellow", "white", "grey", "black", "brown",
         "orange", "pink", "purple", "beige", "teal", "clear")
GRADES = {"absent": 1, "partial": 2, "strong": 3, "retry": 4}
SINGLES = COLOURS + outlines.SHAPES
PAIRS = tuple((hue, shape) for hue in COLOURS for shape in outlines.SHAPES)
PROMPTS = SINGLES + tuple(f"{hue} AND {shape}" for hue, shape in PAIRS)
SHIELD = len(PROMPTS)
KNIGHT_PHASES = ("Tiny Knight", "The Collector", *PHASES[2:PODIUM], "Shield trial", "Hoard totals")
SELECT_FIRST = 10
APK = BASE / "Builds/HoardColours14.apk"
NO_OBSERVATION = (0, 0, 0, 0)


FIRST_GUEST = 30


def charm(reading):
    # Stable indices in ColourStories.Mini. Uncertain identities become simple shapes.
    if reading.cover == collector.ShieldUse.CATCH:
        return 1
    if reading.kind in ("cord", "spoon", "stick"):
        return {"cord": 7, "spoon": 6, "stick": 2}[reading.kind]
    if reading.surface == "folded" or reading.kind == "cloth":
        return 5
    if reading.kind == "lid":
        return 9
    if reading.kind == "bottle":
        return 10
    if reading.surface == "hollow" or reading.kind == "cup":
        return 4
    if reading.cover == collector.ShieldUse.PARRY:
        return 2
    if reading.kind in ("board", "box") or reading.length == "long":
        return 3
    return 8 if reading.surface == "rounded" else 0


class Colours(Play):
    protocol = "GOLD4"
    package = "com.hoardseek.colours"
    guest_port = 38493

    def __init__(self, knight=False, defence=False, stories=False, royal=False):
        super().__init__()
        self.royal = royal
        if royal:
            knight = defence = True
            stories = False
        self.stories = stories
        self.start_shield = knight and stories
        if stories:
            knight = defence = True
        self.knight = knight
        self.defence = knight and defence
        self.hearing = None
        self.phases = KNIGHT_PHASES if knight else PHASES
        if knight:
            self.protocol = "QUEST"
            self.extras = ("--ei", "tinyKnight", "1")
        if self.defence:
            self.protocol = "PIP1"
            self.extras = ("--ei","tinyKnight","2")
            self.phases += ("One more question", "The defence", "Bonus gold")
        if stories:
            self.protocol = "TALE1"
            self.extras = ("--ei", "tinyKnight", "3")
            self.phases = ("Interpretation", *self.phases[1:PODIUM], "Guest trial", *self.phases[RESULT:])
        if royal:
            self.protocol = "REIGN1"
            self.extras = ("--ei", "tinyKnight", "4")
            self.phases = ("Royal Commission", "The Sovereign", *PHASES[2:PODIUM], "Royal audience",
                           "Hoard totals", "Royal inquiry", "Make your case", "Royal trial",
                           "Deliberation", "Royal favour")
        self.judge = Judge("Qwen")
        self.results = queue.Queue()
        self.worker = None
        self.frozen = None
        self.retry = False
        self.cutter = None
        self.portraits = queue.Queue(maxsize=1)
        self.mask_worker = None
        self.show_find = True

    def load_cutouts(self):
        try:
            from cutouts import Segmenter
            self.cutter = Segmenter()
        except Exception:
            # The existing colour token works without the optional lab runtime.
            self.cutter = None

    def cut(self, request, crop):
        try:
            rgba = self.cutter.podium(crop)
            if rgba and not self.stop.is_set():
                self.portraits.put_nowait((request, rgba))
        except Exception:
            # A broken silhouette must never change a verdict or leak a frame.
            return

    def inspect(self, request, index, crop):
        if self.royal:
            try:
                audience = self.hearing
                if audience.brief != index-court.FIRST:
                    raise ValueError("Mismatched commission")
                evidence = court.council.inspect(self.judge, crop)
                if evidence is None:
                    result = (4, 0, request, "Retry")
                else:
                    form = charm(evidence.reading)
                    if form == 0 and evidence.shape == "circle" and evidence.hue == "red":
                        form = 9  # A red round token. Presentation only.
                    result = (audience.observe(evidence), form, request, "Sealed")
            except Exception:
                result = (5, 0, request, "No verdict.")
            self.results.put(result)
            return
        if self.stories:
            guest = index - SHIELD
            hearing = self.hearing
            try:
                if not 0 <= guest < len(uses.RULES):
                    raise ValueError("Unknown guest")
                shield = collector.shield_reading(self.judge, crop)
                reading = uses.describe(self.judge, crop, shield)
                ruling = uses.RULES[guest](reading) if reading else uses.RETRY
                grade = {None: 4, 0: 1, 40: 2, 80: 3}[ruling.points]
                self.results.put((grade, charm(reading) if reading else 0, request, ruling.line))
            except Exception:
                self.results.put((5, 0, request, "No verdict."))
                return
            if grade <= 3 and hearing:
                hearing.prepare(crop, shield, reading)
            return
        # QUEST returns a use in the tone byte. A valid report has flag 1,
        # including UNKNOWN (offer a retake). Flag 5 means service failure.
        if self.knight:
            try:
                if index != SHIELD:
                    raise ValueError("Unexpected request")
                shield = collector.shield_reading(self.judge, crop)
                use = shield[0]
                self.results.put((1, use, request, 0))
            except Exception:
                self.results.put((5, 0, request, 0))
                return
            if self.defence and use and self.hearing:
                self.hearing.prepare(crop,shield)
            return
        # Only the two grades, fallback hue and request ID cross the link.
        # Both observers see the same reviewed pixels and neither sees the other's answer.
        try:
            target = PROMPTS[index]
            shape_grade = 0
            if index >= len(SINGLES):
                hue, shape = PAIRS[index-len(SINGLES)]
                outline = outlines.evaluate(self.judge, crop, shape)
                if outline.grade == "retry":
                    self.results.put((GRADES["retry"], 0, request, 0))
                    return
                observation = self.judge.evaluate(png(crop), hue, revised=True)
                if observation.grade != "retry":
                    shape_grade = GRADES[outline.grade]
            elif target in outlines.SHAPES:
                observation = outlines.evaluate(self.judge, crop, target)
            else:
                observation = self.judge.evaluate(png(crop), target, revised=True)
            grade = GRADES[observation.grade]
            tone = TONES.index(observation.tone) if observation.tone in TONES else 0
        except Exception:
            grade, tone, shape_grade = 5, 0, 0
        self.results.put((grade, tone, request, shape_grade))

    def exchange(self, sock, cmd=0, frame=None, observation=NO_OBSERVATION):
        phase = self.status[0] if self.status else GATHER
        age, payload = frame or (0, b"")
        if frame and (phase != FRAME or len(payload) != SIZE or not 0 <= age <= 450):
            raise ValueError("Unexpected camera frame")
        kind = int(bool(payload))
        if not observation[0] and not frame:
            try:
                key, rgba = self.portraits.get_nowait()
                if (phase in (INSPECT, WAIT, REUNION) and key == self.status[3]+256*self.status[4]
                        and len(rgba) == 384*384*4):
                    kind, payload, observation = 2, rgba, (0, 0, key, 0)
            except queue.Empty:
                pass
        if (self.stories or self.royal) and observation[0]:
            grade, form, request, line = observation
            payload = (line or "No verdict.").encode("utf-8")
            observation = (grade, form, request, 0)
            cmd, kind, age = 0, 5, len(payload)
        header = struct.pack("<BBB H BB H B", cmd, phase, kind, age, *observation)
        message = None
        if self.hearing and phase in (pip.QUESTION,pip.PITCH,court.DELIBERATION) and not cmd and not observation[0]:
            message = self.hearing.poll(self.status)
        sock.sendall(message or header + payload)
        state = read_all(sock, 35 if self.royal else 28 if self.stories else 27 if self.defence else 19)
        valid_prompt = state[1] == SHIELD if self.knight else state[1] < len(PROMPTS)
        if self.stories:
            valid_prompt = SHIELD <= state[1] < SHIELD + len(uses.RULES) and state[27] < 4
        if self.royal:
            valid_prompt = court.FIRST <= state[1] < court.FIRST+3 and state[28] <= 2
        if state[0] >= len(self.phases) or not valid_prompt:
            raise ValueError("Unexpected game state")
        if phase == FRAME and state[0] == REVIEW:
            self.frozen = payload or None
        elif state[0] != REVIEW:
            self.frozen = None
        if state[5]:
            if phase != REVIEW or cmd != 1 or state[0] != INSPECT:
                raise ValueError("Unconfirmed inspection")
            request = state[3] + 256 * state[4]
            crop = read_all(sock, SIZE)
            if self.defence and not self.royal:
                self.hearing=pip.Hearing(self.judge,pip.number(state),state[1]-SHIELD,
                                         state[27] if self.stories else None)
            if self.worker and self.worker.is_alive():
                self.results.put((5, 0, request, 0))
            else:
                self.worker = threading.Thread(target=self.inspect, args=(request, state[1], crop), daemon=True)
                self.worker.start()
                if self.show_find and self.cutter and not (self.mask_worker and self.mask_worker.is_alive()):
                    self.mask_worker = threading.Thread(target=self.cut, args=(request, crop), daemon=True)
                    self.mask_worker.start()
        if self.royal and state[0]==BRIEF and phase!=BRIEF:
            # Even a pass must leave Juniper an audience.
            self.hearing=court.Audience(self.judge,pip.number(state),state[1]-court.FIRST,state[27])
        if self.defence and (state[0]==RESULT or not self.royal and state[0] in (BRIEF,FRAME)):
            self.hearing=None
        self.status = state
        return state

    def loop(self, sock):
        last = None
        while not self.stop.is_set():
            start = time.monotonic()
            phase = self.status[0] if self.status else GATHER
            if phase != last:
                # An unclear judgement is an invitation to try again. Wait for
                # an explicit command before putting the player back on camera.
                self.retry = phase == FRAME and last == INSPECT
                if phase == FRAME and not self.retry:
                    self.eye.start()
                elif last == FRAME:
                    self.eye.stop()
                last = phase
            try:
                expected, cmd = self.commands.get_nowait()
                if expected != phase:
                    cmd = 0
            except queue.Empty:
                cmd = 0
            try:
                answer = self.results.get_nowait()
            except queue.Empty:
                answer = NO_OBSERVATION
            if self.retry and cmd == 1:
                self.retry = False
                self.eye.start()
                cmd = 0
            live = self.eye.get() if phase == FRAME else None
            if phase == FRAME and cmd == 1 and not live:
                cmd = 0
            state = self.exchange(sock, cmd, live, answer)
            self.info = ("", state)
            self.stop.wait(max(.004, .078 - (time.monotonic() - start)))

    def warm_up(self):
        self.judge.start(self.stop)
        # Pay the first-inference cost on generated pixels before starting a hunt.
        if self.knight:
            collector.shield_use(self.judge, next(collector.samples())[1])
            return
        self.judge.evaluate(png(bytes((207, 34, 25)) * (384**2)), "RED", revised=True)

    def start(self):
        try:
            self.info = ("Connecting to the PICO emulator...", None)
            prepare(APK, 14, self.package)
            if self.stop.is_set():
                return
            self.info = ("Warming up the local judge...", None)
            self.load_cutouts()
            self.warm_up()
            if not self.stop.is_set():
                self.info = ("Waiting for the dragons in PICO...", None)
                self.run()
        except Exception as exc:
            self.info = (f"Connection stopped ({type(exc).__name__}). Reopen Play {self.phases[GATHER]}.", None)
        finally:
            self.frozen = None
            self.hearing = None
            self.judge.close()


def totals(state):
    summary = f"You   {state[10]} gold\nJuniper   {state[11]} gold"
    if state[1] < len(SINGLES):
        return summary
    if state[12] not in (1, 2, 3):
        reason = {4: "No clear view", 5: "No verdict", 6: "Passed", 7: "Time's up"}
        return reason.get(state[12], "No submission") + "\n\n" + summary
    if len(state)==35:
        physical=sum(court.marks(state[1]-court.FIRST,state[29]))
        merit=physical+state[31]+state[33]
        speed=state[10]-merit-state[23]
        return (f"Object {physical}/50\nWit {state[31]}   Case {state[33]}\n"
                f"Speed +{speed}\nFavour +{state[23]}\n\n{summary}")
    if state[1] >= SHIELD:
        match = {1: 0, 2: 40, 3: 80}[state[12]]
        if len(state)==28:
            return (f"Match  {match}/80\nSpeed  +{state[10]-match-state[23]}\n"
                    f"Defence  +{state[23]}\n\n{summary}")
        if len(state)==27:
            return (f"Shield  {match}/80\nSpeed  +{state[10]-match-state[23]}\n"
                    f"Defence  +{state[23]}\n\n{summary}")
        return f"Shield  {match}/80\nSpeed  +{state[10]-match}\n\n{summary}"
    hue, shape = PAIRS[state[1]-len(SINGLES)]
    colour_points, shape_points = state[15:17]
    speed = state[10] - colour_points - shape_points
    return (f"{hue.title()}  {colour_points}/40\n{shape.title()}  {shape_points}/40\n"
            f"Speed  +{speed}\n\n{summary}")


def controller(game):
    window = tk.Tk()
    window.title("Hoard & Seek   /   " + game.phases[GATHER])
    window.resizable(False, False)
    window.geometry("+22+65")
    window.attributes("-topmost", True)
    navy, sea, gold = "#13273D", "#85E4CE", "#FFD16B"
    window.configure(bg=navy, padx=14, pady=12)

    normal = tk.Frame(window,bg=navy)
    normal.pack()
    panel = None
    if game.defence:
        from pip_panel import Panel
        panel = Panel(window,game)

    def label(text, size, ink, **kwargs):
        obj = tk.Label(normal, bg=navy, text=text, fg=ink, font=("Segoe UI", size, "bold"), **kwargs)
        obj.pack(fill="x")
        return obj

    title = label(game.phases[GATHER], 16, gold)
    status = label("Camera off", 10, sea)
    preview = Preview(normal, 192)
    note = label("", 10, "#FFF2CC", width=35, wraplength=272, height=3)
    choice = tk.BooleanVar(window, value=game.show_find)
    toggle = tk.Checkbutton(normal, text="Show my cutout on the podium", variable=choice,
                            command=lambda: setattr(game, "show_find", choice.get()),
                            font=("Segoe UI", 10), bg=navy, fg=sea, selectcolor=navy,
                            activebackground=navy, activeforeground=gold, disabledforeground="#8CAAB8",
                            takefocus=False)
    toggle.pack(pady=(0, 6))
    row = tk.Frame(normal, bg=navy)
    selectable = game.royal or game.stories or not game.knight
    choices = court.TITLES if game.royal else uses.TITLES if game.stories else PROMPTS
    if selectable:
        row.pack(fill="x", pady=(0, 6))
    tk.Label(row, text="Next hunt", bg=navy, fg=sea, font=("Segoe UI", 10, "bold")).pack(side="left")
    picker = ttk.Combobox(row, state="disabled", font=("Segoe UI", 10), width=24, height=15,
                          values=("Auto", *(p.capitalize() for p in choices)))
    picker.current(0)
    picker.pack(side="right")
    picker.bind("<<ComboboxSelected>>", lambda event: window.focus_set())
    buttons = {}
    shown = None

    def send(key):
        if shown is not None and buttons[key]["state"] == "normal":
            if selectable and key == 1 and shown in (GATHER, RESULT) and picker.current() > 0:
                key = (court.PICK if game.royal else FIRST_GUEST if game.stories else SELECT_FIRST) + picker.current() - 1
            game.commands.put((shown, key))

    for key in (1, 2, 3, 4):
        btn = tk.Button(normal, command=lambda k=key: send(k), bg=gold if key == 1 else "#2A5364",
                        fg=navy if key == 1 else "white", disabledforeground="#85969D", takefocus=False,
                        font=("Segoe UI", 11, "bold"), relief="flat", pady=5, width=29)
        btn.pack(fill="x", pady=3)
        buttons[key] = btn
    label("Local only   ·   No photos saved", 9, sea).pack_configure(pady=(6, 0))
    held = set()

    def press(event):
        if panel and panel.last:
            return
        key = event.keysym.lower()
        if key not in held:
            held.add(key)
            send({"space": 1, "x": 2, "p": 3, "r": 4}[key])
        return "break"

    for k in ("space", "x", "p", "r"):
        window.bind("<KeyPress-" + k + ">", press)
        window.bind("<KeyRelease-" + k + ">", lambda e: held.discard(e.keysym.lower()))
    window.bind("<FocusOut>", lambda e: held.clear())

    def refresh():
        nonlocal shown
        msg, state = game.info
        phase = state[0] if state else GATHER
        if panel and phase in (pip.QUESTION,pip.PITCH,pip.REWARD):
            if not panel.last:
                normal.pack_forget()
                panel.body.pack()
            panel.update(state)
            shown = phase
            window.title("Hoard & Seek   /   "+game.phases[GATHER]+"   /   "+game.phases[phase])
            window.after(70,refresh)
            return
        if panel and panel.last:
            panel.hide()
            normal.pack()
            window.focus_set()
        target = "Shield" if game.knight else PROMPTS[state[1]] if state else PROMPTS[0]
        if game.stories and state:
            target = choices[state[1]-SHIELD]
        if game.royal and state:
            target = choices[state[1]-court.FIRST]
        shape = bool(state and state[1] >= len(COLOURS))
        pair = bool(not game.knight and state and state[1] >= len(SINGLES))
        timed = phase in (FRAME, REVIEW, HUNT)
        short = target if game.stories or game.royal else target.replace(" AND ", " + ").title()
        title.configure(text=f"{short}  ·  {state[2]}s" if timed else game.phases[phase],
                        font=("Segoe UI", 13 if timed and pair else 16, "bold"))
        if selectable and shown != phase and state:
            first = int(game.start_shield) if game.stories or game.royal else 1+len(SINGLES)
            picker.current(first if phase == GATHER else 0)
            picker.configure(state="readonly" if phase in (GATHER, RESULT) else "disabled")
        latest = game.eye.latest if phase == FRAME else None
        if phase == REVIEW and game.frozen:
            latest = (time.monotonic(), game.frozen)
        live = preview.show(latest)
        camera = "Camera off"
        instructions = (
            "Press Space here to begin. The Eye only opens when you choose Offer.",
            "Watch the Collector’s book." if game.knight else "Watch the Hunter's magnifying glass.", "Wait for Juniper to leave.",
            "Find something within reach. Offer opens the PS3 Eye.",
            "Fit the whole outline inside the square. Leave a little space around it." if shape else
            "Centre the object, then capture. The camera stops on capture.",
            "Confirm before time runs out. Only this square goes to the local judge.",
            "Checking colour and shape..." if pair else "Checking your find in private...", "Watch the Collector in PICO." if game.knight else "Watch the Hunter in PICO.",
            "Watch what Juniper brought!", "Watch the verdicts in PICO.", "Ready for another hunt?"
        )
        if selectable and phase in (GATHER, RESULT) and state:
            auto = PROMPTS[(state[1]+1) % len(PROMPTS)] if phase == RESULT else PROMPTS[0]
            if game.stories:
                auto = choices[(state[1]-SHIELD+1) % len(choices)]
            if game.royal:
                auto = choices[0 if phase==GATHER else (state[1]-court.FIRST+1)%3]
            if picker.current() > 0:
                msg = f"{picker.get()} selected. Press Space to begin."
            else:
                msg = f"Auto picks {auto.lower()}. Choose a hunt or press Space to begin."
        if phase == FRAME and game.retry:
            msg = "A clearer view, please! Retry to reopen your Eye, or pass."
        elif phase == FRAME:
            camera = "PS3 Eye   ·   Live" if live else "Starting PS3 Eye..."
            if game.eye.error:
                msg = game.eye.error + " Use Back, then Offer."
                camera = "No camera"
            elif state[13]:
                msg = "Check the hint in PICO. Adjust the view and capture again."
        if not live:
            preview.canvas.itemconfigure(preview.copy, text=(
                "Connecting..." if not state else ("Show every edge" if shape else "Try a closer view") if game.retry else "Waiting for image" if phase == FRAME else
                "Check the square in PICO" if phase == REVIEW else
                totals(state) if phase == RESULT else
                "Watch the dragons" if phase in (REUNION, PODIUM) else
                "PS3 Eye off" if phase == GATHER else target if game.stories or game.royal else "A shield for\na tiny knight" if game.knight else "Find something\n" + target.replace(" AND ", "\nand\n")))
        toggle.configure(state="normal" if state and game.cutter and phase not in
                         (INSPECT, WAIT, REUNION, PODIUM) else "disabled",
                         text="Show my cutout on the podium" if game.cutter or not state else
                         "Illustration only · no cutout model")
        if phase in (PODIUM, RESULT) and state[14]:
            camera = "Camera off   ·   Local cutout"
        status.configure(text=camera)
        if game.royal and state:
            brief=state[1]-court.FIRST
            if phase in (BRIEF,DEPART,HUNT,FRAME,REVIEW) and not game.retry and not msg:
                msg=court.ledger(brief)+"\n"+("Confirm before the bell." if phase==REVIEW else
                    "Centre the whole find." if phase==FRAME else "Your pitch can earn 30 more.")
            elif phase==WAIT:
                msg="Watch the Sovereign in PICO."
            elif phase==PODIUM:
                msg="The court will hear each claimant."
            elif phase==court.DELIBERATION:
                msg=court.comparison(state)
            elif phase==court.PROCLAMATION:
                who="Ember" if state[28]==1 else "Juniper"
                msg=f"{who} wins 20 royal favour gold.\n"+court.comparison(state)
            elif phase==RESULT:
                mine,other=state[6]+256*state[7],state[8]+256*state[9]
                msg=f"Hoards   {mine} to {other}\nNext up is {picker.get() if picker.current() else auto}. Press Space."
        elif panel and state:
            if game.stories:
                if phase==PODIUM:
                    msg="Watch both demonstrations. The Collector may have a bonus question."
                elif phase==RESULT:
                    mine,other=state[6]+256*state[7],state[8]+256*state[9]
                    msg=f"Hoards   {mine} to {other}\nNext up is {picker.get() if picker.current() else auto}. Press Space."
            elif phase==GATHER:
                msg="Find a shield. After judging, defend it for up to 20 extra gold. Space to begin."
            elif phase==PODIUM:
                msg="Watch Sir Pip try the shields. A bonus question follows both verdicts."
            elif phase==RESULT:
                mine,other=state[6]+256*state[7],state[8]+256*state[9]
                msg=f"Defence   +{state[23]} you   ·   +{state[24]} Juniper\nHoards   {mine} to {other}   ·   Next hunt?"
        note.configure(text=msg or instructions[phase])
        actions = {GATHER: "Begin", HUNT: "Offer", FRAME: "Retry Eye" if game.retry else "Capture",
                   REVIEW: "Confirm", RESULT: "Next hunt"}
        for key, text, active in (
            (1, actions[phase] + "    Space" if phase in actions else game.phases[phase],
             phase in actions and (phase != FRAME or live or game.retry)),
            (2, "Retake    X" if phase == REVIEW else "Back    X", phase in (FRAME, REVIEW)),
            (3, "Pass    P", timed),
            (4, "Face me    R", True)
        ):
            buttons[key].configure(text=text, state="normal" if state and active else "disabled")
        shown = phase if state else None
        window.title("Hoard & Seek   /   " + (game.phases[phase] if state else "Connecting"))
        window.after(70, refresh)

    thread = threading.Thread(target=game.start)
    thread.start()
    refresh()
    try:
        window.mainloop()
    finally:
        game.stop.set()
        thread.join()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--knight", action="store_true", help="Play the Collector's shield hunt")
    parser.add_argument("--interpretation", action="store_true", help="Play the six Collector hunts")
    parser.add_argument("--royal", action="store_true", help="Enter the Sovereign's court")
    args = parser.parse_args()
    controller(Colours(args.knight, defence=True, stories=args.interpretation or args.knight, royal=args.royal))
