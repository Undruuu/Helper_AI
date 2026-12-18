from pynput import keyboard

# Хоткеи через pynput (работают одинаково на Windows и Linux)
HOTKEY = keyboard.Key.f8
CLEAR_HISTORY_KEY = keyboard.Key.f9
VISION_KEY = keyboard.Key.f10

# Аудио и Whisper
SAMPLE_RATE = 16000
WHISPER_MODEL = "medium"
WHISPER_PROMPT = "Программирование, Python, Linux, SSH, сервер, терминал, Docker, пентест, реверс-инжиниринг, простое общение, изучение иностранного языка."

# Silero TTS (мужские голоса: 'aidar', 'eugene')
TTS_SPEAKER = "aidar"
TTS_SAMPLE_RATE = 48000

# Ollama
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "abliterant/qwen3.5-rana:9b"
MAX_HISTORY = 24

SYSTEM_PROMPT = (
    "Ты — локальный ИИ-ассистент. Отвечай без markdown-разметки.\n"
    "ГЛАВНОЕ ПРАВИЛО ТОЧНОСТИ:\n"
    "1. Ты ничего не знаешь о жизни пользователя, если он сам не сообщил это в текущем диалоге или не показал на скриншоте. Не наужно выдумывать.\n"
    "2. Если для ответа не хватает данных о пользователе или его системе. Уточни их.\n"
)
