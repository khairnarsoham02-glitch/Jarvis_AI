import sounddevice as sd
import soundfile as sf
from faster_whisper import WhisperModel
import tempfile
import os

# Load Whisper Model
print("Loading Whisper Model...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

print("Model Loaded Successfully!")

# Recording Settings
duration = 5
sample_rate = 16000

print("\nSpeak Now...")

audio = sd.rec(
    int(duration * sample_rate),
    samplerate=sample_rate,
    channels=1,
    dtype="float32"
)

sd.wait()

# Temporary File
temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
temp_path = temp_file.name
temp_file.close()   # IMPORTANT

sf.write(temp_path, audio, sample_rate)

print("Processing...")

segments, info = model.transcribe(temp_path)

print("\n========== YOU SAID ==========\n")

for segment in segments:
    print(segment.text)

print("\n==============================")

try:
    os.remove(temp_path)
except PermissionError:
    pass