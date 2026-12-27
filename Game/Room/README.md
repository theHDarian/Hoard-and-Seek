# Two dragons · The Hoard Festival

The [room service](Council.cs) and standalone Unity practice use the [same match rules](../Assets/Match.cs). Both seats share a clock and the same two banks. This development service uses loopback. Practice needs no accounts, outside connection or camera access.

**The Hoard Festival** alternates the Treasure Hunter and the Collector. Each brief lasts three seconds and the hunt lasts 30. In the second match the colours change to green and yellow. The Collector's two challenges stay the same.

| Round | Brief | Example PICO sample | Example browser treasure |
|---|---|---|---|
| 1 · Appraisal | Something red | Red square | Sapphire mug with a red band |
| 2 · Interpretation | A tiny knight's shield | Paddle | Bangle with an open centre |
| 3 · Appraisal | Something blue | Blue square | Golden crown |
| 4 · Interpretation | A fairy's wand | Upright rod | Mirror with a handle |

A strong match earns 80 gold, a partial match 40 and a miss zero. A positive match adds up to 20 speed gold. The judge uses the visible face and centre for a shield, and slenderness and a free tip for a wand. [See the exact rubric](../../GAME_DESIGN.md#collector-study). Each verdict gets 3.8 seconds on stage. Both players choose **Next round** or, after four rounds, **Rematch** to start fresh. Use [Play Colour Duel](<../Play Colour Duel.cmd>) or the browser's **Colour duel** for the earlier endless Appraisal mode.

## PICO emulator and browser

1. Use the [Festival Android build](../README.md#development) on the dedicated emulator. The launcher checks for version code 4 and installs the local Festival APK if the app is missing or older. Direct APK launch opens practice against Juniper.
2. Run [Play PICO Duel.cmd](<../Play PICO Duel.cmd>) on the development PC. The launcher starts the room host if necessary, prepares the emulator, creates a room and connects the first seat. Keep both consoles open. Wait for local Qwen and the controls.
3. Select **Open browser seat**, then **Join**. Alternatively open [the lobby](http://127.0.0.1:38496/) in a fresh browser tab and enter the code on the controller. To join a browser-created room, run `python -B Host/duel.py --join CODE` from the Game folder with the host running and one free seat.
4. Leave the sample selected. Ready up on both clients. The first prompt is red. Use **Capture** in PICO or on the PC controller, check the frozen square in PICO, then **Offer it**. Try the browser's **Sapphire mug** for a partial match. Use **Swap sample** in the PC panel to cycle the four colours or silhouettes during a hunt. The Unity sample goes through Qwen. Browser practice treasures use fixed evidence.
5. For a real offering select **Use PS3 Eye next hunt** before readying up. Only use one camera client at a time. Live preview is between Windows and the local emulator. A confirmed square goes to the Windows judge. The other seat gets a label, an illustrated charm and the verdict at reveal. The host never returns the square. **Retake** clears the private review. The original 30-second hunt keeps running throughout review. Review also expires after 15 seconds. At award the PICO seat returns to sample mode.
6. Close the controller to end the PICO link. It closes the game and removes its temporary forward. The controller has a 30-minute session limit. Press Ctrl+C in the host console to unload the model and end all rooms.

## Guest practice

This optional mode is for a second browser on a trusted device. First close the PICO controller and stop the ordinary room host. Start [Play Guest Practice.cmd](<../Play Guest Practice.cmd>) and wait for both loopback addresses. Start [Play PICO Duel.cmd](<../Play PICO Duel.cmd>) and check that the controller says **Guest practice · Camera off**. The ordinary host and guest practice use the same local host port, so only one can run at a time.

The local controller confirms a generated square. It sends a sample index to the service, which reconstructs the square for local Qwen. Both ports reject photo submissions. The guest port accepts only join, view, ready, sample and pass for the second seat. No launcher creates a tunnel or changes network settings.

1. On the host PC the [guest page](http://127.0.0.1:38497/) works directly. For another device, use an existing private authenticated connection that forwards only the guest port to loopback on that device.
2. For example, if an approved SSH connection from this PC to the Mac already works and remote forwarding is restricted to loopback, replace `my-mac` with that existing host alias and run the following on the PC. Check [OpenSSH remote forwarding](https://man.openbsd.org/ssh.1#R) and [GatewayPorts](https://man.openbsd.org/sshd_config.5#GatewayPorts). Skip this step if the connection or policy is unknown. Keep port 38496 local.

   ```powershell
   ssh -N -o ExitOnForwardFailure=yes -o StrictHostKeyChecking=yes -R 127.0.0.1:38497:127.0.0.1:38497 my-mac
   ```

3. On the guest device open [the guest page](http://127.0.0.1:38497/), enter the controller code, then **Join**. Verify **Sample treasures only · Cameras off**. Ready up together. Confirm the red sample in PICO, wait until the browser shows **Sealed**, and offer the Sapphire mug. Compare both banks. Refresh the guest tab and check totals again. Pass on both seats in the next round. The guest device needs no Unity installation.
4. Close the guest tab, stop the private connection and close the controller. Press Ctrl+C in the practice host console. Relaunch the ordinary duel to use the PS3 Eye.

For the loopback regression, run `python -B Tests/guest.py` from Game with the practice host active. This does not verify a network between devices.

## Inspection and ceremony

An accepted image enters the private judge queue immediately. The one PC model processes one request at a time. A failed exposure check or an unclear answer allows a replacement while the original clock runs. An ordinary miss stays sealed. Judge failure is separate from a miss. The service calculates both awards once all seats have resolved, including passes, timeouts and unavailable judgements. Speed uses receipt of the successful submission. The Elder opens Ember's parcel, then Juniper's. The active avatar reacts and gold flies to its side. The hoards update only after the second verdict. Unity and WebGL animate the same characters and props. Browser sound starts off and can be enabled independently. Reduced motion and a fallback portrait keep the game readable without animation. A late client can skip a pose and still recover the same bank.

**How real objects appear.** The left preview in PICO shows the exact crop from the PC source. The space in the middle of the hunt stays open for passthrough. For a real submission the model supplies a restricted object and colour reading, or observations about the outline. The corresponding enamel charm stands in for the item. A free tip can earn wand points without claiming the object is a magical quill. Choosing an inventory item directly instead displays its authored 3D model.

In ordinary camera mode a dim-centre warning suggests more even light. It can also appear for a dark object. It never changes the image or grade. The PC panel shows the colour or shape reading and score after both reveals. A partial match lists the main colour and the requested colour.

The [PC relay](../Host/duel.py) keeps the seat key off the headset and communicates with [Unity](../Assets/OfferingLink.cs) over the dedicated ADB loopback forward. The ROOM1 handshake selects room mode separately from HUNT1. Each update carries a bounded JSON snapshot, an optional RGB frame and a phase-checked button. Unity replies with the local phase, action, revealed flags, round and authoritative balances. Only a confirm action includes the retained RGB square. No image or model text is saved by the relay. Losing the controller ends this Unity seat. The browser's refresh support does not provide Unity seat recovery.

## Two browser tabs

1. Double-click [Play Two Dragons.cmd](<../Play Two Dragons.cmd>) and keep its console open. Visit [the lobby](http://127.0.0.1:38496/) in a browser. If the console is already running, just open the lobby.
2. Choose **Start a festival**, then **Open second seat** and **Join**. Alternatively open a fresh tab at the same address and enter the code. Duplicating a tab may copy the original player's session.
3. Select **Ready up** in both tabs. The first hunt asks for red. Click **Ruby apple** in one tab and **Sapphire mug** in the other. The mug's red band earns partial credit. A practice treasure locks immediately and uses a fixed grade table. A pass ends that player's turn.
4. Watch the offerings reveal in order. Check both gold totals and the match and speed components. Reload one tab to resume that seat. Select **Next round** in both tabs to continue to the shield, blue and wand. Both players must agree before the final balances reset. Use **Leave room** to forget the seat in that tab. Create a new room to replace a departed player.
5. Press Ctrl+C in the host console to end the session and unload Qwen. No match database is created.

**Optional camera.** Wait for “Local Qwen ready”. Use a regular Windows browser with the desired default webcam. Select **Use camera**, allow access if desired, centre one safe object and **Freeze square**. The live preview stays in the browser. Freeze stops the camera. **Discard** clears the still. **Offer it** sends that one 384 × 384 square to this PC. The other seat receives a charm, restricted label, grade and points. Camera availability in the in-app browser and the PS3 Eye path through the browser need a real test. Use one camera client at a time. Neither sample selection nor joining accesses the camera.

## Boundaries

The host listens only on IPv4 loopback. The code joins seats on the same host, it cannot find this computer over the internet. No router, firewall or account changes are needed. There is no public relay. Separate homes require a private authenticated transport and explicit consent for sending a confirmed still to the host PC. Keep remote testing sample-only until that decision. Do not expose this development endpoint publicly. Rooms are ephemeral, with a 16-room cap and 30 minutes of inactivity before cleanup on the next request. Reload preserves a seat using tab session storage. Closing the tab can lose it.

The service accepts a complete offer up to and including the 30 s deadline. Upload time counts. Judging time does not. A valid submission ID locks a seat once. A retry reopens the seat with a fresh ID if time remains. A missing player times out. The judge has up to 12 seconds from receipt to resolve a pending offering, including queue time. Technical failure gives no gold and is labelled separately. Two reveal intervals precede the bank update, 3.8 s each for the Festival and 2.4 s each for a colour duel. Single-seat ready, room join, sample, pass, photo and reconnect operations are in [Program.cs](Program.cs). The room advances on requests and judge completions. A background tab may skip an animation but receives the same final state. This test allows mixing simulated treasures and real offerings. It is unsuitable for competitive play until those modes are separated.

## Checks

See [M4 verification](../M4_VERIFY.md) for the full Festival, two clients, generated camera, sample-only guest, reload and rematch tests. The following classic checks remain useful.

From this directory with the .NET 10 SDK, run the following in a terminal. No external packages are needed for practice.

```powershell
dotnet build
dotnet bin/Debug/net10.0/Council.dll --check
dotnet bin/Debug/net10.0/Council.dll
```

From a second terminal in this directory run `python -B ../Tests/room.py`. For the generated RGB integration test, use the Windows launcher instead of the last dotnet command and run `python -B ../Tests/room.py --vision`. This requires [local Qwen setup](../Vision.md). The integration test creates a fresh room and never opens a camera. It verifies two different seats, a rejected third join, unauthorized and extra-field requests, sealed offers, duplicate suppression, staged reveal, bank agreement and a second round of passes. The vision test additionally verifies a rejected black frame and a generated red square.

## Unity seat checks

From the Game directory run `dotnet run --project Tests/Checks.csproj` and `python -B Tests/duel_relay.py`. The first tests the seat with a desktop JSON adapter. The second uses synthetic packets. For an actual Android test, start the host with Qwen, wait for it to warm up and ensure the room-enabled app is installed and the dedicated emulator is running. Close the PICO controller first. Run `python -B Tests/duel_device.py` to replace any active Hoard & Seek session with a camera-free two-client test. Add `--browser` to use a manual second seat. Open the printed link, join, ready up and wait for the first offering to seal before selecting the mug.
