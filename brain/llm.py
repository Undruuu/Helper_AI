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
        lower_text = user_text.lower()

        # 1. Очистка текущего диалога (долгосрочные факты в БД сохраняются)
        if any(p in lower_text for p in ["забудь разговор", "очисти память", "сбрось чат"]):
            self.clear_history()
            return "Текущий диалог очищен, но всё важное о тебе я помню."

        # 2. Полная очистка базы знаний о пользователе
        if any(p in lower_text for p in ["забудь всё обо мне", "удали факты обо мне"]):
            self.db.clear_all_facts()
            return "База знаний о тебе полностью очищена."

        # 3. Запись нового факта в БД («Запомни, что...» / «Запиши...»)
        if re.match(r"^(?:запомни|запиши)(?:\s+что|\s+пожалуйста)?[,:\s]+(.+)", lower_text):
            raw_fact = re.sub(
                r"^(?:запомни|запиши)(?:\s+что|\s+пожалуйста)?[,:\s]+",
                "",
                user_text,
                flags=re.IGNORECASE,
            ).strip()
            if len(raw_fact) > 2:
                self.db.add_fact(raw_fact)
                return f"Записала в базу: {raw_fact}."

        # Сохраняем реплику пользователя в оперативную память и БД
        self.history.append({"role": "user", "content": user_text})
        self.db.save_message("user", user_text)
        if len(self.history) > config.MAX_HISTORY:
            self.history = self.history[-config.MAX_HISTORY :]

        # Формируем системный промпт из базового характера, фактов из БД и списка действий
        sys_prompt = config.SYSTEM_PROMPT
        facts = self.db.get_all_facts()
        if facts:
            facts_block = "\n".join(f"- {f}" for f in facts)
            sys_prompt += f"\nИЗВЕСТНЫЕ ФАКТЫ О ПОЛЬЗОВАТЕЛЕ (из базы данных):\n{facts_block}\n"

        sys_prompt += get_actions_prompt()

        messages = [{"role": "system", "content": sys_prompt}] + [
            msg.copy() for msg in self.history
        ]
        if image_b64:
            messages[-1]["images"] = [image_b64]

        try:
            r = requests.post(
                config.OLLAMA_URL,
                json={
                    "model": config.OLLAMA_MODEL,
                    "messages": messages,
                    "stream": False,
                    "think": False,
                    "keep_alive": -1,
                    "options": {
                        "temperature": 0.75,
                        "top_p": 0.9,
                        "repeat_penalty": 1.1,
                    },
                },
                timeout=120,
            )
            r.raise_for_status()
            raw_reply = r.json()["message"]["content"].strip()

            # Перехватываем и выполняем тег действия [ACTION:тип:параметр]
            action_match = re.search(r"\[ACTION:([a-zA-Z0-9_-]+):([^\]]+)\]", raw_reply)
            if action_match:
                action_type = action_match.group(1)
                action_param = action_match.group(2)
                execute_action(action_type, action_param)
                raw_reply = raw_reply.replace(action_match.group(0), "").strip()

            self.history.append({"role": "assistant", "content": raw_reply})
            self.db.save_message("assistant", raw_reply)
            return raw_reply
        except Exception as e:
            return f"Не удалось связаться с локальной моделью: {e}"
