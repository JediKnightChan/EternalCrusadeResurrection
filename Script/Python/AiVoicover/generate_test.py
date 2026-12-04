
import random
import numpy as np
import torch
from TTS.api import TTS

# ---------- Model setup ----------
device = "cuda" if torch.cuda.is_available() else "cpu"

tts = TTS(
    "tts_models/multilingual/multi-dataset/xtts_v2"
).to(device)

REFERENCE_WAV = "voices/technician.mp3"
OUTPUT_WAV = "output.wav"


def set_seed(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)


def generate(text, config):
    print("\nGeneration config:")
    for key, value in config.items():
        print(f"  {key}: {value}")

    set_seed(config["seed"])

    # Only pass sampling parameters when sampling is enabled.
    kwargs = {
        "text": text,
        "speaker_wav": REFERENCE_WAV,
        "language": "en",
        "file_path": OUTPUT_WAV,
        "temperature": config["temperature"],
        "top_k": config["top_k"],
        "top_p": config["top_p"],
        "do_sample": config["do_sample"],
    }

    tts.tts_to_file(**kwargs)
    print(f"\nSaved to {OUTPUT_WAV}")


def main():
    text = input("Enter text: ").strip()
    if not text:
        print("No text entered.")
        return

    print("\nSelect mode:")
    print("1. Random sampling config")
    print("2. Enter fixed config")
    print("3. Deterministic (no sampling)")

    mode = input("Mode [1/2/3]: ").strip()

    if mode == "1":
        # Randomize sampling settings and seed.
        # Values are experimental starting ranges, not guaranteed best settings.
        config = {
            "seed": random.randint(0, 2**31 - 1),
            "do_sample": True,
            "temperature": random.choice([0.3, 0.5, 0.65, 0.8, 1.0]),
            "top_k": random.choice([10, 25, 50, 100]),
            "top_p": random.choice([0.5, 0.7, 0.85, 0.95, 1.0]),
        }

    elif mode == "2":
        seed = int(input("Seed: "))
        temperature = float(input("Temperature (e.g. 0.65): "))
        top_k = int(input("Top-k (e.g. 50): "))
        top_p = float(input("Top-p (e.g. 0.85): "))

        config = {
            "seed": seed,
            "do_sample": True,
            "temperature": temperature,
            "top_k": top_k,
            "top_p": top_p,
        }

    elif mode == "3":
        config = {
            "seed": 42,
            "do_sample": False,
            # These are printed for clarity but aren't passed to generation.
            "temperature": None,
            "top_k": None,
            "top_p": None,
        }

        # Avoid Transformers warnings about sampling-only parameters.
        print("\nDeterministic mode: sampling parameters will be omitted.")
        set_seed(config["seed"])
        tts.tts_to_file(
            text=text,
            speaker_wav=REFERENCE_WAV,
            language="en",
            file_path=OUTPUT_WAV,
            do_sample=False,
        )
        print(f"Saved to {OUTPUT_WAV}")
        return

    else:
        print("Invalid mode.")
        return

    generate(text, config)


if __name__ == "__main__":
    main()
