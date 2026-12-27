# M4 verification · Hoard Festival 0.4.0

**27 December 2026 · Windows · Technical checkpoint.** The creator likes the models and animation and wants to revisit the game design. The [design record](../GAME_DESIGN.md#m4-festival-prototype) distinguishes the current build from the intended experience.

## What ran

| Environment | Evidence | Limits |
|---|---|---|
| Unity 6000.6.12f1 Editor, Android project | Inspected normal, angled and close views. Ran an inventory reveal and a simulated observation. Checked the breeze playing, all four audio sources muting and payout playback after restoring gain. Final refresh showed zero errors and warnings. | Editor observations, no headset audio or physical placement check. |
| Android ARM64, PICO XR 6.3.2, PICO OS 6.3.1 emulator | Direct launch showed the council in the simulated living room. Keyboard interaction reached the apple review and the Collector's shield hunt. A bangle earned Partial and 48 gold while Juniper stayed sealed. | This is camera-free practice against a scripted opponent. No live object recognition is involved. |
| Installed Android app and Edge, one Windows PC | [Automated match](Tests/festival_device.py) used generated squares, confirmed through Unity, local Qwen3-VL 4B and an isolated [browser opponent](Tests/festival_friend.cjs). Unity rejected a dark view before submission, allowed a retake, and received the exact reviewed bytes even when a different frame arrived. Both clients saw the same cumulative scores. | Uses the local controller and emulator. No native camera, real webcam, physical hand test or connection across homes. |
| Edge with two isolated seats | Desktop 1366 × 768 and emulated phone viewport 390 × 844 finished four rounds and a rematch. Also exercised reduced motion and fallback portraits. Simulated camera denial left samples usable. Discarding a generated green crop sent nothing. Confirming a red crop sent one 442,368-byte RGB square and led to a colour charm. | The camera source was a canvas stream. The phone viewport ran on desktop Edge. |
| Local logic and service | 45 game and seat checks, 42 room checks, 9 relay tests and 6 transport tests passed. Generated service matches passed in ordinary and sample-only mode. | Rule and transport coverage cannot measure the accuracy or appeal of the game with everyday objects. |

### PICO and Edge observations

| Request | Generated Unity input | Browser choice | Ember bank | Juniper bank |
|---|---|---|---:|---:|
| Red | Red square | Sapphire mug | 97 | 56 |
| Tiny knight's shield | Paddle | Bangle | 193 | 111 |
| Blue | Blue square | Golden crown | 292 | 111 |
| Fairy's wand | Upright rod | Mirror | 391 | 168 |

The browser checked that the first sealed offering had no visible score. The game showed each player in order while balances stayed unchanged. Edge reloaded during the second round's reveal. Both seats agreed on all four payouts. A rematch began with green and zeroed balances after both votes. A separate run with the sample-only guest port reproduced the same four balances and rematch. In that run the room reconstructed generated inputs from indices. Speed gold depends on timing, so the exact numbers can vary.

The installed app also passed [the solo regression](Tests/on_device.py) with 81 generated crops. Stale and dark frames, retake, match, miss, pass and replay behaved as expected. Median round trip was 37 ms and the slowest was 169 ms, excluding camera and display. In the [classic colour duel](Tests/duel_device.py), the emulator and an HTTP seat agreed on 97 and 57 gold. A second round of passes left both totals intact.

The [earlier creator trials](../GAME_DESIGN.md#collector-study) used real objects and a PS3 Eye in a separate study. The room retains the known colour limitations in poor light. Native headset image access, separate homes, recognition of emotions without captions (T08) and creative fit are still open.

## What the artwork represents

[Practice apple](Art/Proof/sample-reveal.png) · [Generated ring in the framing view](Art/Proof/shield-hunt.png) · [Shape charm at reveal](Art/Proof/shape-charm.png) · [Browser entry](Art/Proof/entry.png)

The first three images are Unity Editor views. Black shows where the simulated environment is absent in the Editor. The last image is from a browser. The charm example uses a simulated observation. No player imagery is included. The external camera preview sits beside an open sightline. The preview is not spatially registered to the player's hand.

The original [cast and props](Art/forge.py) share a mesh and clip file across Unity and WebGL. Individual poses, a book, a loupe, sealed parcels and coin motion communicate the ceremony. Practice items are authored 3D assets. Confirmed photos yield restricted labels and a matching symbol. The game performs no 3D scanning. [Bree Serif](Assets/Resources/BreeSerif-OFL.txt) is by TypeTogether. Breeze, wings, parcel and treasure cues are original Sound-generated effects edited for this build. Unity uses [spatial audio](https://docs.unity3d.com/6000.6/Documentation/ScriptReference/AudioSource-spatialBlend.html) for the court and a local button sound.

### Visual review

Subjective developer assessment from the recorded views. Keep character readability separate from approval of the interaction design.

- **Palette discipline** 5/5 — rose and jade distinguish the two seats, with gold for rewards.
- **Style uniformity** 4/5 — both renderers use the same cast. Fallback portraits lose motion.
- **Lighting depth** 4/5 — shaded forms and pedestal shadows read well. The real room does not light the models.
- **Silhouette** 4/5 — horns and Elder props stand apart. Smaller expressions still need a headset check.
- **UI intentionality** 4/5 — the preview and request flank an open centre. The ceremony panel occupies a large part of the view.
- **Feedback visibility** 4/5 — parcels, poses and awards show the sequence. A slow or backgrounded client may miss an animation.

## Build record

Unity CLI 1.4.0 ran `unity build <project> --editor-path <editor> --target Android --execute-method HoardBuild.Build --output <apk> --android-export-type apk --no-tail --log-file <log> --timeout 4200 --allow-dirty-build --format json`. Paths and local screenshot locations are in [Local environment](../GAME_DESIGN.md#local-environment).

- Build started at 11:53:58 UTC. The new APK was written at 12:07:21 UTC. Unity exited 0 and reported success. No Gradle recovery step was needed.
- Package `com.hoardseek.appraisal`, version 0.4.0 (4), ARM64, minimum SDK 29, target 36. Android signature scheme v2 verified. File size 51,316,065 bytes.
- SHA-256 `33FE9EE02F01B87732836A7BA66C365956A359D1CF3AC3BED0DEC59D22155078`.
- Installed with replacement and verified version code 4 on `emulator-5554`. Current-view PNG captures via PICO CLI's ADB route were 2160 × 2158. Entry and shield reveal had sampled mean intensities of 107.93 and 107.96 on a 0–255 scale. Both showed complete scenes on visual inspection.

## Repeating the checks

From this directory, use .NET 10 and Python 3. Run tests sequentially. The browser tests expect an installed Edge and resolvable Playwright Core (tested with 1.55.1). The generated vision tests require the configured [local model](Vision.md). Stop other room hosts first. The device tests replace the current Hoard & Seek session on the dedicated emulator and close it afterwards.

```powershell
dotnet run --project Tests/Checks.csproj
dotnet build Room/Council.csproj
dotnet Room/bin/Debug/net10.0/Council.dll --check
python -B Tests/duel_relay.py
python -B Tests/transport.py
python -B Tests/festival.py --vision
python -B Tests/festival.py --vision --practice
node Tests/festival_browser.cjs
node Tests/festival_browser.cjs --mobile
node Tests/festival_browser.cjs --flat --reduced-motion
node Tests/festival_browser.cjs --simulated-camera
python -B Tests/festival_device.py
python -B Tests/festival_device.py --practice
```
