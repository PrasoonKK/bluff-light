"""Phase 0: download the six DatedGPT base models and the small modern model. Run after `. .\\env.ps1`."""
import hashlib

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

# Main dated family since DatedGPT failed the Day 3 gate. Versions fixed because these run their own model code;
# all six have the same code and tokenizer. The second value is Hugging Face's fingerprint of the weights file.
PIT = {
    2024: ("71fe135d8e936bf899832094a063b18bbe9c2416", "38072fc6b67258ff7e58edd951508106b5b89c1daf7700c80ebd030c03c7451e"),
    2014: ("b5403d6fa0dd5cbc3d0619dbf49605935fd28437", "8c49c509eb4d6053e33228cd3e51a45d3246e1e51de3a7754e5a3fe0d3d951e1"),
    2016: ("c15a07ff87548607ac1addd9b5a54d9f9960a2ca", "0c334768a1d8f4a9de4aae4352d1a862e63a78c6b15e1a5be8c8506f84aa0aef"),
    2018: ("9bba5a6507f61a0903ed6f55e841fafba420b8d9", "7800b00e863397206ffb326a81d69d75f19ffbff58e34f6940fc28aaaaa4fd62"),
    2020: ("7d733359a9f93ce10ffb7e1e02f8bea8c1bbc0a2", "332d7d186a4eec0c9a0a2f5fd00aaa6670fe306f07e4fd916ebde4d576068067"),
    2022: ("360b0fcffa3648f45b801ab7610a06aa72397889", "932b14a41afcb723368785cf6189adcb37ee13938e6f75ed4c8acc2c5146ae34"),
}
for year, (revision, fingerprint) in PIT.items():
    path = snapshot_download(f"Diamegs/PIT-4B-{year}12", revision=revision)
    with open(f"{path}/model.safetensors", "rb") as f:
        ok = hashlib.file_digest(f, "sha256").hexdigest() == fingerprint
    print(f"PIT-4B-{year}", path, "undamaged" if ok else "DAMAGED: fingerprint differs", flush=True)
