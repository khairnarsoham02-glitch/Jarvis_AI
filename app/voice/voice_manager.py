import threading
import time

from app.voice.listener import listener
from app.voice.speaker import Speaker


class VoiceManager:

    def __init__(self):
        self.listener = listener
        self.speaker = Speaker()

    def speak(self, text: str, language_hint: str = "english"):
        self.speaker.speak(text, language_hint)

    def listen(self):
        return self.listener.listen()

    def speak_interruptible(self, text: str, language_hint: str = "english"):

        speak_thread = threading.Thread(
            target=self.speaker.speak, args=(text, language_hint)
        )
        speak_thread.start()

        interrupted = False
        time.sleep(0.3)

        while speak_thread.is_alive():
            if self.listener.quick_voice_check():
                self.speaker.interrupt()
                interrupted = True
                break

        speak_thread.join()

        if interrupted:
            print("(Interrupted - listening to what you're saying now...)")
            return self.listener.listen()

        return None


voice = VoiceManager()