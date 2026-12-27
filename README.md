# Hoard & Seek

Two young dragons have 30 seconds to impress an Elder. Find something red, show the Collector a shield for a tiny knight, then see if your rival's choice earns more gold. The four-round **Hoard Festival** alternates colour hunts and playful interpretations of everyday objects.

![Ember and Juniper greet the Treasure Hunter in the desktop room](Game/Art/Proof/entry.png)

## Play

| Mode | Start here | What you need |
|---|---|---|
| Standalone practice | Launch the Android app directly and choose **Play festival**. Juniper takes the other seat. | PICO XR build. No camera input to the judge, model or server. |
| PICO and a browser | Run [Play PICO Duel](<Game/Play PICO Duel.cmd>), **Open browser seat**, **Join**, then **Ready up** on both sides. | [Configured Windows development PC](Game/Room/README.md#pico-emulator-and-browser), PICO OS 6 emulator and local Qwen. Generated samples are the default. |
| Two browser tabs | [Run the room](Game/Room/README.md#two-browser-tabs) and select **Start a festival**, **Open second seat**, **Join**. | .NET 10 and a browser. Sample treasures work without the model. |

In the PC-assisted game, hold a safe item within reach and check the private square. Only **Offer it** submits the crop for local judgement. The other dragon sees a small 3D charm, an approved label and the ruling. Practice players can choose modelled treasures directly. The game does not reconstruct a 3D copy of your object.

## Build and verify

- [Unity project and Android build](Game/README.md) · Unity 6000.6.12f1, PICO XR 6.3.2, Android ARM64. The [Appraisal scene](Game/Assets/Scenes/Appraisal.unity) hosts both modes.
- [Festival verification](Game/M4_VERIFY.md) · test environments, evidence and remaining limitations. Physical headset capture and play across separate homes are open.
- [Design and playtest record](GAME_DESIGN.md) · the council, scoring, [character references](<Concept Art/>), and development decisions.
- [Judge comparison](Game/Vision.md) and [camera probe](CameraProbe/) · earlier experiments, separate from the game.

Keep camera frames, credentials, model weights and local build outputs outside source control. The cast and props are generated from [project artwork](Game/Art/). [Bree Serif](Game/Assets/Resources/BreeSerif-OFL.txt) is included under the SIL Open Font License. Third-party packages retain their own terms.
