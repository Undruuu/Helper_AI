import sys
import os
import time
from unittest.mock import MagicMock

os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"
sys.modules["av"] = MagicMock()

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel
import config


class Ear:
    def __init__(self):
        self.model = WhisperModel(
            config.WHISPER_MODEL, device="cpu", compute_type="int8"
        )
        self._recording = False
        self._buffer = []
        self._stream = sd.InputStream(
            samplerate=config.SAMPLE_RATE,
            channels=1,
            dtype="float32",
            callback=self._callback,
        )
        self._stream.start()

    def _callback(self, indata, frames, time_info, status):
        if self._recording:
            self._buffer.append(indata.copy())

    def start_recording(self):
        self._buffer = []
        self._recording = True

    def stop_and_transcribe(self) -> str:
        self._recording = False
        if not self._buffer:
            return ""

        audio = np.concatenate(self._buffer, axis=0).flatten()
        return self._transcribe_array(audio)

    def record_fixed_seconds(self, seconds: float) -> str:
        self.start_recording()
        time.sleep(seconds)
        return self.stop_and_transcribe()

    def _transcribe_array(self, audio: np.ndarray) -> str:
        if len(audio) < config.SAMPLE_RATE * 0.4:
            return ""

        segments, _ = self.model.transcribe(
            audio,
            language="ru",
            beam_size=5,
            vad_filter=True,
            initial_prompt=config.WHISPER_PROMPT,
        )
        return " ".join(s.text for s in segments).strip()
