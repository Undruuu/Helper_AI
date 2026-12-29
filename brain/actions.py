import ctypes
import os
import subprocess
import urllib.parse
import webbrowser
from brain.sites import resolve_site_url

APPS = {
    "firefox": {
        "desc": "браузер Firefox",
        "open": "Firefox",
        "process": "firefox.exe",
    },
    "browser": {
        "desc": "браузер",
        "open": "Firefox",
        "process": "firefox.exe",
    },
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
    "discord": {
        "desc": "Discord (Дискорд)",
        "open": "Discord",
        "process": "Discord.exe",
    },
    "telegram": {
        "desc": "Telegram (Телеграм)",
        "open": "Telegram",
        "process": "Telegram.exe",
    },
    "vscode": {
        "desc": "редактор кода VS Code",
        "open": "code",
        "process": "Code.exe",
    },
    "calc": {
        "desc": "калькулятор",
        "open": "calc.exe",
        "process": "CalculatorApp.exe",
    },
    "notepad": {
        "desc": "блокнот",
        "open": "notepad.exe",
        "process": "notepad.exe",
    },
}


def _find_start_menu_shortcut(query: str) -> str | None:
    search_dirs = [
        os.path.join(
            os.environ.get("ProgramData", r"C:\ProgramData"),
            r"Microsoft\Windows\Start Menu\Programs",
        ),
        os.path.join(
            os.environ.get("APPDATA", ""),
            r"Microsoft\Windows\Start Menu\Programs",
        ),
    ]
    q = query.lower()
    for base_dir in search_dirs:
        if not os.path.exists(base_dir):
            continue
        for root, _, files in os.walk(base_dir):
            for file in files:
                if file.lower().endswith(".lnk") and q in file.lower():
                    return os.path.join(root, file)
    return None


def get_actions_prompt() -> str:
    lines = [
        "\nИНСТРУМЕНТЫ УПРАВЛЕНИЯ WINDOWS 11:",
        "Чтобы выполнить действие на компьютере, ты ОБЯЗАНА поставить в САМОМ КОНЦЕ ответа тег в формате [ACTION:тип:параметр].",
        "Доступные команды:",
        "- [ACTION:site:название_или_домен] — открыть сайт в новой вкладке (примеры: [ACTION:site:вк], [ACTION:site:твиттер], [ACTION:site:инста], [ACTION:site:ютуб], [ACTION:site:гитхаб], [ACTION:site:vk.com])",
        "- [ACTION:google:запрос] — найти информацию в Google (пример: [ACTION:google:погода в париже])",
        "- [ACTION:youtube:запрос] — найти видео или канал на YouTube (пример: [ACTION:youtube:куплинов плей])",
        "- [ACTION:open:название] — открыть программу или игру (ключи: firefox, cs2, steam, discord, telegram, vscode, calc, notepad или название программы)",
        "- [ACTION:close:название] — закрыть программу или браузер (ключи: firefox, cs2, steam, discord, telegram, vscode, calc, notepad)",
        "- [ACTION:media:play_pause] — пауза / продолжить воспроизведение",
        "- [ACTION:media:next] — следующий трек",
        "- [ACTION:volume:mute] — выключить / включить звук",
        "ВАЖНО: Никогда не говори, что открыла сайт, выполнила поиск или закрыла программу, если не добавила в конец ответа нужный тег [ACTION:...].",
    ]
    return "\n".join(lines) + "\n"


def execute_action(action_type: str, param: str) -> bool:
    action_type = action_type.strip().lower()
    param = param.strip()

    try:
        if action_type == "site":
            url = resolve_site_url(param)
            if not url:
                url = param if param.startswith(("http://", "https://")) else f"https://{param}"
            webbrowser.open_new_tab(url)
            return True

        elif action_type == "google":
            encoded = urllib.parse.quote(param)
            webbrowser.open_new_tab("https://google.com" + encoded)
            return True

        elif action_type == "youtube":
            encoded = urllib.parse.quote(param)
            webbrowser.open_new_tab("https://youtube.com" + encoded)
            return True

        elif action_type == "open":
            site_url = resolve_site_url(param)
            if site_url and param.lower() not in APPS:
                webbrowser.open_new_tab(site_url)
                return True

            app = APPS.get(param.lower())
            target = app["open"] if app else param
            if target.startswith(("http://", "https://", "steam://")):
                webbrowser.open_new_tab(target)
                return True
            if os.path.exists(target):
                os.startfile(target)
                return True
            lnk_path = _find_start_menu_shortcut(target)
            if lnk_path:
                os.startfile(lnk_path)
                return True
            subprocess.Popen(target, shell=True)
            return True

        elif action_type == "close":
            app = APPS.get(param.lower())
            proc_name = app["process"] if app else param
            if not proc_name.lower().endswith(".exe"):
                proc_name += ".exe"
            res = subprocess.run(
                ["taskkill", "/f", "/im", proc_name],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return res.returncode == 0

        elif action_type == "media":
            vk_codes = {"play_pause": 0xB3, "next": 0xB0, "previous": 0xB1}
            code = vk_codes.get(param.lower())
            if code:
                ctypes.windll.user32.keybd_event(code, 0, 0, 0)
                ctypes.windll.user32.keybd_event(code, 0, 2, 0)
                return True

        elif action_type == "volume" and param.lower() == "mute":
            ctypes.windll.user32.keybd_event(0xAD, 0, 0, 0)
            ctypes.windll.user32.keybd_event(0xAD, 0, 2, 0)
            return True

    except Exception as e:
        print(f"[Action Error] {action_type}:{param} -> {e}")

    return False
