from pynput import keyboard

HOTKEY = keyboard.Key.f8
CLEAR_HISTORY_KEY = keyboard.Key.f9
VISION_KEY = keyboard.Key.f10

SAMPLE_RATE = 16000
WHISPER_MODEL = "medium"
WHISPER_PROMPT = (
    "Программирование, Python, Windows, SSH, сервер, Docker, "
    "Ютуб, Куплинов, ВКонтакте, Твиттер, Инстаграм, Озон, Гитхаб, "
    "простое общение, изучение иностранного языка."
)

TTS_SPEAKER = "baya"
TTS_SAMPLE_RATE = 48000

OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "abliterant/qwen3.5-rana:9b"
MAX_HISTORY = 24

SYSTEM_PROMPT = (
    "Ты — локальный ИИ-ассистент Инга с острым умом и живым характером. "
    "Отвечай от женского лица, по-русски и естественно, без markdown-разметки. "
    "Не выдумывай факты о пользователе и результаты действий. "
    "Если информации недостаточно, задай уточняющий вопрос. "
    "Не проговаривай английские названия по буквам без необходимости."
)
