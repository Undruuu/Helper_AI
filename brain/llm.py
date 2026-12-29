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

    def ask(
        self,
        user_text: str,
        image_b64: str | None = None,
        device_mode: bool = False,
        temp: str = "unknown",
    ) -> tuple[str, str]:
        lower_text = user_text.lower()

        if any(p in lower_text for p in ["забудь разговор", "очисти память", "сбрось чат"]):
            self.clear_history()
            return "Текущий диалог очищен, но всё важное о тебе я помню.", "NEUTRAL"

        if any(p in lower_text for p in ["забудь всё обо мне", "удали факты обо мне"]):
            self.db.clear_all_facts()
            return "База знаний о тебе полностью очищена.", "SAD"

        if re.match(r"^(?:запомни|запиши)(?:\s+что|\s+пожалуйста)?[,:\s]+(.+)", lower_text):
            raw_fact = re.sub(
                r"^(?:запомни|запиши)(?:\s+что|\s+пожалуйста)?[,:\s]+",
                "",
                user_text,
                flags=re.IGNORECASE,
            ).strip()
            if len(raw_fact) > 2:
                self.db.add_fact(raw_fact)
                return f"Записала в базу: {raw_fact}.", "HAPPY"

        self.history.append({"role": "user", "content": user_text})
        self.db.save_message("user", user_text)
        if len(self.history) > config.MAX_HISTORY:
            self.history = self.history[-config.MAX_HISTORY :]

        # Собираем системный промпт: характер + факты из БД + список программ для запуска
        sys_prompt = config.SYSTEM_PROMPT
        facts = self.db.get_all_facts()
        if facts:
            facts_block = "\n".join(f"- {f}" for f in facts)
            sys_prompt += f"\nИЗВЕСТНЫЕ ФАКТЫ О ПОЛЬЗОВАТЕЛЕ (из базы данных):\n{facts_block}\n"

        sys_prompt += get_actions_prompt()

        if device_mode:
            sys_prompt += (
                "\nРЕЖИМ РОБОТА-КОЛОНКИ:\n"
                "Отвечай кратко (1-2 ёмких предложения), живо и с лёгким сарказмом, когда уместно.\n"
                "В САМОМ НАЧАЛЕ ответа ОБЯЗАТЕЛЬНО поставь ровно один тег эмоции из списка:\n"
                "[HAPPY] - удачная шутка, искренний восторг, радость\n"
                "[SARCASTIC] - тонкий сарказм, закатывание глаз, усмешка над глупым вопросом\n"
                "[ANGRY] - раздражение, колкость, строгость\n"
                "[SAD] - наигранная драма, вздох разочарования, сочувствие\n"
                "[SURPRISED] - искреннее удивление, шок\n"
                "[THINKING] - сложный вопрос, расчёт, задумчивость\n"
                "[NEUTRAL] - спокойный покерфейс\n"
            )
            temp_keywords = ["температур", "градус", "тепло", "холодно", "жарко", "климат", "душно", "прохладно"]
            if temp != "unknown" and any(w in lower_text for w in temp_keywords):
                sys_prompt += f"\n[ДАННЫЕ ТЕРМОМЕТРА В КОМНАТЕ: {temp} °C. Озвучь эту цифру пользователю.]\n"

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
                        "temperature": 0.8,
                        "top_p": 0.9,
                        "repeat_penalty": 1.1,
                    },
                },
                timeout=120,
            )
            r.raise_for_status()
            raw_reply = r.json()["message"]["content"].strip()

            # 1. Ищем и вырезаем тег действия [RUN:ключ]
            run_match = re.search(r"\[RUN:([a-zA-Z0-9_-]+)\]", raw_reply)
            if run_match:
                action_key = run_match.group(1)
                execute_action(action_key)
                raw_reply = raw_reply.replace(run_match.group(0), "").strip()

            # 2. Ищем и вырезаем тег эмоции для платы
            emotion = "NEUTRAL"
            match = re.match(r"^\[(HAPPY|SARCASTIC|SAD|ANGRY|SURPRISED|THINKING|NEUTRAL)\]", raw_reply)
            if match:
                emotion = match.group(1)
                clean_reply = raw_reply[match.end() :].strip()
            else:
                clean_reply = raw_reply

            self.history.append({"role": "assistant", "content": clean_reply})
            self._save_message_safe(clean_reply)
            return clean_reply, emotion
        except Exception as e:
            return f"Не удалось связаться с локальной моделью: {e}", "SAD"

    def _save_message_safe(self, clean_reply: str):
        self.db.save_message("assistant", clean_reply)