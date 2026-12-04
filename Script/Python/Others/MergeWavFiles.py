import os
import wave


def merge_wav_files(source_dir, output_file):
    wav_files = []

    # Traverse directory tree using os.walk
    for root, dirs, files in os.walk(source_dir):
        # Sort files if a specific order is needed
        for file in sorted(files):
            if file.lower().endswith(".wav"):
                wav_files.append(os.path.join(root, file))

    if not wav_files:
        print("No .wav files found.")
        return

    data = []
    params = None

    # Read all wav files
    for wav_path in wav_files:
        print(f"Adding: {wav_path}")
        with wave.open(wav_path, "rb") as w_in:
            if params is None:
                params = w_in.getparams()
            else:
                # Ensure parameters (channels, sample width, framerate) match
                if w_in.getparams()[:3] != params[:3]:
                    raise ValueError(
                        f"File {wav_path} has incompatible audio parameters."
                    )
            data.append(w_in.readframes(w_in.getnframes()))

    # Write combined audio to output file
    with wave.open(output_file, "wb") as w_out:
        w_out.setparams(params)
        for frame_data in data:
            w_out.writeframes(frame_data)

    print(f"Successfully merged {len(wav_files)} files into {output_file}")


if __name__ == "__main__":
    source_directory = r"C:\Users\JediKnight\Documents\FMOD Studio\ECR\Assets\DOW\2\Voiceovers\CSM"
    output_wav_path = os.path.join(source_directory, "merged.wav")
    merge_wav_files(source_directory, output_wav_path)
