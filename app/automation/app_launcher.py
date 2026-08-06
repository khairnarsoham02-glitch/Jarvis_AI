"""
app_launcher.py
General-purpose desktop & web automation — not limited to a fixed app list.
"""

import os
import time
import shutil
import ctypes
import webbrowser
import urllib.parse
from pathlib import Path
from difflib import get_close_matches
import pyautogui
import pywhatkit
from PIL import Image
from app.utils.logger import logger
from app.automation.contacts_manager import contacts
class AppLauncher:
    def __init__(self):
        self.known_apps = {
            "chrome": "chrome", "google chrome": "chrome", "क्रोम": "chrome",
            "notepad": "notepad", "not bad": "notepad", "note pad": "notepad", "नोटपॅड": "notepad",
            "calculator": "calc", "calc": "calc", "कॅल्क्युलेटर": "calc",
            "file explorer": "explorer", "explorer": "explorer",
            "vs code": "code", "vscode": "code", "visual studio code": "code",
            "paint": "mspaint", "पेंट": "mspaint",
            "command prompt": "cmd",
            "task manager": "taskmgr", "टास्क मॅनेजर": "taskmgr",
        }
        self.known_processes = {
            "chrome": "chrome.exe", "notepad": "notepad.exe", "calc": "CalculatorApp.exe",
            "code": "Code.exe", "mspaint": "mspaint.exe", "cmd": "cmd.exe", "taskmgr": "Taskmgr.exe",
        }
        self.known_websites = {
            "youtube": "https://www.youtube.com",
            "spotify": "https://open.spotify.com",
            "gmail": "https://mail.google.com",
            "github": "https://github.com",
            "whatsapp": "https://web.whatsapp.com",
            "instagram": "https://www.instagram.com",
            "facebook": "https://www.facebook.com",
            "netflix": "https://www.netflix.com",
            "linkedin": "https://www.linkedin.com",
            "chatgpt": "https://chat.openai.com",
        }
        self.color_map = {
            "red": (200, 30, 30), "blue": (30, 60, 200), "green": (30, 150, 60),
            "yellow": (230, 200, 30), "black": (10, 10, 10), "white": (245, 245, 245),
            "purple": (120, 40, 150), "orange": (230, 120, 30), "pink": (230, 100, 150),
            "grey": (120, 120, 120), "gray": (120, 120, 120), "teal": (20, 140, 140),
            "navy": (20, 30, 90),
        }
        self.desktop_path = Path.home() / "Desktop"
        
    # ---------- OPEN ----------

    def open_app(self, name: str) -> str:

        name = self._sanitize(name.lower().strip())

        matched = self._fuzzy_match(name, list(self.known_apps.keys()))
        if matched:
            return self._run_open(self.known_apps[matched], matched)

        matched = self._fuzzy_match(name, list(self.known_websites.keys()))
        if matched:
            return self._run_website(self.known_websites[matched], matched)

        try:
            os.system(f"start {name}")
            logger.info(f"Attempted generic open: {name}")
            return f"Opening {name}."
        except Exception as e:
            logger.error(f"Generic open failed for {name}: {e}")

        try:
            guess_url = f"https://www.{name.replace(' ', '')}.com"
            webbrowser.open(guess_url)
            logger.info(f"Opened guessed website: {guess_url}")
            return f"I wasn't sure, so I opened {name} as a website."
        except Exception as e:
            logger.error(f"Website guess failed: {e}")
            return f"Sorry, I could not find or open {name}."

    def _run_open(self, exe: str, label: str) -> str:
        try:
            os.system(f"start {exe}")
            logger.info(f"Opened application: {label}")
            return f"Opening {label}."
        except Exception as e:
            logger.error(f"Failed to open {label}: {e}")
            return f"Sorry, I could not open {label}."

    def _run_website(self, url: str, label: str) -> str:
        try:
            webbrowser.open(url)
            logger.info(f"Opened website: {label}")
            return f"Opening {label}."
        except Exception as e:
            logger.error(f"Failed to open {label}: {e}")
            return f"Sorry, I could not open {label}."

    # ---------- CLOSE ----------

    def close_app(self, name: str) -> str:

        name = self._sanitize(name.lower().strip())

        matched = self._fuzzy_match(name, list(self.known_apps.keys()))
        exe_key = self.known_apps.get(matched, name.replace(" ", ""))
        process = self.known_processes.get(exe_key, f"{exe_key}.exe")

        try:
            os.system(f"taskkill /f /im {process}")
            logger.info(f"Attempted close: {process}")
            return f"Closing {matched or name}."
        except Exception as e:
            logger.error(f"Failed to close {name}: {e}")
            return f"Sorry, I could not close {name}."

    # ---------- SEARCH ----------

    def web_search(self, query: str) -> str:
        try:
            url = f"https://www.google.com/search?q={urllib.parse.quote(query)}"
            webbrowser.open(url)
            logger.info(f"Searched: {query}")
            return f"Here is what I found for {query}."
        except Exception as e:
            logger.error(f"Web search failed: {e}")
            return "Sorry, I could not search that."

    # ---------- YOUTUBE ----------

    def play_video(self, query: str) -> str:
        try:
            pywhatkit.playonyt(query)
            logger.info(f"Playing on YouTube: {query}")
            return f"Playing {query} on YouTube."
        except Exception as e:
            logger.error(f"Failed to play video: {e}")
            return f"Sorry, I could not play {query}."

    # ---------- WHATSAPP (Desktop App) ----------

    def save_contact(self, name: str, number: str) -> str:
        return contacts.save_contact(name, number)

    def send_whatsapp(self, name: str, message: str) -> str:

        if not message:
            return "There was no message to send."

        try:
            print("[WhatsApp] Step 1: Opening WhatsApp desktop app...")
            os.system("start whatsapp:")
            time.sleep(3)

            print("[WhatsApp] Step 2: Opening search...")
            pyautogui.hotkey("ctrl", "f")
            time.sleep(1)

            print(f"[WhatsApp] Step 3: Typing contact name '{name}'...")
            pyautogui.write(name, interval=0.05)
            time.sleep(1.5)

            print("[WhatsApp] Step 4: Selecting first result...")
            pyautogui.press("down")
            time.sleep(0.3)
            pyautogui.press("enter")
            time.sleep(1)

            print("[WhatsApp] Step 5: Typing message...")
            pyautogui.write(message, interval=0.03)
            time.sleep(0.5)

            print("[WhatsApp] Step 6: Sending...")
            pyautogui.press("enter")

            logger.info(f"Sent WhatsApp (desktop) message to {name}")
            return f"Message sent to {name} on WhatsApp."

        except Exception as e:
            logger.error(f"WhatsApp desktop send failed: {e}")
            return f"Sorry, I could not send the message to {name} through the desktop app."

    # ---------- WALLPAPER ----------

    def change_wallpaper(self, keyword: str) -> str:

        keyword = keyword.lower().strip()

        try:
            if keyword in self.color_map:
                path = self._generate_solid_wallpaper(self.color_map[keyword])
                self._apply_wallpaper(path)
                return f"Wallpaper changed to {keyword}."

            wallpapers_dir = self.desktop_path / "Wallpapers"
            wallpapers_dir.mkdir(parents=True, exist_ok=True)

            matches = [f for f in wallpapers_dir.glob("*") if keyword in f.name.lower()]

            if matches:
                self._apply_wallpaper(str(matches[0]))
                return f"Wallpaper changed to {matches[0].name}."

            return (
                f"I could not find a wallpaper matching {keyword}. "
                f"Add images to the Wallpapers folder on your Desktop, or ask for a color."
            )

        except Exception as e:
            logger.error(f"Wallpaper change failed: {e}")
            return "Sorry, I could not change the wallpaper."

    def _generate_solid_wallpaper(self, rgb: tuple) -> str:
        img = Image.new("RGB", (1920, 1080), rgb)
        wallpapers_dir = self.desktop_path / "Wallpapers"
        wallpapers_dir.mkdir(parents=True, exist_ok=True)
        path = wallpapers_dir / "_generated.jpg"
        img.save(path)
        return str(path)

    def _apply_wallpaper(self, path: str):
        ctypes.windll.user32.SystemParametersInfoW(20, 0, path, 3)

    # ---------- TYPE TEXT ----------

    def type_text(self, text: str) -> str:
        try:
            time.sleep(1)
            pyautogui.write(text, interval=0.03)
            logger.info(f"Typed text: {text}")
            return "Done."
        except Exception as e:
            logger.error(f"Typing failed: {e}")
            return "Sorry, I could not type that."

    # ---------- FILES / FOLDERS ----------

    def create_folder(self, name: str) -> str:
        try:
            name = os.path.basename(name)
            path = self.desktop_path / name
            path.mkdir(parents=True, exist_ok=True)
            logger.info(f"Created folder: {path}")
            return f"Created folder {name} on your Desktop."
        except Exception as e:
            logger.error(f"Create folder failed: {e}")
            return f"Sorry, I could not create the folder {name}."

    def create_file(self, name: str, content: str = "") -> str:
        try:
            name = os.path.basename(name)
            if not name.endswith(".txt"):
                name += ".txt"
            path = self.desktop_path / name
            path.write_text(content or "", encoding="utf-8")
            logger.info(f"Created file: {path}")
            return f"Created file {name} on your Desktop."
        except Exception as e:
            logger.error(f"Create file failed: {e}")
            return f"Sorry, I could not create the file {name}."

    def delete_folder(self, name: str) -> str:
        try:
            name = os.path.basename(name)
            path = self.desktop_path / name
            if path.exists():
                shutil.rmtree(path)
                logger.info(f"Deleted folder: {path}")
                return f"Deleted folder {name}."
            return f"I could not find a folder named {name} on your Desktop."
        except Exception as e:
            logger.error(f"Delete folder failed: {e}")
            return f"Sorry, I could not delete the folder {name}."

    def delete_file(self, name: str) -> str:
        try:
            name = os.path.basename(name)
            if not name.endswith(".txt"):
                name += ".txt"
            path = self.desktop_path / name
            if path.exists():
                path.unlink()
                logger.info(f"Deleted file: {path}")
                return f"Deleted file {name}."
            return f"I could not find a file named {name} on your Desktop."
        except Exception as e:
            logger.error(f"Delete file failed: {e}")
            return f"Sorry, I could not delete the file {name}."

    # ---------- SYSTEM ----------

    def shutdown(self) -> str:
        os.system("shutdown /s /t 5")
        return "Shutting down in 5 seconds."

    def restart(self) -> str:
        os.system("shutdown /r /t 5")
        return "Restarting in 5 seconds."

    # ---------- HELPERS ----------

    def _sanitize(self, text: str) -> str:
        for ch in [";", "&", "|", ">", "<", "`", "$"]:
            text = text.replace(ch, "")
        return text.strip()

    def _fuzzy_match(self, text: str, keywords: list) -> str:
        for keyword in sorted(keywords, key=len, reverse=True):
            if keyword in text:
                return keyword
        words = text.split()
        for keyword in keywords:
            for part in keyword.split():
                if get_close_matches(part, words, n=1, cutoff=0.7):
                    return keyword
        return ""


launcher = AppLauncher()