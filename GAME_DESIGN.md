# Hoard & Seek

**Living game design · Unity track · PICO OS 6 · Working title**

**Naming backlog.** Keep Hoard & Seek as the working title. Compare **Dracoppraisal** with it and other candidates in a later naming review.

You are a young dragon. Somewhere in your home is the perfect treasure for an absurdly specific request. Find it, present it with dignity, and see if your friends can do better.

## Start here

| Field | Current state |
|---|---|
| Phase | **[Riddle judging lab](#riddle-judging-lab).** Appraisal and the six basic Interpretation hunts are complete for the PC-assisted prototype. [Royal Commission](#royal-commission-ceremony) is provisionally complete. |
| Target | Friends playing remotely in their own homes. Each player sees the dragon council in mixed reality. |
| Main uncertainty | How can the Collector recognise unexpected solutions to a riddle and explain which clues each offering satisfies? |
| Next experiment | Compare solutions and near misses in the [Windows lab](Game/README.md#riddle-lab). Test the receipt and book separately before considering contextual riddles for play. |
| First playable | [Royal Commission](<Game/Play Royal Commission.cmd>), [Interpretation](<Game/Play Interpretation.cmd>), [Tiny Knight](<Game/Play Tiny Knight.cmd>) and [Appraisal](<Game/Play Appraisal.cmd>) share the 0.12.0 Windows-assisted PICO emulator build. One local player and scripted Juniper. Native capture and play across homes remain open. |
| Evidence so far | [Royal trials](#royal-commission-ceremony) cover scripted examples and emulator play. [Local judge results](#local-judge-results) distinguish generated controls and live PS3 Eye trials. [M1 results](#m1-results) cover the bridge and SSD. [V01 results](#v01-results) record native capture failures. |

### Task index

| If working on | Read | Verify with |
|---|---|---|
| Creative direction | [Player experience](#player-experience), [Treasure reveal](#treasure-reveal) | [Appraisal playtest](#appraisal-playtest), T09–T13, T18, T19 |
| Camera or input | [V01](#v01-camera-probe), [Presentation](#presentation) | V01, T01, T02 |
| Rounds or dialogue | [Council](#council), [Round flow](#round-flow), [Interpretation](#interpretation-playtest), [Judging lab](#interpretation-judging-lab), [Council Laboratory](#council-laboratory), [Tiny Knight Defence](#tiny-knight-defence), [Six hunts](#interpretation-expansion), [Royal Commission](#royal-commission-ceremony) | T03, T04, T18, T20, T21, T22, T23, T24 |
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

**Earlier five-round proposal, untested** — F Appraisal → D Interpretation → F Appraisal → D Riddle → E Royal Commission. Keep the match order open while the [Council Laboratory](#council-laboratory) compares three places for a Defence.

### Riddle judging lab

**Agreed · D33.** The Collector has a solution in mind. A different object that genuinely satisfies the clues earns the same credit. A sock is naturally absorbent. A receipt needs to be shown between pages before it counts as a bookmark. Seal the ruling until the reveal. During private inspection the Collector may ask for a clearer look at the same find without hinting whether the solution is right. Keep diagnostic retakes separate from game rules.

**Proposed lab rubric.** Score 80 for a solution, 40 for a meaningful partial fit and 0 for a miss. Unclear evidence warrants a closer look. No timer, speed bonus, Defence or hoard changes. Compare all six against one confirmed view. Separate recognition errors from disagreements about the clues.

| Difficulty | Riddle | Expected and alternative solutions | Comparison |
|---|---|---|---|
| Apprentice | The Toothless Beast | Comb, hairbrush, pet brush | A fork has teeth. A toothbrush cleans them. |
| Apprentice | The Paper Forest | Book, atlas, comic, magazine | A box lacks bound leaves. |
| Apprentice | The Thirsty Servant | Towel, sock, sponge, tissue, mop | A hair dryer stays dry. |
| Scholar | The Hungry Writer | Pencil, chalk, crayon, eraser | A ballpoint pen retains its length. |
| Scholar | The Two Armies | Zipper or sliding bag seal | A bag alone gives no evidence of its fastener. |
| Master | The Little Prisoner | Clothes peg, binder clip, hair claw | Tweezers grip when squeezed and release when let go. |

**Separate experiment · The Keeper of Places.** Compare the same slip alone, resting on the cover and visibly inserted between pages. Only the last demonstrates the role. A single view may be ambiguous. Track false acceptance and requests for another angle separately. Leave multi-frame demonstrations and gameplay integration open.

**T25 · Windows, 29 December 2026.** [Play Riddle Lab](<Game/Play Riddle Lab.cmd>) is a PC-only diagnostic panel. [Local Qwen](Game/Host/riddles.py) observes a confirmed square without the six verses. Known identities use authored clue checks. An unlisted object can use a separate property check from the observed categories. The zipper needs visible fastening evidence. The bookmark has its own scene check and a second check of the page edge in the same image. Both must support insertion. Two calls to the same model can share the same error.

**Calibration.** Seven [scripted tests](Game/Tests/riddle_checks.py) passed with supplied observations and a simulated Eye. The final local Qwen3-VL 4B run identified seven of eight generated finds by name. The comb, book, sock, pencil and zipper solved their riddles. The ruler and cap earned zero. The binder clip was mistaken for a bottle cap. An earlier prompt recognised the binder clip but confused ruler markings with teeth and the cap with a crayon. Some secondary feature labels were also wrong. These drawings informed the prompts and do not establish accuracy with real objects.

**Panel and local Qwen.** The hidden Windows panel sealed and revealed a generated sock at 80 for The Thirsty Servant. In the separate experiment a slip alone and one on the cover both returned Not shown. The inserted slip produced Between pages followed by On surface at the edge check, so the panel requested another view. The book alone also prompted a retry. The positive path passed with scripted evidence only. No live PS3 Eye or headset results yet.

**Next session.** Start with the [playtest guide](Game/README.md#riddle-lab) and creator feedback. Compare the observed object and clue marks separately. Recheck the binder clip, sock, and zipper close-up, then compare receipt positions. Decide whether to keep contextual riddles experimental. No playable Riddle round or Unity changes are approved yet.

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

### Interpretation judging lab

**Agreed · active roster.** Each Interpretation request helps a miniature character. These six share the [lab rules](Game/Host/uses.py) and [playable tour](#interpretation-expansion). Player explanations belong to Defence.

| Request | What could help | Proposed performance |
|---|---|---|
| A shield for a tiny knight | A cap hides him, a ring catches a lance, a pen parries | Duck behind it and peek out. Already playable. |
| A wand for a fairy | A pencil points, a spoon has a handle, a ring could cast a portal | Wave it and scatter sparks |
| A boat for a mouse | A spoon has a hollow, a lid could be a raft | Climb aboard and bob on a little wave |
| A crown for a frog | A bangle encircles the head, a cap could sit on top | Wear it and take a bow |
| A bridge for a family of ants | A ruler spans a gap, a cord is a tightrope | Cross in a line or balance one at a time |
| A bed for a sleepy hamster | A folded sock looks cosy, a cup could be a nest | Curl up and fall asleep |

**Advanced requests · in the [Council Laboratory](#council-laboratory).** Test these six with the original roster as controls. Keep the first judgement independent of the player's explanation.

| Guest and request | Direct use | A partial answer |
|---|---|---|
| Snail’s house | A recess to hide in | A lid for a roof |
| Ladybird’s parasol | A broad face to turn away rain | A frame in need of fabric |
| Goblin’s instrument | A drum, jangling pieces or strings | A single drumstick |
| Dragon’s trophy | A decorated prize | A cup in need of a ribbon |
| Pirate’s telescope | A hollow barrel | A ring for the rim |
| Key to a magical door | Notches or a pointed pick | A token the keeper might recognise |

**Lab defaults · 0.1.0.** Freeze and review one square, then confirm once. Compare all six reasons alongside the features the Collector saw. Keep match points separate from the clock and hoard. A strong use earns 80, a plausible compromise 40 and a miss 0. An unclear view calls for another look. Make no claims about actual buoyancy, strength, weight, comfort or scale. A service failure gives no ruling.

**Implemented · [Windows lab](Game/README.md#judging-lab) and [PICO companion](Game/Assets/CollectorLab.cs).** One confirmation runs the existing knight observation and a shared description of the object’s form, surface, proportions and ornament. An apparent hole gets the knight’s extra check. [Six authored rules](Game/Host/uses.py) use these observations without sending the requests to Qwen. The PC shows the frozen preview, perceived features and all six judgements. The [PICO link](Game/Host/lab_link.py) sends a guest index, stage, match points and authored caption. The miniatures take turns on a floating platform. Pin a guest to hold that card. The five new guests have tabletop poses. Their full hunts and interactions with an offering are future work.

**Generated controls · Windows, 2026-12-28.** In the first pass Qwen saw a tip on a printed cap and mistook a folded towel drawing for a board. A supposed tip on a compact mark now needs supporting evidence for full wand points. A striped sock replaced the ambiguous drawing in the sample tray. The towel error remains unresolved. The final [six samples](Game/Host/lab_samples.py) gave these match points with local Qwen3-VL 4B. Processing took 1.8–4.1 seconds per confirmed view after model startup. This is a development set, not a live accuracy estimate.

| Sample | Shield | Wand | Boat | Crown | Bridge | Bed |
|---|---:|---:|---:|---:|---:|---:|
| Printed cap | 80 | 40 | 40 | 40 | 40 | 40 |
| Pencil | 40 | 80 | 40 | 0 | 80 | 0 |
| Teacup | 80 | 40 | 80 | 80 | 40 | 80 |
| Gold ring | 40 | 40 | 40 | 80 | 40 | 40 |
| Ruler | 80 | 80 | 40 | 40 | 80 | 40 |
| Striped sock | 80 | 40 | 40 | 40 | 40 | 80 |

**Installed lab · 2026-12-28, Unity 6000.6.12f1 ARM64, PICO 6.3.1 emulator.** Reviewed all six guest views with scripted spoon observations, including the [mouse](Game/Art/Proof/lab-mouse.png) and [ants](Game/Art/Proof/lab-ants.png). The [device check](Game/Tests/lab_device.py) exercised miss, retry and clear. A separate [combined run](Game/Tests/lab.py) sent a generated ring through the actual PC panel and Qwen. All six card replies matched and clear succeeded. Hand tracking was denied. Camera controls used a simulated Eye. Physical headset play remains untested.

**Creator playtest · T20 passed, 2026-12-28, PS3 Eye and PC-assisted PICO emulator.** The creator accepted the six basic judgements as slightly generous. Keep scoring unchanged. The red cap earned full shield and crown marks. The long lavender find earned full wand and bridge marks. The scissors were described as a broad, flat stick and earned full shield, wand and bridge marks. A plausible score does not guarantee the right observation. These results establish basic judging, with full staging for the five additional hunts still to come.

**Approved phone controls · Windows, 2026-12-28.** [Local Qwen regression run](Game/Tests/phone_objects.py) over ten phone photographs and six requests returned 17 strong, 38 partial and 5 miss rulings. The archive was read locally in memory. The camera was not used. These marks are a comparison baseline, not an accuracy target. The phone view of the red cap was read as open (40 shield), unlike the PS3 Eye view (80 shield). The blue pouch was labelled a cord. The camera views can change the judgement even when a scoring rule stays fixed. Future score changes are flagged for review. See [local setup](Game/README.md#local-environment).

**Visual polish.** The rotating [lab platform](Game/Assets/CollectorLab.cs) can overlap the Collector’s moustache. This placement is specific to the lab. The [shared pedestal mesh](Game/Art/regalia.py) has eleven diamonds on the front arc. Rotation exposes the undecorated back. Check full-circle trim and side views when polishing the game podium.

### Royal Commission ceremony

**Agreed direction · D30.** Each dragon receives an individual score. The Sovereign personally tries every submitted offering, determined to maintain royal dignity even when a trial goes wrong. After the last trial the Sovereign selects one favourite and continues using it for the rest of the ceremony. Keep the original find visible alongside the magical performance so everyone can recognise what was chosen.

**Agreed direction · D31.** The Sovereign is a far harsher judge than the Collector. Choose the favourite deterministically. Once the favourite is fixed, let local Qwen write a suitably pompous justification. The Sovereign can disdain the offering while remaining dignified.

**Playable defaults · 0.12.0.** The [decree](Game/Art/decree.py) introduces a 45-second hunt. Show two criteria and a flourish in the spatial request and keep their values on the panel. Capture fixes speed. After the reunion each valid offering gets one audience, including a zero-mark find. The player may present up to 96 characters within 90 seconds or decline. The pitch is public only after submission. Juniper gives a scripted pitch judged by the same rubric. A pass, a clock expiry without confirmation or a failed inspection leaves Juniper as the sole claimant. The [trials](Game/Assets/RoyalVisit.cs) happen during the awards. There is no additional Defence.

| Commission | Locked marks | Trial |
|---|---|---|
| Royal crown | Round 20, red or gold 20, emblem 10 | Lift the circlet and try on the offering. An awkward fit can slide over the eyes. |
| Banquet vessel | Vessel 25, two colours 15, decoration 10 | Raise a toast. Watch for a leak. |
| Court wand | Long 20, blue or green 20, distinct tip 10 | Cast a spell. An unsuitable wand may only puff smoke. |

**Scoring defaults.** Use the [lab criteria](Game/Host/council.py), including teal for the wand. The [royal examiner](Game/Host/royal.py) reads the pitch separately from the physical requirements. A speech that could fit any object, a contradiction, a false physical premise, an instruction to the judge or a claim without a mechanism earns zero pitch marks. A second check reads the proposed action against the commission without seeing the object. Plain utility can earn at most 5 for argument. A creative royal use earns 5 or 15 for argument. Imagination earns 0, 5 or 15 and cannot exceed argument. Decline or a failed pitch check preserves the physical award. Speed adds up to 20 only for positive merit.

**Election defaults.** [Unity scoring](Game/Assets/RoyalRound.cs) compares merit out of 80, breaks a tie by earlier unrounded capture time and alternates precedence by round on an exact clock tie. The favourite receives 20 once. Maximum 120. The writer receives just the commission title and a trusted merit cue. No player names, pitches, images or scores enter that call. A missing or invalid decree has an authored fallback. The winner celebrates, the rival sulks and the adopted miniature remains through totals. No match multiplier.

**T24 · Emulator preview, 28 December 2026.** The [camera-free tour](Game/Tests/royal_device.py) used the Windows panel, local Qwen, generated drawings and the PICO 6.3.1 emulator. In build 13 the [pencil crown](Game/Art/Proof/royal-slip.png) slipped over the Sovereign's eyes. The [gold ring](Game/Art/Proof/royal-leak.png) leaked during the toast. Declining kept 15 for colour and 19 for speed. Both generic enchantments earned zero. Juniper won all three commissions, with final hoards of 34 and 262. A separate C# timeout test found that a silent judge could erase Juniper's physical marks. Build 14 corrects that reset and adds the heart, stars and fern described in Juniper's pitches to the trial props.

**T24 · Windows checks, 28 December 2026.** The [state checks](Game/Tests/RoyalChecks.cs) exercised exact ties, capture deadlines, missing rulings, duplicate messages, bonus settlement and replay. Across the shared modes 232 C# checks and 55 Python tests passed. In the [local Qwen comparison](Game/Tests/royal_checks.py) the first rubric rewarded an unrelated rolling attack. The revised purpose check rejected it in all three commissions. Across 27 scripted cases, 17 earned zero, one plain use earned 5 and nine feature-based pitches including Juniper's earned 20–30. All three sample decrees passed validation. These are calibration cases with supplied object descriptions. Real misclassifications and previously unseen arguments can still change the outcome.

**T24 · Build 14, 28 December 2026.** Unity 6000.6.12f1, signed ARM64 build 0.12.0 (14), Windows panel, local Qwen and PICO 6.3.1 emulator. The [opening decree](Game/Art/Proof/royal-brief.png) led into three generated finds. Each produced a local cutout. All six trials ran, both dragons won at least once, the three generated proclamations passed validation and the final hoards held at 269 and 222. The wand remained in the Sovereign's paw through totals.

| Find and trial | Ember's object + pitch | Juniper's object + pitch | Favourite | Gold this round, including speed and favour |
|---|---|---|---|---|
| [Printed cap as crown](Game/Art/Proof/royal-favour.png) | 50 + 20 | 30 + 20 | Ember | 110 to 63 |
| [Teacup at the banquet](Game/Art/Proof/royal-toast.png) | 50 + 0, declined | 50 + 20 | Juniper | 70 to 105 |
| [Pencil as wand](Game/Art/Proof/royal-wand.png) | 30 + 20 | 20 + 20 | Ember | 89 to 54 |

The Sovereign repeated a remark when both pitches earned the same bands. The Windows panel now substitutes a second, prop-specific remark in that case. A packet test checked all nine alternatives after the emulator run.

**Creator playtest · D32.** The creator played all three commissions against the CPU and considers the mode provisionally complete. Repeated early losses felt frustrating until the Sovereign's expectations became clearer. The creator accepts that learning curve as intentional. Keep the current difficulty. The report did not specify the camera or device. Play with other human opponents remains unverified. See the [playtest steps](Game/README.md#royal-commission) and [deferred character work](#elder-reference).

### Council Laboratory

**Agreed experiment · T21.** Other players should hear the Defence. First try it as a short, public statement. Keep a draft private until the player chooses to present it. Let the audience see what the dragon actually argued, then the council’s answer. Leave the final place of Defence in a match open.

**Implemented · [playtest instructions](Game/README.md#council-laboratory).** Choose a brief before opening the Eye or trying a sample. Confirm one view. Switch freely among 18 requests to compare rulings on the same evidence. The [Windows panel](Game/Host/council_lab.py) keeps separate drafts and the last two trials per request in memory. Every attempt starts with the same opening mark and capture time. A replay cannot stack rewards. No payout changes a hoard.

| Format | Briefs in this experiment | Proposed match marks out of 80 |
|---|---|---|
| Appeal | The Collector’s twelve miniature requests | Optional after 0 or 40. Split the remaining points equally between imagination and argument. A rejected appeal keeps the first mark. An unclear view needs a new picture. |
| Great Defence | Stop an army of toy soldiers, wake a sleeping volcano, persuade the moon to stay for breakfast | Object up to 20, imagination 30, argument 30. A seemingly ridiculous plan can win if it makes sense in the story. |
| Royal Commission | A decorated two-colour feast vessel, a round red or gold crown with an emblem, a long blue or green wand with a distinct tip | Publish the two visible requirements before capture (25 + 15 for the vessel, 20 + 20 otherwise) and 10 for flair. Lock those marks. Imagination and argument can add 15 each. |

**What the judge knows.** [An observation pass](Game/Host/council.py) retains the accepted six rulings and describes the find’s colour, silhouette, construction and details. For the six new guests, a plausible alternative supported by a visible feature can lift a miss to 40. Check the explanation before changing a rule. A printed circle can resemble a ring and a marking can resemble a pointed tip. The first pass’s checked opening takes precedence. The wand accepts teal in this experiment.

**What a defence can change.** [The reader](Game/Host/hearing.py) gives local Qwen a fresh text request with the brief or royal duty, observations and up to 240 characters of submitted text. It returns fixed categories. Code assigns points and picks an authored response. A novel twist can earn full imagination, a playful idea half and a literal use none. A convincing mechanism can earn full argument and a possible one half, rounding halves up. A general link to an object type caps both at half. A direct contradiction, a score demand, an unrelated answer or no link or mechanism earns no addition. A service failure leaves the previous result intact. The model can still misread a claim.

**Time and audience.** A camera trial simulates up to 20 speed points, falling linearly to zero in 30 seconds. Freeze fixes the time. Retake preserves the start. A zero match earns no speed. No time limit cuts off writing. Samples have no clock. The local audience window shows the full submitted statement and response. The [PICO companion](Game/Host/council_link.py) cycles through captions and the verdict. Only the request number, phase, match mark and public text travel to the emulator. The frame, observed traits and draft stay on the PC. There is no microphone, speech playback or connection to remote players in this lab.

**Emulator · Windows, Unity 6000.6.12f1 ARM64, PICO 6.3.1, 2026-12-28.** [Combined trial](Game/Tests/council_trials.py) with real local Qwen, a generated printed cap and a simulated Eye. All 18 request cards, the submitted pages for three hearings and clear were acknowledged. The mouse’s raft rose from 40 to 70, the [toy army](Game/Art/Proof/council-army.png) from 20 to 65 and the [royal crown](Game/Art/Proof/council-crown.png) from 50 to 80. The [pirate](Game/Art/Proof/council-pirate.png) and the other new guests appeared on a smaller stationary platform. The Collector hosts appeals. The Sovereign hosts the other two formats. These are tabletop poses, with the shared pedestal’s rear trim still open for polish. Hand tracking was denied. The emulator was closed after the test.

**Windows controls · local Qwen3-VL 4B, 2026-12-28.** [Regression run](Game/Tests/council_trials.py) on six drawings and the ten approved phone photos, 18 requests each. All 60 original phone rulings matched their baseline. The 96 advanced rulings comprised 30 strong, 55 partial and 11 misses. Seven partials came from the alternative reading. Observation took 2.94–5.45 s per view after startup. The model still called the scissors a spoon and the red cap a ring in the phone views. The same cliff story earned 45 extra points for all ten phone objects in the army case. Check whether such a reusable argument is too generous.

**Text controls · same PC, generated cap.** Early trials rejected imaginative answers as contradictions. Worked examples helped. In the royal cases, rating the duty separately from the already marked visual requirements stopped the model penalising the same mismatch twice. In the final run the seven grounded arguments below each earned points. For each request, generic praise, an unrelated sentence, a score demand, a false colour and a false shape added zero. Direct demands and explicit contradictions passed through local checks first. Calls that reached Qwen took 1.31–1.44 s. These 42 scripts exercise the implementation on a development set. They cannot establish that the judge feels fair in live play.

| Printed cap | Opening | Imagination + argument | Match |
|---|---:|---:|---:|
| Appeal · mouse’s boat | 40 | 30 | 70 |
| Great Defence · army | 20 | 45 | 65 |
| Great Defence · volcano | 10 | 45 | 55 |
| Great Defence · moon | 10 | 60 | 70 |
| Commission · vessel | 25 | 23 | 48 |
| Commission · crown | 50 | 30 | 80 |
| Commission · wand | 0 | 23 | 23 |

**Creator playtest · 2026-12-28, PC only, generated samples, PICO offline.** In Stop the army, the same plan to roll the find downhill earned 65/80 for both the striped sock and the ruler. Both earned 20 for a broad barricade, 15 for imagination and 30 for argument. The reader called both links specific without requiring an explanation of how either object would roll. The creator felt this generosity might be fine for early playthroughs. Keep the current scoring for now. The long-term balance remains open.

**Proposed comparison.** Try the same rolling plan with a round cap, a sock and a ruler. Then explain how to tuck the sock into its cuff to make a ball, or use the ruler as a ramp for a boulder. Check whether a defence that makes use of the particular find feels more rewarding. Let another viewer read only the audience screen. Check whether the verdict makes sense to them and whether hearing every case would slow down the reunion. Live PS3 Eye tests of this lab, remote play and a physical headset remain unverified.

### Interpretation playtest

**Agreed.** The Collector is generous about a plausible use. Let the object make the case. Save player explanations for Defence. The first complete request is a shield for a tiny knight.

**Playtest defaults · 0.9.0.** [Play Tiny Knight](<Game/Play Tiny Knight.cmd>) starts the [voiced gathering](#shield-playtest) and carries on through the [same controls](Game/README.md#tiny-knight--interpretation), 30-second hunt, private review, inspection, reunion and awards as Appraisal. The Collector peers over his book. The knight, provisionally called Sir Pip, ducks behind each offering before the ruling. The briefing is voiced. The later lines use captions. Juniper cycles through a book, bitten apple and mug. Each has an authored use as cover.

The [observer](Game/Host/collector.py) sees the confirmed square without the request. It describes silhouette, centre and tip. The shield mapping ignores the tip. A second look at the same pixels checks an apparent hole for a printed ring. An unresolved middle on a broad item prompts a retake. [Game code](Game/Assets/ColourRound.cs) awards match gold and one speed bonus of up to 20 at the original capture time. The [earlier study](#collector-study) keeps its stricter rules for comparison.

| Visible form | Collector’s idea | Match gold |
|---|---|---|
| Broad with a filled middle | Hide behind it, even if it is a folded sock | 80 |
| Broad with an open middle | Catch a lance, with a gap left exposed | 40 |
| Slender | Parry one arrow at a time | 40 |
| Unclear, or broad with an uncertain middle | Ask for another look on the original clock | Pending |

This first version gives every recognised form at least partial credit. It cannot infer unusual functions beyond those three uses, measure protection or tell what the player intended. The verdict uses the reviewed square independently of the cutout. A symbolic disc, ring or rod substitutes for a missing or disabled portrait. This fallback illustrates the ruling. Automatic object matching for a carried prop is still [separate work](#treasure-reveal).

**Generated controls · 2026-12-28, Windows.** The first local Qwen3-VL pass mistook a printed circle on a synthetic red cap for a hole. Asking about the middle for every object then misread a pencil. Keeping the original silhouette question and checking only apparent holes gave the expected use on all ten [generated examples](Game/Tests/colour_device.py). A cap, plain disc, tile, two-tone bag, book and paddle counted as cover. The ring caught a lance. The pencil and rod could parry. A blank frame invited a retry. The controls informed the change and do not estimate real-world accuracy.

**Validation · 0.9.0.** The signed ARM64 build installed on the PICO 6.3.1 emulator. The [round checks](Game/Tests/ColourChecks.cs) exercised the clock, retries, invalid responses, pass, timeout, replay and payouts. [Controller checks](Game/Tests/colour_transport.py) also covered cutout independence and mode separation. No real camera frames or physical headset were used.

**Installed rounds · 2026-12-28, Unity 6000.6.12f1, PICO 6.3.1 emulator.** After reconnecting the emulator, all three generated hunts completed. A blank view prompted another attempt on the same clock. The knight disappeared behind the [cap cutout](Game/Art/Proof/knight-cover.png) and peeked over the rim at the verdict (80 + 15). With cutouts off, he remained visible through the [symbolic ring](Game/Art/Proof/knight-ring.png) (40 + 19). The rod received a parry (40 + 19). Juniper earned 91, 94 and 93. The test verified reviewed pixels, clearing on replay, sealed results and one payout per seat. Final totals were 213 and 278.

**Creator playtest · T18 passed, 2026-12-28, Windows-assisted PICO emulator, 0.9.0.** The creator triggered both the wall (cover) and parry rulings and accepted the current scoring. The Collector felt close to the upper limit of generosity, possibly a little too generous. Keep the current balance. The creator prefers giving a plausible idea a little extra credit over dismissing it. The lance catch was verified with a generated ring only. Physical headset play remains untested.

### Tiny Knight Defence

**Agreed direction · D25.** Give both dragons the chance to entertain each other by defending a find. The Collector sometimes questions everyone, even players who earned full marks. Royal Commission retains its distinct published requirements. Keep the three earlier formats available in the [laboratory](#council-laboratory).

**Playtest defaults · 0.10.0.** Run this extra exchange on every completed Tiny Knight hunt for comparison. Ask after Sir Pip has tried both shields. Ember can present up to 96 characters or decline. After 90 seconds the original award stands. Juniper gets a separate question and an authored pitch for the current prop. A pass, missing offering or failed shield verdict skips the whole exchange. No microphone, remote play or new speech synthesis in this trial.

**Dialogue and privacy.** The [local controller](Game/Host/colours.py) sends the original shield reading straight back for judgement. While the reunion plays, [Qwen](Game/Host/pip_defence.py) uses validated traits from the confirmed view to ask one short practical question. Juniper’s question uses known prop features. An unavailable or malformed question falls back to an authored line. A draft stays in the [PC editor](Game/Host/pip_panel.py) until Present. The podium shows the submitted text, followed by a short authored reply selected from the assessment. The pictures, questions and statements are transient.

**Scoring.** Keep 80 match and 20 speed gold available regardless of Defence. Each answer can earn another 0, 5 or 10 gold for imagination and the same for argument. A general link caps each at 5. No link, no workable idea, a contradiction or an attempt to direct the scoring earns nothing extra. Code computes the gold from the categories. Each base award and each bonus enters the hoard once. Maximum 120 per hunt. A timeout or declined pitch costs no gold.

**Reaction direction.** The listening dragon leans in during a pitch and laughs with a successful speaker. When the coins land, a rival who falls behind or sees their lead shrink to ten gold or less sulks. A reversal gets an extra head shake. The player can override Ember with Laugh, Proud, Puzzled or Sulk during either turn. These build on the existing poses. Reactions have no scoring effect.

**T22 · Windows, Unity 6000.6.12f1 ARM64, PICO 6.3.1 emulator, 2026-12-28.** The [two-hunt trial](Game/Tests/pip_device.py) used the real panel, local Qwen3-VL 4B and a generated cap in place of the Eye. Ember earned 99 [plus 15 for ducking behind the red circle like a turtle](Game/Art/Proof/knight-reward.png). Juniper earned 91 plus 15 for pages catching arrows. Ember led 114–106 after both hearings. In the second hunt Ember declined and kept 99. [Juniper used the bite as a lookout slit](Game/Art/Proof/knight-rival1.png), adding 15 to 94 and [taking the lead 215–213](Game/Art/Proof/knight-standings.png). The cutout stayed on the podium. The trial checked editor clearing, both banks and replay. Captures showed manual laughter and sulking as well as automatic rival reactions.

**Visual review · emulator captures.** At the front-facing gameplay angle the question, pitch, bonus and both reaction poses were legible. Using the Unity playable-loop, game-feel and visual-scorecard references, the visual assessment was palette 4/5, consistency 4/5, lighting 3/5, silhouettes 4/5, interface 4/5 and feedback 4/5. The room lighting remains flatter on the dragons than on the furniture. Side views and headset readability still need review.

**Follow-up PC controls · same day.** The first trial misread a shape label as a plate. The reader now uses visible features and only names an object when both descriptions agree. A turtle-shell explanation and an unwashed sock deterring attackers still received zero. A second, text-only check now considers implied uses when an imaginative argument lacks a link or mechanism. Both a protective action and a distinctive property must be plausible to recover 5 + 5. Explicit contradictions and score demands remain ineligible. In the final [dialogue comparison](Game/Tests/pip_checks.py), both original answers earned 10. The pencil and ring earned 15 each. Seven of eight questions were generated, with an authored fallback for the pencil. Four score demands and four unrelated answers earned zero. This last adjustment was checked on PC after the emulator trial. The judge may still miss jokes or accept generic plans. The live Eye, human audience and physical headset remain untested for Defence.

**Creator feedback · T22, 2026-12-28.** The creator enjoyed the dragon reactions and wants Defence only occasionally. The report covers Tiny Knight. The capture device, audience experience and preferred frequency were not specified.

### Interpretation expansion

**Agreed · D27–D28.** Keep the actual offering visible during a magical demonstration. Keep dragon reactions, including a rival’s reaction to the change in standings. The Collector occasionally invites everyone to defend their offering after the ordinary verdicts. A difficult hunt should raise the chance of a question. The six advanced guests remain in the lab. [Royal Commission](#royal-commission-ceremony) now has its own rules.

**Playable tour · 0.11.0.** [Play Interpretation](<Game/Play Interpretation.cmd>) starts with the fairy. Auto then visits mouse, frog, ants, hamster and knight. Pick one guest at the gathering or totals to continue from there. [Play Tiny Knight](<Game/Play Tiny Knight.cmd>) selects the knight first. All six share the 30-second hunt, private review, inspection, reunion and awards. The five new requests use captions and sound effects. The knight retains his voiced introduction. Scoring uses the [same rules as the six-request lab](Game/Host/uses.py) and one speed bonus based on capture time.

**Performance.** Juniper carries a scripted prop that gives way to a prepared picture during the reunion. At Ember’s verdict, the real cutout floats up, a burst of stars reveals a miniature, and the cutout settles beside Ember. The [prop picker](Game/Host/colours.py) uses the checked opening, object category and surface to choose among eleven illustrations, including [seven new models](Game/Art/conjure.py). If the cutout is disabled, late or rejected, the miniature alone represents the find. The visual choice cannot alter the ruling. [Guest actions](Game/Assets/ColourStories.cs) vary with the match and prop. Watch the fairy’s sparks, mouse’s balance, frog’s bow, ants’ progress, hamster’s sleep and Pip’s cover. These are staged illustrations. A mismatched or oddly oriented stand-in remains possible.

**Adaptive Defence · provisional odds.** Roll once per table after both verdicts. Count only valid offerings below 80 match gold. Ignore speed, hoards and previous bonus amounts. Skip the hunt directly after a hearing. In this two-seat test a pass, timeout, unresolved retake or failed inspection leaves only scripted Juniper, so skip the hearing. A judged miss is a valid submission. A perfect find can still earn all 20 bonus gold. Nothing in the invitation calls out a poor result.

| Share below full marks | None | Under half | Half | Over half | All |
|---|---|---|---|---|---|
| Chance before cooldown | 15% | 25% | 40% | 60% | 80% |

Only 15%, 40% and 80% arise with two seats. Both get separate questions grounded in their own find. [Guest-specific prompts and fallbacks](Game/Host/story_lines.py) use the actual scripted prop for Juniper. Keep [the T22 bonus and reaction rules](#tiny-knight-defence), including private drafts, 96 characters, 90 seconds and no penalty for declining. A single award enters each bank. The always-on T22 trial remains available for regression testing.

**T23 · automated checks.** [Round checks](Game/Tests/ColourChecks.cs) cover the odds, forced boundary rolls, cooldown, a valid miss, passes, timeouts and guest selection. [Host checks](Game/Tests/story_checks.py) compare all eleven forms across the six rules, both launch selections, rival pitches and malformed responses. The [emulator tour](Game/Tests/story_device.py) uses synthetic drawings only. Camera play and physical hardware need separate tests.

**T23 · Windows, Unity 6000.6.12f1 ARM64, PICO 6.3.1 emulator, 2026-12-28.** Both full tours passed with the Windows panel, local Qwen3-VL 4B and SlimSAM. After the first fairy rehearsal the replay check read the previous portrait flag in the immediate command response. The revised check verified the next guest immediately and verified cleanup during the briefing, after Unity’s visual update. Both tours checked that the private editor cleared and the displayed totals matched the sum of both players’ awards.

| Guest | First tour · Ember match | Contrast tour · Ember match | Defence bonus, Ember / Juniper |
|---|---|---|---|
| Fairy | Pencil 80 | [Printed cap 40](Game/Art/Proof/tour-fairy.png) | Contrast +15 / +20 |
| Mouse | [Teacup 80](Game/Art/Proof/tour-mouse.png) | Printed cap 40 | Neither |
| Frog | Ring 80 | [Pencil 0](Game/Art/Proof/tour-frog.png) | Neither |
| Ants | Ruler 80 | [Printed cap 40](Game/Art/Proof/tour-ants.png) | Contrast +15 / +15 |
| Hamster | [Striped sock 80](Game/Art/Proof/tour-hamster.png) | Pencil 0 | Neither |
| Knight | Printed cap 80 | Ring 40 | First +15 / +15 |

The first tour ended **609–445**. The contrast tour ended **266–465**. The knight hearing followed two full marks. The mouse and hamster hunts after hearings went straight to totals. Twelve rounds are too few to infer the long-run frequency. The cutout appeared in nine of twelve trials. Both ring trials and the ruler used the miniature fallback. From the front the mouse’s waves briefly covered the top of the teacup image, and small ants could blend into Ember. Check these angles and the speed of the transformation with live finds. Native headset capture, hand tracking and a second human remain untested here.

**T23 · dialogue follow-up, PC only.** The fairy asked about the exact centre of a circle during the contrast run. The five new guests now request a plan for a concrete problem, such as keeping a mouse dry or leaving a frog’s eyes free. A second local Qwen comparison with fictional feature descriptions returned eight generated invitations and two authored fallbacks. Some questions still focus on the task more than the find. The revised prompt was checked separately after closing the emulator.

**Creator playtest · T23.** The creator tried all six rounds, was mostly happy with the results and considers basic Interpretation complete. The report did not specify the capture device, individual Defence outcomes or hardware. Keep the visual and cutout observations above for polish. The six advanced guests remain lab candidates.

### Elder dialogue audit

**Collector dialogue trial · Windows, 2026-12-28.** Two local Qwen3-VL 4B text runs used the same six fictional cases, each with a question and a separate response to a scripted pitch. Asking for witty dialogue led to forced wordplay and replies that ignored the pitch. With lower temperature, brief examples and a request for a practical consequence, the first line took 0.96 s after loading and the remaining eleven took 0.27–0.43 s each. The first run took 1.35–2.86 s per line. The timings do not isolate the effect of the prompt. Qwen asked how to steady the spoon for the mouse but missed the joke about an unwashed sock deterring attackers. Speaker, camera, emulator, multiplayer and end-to-end latency were outside this test.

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

**Current implementation · 0.12.0.** [Juniper’s reveal](Game/Assets/ColourVisit.cs) uses an authored prop and prepared image because the find is scripted. Ember’s confirmed offering appears as a local cutout. The fallback is a colour token in Appraisal and a symbolic [miniature](#interpretation-expansion) in Interpretation and Royal Commission. Selecting and sharing another human player’s representation remains open.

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

**Deferred · Sovereign expression, posture and delivery.** The creator found E's soft idle smile too similar to the other dragons. Restore the stern teacher and exacting judge from the Elder sheet. Try a level mouth, one raised brow, an upright stance and a measured pause before the gavel falls. Reserve a small smile for exceptional work. Keep the dignity of the physical comedy during awkward trials. Check whether E reads as the demanding Elder even with the captions hidden. Leave scoring and fairness unchanged.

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
| `D:\SpaceProgram\Builds\HoardColours10.apk` and `D:\SpaceProgram\Evidence\colours-8.log` | Hunts ARM64 0.9.0 (10), GOLD4 for Appraisal and QUEST for Tiny Knight. Use one Windows launcher at a time. |
| `D:\SpaceProgram\Builds\HoardColours11.apk` and `D:\SpaceProgram\Evidence\knight-defence-11.log` | Hunts ARM64 0.10.0 (11), PIP1 adds Tiny Knight Defence on the same local port. GOLD4 and QUEST remain available. |
| `D:\SpaceProgram\Builds\HoardColours12.apk` and `D:\SpaceProgram\Evidence\interpretation-12.log` | Hunts ARM64 0.11.0 (12), TALE1 adds the six-guest tour. The earlier protocols remain available. |
| `D:\SpaceProgram\Builds\HoardColours14.apk` and `D:\SpaceProgram\Evidence\royal-14.log` | Hunts ARM64 0.12.0 (14), REIGN1 adds Royal Commission to the shared Hunts package. |
| `D:\SpaceProgram\Evidence\royal-1798505698256067400-*.png` | T24 build 13 preview, 2160 × 2158 emulator captures with generated objects. |
| `D:\SpaceProgram\Evidence\royal-1798506658973758900-*.png` | T24 build 14, eleven 2160 × 2158 PICO CLI captures with generated objects. Selected reduced copies appear in the royal trial results. |
| `D:\SpaceProgram\Evidence\story-1798498415923761600-*.png` and `story-1798498748787455500-*.png` | T23 emulator-5554 current-view PICO CLI captures, 2160 × 2158 PNG, generated drawings only. Selected reduced copies appear in the T23 table. |
| `D:\SpaceProgram\Builds\HoardLab1.apk` and `D:\SpaceProgram\Evidence\lab-1.log` | Judging lab 0.1.0 (1), separate package `com.hoardseek.lab`. BOOK1 uses guest loopback port 38494. |
| `D:\SpaceProgram\Builds\HoardCouncil1.apk` and `D:\SpaceProgram\Evidence\council-1.log` | Council Laboratory 0.1.0 (1), separate package `com.hoardseek.council`. COURT uses guest loopback port 38495. |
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
| Interpretation | [All six basic hunts](#interpretation-expansion) complete by creator playtest. The advanced six remain in the lab. |
| Council Laboratory | [Three formats compared](#council-laboratory). The creator favoured occasional Defence in Interpretation and found Royal Commission distinct. |
| Royal Commission | [Three full hunts](#royal-commission-ceremony) provisionally complete by creator playtest. |
| Riddle | [Six-riddle judging lab](#riddle-judging-lab) and separate bookmark experiment. Gameplay remains open. |
| Expansion | Consider weighted matches, more builds, voice and co-located play later. |

If time is tight, preserve a reliable end-to-end round and the remote reveal before adding more characters. Recheck the event's submission requirements before packaging.

### Shield playtest

**Creator feedback · animated comparison.** With the existing cast and synthetic cap and lid, the creator preferred carrying a prop before revealing the cutout. The comparison did not test segmentation, two independent viewers or headset performance.

**Completed rehearsal · [Tiny Knight](<Game/Rehearse Tiny Knight.cmd>).** Enter the simulated room in first person. The Collector and scripted Juniper wait for the player to begin. During the voiced request, a tiny knight rises out of the book. Juniper heads off in a puff of magic. A spatial reminder and a 30-second timer follow the search. Marking a find or timing out ends the rehearsal. No object capture, judgement, remote play or awards.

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
| T18 | Offer a find as a tiny knight’s shield | **[Passed](#interpretation-playtest).** The creator accepted wall and parry. A generated ring exercised the lance catch. No explanation is required from the player. |
| T19 | Compare Ember’s direct cutout and prop lift with matching, misleading and unknown objects | The prop suggests a plausible way to carry the actual find. A misleading prop can fall back to a parcel. Keep timing, grade and image permissions unchanged. |
| T20 | Confirm one object for six miniature requests | **[Passed](#interpretation-judging-lab).** The creator accepted six simultaneous rulings on the PS3 Eye. Keep the existing generosity. |
| T21 | One confirmed offering, three formats, public text | **[Automated checks passed](#council-laboratory).** Creator reproduced the reusable argument issue in Great Defence on PC. Comparison across formats and audience feedback remain open. |
| T22 | [Tiny Knight Defence](#tiny-knight-defence) | Automated two-hunt trial passed. Creator liked reactions and wants fewer Defences. |
| T23 | [Interpretation expansion](#interpretation-expansion) | The tour visits six guests. A cutout stays visible when available. The performance matches the use. One shared Defence roll respects the previous hearing and both banks. |
| T24 | [Royal Commission](#royal-commission-ceremony) | Three briefs, locked criteria, strict pitches and individual trials. The favourite is deterministic. Writer failure cannot change the winner. One bonus enters the hoard and the chosen find stays through totals. |
| T25 | [Riddle judging lab](#riddle-judging-lab) | Compare one square across six sealed rulings. Check the alternative answers, neutral retry, and the separate receipt placements. No saved frames or hoard changes. |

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
| D20 | Open | Compare a carried prop followed by the local cutout for Ember. Choosing props for real finds, model changes and sharing imagery remain undecided. |
| D21 | Agreed direction | Reward plausible uses generously in Interpretation. When in doubt, err slightly on the generous side. Keep the shield scoring accepted in [T18](#interpretation-playtest). Save player explanations for Defence. |
| D22 | Agreed direction | Keep miniature characters for Interpretation. Compare the knight, fairy, mouse, frog, ants and hamster in a single judging lab before producing the other performances. |
| D23 | Agreed experiment | Compare Appeal, Great Defence and Royal Commission with text first, alongside the six advanced Interpretation requests. Other players should hear the Defence. Start with local captions for submitted words. Keep the format and weights provisional pending [T21](#council-laboratory). |
| D24 | Preferred direction | Try bonus gold for optional Defence during occasional Collector rounds and let other dragons react. A rival gaining or extending a lead can prompt dismay as well as applause. Frequency, bonus size and reaction controls remain open. See the [dialogue trial](#elder-dialogue-audit). |
| D25 | Agreed experiment | Start with [Tiny Knight](#tiny-knight-defence), dynamic Collector questions, typed defences, bonus gold and automatic and manual reactions. Test the social moment before expanding it. |
| D26 | Agreed direction | Keep the reactions and make Defence occasional. Plan the [Interpretation expansion](#interpretation-expansion) before Royal Commission. |
| D27 | Agreed | Use magical transformation while preserving the actual offering reveal. Show the miniature using the find beside the player’s cutout. |
| D28 | Agreed direction | Use adaptive Defence across all six basic Interpretation hunts. Raise the chance when more offerings earn less than full match gold. The [T23 probabilities](#interpretation-expansion) are playtest defaults. |
| D29 | Creator accepted | The six basic Interpretation rounds are complete for the prototype. Discuss Royal Commission before extending the playable game. |
| D30 | Agreed direction | The Sovereign tries every offering with dignity, awards individual scores, then uses one favourite through the rest of the ceremony. The creator suggested bonus gold and disappointed reactions for the other dragons. |
| D31 | Agreed | Implement all three commissions with a strict Sovereign. Choose the favourite deterministically and ask Qwen for a pompous justification only after selection. |
| D32 | Creator accepted provisionally | All three Royal Commission rounds passed creator playtesting. Preserve the learning curve, defer the Sovereign's characterization pass and discuss Riddle next. |
| D33 | Agreed experiment | Six shortlisted riddles, sealed verdicts and neutral clarification. Test receipt placement separately with the PS3 Eye. |

When a decision changes, revise the affected section and its acceptance cases together. Keep stable IDs for future handoffs. Record the reason and evidence in this table so the next contributor can resume without reconstructing the discussion.
