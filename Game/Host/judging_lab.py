"""One private PC capture for six requests. The optional PICO scene gets text only."""
import argparse
import queue
import threading
import time
import tkinter as tk
from tkinter import ttk

from judges import Judge
from lab_link import Cabinet, packet
from lab_samples import NAMES, sample
from play import Eye, Preview
from uses import TITLES, WISHES, compare

INK, PANEL, SELECTED = "#0e2033", "#1a354a", "#224c59"
MINT, GOLD, PAPER, MUTED = "#81e8cb", "#ffce6a", "#fff3d6", "#bed1db"
GRADE = {80: MINT, 40: GOLD, 0: "#ffa591", None: MUTED}
HINTS = {
    "loading": "Waking the Collector...",
    "live": "Show the whole find to the Eye.",
    "review": "Check the square on your PC.",
    "busy": "Where did I file this treasure?",
    "error": "Let's try another view."
}


def worker(jobs, replies, stop):
    judge = Judge("Qwen")
    try:
        judge.start(stop)
        if stop.is_set():
            return
        replies.put(("ready", None))
        while not stop.is_set():
            frame = jobs.get()
            if frame is None or stop.is_set():
                return
            try:
                start = time.monotonic()
                features, rulings = compare(judge, frame)
                replies.put(("result", (features, rulings, time.monotonic()-start)))
            except Exception:
                replies.put(("error", None))
            finally:
                frame = None
    except Exception:
        replies.put(("offline", None))
    finally:
        judge.close()


class Lab:
    def __init__(self, root, eye, link=None):
        self.root, self.eye, self.link = root, eye, link
        self.jobs, self.replies = queue.Queue(), queue.Queue()
        self.stop = threading.Event()
        self.index, self.auto = 0, True
        self.frame = self.rulings = None
        self.is_sample = False
        self.mode = "loading"
        self.next_card = time.monotonic()+4
        self.compact = root.winfo_screenheight() < 760 or root.winfo_screenwidth() < 1080
        self.side = 192 if self.compact else 384
        self.width = min(548, max(410, root.winfo_screenwidth()-self.side-125))
        self.build()
        self.reset("loading", "Loading local Qwen. Camera off.")
        self.tick()

    def build(self):
        root = self.root
        root.title("Hoard & Seek   /   Judging lab")
        root.configure(bg=INK, padx=16, pady=12)
        root.resizable(False, False)
        root.geometry("+18+28")
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<KeyPress>", self.key)
        root.bind("<KeyRelease-space>", self.release)
        root.bind("<FocusOut>", self.release)
        self.held = False

        def label(parent, words, size, color=PAPER, **kw):
            return tk.Label(parent, text=words, font=("Segoe UI", -size, "bold"),
                            bg=parent["bg"], fg=color, anchor="w", justify="left", **kw)

        def button(parent, words, fn, primary=False):
            return tk.Button(parent, text=words, command=fn, relief="flat", borderwidth=0,
                             bg=GOLD if primary else PANEL, fg=INK if primary else PAPER,
                             font=("Segoe UI", -15, "bold"), padx=9, pady=8, takefocus=False,
                             activebackground=MINT, activeforeground=INK, disabledforeground="#748da1")

        top = tk.Frame(root, bg=INK)
        top.pack(fill="x")
        label(top, "The Collector’s judging lab", 23, GOLD).pack(side="left")
        self.connection = label(top, "PC only", 14, MINT)
        self.connection.pack(side="right")
        self.status = label(root, "", 15, MUTED)
        self.status.pack(fill="x", pady=(2,10))
        body = tk.Frame(root, bg=INK)
        body.pack()
        left = tk.Frame(body, bg=INK)
        left.pack(side="left", anchor="n")
        self.preview = Preview(left, self.side)
        self.preview.canvas.itemconfigure(self.preview.copy, font=("Segoe UI",-16,"bold"))
        self.feed = label(left, "", 14, MINT)
        self.feed.pack(fill="x", pady=3)
        self.evidence = label(left, "", 14, MUTED, wraplength=self.side, height=3)
        self.evidence.pack(fill="x")
        right = tk.Frame(body, bg=INK)
        right.pack(side="left", padx=(16,0), anchor="n")
        self.rows = []
        for i, name in enumerate(TITLES):
            row = tk.Frame(right, bg=PANEL, width=self.width, height=62 if self.compact else 70,
                           highlightthickness=1, highlightbackground=PANEL, cursor="hand2")
            row.pack(pady=(0,5))
            row.pack_propagate(False)
            head = label(row, f"{i+1}    {name}", 17, GOLD)
            head.place(x=12, y=5)
            mark = label(row, "", 15, MINT)
            mark.place(relx=1, x=-13, y=6, anchor="ne")
            line = label(row, "", 15, PAPER)
            line.place(x=12, y=30 if self.compact else 35)
            for widget in (row, head, mark, line):
                widget.bind("<Button-1>", lambda event, n=i: self.pin(n))
            self.rows.append((row, head, mark, line))

        bar = tk.Frame(root, bg=INK)
        bar.pack(fill="x", pady=(8,7))
        self.main = button(bar, "Start PS3 Eye", self.advance, True)
        self.back = button(bar, "Retake", self.retake)
        self.clear = button(bar, "Clear", self.reset)
        self.rotate = button(bar, "Auto tour", self.tour)
        for widget in (self.main,self.back,self.clear,self.rotate):
            widget.pack(side="left", padx=(0,5))
        self.load = button(bar, "Try sample", self.use_sample)
        self.load.pack(side="right")
        self.picker = ttk.Combobox(bar, values=NAMES, font=("Segoe UI",-14), state="readonly",
                                   width=13, takefocus=False)
        self.picker.current(0)
        self.picker.pack(side="right", padx=6)
        self.picker.bind("<<ComboboxSelected>>", lambda event: root.focus_set())
        label(root, "Space   Next     /     X   Retake     /     C   Clear     /     1–6   Pin a guest     /     A   Auto tour",
              13, PAPER).pack(fill="x")
        label(root, "Local only   ·   No photos saved   ·   Match points out of 80   ·   No speed bonus or hoard changes",
              13, MUTED).pack(fill="x",pady=(3,0))

    def key(self, event):
        key = event.keysym.lower()
        if key == "space":
            if not self.held:
                self.held = True
                self.main.invoke()
        elif key in ("1","2","3","4","5","6"):
            self.pin(int(key)-1)
        elif key in ("a","c","x"):
            {"a": self.rotate, "c": self.clear, "x": self.back}[key].invoke()
        else:
            return
        return "break"

    def release(self, event):
        self.held = False

    def select(self, index):
        self.index = index
        self.next_card = time.monotonic()+5
        for i, (row, head, mark, line) in enumerate(self.rows):
            color = SELECTED if i == index else PANEL
            for w in (row, head, mark, line):
                w.configure(bg=color)
            row.configure(highlightbackground=MINT if i == index else PANEL)
        self.rotate.configure(text="Pause tour" if self.auto else "Auto tour")
        if self.link:
            result = self.rulings[index] if self.rulings else None
            stage = "error" if self.mode == "offline" else self.mode
            caption = result.line if result else HINTS.get(stage, WISHES[index])
            self.link.card = packet(index, stage, result.points if result else None, caption)

    def pin(self, index):
        self.auto = False
        self.select(index)

    def tour(self):
        self.auto = not self.auto
        self.select(self.index)

    def stage(self, mode, message):
        self.mode = mode
        self.status.configure(text=message)
        self.expires = time.monotonic() + (180 if mode == "result" else 60)
        self.root.title("Hoard & Seek   /   Judging lab   /   " + mode.title())
        main = {"ready":"Start PS3 Eye", "live":"Freeze", "review":"Judge all six",
                "result":"Start PS3 Eye", "error":"Start PS3 Eye"}
        self.main.configure(state="normal" if mode in main else "disabled",
                            text=main.get(mode, "Offline" if mode == "offline" else "Please wait"))
        self.back.configure(text="Swap sample" if self.is_sample else "Retake",
                            state="normal" if mode in ("review","result") else "disabled")
        self.clear.configure(state="normal" if mode in ("live","review","result","error") else "disabled")
        self.load.configure(state="normal" if mode in ("ready","result","error") else "disabled")
        for i, (_, _, mark, line) in enumerate(self.rows):
            result = self.rulings[i] if self.rulings else None
            text = result.grade if result else ""
            if result and result.points is not None:
                text += f"   {result.points}/80"
            mark.configure(text=text, fg=GRADE[result.points] if result else MUTED)
            line.configure(text=result.line if result else WISHES[i])
        self.select(0 if self.auto and mode == "result" else self.index)

    def discard(self):
        self.eye.stop()
        self.frame = self.rulings = None
        self.is_sample = False
        self.preview.show(None)
        self.preview.canvas.itemconfigure(self.preview.copy, text="One treasure\nSix requests")
        self.evidence.configure(text="Check what the Collector sees before comparing the rulings.")
        self.feed.configure(text="Camera off")

    def reset(self, mode="ready", message="Start the Eye or try a sample. Click a guest to hold their card in PICO."):
        self.discard()
        self.stage(mode,message)

    def use_sample(self):
        self.discard()
        name = self.picker.get()
        self.frame = sample(name)
        self.is_sample = True
        self.preview.show((time.monotonic(),self.frame))
        self.feed.configure(text="Sample   /   Camera off")
        self.stage("review", "Generated sample. Confirm to judge all six uses, or clear.")

    def live(self):
        self.discard()
        self.eye.start()
        self.feed.configure(text="PS3 Eye   /   Live")
        self.stage("live", "Centre one item with its edges visible. Freeze stops the camera. Live view closes in 60 s.")

    def retake(self):
        if self.mode in ("review","result"):
            if self.is_sample:
                self.use_sample()
            else:
                self.live()

    def advance(self):
        if self.mode in ("ready","result","error"):
            self.live()
        elif self.mode == "live":
            if self.frame is None or self.preview.tick is None or time.monotonic()-self.preview.tick > .45:
                self.status.configure(text="Wait for a fresh image before freezing.")
                return
            self.eye.stop()
            self.feed.configure(text="Frozen   /   Camera off")
            self.stage("review", "Check the square. Confirm for all six, retake or clear. Review closes in 60 s.")
        elif self.mode == "review":
            self.jobs.put(self.frame)
            self.frame = None
            self.stage("busy", "Checking the same square for all six guests. Camera off.")

    def tick(self):
        now = time.monotonic()
        if self.mode in ("live","review","result") and now > self.expires:
            self.reset()
        if self.mode == "live":
            latest = self.eye.latest
            self.frame = latest[1] if self.preview.show(latest) else None
            if self.frame is None:
                self.preview.canvas.itemconfigure(self.preview.copy, text="Waiting for PS3 Eye")
            if self.eye.error:
                self.reset("error", self.eye.error)
        if self.link:
            self.connection.configure(text=self.link.connection)
        if self.auto and now >= self.next_card:
            self.select((self.index+1) % len(self.rows))
        try:
            kind, data = self.replies.get_nowait()
        except queue.Empty:
            pass
        else:
            if kind == "ready":
                self.reset()
            elif kind == "result":
                features, self.rulings, seconds = data
                self.evidence.configure(text=features.summary() if features else "No clear view. Try a different angle.")
                self.stage("result", f"Six rulings in {seconds:.1f} s. Click any guest to pin it. This view clears in 3 minutes.")
            elif kind == "offline":
                self.reset("offline", "Local Qwen unavailable. Close any other hunt panel and reopen the lab.")
            else:
                self.reset("error", "The Collector could not read that view. No score. Try again.")
        self.root.after(65, self.tick)

    def close(self):
        self.stop.set()
        self.jobs.put(None)
        if self.link:
            self.link.stop.set()
        self.discard()
        self.root.destroy()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pc-only", action="store_true", help="Skip the PICO companion")
    args = parser.parse_args()
    link = None if args.pc_only else Cabinet()
    root = tk.Tk()
    lab = Lab(root, Eye(), link)
    if link:
        threading.Thread(target=link.start).start()
    threading.Thread(target=worker, args=(lab.jobs,lab.replies,lab.stop)).start()
    root.mainloop()


if __name__ == "__main__":
    main()
