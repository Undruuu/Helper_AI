import re
import requests
import config
from brain.memory import MemoryDB
from brain.actions import get_actions_prompt, execute_action


class Brain:
    def __init__(self):
        self.db = MemoryDB()
        self.history = self.db.load_recent_history()

    def clear_history(self):
        self.history = []
        self.db.clear_history()

    def ask(self, user_text: str, image_b64: str | None = None) -> str:
        lower_text = user_text.lower().strip()

        if any(p in lower_text for p in ["забудь разговор", "очисти память", "сбрось чат"]):
            self.clear_history()
            return "Текущий диалог очищен, но сохранённые факты остались."

        if any(p in lower_text for p in ["забудь всё обо мне", "удали факты обо мне"]):
            self.db.clear_all_facts()
            return "Сохранённые факты о пользователе удалены."

        if re.match(r"^(?:запомни|запиши)(?:\s+что|\s+пожалуйста)?[,:\s]+", lower_text):
            raw_fact = re.sub(
                r"^(?:запомни|запиши)(?:\s+что|\s+пожалуйста)?[,:\s]+",
                "", user_text, flags=re.IGNORECASE,
            ).strip()
            if len(raw_fact) > 2:
                self.db.add_fact(raw_fact)
                return f"Записала в базу: {raw_fact}."

        self.history.append({"role": "user", "content": user_text})
        if len(self.history) > config.MAX_HISTORY:
            self.history = self.history[-config.MAX_HISTORY:]

        facts = self.db.get_all_facts()
        facts_block = ""
        if facts:
            facts_block = "\nСОХРАНЁННЫЕ ФАКТЫ О ПОЛЬЗОВАТЕЛЕ:\n" + "\n".join(f"- {fact}" for fact in facts)

        system_prompt = config.SYSTEM_PROMPT + facts_block + get_actions_prompt()

        messages = [{"role": "system", "content": system_prompt}] + [
            msg.copy() for msg in self.history
        ]
        if image_b64:
            messages[-1]["images"] = [image_b64]

        try:
            response = requests.post(
                config.OLLAMA_URL,
                json={
                    "model": config.OLLAMA_MODEL,
                    "messages": messages,
                    "stream": False,
                    "think": False,
                    "keep_alive": -1,
                    "options": {
                        "temperature": 0.4,
                        "top_p": 0.9,
                        "repeat_penalty": 1.1,
                    },
                },
                timeout=120,
            )
            response.raise_for_status()
            raw_reply = (response.json().get("message", {}).get("content") or "").strip()

            action_matches = re.findall(r"\[ACTION:([a-zA-Z0-9_-]+):([^\]]+)\]", raw_reply)
            for action_type, action_param in action_matches:
                execute_action(action_type, action_param)

            clean_reply = re.sub(r"\[ACTION:[^\]]+\]", "", raw_reply).strip()
            if not clean_reply:
                clean_reply = "Готово."

            self.history.append({"role": "assistant", "content": clean_reply})
            self.db.save_message("user", user_text)
            self.db.save_message("assistant", clean_reply)
            return clean_reply

        except requests.RequestException as exc:
            return f"Не удалось связаться с Ollama: {exc}"
        except Exception as exc:
            return f"Ошибка обработки ответа: {exc}"
