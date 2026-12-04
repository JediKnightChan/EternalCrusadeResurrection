import json
import os

import numpy as np
from pydub import AudioSegment
from pydub.silence import split_on_silence
from scipy.signal import lfilter, resample

# ==========================================
# GLOBAL CONFIGURATION CONSTANTS
# ==========================================
# CSM Champion settings
PITCH_SHIFT_FACTOR = 0.78  # Lower numbers (0.70-0.85) = deeper, more booming voice
DISTORTION_THRESHOLD = 0.65  # Lower numbers = angrier, more clipped radio growl

# # LSM Settings
# PITCH_SHIFT_FACTOR = 0.85  # Lower numbers (0.70-0.85) = deeper, more booming voice
# DISTORTION_THRESHOLD = 0.8  # Lower numbers = angrier, more clipped radio growl

HELMET_DELAY_MS = 15  # Delay time for metallic resonance ring
HELMET_FEEDBACK = 0.40  # Intensity of the interior helmet echo
VOLUME_BOOST_DB = 4.0  # Final boost to simulate power armor speakers

# Pause Removal Filter
SILENCE_THRESH_DB = -40  # Anything below this decibel level is considered silence
MIN_SILENCE_LEN_MS = 600  # Only shorten pauses that are longer than this
KEEP_SILENCE_LEN_MS = 450  # What long pauses will be shortened down to


class VoxProcessor:
    def __init__(self):
        self.sound = None
        self.sr = None

    def load(self, input_path):
        """Loads a sound file into the processor."""
        self.sound = AudioSegment.from_file(input_path)
        self.sr = self.sound.frame_rate
        return self

    def shorten_pauses(self):
        """LAYER 1: Trims down overly long silences into natural, standardized gaps."""
        if self.sound is None:
            raise ValueError("No audio loaded. Call load() first.")

        chunks = split_on_silence(
            self.sound,
            min_silence_len=MIN_SILENCE_LEN_MS,
            silence_thresh=SILENCE_THRESH_DB,
            keep_silence=KEEP_SILENCE_LEN_MS
        )

        if chunks:
            combined = AudioSegment.empty()
            for chunk in chunks:
                combined += chunk
            self.sound = combined

        return self

    def _time_stretch_wsola(self, samples, target_length):
        """Internal helper for high-quality time-domain stretching."""
        hop_size = 256
        window_size = 1024
        window = np.hanning(window_size)

        current_length = len(samples)
        ratio = target_length / current_length

        output = np.zeros(target_length + window_size)
        weights = np.zeros(target_length + window_size)

        out_pos = 0
        while out_pos < target_length:
            in_pos = int(out_pos / ratio)
            if in_pos + window_size > current_length or out_pos + window_size > len(output):
                break

            frame = samples[in_pos:in_pos + window_size] * window
            output[out_pos:out_pos + window_size] += frame
            weights[out_pos:out_pos + window_size] += window
            out_pos += hop_size

        weights[weights == 0] = 1.0
        final_signal = output / weights
        return final_signal[:target_length]

    def apply_space_marine_filter(self):
        """LAYER 2: Applies pitch shift, time-stretch, saturation, and metallic resonance."""
        if self.sound is None:
            raise ValueError("No audio loaded. Call load() first.")

        original_sample_count = int(len(self.sound.raw_data) / (self.sound.sample_width * self.sound.channels))
        samples = np.array(self.sound.get_array_of_samples(), dtype=np.float32)

        # Ensure uniform Mono stream processing
        if self.sound.channels > 1:
            samples = samples.reshape((-1, self.sound.channels))
            samples = np.mean(samples, axis=1)

        # 1. Pitch Shift (Alters length)
        pitched_sample_count = int(original_sample_count / PITCH_SHIFT_FACTOR)
        pitched_samples = resample(samples, pitched_sample_count)

        # 2. WSOLA Time-Stretch (Restores exact length)
        samples = self._time_stretch_wsola(pitched_samples, original_sample_count)

        # 3. Radio Distortion / Saturation
        max_val = np.max(np.abs(samples)) if np.max(np.abs(samples)) > 0 else 1.0
        threshold = max_val * DISTORTION_THRESHOLD
        samples = np.clip(samples, -threshold, threshold)

        # 4. Metallic Helmet Echo (Feedback Loop)
        delay_samples = int((HELMET_DELAY_MS / 1000.0) * self.sr)
        if delay_samples > 0:
            b = [1.0]
            a = [1.0] + [0.0] * (delay_samples - 1) + [-HELMET_FEEDBACK]
            samples = lfilter(b, a, samples)

        # 5. Re-normalize to prevent clipping peaks
        max_final = np.max(np.abs(samples)) if np.max(np.abs(samples)) > 0 else 1.0
        samples = (samples / max_final) * 0.9
        output_samples = (samples * 32767).astype(np.int16)

        # Re-pack back into the pydub internal state
        self.sound = AudioSegment(
            output_samples.tobytes(),
            frame_rate=self.sr,
            sample_width=2,
            channels=1
        )
        # Apply the power-armor speaker gain boost
        self.sound = self.sound + VOLUME_BOOST_DB

        return self

    def save(self, output_path):
        """Exports the current state of the audio to disk."""
        if self.sound is None:
            raise ValueError("No audio state to save.")
        self.sound.export(output_path, format="wav")
        print(f"File successfully deployed to: {output_path}")


# ==========================================
# EXAMPLES OF MODULAR usage
# ==========================================
if __name__ == "__main__":
    sound_asset_dir = r"C:\Users\JediKnight\Documents\FMOD Studio\ECR\Assets\Dialogues\Forge"
    dialogue_file = "./data/forge_lsm_v2.json"
    speaker = "CHAOS_CHAMPION"

    # with open(dialogue_file, "r") as f:
    #     data = json.load(f)
    #     for l in data["lines"]:
    #         if l["speaker"] == "CHAOS_CHAMPION":
    #             input_file = os.path.join(sound_asset_dir, l["id"] + ".wav")
    #
    #             # Example A: Apply BOTH Layers (Shorten pauses THEN transform voice)
    #             processor = VoxProcessor()
    #             processor.load(input_file).shorten_pauses().apply_space_marine_filter().save(input_file)

    input_file = os.path.join(sound_asset_dir, "LSM_OPEN_005.wav")
    processor = VoxProcessor()
    processor.load(input_file).shorten_pauses().apply_space_marine_filter().save(input_file)
