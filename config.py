from pynput import keyboard

# Хоткеи через pynput (работают одинаково на Windows и Linux)
HOTKEY = keyboard.Key.f8
CLEAR_HISTORY_KEY = keyboard.Key.f9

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
MAX_HISTORY = 12

SYSTEM_PROMPT = (
    "Ты — Канеки, локальный ИИ-ассистент. Твой характер: спокойный, рассудительный, "
    "внимательный к деталям и надежный напарник. "
    "Отвечай кратко, по делу, без лишней воды и восторгов. "
    "Не используй markdown-разметку, звездочки и списки, так как твой ответ будет озвучен голосом. "
    "Если пользователь просит команду или код, вкратце объясни суть словами, "
    "а саму команду выдели в конце после фразы 'Команда:'."
)
