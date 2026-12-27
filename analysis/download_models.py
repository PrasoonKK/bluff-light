"""Phase 0: download the six DatedGPT base models and the small modern model. Run after `. .\\env.ps1`."""
from huggingface_hub import snapshot_download

for year in (2014, 2016, 2018, 2020, 2022, 2024):
    path = snapshot_download(f"datedgpt/datedgpt-{year}-base")
    print(year, path, flush=True)

# Version fixed so the weights are known to predate 31 Oct 2024 (notes/modern-model.md).
path = snapshot_download(
    "HuggingFaceTB/SmolLM2-1.7B",
    revision="effd688a12921b4cc83e3312b6feb579f70f9c71",
)
print("SmolLM2-1.7B", path, flush=True)

# Larger dated family, tried after DatedGPT failed the Day 3 gate. Version fixed because it runs its own model code.
path = snapshot_download("Diamegs/PIT-4B-202412", revision="71fe135d8e936bf899832094a063b18bbe9c2416")
print("PIT-4B-202412", path, flush=True)
