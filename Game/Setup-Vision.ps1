# Optional Windows PC experiment. Run explicitly after reviewing the model cards.
$ErrorActionPreference = 'Stop'
$base = 'D:\SpaceProgram'
$models = Join-Path $base 'Models\HoardVision'
$runtime = Join-Path $base 'Tools\HoardVision\b13723'
$downloads = Join-Path $base 'Downloads'
New-Item -ItemType Directory -Force -Path $models,$downloads | Out-Null

function Get-VerifiedVisionFile([string]$url,[string]$path,[string]$sha) {
    if (Test-Path -LiteralPath $path) {
        if ((Get-FileHash -LiteralPath $path).Hash -ne $sha) { throw "Existing file differs at $path" }
        return
    }
    Write-Host "Fetching $path"
    $partial = "$path.part"
    & curl.exe -fsSL --proto '=https' --proto-redir '=https' --retry 3 -C - -o $partial $url
    if ($LASTEXITCODE) { throw "Download failed for $path" }
    if ((Get-FileHash -LiteralPath $partial).Hash -ne $sha) { throw "Checksum mismatch for $partial" }
    Move-Item -LiteralPath $partial -Destination $path
}

$asset = 'llama-b13723-bin-win-vulkan-x64.zip'
$zip = Join-Path $downloads $asset
Get-VerifiedVisionFile "https://github.com/ggml-org/llama.cpp/releases/download/b13723/$asset" $zip '739307e99597efa807d3690d4a3ead65d5a2239006b55f6073b507b4a58776a0'
if (!(Test-Path -LiteralPath $runtime)) {
    Expand-Archive -LiteralPath $zip -DestinationPath $runtime
}
if (!(Test-Path -LiteralPath "$runtime\llama-server.exe")) { throw "Cannot find llama-server.exe in $runtime" }

$qwen = 'https://huggingface.co/unsloth/Qwen3-VL-4B-Instruct-GGUF/resolve/00c00da0690c4b14b5539b02c4ea5d7c9102b35e'
$gemma = 'https://huggingface.co/google/gemma-4-E2B-it-qat-q4_0-gguf/resolve/675cff42a74c774d6cb76f76d8eacb49b48c9b93'
Get-VerifiedVisionFile "$qwen/Qwen3-VL-4B-Instruct-Q4_K_M.gguf?download=1" "$models\Qwen3-VL-4B-Instruct-Q4_K_M.gguf" 'D4DCD426BFBA75752A312B266B80FEC8136FBACA13C62D93B7AC41FA67F0492B'
Get-VerifiedVisionFile "$qwen/mmproj-F16.gguf?download=true" "$models\mmproj-F16.gguf" '1B9F4E92F0FBDA14D7D7B58BAED86039B8A980FE503D9D6A9393F25C0028F1FC'
Get-VerifiedVisionFile "$gemma/gemma-4-E2B_q4_0-it.gguf?download=true" "$models\gemma-4-E2B_q4_0-it.gguf" 'FA401B55B07EE70A54C6DAE3903C783A6E65064312529EA57175CB5F8DEC6634'
Get-VerifiedVisionFile "$gemma/gemma-4-E2B-it-mmproj.gguf?download=true" "$models\gemma-4-E2B-it-mmproj.gguf" '021059CCE659FE7F9170D5599761D7BBAF644B798DAB9503ACA30DC43E6BEB14'
Write-Host 'Files verified. Open Compare Judges.cmd to start the local trial.'
