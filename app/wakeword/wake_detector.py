"""
wake_detector.py
Continuous "Hey Jarvis" wake word detection using openWakeWord.
Blocks quietly in the background until the wake word is heard.
"""

import sounddevice as sd
from openwakeword.model import Model

from app.utils.logger import logger


class WakeDetector:

    def __init__(self, wakeword="hey_jarvis", threshold=0.5):

        self.threshold = threshold
        self.sample_rate = 16000
        self.chunk_size = 1280

        try:
            self.model = Model(wakeword_models=[wakeword], inference_framework="onnx")
            self.available = True
        except Exception as e:
            logger.error(f"Wake word model failed to load: {e}")
            self.available = False

    def wait_for_wake_word(self):

        if not self.available:
            return

        print("\n(Listening for 'Hey Jarvis'...)")

        stream = sd.InputStream(
            samplerate=self.sample_rate,
            channels=1,
            dtype="int16",
            blocksize=self.chunk_size
        )

        with stream:
            while True:
                audio, _ = stream.read(self.chunk_size)
                audio = audio.flatten()

                predictions = self.model.predict(audio)

                for name, score in predictions.items():
                    if score > self.threshold:
                        print(f"(Wake word detected: {name}, score {score:.2f})")
                        self.model.reset()
                        return


wake_detector = WakeDetector()