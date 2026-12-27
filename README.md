# Hoard & Seek

**M3 preview** · [Play the two-seat room](Game/Room/README.md) with the PICO emulator and a browser, or two browser tabs. Direct APK launch keeps solo practice.

**M4 study** · [Try the Collector](Game/README.md#try-the-collector) on Windows. See how one offering fares as a shield and a wand. This experiment runs separately from the multiplayer game.

A mixed reality scavenger hunt for the PICO Space Program Unity track. You're a young dragon with 30 seconds to find a treasure. Present it to the Treasure Hunter, inspect the frozen offering and earn gold for the match and your speed.

![A synthetic yellow offering in the PICO OS 6 emulator](Game/Preview.png)

## Play the prototype

Open [Game](Game/) in Unity 6000.6.12f1 with Android build support. The XR scene is [Appraisal](Game/Assets/Scenes/Appraisal.unity). Follow the [build, play and test guide](Game/README.md) for the local setup.

- Opening the installed APK directly starts camera-free practice with a simulated gem.
- The real-object experiment uses a separate Windows controller, a PS3 Eye and a local ADB connection. The launcher currently assumes the developer's tool locations and virtual device name.
- The first playable judges colour coverage locally. Remote multiplayer and physical headset capture are unverified.
- The [local comparison panel](Game/Vision.md) runs Revised Qwen3-VL 4B, Hybrid and the original colour judge against a single reviewed PS3 Eye image on a Windows PC.

## Development

The [design and test record](GAME_DESIGN.md) covers the dragon council, scoring, camera experiments and playtest results. [CameraProbe](CameraProbe/) is the earlier standalone diagnostic. The [concept art](<Concept Art/>) and [illustrated Elder](Game/Art-prompt.md) document character development.

Keep private camera frames, local credentials, model files and build outputs outside the repository. Third-party tools and packages retain their own terms.
