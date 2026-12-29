import os
import subprocess
import urllib.parse
import webbrowser

# Приложения, которые можно ОТКРЫВАТЬ и ЗАКРЫВАТЬ
APPS = {
    "cs2": {
        "desc": "игра Counter-Strike 2 (КС 2)",
        "open": "steam://rungameid/730",
        "process": "cs2.exe",
    },
    "steam": {
        "desc": "клиент Steam",
        "open": r"C:\Program Files (x86)\Steam\steam.exe",
        "process": "steam.exe",
    },
    "browser": {
        "desc": "браузер (Chrome / Edge / Яндекс)",
        "open": "https://google.com",
        "process": "chrome.exe", # Замени на msedge.exe или browser.exe, если пользуешься другим браузером
    },
    "vscode": {
        "desc": "редактор кода VS Code",
        "open": "code",
        "process": "Code.exe",
    },
    "calc": {
        "desc": "калькулятор Windows",
        "open": "calc.exe",
        "process": "CalculatorApp.exe",
    },
    "project_folder": {
        "desc": "папка проекта Helper_AI",
        "open": os.getcwd(),
        "process": None,
    },
}


def get_actions_prompt() -> str:
    lines = ["\nСИСТЕМНЫЕ КОМАНДЫ УПРАВЛЕНИЯ ПК (У ТЕБЯ ЕСТЬ ПРЯМОЙ ДОСТУП):"]
    lines.append(
        "Когда пользователь просит выполнить действие на ПК, ты ОБЯЗАНА согласиться и поставить в САМОМ КОНЦЕ ответа "
        "ровно один тег в формате [ACTION:тип:параметр]. Никогда не отказывайся и не говори, что не можешь управлять ПК."
    )
    lines.append("\n1. ЗАПУСК ПРИЛОЖЕНИЙ — [ACTION:open:ключ]:")
    for key, info in APPS.items():
        lines.append(f"   - [ACTION:open:{key}] — открыть {info['desc']}")

    lines.append("\n2. ЗАКРЫТИЕ ПРИЛОЖЕНИЙ — [ACTION:close:ключ]:")
    for key, info in APPS.items():
        if info["process"]:
            lines.append(f"   - [ACTION:close:{key}] — закрыть {info['desc']}")

    lines.append("\n3. ДЕЙСТВИЯ В ПРИЛОЖЕНИЯХ И ИНТЕРНЕТЕ:")
    lines.append("   - [ACTION:youtube:запрос] — найти видео на YouTube (например: [ACTION:youtube:обзор esp32 s3])")
    lines.append("   - [ACTION:google:запрос] — найти информацию в Google (например: [ACTION:google:погода челябинск])")
    lines.append("   - [ACTION:media:play_pause] — поставить на паузу или продолжить воспроизведение видео/музыки")
    lines.append("   - [ACTION:media:next] — переключить на следующий трек/видео")
    lines.append("   - [ACTION:volume:mute] — выключить или включить звук на ПК")

    return "\n".join(lines) + "\n"


def execute_action(action_type: str, param: str) -> bool:
    action_type = action_type.strip().lower()
    param = param.strip()

    try:
        # 1. Открытие приложения или папки
        if action_type == "open":
            app = APPS.get(param.lower())
            if not app:
                return False
            target = app["open"]
            if target.startswith(("http://", "https://", "steam://")):
                webbrowser.open(target)
            elif os.path.exists(target):
                os.startfile(target)
            else:
                subprocess.Popen(target, shell=True)
            return True

        # 2. Закрытие приложения через диспетчер задач Windows
        elif action_type == "close":
            app = APPS.get(param.lower())
            if not app or not app["process"]:
                return False
            subprocess.run(
                ["taskkill", "/f", "/im", app["process"]],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return True

        # 3. Поиск видео на YouTube
        elif action_type == "youtube":
            query = urllib.parse.quote(param)
            webbrowser.open(f"https://youtube.com{query}")
            return True

        # 4. Поиск в Google
        elif action_type == "google":
            query = urllib.parse.quote(param)
            webbrowser.open(f"https://google.com{query}")
            return True

        # 5. Управление медиа и громкостью (через виртуальные клавиши Windows)
        elif action_type == "media":
            import ctypes
            vk_codes = {
                "play_pause": 0xB3, # VK_MEDIA_PLAY_PAUSE
                "next": 0xB0,       # VK_MEDIA_NEXT_TRACK
                "prev": 0xB1,       # VK_MEDIA_PREV_TRACK
            }
            code = vk_codes.get(param.lower())
            if code:
                ctypes.windll.user32.keybd_event(code, 0, 0, 0)
                ctypes.windll.user32.keybd_event(code, 0, 2, 0)
                return True

        elif action_type == "volume" and param.lower() == "mute":
            import ctypes
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0) # VK_VOLUME_MUTE
            ctypes.windll.user32.keybd_event(0xAD, 0, 2, 0)
            return True

    except Exception as e:
        print(f"[Action Error] {action_type}:{param} -> {e}")

    return False
