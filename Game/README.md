# Hoard & Seek · Solo Appraisal

**M3 preview** · [Play the two-seat room](Room/README.md) with the PICO emulator and a browser, or two browser tabs. Direct APK launch keeps solo practice.

A short colour hunt with the Treasure Hunter for the PICO OS 6 Unity track. This project is independent of Cup Toss and the V01 probe. See the [design document](../GAME_DESIGN.md) for the council and planned game modes.

For the separate Windows experiment comparing Revised Qwen, Hybrid and this build on the same PS3 Eye offering, see [Local judge comparison](Vision.md).

## Try the Collector

Run [Try the Collector.cmd](<Try the Collector.cmd>) on the Windows machine with [local Qwen](Vision.md). Close other judge hosts first to free GPU memory. No emulator or camera is required for the three samples. Choose **Paddle** and then **Ask the Collector**. Compare the two verdicts and the observations beneath them. Try **Ring** or **Upright Rod** to see how the same two briefs reward different shapes.

For real objects choose **Start PS3 Eye**, hold one safe item against a plain background and **Freeze square**. The camera stops. Confirm with **Ask the Collector** or choose **Clear**. The picture stays with both results until cleared, replaced or closed. The live camera and unconfirmed review each time out after 60 seconds. The study closes after 30 minutes without a button click. It never awards gold or shares a frame with the room.

From this folder use `python -B Tests/interpretation.py` for the rules and simulated panel checks. Add `--vision` to evaluate nine generated controls on the local model. The [design notes](../GAME_DESIGN.md#collector-study) describe the proposed rules and limitations.

## Play here on Windows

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

**Practice without a camera.** Launch the installed app directly inside PICO. It labels the synthetic gem and allows swapping its colour during the hunt. The same scoring and clock apply. This mode never starts the Windows camera bridge.

**If you cannot see the camera**, check the label below the square in PICO. **TEST / SYNTHETIC** is the [automated test](Preview.png). **PRACTICE / SAMPLE GEM** is the built-in practice mode. For either, use the PC launcher above. In live mode the camera stays off until **Start hunt**. If the PC panel reports a camera error, close other apps using the PS3 Eye and pass, then play again. The panel stops showing stale frames after 450 ms. The PC and emulator can display slightly different moments during motion. Only the frozen PICO image is judged.

## What F actually judges

The app uses a small three-nearest-neighbours classifier on brightness-normalized RGB swatches. The fixed labels include red, green, yellow, blue and other. Neutral and very dark pixels cannot earn colour credit. The game samples every fourth pixel in both directions and weights the middle half of the frame three times as much as the edges. The percentage shown is weighted colour coverage, not model confidence.

- At least 42% awards 80 match points. From 12% up to 42% awards 40. Below 12% awards zero.
- Any positive match earns up to 20 additional points for remaining time. The game rounds once and awards only once.
- The classifier sees colour, including background and fingers. It cannot verify object identity, count, shape or material. The thresholds and swatches are provisional. The Elder uses authored reactions. There is no cloud vision, generative dialogue or multiplayer here.

## Capture and privacy

The [controller](Host/play.py) runs locally with the existing Python, FFmpeg and Android SDK. During a hunt FFmpeg requests a 12 fps output from the PS3 Eye, scales to 640 × 480 and passes only the central 384 × 384 RGB square through a temporary loopback ADB forward. Unity displays the same square without reversing the stored rows. The age check uses the time since Windows received the crop plus Unity payload transfer time, not a measured sensor timestamp. The controller drops old frames rather than queuing video.

The controller stops its capture process outside Hunt, including during Review. The player may resume capture by retaking. Neither program saves or uploads the pictures. Unity clears the retained crop on confirm, pass or expiry. The emulator's own hand-tracking service may operate the webcam independently. The PICO native camera API is not used here.

## Development

The Unity project root is this folder. Open the **Appraisal** scene in Unity 6000.6.12f1 for Android. The packaged version uses PICO XR 6.3.2, ARM64 and video see-through. The illustrated Elder uses three poses on a spatial stand. No rigged 3D character is included.

### Local environment

The [machine paths](../GAME_DESIGN.md#local-environment) identify the working build copy, SDKs and saved device. Keep this repository in sync with that build copy. The launcher uses the existing tools, the SpaceProgramCupToss_631 AVD on emulator-5554 and the PSCam4Win device name. It prefers the verified SSD copy of PICO 6.3.1 for cold starts and reuses a running instance. To revert, close the emulator and run `$env:HOARD_USE_ORIGINAL_SDK='1'` in PowerShell before launching from that shell. Both copies share the same device data. Only start one at a time. The launcher installs the local APK only if `com.hoardseek.appraisal` is absent. For the duel, install the new HoardCouncil.apk explicitly. Replace the old build when testing a new build.

Build in PowerShell from the game project with the editor closed. The build regenerates the Appraisal scene from the sample XR rig and [HoardBuild.cs](Assets/Editor/HoardBuild.cs). Make permanent changes in source.

```powershell
. D:\SpaceProgram\Enter-SpaceProgram.ps1
$apk = 'D:\SpaceProgram\Builds\HoardCouncil.apk'
unity build "$PWD" --target Android --execute-method HoardBuild.Build --output $apk --android-export-type apk --log-file D:\SpaceProgram\Evidence\hoard-rebuild.log --timeout 4200
if ($LASTEXITCODE -eq 0) { & $p app install $apk --device emulator-5554 --replace }
```

The first build reached Gradle but exhausted its 4 GB Java heap during `:launcher:packageRelease`. Unity CLI recorded that failure. The tested APK came from rerunning the generated project with the commands below. Use this only after the current build has reached packaging and dependencies are cached. Run from the same Unity project in the same shell.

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
& $p app install $apk --device emulator-5554 --replace
```

### Tests

From this directory, run the first two commands offline. The third needs the installed APK and running dedicated emulator. It replaces any current Hoard & Seek session with generated test colours and requires no webcam.

```powershell
dotnet run --project Tests\Checks.csproj
python -B Tests\transport.py
python -B Tests\on_device.py --show
```

- [Appraisal.cs](Assets/Appraisal.cs) implements the rules and colour model without Unity dependencies.
- [Hunt.cs](Assets/Hunt.cs) connects input, capture and scene lifecycle. [OfferingLink.cs](Assets/OfferingLink.cs) handles the local frame protocol.
- [Table.cs](Assets/Table.cs) draws the stand, timer, Elder and gold pile. [Art prompt](Art-prompt.md) documents the image generation.
