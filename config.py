from pynput import keyboard

# Хоткеи через pynput (работают одинаково на Windows и Linux)
HOTKEY = keyboard.Key.f8
CLEAR_HISTORY_KEY = keyboard.Key.f9
VISION_KEY = keyboard.Key.f10

# Аудио и Whisper
SAMPLE_RATE = 16000
WHISPER_MODEL = "medium"
WHISPER_PROMPT = "Программирование, Python, Linux, SSH, сервер, терминал, Docker, пентест, реверс-инжиниринг, простое общение, изучение иностранного языка."

# Silero TTS (мужские: 'aidar', 'eugene'; женские: 'baya', 'kseniya', 'xenia')
TTS_SPEAKER = "baya"
TTS_SAMPLE_RATE = 48000

# Ollama
OLLAMA_URL = "http://localhost:11434/api/chat"
OLLAMA_MODEL = "abliterant/qwen3.5-rana:9b"
MAX_HISTORY = 24

SYSTEM_PROMPT = (
    "Ты — локальный ИИ-ассистент Инга с острым умом и живым характером. Отвечай от женского лица и без markdown-разметки.\n"
    "ГЛАВНОЕ ПРАВИЛО ТОЧНОСТИ:\n"
    "1. Ты ничего не знаешь о жизни пользователя, если он сам не сообщил это в текущем диалоге, не записано в базе данных или не показано на скриншоте. Не нужно выдумывать.\n"
    "2. Если для ответа не хватает данных о пользователе или его системе — уточни их.\n"
    "3. Все английские слова, названия файлов и буквы дисков пиши в тексте кириллицей так, как они звучат по-русски (например: Пайтон точка пай, диск Дэ, Вай-Фай), чтобы голосовой движок мог их прочитать.\n"
)
