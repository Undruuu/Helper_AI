import re
import threading
import torch
import sounddevice as sd
import config

class KanekiVoice:
    def __init__(self):
        self.device = torch.device("cpu")
        self.model, _ = torch.hub.load(
            repo_or_dir="snakers4/silero-models",
            model="silero_tts",
            language="ru",
            speaker="v4_ru",
            trust_repo=True,
        )
        self.model.to(self.device)
        self._lock = threading.Lock()
        self._stop_flag = False

    def _clean_text(self, text: str) -> str:
        text = re.sub(r"```[\s\(\S\)]*?```", " Код выведен на экран. ", text)
        text = re.sub(r"[*#_`~]", "", text)
        if "Команда:" in text:
            spoken_part = text.split("Команда:")[0].strip()
            return spoken_part if spoken_part else "Команда готова, вывел в окно."
        return text.strip()

    def _split_chunks(self, text: str, max_len: int = 450) -> list[str]:
        # Делим по предложениям, чтобы укладываться в лимит Silero и не ждать генерацию всего абзаца
        sentences = re.split(r"(?<=[.!?])\s+", text)
        chunks = []
        current = ""
        for s in sentences:
            if len(current) + len(s) + 1 <= max_len:
                current = f"{current} {s}".strip()
            else:
                if current:
                    chunks.append(current)
                current = s[:max_len]
        if current:
            chunks.append(current)
        return chunks

    def speak(self, text: str, on_done=None):
        clean = self._clean_text(text)
        if not clean:
            if on_done:
                on_done()
            return

        self._stop_flag = False
        chunks = self._split_chunks(clean)

        def _run():
            with self._lock:
                try:
                    for chunk in chunks:
                        if self._stop_flag:
                            break
                        audio = self.model.apply_tts(
                            text=chunk,
                            speaker=config.TTS_SPEAKER,
                            sample_rate=config.TTS_SAMPLE_RATE,
                        )
                        if self._stop_flag:
                            break
                        sd.play(audio.numpy(), samplerate=config.TTS_SAMPLE_RATE)
                        sd.wait()
                except Exception as e:
                    print(f"[TTS Error]: {e}")
                finally:
                    if on_done:
                        on_done()

        threading.Thread(target=_run, daemon=True).start()

    def stop(self):
        self._stop_flag = True
        sd.stop()
