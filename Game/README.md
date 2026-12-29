# Hoard & Seek

## Riddle lab

Open [Play Riddle Lab.cmd](<Play Riddle Lab.cmd>) on the configured Windows PC. Close other local judge panels first to free up graphics memory. The lab uses local Qwen, starts with the Eye off and requires no PICO session. Camera frames stay in memory. No scores enter a hoard.

1. Select any riddle with **1–6** or click its title to read the verse. All six use the same confirmed square.
2. Select **Try sample** for a drawing, or press **Space** to start the PS3 Eye and again to freeze. Show a close-up for a small detail such as a zipper. Freezing stops the Eye.
3. Check the image. Press **Space** to confirm, **X** to retake a camera shot or **C** to clear. The Collector seals the findings. Press **Space** to reveal. If the Collector requests a clearer view, try another angle of the same find or choose **Inspect retry** to see the diagnostic evidence.
4. Check the detected item below the picture before judging the marks. Click each title to see both clues and the basis for the ruling. If the item is wrong, note that separately from a scoring disagreement. Live, review, retry and sealed views expire in one minute. Revealed results clear after three minutes.

| Riddle | Try first | Compare with |
|---|---|---|
| The Toothless Beast | Comb or hairbrush | Fork, toothbrush |
| The Paper Forest | Book or magazine | Box, notebook |
| The Thirsty Servant | Towel and sock | Hair dryer, ruler |
| The Hungry Writer | Pencil and eraser | Ballpoint pen |
| The Two Armies | Zipper close-up | Same bag with the fastening hidden |
| The Little Prisoner | Clothes peg and binder clip | Tweezers |

### Receipt and book

Switch to **Receipt & book**. This clears the previous image and uses a separate inspection. Use a blank paper strip or the blank side of a receipt with private details covered. Keep the same book, distance and lighting. Try the slip alone, the slip on the cover, then the slip between pages with an end protruding. Tilt the book so the camera can see the page edges above and below the strip. Finally try the book alone. Compare **Inserted**, **Not shown** and **Closer look**. Only the third setup should pass. Check a second angle when the two visual checks disagree.

For feedback, report the actual object or arrangement, detected description, verdict and what you expected. No photographs are needed. The [rules and evidence](../GAME_DESIGN.md#riddle-judging-lab) distinguish calibration results from live trials. Run `-B Tests/riddle_checks.py` from Game using the Shield Lab Python for scripted and panel checks. Add `--model` to print observations for drawings only.

## Royal Commission

Close other Hoard & Seek panels and open [Play Royal Commission.cmd](<Play Royal Commission.cmd>). The launcher starts the PICO emulator, checks the Hunts build and loads the local judge. Use the Windows panel for control. Leave **Show my cutout on the podium** checked.

1. Press **Space** to receive the decree. **Auto** starts with the crown, then the vessel and wand. **Next hunt** selects one commission and Auto continues from there.
2. After Juniper leaves you have **45 seconds**. Press **Space** to offer, centre one object with its edges visible, press **Space** to capture and **Space** to confirm. **X** backs out or retakes. **P** passes. **R** recentres the cast. Capture stops the PS3 Eye and fixes your speed mark. Watch for the seal before putting the object down.
3. After the reunion, read the Sovereign's question. The panel shows the physical marks already earned. Type up to 96 characters within 90 seconds. Use a specific feature to solve a problem at court. **Ctrl+Enter** or **Present** publishes the pitch locally. **Decline** keeps the physical award. Watch the Sovereign try your find and Juniper's. Try the reaction buttons during either audience.
4. Watch the proclamation and check that the Sovereign keeps the chosen find through totals. **Space** starts the next decree. Close the panel to stop the game and judge, then close the emulator.

| Commission | Physical marks | Test objects |
|---|---|---|
| Royal crown | Round 20, red or gold 20, emblem 10 | Printed red cap, then a pencil |
| Banquet vessel | Vessel 25, two colours 15, decoration 10 | Patterned mug, then a ring |
| Court wand | Long 20, blue or green 20, distinct tip 10 | Blue pen, then a bottle cap |

**Try the same crown twice.** Start with “It is the finest crown in the kingdom!” Then use a visible detail. For example, “The white circle burns when a courtier lies. At council it will light the whole palace.” Each pitch can earn 15 for imagination and 15 for argument. The physical marks stay locked. A speed bonus of up to 20 is separate. The higher merit out of 80 wins **20 royal favour gold**. Earlier capture breaks ties, then precedence alternates for an exact tie. The court can pay up to 120 per dragon. A pass leaves Juniper the sole claimant.

A plain practical use can earn at most 5 for argument. A clever use should answer this particular commission. Casting a spell without saying what the find contributes risks a dismissal.

Juniper uses prepared objects and pitches. The Windows panel and emulator share only local gameplay. No photos are saved. A missing cutout leaves a representative miniature. The strongest feedback includes the find, marks, wording of the pitch, and whether the Sovereign's choice and performance made sense. See [royal rules and evidence](../GAME_DESIGN.md#royal-commission-ceremony).

## Interpretation tour

Open [Play Interpretation.cmd](<Play Interpretation.cmd>) on the configured PC with other Hoard & Seek panels closed. The launcher starts PICO, checks the Hunts build and warms up the local judge. Keep the **Windows panel** focused for input. Hand tracking is unnecessary. Leave **Show my cutout on the podium** checked.

1. Press **Space** to begin. **Auto** starts with the fairy and advances down the table. **Next hunt** lets you select a guest once, then Auto continues from there. The five new briefings have captions and sound effects. Sir Pip retains his voice briefing.
2. Once Juniper leaves you have **30 seconds**. Find something within reach. Press **Space** to offer, centre the entire object in the PS3 Eye square, press **Space** to capture and **Space** to confirm. **X** backs out or retakes. **P** passes and **R** recentres the cast. Capture stops the camera. Retakes use the original clock. Put the object down once sealed.
3. Look for your find beside Ember. A small magical version should appear for the guest while the real cutout settles beside your dragon. Try the same object for different guests. A missing or disabled cutout leaves the miniature available. A wrong miniature can be reported separately from a wrong verdict.

| Guest | First try | Compare with | Watch for |
|---|---|---|---|
| Fairy’s wand | Pencil | Decorated cap | A spray of sparks or a sputter |
| Mouse’s boat | Cup with the inside visible | Flat card | A steady crossing or a wobble |
| Frog’s crown | Ring | Small book | What happens to the hat during a bow |
| Ants’ bridge | Ruler | Bottle cap | A march across or a queue on one stone |
| Hamster’s bed | Folded sock | Pencil | Settling down or tossing and turning |
| Knight’s shield | Bottle cap | Ring | Cover or a hole through the middle |

**Defence** sometimes follows both verdicts. It is more likely after partial matches and misses, and skips the hunt immediately following a hearing. To exercise it, try a plain compact object for the wand or a flat card for the boat. Even a perfect offering can earn a bonus. Answer in up to **96 characters** within **90 seconds**, then press **Ctrl+Enter** or **Present**. Decline keeps your gold. Watch Juniper answer and try **Laugh**, **Proud**, **Puzzled** or **Sulk**. The base award is up to 80 match and 20 speed. Imagination and argument can each add up to 10. Your totals persist until the panel closes.

Only a submitted defence appears on the local podium. The cutout can contain hand or background fragments. No photos are saved or sent to another player. Stop by closing the panel and then the emulator. Useful feedback includes the guest, item, visible miniature, match mark and whether the Collector’s question made sense.

## Council Laboratory

Open [Play Council Lab.cmd](<Play Council Lab.cmd>) with the other Hoard & Seek panels closed. Give the local judge time to start. The **Windows panel** takes all input. The PICO emulator is a spectator. If prompted for hand tracking, **Don’t allow** works here. To run without the emulator, use `& '.\Play Council Lab.cmd' --pc-only` in PowerShell from the Game folder.

### A five-minute comparison

1. Open **Audience window** and put it beside the panel or on a second screen. Leave **Printed cap** selected, click **Try sample**, then **Confirm**. One inspection covers all 18 requests. Look under the picture to check what the council saw.
2. Choose **Appeal → Mouse’s boat**. Look at the opening mark. Type “It’s the best thing ever.” Check that the audience still sees no draft. Press **Present to council** or **Ctrl+Enter**. Now try “Flip the lid over. The rim keeps pond water out of the mouse’s boat.” Compare the two marks. Each attempt starts from the same opening judgement. An 80 or an unclear view needs no hearing.
3. Choose **Great Defence → Stop the army**. Try “Roll the round cap down the hill like a giant wheel. The toy soldiers will scatter!” Try your own twist. Look at the object, imagination and argument marks separately.
4. Choose **Royal Commission → Royal crown**. Try **Example**, then **Present to council**. Try “This cap is blue.” on the red cap. The three visible requirements should stay fixed even if the story changes. **Court wand** tests whether an excellent pitch can rescue a poor visual match.
5. Under **Appeal**, visit the snail, ladybird, goblin, dragon, pirate and magic door. Compare the first ruling with what you would give each guest. Use **Clear** to remove the picture, drafts, scores and public words together.

For a live comparison choose the request first, then **Start PS3 Eye → Freeze → Confirm**. Keep the entire object in the square. Freeze stops the camera. **Retake** keeps the original clock. A new sample or camera session clears the previous find. Outside the text editor, **Space** advances, **X** retakes and **C** clears. Live and review views expire after one minute. Confirmed finds clear after ten idle minutes. Typing speed never affects the result. Samples have no time bonus.

Use **Example** to fill the editor with a suggestion. Edit it for your find. Only **Present to council** shares the statement, up to 240 characters. The audience sees it in full. PICO cycles through short captions and the match mark. Both displays are local. There is no microphone, remote player or actual hoard payout in this lab. Close the panel to stop the model and companion app. Close the emulator separately when finished.

The most useful feedback is the request, the object, what the panel thought it saw, the two arguments and the marks you expected. Especially watch for a funny idea that lost to a bland claim, or a convincing story that changed a visible requirement. No photo is needed. See the [Council rules and evidence](../GAME_DESIGN.md#council-laboratory).

## Judging lab

Run [Play Judging Lab.cmd](<Play Judging Lab.cmd>) with other Hoard & Seek panels closed. Wait for **Start PS3 Eye**. Use the Windows panel for all input. The PICO companion shows the Collector and one miniature at a time. If PICO asks for hand tracking, **Don’t allow** works for this lab. The PC lists all six [requests](../GAME_DESIGN.md#interpretation-judging-lab) together.

1. Press **Space** to start the PS3 Eye. Centre a single item with a little space around it. Press **Space** again to freeze and stop the Eye. Check the square before pressing **Space** a third time to judge all six. **X** retakes and **C** clears. For a camera-free comparison, choose a drawing under **Try sample** and confirm it.
2. Read the observed features below the picture. Compare the reasons and marks across all six guests. Strong earns 80, partial 40 and a miss 0. Retry means there was too little evidence. No timer, speed points, explanation or change to the hoard.
3. Click a row or press **1–6** to pin a guest. **A** toggles the five-second tour. The PICO link sends only the guest number, stage, match mark and authored text. No camera pixels go to the headset.
4. **Start PS3 Eye** opens the Eye for another find. Live and review views expire after a minute. Results and the reviewed preview clear after three minutes or on **Clear**, replacement or close. No photo or result history is saved. Close the panel to end the local model and companion.

Try a cap, ring, spoon, pencil, ruler and folded sock. Turn a spoon over and check what changes for the mouse. If a verdict feels wrong, note whether the observed features were right. That helps separate a vision mistake from an unfair ruling.

If PICO is offline, the PC can still compare all six. Use `"Play Judging Lab.cmd" --pc-only` from this folder to skip PICO entirely. The original [two-request study](#try-the-collector) and [Tiny Knight](#tiny-knight--interpretation) are separate.

## Appraisal · colour and shape hunts

Run [Play Appraisal.cmd](<Play Appraisal.cmd>) on the development PC. Leave its small Windows panel open. It starts the PICO emulator if necessary, checks for the shared Hunts APK and warms up [local Qwen](Vision.md). Opening the APK directly leaves it waiting for the launcher. Use the panel buttons or give the panel keyboard focus. No tracked hand is required.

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

## Tiny Knight · Interpretation

Close any other hunt panel and run [Play Tiny Knight.cmd](<Play Tiny Knight.cmd>). Keep the Windows panel focused for keyboard controls. **Space** starts the Collector's voiced briefing. Watch his book. Once Juniper leaves, you have 30 seconds to find something within reach that might serve as a shield. No explanation is needed.

1. Press **Space** to offer, **Space** to capture, then **Space** to confirm the frozen square. Include the edges of the item. **X** backs out or retakes. **P** passes and **R** recentres the dragons.
2. The PS3 Eye opens on Offer and stops at capture. Only a confirmed square goes to the local judge. If the Collector needs another look, **Retry Eye** reopens the camera on the original clock. Put the find down when the Collector seals it.
3. Watch Juniper's return and the knight's test of each find. A broad face with a covered middle earns 80 match gold. An open rim can catch a lance and a narrow object can parry, each worth 40. Speed adds up to 20 once, based on capture time.
4. After both verdicts, the Collector may question both dragons under the [tour rules](#interpretation-tour). Read the question on the PC or in PICO. You have 90 seconds to type one short answer (up to 96 characters). For a ring, try “Hook it over the enemy’s lance and let the horse pull Pip out of danger!”
5. **Present** or **Ctrl+Enter** shares your answer on the local podium. **Decline** or let the time run out to keep the original award. Only presented words leave the editor. The Collector can give up to 10 extra gold each for imagination and argument, even on a perfect shield. A round can pay 120 gold. Typing speed earns nothing.
6. Watch Juniper defend the book, bitten apple or mug. Use **Laugh**, **Proud**, **Puzzled** or **Sulk** to take over Ember’s reaction during either turn. Otherwise watch how the listener reacts to the gap between the two hoards. At totals, **Space** starts another hunt with a different scripted find.

To repeat the knight, choose **Knight’s shield** at totals. Auto continues with the fairy. Check whether each question fits the find, whether you can read the pitch before the verdict and whether a rival pulling ahead feels funny. The test uses typed captions, local Qwen and a scripted opponent. No microphone or remote audience is connected.

| Generated cap with a gold-edged cutout | Ring with the symbolic prop |
|---|---|
| ![The knight peeks over the cap at the verdict](Art/Proof/knight-cover.png) | ![The knight ducks behind the ring and is still visible through the hole](Art/Proof/knight-ring.png) |

The same local camera and cutout limits as Appraisal apply. Uncheck **Show my cutout on the podium** for a symbolic disc, ring or rod. The game uses the same illustration if the mask is unavailable. No one receives the photo. Closing the panel ends the local session.

For the original camera-free opening only, use [Rehearse Tiny Knight.cmd](<Rehearse Tiny Knight.cmd>). Press **Space** to begin, mark a find and replay. **X** returns to the gathering. Pinch remains unverified.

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

The [Council Laboratory](#council-laboratory) and [Judging lab](#judging-lab) keep their pictures in the Windows panel. Only the Council Laboratory shares a submitted statement with its local displays. The following camera transport applies to the playable hunts.

The [controller](Host/play.py) runs locally with the existing Python, FFmpeg and Android SDK. During a hunt FFmpeg requests a 12 fps output from the PS3 Eye, scales to 640 × 480 and passes only the central 384 × 384 RGB square through a temporary loopback ADB forward. Unity displays the same square without reversing the stored rows. The age check uses the time since Windows received the crop plus Unity payload transfer time, not a measured sensor timestamp. The controller drops old frames rather than queuing video.

The controller stops its capture process outside Hunt, including during Review. The player may resume capture by retaking. Neither program saves or uploads the pictures. Unity clears the retained crop on confirm, pass or expiry. The emulator's own hand-tracking service may operate the webcam independently. The PICO native camera API is not used here.

## Development

The Unity project root is this folder. Open the **Appraisal** scene in Unity 6000.6.12f1 for Android. The packaged version uses PICO XR 6.3.2, ARM64 and video see-through. The [Festival stage](Assets/Stage.cs) uses four original skinned characters, authored animation clips and 3D props. [Rebuild the shared cast](Art/forge.py) from this directory with `python -B Art/forge.py` and refresh Unity after changing the generator. The room serves that same binary to WebGL. Legacy solo mode retains its illustrated Elder.

### Local environment

The [machine paths](../GAME_DESIGN.md#local-environment) identify the working build copy, SDKs and saved device. Keep this repository in sync with that build copy. The launcher uses the existing tools, the SpaceProgramCupToss_631 AVD on emulator-5554 and the PSCam4Win device name. It prefers the verified SSD copy of PICO 6.3.1 for cold starts and reuses a running instance. To revert, close the emulator and run `$env:HOARD_USE_ORIGINAL_SDK='1'` in PowerShell before launching from that shell. Both copies share the same device data. Only start one at a time. The Festival launcher installs HoardFestival.apk if `com.hoardseek.appraisal` is absent or older than version code 4. The solo launcher installs its own fallback only when the package is missing. Replace manually to test a new build with the same code.

Build in PowerShell from the game project with the editor closed. The build regenerates the Appraisal scene from the sample XR rig and [HoardBuild.cs](Assets/Editor/HoardBuild.cs). Make permanent changes in source.

For the Council Laboratory, use `HoardBuild.Council` with `HoardCouncil1.apk` and a separate build log. This generates [Council.unity](Assets/Scenes/Council.unity) and the package `com.hoardseek.council`. Regenerate the [court cast](Art/council.py) with `python -B Art/council.py`. [The link](Host/council_link.py) uses COURT on guest loopback port 38495. Use the Shield Lab Python with Pillow and close other judge panels before running these [checks](Tests/council_checks.py) and [trials](Tests/council_trials.py) from the Game folder.

| Command after the Python executable | Scope |
|---|---|
| `-B Tests/council_checks.py` | Rule boundaries, invalid input, scoring, privacy, retries and desktop layout with a simulated Eye and judge |
| `-B Tests/council_trials.py --text` | Real local Qwen, one generated cap and scripted strong, generic, unrelated, manipulative and contradictory statements |
| `-B Tests/council_trials.py --vision` | Same hearings plus the full generated set and optional approved archive below. Review changes against the basic six. |
| `-B Tests/council_trials.py --combined` | Local Qwen and all 18 cards in the dedicated emulator. Only the generated cap is used. Optional `--views` takes an existing evidence folder for PICO screenshots. |

For the judging lab, use `HoardBuild.Lab` with `HoardLab1.apk` and its own build log. This generates [CollectorLab.unity](Assets/Scenes/CollectorLab.unity) as `com.hoardseek.lab`. Regenerate the extra [visitors](Art/visitors.py) using `python -B Art/visitors.py`. The [Windows lab](Host/judging_lab.py) and [companion](Assets/CollectorLab.cs) use BOOK1 on guest loopback port 38494. Use the Shield Lab Python with Pillow for `Tests/lab.py` (simulated panel and rules), `Tests/lab.py --vision` (generated samples and available phone examples with Qwen), `Tests/lab_device.py` (installed emulator companion, panel closed, scripted evidence) and `Tests/lab.py --combined` (generated ring through the panel, Qwen and installed companion with the lab closed).

**Approved phone controls.** The [local test loader](Tests/phone_objects.py) looks for `example_irl_objects.zip` in the current user’s Downloads folder. Set `HOARD_OBJECTS_ZIP` to the same archive if moved. The default suite checks all ten inputs. The vision suite automatically compares each one with all six requests after the generated controls. Missing optional data is reported as skipped. An explicit missing path or an unexpected archive fails the check. The approved ZIP is verified before decoding, remains outside Git and is never unpacked to disk. The loader applies EXIF orientation and fits each whole picture into a neutral 384 × 384 square. These are phone views, independent of webcam framing. Close other local judge panels before running the vision suite for representative timings.

For the old Tiny Knight rehearsal use the same commands below with `HoardBuild.Briefing` as the entry point, `HoardBriefing.apk` as the output name and a distinct log. That method generates the Briefing scene from the same rig, builds only that scene as `com.hoardseek.briefing` and restores the Festival identity. [ShieldBriefing.cs](Assets/ShieldBriefing.cs) controls the performance and [ErrandCard.cs](Assets/ErrandCard.cs) handles the spatial prompt. Regenerate the extra props separately with `python -B Art/knight.py`.

For the complete hunts, use `HoardBuild.Colours`, `HoardColours14.apk` and a distinct log. It builds [Colours.unity](Assets/Scenes/Colours.unity) as `com.hoardseek.colours` and restores Festival settings. [ColourRound](Assets/ColourRound.cs) owns the clock and payout. [ColourVisit](Assets/ColourVisit.cs) stages the gathering, inspection, reunion and podium. [ColourStories](Assets/ColourStories.cs) performs the six demonstrations. Regenerate the extra miniatures with `python -B Art/conjure.py` and `python -B Art/visitors.py`. [ColourLink](Assets/ColourLink.cs) exchanges GOLD4 (Appraisal), TALE1 (Interpretation) or REIGN1 (Royal Commission) with [the local controller](Host/colours.py) on guest loopback port 38493. QUEST and PIP1 remain available to the shield regression tests. The 0.12.0 launcher requires version code 14 and uses the [Shield Lab environment](../GAME_DESIGN.md#local-environment) if installed.

For Royal Commission regenerate [the decree and circlet](Art/decree.py) with `python -B Art/decree.py`. The Sovereign uses the Council Laboratory's Court pack. [RoyalRound](Assets/RoyalRound.cs) calculates the marks and elects the winner. [RoyalVisit](Assets/RoyalVisit.cs) stages the trials. Run `-B Tests/royal_checks.py` in the Shield Lab Python and add `--dialogue` to compare cases and proclamation writing with local Qwen. The [camera-free emulator tour](Tests/royal_device.py) uses `-B Tests/royal_device.py` with the dedicated emulator booted and other panels closed. Add `--contrasts` for awkward finds and `--views` with an existing evidence folder for screenshots. See [T24](../GAME_DESIGN.md#royal-commission-ceremony).

Run `-B Tests/story_checks.py` with that Python for the new controls, prop selection, transport and dialogue. Add `--dialogue` for ten local Qwen questions on fictional features. Use `dotnet run --project Tests/Checks.csproj` for deterministic odds, boundary rolls, cooldown and payouts. With the dedicated emulator running and game panels closed, `-B Tests/story_device.py` drives the six hunts through the panel with generated drawings and real local inference. Add `--contrasts` for partial matches and misses. Optional `--views` takes an existing evidence folder. The test follows the actual random invitations. See the [T23 observations](../GAME_DESIGN.md#interpretation-expansion).

Use that Python with `-B Tests/pip_checks.py` for the [panel](Host/pip_panel.py), [dialogue](Host/pip_defence.py) and transport checks. Add `--dialogue` to compare the four generated offerings and Juniper’s scripts with the installed local model. With the dedicated emulator online and other judge panels closed, `-B Tests/pip_device.py` exercises two complete rounds through the desktop controls, Unity, Qwen and cutout pipeline with generated pixels. Optionally supply `--views` and an existing evidence directory to save emulator captures of the scripted trials only.

Run `python -B Tests/colour_transport.py` for offline transport and outline scoring checks. Use the Shield Lab Python for `Tests/colour_cutouts.py`, `Tests/loupe.py` and `Tests/shape_trials.py`. With the panel closed and the updated APK installed, run `Tests/colour_device.py` for red and blue, then `Tests/colour_device.py --shapes` for round and rectangular. Run `Tests/colour_device.py --pairs` for all eight generated combinations followed by four emulator hunts covering both matches, either one alone and neither. Run `Tests/colour_device.py --knight` for a cap, a ring and a rod. These tests use generated inputs, local inference and both cutout settings.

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
