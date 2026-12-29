import ctypes
import os
import platform
import subprocess
import sys
import urllib.parse
import webbrowser
import psutil


class ActionManager:
    def __init__(self):
        self.pending = None

    def request_close_app(self, process_name: str) -> str:
        clean_name = os.path.basename(process_name.strip())
        if not clean_name.lower().endswith(".exe"):
            clean_name += ".exe"
        self.pending = clean_name
        return f"Запрошено закрытие процесса {clean_name}. Скажи «подтверждаю» или «отмена»."

    def confirm(self) -> str:
        if not self.pending:
            return "Нет действий, ожидающих подтверждения."
        target = self.pending
        self.pending = None
        res = subprocess.run(
            ["taskkill", "/f", "/im", target],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        if res.returncode == 0:
            return f"Процесс {target} успешно закрыт."
        return f"Не удалось закрыть {target} (возможно, он не запущен)."

    def cancel(self) -> str:
        if not self.pending:
            return "Нечего отменять."
        target = self.pending
        self.pending = None
        return f"Закрытие {target} отменено."


def open_app(app_name: str) -> str:
    name = app_name.strip()
    lower = name.lower()
    shortcuts = {
        "cs2": "steam://rungameid/730",
        "кс": "steam://rungameid/730",
        "кс2": "steam://rungameid/730",
        "counter-strike 2": "steam://rungameid/730",
        "steam": r"C:\Program Files (x86)\Steam\steam.exe",
        "стим": r"C:\Program Files (x86)\Steam\steam.exe",
        "calc": "calc.exe",
        "калькулятор": "calc.exe",
        "notepad": "notepad.exe",
        "блокнот": "notepad.exe",
        "vscode": "code",
        "код": "code",
    }
    target = shortcuts.get(lower, name)
    try:
        if target.startswith(("http://", "https://", "steam://")):
            webbrowser.open(target)
        elif os.path.exists(target):
            os.startfile(target)
        else:
            subprocess.Popen(target, shell=True)
        return f"Команда запуска '{name}' выполнена."
    except Exception as e:
        return f"Ошибка запуска '{name}': {e}"


def search_web(query: str) -> str:
    url = f"https://google.com{urllib.parse.quote(query)}"
    webbrowser.open(url)
    return f"Открыла поиск в Google по запросу: {query}"


def search_youtube(query: str) -> str:
    url = f"https://youtube.com{urllib.parse.quote(query)}"
    webbrowser.open(url)
    return f"Открыла поиск на YouTube по запросу: {query}"


def open_website(url: str) -> str:
    clean_url = url.strip()
    if not clean_url.startswith(("http://", "https://")):
        clean_url = "https://" + clean_url
    webbrowser.open(clean_url)
    return f"Открыла сайт {clean_url}"


def list_running_apps() -> str:
    apps = set()
    for proc in psutil.process_iter(["name"]):
        try:
            pname = proc.info["name"]
            if pname and pname.lower().endswith(".exe"):
                apps.add(pname)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    sorted_apps = sorted(apps)[:25]
    return "Запущенные процессы: " + ", ".join(sorted_apps)


def get_system_info() -> str:
    return f"ОС: {platform.system()} {platform.release()}, Python: {sys.version.split()[0]}"


def media_control(command: str) -> str:
    vk_codes = {
        "play_pause": 0xB3,
        "next": 0xB0,
        "previous": 0xB1,
    }
    code = vk_codes.get(command)
    if not code:
        return f"Неизвестная медиа-команда: {command}"
    ctypes.windll.user32.keybd_event(code, 0, 0, 0)
    ctypes.windll.user32.keybd_event(code, 0, 2, 0)
    return f"Выполнена команда {command}"
