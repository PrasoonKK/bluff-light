# Run before any project work:  . .\env.ps1
# Keeps downloads inside this folder instead of your user profile.
$env:HF_HOME = "$PSScriptRoot\.cache\huggingface"
$env:PIP_CACHE_DIR = "$PSScriptRoot\.cache\pip"
$env:TORCH_HOME = "$PSScriptRoot\.cache\torch"
if (Test-Path "$PSScriptRoot\.venv\Scripts\Activate.ps1") { . "$PSScriptRoot\.venv\Scripts\Activate.ps1" }
