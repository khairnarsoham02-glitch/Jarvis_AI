"""
intent_parser.py
Understands ANY user command using AI (Groq online / simple offline fallback)
and converts it into a structured action for the system to execute.
"""

import os
import re
import json
import time

from dotenv import load_dotenv
from groq import Groq

from app.utils.logger import logger

load_dotenv()


INTENT_SYSTEM_PROMPT = """You are the command interpreter for a desktop assistant named JARVIS.

Read the user's spoken command (it may contain speech-recognition mistakes, and may be in English, Hindi, or Marathi) and output ONLY a JSON object, nothing else, describing what to do.

JSON schema:
{"action": "open_app|close_app|web_search|type_text|create_file|create_folder|delete_file|delete_folder|shutdown|restart|remember_fact|forget_fact|play_video|change_wallpaper|read_screen|send_whatsapp|save_contact|screen_mode_on|screen_mode_off|conversation|exit", "value": "string", "content": "string or null"}

Field meaning of "value" depends on action:
- open_app / close_app -> the application or website name
- web_search -> the search query
- type_text -> the exact text to type (write it yourself if the user asked for a joke/poem/etc.)
- create_file / delete_file -> file name
- create_folder / delete_folder -> folder name
- remember_fact -> the fact to remember, written clearly (e.g. "User's name is Soham")
- forget_fact -> a keyword to find and remove a remembered fact
- play_video -> the song/video name to search and play on YouTube
- change_wallpaper -> a color name (red, blue, green, etc.) or a keyword to match an image filename
- read_screen -> the specific question about the screen (e.g. "what error is this", "explain this code"), or "" for a general description
- send_whatsapp -> value: the contact's name; content: the message to send
- save_contact -> value: the contact's name; content: the phone number
- conversation -> repeat the user's original command
- screen_mode_on -> value: "" (activates the visual HUD overlay indicator)
- screen_mode_off -> value: "" (deactivates the visual HUD overlay indicator)
- shutdown / restart / exit -> leave empty ""

"content" is only used for create_file (the text to put inside the file), otherwise null.

Rules:
- If user wants to open any app/game/website, even ones you don't recognize or that were misheard -> "open_app".
- If genuinely just casual talk / a question -> "conversation".
- Never explain yourself. Output raw JSON only. No markdown fences.

Examples:
"open notepad" -> {"action": "open_app", "value": "notepad", "content": null}
"notepad open kar" -> {"action": "open_app", "value": "notepad", "content": null}
"close chrome" -> {"action": "close_app", "value": "chrome", "content": null}
"search karo latest cricket score" -> {"action": "web_search", "value": "latest cricket score", "content": null}
"my name is Soham type kar" -> {"action": "type_text", "value": "my name is Soham", "content": null}
"ek joke likh notepad madhe" -> {"action": "type_text", "value": "<write a short joke here>", "content": null}
"create a folder called Projects" -> {"action": "create_folder", "value": "Projects", "content": null}
"make a file called notes with hello world inside" -> {"action": "create_file", "value": "notes.txt", "content": "hello world"}
"delete the folder Projects" -> {"action": "delete_folder", "value": "Projects", "content": null}
"shutdown the pc" -> {"action": "shutdown", "value": "", "content": null}
"hello jarvis how are you" -> {"action": "conversation", "value": "hello jarvis how are you", "content": null}
"remember that my name is Soham" -> {"action": "remember_fact", "value": "User's name is Soham", "content": null}
"maza naav Soham aahe lakshat thev" -> {"action": "remember_fact", "value": "User's name is Soham", "content": null}
"forget my name" -> {"action": "forget_fact", "value": "name", "content": null}
"play song Chammak Challo on youtube" -> {"action": "play_video", "value": "Chammak Challo", "content": null}
"youtube var xyz gaana laav" -> {"action": "play_video", "value": "xyz", "content": null}
"change my wallpaper to blue" -> {"action": "change_wallpaper", "value": "blue", "content": null}
"wallpaper change kar sunset" -> {"action": "change_wallpaper", "value": "sunset", "content": null}
"jarvis mera screen dekh kar batao kya dikh raha hai" -> {"action": "read_screen", "value": "", "content": null}
"look at my screen and help me fix this error" -> {"action": "read_screen", "value": "find and explain the error, suggest a fix", "content": null}
"screen padh kar batao" -> {"action": "read_screen", "value": "", "content": null}
"send whatsapp message to papa saying I'll be home late" -> {"action": "send_whatsapp", "value": "papa", "content": "I'll be home late"}
"papa ko whatsapp kar bolo main aa raha hu" -> {"action": "send_whatsapp", "value": "papa", "content": "main aa raha hu"}
"save papa's number as 9876543210" -> {"action": "save_contact", "value": "papa", "content": "9876543210"}
"jarvis screen mode activate" -> {"action": "screen_mode_on", "value": "", "content": null}
"screen mode chalu kar" -> {"action": "screen_mode_on", "value": "", "content": null}
"jarvis screen mode band kar" -> {"action": "screen_mode_off", "value": "", "content": null}
"exit" -> {"action": "exit", "value": "", "content": null}
"""


class IntentParser:

    def __init__(self):

        self.online_model = "openai/gpt-oss-120b"

        groq_key = os.getenv("GROQ_API_KEY")
        self.groq_client = Groq(api_key=groq_key) if groq_key else None

    def parse(self, command: str) -> dict:

        result = self._parse_online(command)

        if result is not None:
            return result

        return self._parse_offline(command)

    def _parse_online(self, command: str):

        if not self.groq_client:
            return None

        try:
            start = time.time()

            response = self.groq_client.chat.completions.create(
                model=self.online_model,
                messages=[
                    {"role": "system", "content": INTENT_SYSTEM_PROMPT},
                    {"role": "user", "content": command}
                ]
            )

            raw = response.choices[0].message.content
            data = self._extract_json(raw)

            print(f"Intent Parse Time (online): {time.time() - start:.2f} sec")

            return data

        except Exception as e:
            logger.error(f"Online intent parsing failed, falling back: {e}")
            return None

    def _extract_json(self, raw: str) -> dict:

        raw = raw.strip().strip("`")

        if raw.lower().startswith("json"):
            raw = raw[4:].strip()

        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", raw, re.DOTALL)
            if match:
                return json.loads(match.group(0))
            raise

    def _parse_offline(self, command: str) -> dict:

        command = command.lower().strip()

        if command in ["stop", "exit", "quit", "goodbye", "band kar", "बंद हो"]:
            return {"action": "exit", "value": "", "content": None}

        if any(word in command for word in ["search", "शोध", "google"]):
            return {"action": "web_search", "value": command, "content": None}

        if any(word in command for word in ["open", "launch", "start", "उघड", "खोल", "chalu"]):
            value = command
            for word in ["open", "launch", "start", "उघड", "खोल"]:
                value = value.replace(word, "")
            return {"action": "open_app", "value": value.strip(), "content": None}

        if any(word in command for word in ["close", "बंद कर", "band"]):
            value = command
            for word in ["close", "बंद कर", "band"]:
                value = value.replace(word, "")
            return {"action": "close_app", "value": value.strip(), "content": None}

        return {"action": "conversation", "value": command, "content": None}


intent_parser = IntentParser()