import re
import requests
import config
from brain.memory import MemoryDB
from brain.actions import (
    ActionManager, open_app, search_web, search_youtube, open_website,
    list_running_apps, get_system_info, media_control,
)


TOOLS = [
    {"type": "function", "function": {
        "name": "open_app",
        "description": "Открыть установленное приложение, ярлык из меню Пуск, файл или папку.",
        "parameters": {"type": "object", "properties": {
            "app_name": {"type": "string", "description": "Название приложения или полный путь"}
        }, "required": ["app_name"]}}},
    {"type": "function", "function": {
        "name": "search_web",
        "description": "Открыть поиск Google по запросу пользователя.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}
        }, "required": ["query"]}}},
    {"type": "function", "function": {
        "name": "search_youtube",
        "description": "Найти видео на YouTube.",
        "parameters": {"type": "object", "properties": {
            "query": {"type": "string"}
        }, "required": ["query"]}}},
    {"type": "function", "function": {
        "name": "open_website",
        "description": "Открыть сайт в браузере. Используй только когда пользователь попросил открыть сайт.",
        "parameters": {"type": "object", "properties": {
            "url": {"type": "string"}
        }, "required": ["url"]}}},
    {"type": "function", "function": {
        "name": "list_running_apps",
        "description": "Показать список запущенных пользовательских приложений.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "get_system_info",
        "description": "Получить базовую информацию об операционной системе и Python.",
        "parameters": {"type": "object", "properties": {}, "required": []}}},
    {"type": "function", "function": {
        "name": "media_control",
        "description": "Управлять воспроизведением: play_pause, next, previous.",
        "parameters": {"type": "object", "properties": {
            "command": {"type": "string", "enum": ["play_pause", "next", "previous"]}
        }, "required": ["command"]}}},
    {"type": "function", "function": {
        "name": "request_close_app",
        "description": "Запросить закрытие пользовательского приложения. Всегда требуется подтверждение пользователя.",
        "parameters": {"type": "object", "properties": {
            "process_name": {"type": "string", "description": "Точное имя процесса, например notepad.exe"}
        }, "required": ["process_name"]}}},
]

TOOL_FUNCTIONS = {
    "open_app": open_app,
    "search_web": search_web,
    "search_youtube": search_youtube,
    "open_website": open_website,
    "list_running_apps": list_running_apps,
    "get_system_info": get_system_info,
    "media_control": media_control,
}


class Brain:
    def __init__(self):
        self.db = MemoryDB()
        self.history = self.db.load_recent_history()
        self.actions = ActionManager()

    def clear_history(self):
        self.history = []
        self.db.clear_history()

    @staticmethod
    def _is_confirmation(text):
        value = text.strip().casefold()
        return value in {
            "подтверждаю", "подтверждаю действие", "да, выполняй", "да выполняй",
            "выполняй", "согласен", "согласна", "подтверждаю закрытие",
        }

    @staticmethod
    def _is_cancellation(text):
        value = text.strip().casefold()
        return value in {"отмена", "отмени", "не надо", "отказываюсь", "отменить действие"}

    def _call_tool(self, name, arguments):
        if name == "request_close_app":
            return self.actions.request_close_app(**arguments)
        function = TOOL_FUNCTIONS.get(name)
        if function is None:
            return f"Инструмент {name} не разрешён."
        try:
            return str(function(**arguments))
        except TypeError as exc:
            return f"Некорректные аргументы инструмента: {exc}"
        except Exception as exc:
            return f"Ошибка выполнения инструмента {name}: {exc}"

    def _ollama_chat(self, messages, image_b64=None):
        if image_b64 and messages:
            messages[-1]["images"] = [image_b64]
        payload = {
            "model": config.OLLAMA_MODEL,
            "messages": messages,
            "tools": TOOLS,
            "stream": False,
            "think": False,
            "keep_alive": -1,
            "options": {
                "temperature": 0.35,
                "top_p": 0.9,
                "repeat_penalty": 1.1,
            },
        }
        response = requests.post(config.OLLAMA_URL, json=payload, timeout=180)
        response.raise_for_status()
        return response.json().get("message", {})

    def ask(self, user_text: str, image_b64: str | None = None) -> str:
        lower_text = user_text.lower().strip()

        if self.actions.pending:
            if self._is_confirmation(user_text):
                result = self.actions.confirm()
                return result
            if self._is_cancellation(user_text):
                return self.actions.cancel()
            return ("Есть действие, ожидающее подтверждения. Скажи «подтверждаю» "
                    "для выполнения или «отмена» для отмены.")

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
            facts_block = "\nСОХРАНЁННЫЕ ФАКТЫ:\n" + "\n".join(f"- {fact}" for fact in facts)

        system_prompt = config.SYSTEM_PROMPT + facts_block + """
\nТЫ УПРАВЛЯЕШЬ ИНСТРУМЕНТАМИ WINDOWS ЧЕРЕЗ ВЫЗОВЫ ФУНКЦИЙ.
Если пользователь просит выполнить действие, используй подходящий инструмент, а не просто обещай.
Для поиска в интернете используй search_web; для YouTube — search_youtube.
Для открытия программ используй open_app. Не выдумывай, что приложение открылось: опирайся на результат инструмента.
Для закрытия приложений используй request_close_app. Этот инструмент только запрашивает подтверждение;
никогда не утверждай, что процесс закрыт, пока пользователь отдельно не подтвердил действие.
Не запускай произвольные shell-команды, PowerShell-код, скрипты или команды удаления.
Выполняй только действия, соответствующие прямой просьбе пользователя.
Если запрос неоднозначен, сначала задай уточняющий вопрос.
"""

        messages = [{"role": "system", "content": system_prompt}] + [
            msg.copy() for msg in self.history
        ]

        try:
            # Tool calling loop: lets the model plan and perform a short sequence of actions.
            for _ in range(6):
                assistant_message = self._ollama_chat(messages, image_b64=image_b64)
                image_b64 = None
                tool_calls = assistant_message.get("tool_calls") or []
                if not tool_calls:
                    reply = (assistant_message.get("content") or "").strip()
                    if not reply:
                        reply = "Готово."
                    self.history.append({"role": "assistant", "content": reply})
                    self.db.save_message("user", user_text)
                    self.db.save_message("assistant", reply)
                    return reply

                messages.append(assistant_message)
                for call in tool_calls:
                    function = call.get("function") or {}
                    name = function.get("name", "")
                    arguments = function.get("arguments") or {}
                    if not isinstance(arguments, dict):
                        result = "Некорректный формат аргументов инструмента."
                    else:
                        result = self._call_tool(name, arguments)
                    messages.append({
                        "role": "tool",
                        "tool_name": name,
                        "content": str(result),
                    })
                    if self.actions.pending:
                        # Stop the model loop so it cannot make further changes while approval is pending.
                        reply = str(result)
                        self.history.append({"role": "assistant", "content": reply})
                        self.db.save_message("user", user_text)
                        self.db.save_message("assistant", reply)
                        return reply

            reply = "Я выполнила доступные шаги, но достигнут лимит последовательных действий. Уточни, продолжать ли."
            self.history.append({"role": "assistant", "content": reply})
            self.db.save_message("user", user_text)
            self.db.save_message("assistant", reply)
            return reply
        except requests.RequestException as exc:
            return (f"Не удалось связаться с Ollama по адресу {config.OLLAMA_URL}. "
                    f"Проверь, что Ollama запущена и модель доступна. Подробности: {exc}")
        except (KeyError, ValueError, TypeError) as exc:
            return f"Ошибка обработки ответа Ollama: {exc}"
