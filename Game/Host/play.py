"""Local PC controller for the installed Hoard & Seek Unity game. Python 3, no pip dependencies."""
import argparse
import json
import os
import pathlib
import queue
import re
import secrets
import socket
import subprocess as sp
import threading
import time

BASE = pathlib.Path(r"D:\SpaceProgram")
SSD_SDK = pathlib.Path.home() / "AppData/Local/SpaceProgram/PICO-SDK"
SSD_BUNDLE = SSD_SDK / "6.3/emulator"
COLOURS = ("RED", "BLUE", "GREEN", "YELLOW")
ADB = BASE / r"Editor\6000.6.12f1\Editor\Data\PlaybackEngines\AndroidPlayer\SDK\platform-tools\adb.exe"
FFMPEG = BASE / r"Tools\CameraTest\ffmpeg.exe"
PICO = BASE / r"Tools\Pico\node_modules\.bin\pico-cli.cmd"
APK = BASE / r"Builds\HoardAndSeek.apk"
AVD = "SpaceProgramCupToss_631"
PKG = "com.hoardseek.appraisal"
SIZE = 384 * 384 * 3
FILTER = "fps=12,scale=640:480,crop=384:384:128:48"
READY, HUNT, REVIEW, INSPECT, AWARD = range(5)
PHASES = ("Ready", "Hunting", "Check your offering", "Inspecting", "Verdict")
HIDDEN = getattr(sp, "CREATE_NO_WINDOW", 0)


def adb(*args):
    return sp.check_output([ADB, "-s", "emulator-5554", *args], text=True,
                           timeout=30, creationflags=HIDDEN).strip()


def read_all(sock, size):
    data = bytearray()
    while len(data) < size:
        chunk = sock.recv(size - len(data))
        if not chunk:
            raise ConnectionError("The game closed its connection.")
        data.extend(chunk)
    return bytes(data)


def get_avd():
    try:
        return adb("emu", "avd", "name").splitlines()[0]
    except (sp.SubprocessError, OSError, IndexError):
        return None


def installed(package=PKG):
    return ("package:" + package) in adb("shell", "pm", "list", "packages", package).splitlines()


def pico(*parts, timeout=280):
    use_ssd = ((SSD_BUNDLE / "emulator.exe").is_file() and
               (SSD_BUNDLE / "system-images/system-images/vendor.img").is_file()
               and not os.getenv("HOARD_USE_ORIGINAL_SDK"))
    env = dict(os.environ, PICO_HOME=str(SSD_SDK if use_ssd else BASE / r"Tools\PICO-SDK"),
               ANDROID_HOME=str(ADB.parents[1]), ANDROID_SDK_ROOT=str(ADB.parents[1]),
               PICO_CLI_NO_TELEMETRY="1")
    env["PATH"] = str(ADB.parent) + os.pathsep + env.get("PATH", "")
    if use_ssd and parts[:2] == ("emulator", "start"):
        parts = (*parts, "--location", str(SSD_BUNDLE))
    result = sp.run([PICO, *parts, "--format", "json"], env=env, capture_output=True,
                    timeout=timeout, creationflags=HIDDEN)
    if not result.stdout:
        raise RuntimeError("PICO CLI unavailable. Check the local installation.")
    return json.loads(result.stdout.decode("utf-8-sig"))


def ensure_version(apk, minimum, package=PKG):
    present = installed(package)
    if present:
        if not minimum:
            return
        current = re.search(r"\bversionCode=(\d+)\b", adb("shell", "dumpsys", "package", package))
        if not current:
            raise RuntimeError("Cannot verify the installed Hoard & Seek version.")
        if int(current[1]) >= minimum:
            return
    if not apk.is_file():
        raise RuntimeError(f"Build or install {apk.name} first.")
    replace = ("--replace",) if present else ()
    result = pico("app", "install", str(apk), *replace, "--device", "emulator-5554")
    if result["tool_status"] != "SUCCESS":
        raise RuntimeError(result["summary"])


def prepare(apk=APK, minimum=0, package=PKG):
    status = pico("emulator", "status", "--adb-device", "emulator-5554")
    device = get_avd() if status.get("data", {}).get("adbOnline") else None
    if device and device != AVD:
        raise RuntimeError("Another emulator is using emulator-5554. No changes made.")
    if not device and not status.get("data", {}).get("processRunning"):
        listing = pico("emulator", "list")
        if AVD not in json.dumps(listing.get("data")):
            raise RuntimeError("The dedicated PICO emulator is missing.")
        result = pico("emulator", "start", "--avd", AVD)
        if result["tool_status"] == "FAILED":
            raise RuntimeError(result["summary"])
    # This AVD can take longer than the CLI startup timeout on a cold disk.
    deadline = time.monotonic() + 360
    print("Waiting for Android to finish booting...", flush=True)
    while time.monotonic() < deadline:
        if get_avd() == AVD:
            try:
                if adb("shell", "getprop", "sys.boot_completed") == "1":
                    break
            except sp.SubprocessError:
                pass
        time.sleep(2)
    else:
        raise RuntimeError("PICO did not become ready on emulator-5554.")
    ensure_version(apk, minimum, package)


class Eye:
    """Single latest frame slot. No growing video queue, disk writes or audio."""
    def __init__(self):
        self.proc = None
        self.latest = None
        self.error = ""
        self.worker = None

    def start(self):
        self.error = ""
        args = [FFMPEG, "-nostdin", "-hide_banner", "-loglevel", "error", "-f", "dshow",
                "-rtbufsize", "4M", "-i", "video=PS3 Eye (Windows 虚拟摄像头)", "-an",
                "-vf", FILTER, "-pix_fmt", "rgb24",
                "-f", "rawvideo", "pipe:1"]
        try:
            self.proc = sp.Popen(args, stdout=sp.PIPE, stderr=sp.DEVNULL, creationflags=HIDDEN)
        except OSError:
            self.error = "FFmpeg unavailable. Pass or reconnect."
            return
        self.worker = threading.Thread(target=self._read, args=(self.proc,), daemon=True)
        self.worker.start()

    def _read(self, proc):
        try:
            while proc is self.proc:
                data = proc.stdout.read(SIZE)
                if len(data) != SIZE:
                    break
                if proc is self.proc:
                    self.latest = (time.monotonic(), data)
        finally:
            if self.proc is proc:
                self.latest = None
                self.error = "No camera. Close other camera apps and retry."

    def get(self):
        result = self.latest
        if not result:
            return None
        when, frame = result
        age = int((time.monotonic() - when) * 1000)
        return (age, frame) if 0 <= age <= 450 else None

    def stop(self):
        proc, self.proc = self.proc, None
        if proc:
            proc.kill()
            proc.wait(timeout=5)
            self.worker.join(timeout=2)
            proc.stdout.close()
        self.latest = None
        self.error = ""


class Play:
    package = PKG
    guest_port = 38492
    protocol = "HUNT1"
    extras = ()
    def __init__(self, fixture=False):
        self.fixture = fixture
        self.stop = threading.Event()
        self.commands = queue.Queue()
        self.info = ("Connecting to PICO...", None)
        self.eye = Eye()
        self.status = None

    def connect(self, port, tag):
        deadline = time.monotonic() + 120
        while not self.stop.is_set() and time.monotonic() < deadline:
            sock = None
            try:
                sock = socket.create_connection(("127.0.0.1", port), timeout=5)
                expected = (self.protocol + " " + tag + "\n").encode()
                greeting=read_all(sock, len(expected))
                if greeting==expected:
                    sock.settimeout(5)
                    sock.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1)
                    return sock
                if self.protocol=="ROOM1" and greeting.startswith(b"HUNT1 "):
                    sock.close()
                    raise RuntimeError("Solo build installed. Install HoardFestival.apk for duels.")
            except OSError:
                pass
            if sock:
                sock.close()
            self.stop.wait(.5)
        raise TimeoutError("Unity did not open the local link. Restart the game.")

    def exchange(self, sock, cmd=0, frame=None):
        phase = self.status[0] if self.status else READY
        age, payload = frame or (0, b"")
        if len(payload) not in (0, SIZE):
            raise ValueError("Invalid crop size")
        sock.sendall(bytes((cmd, phase, int(bool(payload)), age & 255, age >> 8)) + payload)
        status = read_all(sock, 7)
        if status[0] >= len(PHASES):
            raise ValueError("Unexpected game state")
        self.status = status
        return status

    def loop(self, sock):
        last = None
        start = time.monotonic()
        while not self.stop.is_set() and time.monotonic() - start < 1800:
            t = time.monotonic()
            phase = self.status[0] if self.status else READY
            if phase != last:
                if phase == HUNT:
                    self.eye.start()
                elif last == HUNT:
                    self.eye.stop()
                last = phase
            try:
                expected, cmd = self.commands.get_nowait()
                if expected != phase:
                    cmd = 0
            except queue.Empty:
                cmd = 0
            frame = self.eye.get() if phase == HUNT else None
            state = self.exchange(sock, cmd, frame)
            msg = "Camera off"
            if state[0] == HUNT:
                msg = self.eye.error or ("Live   •   Local only" if frame else "Waiting for camera")
            self.info = (msg, state)
            self.stop.wait(max(.003, .076 - (time.monotonic() - t)))

    def run(self, handler=None):
        if get_avd() != AVD:
            raise RuntimeError("Open the SpaceProgramCupToss_631 emulator first.")
        if not installed(self.package):
            raise RuntimeError("Install the matching Hoard & Seek APK first.")
        tag = secrets.token_hex(12)
        port = int(adb("forward", "tcp:0", f"tcp:{self.guest_port}"))
        try:
            adb("shell", "am", "force-stop", self.package)
            adb("shell", "am", "start", "-n", self.package + "/com.unity3d.player.UnityPlayerActivity",
                "--es", "hoardLink", tag, "--ei", "fixture", "1" if self.fixture else "0", *self.extras)
            with self.connect(port, tag) as peer:
                if handler:
                    handler(self, peer)
                else:
                    self.loop(peer)
        finally:
            self.eye.stop()
            try:
                adb("forward", "--remove", f"tcp:{port}")
            finally:
                if get_avd() == AVD:
                    adb("shell", "am", "force-stop", self.package)


class Preview:
    """Draw the newest camera square without waiting on the guest's render loop."""
    def __init__(self, window, side):
        import tkinter as tk
        self.image = None
        self.tick = None
        self.side = side
        self.canvas = tk.Canvas(window, width=side, height=side, bg="#0b1c2c",
                                highlightthickness=1, highlightbackground="#416370")
        self.canvas.pack(pady=5)
        self.photo = self.canvas.create_image(side//2, side//2)
        self.copy = self.canvas.create_text(side//2, side//2, justify="center",
            font=("Segoe UI", 12, "bold"), fill="#ffdc88", width=side-14)

    def update(self, stage, eye, connected):
        latest = eye.latest if connected and stage == HUNT else None
        return self.show(latest, stage, connected)

    def show(self, latest, stage=HUNT, connected=True):
        import tkinter as tk
        # Never keep showing the previous frame after a stall, a pass or a retake.
        if latest and 0 <= time.monotonic() - latest[0] <= .45:
            if self.tick != latest[0]:
                pixels = tk.PhotoImage(master=self.canvas, format="PPM",
                    data=b"P6\n384 384\n255\n" + latest[1])
                self.image = pixels if self.side == 384 else pixels.subsample(2)
                self.canvas.itemconfigure(self.photo, image=self.image)
                self.canvas.itemconfigure(self.copy, text="")
                self.tick = latest[0]
            return True
        self.canvas.itemconfigure(self.photo, image="")
        self.image = self.tick = None
        message = ("First hunt\nFind something RED", "Waiting for a fresh image",
                   "Captured!\nCheck the frozen square\nin PICO before offering.",
                   "Under the lens…", "See your verdict in PICO")[stage]
        self.canvas.itemconfigure(self.copy, text=message if connected else "Hoard & Seek")
        return False


def controller():
    import tkinter as tk
    game = Play()
    window = tk.Tk()
    window.title("Hoard & Seek   /   PC controls")
    window.attributes("-topmost", True)
    window.configure(bg="#12283b", padx=17, pady=12)
    window.resizable(False, False)
    window.geometry("+24+56")
    def label(size, col):
        w = tk.Label(window, fg=col, bg="#12283b", font=("Segoe UI", size, "bold"),
                     wraplength=330, justify="left", anchor="w")
        w.pack(fill="x", pady=3)
        return w
    head = label(16, "#ffdc88")
    camera = label(10, "#9ce9d3")
    preview = Preview(window, 384 if window.winfo_screenheight() >= 900 else 192)
    notice = label(10, "white")
    notice.configure(height=3)
    def send(n):
        if game.status is not None and not game.stop.is_set():
            game.commands.put((game.status[0], n))
    def button(n, text):
        w = tk.Button(window, command=lambda: send(n), bg="#ffd276" if n == 1 else "#315b68",
                      fg="#152636" if n == 1 else "white", font=("Segoe UI", 12, "bold"),
                      width=30, pady=5, relief="flat", text=text)
        w.pack(fill="x", pady=3)
        return w
    primary, secondary, centre = button(1,"Start hunt"),button(2,"Pass"),button(4,"Centre table    R")
    # Require a fresh key press to offer a still. Holding Space must never confirm it.
    down = set()
    def press(event):
        key = event.keysym.lower()
        if key not in down:
            down.add(key)
            send({"space":1,"x":2,"r":4}[key])
        return "break"
    for key in ("space","x","r"):
        window.bind("<KeyPress-"+key+">", press)
        window.bind("<KeyRelease-"+key+">", lambda e: down.discard(e.keysym.lower()))
    window.bind("<FocusOut>",lambda e: down.clear())
    def close():
        game.stop.set()
        window.destroy()
    window.protocol("WM_DELETE_WINDOW",close)
    def refresh():
        msg, state = game.info
        stage = state[0] if state else READY
        live = preview.update(stage,game.eye,state is not None)
        if stage == HUNT:
            msg = "PS3 Eye   •   Live preview   •   Local only" if live else game.eye.error or "Waiting for camera"
        camera.configure(text=msg)
        title = PHASES[stage] if state else "PC controls"
        window.title("Hoard & Seek   /   " + title)
        if stage in (HUNT, REVIEW):
            title = ("Find " if stage==HUNT else "Captured · ") + COLOURS[(state[1]-1)%4]
        head.configure(text=f"{title}   /   {state[2]+256*state[3]} gold" if state else "Hoard & Seek")
        note = ("Start hunt opens the PS3 Eye. Only the centre square is sent to PICO. No uploads or recordings.",
                "Centre your object, then hold it still for one second after Capture.",
                "Camera off. Offer the still shown in PICO or retake on the original timer.",
                "The Treasure Hunter is checking the colour.",
                "Play again to try another colour.")[stage]
        if stage == HUNT and state[6]:
            note = "No capture yet. Check the light and the message in PICO, then capture again."
        notice.configure(text=note)
        primary.configure(text=("Start hunt","Capture","Offer it","Judging...","Play again")[stage]+"    Space",
                          state="normal" if state and stage!=INSPECT and (stage!=HUNT or live) else "disabled")
        secondary.configure(text=("Retake" if stage==REVIEW else "Pass / cancel")+"    X",
                            state="normal" if state and stage in (HUNT, REVIEW) else "disabled")
        centre.configure(state="normal" if state else "disabled")
        window.after(66,refresh)
    def work():
        try:
            game.run()
            game.info=("Session ended. Close and relaunch to play.",None)
        except Exception as e:
            game.info=(str(e)[:200],None)
    thread=threading.Thread(target=work)
    thread.start()
    refresh()
    window.mainloop()
    game.stop.set()
    thread.join()


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--start",action="store_true")
    if parser.parse_args().start:
        prepare()
    controller()
