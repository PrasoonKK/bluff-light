"""Phase 0: download the six DatedGPT base models. Run after `. .\\env.ps1`."""
from huggingface_hub import snapshot_download

for year in (2014, 2016, 2018, 2020, 2022, 2024):
    path = snapshot_download(f"datedgpt/datedgpt-{year}-base")
    print(year, path, flush=True)
