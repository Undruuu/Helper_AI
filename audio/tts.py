import re
import threading
import numpy as np
import torch
import sounddevice as sd
from num2words import num2words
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

    def _numbers_to_words(self, text: str) -> str:
        def _float_to_words(match):
            whole = num2words(int(match.group(1)), lang="ru")
            frac = num2words(int(match.group(2)), lang="ru")
            return f"{whole} и {frac}"

        text = re.sub(r"(\d+)[.,](\d+)", _float_to_words, text)
        text = re.sub(r"\d+", lambda m: num2words(int(m.group(0)), lang="ru"), text)
        return text

    def _clean_text(self, text: str) -> str:
        text = re.sub(r"```[\s\(\S\)]*?```", " Код выведен на экран. ", text)
        text = re.sub(r"[*#_`~]", "", text)
        if "Команда:" in text:
            spoken_part = text.split("Команда:")[0].strip()
            text = spoken_part if spoken_part else "Команда готова, вывел в окно."

        text = self._numbers_to_words(text)
        text = re.sub(r"[^а-яА-ЯёЁ\s.,!?-]", "", text)
        return text.strip()

    def _split_chunks(self, text: str, max_len: int = 450) -> list[str]:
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

    def speak(self, text: str, on_start=None, on_done=None):
        clean = self._clean_text(text)
        if not clean:
            if on_start:
                on_start()
            if on_done:
                on_done()
            return

        self._stop_flag = False
        chunks = self._split_chunks(clean)
        silence_tail = np.zeros(int(config.TTS_SAMPLE_RATE * 0.35), dtype=np.float32)

        def _run():
            started = False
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
                        if not started:
                            started = True
                            if on_start:
                                on_start()
                        full_audio = np.concatenate([audio.numpy(), silence_tail])
                        sd.play(full_audio, samplerate=config.TTS_SAMPLE_RATE)
                        sd.wait()
                except Exception as e:
                    print(f"[TTS Error]: {e}")
                finally:
                    if not started and on_start:
                        on_start()
                    if on_done:
                        on_done()

        threading.Thread(target=_run, daemon=True).start()

    def stop(self):
        self._stop_flag = True
        sd.stop()
