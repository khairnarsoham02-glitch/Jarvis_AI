"""
speaker.py
Text-To-Speech — Natural online voice (Edge TTS) with offline fallback (pyttsx3)
Detects the language of the text and picks a matching voice automatically.
"""

import os
import asyncio
import re
import tempfile
import threading
import pyttsx3
import edge_tts
import pygame
from langdetect import detect, LangDetectException

from app.utils.logger import logger


class Speaker:

    def __init__(self):

        self.voice_map = {
            "en": "en-US-AndrewMultilingualNeural",
            "hi": "hi-IN-MadhurNeural",
            "mr": "mr-IN-AarohiNeural",
            "ta": "ta-IN-PallaviNeural",
            "te": "te-IN-MohanNeural",
            "ur": "ur-PK-AsadNeural",
            "es": "es-ES-AlvaroNeural",
            "fr": "fr-FR-HenriNeural",
            "de": "de-DE-ConradNeural",
            "ar": "ar-SA-HamedNeural",
            "ja": "ja-JP-KeitaNeural",
            "ko": "ko-KR-InJoonNeural",
            "zh-cn": "zh-CN-XiaoxiaoNeural",
            "ru": "ru-RU-DmitryNeural",
            "pt": "pt-BR-AntonioNeural",
            "it": "it-IT-DiegoNeural",
            "tr": "tr-TR-AhmetNeural",
            "vi": "vi-VN-HoaiMyNeural",
            "th": "th-TH-PremwadeeNeural",
        }

        self.default_voice = self.voice_map["en"]

        self._stop_flag = threading.Event()

        pygame.mixer.init()

    def _clean_for_speech(self, text: str) -> str:

        text = re.sub(r"```[\s\S]*?```", " code block omitted. ", text)
        text = re.sub(r"`([^`]+)`", r"\1", text)
        text = re.sub(r"\*\*([^*]+)\*\*", r"\1", text)
        text = re.sub(r"\*([^*]+)\*", r"\1", text)
        text = re.sub(r"#{1,6}\s*", "", text)
        text = re.sub(r"^[\-\*\+]\s+", "", text, flags=re.MULTILINE)
        text = re.sub(r"\n{2,}", ". ", text)
        text = re.sub(r"\n", " ", text)
        text = re.sub(r"\s{2,}", " ", text)

        return text.strip()

    def _pick_voice(self, text: str, language_hint: str = "english") -> str:

        hint_map = {"hindi": "hi", "marathi": "mr", "english": "en"}

        try:
            detected = detect(text)
        except LangDetectException:
            detected = hint_map.get(language_hint, "en")

        if detected in ("hi", "mr") and language_hint in ("hindi", "marathi"):
            detected = hint_map[language_hint]

        return self.voice_map.get(detected, self.default_voice)

    def speak(self, text: str, language_hint: str = "english"):

        self._stop_flag.clear()

        text = self._clean_for_speech(text)

        print(f"Jarvis: {text}")

        voice = self._pick_voice(text, language_hint)

        if self._speak_online(text, voice):
            print("[Voice: online - natural]")
            return

        print("[Voice: offline fallback - robotic]")
        self._speak_offline(text)

    def interrupt(self):
        self._stop_flag.set()
        try:
            pygame.mixer.music.stop()
        except Exception:
            pass

    def _speak_online(self, text: str, voice: str) -> bool:

        try:
            temp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
            path = temp.name
            temp.close()

            asyncio.run(self._generate_speech(text, path, voice))

            pygame.mixer.music.load(path)
            pygame.mixer.music.play()

            while pygame.mixer.music.get_busy():
                if self._stop_flag.is_set():
                    pygame.mixer.music.stop()
                    break
                pygame.time.wait(50)

            pygame.mixer.music.unload()
            os.remove(path)

            return True

        except Exception as e:
            logger.error(f"Online voice failed (voice={voice}), falling back to offline: {e}")
            return False

    async def _generate_speech(self, text: str, path: str, voice: str):
        communicate = edge_tts.Communicate(text, voice, rate="+0%")
        await communicate.save(path)

    def _speak_offline(self, text: str):

        try:
            engine = pyttsx3.init()

            voices = engine.getProperty("voices")
            engine.setProperty("voice", voices[1].id)
            engine.setProperty("rate", 170)
            engine.setProperty("volume", 1.0)

            engine.say(text)
            engine.runAndWait()
            engine.stop()

        except Exception as e:
            logger.error(f"Offline voice also failed: {e}")