from faster_whisper import WhisperModel

print("Loading Whisper...")

model = WhisperModel(
    "base",
    device="cpu",
    compute_type="int8"
)

print("Transcribing...")

segments, info = model.transcribe("output.wav")

print("\n========== RESULT ==========\n")

for segment in segments:
    print(segment.text)

print("\n============================")