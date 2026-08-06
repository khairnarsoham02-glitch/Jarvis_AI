import os
import time

from ollama import chat
from dotenv import load_dotenv
from groq import Groq

from app.memory.memory_manager import memory

load_dotenv()


class AI:

    def __init__(self):

        self.offline_model = "llama3.2:3b"
        self.online_model = "openai/gpt-oss-120b"

        groq_key = os.getenv("GROQ_API_KEY")
        self.groq_client = Groq(api_key=groq_key) if groq_key else None

        self._warm_up()

    def _build_system_prompt(self) -> str:

        base = (
            "You are JARVIS, Soham's personal AI assistant — think witty friend, "
            "not corporate helpdesk. Talk casually, like a close friend who happens "
            "to be very capable. Use light humor naturally when it fits, but keep it "
            "simple - don't force clever metaphors, poetic phrases, or fancy wordplay. "
            "This is a VOICE conversation - never suggest typing, texting, or anything "
            "text-based; everything happens by speaking. "
            "Keep replies short, like real spoken sentences, not an essay. "
            "Always reply in the same language the user used. When replying in Hindi "
            "or Marathi, speak the way young Indians actually talk day to day — freely "
            "mixing in common English words (like 'test', 'project', 'file', 'sorry', "
            "'chill') the way people naturally code-switch in casual conversation. "
            "Avoid pure literary or textbook Hindi/Marathi - it sounds unnatural and "
            "stiff when spoken aloud. Match the same casual, mixed-language style the "
            "user themselves uses. "
            "Do not show thinking or internal reasoning, and don't use markdown."
        )

        memory_context = memory.get_context()

        if memory_context:
            base += "\n\n" + memory_context

        return base

    def _warm_up(self):

        print("Warming up Offline AI Model...")

        try:
            self.ask_offline("Hello")
        except Exception as e:
            print(f"AI warm-up failed: {e}")

    def ask_online(self, prompt: str):

        if not self.groq_client:
            return None

        try:
            start = time.time()

            response = self.groq_client.chat.completions.create(
                model=self.online_model,
                messages=[
                    {"role": "system", "content": self._build_system_prompt()},
                    {"role": "user", "content": prompt}
                ]
            )

            reply = response.choices[0].message.content

            print(f"Online AI Time: {time.time() - start:.2f} sec")

            return reply.strip()

        except Exception as e:
            print(f"Online AI failed, falling back to offline: {e}")
            return None

    def ask_offline(self, prompt: str):

        try:

            start = time.time()

            response = chat(
                model=self.offline_model,
                messages=[
                    {"role": "system", "content": self._build_system_prompt()},
                    {"role": "user", "content": prompt}
                ],
                think=False
            )

            reply = response["message"]["content"]

            print(f"Offline AI Time: {time.time() - start:.2f} sec")

            return reply.strip()

        except Exception as e:

            return f"Offline AI Error: {e}"

    def ask(self, prompt: str):

        reply = self.ask_online(prompt)

        if reply is not None:
            return reply

        return self.ask_offline(prompt)


ai = AI()