"""
memory_manager.py
Simple persistent memory for JARVIS - stores facts about the user
in a local JSON file so JARVIS "remembers" across sessions.
"""

import json
from pathlib import Path

from app.utils.logger import logger


class MemoryManager:

    def __init__(self):

        self.data_dir = Path(__file__).resolve().parent.parent.parent / "data"
        self.data_dir.mkdir(parents=True, exist_ok=True)

        self.file_path = self.data_dir / "memory.json"

        self.facts = self._load()

    def _load(self) -> list:

        if not self.file_path.exists():
            return []

        try:
            with open(self.file_path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            logger.error(f"Failed to load memory: {e}")
            return []

    def _save(self):

        try:
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(self.facts, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.error(f"Failed to save memory: {e}")

    def remember(self, fact: str) -> str:

        fact = fact.strip()

        if not fact:
            return "There was nothing to remember."

        if fact not in self.facts:
            self.facts.append(fact)
            self._save()
            logger.info(f"Remembered: {fact}")

        return "Got it, I'll remember that."

    def forget(self, keyword: str) -> str:

        keyword = keyword.strip().lower()

        before_count = len(self.facts)

        self.facts = [f for f in self.facts if keyword not in f.lower()]

        self._save()

        if len(self.facts) < before_count:
            return "Okay, I've forgotten that."

        return "I didn't find anything matching that to forget."

    def forget_all(self) -> str:

        self.facts = []
        self._save()
        return "I've cleared everything I remembered about you."

    def get_context(self) -> str:
        """
        Returns a short text block to inject into the AI system prompt,
        so JARVIS has awareness of previously remembered facts.
        """

        if not self.facts:
            return ""

        joined = "\n".join(f"- {fact}" for fact in self.facts)

        return f"Known facts about the user (remembered from earlier conversations):\n{joined}"


memory = MemoryManager()