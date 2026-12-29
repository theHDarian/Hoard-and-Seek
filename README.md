# Hoard & Seek

Two young dragons have 30 seconds to impress an Elder. Find something red, show the Collector a shield for a tiny knight, then see if your rival's choice earns more gold. The four-round **Hoard Festival** alternates colour hunts and playful interpretations of everyday objects.

![Ember and Juniper greet the Treasure Hunter in the desktop room](Game/Art/Proof/entry.png)

## Play

| Mode | Start here | What you need |
|---|---|---|
| Riddle lab | [Play Riddle Lab](<Game/Play Riddle Lab.cmd>) to compare six solutions and separately test a receipt as a bookmark. [Controls](Game/README.md#riddle-lab) | Windows, local Qwen and drawings or the PS3 Eye. No emulator required. |
| Council Laboratory | [Play Council Lab](<Game/Play Council Lab.cmd>) to try an Appeal, Great Defence and Royal Commission with the same find. [Five-minute playtest](Game/README.md#council-laboratory) | Windows, local Qwen and a keyboard. Use a sample or the PS3 Eye. Optional local audience window and PICO emulator. |
| Six-request judging lab | [Play Judging Lab](<Game/Play Judging Lab.cmd>) to compare a single find for six miniature guests. [Controls](Game/README.md#judging-lab) | Windows and local Qwen. Use generated samples or the PS3 Eye. The PICO emulator displays one guest at a time. |
| Royal Commission | [Enter the Sovereign’s court](<Game/Play Royal Commission.cmd>). Find a crown, banquet vessel or wand and make your case for royal favour. [Controls](Game/README.md#royal-commission) | Configured Windows PC, PICO emulator, PS3 Eye, keyboard and local Qwen. Juniper is scripted. |
| Interpretation | [Play Interpretation](<Game/Play Interpretation.cmd>) for six miniature guests, magical transformations and occasional Defence. [Play Tiny Knight](<Game/Play Tiny Knight.cmd>) starts with the shield. [Controls](Game/README.md#interpretation-tour) | Configured Windows PC, PICO emulator, PS3 Eye, keyboard and local Qwen. Juniper is scripted. |
| Appraisal playtest | [Play Appraisal](<Game/Play Appraisal.cmd>) and choose a colour, shape or pair. [Controls](Game/README.md#appraisal--colour-and-shape-hunts) | Configured Windows PC, PICO emulator, PS3 Eye and local Qwen. Juniper is scripted. |
| Standalone practice | Launch the Android app directly and choose **Play festival**. Juniper takes the other seat. | PICO XR build. No camera input to the judge, model or server. |
| PICO and a browser | Run [Play PICO Duel](<Game/Play PICO Duel.cmd>), **Open browser seat**, **Join**, then **Ready up** on both sides. | [Configured Windows development PC](Game/Room/README.md#pico-emulator-and-browser), PICO OS 6 emulator and local Qwen. Generated samples are the default. |
| Two browser tabs | [Run the room](Game/Room/README.md#two-browser-tabs) and select **Start a festival**, **Open second seat**, **Join**. | .NET 10 and a browser. Sample treasures work without the model. |

In Appraisal, Interpretation and Royal Commission, **Offer** opens the Eye and **Confirm** submits the reviewed square for local judgement. Your cutout can appear on Ember's podium. In PICO Duel, **Offer it** submits the crop and the other dragon sees a small 3D charm, an approved label and the ruling. Practice players can choose modelled treasures directly. The game does not reconstruct a 3D copy of your object.

## Build and verify

- [Unity project and Android build](Game/README.md) · Unity 6000.6.12f1, PICO XR 6.3.2, Android ARM64. The [Hunts scene](Game/Assets/Scenes/Colours.unity) hosts Appraisal, Interpretation and Royal Commission. [Festival](Game/Assets/Scenes/Appraisal.unity) hosts practice and PICO Duel.
- [Festival verification](Game/M4_VERIFY.md) · test environments, evidence and remaining limitations. Physical headset capture and play across separate homes are open.
- [Design and playtest record](GAME_DESIGN.md) · the council, scoring, [character references](<Concept Art/>), and development decisions.
- [Judge comparison](Game/Vision.md) and [camera probe](CameraProbe/) · earlier experiments, separate from the game.

Keep camera frames, credentials, model weights and local build outputs outside source control. The cast and props are generated from [project artwork](Game/Art/). [Bree Serif](Game/Assets/Resources/BreeSerif-OFL.txt) is included under the SIL Open Font License. Third-party packages retain their own terms.
