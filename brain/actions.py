import os
import subprocess
import webbrowser

# Словарь разрешённых команд (ключ -> путь к файлу, URI Steam или ссылка)
ALLOWED_ACTIONS = {
    "cs2": {
        "desc": "запуск игры Counter-Strike 2 (КС 2)",
        "target": "steam://rungameid/730", # Стандартный ID CS2 в Steam
    },
    "steam": {
        "desc": "запуск клиента Steam",
        "target": r"C:\Program Files (x86)\Steam\steam.exe",
    },
    "browser": {
        "desc": "открыть браузер / интернет",
        "target": "https://google.com",
    },
    "youtube": {
        "desc": "открыть YouTube",
        "target": "https://youtube.com",
    },
    "project_folder": {
        "desc": "открыть папку проекта Helper_AI",
        "target": r"D:\Andrey\Helper_AI",
    },
    "vscode": {
        "desc": "запуск редактора кода VS Code",
        "target": "code",
    },
    "calc": {
        "desc": "открыть калькулятор",
        "target": "calc.exe",
    },
}

def get_actions_prompt() -> str:
    lines = ["\nСИСТЕМНАЯ ИНТЕГРАЦИЯ С WINDOWS 11 (У ТЕБЯ ЕСТЬ ПРЯМОЙ ДОСТУП К ЗАПУСКУ ПРОГРАММ):"]
    lines.append("Когда пользователь просит открыть или запустить что-то из списка ниже, ты ОБЯЗАНА согласиться и поставить в САМОМ КОНЦЕ ответа тег [RUN:ключ]. Никогда не говори, что ты не можешь запускать игры или программы.")
    for key, info in ALLOWED_ACTIONS.items():
        lines.append(f"- [RUN:{key}] — {info['desc']}")
    return "\n".join(lines) + "\n"


def execute_action(action_key: str) -> bool:
    action = ALLOWED_ACTIONS.get(action_key.strip().lower())
    if not action:
        return False

    target = action["target"]
    try:
        if target.startswith(("http://", "https://", "steam://")):
            webbrowser.open(target)
        elif os.path.exists(target):
            os.startfile(target)
        else:
            subprocess.Popen(target, shell=True)
        return True
    except Exception as e:
        print(f"[Action Error] Не удалось запустить {action_key}: {e}")
        return False
