import os
from pydub import AudioSegment


def merge_mp3s_in_directory(root_dir, output_path):
    mp3_files = []

    # Traverse directories recursively
    for root, dirs, files in os.walk(root_dir):
        # Sort files for a consistent merge order
        for file in sorted(files):
            if file.lower().endswith(".mp3"):
                mp3_files.append(os.path.join(root, file))

    if not mp3_files:
        print("No MP3 files found.")
        return

    print(f"Found {len(mp3_files)} MP3 files. Merging...")

    combined = AudioSegment.empty()

    for mp3_path in mp3_files:
        try:
            audio = AudioSegment.from_mp3(mp3_path)
            combined += audio
        except Exception as e:
            print(f"Error processing {mp3_path}: {e}")

    # Export the combined audio
    combined.export(output_path, format="mp3")
    print(f"Successfully merged into {output_path}")


if __name__ == "__main__":
    source_directory =  r"C:\Users\JediKnight\Downloads\priest"
    output_file = os.path.join(source_directory, "merged.mp3")
    merge_mp3s_in_directory(source_directory, output_file)
