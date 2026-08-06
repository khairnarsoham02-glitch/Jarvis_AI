"""
contacts_manager.py
Simple local contact book - maps names to phone numbers for WhatsApp automation.
"""

import json
from pathlib import Path

from app.utils.logger import logger


class ContactsManager:

    def __init__(self):

        self.data_dir = Path(__file__).resolve().parent.parent.parent / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "contacts.json"

        self.contacts = self._load()

    def _load(self) -> dict:

        if not self.file_path.exists():
            return {}

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load contacts: {e}")
            return {}

    def _save(self):

        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.contacts, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save contacts: {e}")

    def save_contact(self, name: str, number: str) -> str:

        name = name.strip().lower()
        number = self._normalize_number(number)

        if not number:
            return "That doesn't look like a valid phone number."

        self.contacts[name] = number
        self._save()

        logger.info(f"Saved contact: {name} -> {number}")

        return f"Saved {name}'s number."

    def get_number(self, name: str) -> str:
        return self.contacts.get(name.strip().lower())

    def _normalize_number(self, number: str) -> str:

        digits = "".join(ch for ch in number if ch.isdigit() or ch == "+")

        if not digits:
            return ""

        if not digits.startswith("+"):
            if len(digits) == 10:
                digits = "+91" + digits
            else:
                digits = "+" + digits

        return digits


contacts = ContactsManager()