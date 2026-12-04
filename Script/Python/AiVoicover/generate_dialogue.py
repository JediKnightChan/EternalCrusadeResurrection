#!/usr/bin/env python3
"""
Batch-generate Forge of the Molten Vein dialogue using Coqui XTTS-v2.

Usage:
    python generate_dialogue.py forge_dialogue.json
    python generate_dialogue.py forge_dialogue.json --output-dir generated --device cpu
    python generate_dialogue.py forge_dialogue.json --only OPEN_001 W1_001
    python generate_dialogue.py forge_dialogue.json --overwrite

Speaker WAV paths in JSON are resolved relative to the JSON file's directory.
Each line is written to its own WAV named <line-id>.wav.
"""

import argparse
import json
import re
import sys
from pathlib import Path

import torch
from TTS.api import TTS


def safe_filename(value: str) -> str:
    value = re.sub(r"[^A-Za-z0-9_.-]+", "_", value.strip())
    return value or "line"


def parse_args():
    parser = argparse.ArgumentParser(description="Batch-generate dialogue with XTTS-v2.")
    parser.add_argument("json_file", type=Path, help="Dialogue JSON file")
    parser.add_argument("--output-dir", type=Path, default=None,
                        help="Output directory (default: <JSON directory>/generated_audio)")
    parser.add_argument("--device", choices=("auto", "cpu", "cuda"), default="auto")
    parser.add_argument("--only", nargs="*", default=None,
                        help="Optional list of line IDs to generate")
    parser.add_argument("--overwrite", action="store_true",
                        help="Overwrite existing WAV files")
    parser.add_argument("--model", default=None,
                        help="Override model name from JSON")
    return parser.parse_args()


def main():
    args = parse_args()
    json_path = args.json_file.resolve()

    if not json_path.is_file():
        sys.exit(f"JSON file not found: {json_path}")

    with json_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    base_dir = json_path.parent
    output_dir = args.output_dir
    if output_dir is None:
        output_dir = base_dir / "generated_audio"
    elif not output_dir.is_absolute():
        output_dir = base_dir / output_dir
    output_dir.mkdir(parents=True, exist_ok=True)

    device = args.device
    if device == "auto":
        device = "cuda" if torch.cuda.is_available() else "cpu"
    if device == "cuda" and not torch.cuda.is_available():
        sys.exit("CUDA requested but torch.cuda.is_available() is False.")

    model_name = args.model or data.get(
        "model", "tts_models/multilingual/multi-dataset/xtts_v2"
    )
    language_default = data.get("language", "en")
    generation = data.get("generation", {})
    do_sample = bool(generation.get("do_sample", False))

    speakers = data.get("speakers", {})
    lines = data.get("lines", [])

    if not speakers:
        sys.exit('JSON must contain a "speakers" mapping.')
    if not lines:
        sys.exit('JSON must contain a non-empty "lines" array.')

    selected_ids = set(args.only) if args.only else None
    if selected_ids is not None:
        known_ids = {line.get("id") for line in lines}
        missing = selected_ids - known_ids
        if missing:
            sys.exit("Unknown line ID(s): " + ", ".join(sorted(missing)))

    # Validate all required speaker mappings and WAV files before loading the model.
    selected_lines = [
        line for line in lines
        if selected_ids is None or line.get("id") in selected_ids
    ]
    resolved_speakers = {}
    for line in selected_lines:
        speaker = line.get("speaker")
        if speaker not in speakers:
            sys.exit(f'Line {line.get("id")} uses unmapped speaker "{speaker}".')
        wav_path = Path(speakers[speaker])
        if not wav_path.is_absolute():
            wav_path = base_dir / wav_path
        wav_path = wav_path.resolve()
        if not wav_path.is_file():
            sys.exit(
                f"Reference WAV for speaker {speaker} not found: {wav_path}\n"
                f"Edit the speakers mapping in {json_path.name}."
            )
        resolved_speakers[speaker] = wav_path

    print(f"Model:  {model_name}")
    print(f"Device: {device}")
    print(f"Lines:  {len(selected_lines)}")
    print(f"Output: {output_dir}")
    print(f"Sampling: do_sample={do_sample}")
    print("Speaker references:")
    for speaker, wav_path in resolved_speakers.items():
        print(f"  {speaker}: {wav_path}")

    print("\nLoading XTTS model...")
    tts = TTS(model_name).to(device)

    failures = []
    for index, line in enumerate(selected_lines, start=1):
        line_id = safe_filename(str(line.get("id", f"line_{index:03d}")))
        speaker = line["speaker"]
        text = str(line.get("text", "")).strip()
        if not text:
            print(f"[{index}/{len(selected_lines)}] SKIP {line_id}: empty text")
            continue

        output_path = output_dir / f"{line_id}.wav"
        if output_path.exists() and not args.overwrite:
            print(f"[{index}/{len(selected_lines)}] SKIP {line_id}: already exists")
            continue

        print(f"[{index}/{len(selected_lines)}] {line_id} [{speaker}]")
        print(f"  {text}")

        try:
            # With do_sample=False, sampling-only parameters are deliberately omitted.
            tts.tts_to_file(
                text=text,
                speaker_wav=str(resolved_speakers[speaker]),
                language=line.get("language", language_default),
                file_path=str(output_path),
                do_sample=do_sample,
            )
        except Exception as exc:
            failures.append((line_id, str(exc)))
            print(f"  ERROR: {exc}")
            continue

        print(f"  -> {output_path}")

    if failures:
        print(f"\nFinished with {len(failures)} error(s):")
        for line_id, error in failures:
            print(f"  {line_id}: {error}")
        sys.exit(1)

    print("\nDone.")


if __name__ == "__main__":
    main()
