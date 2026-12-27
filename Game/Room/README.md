# Two dragons · M3 development room

This is a PC browser test for the Unity game's multiplayer rules. The [room service](Council.cs) runs the round and uses the same [C# scoring implementation](../Assets/Appraisal.cs) as Unity. The installed solo APK does not join yet.

## Play on the development PC

1. Double-click [Play Two Dragons.cmd](<../Play Two Dragons.cmd>) and keep its console open. Visit [the lobby](http://127.0.0.1:38496/) in a browser. If the console is already running, just open the lobby.
2. Choose **Create a room**, then **Open second seat** and **Join**. Alternatively open a fresh tab at the same address and enter the code. Duplicating a tab may copy the original player's session.
3. Select **Ready up** in both tabs. The first hunt asks for red. Click **Ruby apple** in one tab and **Sapphire mug** in the other. The mug's red band earns partial credit. A practice treasure locks immediately and uses a fixed grade table. A pass ends that player's turn.
4. Watch the offerings reveal in order. Check both gold totals and the match and speed components. Reload one tab to resume that seat. Select **Next round** in both tabs to continue with blue, then green and yellow. Use **Leave room** to forget the seat in that tab. Create a new room to replace a departed player.
5. Press Ctrl+C in the host console to end the session and unload Qwen. No match database is created.

**Optional camera.** Wait for “Local Qwen ready”. Use a regular Windows browser with the desired default webcam. Select **Use camera**, allow access if desired, centre one safe object and **Freeze square**. The live preview stays in the browser. Freeze stops the camera. **Discard** clears the still. **Send square to judge** sends that one 384 × 384 square to this PC. The other seat gets an illustration, restricted label, grade and points. Camera availability in the in-app browser and the PS3 Eye path through the browser need a real test. Use one camera client at a time. Neither sample selection nor joining accesses the camera.

## Boundaries

The host listens only on IPv4 loopback. The code joins seats on the same host, it cannot find this computer over the internet. No router, firewall or account changes are needed. There is no public relay. Separate homes require a private authenticated transport and explicit consent for sending a confirmed still to the host PC. Keep remote testing sample-only until that decision. Do not expose this development endpoint publicly. Rooms are ephemeral, with a 16-room cap and 30 minutes of inactivity before cleanup on the next request. Reload preserves a seat using tab session storage. Closing the tab can lose it.

The service accepts a complete offer up to and including the 30 s deadline. Upload time counts. Judging time does not. A valid submission ID locks a seat once. A retry reopens the seat with a fresh ID if time remains. A missing player times out. The judge has up to 12 seconds from receipt to resolve a pending offering, including queue time. Technical failure gives no gold and is labelled separately. Two 2.4 s reveal intervals precede the bank update. Single-seat ready, room join, sample, pass, photo and reconnect operations are in [Program.cs](Program.cs). The room advances on requests and judge completions. A background tab may skip an animation but receives the same final state. This test allows mixing simulated treasures and real offerings. It is unsuitable for competitive play until those modes are separated.

## Checks

From this directory with the .NET 10 SDK, run the following in a terminal. No external packages are needed for practice.

```powershell
dotnet build
dotnet bin/Debug/net10.0/Council.dll --check
dotnet bin/Debug/net10.0/Council.dll
```

From a second terminal in this directory run `python -B ../Tests/room.py`. For the generated RGB integration test, use the Windows launcher instead of the last dotnet command and run `python -B ../Tests/room.py --vision`. This requires [local Qwen setup](../Vision.md). The integration test creates a fresh room and never opens a camera. It verifies two different seats, a rejected third join, unauthorized and extra-field requests, sealed offers, duplicate suppression, staged reveal, bank agreement and a second round of passes. The vision test additionally verifies a rejected black frame and a generated red square.
