import sys
import threading
from pynput import keyboard
from PyQt6.QtWidgets import QApplication

import config
from audio.stt import Ear
from audio.tts import KanekiVoice
from brain.llm import Brain
from ui.overlay import KanekiOverlay


class KanekiController:
    def __init__(self, overlay: KanekiOverlay):
        self.overlay = overlay
        self.ear = None
        self.voice = None
        self.brain = None
        self.ready = False
        self.is_recording = False
        self.is_busy = False

    def init_models(self):
        self.overlay.status_changed.emit("Инициализация...", "#F59E0B")
        self.ear = Ear()
        self.voice = KanekiVoice()
        self.brain = Brain()
        self.ready = True
        self.overlay.status_changed.emit("Ожидание [F8]", "#6B7280")

    def on_key_press(self, key):
        if not self.ready:
            return

        if key == config.CLEAR_HISTORY_KEY and not self.is_recording:
            self.brain.clear_history()
            self.overlay.status_changed.emit("Память очищена", "#3B82F6")
            return

        if key == config.HOTKEY and not self.is_recording and not self.is_busy:
            self.is_recording = True
            self.voice.stop()
            self.overlay.status_changed.emit("Слушаю...", "#EF4444")
            self.ear.start_recording()

    def on_key_release(self, key):
        if key == config.HOTKEY and self.is_recording:
            self.is_recording = False
            self.is_busy = True
            threading.Thread(target=self._process_audio, daemon=True).start()

    def _process_audio(self):
        try:
            self.overlay.status_changed.emit("Распознаю...", "#F59E0B")
            text = self.ear.stop_and_transcribe()

            if not text:
                self.overlay.status_changed.emit("Ожидание [F8]", "#6B7280")
                return

            self.overlay.status_changed.emit("Думаю...", "#8B5CF6")
            reply = self.brain.ask(text)

            self.overlay.message_received.emit(text, reply)
            self.overlay.status_changed.emit("Говорю...", "#10B981")

            self.voice.speak(
                reply,
                on_done=lambda: self.overlay.status_changed.emit("Ожидание [F8]", "#6B7280"),
            )
        finally:
            self.is_busy = False


def main():
    app = QApplication(sys.argv)
    overlay = KanekiOverlay()
    overlay.show()

    controller = KanekiController(overlay)
    threading.Thread(target=controller.init_models, daemon=True).start()

    listener = keyboard.Listener(
        on_press=controller.on_key_press,
        on_release=controller.on_key_release,
    )
    listener.start()

    exit_code = app.exec()
    listener.stop()
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
