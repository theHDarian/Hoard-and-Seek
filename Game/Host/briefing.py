"""Keyboard fallback for the two-step, camera-free PICO rehearsal."""
import re
import subprocess
import tkinter as tk
from play import adb, pico, get_avd, AVD, BASE

PACKAGE = "com.hoardseek.briefing"
DEVICE = "emulator-5554"
APK = BASE / "Builds/HoardBriefing.apk"


def launch():
    status = pico("emulator", "status", "--adb-device", DEVICE)
    if not status.get("data", {}).get("adbOnline"):
        if AVD not in [a["name"] for a in pico("emulator", "list")["data"]["avds"]]:
            raise RuntimeError("The Hoard & Seek emulator is unavailable.")
        result = pico("emulator", "start", "--avd", AVD, "-y")
        if not result.get("data", {}).get("bootCompleted"):
            raise RuntimeError(result["summary"])
    if get_avd() != AVD:
        raise RuntimeError("A different emulator is connected. Nothing changed.")
    if "package:" + PACKAGE not in adb("shell", "pm", "list", "packages", PACKAGE).splitlines():
        if not APK.is_file():
            raise RuntimeError("Build the Tiny Knight APK first.")
        result = pico("app", "install", str(APK), "--device", DEVICE)
        if result["tool_status"] != "SUCCESS":
            raise RuntimeError(result["summary"])
    result = pico("app", "launch", PACKAGE, "--device", DEVICE)
    if result["tool_status"] != "SUCCESS":
        raise RuntimeError(result["summary"])


def send_key(key):
    # PICO has multiple focused windows, one per display. Send to the Unity
    # display only and never to the system UI, another AVD or another game.
    if get_avd() != AVD:
        return False
    dump = adb("shell", "dumpsys", "input")
    section = dump.partition("FocusedWindows:")[2]
    for line in section.strip().splitlines():
        match = re.match(r"\s*displayId=(\d+),", line)
        if not match:
            break
        if " " + PACKAGE + "/" in line:
            adb("shell", "input", "-d", match[1], "keyevent", key)
            return True
    return False


def remote():
    window = tk.Tk()
    window.title("Tiny Knight")
    window.geometry("+30+75")
    window.attributes("-topmost", True)
    window.resizable(False, False)
    window.configure(bg="#13273D", padx=14, pady=12)
    message = tk.StringVar(value="Click below or press Space here.")

    def send(key):
        try:
            if not send_key(key):
                message.set("Bring Tiny Knight to the front in PICO.")
                return
            message.set("No photo or score in this rehearsal.")
        except (OSError, RuntimeError, subprocess.SubprocessError):
            message.set("Check the emulator connection.")

    tk.Label(window, textvariable=message, bg="#13273D", fg="#FFF2CC",
             font=("Segoe UI", 10), width=36).pack(pady=(0,10))
    for label,key in [("Begin  /  Found it  /  Replay","KEYCODE_SPACE"),
                      ("Face me","KEYCODE_R"), ("Back to gathering","KEYCODE_X")]:
        button = tk.Button(window, text=label, font=("Segoe UI",11,"bold"), relief="flat",
                           fg="#13273D", bg="#FFD16B" if key=="KEYCODE_SPACE" else "#94E6CD",
                           takefocus=False, command=lambda k=key:send(k))
        button.pack(fill="x",pady=3,ipady=5)
    for event,key in [("space","KEYCODE_SPACE"),("r","KEYCODE_R"),("x","KEYCODE_X")]:
        window.bind("<"+event+">",lambda e,k=key:send(k))
    window.mainloop()


if __name__ == "__main__":
    launch()
    remote()
