"""
screen_reader.py
Lets JARVIS "see" the screen - takes a screenshot and asks Gemini (vision-capable)
to describe it, find errors, or answer questions about it.
"""

import os
import io
import time

from PIL import ImageGrab
from dotenv import load_dotenv
from google import genai
from google.genai import types

from app.utils.logger import logger
from app.ui.overlay import screen_overlay

load_dotenv()


class ScreenReader:

    def __init__(self):

        self.model = "gemini-flash-latest"

        gemini_key = os.getenv("GEMINI_API_KEY")
        self.client = genai.Client(api_key=gemini_key) if gemini_key else None

    def _capture_screenshot_bytes(self) -> bytes:

        screenshot = ImageGrab.grab()
        screenshot.thumbnail((1280, 1280))

        buffer = io.BytesIO()
        screenshot.save(buffer, format="JPEG", quality=80)

        return buffer.getvalue()

    def read_screen(self, question: str = "", language_hint: str = "english") -> str:

        if not self.client:
            return "Screen reading needs a Gemini API key, which isn't set up right now."

        language_name = {
            "english": "English",
            "hindi": "Hindi",
            "marathi": "Marathi",
        }.get(language_hint, "English")

        base = question.strip() or "Describe what is visible on this screen and mention anything important like errors."

        prompt = (
            base +
            f" Answer in {language_name}, in 2 to 4 short spoken sentences only, "
            "like you're explaining out loud to someone next to you. Do NOT use "
            "markdown, headers, bullet points, asterisks, or code blocks - plain "
            "conversational sentences only."
        )

        try:
            image_bytes = self._capture_screenshot_bytes()

            start = time.time()

            response = self.client.models.generate_content(
                model=self.model,
                contents=[
                    types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                    prompt
                ]
            )

            reply = response.text

            print(f"Screen Vision Time (Gemini): {time.time() - start:.2f} sec")

            return reply.strip()

        except Exception as e:
            logger.error(f"Screen reading failed: {e}")
            return (
                "Sorry, I couldn't read your screen right now. "
                "Gemini might be temporarily unavailable or the daily limit was hit."
            )


screen_reader = ScreenReader()