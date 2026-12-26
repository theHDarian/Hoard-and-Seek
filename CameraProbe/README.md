# V01 local camera diagnostic

The Unity scene displays the source name, pixel dimensions and a count of uploaded frames. The counter verifies delivery to a Unity texture. A person must still verify that the content is live, upright, responsive and usable.

## Repeat the PC bridge test

With the bridge-enabled APK installed and the dedicated PICO emulator running, use PowerShell at the repository root.

```powershell
python -B .\CameraProbe\bridge.py --seconds 90
```

If the emulator is closed, start it first and wait for the PICO home environment.

```powershell
. D:\SpaceProgram\Enter-SpaceProgram.ps1
& $p emulator start --avd SpaceProgramCupToss_631
```

The bridge expects the existing Windows setup, the dedicated emulator at `emulator-5554`, PSCam4Win and the previously installed FFmpeg binary. A normal launcher start selects the native path. The Python command launches the bridge explicitly. Leave the usual saved emulator camera settings alone for the bridge.

1. Python verifies the AVD identity and creates an ephemeral ADB forward to guest loopback port 38491.
2. Unity listens on loopback and returns a per-launch identifier. Python starts FFmpeg only after matching that identifier.
3. FFmpeg captures from the Windows PS3 Eye device with audio disabled. Python streams packed 640 × 480 RGB frames at a target of 8 fps. Unity acknowledges each texture upload. No cloud endpoint, image file or persistent camera service is involved.
4. Move a brightly coloured object across the frame, swap objects and cover the lens. Check orientation and delay. Focus the emulator while checking hand tracking. A live frame counter alone cannot prove that the image changes.
5. The timer, disconnect or Ctrl+C ends capture. The script removes its own ADB forward and stops the test app. The Unity app uses a loopback socket, so Android network permission is present. The bridge does not require guest camera permission.

## Rebuild on this workstation

The working project is on D: and contains its own XR settings, sample scene and assets. The files here are an overlay for that project. Keep the separate Cup Toss project unchanged.

```powershell
. D:\SpaceProgram\Enter-SpaceProgram.ps1
$probe = 'D:\SpaceProgram\Projects\HoardCameraProbe'
Copy-Item .\CameraProbe\CameraProbe.cs "$probe\Assets\CameraProbe.cs"
Copy-Item .\CameraProbe\Editor\ProbeBuild.cs "$probe\Assets\Editor\ProbeBuild.cs"
$job = Start-Process $editor -WindowStyle Hidden -PassThru -Wait -ArgumentList "-batchmode -quit -buildTarget Android -projectPath $probe -executeMethod ProbeBuild.Build -logFile D:\SpaceProgram\Evidence\probe-rebuild.log"
if ($job.ExitCode) { throw 'Check probe-rebuild.log' }
& $p app install D:\SpaceProgram\Builds\HoardCameraProbe.apk --device emulator-5554 --replace
```

## Native path

Opening Hoard Camera Probe directly selects `PXR_CameraImage`. Watch `V01` messages from the app in ADB logcat for negotiated settings, begin-capture result and frame counts. The first build stalled in the runtime's begin-capture call. To stop an unresponsive diagnostic, run `adb -s emulator-5554 shell am force-stop com.hoardseek.probe` after loading the environment above.

The separate [Android control](AndroidControl/Preview.java) tested the front camera independently of Unity. It was packaged for ARM64 to match the PICO spatial library and removed after testing. Neither control nor bridge verifies physical headset camera support.
