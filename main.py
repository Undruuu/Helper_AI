import sys
import threading
import uvicorn
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from pynput import keyboard
from PyQt6.QtWidgets import QApplication

import config
from audio.stt import Ear
from audio.tts import KanekiVoice
from brain.llm import Brain
from brain.vision import capture_screen_b64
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
        self.active_key = None
        self.pending_image = None

    def init_models(self):
        self.overlay.status_changed.emit("Инициализация...", "#F59E0B")
        self.ear = Ear()
        self.voice = KanekiVoice()
        self.brain = Brain()
        self.ready = True
        self.overlay.status_changed.emit("Ожидание [F8 / F10]", "#6B7280")

    def on_key_press(self, key):
        if not self.ready:
            return

        if key == config.CLEAR_HISTORY_KEY and not self.is_recording:
            self.brain.clear_history()
            self.overlay.status_changed.emit("Память очищена", "#3B82F6")
            return

        if key in (config.HOTKEY, config.VISION_KEY) and not self.is_recording and not self.is_busy:
            self.is_recording = True
            self.active_key = key
            self.voice.stop()

            if key == config.VISION_KEY:
                self.overlay.status_changed.emit("Скриншот + Слушаю...", "#EC4899")
                self.pending_image = capture_screen_b64()
            else:
                self.overlay.status_changed.emit("Слушаю...", "#EF4444")
                self.pending_image = None

            self.ear.start_recording()

    def on_key_release(self, key):
        if key == self.active_key and self.is_recording:
            self.is_recording = False
            self.active_key = None
            self.is_busy = True
            threading.Thread(target=self._process_audio, daemon=True).start()

    def _process_audio(self):
        try:
            self.overlay.status_changed.emit("Распознаю...", "#F59E0B")
            text = self.ear.stop_and_transcribe()
            image_to_send = self.pending_image
            self.pending_image = None

            if not text:
                self.overlay.status_changed.emit("Ожидание [F8 / F10]", "#6B7280")
                return

            self.overlay.status_changed.emit("Анализирую..." if image_to_send else "Думаю...", "#8B5CF6")
            reply, _ = self.brain.ask(text, image_b64=image_to_send, device_mode=False)

            tag = "[Экран] " if image_to_send else ""
            self.overlay.message_received.emit(f"{tag}{text}", reply)
            self.overlay.status_changed.emit("Говорю...", "#10B981")

            self.voice.speak(
                reply,
                on_done=lambda: self.overlay.status_changed.emit("Ожидание [F8 / F10]", "#6B7280"),
            )
        finally:
            self.is_busy = False

    def handle_device_talk(self, temp: str = "unknown") -> str:
        if not self.ready or self.is_busy or self.is_recording:
            return "NEUTRAL"

        self.is_busy = True
        try:
            self.voice.stop()
            self.overlay.status_changed.emit(f"[Плата] Слушаю ({temp}°C)...", "#EF4444")
            text = self.ear.record_fixed_seconds(config.DEVICE_RECORD_SECONDS)

            if not text:
                self.overlay.status_changed.emit("Ожидание [F8 / F10]", "#6B7280")
                return "NEUTRAL"

            self.overlay.status_changed.emit("[Плата] Думаю...", "#8B5CF6")
            reply, emotion = self.brain.ask(text, device_mode=True, temp=temp)

            self.overlay.message_received.emit(f"[Плата] {text}", reply)

            speech_started = threading.Event()
            self.voice.speak(
                reply,
                on_start=lambda: (
                    speech_started.set(),
                    self.overlay.status_changed.emit(f"Говорю [{emotion}]...", "#10B981"),
                ),
                on_done=lambda: self.overlay.status_changed.emit("Ожидание [F8 / F10]", "#6B7280"),
            )
            speech_started.wait(timeout=6.0)
            return emotion
        finally:
            self.is_busy = False


def start_api_server(controller: KanekiController):
    api = FastAPI()

    @api.get("/talk")
    def talk_endpoint(temp: str = "unknown"):
        emotion = controller.handle_device_talk(temp=temp)
        return JSONResponse({"emotion": emotion})

    uvicorn.run(api, host=config.API_HOST, port=config.API_PORT, log_level="warning")


def main():
    app = QApplication(sys.argv)
    overlay = KanekiOverlay()
    overlay.show()

    controller = KanekiController(overlay)
    threading.Thread(target=controller.init_models, daemon=True).start()
    threading.Thread(target=start_api_server, args=(controller,), daemon=True).start()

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
