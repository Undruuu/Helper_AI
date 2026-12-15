import requests
import config


class Brain:
    def __init__(self):
        self.history = []

    def clear_history(self):
        self.history = []

    def ask(self, user_text: str) -> str:
        self.history.append({"role": "user", "content": user_text})
        if len(self.history) > config.MAX_HISTORY:
            self.history = self.history[-config.MAX_HISTORY :]

        messages = [{"role": "system", "content": config.SYSTEM_PROMPT}] + self.history

        try:
            r = requests.post(
                config.OLLAMA_URL,
                json={
                    "model": config.OLLAMA_MODEL,
                    "messages": messages,
                    "stream": False,
                    "think": False,
                    "options": {
                        "temperature": 0.75,
                        "top_p": 0.9,
                    },
                },
                timeout=120,
            )
            r.raise_for_status()
            reply = r.json()["message"]["content"].strip()
            self.history.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            return f"Не удалось связаться с локальной моделью: {e}"
