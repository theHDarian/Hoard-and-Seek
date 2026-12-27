# Local judge comparison

Use this PC experiment to compare one confirmed PS3 Eye still across the C# colour classifier and two Qwen3-VL 4B approaches, Revised and Hybrid. The installed Unity game continues to use the original scorer. This experiment runs separately from Unity, ADB and the emulator.

## Run on the development machine

1. Close other camera clients. Double-click [Compare Judges.cmd](<Compare Judges.cmd>). Allow time for Qwen to load and warm up with a generated square. The camera stays off.
2. Pick a colour. Use **Start camera**, then **Freeze square**. Inspect the still. Use **Retake** to replace it.
3. Choose **Should match** when the object is mainly the chosen colour or has a large panel of it, **Should miss** when it has only a tiny accent or none of that colour, **Poor image** when the object cannot be seen well enough, or **Unsure** for a debatable answer. Unsure runs all prompts without changing the accuracy denominator. This sends the frozen square to the local comparison. The judges do not see the expected outcome.
4. Choose **Second look** for another angle of the same object. The Elder suggests this on disagreement or a difficult view. Tilt the item, freeze and select **Offer second view**. The target and expected answer remain locked and the results show first → second. The second submission has no separate score. Use **Retake** before confirming a second view to reframe it. There is no third submission.
5. The submitted square stays on screen beside the three results for one screenshot. **Show measured area** outlines the inset sampled by Hybrid. This overlay never enters inference. **Next test** clears it and opens the camera. **Clear image** removes it without restarting capture. Repeat from another angle and include a negative control. Try a grey object in front of a matching background, then swap the colours. Keep the same target. Close the panel to unload Qwen.

Live view and unconfirmed review each time out after 60 seconds. Submitted results have no timer. A failed exposure check skips inference and counts as an exposure retry. A missing or malformed model response counts as an incomplete comparison. The UI shows the number of correct first views out of labelled trials, excluding Unsure and exposure retries.

## Local setup

The reference PC uses Windows x64, Vulkan, a Radeon RX 6700 XT with 12 GB VRAM, Python 3.15 with Tk, the .NET 10 SDK, and FFmpeg with DirectShow. The panel loads one model. GPU memory and timings can change substantially with a running game. The launchers currently use [the project machine layout](../GAME_DESIGN.md#local-environment). Adapt `BASE`, the FFmpeg path and the DirectShow device name in [play.py](Host/play.py) and the matching root in [Setup-Vision.ps1](Setup-Vision.ps1) for another machine.

To install only the model runtime and weights, review the [llama.cpp Vulkan release](https://github.com/ggml-org/llama.cpp/releases/tag/b13723), [Qwen model card](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF), [Gemma model card](https://huggingface.co/google/gemma-4-E2B-it-qat-q4_0-gguf) and their terms. Run the following from this directory. The first command downloads about 7.7 GB on a new machine and checks the archive and four model file hashes. Model files and runtimes stay outside Git.

```powershell
.\Setup-Vision.ps1
dotnet build Tests\Checks.csproj
python -B Tests\vision.py
python -B Tests\panel.py
python -B Tests\prompt_trials.py
python -B Tests\hue_trials.py
```

Run `python -B Tests\paired.py` to compare Revised and Hybrid on the same 22 generated cases without the live exposure guard. Run `python -B Tests\combined.py` for the combined prompt alone on all 22 generated cases. The panel test uses a hidden window and a generated frame. The last two commands run 17 tuning cases and five additional generated colour checks with all three Qwen prompts. Columns after the divider are M1, original, strict and size-based. To reproduce the earlier eight-case comparison with Gemma, use python -B Tests\vision.py --models. Close the interactive panel first to avoid loading models twice.

## How scoring works

Revised uses the Combined layout rules without colour examples. The constrained response still allows teal. The target and expectation are hidden from both Qwen calls. The PC gives strong credit for a dominant match, partial for a substantial secondary panel, absent for a miss and retry for an unclear item. Both strong and partial count as matches. See the [proposed colour rules](../GAME_DESIGN.md#colour-boundaries).

[Hybrid](Host/hybrid.py) shares that exact answer. A second independent Qwen request locates the entire item on the same lossless square. The PC trims 1/16 from each edge of the rectangle and averages 3 × 3 pixel blocks before measuring hue. The percentage includes neutral and unclassified blocks in the denominator. This is a rectangle, so gaps, glare, fingers and background can affect the result.

Experimental rules give strong credit at 50% target coverage and promote a miss to partial at 22%. A strong answer with under 5% target coverage and at least 60% of another tracked colour requests a retry. Otherwise weak colour evidence preserves Qwen's grade. An unclear object or a box narrower or shorter than 24 pixels requests a retry. A malformed box leaves Hybrid incomplete. A displayed 0% with partial credit means Qwen supplied the match.

[The model client](Host/judges.py) runs each local server on a separate loopback port with a per-process key. Revised timing covers the first inference. Hybrid timing includes that same inference plus localization and pixel analysis. They exclude exposure, preview and server startup. The C# timing includes launching the test executable. These are PC measurements. Headset performance is untested.

[The panel](Host/compare.py) uses memory for the image and displays short model descriptions locally. No image or description is written to the results file. The aggregate summary includes first-view counts by target/expectation/grade, retries and inference times, plus the transitions between first and second Hybrid grades. A new panel session in this comparison replaces the previous summary at the first submitted trial. No cloud endpoint or provider account is needed.
