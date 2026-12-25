# Run before any project work:  . .\env.ps1
# Downloads (models, libraries) go in models/, which is not in the repository.
$store = Join-Path $PSScriptRoot "models"
$env:HF_HOME = "$store\huggingface"
$env:PIP_CACHE_DIR = "$store\pip"
$env:TORCH_HOME = "$store\torch"
if (Test-Path "$store\.venv\Scripts\Activate.ps1") { . "$store\.venv\Scripts\Activate.ps1" }
