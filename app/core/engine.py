from app.config.settings import settings
from app.utils.logger import logger


class JarvisEngine:

    def __init__(self):
        logger.info(f"Starting {settings.app_name} v{settings.version}")

    def start(self):

        from app.voice.voice_manager import voice

        voice.speak("Jarvis Engine Started.")

        while True:

            command = voice.listen()

            if command == "":
                continue

            if "stop" in command:
                voice.speak("Goodbye.")
                break

            voice.speak(f"You said {command}")


engine = JarvisEngine()