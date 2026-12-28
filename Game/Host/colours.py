"""PC controls for the Appraisal visit. Frames stay in RAM on this computer."""
import queue
import struct
import threading
import time
import tkinter as tk
from tkinter import ttk

import outlines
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
SELECT_FIRST = 10
APK = BASE / "Builds/HoardColours9.apk"
NO_OBSERVATION = (0, 0, 0, 0)


class Colours(Play):
    protocol = "GOLD4"
    package = "com.hoardseek.colours"
    guest_port = 38493

    def __init__(self):
        super().__init__()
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
        header = struct.pack("<BBB H BB H B", cmd, phase, kind, age, *observation)
        sock.sendall(header + payload)
        state = read_all(sock, 19)
        if state[0] >= len(PHASES) or state[1] >= len(PROMPTS):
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
            if self.worker and self.worker.is_alive():
                self.results.put((5, 0, request, 0))
            else:
                self.worker = threading.Thread(target=self.inspect, args=(request, state[1], crop), daemon=True)
                self.worker.start()
                if self.show_find and self.cutter and not (self.mask_worker and self.mask_worker.is_alive()):
                    self.mask_worker = threading.Thread(target=self.cut, args=(request, crop), daemon=True)
                    self.mask_worker.start()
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
        self.judge.evaluate(png(bytes((207, 34, 25)) * (384**2)), "RED", revised=True)

    def start(self):
        try:
            self.info = ("Connecting to the PICO emulator...", None)
            prepare(APK, 9, self.package)
            if self.stop.is_set():
                return
            self.info = ("Warming up the local judge...", None)
            self.load_cutouts()
            self.warm_up()
            if not self.stop.is_set():
                self.info = ("Waiting for the dragons in PICO...", None)
                self.run()
        except Exception as exc:
            self.info = ("Connection stopped (" + type(exc).__name__ + "). Close and reopen Play Appraisal.", None)
        finally:
            self.frozen = None
            self.judge.close()


def totals(state):
    summary = f"You   {state[10]} gold\nJuniper   {state[11]} gold"
    if state[1] < len(SINGLES):
        return summary
    hue, shape = PAIRS[state[1]-len(SINGLES)]
    if state[12] not in (1, 2, 3):
        reason = {4: "No clear view", 5: "No verdict", 6: "Passed", 7: "Time's up"}
        return reason.get(state[12], "No submission") + "\n\n" + summary
    colour_points, shape_points = state[15:17]
    speed = state[10] - colour_points - shape_points
    return (f"{hue.title()}  {colour_points}/40\n{shape.title()}  {shape_points}/40\n"
            f"Speed  +{speed}\n\n{summary}")


def controller(game):
    window = tk.Tk()
    window.title("Hoard & Seek   /   Appraisal")
    window.resizable(False, False)
    window.geometry("+22+65")
    window.attributes("-topmost", True)
    navy, sea, gold = "#13273D", "#85E4CE", "#FFD16B"
    window.configure(bg=navy, padx=14, pady=12)

    def label(text, size, ink, **kwargs):
        obj = tk.Label(window, bg=navy, text=text, fg=ink, font=("Segoe UI", size, "bold"), **kwargs)
        obj.pack(fill="x")
        return obj

    title = label("Appraisal", 16, gold)
    status = label("Camera off", 10, sea)
    preview = Preview(window, 192)
    note = label("", 10, "#FFF2CC", width=35, wraplength=272, height=3)
    choice = tk.BooleanVar(window, value=game.show_find)
    toggle = tk.Checkbutton(window, text="Show my cutout on the podium", variable=choice,
                            command=lambda: setattr(game, "show_find", choice.get()),
                            font=("Segoe UI", 10), bg=navy, fg=sea, selectcolor=navy,
                            activebackground=navy, activeforeground=gold, disabledforeground="#8CAAB8",
                            takefocus=False)
    toggle.pack(pady=(0, 6))
    row = tk.Frame(window, bg=navy)
    row.pack(fill="x", pady=(0, 6))
    tk.Label(row, text="Next hunt", bg=navy, fg=sea, font=("Segoe UI", 10, "bold")).pack(side="left")
    picker = ttk.Combobox(row, state="disabled", font=("Segoe UI", 10), width=24, height=15,
                          values=("Auto", *(p.capitalize() for p in PROMPTS)))
    picker.current(0)
    picker.pack(side="right")
    picker.bind("<<ComboboxSelected>>", lambda event: window.focus_set())
    buttons = {}
    shown = None

    def send(key):
        if shown is not None and buttons[key]["state"] == "normal":
            if key == 1 and shown in (GATHER, RESULT) and picker.current() > 0:
                key = SELECT_FIRST + picker.current() - 1
            game.commands.put((shown, key))

    for key in (1, 2, 3, 4):
        btn = tk.Button(window, command=lambda k=key: send(k), bg=gold if key == 1 else "#2A5364",
                        fg=navy if key == 1 else "white", disabledforeground="#85969D", takefocus=False,
                        font=("Segoe UI", 11, "bold"), relief="flat", pady=5, width=29)
        btn.pack(fill="x", pady=3)
        buttons[key] = btn
    label("Local only   ·   No photos saved", 9, sea).pack_configure(pady=(6, 0))
    held = set()

    def press(event):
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
        target = PROMPTS[state[1]] if state else PROMPTS[0]
        shape = bool(state and state[1] >= len(COLOURS))
        pair = bool(state and state[1] >= len(SINGLES))
        timed = phase in (FRAME, REVIEW, HUNT)
        short = target.replace(" AND ", " + ").title()
        title.configure(text=f"{short}  ·  {state[2]}s" if timed else PHASES[phase],
                        font=("Segoe UI", 13 if timed and pair else 16, "bold"))
        if shown != phase and state:
            picker.current(1+len(SINGLES) if phase == GATHER else 0)
            picker.configure(state="readonly" if phase in (GATHER, RESULT) else "disabled")
        latest = game.eye.latest if phase == FRAME else None
        if phase == REVIEW and game.frozen:
            latest = (time.monotonic(), game.frozen)
        live = preview.show(latest)
        camera = "Camera off"
        instructions = (
            "Press Space here to begin. The Eye only opens when you choose Offer.",
            "Watch the Hunter's magnifying glass.", "Wait for Juniper to leave.",
            "Find something within reach. Offer opens the PS3 Eye.",
            "Fit the whole outline inside the square. Leave a little space around it." if shape else
            "Centre the object, then capture. The camera stops on capture.",
            "Confirm before time runs out. Only this square goes to the local judge.",
            "Checking colour and shape..." if pair else "Checking your find in private...", "Watch the Hunter in PICO.",
            "Watch what Juniper brought!", "Watch the verdicts in PICO.", "Ready for another hunt?"
        )
        if phase in (GATHER, RESULT) and state:
            auto = PROMPTS[(state[1]+1) % len(PROMPTS)] if phase == RESULT else PROMPTS[0]
            if picker.current() > 0:
                msg = f"{picker.get()} selected. Press Space to begin."
            else:
                msg = f"Auto picks {auto.lower()}. Choose a hunt or press Space to begin."
        if phase == FRAME and game.retry:
            msg = "The Hunter needs a clearer view. Retry to reopen your Eye, or pass."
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
                "PS3 Eye off" if phase == GATHER else "Find something\n" + target.replace(" AND ", "\nand\n")))
        toggle.configure(state="normal" if state and game.cutter and phase not in
                         (INSPECT, WAIT, REUNION, PODIUM) else "disabled",
                         text="Show my cutout on the podium" if game.cutter or not state else
                         "Colour token only · no cutout model")
        if phase in (PODIUM, RESULT) and state[14]:
            camera = "Camera off   ·   Local cutout"
        status.configure(text=camera)
        note.configure(text=msg or instructions[phase])
        actions = {GATHER: "Begin", HUNT: "Offer", FRAME: "Retry Eye" if game.retry else "Capture",
                   REVIEW: "Confirm", RESULT: "Next hunt"}
        for key, text, active in (
            (1, actions[phase] + "    Space" if phase in actions else PHASES[phase],
             phase in actions and (phase != FRAME or live or game.retry)),
            (2, "Retake    X" if phase == REVIEW else "Back    X", phase in (FRAME, REVIEW)),
            (3, "Pass    P", timed),
            (4, "Face me    R", True)
        ):
            buttons[key].configure(text=text, state="normal" if state and active else "disabled")
        shown = phase if state else None
        window.title("Hoard & Seek   /   " + (PHASES[phase] if state else "Connecting"))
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
    controller(Colours())
