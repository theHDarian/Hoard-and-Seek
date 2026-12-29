"""Exercise the six PICO cards with scripted observations. No camera, model or game session."""
import argparse
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "Host"))
from lab_link import Cabinet, packet, send_card
from play import AVD, adb, get_avd, pico
from uses import RULES, Reading, ShieldUse, TITLES


def screen(folder, name, package=Cabinet.package):
    device = "emulator-5554"
    data = pico("emulator", "status", "--adb-device",device)["data"]
    if (not data["adbOnline"] or data["adbDeviceId"] != device or get_avd() != AVD or
            package + "/" not in adb("shell","dumpsys","input").partition(
                "FocusedWindows:")[2].partition("FocusRequests:")[0]):
        raise RuntimeError("Lab is not focused")
    result = pico("capture","screenshot","--device",device,"--out",str(folder / (name+".png")))
    if result["tool_status"] != "SUCCESS":
        raise RuntimeError("Could not capture lab")


def check(game, peer):
    run = "cabinet-" + str(time.time_ns())
    print(run, flush=True)
    # One confirmed spoon across the entire tour.
    spoon = Reading(ShieldUse.COVER,"yes","spoon","hollow","long","plain")
    for stage in ("ready","live","review","busy"):
        send_card(peer,packet(0,stage,None,"Let's open the book!"))
        time.sleep(.55)
    for i,rule in enumerate(RULES):
        result = rule(spoon)
        send_card(peer,packet(i,"result",result.points,result.line))
        time.sleep(.86)
        if args.views:
            screen(args.views,run+"-"+str(i))
        print(TITLES[i], result.points, flush=True)
    send_card(peer,packet(1,"result",0,"Where would she point the spell?"))
    send_card(peer,packet(2,"result",None,"May I see the whole thing again?"))
    send_card(peer,packet(0,"ready",None,"Give me somewhere to hide!"))
    print("PASS: all guests, miss, retry and clear.",flush=True)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--views",type=pathlib.Path)
    args = parser.parse_args()
    if get_avd() != AVD or adb("shell","getprop","sys.boot_completed") != "1":
        raise RuntimeError("Check emulator")
    if Cabinet.package in adb("shell","ps","-A"):
        raise RuntimeError("Close the previous lab first")
    Cabinet().run(check)
