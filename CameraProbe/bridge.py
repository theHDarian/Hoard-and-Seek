"""Stream PS3 Eye RGB frames into the V01 Unity test APK on the local AVD."""
import argparse
import pathlib
import secrets
import socket
import subprocess as sp
import threading
import time

BASE = pathlib.Path(r"D:\SpaceProgram")
ADB = BASE / r"Editor\6000.6.12f1\Editor\Data\PlaybackEngines\AndroidPlayer\SDK\platform-tools\adb.exe"
FFMPEG = BASE / r"Tools\CameraTest\ffmpeg.exe"
PACKAGE = "com.hoardseek.probe"
SERIAL = "emulator-5554"


def adb(*args):
    return sp.check_output([ADB, "-s", SERIAL, *args], timeout=25, text=True).strip()


def capture(peer, seconds):
    cmd = [FFMPEG, "-nostdin", "-loglevel", "error", "-f", "dshow", "-rtbufsize", "12M",
           "-i", "video=PS3 Eye (Windows 虚拟摄像头)", "-an", "-vf", "fps=8,scale=640:480",
           "-pix_fmt", "rgb24", "-f", "rawvideo", "pipe:1"]
    with sp.Popen(cmd, stdout=sp.PIPE, creationflags=sp.CREATE_NO_WINDOW) as ff:
        timer = threading.Timer(seconds + 5, ff.kill)
        timer.start()
        try:
            start = time.monotonic()
            count = 0
            while time.monotonic() - start < seconds:
                data = ff.stdout.read(640 * 480 * 3)
                if len(data) != 640 * 480 * 3:
                    raise RuntimeError("Webcam stopped delivering RGB frames")
                peer.sendall(data)
                if peer.recv(1) != b"\x01":
                    raise RuntimeError("Unity preview disconnected")
                count += 1
                if count == 1 or count % 80 == 0:
                    print(f"V01 Unity acknowledged {count} frames", flush=True)
        finally:
            timer.cancel()
            ff.kill()
            ff.wait()
            print(f"V01 capture stopped after {count} acknowledged frames", flush=True)


def run(seconds):
    if adb("emu", "avd", "name").splitlines()[0] != "SpaceProgramCupToss_631":
        raise RuntimeError("Expected the dedicated PICO AVD")
    tag = secrets.token_hex(12)
    port = int(adb("forward", "tcp:0", "tcp:38491"))
    try:
        adb("shell", "am", "force-stop", PACKAGE)
        adb("shell", "am", "start", "-n", PACKAGE + "/com.unity3d.player.UnityPlayerActivity",
            "--es", "v01Bridge", tag)
        until = time.monotonic() + 100
        while time.monotonic() < until:
            try:
                peer = socket.create_connection(("127.0.0.1", port), timeout=4)
            except OSError:
                time.sleep(1)
                continue
            with peer:
                try:
                    with peer.makefile("rb") as reader:
                        hello = reader.readline(64)
                except OSError:
                    hello = b""
                if hello == ("V01 " + tag + "\n").encode():
                    peer.settimeout(6)
                    capture(peer, seconds)
                    return
            time.sleep(1)
        raise TimeoutError("Probe did not signal readiness. Webcam was not opened.")
    finally:
        adb("forward", "--remove", f"tcp:{port}")
        adb("shell", "am", "force-stop", PACKAGE)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seconds", type=int, default=90, choices=range(1, 301), metavar="1..300")
    run(parser.parse_args().seconds)
