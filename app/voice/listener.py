"""
listener.py
Speech-To-Text — Groq Whisper API (online, primary)
with local Faster-Whisper fallback (offline, optional)
"""

import os
import tempfile

import numpy as np
import sounddevice as sd
import soundfile as sf
from dotenv import load_dotenv
from groq import Groq

from app.utils.logger import logger

load_dotenv()

# Local offline model is optional - if it fails to import (missing system
# dependencies like 'av'), Jarvis will simply rely on the online Groq model.
try:
    from faster_whisper import WhisperModel
    LOCAL_STT_AVAILABLE = True
except Exception as e:
    WhisperModel = None
    LOCAL_STT_AVAILABLE = False
    logger.error(f"Local Whisper unavailable, will rely on online STT only: {e}")


class Listener:

    def __init__(self):

        self.local_model = None

        if LOCAL_STT_AVAILABLE:
            try:
                print("Loading Whisper Model...")
                self.local_model = WhisperModel(
                    "base",
                    device="cpu",
                    compute_type="int8"
                )
            except Exception as e:
                logger.error(f"Failed to load local Whisper model: {e}")
                self.local_model = None

        self.sample_rate = 16000
        self.duration = 6
        self.allowed_languages = {"en", "english", "hi", "hindi", "mr", "marathi"}
        self.interrupt_threshold = 0.15
        self.last_detected_language = "english"

        groq_key = os.getenv("GROQ_API_KEY")
        self.groq_client = Groq(api_key=groq_key) if groq_key else None

        if not self.groq_client and not self.local_model:
            logger.error("WARNING: Neither online nor offline STT is available!")

        self._warm_up()

        print("Listener Ready.")

    def _warm_up(self):

        if not self.local_model:
            return

        print("Warming up Whisper Model...")

        dummy_audio = np.zeros(self.sample_rate, dtype="float32")

        temp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        path = temp.name
        temp.close()

        sf.write(path, dummy_audio, self.sample_rate)

        try:
            segments, _ = self.local_model.transcribe(path, language=None, beam_size=5)
            list(segments)
        except Exception as e:
            logger.error(f"Whisper warm-up failed: {e}")

        try:
            os.remove(path)
        except Exception:
            pass

    def listen(self):

        print("\nSpeak Now...")

        audio = sd.rec(
            int(self.duration * self.sample_rate),
            samplerate=self.sample_rate,
            channels=1,
            dtype="float32"
        )

        sd.wait()

        print(f"[DEBUG] Max audio level: {audio.max():.5f}")

        temp = tempfile.NamedTemporaryFile(delete=False, suffix=".wav")
        path = temp.name
        temp.close()

        sf.write(path, audio, self.sample_rate)

        text = self._transcribe_online(path)

        if text is None:
            text = self._transcribe_offline(path)

        try:
            os.remove(path)
        except Exception:
            pass

        print(f"You: {text.strip()}")

        return text.strip().lower()

    def _transcribe_online(self, path: str):

        if not self.groq_client:
            return None

        try:
            with open(path, "rb") as audio_file:
                result = self.groq_client.audio.transcriptions.create(
                    file=audio_file,
                    model="whisper-large-v3-turbo",
                    response_format="verbose_json"
                )

            language = getattr(result, "language", None)
            if language:
                normalized = language.lower()
                if normalized in ("english", "hindi", "marathi"):
                    self.last_detected_language = normalized

            logger.info(f"Transcribed using Groq (online). Detected language: {language}")

            if language and language.lower() not in self.allowed_languages:
                print("(Ignored - unsupported language detected, likely noise)")
                return ""

            return result.text

        except Exception as e:
            logger.error(f"Online transcription failed, falling back to offline: {e}")
            return None

    def _transcribe_offline(self, path: str) -> str:

        if not self.local_model:
            logger.error("No offline STT available and online failed. Returning empty.")
            return ""

        try:
            segments, info = self.local_model.transcribe(
                path,
                language=None,
                beam_size=5
            )

            text = "".join(segment.text for segment in segments)

            logger.info(
                f"Transcribed using local model. Detected language: {info.language} "
                f"(confidence {info.language_probability:.2f})"
            )
            
            lang_map = {"en": "english", "hi": "hindi", "mr": "marathi"}
            if info.language in lang_map:
                self.last_detected_language = lang_map[info.language]

            if info.language not in {"en", "hi", "mr"}:
                return ""

            return text

        except Exception as e:
            logger.error(f"Offline transcription failed: {e}")
            return ""

    def quick_voice_check(self, sample_seconds: float = 0.2) -> bool:
        try:
            block = sd.rec(
                int(sample_seconds * self.sample_rate),
                samplerate=self.sample_rate,
                channels=1,
                dtype="float32"
            )
            sd.wait()
            volume = float(np.abs(block).mean())
            return volume > self.interrupt_threshold
        except Exception:
            return False


listener = Listener()