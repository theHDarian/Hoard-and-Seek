# Hoard & Seek

## Appraisal · colour and shape hunts

Run [Play Appraisal.cmd](<Play Appraisal.cmd>) on the development PC. Leave its small Windows panel open. It starts the PICO emulator if necessary, checks for the separate Appraisal APK and warms up [local Qwen](Vision.md). Opening the APK directly leaves it waiting for the launcher. Use the panel buttons or give the panel keyboard focus. No tracked hand is required.

1. **Red and round** is selected when the panel opens. Press **Space** to begin, or pick any of the 14 requests under **Next hunt**. The Treasure Hunter names a colour, a shape or both. The 30 seconds start after Juniper leaves. Find something within comfortable reach.
2. **Offer** with Space to open the PS3 Eye. Centre one object in the square under even light. Press Space to **Capture**. The Eye stops and the frozen square appears in PICO. Press **X** to retake or **Space** to confirm before time runs out. The speed bonus uses capture time. The original clock continues during review.
3. Leave **Show my cutout on the podium** checked to display the actual find beside Ember. Keep the object centred with a little space around its edges. **Confirm** sends the reviewed square to the local judge and, if enabled, the cutout model. If the judge needs another view, choose **Retry Eye** while time remains. Watch for the Hunter's acknowledgement before setting the item down. **P** passes during the hunt, framing or review. **R** places the cast in front of you.
4. Watch Juniper return with a model that gives way to a prepared cutout. The podium follows the reunion. Ember is you. The Hunter explains each find and shows match and speed gold. **Auto** cycles red, blue, green, yellow, round, rectangular, then each colour paired with round and rectangular. A manual choice lasts one hunt. Auto continues from that choice and your totals last until you close the panel.

**Combined hunts.** The Elder scores colour and shape independently for each dragon. A strong match earns 40, a partial match earns 20 and a miss earns 0 for each attribute. The single speed bonus is worth up to 20 when either earns credit. The panel keeps your two marks visible at totals. Single requests still pay up to 80 for one attribute.

Try the same red bottle cap on **Red and round**, then **Red and rectangular**, then **Blue and round**. Check whether the points follow the attribute that matched. Both checks use the same reviewed square. If either needs a clearer view, retry the whole offering on the original clock.

For shapes, show the whole outer edge against a contrasting background. Try a cap face-on, then a book or square coaster. A ring can count as round. Squares count as rectangles. An oval or a box with very rounded corners can earn partial credit. A circle printed on a card still leaves a rectangular outline. See the [proposed shape rules](../GAME_DESIGN.md#outline-boundaries).

The external Eye supplies a central 384 × 384 preview on this PC and its emulator. No photo files are written. SlimSAM runs locally in parallel with the judge. Ember's gold-edged cutout lasts through the totals and clears on the next hunt. A disabled, missing, rejected or late mask leaves the colour token and scoring intact. Fingers, background and clear surfaces can still confuse the mask. A cutout is not a privacy filter.

The scripted rival receives no imagery. Its four cutouts are synthetic. The voice lines are original AI-generated performances. This playtest covers one local player and one scripted dragon. Physical headset capture, live friend imagery and hand tracking remain open.

If the Eye is busy, close the other camera application, choose **Back** and then **Offer**. Closing the Windows panel ends this game session and its local judge. Reopen the launcher for a fresh session.

## Tiny Knight · briefing and hunt

For reliable emulator input, click **Begin / Found it / Replay** in the small Windows panel or press **Space** with that panel focused. Pinch input is still unverified.

Open **Hoard & Seek - Tiny Knight** in the emulator or use [Play Tiny Knight.cmd](<Play Tiny Knight.cmd>) for the Windows controls. This is a separate rehearsal. The Collector and a scripted Juniper are in the simulated living room. Wait for both dragons, then pinch or press Space. Watch the book when the Collector describes the knight.

When Juniper disappears, look around for something within reach that could protect the knight. You have 30 seconds. Pinch or press Space when you spot something. This ends the rehearsal without capturing anything. Do it again to replay. **R** places the dragons in front of you and **X** returns to the gathering. The Windows controls send the same actions if the emulator intercepts keys.

This build uses the emulator's room view. It does not start the PC camera bridge, judge a find, connect to friends or award gold. See the [Appraisal playtest](../GAME_DESIGN.md#appraisal-playtest) for the later steps.

## The Hoard Festival

In the PICO OS 6 Unity game, Ember and Juniper hunt for something red, a tiny knight's shield, something blue and a fairy's wand. F, the Treasure Hunter, judges colour. D, the Collector, cares about shape. The two Elders share a table, a clock and a sense of humour.

![An inventory apple earns a leap of delight in standalone practice in Unity](Art/Proof/sample-reveal.png)

## Four rounds in PICO

**Play without a server.** Launch the installed app directly. Choose **Play festival** and face a scripted Juniper. During a hunt, **Swap** cycles four modelled treasures. **Choose** freezes your choice. **Change** goes back, **Offer it** seals it and **Pass** skips the hunt. The Elder reveals each dragon in turn. Select **Next round** three times, then **Rematch**. **Solo gems** switches to the earlier colour practice from the lobby or results screen. No live camera judging or PC connection is used in this mode.

**Play with a friend on this PC.** Start [Play PICO Duel.cmd](<Play PICO Duel.cmd>) for the [PICO and browser match](Room/README.md#pico-emulator-and-browser). For two browser tabs see the [browser instructions](Room/README.md#two-browser-tabs). For the previous colour-only duel use [Play Colour Duel.cmd](<Play Colour Duel.cmd>). Camera-assisted play requires [local Qwen](Vision.md).

**Present a real item.** The headset view leaves the middle of the hunt open. The preview on the left comes from the PC camera or a generated sample. The card on the right gives the request and time. Pick **Use PS3 Eye next hunt** before readying up. Use **Capture** to freeze the square, **Retake** to try again, **Offer it** to submit once. The local judge sees only the confirmed image. Your friend sees a label and a colour or shape charm at reveal. The modelled practice treasures are authored props. No live object is scanned into a mesh.

**Controls.** Aim at a table button and make a fresh pinch. The room also has a Windows control panel for when your hands are occupied. On a keyboard delivered to the Unity player, Space or Enter activates the primary action, X or Backspace the secondary, C the third and R recentres the table. In the room, sample selection is on the PC panel. The emulator can intercept keys. Use the visible buttons if needed.

The [M4 verification record](M4_VERIFY.md) separates tests with generated input, the creator's earlier live trials and outstanding hardware checks. [Design](../GAME_DESIGN.md) records the decisions. The [comparison panel](Vision.md) tests colour judgements separately.

## Try the Collector

Run [Try the Collector.cmd](<Try the Collector.cmd>) on the Windows machine with [local Qwen](Vision.md). Close other judge hosts first to free GPU memory. No emulator or camera is required for the three samples. Choose **Paddle** and then **Ask the Collector**. Compare the two verdicts and the observations beneath them. Try **Ring** or **Upright Rod** to see how the same two briefs reward different shapes.

For real objects choose **Start PS3 Eye**, hold one safe item against a plain background and **Freeze square**. The camera stops. Confirm with **Ask the Collector** or choose **Clear**. The picture stays with both results until cleared, replaced or closed. The live camera and unconfirmed review each time out after 60 seconds. The study closes after 30 minutes without a button click. It never awards gold or shares a frame with the room.

From this folder use `python -B Tests/interpretation.py` for the rules and simulated panel checks. Add `--vision` to evaluate nine generated controls on the local model. The [design notes](../GAME_DESIGN.md#collector-study) describe the proposed rules and limitations.

## Earlier solo Appraisal on Windows

1. Double-click [Play Hoard and Seek.cmd](<Play Hoard and Seek.cmd>). It starts the dedicated PICO emulator if needed, checks the guest identity and opens a small PC controller. Let PICO finish starting. Keep that controller open.
2. Have something red within reach. **Start hunt** gives you 30 seconds. Stay in a safe spot. No running or sharp, hot or fragile props.
3. Check **PS3 Eye • Live preview • Local only** on the PC panel. Fill the square with the colour. Use **Capture** and hold still for one second. When the panel says **Captured**, inspect the exact frozen still in PICO. The gold corner marks sit outside the judged square. A late or dark frame may require another attempt.
4. Choose **Offer it** to score, or **Retake** to return to the original timer. The freeze lasts up to 15 seconds. If it expires, the game returns to the hunt if time remains. The speed bonus uses capture time.
5. **Play again** cycles red, blue, green and yellow. Gold persists for this session. Close the PC controller to end the session. The emulator itself may stay open.

| PC control | Effect |
|---|---|
| Space | Start, capture, confirm or replay |
| X | Cancel the countdown, pass a hunt or retake a still |
| R | Centre the stand in front of you |

Use shortcuts while the PC control window has focus. The floating buttons also accept a hand ray and a fresh pinch. If an object hides your fingers, use the PC controls. A 30-minute timeout limits the controller session. The game is local. No account or model key is needed.

**Solo practice without a camera.** Launch the installed app directly inside PICO and choose **Solo gems**. It labels the synthetic gem and allows swapping its colour during the hunt. The same scoring and clock apply. This mode never starts the Windows camera bridge.

**If you cannot see the camera**, check the label below the square in PICO. **TEST / SYNTHETIC** is the [automated test](Preview.png). **PRACTICE / SAMPLE GEM** is the built-in practice mode. For either, use the PC launcher above. In live mode the camera stays off until **Start hunt**. If the PC panel reports a camera error, close other apps using the PS3 Eye and pass, then play again. The panel stops showing stale frames after 450 ms. The PC and emulator can display slightly different moments during motion. Only the frozen PICO image is judged.

## Earlier solo colour rules

Only the original solo mode uses a small three-nearest-neighbours classifier on brightness-normalized RGB swatches. The fixed labels include red, green, yellow, blue and other. Neutral and very dark pixels cannot earn colour credit. The game samples every fourth pixel in both directions and weights the middle half of the frame three times as much as the edges. The percentage shown is weighted colour coverage, not model confidence.

- At least 42% awards 80 match points. From 12% up to 42% awards 40. Below 12% awards zero.
- Any positive match earns up to 20 additional points for remaining time. The game rounds once and awards only once.
- The classifier sees colour, including background and fingers. It cannot verify object identity, count, shape or material. The thresholds and swatches are provisional. The Elder uses authored reactions. There is no cloud vision, generative dialogue or multiplayer here.

## Capture and privacy

The [controller](Host/play.py) runs locally with the existing Python, FFmpeg and Android SDK. During a hunt FFmpeg requests a 12 fps output from the PS3 Eye, scales to 640 × 480 and passes only the central 384 × 384 RGB square through a temporary loopback ADB forward. Unity displays the same square without reversing the stored rows. The age check uses the time since Windows received the crop plus Unity payload transfer time, not a measured sensor timestamp. The controller drops old frames rather than queuing video.

The controller stops its capture process outside Hunt, including during Review. The player may resume capture by retaking. Neither program saves or uploads the pictures. Unity clears the retained crop on confirm, pass or expiry. The emulator's own hand-tracking service may operate the webcam independently. The PICO native camera API is not used here.

## Development

The Unity project root is this folder. Open the **Appraisal** scene in Unity 6000.6.12f1 for Android. The packaged version uses PICO XR 6.3.2, ARM64 and video see-through. The [Festival stage](Assets/Stage.cs) uses four original skinned characters, authored animation clips and 3D props. [Rebuild the shared cast](Art/forge.py) from this directory with `python -B Art/forge.py` and refresh Unity after changing the generator. The room serves that same binary to WebGL. Legacy solo mode retains its illustrated Elder.

### Local environment

The [machine paths](../GAME_DESIGN.md#local-environment) identify the working build copy, SDKs and saved device. Keep this repository in sync with that build copy. The launcher uses the existing tools, the SpaceProgramCupToss_631 AVD on emulator-5554 and the PSCam4Win device name. It prefers the verified SSD copy of PICO 6.3.1 for cold starts and reuses a running instance. To revert, close the emulator and run `$env:HOARD_USE_ORIGINAL_SDK='1'` in PowerShell before launching from that shell. Both copies share the same device data. Only start one at a time. The Festival launcher installs HoardFestival.apk if `com.hoardseek.appraisal` is absent or older than version code 4. The solo launcher installs its own fallback only when the package is missing. Replace manually to test a new build with the same code.

Build in PowerShell from the game project with the editor closed. The build regenerates the Appraisal scene from the sample XR rig and [HoardBuild.cs](Assets/Editor/HoardBuild.cs). Make permanent changes in source.

For Tiny Knight use the same commands below with `HoardBuild.Briefing` as the entry point, `HoardBriefing.apk` as the output name and a distinct log. That method generates the Briefing scene from the same rig, builds only that scene as `com.hoardseek.briefing` and restores the Festival identity. [ShieldBriefing.cs](Assets/ShieldBriefing.cs) controls the performance and [ErrandCard.cs](Assets/ErrandCard.cs) handles the spatial prompt. Regenerate the extra props separately with `python -B Art/knight.py`.

For the complete visit, use `HoardBuild.Colours`, `HoardColours9.apk` and a distinct log. It builds [Colours.unity](Assets/Scenes/Colours.unity) as `com.hoardseek.colours` and restores Festival settings. [ColourRound](Assets/ColourRound.cs) owns the clock and payout. [ColourVisit](Assets/ColourVisit.cs) stages the gathering, inspection, reunion and podium. [ColourLink](Assets/ColourLink.cs) exchanges GOLD4 messages with [the local controller](Host/colours.py) on guest loopback port 38493. The 0.8.0 launcher requires version code 9 and uses the [Shield Lab environment](../GAME_DESIGN.md#local-environment) if installed.

Run `python -B Tests/colour_transport.py` for offline transport and outline scoring checks. Use the Shield Lab Python for `Tests/colour_cutouts.py`, `Tests/loupe.py` and `Tests/shape_trials.py`. With the panel closed and the updated APK installed, run `Tests/colour_device.py` for red and blue, then `Tests/colour_device.py --shapes` for round and rectangular. Run `Tests/colour_device.py --pairs` for all eight generated combinations followed by four emulator hunts covering both matches, either one alone and neither. These tests use generated inputs, local inference and both cutout settings.

```powershell
$game = (Get-Location).Path
if (!(Test-Path "$game/Assets/Editor/HoardBuild.cs")) { throw 'Open the Hoard & Seek project folder first' }
. D:\SpaceProgram\Enter-SpaceProgram.ps1
$project = $game
Set-Location -LiteralPath $project
$apk = 'D:\SpaceProgram\Builds\HoardFestival.apk'
$editor = 'D:\SpaceProgram\Editor\6000.6.12f1\Editor\Unity.exe'
$log = "D:\SpaceProgram\Evidence\festival-$(Get-Date -Format yyyyMMdd-HHmmss).log"
$start = [DateTime]::UtcNow
unity build $project --editor-path $editor --target Android --execute-method HoardBuild.Build --output $apk --android-export-type apk --no-tail --log-file $log --timeout 4200
if ($LASTEXITCODE -or (Get-Item -LiteralPath $apk).LastWriteTimeUtc -lt $start) { throw 'Check the new build log' }
& "$env:ANDROID_HOME\build-tools\36.0.0\apksigner.bat" verify --verbose $apk
if ($LASTEXITCODE) { throw 'Signature check failed' }
Get-FileHash -LiteralPath $apk
```

Use the Festival launcher for the first install. For a same-version rebuild verify the running AVD and the APK first, then run `& $p app install $apk --device emulator-5554 --replace` against that dedicated emulator.

The first solo build reached Gradle but exhausted its 4 GB Java heap during `:launcher:packageRelease`. Unity CLI recorded that failure. The tested APK came from rerunning the generated project with the commands below. Use this only after the current build has reached packaging and dependencies are cached. Run from the same Unity project in the same shell.

```powershell
$gradle = Join-Path $PWD 'Library\Bee\Android\Prj\IL2CPP\Gradle'
$android = Split-Path $env:ANDROID_HOME
$env:JAVA_HOME = "$android\OpenJDK"
& "$env:JAVA_HOME\bin\java.exe" -classpath "$android\Tools\gradle\lib\gradle-launcher-9.3.1.jar" org.gradle.launcher.GradleMain -p $gradle "-Dorg.gradle.jvmargs=-Xmx6144m -XX:ActiveProcessorCount=3" --max-workers=2 --no-parallel --no-daemon --offline :launcher:assembleRelease
if ($LASTEXITCODE) { throw 'Packaging failed' }
$result = "$gradle\launcher\build\outputs\apk\release\launcher-release.apk"
& "$env:ANDROID_HOME\build-tools\36.0.0\apksigner.bat" verify --verbose $result
if ($LASTEXITCODE) { throw 'Signature check failed' }
Copy-Item -LiteralPath $result -Destination $apk -ErrorAction Stop
```

### Tests

See [M4 verification](M4_VERIFY.md) for current Festival coverage. The following commands exercise the original solo loop.

From this directory, run the first two commands offline. The third needs the installed APK and running dedicated emulator. It replaces any current Hoard & Seek session with generated test colours and requires no webcam.

```powershell
dotnet run --project Tests\Checks.csproj
python -B Tests\transport.py
python -B Tests\on_device.py --show
```

- [Appraisal.cs](Assets/Appraisal.cs) implements the rules and colour model without Unity dependencies.
- [Hunt.cs](Assets/Hunt.cs) connects input, capture and scene lifecycle. [OfferingLink.cs](Assets/OfferingLink.cs) handles the local frame protocol.
- [Table.cs](Assets/Table.cs) draws the stand, timer, Elder and gold pile. [Art prompt](Art-prompt.md) documents the image generation.
