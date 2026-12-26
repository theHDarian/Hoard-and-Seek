# Local judge comparison

Use this PC experiment to compare one confirmed PS3 Eye still across the C# colour classifier, Qwen3-VL 4B Instruct (Q4_K_M) and Gemma 4 E2B IT (QAT Q4_0). The installed Unity game continues to use the original scorer. This experiment runs separately from Unity, ADB and the emulator.

## Run on the development machine

1. Close other camera clients. Double-click [Compare Judges.cmd](<Compare Judges.cmd>). Allow time for both models to load and warm up with a generated square. The camera stays off.
2. Pick a colour. Use **Start camera**, then **Freeze square**. Inspect the still. Use **Retake** to replace it.
3. Choose **Should match** when the object clearly contains the chosen colour, **Should miss** when it clearly does not, or **Unclear** when a new frame is warranted. This sends the frozen square to the local comparison. The judges do not see the expected outcome.
4. Read the three results. Repeat from another angle and include a negative control. Try a grey object in front of a matching background, then swap the colours. Keep the same target. Close the panel to unload the models.

Camera and review each time out after 60 seconds. An image that fails the existing exposure check is discarded before inference and counted as an exposure retry. A missing or malformed model response counts as an incomplete comparison. The UI shows the running number correct out of all completed trial attempts.

## Local setup

The reference PC uses Windows x64, Vulkan, a Radeon RX 6700 XT with 12 GB VRAM, Python 3.15 with Tk, the .NET 10 SDK, and FFmpeg with DirectShow. Both models stay loaded. GPU memory and timings can change substantially with a running game. The launchers currently use [the project machine layout](../GAME_DESIGN.md#local-environment). Adapt `BASE`, the FFmpeg path and the DirectShow device name in [play.py](Host/play.py) and the matching root in [Setup-Vision.ps1](Setup-Vision.ps1) for another machine.

To install only the model runtime and weights, review the [llama.cpp Vulkan release](https://github.com/ggml-org/llama.cpp/releases/tag/b13723), [Qwen model card](https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF), [Gemma model card](https://huggingface.co/google/gemma-4-E2B-it-qat-q4_0-gguf) and their terms. Run the following from this directory. The first command downloads about 7.7 GB on a new machine and checks the archive and four model file hashes. Model files and runtimes stay outside Git.

```powershell
.\Setup-Vision.ps1
dotnet build Tests\Checks.csproj
python -B Tests\vision.py
python -B Tests\vision.py --models
```

The last command runs only generated controls, including an intentionally covered lens, with the raw model answers exposed for diagnosis. Close the interactive panel first to avoid loading both models twice.

## How scoring works

Both VLMs receive the same lossless 384 × 384 square and a fixed instruction. Neither receives the target colour. The output has a short object label, dominant colour and one secondary colour. The PC assigns strong for a dominant match, partial for a secondary match, absent for a miss and retry for an unclear main colour. Both strong and partial count as matches in the live comparison. The eight synthetic controls instead require exact grades.

[The model client](Host/judges.py) runs each local server on a separate loopback port with a per-process key. The clients run sequentially and swap order between trials. Timings measure each request from sending the prepared image to decoding the answer. They exclude exposure, preview and server startup. The C# timing includes launching the test executable. This is a PC comparison, not a headset frame-rate measurement.

[The panel](Host/compare.py) uses memory for the image and displays short model descriptions locally. No image or description is written to the results file. The aggregate summary includes counts by target/expectation/grade, retries and inference times. A new panel session replaces the previous summary at the first submitted trial. No cloud endpoint or provider account is needed.
