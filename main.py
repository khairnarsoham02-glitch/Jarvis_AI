from app.voice.voice_manager import voice
from app.brain.ai import ai
from app.router.intent_parser import intent_parser
from app.automation.app_launcher import launcher
from app.memory.memory_manager import memory
from app.vision.screen_reader import screen_reader
from app.utils.logger import logger
from app.ui.overlay import screen_overlay

USE_VOICE_INPUT = True
USE_WAKE_WORD = False   # turned off for now (Windows blocked a wake-word dependency) - revisit later

try:
    from app.wakeword.wake_detector import wake_detector
    WAKE_WORD_AVAILABLE = True
except Exception as e:
    wake_detector = None
    WAKE_WORD_AVAILABLE = False
    logger.error(f"Wake word unavailable, skipping: {e}")


def get_command() -> str:
    if USE_VOICE_INPUT:
        if USE_WAKE_WORD and WAKE_WORD_AVAILABLE:
            wake_detector.wait_for_wake_word()
        return voice.listen()
    return input("\nType your command: ").strip().lower()


def confirm(prompt: str) -> bool:
    voice.speak(prompt)
    reply = get_command()
    return any(word in reply for word in ["yes", "yeah", "हो", "होय", "confirm"])


def execute(intent: dict) -> str:

    action = intent.get("action", "conversation")
    value = intent.get("value", "")
    content = intent.get("content")

    if action == "open_app":
        return launcher.open_app(value)
    if action == "close_app":
        return launcher.close_app(value)
    if action == "web_search":
        return launcher.web_search(value)
    if action == "type_text":
        return launcher.type_text(value)
    if action == "create_folder":
        return launcher.create_folder(value)
    if action == "create_file":
        return launcher.create_file(value, content or "")
    if action == "remember_fact":
        return memory.remember(value)
    if action == "forget_fact":
        return memory.forget(value)
    if action == "play_video":
        return launcher.play_video(value)
    if action == "change_wallpaper":
        return launcher.change_wallpaper(value)
    if action == "read_screen":
        return screen_reader.read_screen(value, language_hint=voice.listener.last_detected_language)
    if action == "screen_mode_on":
        screen_overlay.show()
        return "Screen mode activated."

    if action == "screen_mode_off":
        screen_overlay.hide()
        return "Screen mode deactivated."
    if action == "save_contact":
        return launcher.save_contact(value, content or "")

    if action == "send_whatsapp":
        message = content or ""
        if confirm(f"Send WhatsApp message to {value} saying: {message}. Say yes to confirm."):
            return launcher.send_whatsapp(value, message)
        return "Okay, cancelled."

    if action == "delete_folder":
        if confirm(f"Are you sure you want to delete the folder {value}? Say yes to confirm."):
            return launcher.delete_folder(value)
        return "Okay, cancelled."

    if action == "delete_file":
        if confirm(f"Are you sure you want to delete the file {value}? Say yes to confirm."):
            return launcher.delete_file(value)
        return "Okay, cancelled."

    if action == "shutdown":
        if confirm("Are you sure you want to shut down the PC? Say yes to confirm."):
            return launcher.shutdown()
        return "Okay, cancelled."

    if action == "restart":
        if confirm("Are you sure you want to restart the PC? Say yes to confirm."):
            return launcher.restart()
        return "Okay, cancelled."

    return ai.ask(value)


print("=" * 50)
print("        JARVIS v0.1.0")
print("=" * 50)

voice.speak("Jarvis is now online.")

while True:

    try:

        command = get_command()

        if not command:
            continue

        intent = intent_parser.parse(command)

        print(f"Intent: {intent}")

        if not intent:
            voice.speak("Sorry, I didn't understand that.")
            continue

        if intent.get("action") == "exit":
            voice.speak("Goodbye Boss.")
            break

        reply = execute(intent)

        if reply:
            voice.speak(reply, language_hint=voice.listener.last_detected_language)

    except Exception as e:
        logger.error(f"Main loop error: {e}")
        voice.speak("Sorry, something went wrong. Please try again.")
        continues