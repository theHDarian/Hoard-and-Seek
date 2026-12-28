# Hoard & Seek

**Living game design · Unity track · PICO OS 6 · Working title**

You are a young dragon. Somewhere in your home is the perfect treasure for an absurdly specific request. Find it, present it with dignity, and see if your friends can do better.

## Start here

| Field | Current state |
|---|---|
| Phase | **Appraisal complete for the current prototype.** The creator accepted the [combined hunts](#appraisal-playtest) after playing with the red cap and other objects. More colours and shapes are secondary. Interpretation is the next design discussion. |
| Target | Friends playing remotely in their own homes. Each player sees the dragon council in mixed reality. |
| Main uncertainty | Will the Collector reward an inventive use that players can see for themselves? Can a dragon carry a convincing stand-in for an unfamiliar find without giving away or misrepresenting the reveal? |
| Next experiment | **Proposed.** [Complete the tiny knight’s shield round](#interpretation-playtest-proposal) with the Collector and compare the [player’s two reveal options](#treasure-reveal). |
| First playable | [Appraisal 0.8.0](<Game/Play Appraisal.cmd>) has four colours, two shapes and eight pairs. The Windows panel and PICO emulator support one player and scripted Juniper. Native capture and play across homes remain open. |
| Evidence so far | [Local judge results](#local-judge-results) distinguish generated controls and live PS3 Eye trials. [M1 results](#m1-results) cover the bridge and SSD. [V01 results](#v01-results) record native capture failures. |

### Task index

| If working on | Read | Verify with |
|---|---|---|
| Creative direction | [Player experience](#player-experience), [Treasure reveal](#treasure-reveal) | [Appraisal playtest](#appraisal-playtest), T09–T13, T18, T19 |
| Camera or input | [V01](#v01-camera-probe), [Presentation](#presentation) | V01, T01, T02 |
| Rounds or dialogue | [Council](#council), [Round flow](#round-flow), [Interpretation](#interpretation-playtest-proposal) | T03, T04, T18 |
| Vision or scoring | [Judging contract](#judging-contract), [Outline boundaries](#outline-boundaries) | T02–T06, T14, T16, T17 |
| Remote play | [Remote sessions](#remote-sessions) | T05–T07 |
| Characters or animation | [Art direction](#art-direction) | T08, T15 |
| Planning | [Delivery order](#delivery-order), [Decision log](#decision-log) | Exit criteria for the active milestone |

**Status key** — **Agreed** records the creator's direction. **Proposed** supplies a concrete starting point for testing. **Open** identifies a choice that still needs evidence or a design decision. **Observed** records a result with a named environment. All implementation details and numbers below are proposed unless explicitly marked otherwise.

## Player experience

**Agreed direction.** Each player is a young dragon. The Elder and friends appear in the player's own room. Hunt, offer a real object and watch friends return in first person. Only then see your own dragon beside theirs at the awards. Keep the expressive models, distinct silhouettes and animated reactions. Speed and accuracy matter alongside ingenuity and comedy.

**One round in two homes.** The Collector holds two claws a whisker apart. “A shield for a knight this tall, please.” In each home the other dragon scampers off. The request stays in sight.

- **Ember** finds a dented bottle cap and holds it out. The Collector peers over his spectacles and makes a note. Ember puts the cap down and sees that Juniper is still hunting. At the reunion Juniper staggers into view with a saucepan lid. Ember has time to laugh at the size of it.
- **Juniper** has been turning the lid to show its handle to the Collector. Back together, Juniper sees Ember proudly displaying a cap with a dent right across its painted crest. “Already battle tested!” Both players then see their own dragons on the podium, hear the verdicts and watch gold land in their hoards.

**Design hypothesis.** M4 puts much of the action on a stage and pairs each reveal with a verdict. Giving friends a moment together at room scale before judging may make the find more memorable. Keep the podium for the ceremony. The practice inventory, scripted rival and PC camera bridge remain development aids.

## Council

**Agreed direction.** D and F capture the original tone most closely. All three Elders have a place in the game. The letters refer to the [Elder sheet](#elder-reference). Titles are working names.

| Elder | Specialty | What the player should feel | Performance cue |
|---|---|---|---|
| D · The Collector | Interpretation, Riddle | Clever alternatives are welcome | Peers over tiny spectacles, searches an enormous book, delights in a discovery |
| E · The Sovereign | Royal Commission, Defence | Earning approval feels exceptional | Holds a long silence, raises one brow, strikes the gavel |
| F · The Treasure Hunter | Appraisal | A good find is worth celebrating | Examines a detail through a loupe, announces the result with gusto |

| Type | Example request | Evaluation principle |
|---|---|---|
| Appraisal | “Bring me something red and round.” | Assess each visible attribute independently. |
| Interpretation | “Find a shield for a tiny knight.” | Accept plausible uses. Explain how the visible form fits. |
| Riddle | “I have teeth but never bite.” | Accept a comb, zipper or other defensible answer. Check the clues. |
| Royal Commission | “Bring a two-coloured vessel fit for a royal feast.” | Publish each requirement before the hunt. Separate decorative flair from mandatory criteria. |
| Defence | “Explain why this colander belongs on my royal head.” | Consider the player's argument against the original request and evidence. |

**Open — match format.** Test a rotating council first. Choose a round type, then assign its specialist. A later host choice could weight the round mix toward a particular Elder. Decide through playtesting whether the chosen Elder also presents every round. Keep prompt selection separate from scoring.

**Earlier five-round proposal, untested** — F Appraisal → D Interpretation → F Appraisal → D Riddle → E Royal Commission. Decide later whether Defence is an appeal, a standalone round or both. An appeal would reuse the locked submission and timestamp. Voice input is optional future work.

### Collector study

**Proposed · M4.** The [PC study](<Game/Try the Collector.cmd>) tests whether the same treasure can be a clever choice in one story and a funny miss in another. Its [observer](Game/Host/collector.py) gets one confirmed crop, without the two requests. It reports the visible shape, whether the centre is open, and whether a thin shaft has a free tip. Code selects one authored response per brief. The separate study shares nothing with the room. M4 room play applies the rubric for one requested use at a time.

| Request | Strong | Partial | Absent |
|---|---|---|---|
| A tiny knight's shield | Broad face with a covered middle | Broad rim with a large central hole | Slender silhouette |
| A fairy's wand | Slender with a free tip | Only one of those features | Broad without a free tip |

An unclear shape or unresolved feature required by the brief prompts a retry. The rules describe silhouettes in the image. An object's actual size, strength and safety cannot be determined. Whether these fixed rules capture the intended creative experience is open.

**Observed · Windows, 2026-12-26.** [Nine generated controls](Game/Tests/interpretation.py) with local Qwen3-VL 4B gave 9/9 expected shield grades and 7/9 wand grades. A disc and tile produced an uncertain tip and a wand retry. A ring earned partial shield credit and the paddle was a strong shield and partial wand. The blank control elicited two retries despite an incorrect slender observation. Median inference after the first observation was 0.88 s. This small development set gives no estimate of live accuracy. A hidden UI test used a simulated camera and judge to exercise the two confirmation paths, both verdicts and clearing. Later evidence appears in the creator trials below and the [Festival verification](Game/M4_VERIFY.md).

**Observed · interactive panel.** The Windows panel confirmed a generated paddle against the installed model in 2.39 s on the first call. It displayed both authored lines and retained the reviewed square with camera off. The shield earned Strong and the wand Partial. This separate run is excluded from the nine-control timing.

**Creator trials · Windows, PS3 Eye, local Qwen.** In the standalone study a black pen and long ruler case each earned Absent for shield and Strong for wand. Red scissors earned Partial for both. A wide bottle cap earned Strong for shield and Absent for wand. The four observations took 0.77–0.80 s. These were different real objects shown to the PC panel. They establish neither headset behaviour nor player satisfaction with the full game. No player photos are retained here.

### Interpretation playtest proposal

**Proposed for discussion.** Start with one complete shield hunt. The [Tiny Knight rehearsal](#shield-playtest) already puts the knight in the room. Carry the Appraisal capture, review, retry, waiting and reunion sequence forward. The Collector inspects the find through his spectacles, consults the book and gives one verdict about how it would serve the knight. Keep the same clock and gold rules for the comparison.

Let the knight demonstrate the need in the briefing. At the podium, let him duck behind the offered object. A red bottle cap could protect him. A ring might catch a lance but leave his nose exposed. A pen could make him a splendid spear while doing little for his shield. Give the player a moment to see the joke before the ruling. Test whether the demonstration helps without obscuring the find or suggesting a real physical measurement.

Use the [existing rubric](#collector-study) as a first comparison. The brief should welcome uses the developers did not anticipate. Try a cap, a ring, a pen and an unexpected offering such as a folded sock. Ask what the player meant it to do before discussing borderline grades. Record disagreements about what the camera saw separately from disagreements about what makes a shield. Then reuse the same objects for the wand and check whether the player's strategy changes.

**Open.** How much credit should a clever alternative use earn when it leaves the stated need unmet? Try one clear reason and a playful acknowledgement first. A spoken defence or appeal remains a separate design question.

### Elder dialogue audit

**Provisional.** Use authored prompts for time-sensitive actions such as a retake. For an optional reveal line, test the loaded Qwen model in a separate text-only call. Give it a short character brief and a validated object category and verdict. Keep free-form camera text, model reasoning, scores, player names and untrusted instructions out of the dialogue input. Keep the authoritative grade and points in game code. Supply a short authored fallback on timeout, repetition, an unsupported claim or a conflicting verdict.

**Observed · Windows, 2026-12-26.** Six fictional text-only requests using the same Qwen weights in a separate local server tested three voices on a lighting request and a spoon offered as a mouse boat. The first took 0.96 s after loading, subsequent calls 0.29–0.37 s. All fit 16 words. The Collector invented a sprite during a lighting hint. The Sovereign repeated a catchphrase and implied a judgement about the spoon. No second language model was installed or compared. No multiplayer or physical-device latency was measured.

**Proposed selection test.** Hide the speaker names and see whether readers can identify the Elder. Track repetition, wrong facts and verdict contradictions. Compare authored and generated reactions before allocating memory for another model. A future remote match should distribute a single approved line to all clients.

## Round flow

| State | Player sees | Transition |
|---|---|---|
| Gather | The Elder and friends appear in a clear part of the room | Players ready |
| Brief | The Elder acts out the request. A spatial prompt shows the criteria and time allowance | Friends scamper or poof away at the shared start |
| Hunt | First-person passthrough, persistent request and unobtrusive clock | Offer, pass or time out |
| Offer | Hold out a real find. The Elder leans towards it for private inspection | Confirm the view, cancel or retry an unclear view while time remains |
| Wait | The Elder acknowledges receipt. Put the object down. Friends' progress is visible, finds and grades stay sealed | Everyone finishes or time expires, with a bounded wait for pending checks |
| Reunion | Still in first person, see friends reappear beside you and proudly show their finds to the Elder | Let players take in the choices before any verdict |
| Judgement | See your own dragon join the others on the podium. The Elder explains each award | Gold lands in hoards and totals update once, then next brief or standings |

**Agreed · M3 timing.** Inspect each offering privately as soon as it arrives. An unclear view invites a retry on the original clock. A clear miss is a valid submission. Wait until everyone has finished or timed out before calculating awards. Keep the accepted receipt time, even if inference finishes later. Keep submissions hidden until reveal. A missed deadline yields a pass for that round. If a service fails, report that separately from a failed match. Never make the room wait indefinitely.

### Presentation

**Open.** Compare returning to the Elder with calling them using a following **Offer** control. Try calling first. The Elder takes a few steps into view or appears in a puff if the route is obstructed. Allow confirmation without using the hand holding the find. Avoid making players race back across a room. Keep the submission control available during the entrance so animation time cannot cost gold.

- Keep prompts achievable with common objects within comfortable reach. Invite players to clear a play area and stay within it. Avoid challenges involving running, sharp tools, hot items or fragile valuables. Offer a pass.
- Prefer framing and a short stable hold over precise pinch gestures. Show a preview of the actual crop and let the player cancel. A held object may hide fingers. Test a fallback trigger that requires no tracked grip.
- Fade virtual paws near a physical object if they obscure the grasp. Keep the object, the real hand and the timer readable.
- Start with visible colours, outlines and patterns. Say “looks wooden” or “looks bumpy” when appearance is what counts. A photograph cannot establish weight, feel or material composition.
- Explain capture before use. Process only a deliberately submitted crop externally, with consent. Discard temporary judging images when judging finishes. Keep private frames out of logs, fixtures and source control.

### Treasure reveal

**Creator preference.** Show what the friend actually found, down to a distinctive dent or pattern. A magical cutout is acceptable if a faithful 3D replica is impractical. Full reconstruction is optional.

**Preferred staging.** Try a small set of carry poses and simple props matched by shape and colour. A cap fits between two claws, a lid takes both paws. Use a wrapped parcel for an uncertain match. At the proud lift, the prop gives way to a gold-edged cutout above the paws. Keep the real detail visible. At judgement, use a lens or parchment only when it helps the Elder point out something new. Let the podium appear in the room while the player's view stays head-tracked.

**Current implementation · 0.8.0.** [Juniper’s reveal](Game/Assets/ColourVisit.cs) chooses an authored prop and prepared image from the prompt because the find is scripted. Ember’s confirmed offering appears as a local cutout or colour token. A real player's submission needs its own visual choice independent of the request and the grade.

**Proposed · real offerings.** Choose a carry pose and prop from visible features of the confirmed object. Reuse the [library](Game/Art/regalia.py) where possible. A cap can use a disc, a pen a rod, a broad open hoop a ring, and a flat rectangular case a tablet. Use literal props such as a mug only when the evidence supports the category. Prefer a wrapped parcel when evidence is weak or conflicting. Tint from the observed colour where available. An ordinary crop cannot establish true size.

Try a small rules table first using available observations from [Qwen](Game/Host/judges.py), the [outline check](Game/Host/outlines.py) or the [Collector](Game/Host/collector.py). The modes collect different features. If needed, test a short fixed list of prop families with an unknown option. Compare that against the rules on the same finds before considering a separate classifier or tuning model weights. A wrong or late prop must never affect judgement, trigger a retake or delay the round.

**Proposed · player reveal.** Keep the player's first-person offering and Juniper's reunion. Compare the current direct cutout with Ember bringing a prop onto the podium and lifting it into the cutout during the existing transition. Avoid a second entrance or an extra wait. In a later remote test, send the agreed prop choice for each submission and apply the imagery rules below separately.

**If the cutout fails.** Fingers can hide real details. Invite an edge grip, open palm or resting the object on a surface. Avoid inventing hidden pixels. A framed crop is a separate option if the player approves that exact view. A poor cutout alone never changes a clear submission's time or grade.

**Privacy.** Sharing imagery remains undecided. Default to a label and illustration. Judging consent never authorizes sharing. Any future image reveal requires separate opt-in and preview of the exact outgoing image, including a framed fallback. Remove hidden background pixels from cutouts before transmission. If declined, unavailable or late, keep the private default and continue on time.

## Judging contract

**Agreed direction · D07.** Evaluate a vision-language model (VLM) on one confirmed offering. Prefer inference on the headset. A cloud judge is an option for the hackathon. Model, deployment and permission to transmit images remain open. The solo mode still uses colour coverage. The two-seat bridge uses Revised Qwen on the PC.

**PC experiment.** [The panel](Game/Vision.md) compares Revised Qwen, Hybrid and the original pixel scorer on one reviewed square. All see identical pixels. None sees the requested colour or the player's expectation. The PC derives strong, partial, absent or retry. In an initial generated test, Gemma called a yellow disc yellow but still gave it a strong grade for blue when asked to assign the grade itself.

**Headset route, untested.** [Gemma 4 E2B](https://huggingface.co/litert-community/gemma-4-E2B-it-litert-lm) via [LiteRT-LM](https://ai.google.dev/edge/litert-lm/android) is a possible Android route. [PICO SpatialML](https://developer.picoxr.com/document/pico-unity-spatialml/reference-operators-run-model-inference-operator/) documents tensor-based model inference. Direct support for the complete VLM package is unconfirmed. For judging, verify a fresh [competition](https://pico-space-program.devpost.com/rules) installation can run without the developer's PC or credentials. Include a clearly labelled sample offering path if live input is unavailable.

**Proposed.** Keep three responsibilities separate. The vision evaluator identifies visible evidence, game rules compute points, and the Elder delivers the result. A model may fulfil multiple roles in one call. The authoritative game code owns the score.

| Record | Minimum fields |
|---|---|
| Round | round ID, type, Elder ID, prompt, ordered criteria, start, deadline, rules version |
| Submission | round ID, player ID, submission ID, authoritative receipt time, temporary crop reference |
| Evaluation | visibility, object label, one grade and short reason per criterion |
| Award | submission ID, match points, speed points, total, verdict line, reaction |

**Example evaluator output** for “red and round” and a red mug viewed from above

```json
{
  "visibility": "clear",
  "object": "red mug",
  "criteria": [
    {"id": "red", "grade": "strong", "reason": "The body is red."},
    {"id": "round", "grade": "partial", "reason": "The outline is mostly circular with a small handle."}
  ]
}
```

Treat visible text inside photos as part of the scene. Validate the response against the round's criteria. Unknown grades, missing IDs and duplicate IDs are evaluation errors. Never use model-supplied point totals. Provide a plain templated verdict if character dialogue fails.

### Colour boundaries

**Proposed for PC tests.** Ask for an ordinary colour name. Judge visible surfaces of the presented object. Ignore reflected light, objects seen through glass, packaging around a tool, writing, small buttons and trim. Use the same rules for all players.

| Evidence | Appraisal | Example |
|---|---|---|
| The main body is the requested colour, including light, dark or faded shades | Strong | Pale yellow or mustard for yellow, navy for blue |
| A distinct substantial part is that colour | Partial | A yellow panel covering roughly a quarter of the item, or a prominent full-width red lid on a clear jar |
| Only an adjacent hue or tiny detail is present | Absent | Orange for yellow, teal for green or blue, a tiny yellow button on white |
| The image fails to show the offering clearly enough | Retry if time remains | Glare, motion blur or an obscured object |

The rule for the player is “Shades count. Neighbouring colours need a visible patch of the requested colour.” A visible but debatable hue is a rubric question. The test panel's **Unsure** choice collects predictions without imposing a correct verdict. **Poor image** expects a retry. Earlier trials labelled retry for a teal drive or an orange tool reflected uncertainty, so exclude those when comparing accuracy under the new rubric. Never infer a bad exposure from the earlier label alone.

Size, Combined and the current Revised schema allow teal as a label. Different camera colours or model descriptions can still change the result. Keep the named examples separate from any claim that the model reliably implements these rules.

### Outline boundaries

**Proposed · Appraisal 0.7.0.** Judge the visible outer edge of one object in the confirmed square. A printed circle on a rectangular card leaves a rectangular outline. Holes inside a ring do not count against it. Ask for a clear view if too much of the edge is missing.

| Request | Strong | Partial | Absent |
|---|---|---|---|
| Round | Circular outline, including a ring | Oval, bumpy circle or bitten apple | Book or triangle |
| Rectangular | Four straight sides with square corners, including rotated squares and lightly softened corners | Boxy outline with heavy rounding or visible skew | Ball or triangle |

The [outline observer](Game/Host/outlines.py) first checks for a broad, nearly uniform region continuing from the middle to an edge of the square. That can mean an empty view or an object too close to the camera. Request a retry on the original clock. Otherwise local Qwen gets the reviewed image and a fixed description of all classes. The requested shape stays out of the model prompt. Code compares the result to the request. For an outline-only hunt, dominant colour supplies the fallback token. Combined hunts use the separate colour observation for both colour credit and the token.

**Limits.** A low-contrast object can trigger a retry. A cropped object with a busy pattern may still look complete. A small grip on the edge is acceptable. The illustration mask never determines the grade.

### Combined requests

**Agreed direction · 0.8.0.** F asks for a colour and a shape together and gives each a separate grade. The four colours are red, blue, green and yellow. Each can be paired with round or rectangular. Both criteria apply to one object.

**Playtest rule.** One confirmation locks one square and capture time. Check the outline, then run the existing Revised colour observer on the same pixels. Each observer uses a fixed prompt without the requested attributes or the other observer's answer. Local code assigns the grades. If either view is unclear, retry the whole offering on the original clock. A malformed or missing grade is a service failure. A clear miss on either or both criteria is a valid submission.

Each criterion contributes 40 for strong, 20 for partial or 0 for absent. A single-criterion hunt still pays 80, 40 or 0. Add one speed bonus only when match gold is positive. For example, a solid red square offered for red and round at 9 seconds earns 40 for red, 0 for round and 14 for speed. The same square offered for blue and rectangular earns 0 for blue and 40 for rectangular before speed.

### Appraisal scoring v0

Use this starting rubric only for Appraisal. Calibrate on a fixed set of examples before extending it to other types.

1. Accept a submission received between start and deadline inclusive. Record receipt before inference. In solo play use local capture time. In remote play use server receipt of the submitted crop. Measure upload bias during testing.
2. An unclear image can be replaced while time remains. Preserve the original receipt time for a clear submission undergoing service retries. A technical failure never becomes a poor attribute grade.
3. Give equally weighted criteria values of 1 for strong, 0.5 for partial and 0 for absent. Match points equal 80 times the mean value.
4. Award speed only when at least one criterion matches partially or better. Speed points equal 20 times the fraction of time remaining. Round the combined total once to the nearest integer, halves upward.
5. Show the breakdown. Keep comedy awards separate. Allow tied totals in the prototype.

| 30-second round | Grades | Elapsed | Match | Speed | Gold |
|---|---|---:|---:|---:|---:|
| Red lid seen face-on | Strong, strong | 12 s | 80 | 12 | 92 |
| Red mug seen from above | Strong, partial | 6 s | 60 | 16 | 76 |
| Green ball | Absent, strong | 9 s | 40 | 14 | 54 |
| Blue book | Absent, absent | 3 s | 0 | 0 | 0 |

**Open.** Test whether partial matches deserve speed points. For creative rounds, compare a small published rubric against a simple accepted / declined decision with a separate player favourite. Avoid pretending subjective judgements have precise numerical accuracy.

## Remote sessions

**Agreed direction.** Friends play from separate homes. The eventual game should accommodate more than two players. Same-room tracking remains a separate open question.

**Proposed.** Start with two clients joining a private room by code. Each places the cast in local coordinates. Synchronize seat IDs, round state, shared deadlines, submission status, reunion, reveal order and awards. Each client animates its own copy of the council. No shared physical coordinate system is needed. Test four players for sightlines and pacing before choosing a limit. M4 assumes two seats in the room service and clients.

- An authoritative session service owns the clock and ledger. Lock at most one clear submission per player per round. Make retries idempotent using submission IDs and a unique round/player award key.
- Reconnecting clients fetch the current phase and totals. A disconnected player cannot block the timer. Use a bounded judging wait and a neutral technical-failure message.
- Keep provider credentials server-side. Transmit minimal data. Do not send continuous room video to friends or the judge.
- Networking provider, vision provider, hosting budget and retention settings remain open. A local fake evaluator should support deterministic game tests.

### M3 room test

**Observed · Windows, 2026-12-26.** The [development host](Game/Room/README.md) serves two private browser seats over loopback and links Unity's Score class. Thirteen clock and ledger checks passed, including T05–T07 cases. Over HTTP a generated square judged by local Revised Qwen and a simulated mug scored 100 and 60. Both clients agreed. A second round of passes preserved totals. A separate two-tab browser match showed identical red prompts, a sealed first submission, an ordered reveal and totals of 97 and 56 for the practice apple and mug. Reloading the second seat restored those totals. No live camera was opened in these checks.

**Observed · mixed clients, 2026-12-26.** Unity 6000.6.12f1 ARM64 ran on the PICO 6.3.1 emulator alongside a browser on the same Windows PC. Both saw red. Unity rejected a dark square, allowed a blue retake and returned the confirmed generated red square byte for byte to local Qwen. The browser saw only a sealed offering and zero gold before choosing the practice mug. Ember's grade appeared while Juniper's was still sealed. Both clients finished with 97 and 54 gold. In a separate scripted run the emulator and HTTP seat agreed on 97 and 57 and retained both totals after passing the next round. No webcam was used.

**Regression checks.** The room build passed 39 desktop game checks, 14 room checks, six transport and four relay checks. On the emulator, solo play passed stale and dark frame rejection, retake, match, mismatch, pass and replay with 84 synthetic crops. Median round trip was 36 ms excluding camera and display.

**Unity connection.** In room mode the [Unity seat](Game/Assets/RoomSeat.cs) receives room snapshots through the local controller. It freezes the current square for review and returns it only on confirmation. The existing PC model handles confirmed crops in a single queue. The headset does not run Qwen. Server receipt of the complete square, including upload time, sets the speed bonus. Separate client clocks cannot award gold. The server holds each observation privately and commits both awards together once all seats finish. An unclear answer allows another submission while time remains. A technical timeout is distinct from a colour miss.

**M3 ceremony prototype, historical.** The Elder takes a closer look and reacts to each sealed offering in seat order. Show the grade, match and speed breakdown for 2.4 seconds per seat. Then reveal the two hoards together. The illustrated Elder uses the inspection and celebration poses. Positive local earnings trigger the existing coin animation. Later, test reactions from the waiting dragon and a one-line quip that never changes points. Allow clients to recover the final ledger even if they missed the animation.

**Creator confirmation · Windows, 2026-12-26.** The creator confirmed two-player play with the PS3 Eye and reported stricter judging at night. See the [lighting comparison](#lighting-comparison). No per-offering trace or private image was collected.

**Observed · guest practice on one PC.** In the opt-in sample-only mode the PICO emulator confirmed a generated red square. The guest browser chose the mug. Both reported 97 and 54 and the guest kept those totals on reload. A separate HTTP test rejected photo uploads on both ports, guest room creation and host-seat access. It handled a repeated submission and preserved 100 and 60 through a second round of passes. Normal practice also passed. These were loopback connections.

**Open.** No private tunnel, separate homes or physical headset capture was tested. Only the local camera-enabled session accepts a confirmed crop. The peer receives a generic illustration and label. Explicitly resolve remote photo consent before using the camera across homes.

### M4 Festival prototype

**Implemented for testing · 2026-12-27.** The [prototype](Game/M4_VERIFY.md) alternates F and D across red, shield, blue and wand. Both seats get 30 seconds per hunt. A rematch changes the colours. The Elder reveals each sealed offering in turn for 3.8 seconds. The room calculates both awards together and displays updated balances after the ceremony. The earlier colour duel retains 2.4-second reveals.

**Observed · Windows, PICO 6.3.1 emulator, Edge and local Qwen.** The installed M4 APK and browser completed four rounds twice, once through normal submission with generated squares and once in guest practice. Both seats reported 391 and 168 gold in each run and reset to zero on rematch. Reloading during the shield reveal preserved the ledger. No real camera was used. This checks the implementation. It leaves the intended experience and real-world behaviour open.

**Three routes with different inputs.** Direct APK launch offers modelled items against a scripted dragon. The PC-assisted Unity seat can use generated squares or the PS3 Eye. The browser seat offers inventory choices and an optional local camera in ordinary mode. Only the confirmed square reaches the PC judge. Another player sees a restricted label and a colour or shape charm for that square. The charm is a symbolic prop. There is no automatic 3D reconstruction. The simulated living room is the emulator's passthrough environment.

**Design review.** The creator wants physical presentation to the Elder and a first-person reunion before the podium ceremony. The [revised round](#round-flow) and [provisional reveal](#treasure-reveal) have not been tested in M4.

## Art direction

**Agreed.** B is the baseline. A and C demonstrate the desired range. Aim for the softness of a plush silhouette and the expressive acting of a classic 3D platformer. Literal plush material is optional. Use original designs, bold colour blocks, painted gradients and simple readable forms.

### Player reference

![A, B and C showing the range of avatar builds](<Concept Art/Dragon lineup 01.png>)

**A** is round and soft. **B** is springy and balanced. **C** is angular and lean. Separate appearance from personality. Try a shared skeleton and modular features, then check the extreme builds for clipping before committing to a common rig.

![Baseline B in four views](<Concept Art/Dragon B turnaround 01.png>)

Preserve B's curled orange horns, teal crest, cheek freckles, broad muzzle and compact wings. The turnaround is conceptual. Reconcile the jaw, paws, wing roots and tail across views during modelling.

![Approved acting reference for B](<Concept Art/Dragon B poses 01.png>)

**Agreed expression target.** Clockwise from upper left, B celebrates, sulks, laughs, recoils, waits hopefully and presents a wooden spoon with enormous pride. Use the spoon pose as the submission gesture. Keep eyebrows, eyes and paws legible at tabletop distance.

### Elder reference

![D with a book, E with a gavel and F with a loupe](<Concept Art/Elder candidates 01.png>)

The potato, raised eyebrow and magnified eye give each Elder a distinct reaction. Preserve those readable silhouettes during simplification. [Lineup prompt](<Concept Art/Dragon lineup 01 prompt.txt>) · [Sheet prompts](<Concept Art/Dragon sheets 01 prompts.txt>)

**Polish backlog · Tiny Knight emulator close-up.** The creator saw clipping at the Collector's lower lip and beard during the opening. The [speaking motion](Game/Assets/ShieldBriefing.cs) offsets the jaw separately from the [laughing mouth and beard](Game/Art/dragons.py). Check their alignment through the approval pose from the front and below, including on F before reusing the motion. The two cream shapes under D's paws are blank pages. Try a visible centre fold, darker parchment and ink marks so the book reads as open. Neither issue blocks Appraisal.

**Hunter · Appraisal 0.7.0.** The loupe and curled digits now move on one joint. Exposed wood ends at the edges of the fist. The open smile has a curved lip and chin of its own and the closed jaw retracts during the laugh. [Pose checks](Game/Tests/loupe.py) sample moustache vertices against the rim, trim and handle across idle, inspection, approval, puzzled poses and transitions. Check the visible grip, beard and smile separately at close range.

## V01 Camera probe

**Question.** Can the application acquire usable live physical-object pixels through the native camera API in the emulator? A hand skeleton, visible passthrough or an advertised extension alone cannot answer this.

### Local environment

**Observed in the sample setup.** Windows, Unity 6000.6.12f1, PICO Unity SDK 6.3.2 (`com.bytedance.pico.xr`), XR mode, PICO OS 6 emulator, PS3 Eye via PSCam4Win. The user saw hands and found precise grabs and buttons difficult.

| Local reference | Purpose |
|---|---|
| `D:\SpaceProgram\Tools\ShieldLab` | Separate uv Python 3.12 environment with Pillow, NumPy, ONNX Runtime CPU and the two full precision ONNX files from [SlimSAM](https://huggingface.co/Xenova/slimsam-77-uniform/tree/5850ab45f587c112167512ffef949107115e26a0/onnx). |
| `D:\SpaceProgram` | User's preferred location for tools, large downloads and Unity projects |
| `D:\SpaceProgram\Projects\SpaceProgramCupToss` | Separate working sample for comparison |
| `D:\SpaceProgram\Projects\HoardCameraProbe` and `D:\SpaceProgram\Builds\HoardCameraProbe.apk` | Isolated V01 test |
| `D:\SpaceProgram\Projects\HoardAndSeek` and `D:\SpaceProgram\Builds\HoardAndSeek.apk` | Unity build copy and retained M1 solo APK |
| `D:\SpaceProgram\Builds\HoardCouncil.apk` and `D:\SpaceProgram\Evidence\council-build.log` | Retained M3 ARM64 build and log |
| `D:\SpaceProgram\Builds\HoardFestival.apk` and `D:\SpaceProgram\Evidence\festival-build.log` | M4 ARM64 0.4.0 (4), installed and launched on emulator-5554. [Verification](Game/M4_VERIFY.md) |
| `D:\SpaceProgram\Builds\HoardBriefing.apk` and `D:\SpaceProgram\Evidence\briefing-1.log` | Tiny Knight ARM64 0.5.0 (5), separate package `com.hoardseek.briefing`. Emulator captures in the same evidence folder use the `knight-` prefix. |
| `D:\SpaceProgram\Builds\HoardColours.apk` and `D:\SpaceProgram\Evidence\colours-2.log` | Appraisal ARM64 0.6.0 (6), separate package `com.hoardseek.colours`. The `visit-` images in the evidence folder cover startup and synthetic play only. |
| `D:\SpaceProgram\Builds\HoardColours7.apk` and `D:\SpaceProgram\Evidence\colours-4.log` | Appraisal ARM64 0.6.1 (7). Use the matching GOLD2 controller and Shield Lab Python. The `podium-` views are synthetic. |
| `D:\SpaceProgram\Builds\HoardColours8.apk` and `D:\SpaceProgram\Evidence\colours-6.log` | Appraisal ARM64 0.7.0 (8), GOLD3. Windows panel and Shield Lab Python. The PICO emulator retained the existing hand permission after update. |
| `D:\SpaceProgram\Builds\HoardColours9.apk` and `D:\SpaceProgram\Evidence\colours-7.log` | Appraisal ARM64 0.8.0 (9), GOLD4. Paired grades and the matching Windows panel. The `podium-` images show generated objects. |
| `D:\SpaceProgram\Evidence\festival-android-*.png` | Synthetic standalone PICO views including entry, review and shield reveal. No camera captures. |
| `D:\SpaceProgram\Models\HoardVision` and `D:\SpaceProgram\Tools\HoardVision\b13723` | GGUF models, image encoders and llama.cpp Vulkan binaries outside Git |
| `D:\SpaceProgram\Evidence\hoard-second-look.json` | First-view counts, times and aggregate Combined grade transitions. Earlier summaries in this folder use `hoard-vision-summary.json`, `hoard-qwen-prompts.json` and `hoard-qwen-layouts.json`. |
| `%LOCALAPPDATA%\SpaceProgram\PICO-SDK\6.3\emulator` | SSD copy of the 6.3.1 emulator and system images preferred by the game launcher. Original bundle remains under `D:\SpaceProgram\Tools\PICO-SDK`. |
| `%USERPROFILE%\.pico\avd\SpaceProgramCupToss_631.avd` | Existing virtual device on the SSD. The two installations share this device. |
| `D:\SpaceProgram\Evidence\runtime-now.log` | Lists `XR_PICO_camera_image` version 1 |
| `D:\SpaceProgram\Evidence\pscam-camera.txt` | Reports the hand tracker opening a webcam |

### Procedure and exit conditions

1. Use an isolated Unity XR test scene in a separate project. Declare and request Android camera permission. Handle refusal visibly.
2. Enumerate available cameras through `PXR_CameraImage`. Record camera IDs, negotiated format, resolution and result codes. Acquire and release frames correctly. Stop capture and release the session on exit.
3. Display the acquired image inside the application. With the user's participation, move a coloured object left and right, exchange it for a different one and cover the lens briefly. Confirm that **the in-app image** changes in sync. Repeat with hand tracking enabled.
4. Check orientation, crop alignment, colour and stability. Record only non-image diagnostics and observations. Keep this probe local.

| Outcome | Consequence |
|---|---|
| Live objects visible and usable | Proceed to crop preview and a small recognition trial. Verify on physical hardware separately when available. |
| Live feed conflicts with tracking | Retest without tracking. Evaluate hands-free submission and document the limitation. |
| Virtual scene, blank frames or unavailable API | Record the exact failure. Try a separately labelled PC snapshot bridge with consent, or use a labelled fixture deck to test the game loop. Leave native object capture unverified. |
| Permission refused | Explain how to retry or use fixtures. Do not open another capture path automatically. |

Record each result with date, environment, input source, observed change, evidence location and next action. Keep device, emulator, bridge and fixture results separate.

### Technical references

[PICO camera API](https://developer.picoxr.com/document/unity/camera-image-data-management/) · [Emulator capabilities](https://developer.picoxr.com/document/pico-unity-quickstart/pico-emulator/) · [Webcam hand tracking](https://developer.picoxr.com/blog/pico-emu-handtrack/) · [Hackathon site](https://picospaceprogram.com/)

### V01 results

**Observed · 2026-12-26 · Windows · PICO emulator 6.3.1.** The test used the PS3 Eye through PSCam4Win. The emulator's saved front camera was `emulated`. A temporary launch setting mapped it to `webcam0` while the back camera remained `virtualscene`. The saved configuration was restored after starting the test guest.

| Path | Observation |
|---|---|
| Android control | Temporary ARM64 Android app opened front camera 11 at 640 × 480. No preview callbacks arrived in either eye-hand or controller mode. The user saw a blank window. Removed the control and rebooted the guest to clear the camera client. |
| Unity PICO XR | Camera permission granted. Both RGB IDs enumerated. Left camera, 640 × 640, 30 fps requested, RGBA8888, raw buffer, pinhole. Device and session creation returned success. The call to begin capture stalled. The user saw the loading screen. |
| Camera service | Guest listed the Windows webcam. A legacy pipe handshake returned I/O error 5, then the fallback channel reported opening successfully. No first frame was observed. This sequence does not establish the root cause or rule out a working configuration on other systems. |
| PC bridge · confirmed | The user saw live PS3 Eye video in the Unity probe and reported low frame rate. The bridge deliberately requests 8 fps at 640 × 480. Unity reported 125 texture uploads over about 15 seconds. This measures delivery, not headset display rate or end-to-end latency. |

**Decision.** Use the [local PC bridge](CameraProbe/README.md) as the emulator input for the first playable. Keep the image source replaceable. This test did not establish native webcam passthrough, physical headset behaviour, simultaneous hand-joint reliability, or object recognition. For M1, measure frame age, check crop orientation and show the exact still being submitted. Judge a single confirmed frame. Keep motion-sensitive controls independent of the preview rate.

Source files live in [CameraProbe](CameraProbe/). Native and bridge modes must stay independently labelled. No object recognition or remote sharing was tested.

### M1 results

**Observed · 2026-12-26 · Windows · PICO emulator 6.3.1 · Unity 6000.6.12f1 · PICO XR 6.3.2.** The installed `com.hoardseek.appraisal` app is separate from V01 and Cup Toss. [Game](Game/) contains the source and [a synthetic hunt](Game/Preview.png). The player reported working basic actions but could not see their camera. The automated session used generated colours. Opening the app alone also starts camera-free practice. Use the PC launcher for the live trial.

| Test | Evidence and limits |
|---|---|
| Rules and controller | 29 C# checks and 6 Python tests passed. These cover the four T03 scores, invalid grade, exposure and age checks, timing, duplicate local awards, the FFmpeg crop, PC preview pixels at both sizes and clearing stale frames. |
| Emulator with generated images | Rejected stale and dark input, retook a blue still, awarded 94 gold for red at 61% weighted coverage, then awarded zero for a mismatch and a pass without changing the bank. A separate yellow round earned 85. No webcam, headset or multiplayer validation. |
| Startup and response | PICO logs report 360.2 s for an earlier HDD boot and 24.7 s on SSD, with different background workloads. The SSD start command took 47.9 s overall. With medium graphics, 84 generated crops had 36 ms median and 56 ms maximum controller round-trip time. These timings exclude camera and display. |
| PS3 Eye through PSCam4Win | The user confirmed the real object appeared in the new PC preview and the correct frozen still appeared in PICO. The controller reached Inspecting and Verdict with no bridge capture process running. No live image was saved. Exact live grades, end-to-end frame rate and hand-ray reliability remain unverified. |

**Prototype defaults.** Prompts cycle red, blue, green and yellow. Capture waits one second for a fresh image. Review expires after 15 seconds and a retake keeps the original deadline. The [colour evaluator](Game/Assets/Appraisal.cs) uses three nearest swatches and weights the centre more heavily. Partial credit starts at 12% and strong at 42%. Fingers and background count. The game cannot identify objects or materials. F has [three illustrated poses](Game/Art-prompt.md) and authored lines. No remote service evaluates or stores submissions.

### Real-object trials

**Player report · 2026-12-26 · Windows, PICO emulator, PS3 Eye.** Performance was good. Clear matches usually passed, but the same object sometimes received different verdicts and lighting mattered. A yellow sponge never passed. The player described the webcam image as grainy and washed out. No exact webcam scores, camera settings or rejected frames were collected.

**Separate offline check · same day.** The player supplied a **phone** photograph of the sponge. The current C# evaluator ran in memory on selected square regions sampled onto its 384 × 384 grid. No photograph or crops were added to the project. The numbers below are weighted yellow coverage. Partial starts at 12% and strong at 42%.

| Region | Original | Reduced detail | Added grain | 30% less colour |
|---|---:|---:|---:|---:|
| Wide centre square | 18% | 19% | 19–21% | 6% |
| Whole sponge with surroundings | 29% | 30% | 27–28% | 9% |
| Closer view | 42% | 44% | 37–38% | 14% |
| Mostly yellow foam | 62% | 63% | 54–55% | 21% |
| Tabletop patch | 0% | 0% | 0% | 0% |

Each column varies one factor. Reduced detail averages 4 × 4 blocks to 96 × 96 effective resolution. Grain adds independent uniform RGB noise of ±20 on a 0–255 scale across 20 trials. Colour loss moves each channel 30% toward the pixel's channel mean. A separate 5% reduction in green moved the closer view from 42% to 35%. These sensitivity checks do not establish the PS3 Eye's actual response or reproduce a particular live rejection.

**Synthetic control.** A centred grey square half the frame width on a yellow field scored 50% yellow. Swapping the two colours also scored 50%. Either earns a strong match. Lowering thresholds alone leaves this failure in place.

**Proposed next check.** Hold the sponge and camera still, then compare repeated readings for the broad yellow side, the mixed face, a saturated yellow control and a neutral object on yellow. Repeat under a second light. Compare central colour strength, whole-frame coverage, grade variation and time to settle. Keep aggregate values only. Evaluate an object-focused score against these controls before adopting a new rubric.

### Local judge results

**Observed · 2026-12-26 · Windows, Radeon RX 6700 XT, llama.cpp Vulkan b13723.** [The PC comparison](Game/Vision.md) keeps both models loaded and alternates which runs first on each identical 384 × 384 still. No cloud calls, stored photographs or per-request API fees. The times below exclude model loading and camera operation. The baseline timing includes launching the .NET test process.

| First five PS3 Eye trials, target yellow | Expected match accepted | Expected miss rejected | Median warm time |
|---|---:|---:|---:|
| M1 colour coverage | 0/3 | 2/2 | 0.069 s |
| Qwen3-VL 4B Instruct Q4_K_M | 2/3 | 2/2 | 0.809 s |
| Gemma 4 E2B IT QAT Q4_0 | 3/3 | 1/2 | 0.659 s |

The player marked the expected outcome before inference. All positive grades in these trials were strong. Both models agreed with the player on four of five offerings. Qwen missed one positive. Gemma awarded one false positive. This small, single-colour sample cannot establish general accuracy. No headset or in-game performance conclusion follows from these PC timings.

**Player-confirmed examples.** In trial 3 Qwen called the sponge a sponge and Gemma called it bread. Both reported yellow plus red and gave a strong yellow grade. M1 read 0% yellow. In trial 5 both VLMs recognized a controller. Qwen classified its main colour as other, correctly rejecting it for yellow. Gemma called the white controller yellow plus green, awarding a strong match. The coloured buttons are one possible explanation. The evidence does not show which pixels the model used. No screenshots or object descriptions are retained by the comparison tool.

**Prompt revision · 2026-12-26.** The modified Qwen prompt allows explicit neutrals and asks about body layout. The revised scorer requires large panels for secondary credit. A provisional quarter of the visible object is the guideline, estimated by Qwen. Confirmed frames remain visible alongside results until the next test, manual clearing or closing the panel. The program saves no images.

**Generated tuning set.** In [17 paired cases](Game/Tests/prompt_trials.py), M1 and original Qwen each got 13 exact grades. The revised prompt and layout rule got 16. Median Qwen request time rose from 0.787 s to 0.949 s. The revision rejected a remote button and a bottle cap, accepted muted yellow and preserved partial credit for a book panel. A covered lens still fooled both raw prompts. Keep the live exposure check. This set guided prompt edits and cannot estimate accuracy on unseen objects.

**Generated controls.** Eight exact grades tested separately. M1 and Qwen each matched seven. Gemma matched six. Only Qwen correctly rejected the grey square against yellow. Neither raw VLM requested a retry for a black image. The live panel therefore checks exposure before inference. Qwen also reported an extra green colour on a yellow disc. Track spurious secondary colours even when a grade happens to be correct. Model load times in this run were 6.01 s for Qwen and 4.42 s for Gemma. Warm up before timing a hunt.

**Live follow-up · PS3 Eye, four additional trials.** Original Qwen agreed with 3/4 player labels (median 0.79 s). The strict revision agreed with 2/4 (0.96 s). It excluded a large red lid on a clear jar and named a blue book as a bag. All prompts missed the requested retry for the teal drive, treating it as blue.

**Size-based variant · offline replay.** A third prompt asks about a second colour before its relative size. It allows broad lids and explicitly supports teal. The submitted squares were evaluated locally in memory. The player labels were known during tuning. Results below are developmental comparisons, not an independent accuracy estimate.

| Target and object | Player expected | Original | Strict | Size-based |
|---|---|---|---|---|
| Red, clear jar with broad lid | Match | Partial | Absent | Partial |
| Blue, book | Match | Strong | Strong | Strong |
| Green, teal USB drive | Retry | Absent | Absent | Absent |
| Yellow, white controller | Miss | Absent | Absent | Absent |

The third variant scored 14/17 on generated controls (0.85 s median). It fixed the remote button but missed muted yellow, accepted a small bottle cap and failed the raw covered-lens check. Keep all three available in the PC panel. Test unseen objects before choosing one for Unity. Distinguish an ambiguous colour from an unreadable image when deciding what should earn a retry.

**Additional colour checks · 2026-12-26.** All three Qwen prompts rejected yellow in a local replay of the submitted orange tool square. The strict and size-based versions reported orange, but neither correctly named the tool. In [five additional generated cases](Game/Tests/hue_trials.py), the size-based prompt matched 5/5 exact grades, strict and M1 each 4/5 and original Qwen 3/5. Original gave partial yellow credit for a watch dot and an orange pencil. Strict treated a teal shirt as green. All three Qwen prompts credited a large blue section on a bag and recognized a pale yellow balloon. These shapes illustrate the proposed rules and do not establish live camera accuracy.

**Three-prompt PS3 Eye session · 2026-12-26.** The first four trials comprised three expected matches and one unscored red-label case. Only strict Qwen accepted the better-lit metallic gold can for yellow. All judges missed the dimmer view of that can and the other scored red trial. All rejected the black tool case with a wide red sticker, marked Unsure. The red trial and the unscored sticker case are distinct.

**Lighting and framing.** Central circular samples on the can face in the two submitted previews averaged RGB (133, 136, 135) and (178, 171, 140). The brighter capture also showed a larger face against a different background. This comparison cannot isolate lighting. The size-based prompt called both beige. Only the strict prompt explicitly groups faded gold with yellow. M1 reported 0% in both cases. Keep the source images out of the project.

**Proposed next check.** Hold framing constant and change the light. Compare gold with beige, white and silver controls. Test a neutral request for a second view when colour cannot be resolved. Preserve the first capture time for a technical retry. For a red label on a dark case, use the same substantial-area rule as for a coloured panel, ignoring lettering and judging only the coloured area. This interpretation needs playtesting.

### Second look experiment

**PC panel only · 2026-12-26.** Combined uses the strict colour guidance and the size-based distinction between broad panels and accents. The Elder invites one more angle on disagreement, an unreadable result, failed exposure or a possible washed-out yellow. Players can also ask manually. The camera waits for an explicit click. The same target and first expectation stay locked. The second still is judged independently and the panel compares both verdicts without adding a trial. Only aggregate Combined transitions are persisted. The test assumes the same object. It does not verify identity, award gold or implement a speed bonus. For eventual gameplay, preserve the first capture time and award only once.

**Generated checks.** The [combined test](Game/Tests/combined.py) gave 19/22 exact grades and median 0.91 s after the first request. It credited a small neck cap and a misleading background. A black image still required the panel's exposure check. An earlier version asked Qwen about lighting explicitly and repeatedly triggered needless retries, including on clean solid colours. The current cues are authored and use testable rules.

**PS3 Eye observations.** Three expected matches, each offered twice. Combined missed a navy bag for blue and a green book for green on both views. It gave partial credit both times for the red and blue back of a tissue box offered for red. Strict and Size each accepted the bag alone on the first view. Combined's first-view median was 0.86 s. No Combined grade changed. This small all-positive sample cannot measure false positives or establish a winning prompt.

**Paired local replay.** The live second-view screenshots showed Combined reporting teal on the navy package and pale green book, and teal plus red on the tissue box. Strict and Size reported blue on all three. On Windows with Qwen3-VL 4B, replay each 384 px submitted square and separately fit each phone reference to 384 px with grey padding. The variant removed only “teal for blue-green,” while retaining teal as an allowed answer. Each cell shows original → variant. No photos saved to the project.

| Offering | Webcam screenshot replay | Phone reference replay |
|---|---|---|
| Navy package | teal → blue | teal → blue |
| Pale green book | blue-green (teal) → blue | yellow → yellow, identified as a scroll |
| Tissue box | teal → blue + red | blue + red → blue + red |

The original webcam replay missed the red panel credited live. The discrepancy is unresolved. The phone views also changed framing and light. These six paired checks suggest prompt sensitivity on navy and leave pale green unresolved. They do not isolate camera quality or justify scoring teal as either target.

**Separate local replay.** Combined graded both submitted squares from the earlier dim and bright gold can screenshots strong yellow. It described the dim view as a cup. These were in-memory screenshot crops, independent of the three live trials. Check neutral objects under similar light before assuming the yellow result generalizes.

### Hybrid comparison

**PC test only.** The [comparison panel](Game/Vision.md) now shows M1, Revised (no colour examples) and Hybrid (same Revised answer plus an independent Qwen bounding box and local pixel check). Second look transitions now track Hybrid. The previous Combined experiment remains historical. Unity scoring is unchanged.

**Windows, RX 6700 XT, Qwen3-VL 4B.** The [paired controls](Game/Tests/paired.py) gave Revised 19/22 and Hybrid 20/22 exact grades. Median times excluding the first pair were 0.86 s and 1.73 s respectively, with Hybrid including Revised. Hybrid recovered muted yellow. Both credited a small bottle cap and missed the covered-lens retry in this raw test. The live exposure guard runs first.

**In-memory replay of earlier PS3 Eye second views.** Both graded the navy package strong blue, the pale green book absent for green and the tissue box partial for red. Rounded target coverage inside the measured regions was 98%, 0% and 0%. Qwen supplied the partial match. These are screenshot replays, not fresh captures. The pixel method cannot reliably recover washed-out hues. Physical headset testing remains open.

**Live M2 closeout · Windows, PS3 Eye.** In the final nine-trial panel session eight first views were scored and one was unsure. M1 scored 4/8. Revised and Hybrid each scored 5/8 with identical first grades. Median time across nine first views was 0.874 s and 1.733 s respectively. All four Hybrid second views stayed absent in this session. A separate cable screenshot showed Hybrid changing absent to partial on a second look at 37% yellow coverage. Do not pool that with this session. The package and blue and red tissue box prompts worked. The white controller did not pass on its tiny accent. The pale green book and dim gold can remained misses. The orange item was marked expected yellow in the panel, although the proposed hue rule excludes orange. Preserve the original denominator. Local inference incurs no per-request provider fee. Power cost was not measured.

**Decision.** M2 is provisionally complete at the creator's request. Use Revised first for the PC room based on the latency difference. Keep Hybrid experimental. No improvement on physical hardware has been demonstrated.

### Lighting comparison

**Observed · Windows, 2026-12-26.** The room and the panel's Revised path share the Eye capture code, prompt and decoding. The comparison panel bases its Elder reaction on Hybrid and allows an extra view. The duel seals clear misses. [Generated controls](Game/Tests/lighting.py) held shapes fixed across base, dim and cool-dim channel gains. The two Revised calls agreed on grade and dominant hue 24/24. For the proposed colours Revised matched 16/24 and Hybrid 22/24. Revised saw dim navy as black and dim yellow as brown. Both missed sage under the cool cast. These synthetic gains omit webcam noise, auto exposure, the player's hands and the room background. They cannot diagnose the live report.

**Proposed.** Keep Revised for now. The PC controller offers a dim-centre hint when at least three quarters of sampled centre pixels have all channels below 90. Dark objects can trigger it. This hint neither changes grades nor blocks capture. After scoring it shows the perceived colour and match and speed components. Recheck in daylight with the same objects before revisiting Hybrid.

## Delivery order

**Proposed hackathon plan.** Each row has an observable exit condition. Keep the solo loop demonstrable while adding multiplayer.

| Milestone | Exit condition |
|---|---|
| M0 · Capture feasibility | Met for emulator development via the PC bridge. Native capture remains open. |
| M1 · F's solo Appraisal | Demonstrated on the emulator. Live framing and frozen review confirmed by the user. Verdict observed. Score arithmetic, single award and replay checked with generated inputs. |
| M2 · Reliable judging | Provisionally complete by creator decision. [Hybrid results](#hybrid-comparison) support Revised for this PC experiment. Keep pale green and dim metallic colours as known misses. |
| M3 · Remote reveal | Local duel confirmed. [Guest practice](#m3-room-test) verified on one PC. Two clients in separate spaces still need to join, receive the same prompt, reveal different offerings and finish with matching totals. |
| M4 · Variety and polish | [Mixed Festival](#m4-festival-prototype) and [Tiny Knight rehearsal](#shield-playtest) demonstrated separately. Appraisal now includes the revised reunion and ceremony. |
| Appraisal | Complete by creator playtest for the PC-assisted prototype. Further colours and shapes are secondary. |
| Next discussion · Interpretation | [Shield first](#interpretation-playtest-proposal), then wand. Compare how the same find earns different verdicts. Try the player prop reveal independently of judging. |
| Expansion | Consider Riddles, the Sovereign’s Royal Commission and Defence, weighted matches, more builds, voice and co-located play later. |

If time is tight, preserve a reliable end-to-end round and the remote reveal before adding more characters. Recheck the event's submission requirements before packaging.

### Shield playtest

**Creator feedback · animated comparison.** With the existing cast and synthetic cap and lid, the creator preferred carrying a prop before revealing the cutout. The comparison did not test segmentation, two independent viewers or headset performance.

**Completed rehearsal · [Tiny Knight](<Game/Play Tiny Knight.cmd>).** Enter the simulated room in first person. The Collector and scripted Juniper wait for the player to begin. During the voiced request, a tiny knight rises out of the book. Juniper heads off in a puff of magic. A spatial reminder and a 30-second timer follow the search. Marking a find or timing out ends the rehearsal. No object capture, judgement, remote play or awards.

**PICO 6.3.1 emulator playtest.** Verified the gathering, knight reveal, Juniper's departure, countdown, timeout, replay, early finish and reset with keys sent to the Unity display through the Windows helper. The creator liked the animation and reported difficulty getting input to register. Hand tracking permission was granted when checked. Pinch detection and direct emulator keyboard input are unconfirmed. Use the Windows panel for this test. Unity logged a missing Play Core AssetPackManager class at startup and the rehearsal ran through both endings. Physical headset input and placement remain untested.

**Creator verdict · emulator.** Gathering concept fulfilled. The animation, floating menu and timer worked for the creator. Hand tracking appeared unresponsive and is deferred. Use the Windows panel for now. [Collector polish](#elder-reference) remains open. This rehearsal supplied no feedback on the scoring scene.

### Appraisal playtest

**Implemented for playtesting · emulator and PC.** [Windows launcher and controls](Game/README.md#appraisal--colour-and-shape-hunts). The Windows panel preselects **Red and round**. Choose any request before the briefing or at totals. Auto starts with red if selected at the gathering and otherwise advances from the last request. The Treasure Hunter uses local Qwen and the [score rules](#appraisal-scoring-v0). Juniper is scripted. Keep the Eye preview in memory on the PC and its emulator.

1. F raises the loupe and shows a colour seal, disc or rectangular tablet. A combined prompt shows the requested shape in the requested colour. Juniper scampers away. The familiar spatial reminder shows the request, 30-second clock and **Offer** action. A pass is available.
2. **Offer** calls F into view and starts the PS3 Eye. Capture stops the camera. Review and confirm before the deadline. Only the confirmed square reaches the local judge. The capture time sets speed gold. Choose **Retry Eye** after an unclear view on the original clock. F seals a clear offering, even a miss, tells the player when to put it down and shows who is still looking.
3. After both finish, Juniper returns in first person carrying a model, then lifts it to reveal a gold-edged [synthetic cutout](Game/Assets/Resources/Finds.png). The player gets a moment to recognize the find before any grades or gold. On Round, Juniper brings a bitten apple for partial credit. On Rectangular, the book earns a strong match.
4. Both dragons appear on the podium. Ember represents the player. F explains the visible match. For pairs, show both marks out of 40, a short reason and the total with one speed bonus. Hold each paired verdict for 5.5 seconds. The panel retains the player’s breakdown at totals. A pass earns zero. A failed check gets a distinct explanation. A local cutout of the player's find floats beside Ember during the verdict and settles on the podium for totals.

**Observed · Windows, Unity 6000.6.12f1, PICO 6.3.1 emulator, local Qwen, 2026-12-27.** The [installed test](Game/Tests/colour_device.py) rejected a dark frame, retook blue during the red hunt and sent byte-identical reviewed squares to the judge for red and blue. The first payout was 96 to 94, the next 99 to 93. Both cumulative totals stayed at 195 and 187 after the second payout. Emulator images showed the camera preview and frozen review with generated squares, a carried apple, the starry mug cutout, both verdicts and totals. Unity reported a missing Play Core AssetPackManager at startup and completed both rounds. The creator granted the emulator hand permission manually. The session uses the Windows panel. No pinch operation was established.

**Separate checks.** 62 game and seat checks, 6 existing transport tests, 5 Appraisal transport tests and 9 duel relay tests passed. Windows listed the PS3 Eye. The automated playtest never opened it.

**Creator playtest · Appraisal 0.6.0, PICO emulator and PS3 Eye.** The creator tried several objects and reported that the round works well. They want the actual offering on Ember's podium in place of the colour token. The Hunter's loupe visibly intersects his moustache even at rest. No object-level grades or timings were reported. Real friend imagery and physical headset input remain unverified.

**Local cutout · 0.6.1.** The Windows panel defaults to **Show my cutout on the podium**. The [same SlimSAM implementation](Game/Host/cutouts.py) as Shield Lab runs on the confirmed square, independently of Qwen. Use the top mask at the centre point. Reject empty, off-centre, very small, very large or edge-touching masks. Zero the colour data outside the silhouette. Show the local colour token instead if disabled, missing, rejected or late. Clear the image on another attempt, replay or disconnect. No player photo is sent to a friend. This does not solve occlusion or transparency.

**Automated checks · 0.6.1.** A generated red cap retained its cream ring and upright yellow mark on [Ember's podium](Game/Art/Proof/podium-cap.png). Replay cleared it. With the option off, the next blue find showed a colour token. Both reviewed squares reached the local judge intact. The [device test](Game/Tests/colour_device.py) used a PICO 6.3.1 emulator and synthetic images. [Model tests](Game/Tests/colour_cutouts.py) separately checked hidden pixels, orientation and fallback.

**Visual check · 0.6.1.** The resting loupe cleared the moustache and the [raised lens framed the Hunter's eye](Game/Art/Proof/hunter-loupe.png) in the emulator. The two-round check passed again with totals of 195 and 187. The two proof images show a simulated room and generated test objects. No player frames were saved.

**Creator playtest · 0.6.1, Windows, PICO 6.3.1 emulator and PS3 Eye, 2026-12-27.** The creator confirmed the local cutout works as intended and considers the basic Appraisal round complete. The red cap was recognizable beside Ember and earned 80 match + 11 speed = 91 gold. The open smiles still showed a second lower edge and the raised handle passed through the Hunter's paw. These are visual issues. No player images were added to the project.

**Synthetic outline trial · Windows, local Qwen, 2026-12-27.** Asking about framing alone still gave shapes for a blank view and two clipped objects. After adding the edge check, all 11 [generated controls](Game/Tests/shape_trials.py) matched the proposed labels. The check returned three retries before inference. The eight remaining examples took 0.90–1.01 s each after warm-up. These examples helped tune the check and cannot establish camera accuracy.

**Emulator · 0.7.0, Unity 6000.6.12f1 ARM64, PICO 6.3.1, Windows, 2026-12-27.** In the first [scripted test](Game/Tests/colour_device.py), Round offered a retry for a blank square, accepted the generated cap for 95 gold and displayed its cutout. Juniper earned 54 for the apple. Auto advanced to Rectangular and cleared the portrait. The blue square earned 99 and showed a token with the cutout disabled. Juniper earned 91 for the book. Totals held at 194 and 145. A separate red and blue run ended at 195 and 187. The close-up exposed a stretched forearm covering the gripping fingers, prompting a shorter wrist. No camera opened during these runs.

**Rebuilt wrist · 0.7.0, same emulator, synthetic inputs.** The final shape replay passed at 195 and 145 gold. The cap earned one extra speed point on this run. Three curled fingers are visible around the [raised handle](Game/Art/Proof/hunter-grip.png) and the [rectangle briefing](Game/Art/Proof/rectangle-brief.png) shows its matching tablet. The [Hunter and Juniper](Game/Art/Proof/appraisal-smiles.png) each show one curved lower lip. Flying coins can briefly cross the faces. The [rig check](Game/Tests/loupe.py) samples the reach between poses as well as the endpoints. These views cover the default angle.

**Creator playtest · 0.7.0.** The creator tried both shape hunts and reported that they worked well. No per-object grades or timings were reported. They requested combinations with separate scores.

**Generated controls · 0.8.0, Windows, 2026-12-27.** The [paired trial](Game/Tests/colour_device.py) ran both local Qwen observers on each of eight plain coloured discs and rectangles. All eight received two strong grades. The two observations together took 1.77–1.98 seconds after warm-up. These timings exclude camera use and cutout processing. The [scoring checks](Game/Tests/ColourChecks.cs) cover all nine possible grade combinations. [Controller tests](Game/Tests/colour_transport.py) check identical pixels, incomplete judgements and the grade order on the link.

**Installed playtest · 0.8.0, Windows, Unity 6000.6.12f1 ARM64, PICO 6.3.1 emulator, 2026-12-27.** All four synthetic rounds completed. A blank view invited another attempt on the same clock. The first cap appeared beside Ember. Replay cleared it and the next hunts used the colour token with cutouts disabled. Both seats received one payout per round. The final totals were 214 for Ember and 251 for Juniper. The automated run never opened the Eye.

| Request | Generated offering | Colour | Outline | Speed | Ember | Juniper |
|---|---|---:|---:|---:|---:|---:|
| [Red and round](Game/Art/Proof/pair-red-and-round.png) | Red cap | 40 | 40 | 16 | 96 | 74 |
| [Red and rectangular](Game/Art/Proof/pair-shape-only.png) | Blue square | 0 | 40 | 19 | 59 | 51 |
| Blue and round | Same blue square | 40 | 0 | 19 | 59 | 53 |
| Blue and rectangular | Red cap | 0 | 0 | 0 | 0 | 73 |

**Creator playtest · 0.8.0, PC-assisted PICO emulator, 2026-12-27.** The creator tried combined hunts with the red bottle cap and other objects, found that scoring worked well and considers Appraisal complete as a game mode. No individual scores, timings or accuracy counts were reported for this session. Extra colours and shapes are secondary. This closes the mode for the current prototype. The scripted opponent, native camera and remote sharing still need separate work.

### PS3 Eye cutout study

**Observed · Windows PC.** The [standalone panel](<Experiments/Try Shield Lab.cmd>) prompts SlimSAM at the centre of a 384 px square. On a synthetic disc partly covered by a rounded rectangle the first mask included the disc centre and excluded the tested rectangle and background pixels. A separate PS3 Eye check delivered a fresh frame and completed inference in 1.42 s after model loading. No visual quality assessment was made on that live frame. No game, headset or remote sharing involved.

**Creator trials · Windows PC, PS3 Eye, standalone Shield Lab.** Five centre-only first masks took 0.99–1.15 s each. The creator found the speed acceptable. Both red cap views were recognizable. One had a notch where fingers covered the rim. The blue packet also lost part of its gripped edge. The clear glass lost a large section and the jar produced only a fragment. Selecting the second jar mask recovered more of the label but included background outside the jar. These are observations from five views of four objects. No screenshots were added to the project.

**Deferred by creator.** Revisit finger occlusion and transparent objects after the round playtest. Compare the same item resting on a surface and held by its edge. Check for lost detail and visible surroundings, including through transparent surfaces. A mask cannot recover hidden pixels or guarantee privacy. Keep judging independent of cutout quality and default to the illustrated fallback for an unsuitable reveal.

## Acceptance cases

See [M1 results](#m1-results) for automated coverage. T01, real camera errors, dialogue variation, cross-device synchronization and T08 need separate playtests.

| ID | Scenario | Expected result |
|---|---|---|
| T01 | Object obscures fingers | Player can present it without a precise grab. The ring does not block the object. |
| T02 | Crop is unclear or camera access denied | Clear retry or fallback guidance. No false negative grade, hidden upload or unapproved photo reveal. |
| T03 | Run the four scoring examples | Gold totals are 92, 76, 54 and 0. |
| T04 | Change Elder dialogue or return malformed grades | Dialogue leaves totals unchanged. Invalid grades trigger error handling. |
| T05 | Submit at deadline, then one tick late. Add inference delay. | On-time entry earns match points only. Late entry is rejected. Inference delay changes no score. |
| T06 | Duplicate submission, retry or reconnect | One award per player per round. Both clients see the same ledger. |
| T07 | One player passes or disconnects | Remaining players finish. No early reveal of locked offerings. |
| T08 | View dragons across the table | Players can distinguish hopeful, proud, offended and delighted reactions without captions. |
| T09 | Hear a brief in MR | Without coaching, players search their surroundings, can still find the prompt and hold a real object towards the Elder. |
| T09a | Rehearse only the opening | Both dragons stay in the room as the viewer turns. The knight appears during the request. The timer starts after Juniper departs. The request follows larger turns. Finding something or timing out permits replay without taking a picture. |
| T09b | Offer a colour find from away from F | Offer works without pinch. F's entrance never delays capture. The player can retake, confirm or pass. An unclear view keeps the original deadline. A clear miss stays sealed until judgement. |
| T10 | Finish first | The player knows when to put the object down. Nobody sees another find or grade before the hunt closes. |
| T11 | Reunite before scoring | With approved imagery, each viewer can name the friend's find and a distinctive detail before the verdict. At the podium each recognizes their own dragon and what earned gold. |
| T12 | Decline imagery or reject a missing, clipped or background-revealing cutout | No unapproved image reaches a peer. The illustrated reveal proceeds with the same accepted time and grade. Use synthetic failures for repeatable tests. |
| T13 | Play two Appraisal colours in sequence | The player can explain the visible match and speed awards. Each award lands once. The second hunt starts with the new request, a fresh clock and no lingering offering or verdict. |
| T14 | Confirm an object with a distinctive mark, then disable the local cutout for another round | The first find appears upright at Ember's verdict and totals. Replay clears it. The second round falls back to the judged colour token. Scoring is independent of mask availability. |
| T15 | Look at the Hunter's loupe while idle, raising it, inspecting and reacting | The handle stays in the paw and the moustache never pokes through the metal rim. Check the default view and a close side angle. The laughing dragons should each have a single lower lip. |
| T16 | Choose Round and advance to Rectangular | A cap and square can both earn full match points on their respective hunts. Compare an oval, a clear miss and a cropped object. Check that retry preserves the clock and changing prompts keeps the totals. |
| T17 | Try both, either and neither attribute on the same two objects | The podium separates colour and shape for each seat. Reversing the matched attribute reverses the two marks. A double miss earns zero. A retry retains the clock. No grades appear before the reveal. |
| T18 | Offer a cap, ring, pen and a surprise find to the Collector | The player can explain why a find helps the knight and how the same find might fare as a wand. Record whether disagreements concern the observation or the ruling. |
| T19 | Compare Ember’s direct cutout and prop lift with matching, misleading and unknown objects | The prop suggests a plausible way to carry the actual find. A misleading prop can fall back to a parcel. Keep timing, grade and image permissions unchanged. |

## Decision log

| ID | Status | Decision or next evidence |
|---|---|---|
| D01 | Agreed | First-person dragon identity, remote friends, competitive and creative challenges. |
| D02 | Agreed | B anchors player design. Preserve A–C variety and B's expression range. |
| D03 | Agreed direction | Associate F with Appraisal, D with Interpretation and Riddle, E with Royal Commission and Defence. |
| D04 | Open | Compare rotating specialists and host-selected weights after a mixed match is playable. |
| D05 | Agreed | Proceed with the PC bridge for emulator development after user-confirmed live video. Verify native capture independently on hardware. |
| D06 | Open | Select a scoring rubric after repeated examples and player feedback. Decide how to handle appeals. |
| D07 | Agreed direction | Evaluate a VLM because M1 missed a yellow sponge and counted background pixels. Prefer headset-local inference. Consider a cloud option for the hackathon, subject to a separate data decision. |
| D08 | Agreed | Continue PC testing with Qwen before integrating into Unity. Keep the submitted square alongside its verdict for a single screenshot. |
| D09 | Agreed | Inspect each offering privately on submission, allow unclear-image retries, then score all seats together. The animated ceremony is a design direction. |
| D10 | Agreed direction | Keep the cast and animation. Bring the Elder and friends into the room, hunt and present in first person, reunite before judging, then see your own dragon at awards. Plan for more than two players. |
| D11 | Preferred direction | The creator chose a carried prop followed by a magical cutout. Elder positioning, imagery consent, headset feasibility and player limit remain open. |
| D12 | Agreed | The creator found [PC cutout speed](#ps3-eye-cutout-study) acceptable. Defer finger and transparency improvements and focus on the playable round. |
| D13 | Agreed | Let the creator play the gathering, animated request and first-person hunt in the emulator before adding an offering. The voice, timing and spatial placements are playtest choices. |
| D14 | Agreed direction | The creator accepted the gathering concept and floating timer in the emulator. Defer hand tracking. Finish Appraisal first because its visible criteria are simple to test and extend. The later podium playtest is recorded below. |
| D15 | Agreed | Build the complete Appraisal round through payout and leave it ready for the creator to test with the PS3 Eye. [Synthetic results](#appraisal-playtest) cover the revised flow. The creator accepted the basic round in D17. |
| D16 | Agreed direction | The creator accepted the Appraisal loop. Refine the local podium with their own offering and correct the loupe pose. Sharing camera imagery with other players remains undecided. |
| D17 | Agreed direction | The creator confirmed the podium cutout, accepted basic Appraisal and requested expansion to other colours or shapes. The Round and Rectangular playtests are recorded above. |
| D18 | Agreed direction | Following both shape trials, combine colours with shapes and let the Elder score each attribute separately. Use the existing equal-weight rule for this experiment. |
| D19 | Agreed direction | The creator accepted combined scoring after trying real objects. Appraisal is complete for this prototype. Additional colours and shapes have secondary priority. |
| D20 | Open | Discuss Interpretation and choosing props for real finds. Compare a carried prop followed by the local cutout for Ember. Model changes and sharing imagery remain undecided. |

When a decision changes, revise the affected section and its acceptance cases together. Keep stable IDs for future handoffs. Record the reason and evidence in this table so the next contributor can resume without reconstructing the discussion.
