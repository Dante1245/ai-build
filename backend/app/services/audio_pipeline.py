from __future__ import annotations

from dataclasses import dataclass, field
from datetime import UTC, datetime
from queue import Empty, Queue
from threading import Event, Thread

import numpy as np
import sounddevice as sd


@dataclass
class AudioPipelineState:
    active: bool = False
    last_latency_ms: float | None = None
    mic_level: float = 0.0
    selected_input: int | None = None
    selected_output: int | None = None
    logs: list[dict] = field(default_factory=list)
    _worker: Thread | None = None
    _stop_event: Event = field(default_factory=Event)

    def set_active(self, active: bool) -> None:
        if active and not self.active:
            self._start()
        elif not active and self.active:
            self._stop()

    def _start(self) -> None:
        self.active = True
        self._stop_event.clear()
        self._worker = Thread(target=self._run_passthrough, daemon=True)
        self._worker.start()
        self._append_log("voice_conversion_active")

    def _stop(self) -> None:
        self._stop_event.set()
        self.active = False
        self._append_log("voice_conversion_inactive")

    def _append_log(self, event: str) -> None:
        self.logs.append({"timestamp": datetime.now(UTC).isoformat(), "event": event, "disclosure": "AI voice active"})

    def _run_passthrough(self) -> None:
        blocksize = 1024
        samplerate = 16000
        channels = 1
        q: Queue[np.ndarray] = Queue(maxsize=20)

        def in_callback(indata, frames, time, status):
            if status:
                self._append_log(f"input_status:{status}")
            level = float(np.sqrt(np.mean(indata**2)))
            self.mic_level = min(level * 10, 1.0)
            if not q.full():
                q.put(indata.copy())

        def out_callback(outdata, frames, time, status):
            if status:
                self._append_log(f"output_status:{status}")
            try:
                chunk = q.get_nowait()
            except Empty:
                chunk = np.zeros((frames, channels), dtype=np.float32)
            outdata[:] = chunk

        try:
            with sd.InputStream(device=self.selected_input, channels=channels, samplerate=samplerate, callback=in_callback, blocksize=blocksize, dtype="float32"), \
                 sd.OutputStream(device=self.selected_output, channels=channels, samplerate=samplerate, callback=out_callback, blocksize=blocksize, dtype="float32"):
                while not self._stop_event.wait(0.2):
                    self.last_latency_ms = (blocksize / samplerate) * 1000
        except Exception as exc:  # runtime device errors
            self._append_log(f"audio_pipeline_error:{exc}")
            self.active = False


state = AudioPipelineState()


def get_devices() -> dict:
    devices = sd.query_devices()
    inputs = [{"id": i, "name": d["name"]} for i, d in enumerate(devices) if d["max_input_channels"] > 0]
    outputs = [{"id": i, "name": d["name"]} for i, d in enumerate(devices) if d["max_output_channels"] > 0]
    return {"inputs": inputs, "outputs": outputs, "virtual_recommendation": {"windows": "VB-CABLE", "macos": "BlackHole 2ch"}}
