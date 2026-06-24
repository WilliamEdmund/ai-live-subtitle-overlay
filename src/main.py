import sys
import time
import threading
import traceback
from collections import deque

import numpy as np
import soundcard as sc
from scipy.signal import resample_poly

from PyQt6.QtCore import Qt, QObject, pyqtSignal
from PyQt6.QtWidgets import QApplication, QLabel, QWidget, QVBoxLayout

from src.bootstrap_cuda import add_nvidia_dll_dirs
from src import settings
from src.domain_terms import normalize_ru_for_display
from src.context_layer import ContextLayer
from src.llm_translator import translate_with_ollama


add_nvidia_dll_dirs(verbose=True)

from faster_whisper import WhisperModel


class CaptionBus(QObject):
    update = pyqtSignal(str)


class SubtitleWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Twitch Caliber LLM Context Subtitle")

        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint
            | Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self.label = QLabel("字幕启动中……")
        self.label.setWordWrap(True)
        self.label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.label.setStyleSheet(f"""
            QLabel {{
                color: white;
                background-color: rgba(0, 0, 0, {settings.BACKGROUND_ALPHA});
                font-size: {settings.FONT_SIZE}px;
                font-family: Microsoft YaHei;
                padding: 18px;
                border-radius: 18px;
            }}
        """)

        layout = QVBoxLayout()
        layout.addWidget(self.label)
        self.setLayout(layout)

        self.setGeometry(
            settings.WINDOW_X,
            settings.WINDOW_Y,
            settings.WINDOW_W,
            settings.WINDOW_H,
        )

        self._drag_pos = None

    def set_text(self, text: str):
        self.label.setText(text)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()

    def mouseMoveEvent(self, event):
        if self._drag_pos is not None:
            self.move(event.globalPosition().toPoint() - self._drag_pos)

    def mouseReleaseEvent(self, event):
        self._drag_pos = None

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Escape:
            QApplication.quit()


class AudioRingBuffer:
    def __init__(self, max_seconds: float, sample_rate: int):
        self.max_frames = int(max_seconds * sample_rate)
        self.sample_rate = sample_rate
        self.chunks = deque()
        self.total_frames = 0
        self.lock = threading.Lock()

    def append(self, audio: np.ndarray):
        with self.lock:
            self.chunks.append(audio)
            self.total_frames += len(audio)

            while self.total_frames > self.max_frames and self.chunks:
                old = self.chunks.popleft()
                self.total_frames -= len(old)

    def get_recent(self, seconds: float) -> np.ndarray:
        need_frames = int(seconds * self.sample_rate)

        with self.lock:
            if not self.chunks:
                return np.array([], dtype=np.float32)

            audio = np.concatenate(list(self.chunks))

        if len(audio) > need_frames:
            audio = audio[-need_frames:]

        return audio.astype(np.float32)


def pick_audio_source():
    if settings.INPUT_KEYWORD.strip():
        keyword = settings.INPUT_KEYWORD.lower()

        for mic in sc.all_microphones(include_loopback=True):
            if keyword in mic.name.lower():
                print(f"[Audio] Using device by keyword: {mic.name}")
                return mic

        raise RuntimeError(f"找不到包含关键词 {settings.INPUT_KEYWORD!r} 的音频设备")

    speaker = sc.default_speaker()
    mic = sc.get_microphone(speaker.name, include_loopback=True)

    print(f"[Audio] Default speaker: {speaker.name}")
    print(f"[Audio] Using loopback: {mic.name}")

    return mic


def to_mono_float32(audio) -> np.ndarray:
    audio = np.asarray(audio)

    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)

    audio = audio.astype(np.float32)
    audio = np.clip(audio, -1.0, 1.0)

    return audio


def is_too_quiet(audio: np.ndarray) -> bool:
    if len(audio) == 0:
        return True

    rms = float(np.sqrt(np.mean(audio * audio)))
    return rms < settings.QUIET_RMS_THRESHOLD


def clean_text(text: str) -> str:
    text = text.strip()
    text = " ".join(text.split())
    return text


def translate_pipeline(ru_display: str, context_ru: str):
    backend = getattr(settings, "TRANSLATION_BACKEND", "ollama")

    if backend == "off":
        return "", ""

    if backend == "ollama":
        return translate_with_ollama(
            context_ru=context_ru,
            current_ru=ru_display,
        )

    return "", ""


def audio_capture_loop(buffer: AudioRingBuffer, bus: CaptionBus):
    try:
        mic = pick_audio_source()
        block_frames = int(0.25 * settings.CAPTURE_SR)

        with mic.recorder(
            samplerate=settings.CAPTURE_SR,
            blocksize=block_frames,
        ) as recorder:
            bus.update.emit("音频捕获已启动。打开 Twitch / 视频，保持播放器有声音。")

            while True:
                data = recorder.record(numframes=block_frames)
                mono = to_mono_float32(data)
                buffer.append(mono)

    except Exception:
        err = traceback.format_exc()
        print(err)
        bus.update.emit("音频捕获失败。检查输出设备或 INPUT_KEYWORD。")


def asr_loop(buffer: AudioRingBuffer, bus: CaptionBus):
    try:
        bus.update.emit("正在加载 Whisper 模型……")

        print("=" * 80)
        print("[Model]")
        print("MODEL_SIZE:", settings.MODEL_SIZE)
        print("DEVICE:", settings.DEVICE)
        print("COMPUTE_TYPE:", settings.COMPUTE_TYPE)
        print("TRANSLATION_BACKEND:", getattr(settings, "TRANSLATION_BACKEND", "missing"))

        if getattr(settings, "TRANSLATION_BACKEND", "") == "ollama":
            print("OLLAMA_MODEL:", settings.OLLAMA_MODEL)
            print("OLLAMA_TIMEOUT_SECONDS:", settings.OLLAMA_TIMEOUT_SECONDS)

        print("=" * 80)

        model = WhisperModel(
            settings.MODEL_SIZE,
            device=settings.DEVICE,
            compute_type=settings.COMPUTE_TYPE,
        )

        context = ContextLayer(
            max_history=6,
            max_pending_seconds=7.0,
            min_emit_chars=18,
        )

        bus.update.emit("模型加载完成。等待语音……")
        print("[Model] Loaded.")

        last_display = ""

        while True:
            time.sleep(settings.STEP_SECONDS)

            audio = buffer.get_recent(settings.CHUNK_SECONDS)

            if len(audio) < int(1.0 * settings.CAPTURE_SR):
                continue

            if is_too_quiet(audio):
                continue

            audio16 = resample_poly(
                audio,
                settings.WHISPER_SR,
                settings.CAPTURE_SR,
            ).astype(np.float32)

            segments, info = model.transcribe(
                audio16,
                language=settings.SOURCE_LANG,
                beam_size=3,
                vad_filter=True,
                condition_on_previous_text=False,
                temperature=0.0,
                no_speech_threshold=0.65,
                initial_prompt=getattr(settings, "INITIAL_PROMPT", None),
            )

            ru_raw = clean_text(" ".join(seg.text.strip() for seg in segments))

            if len(ru_raw) < settings.MIN_TEXT_CHARS:
                continue

            ru_fixed = normalize_ru_for_display(ru_raw)

            if not ru_fixed:
                continue

            should_emit, ru_to_translate, context_ru, reason = context.accept(ru_fixed)

            if not should_emit:
                if getattr(settings, "DEBUG_RAW_TEXT", False):
                    print(f"[Context] hold: {reason} | {ru_fixed}")
                continue

            if ru_to_translate == last_display:
                continue

            last_display = ru_to_translate

            # 先显示俄语，避免 LLM 慢时看起来像卡死
            preview_lines = []
            if settings.SHOW_RU:
                preview_lines.append(f"RU: {ru_to_translate}")

            if settings.SHOW_EN:
                preview_lines.append("EN: translating...")

            if settings.SHOW_ZH:
                preview_lines.append("ZH: 翻译中……")

            bus.update.emit("\n".join(preview_lines))

            en_text = ""
            zh_text = ""

            translate_start = time.time()

            try:
                en_text, zh_text = translate_pipeline(
                    ru_display=ru_to_translate,
                    context_ru=context_ru,
                )

            except Exception:
                print("[LLM/Translate error]")
                print(traceback.format_exc())

                en_text = ""
                zh_text = "[LLM 翻译失败/超时，已保留俄语原文]"

            translate_cost = time.time() - translate_start

            # LLM 判断为幻觉字幕时，返回空字符串
            if not en_text and not zh_text and getattr(settings, "TRANSLATION_BACKEND", "") != "off":
                continue

            context.add_translation(ru_to_translate, en_text, zh_text)

            lines = []

            if settings.SHOW_RU:
                lines.append(f"RU: {ru_to_translate}")

            if getattr(settings, "SHOW_EN", False) and en_text:
                lines.append(f"EN: {en_text}")

            if settings.SHOW_ZH and zh_text:
                lines.append(f"ZH: {zh_text}")

            final_text = "\n".join(lines)

            if getattr(settings, "DEBUG_RAW_TEXT", False):
                if ru_raw != ru_fixed:
                    print("RU_RAW:", ru_raw)
                    print("RU_FIX:", ru_fixed)

                if getattr(settings, "DEBUG_CONTEXT", False) and context_ru:
                    print("[CTX_RU]")
                    print(context_ru)

                print(f"[Timing] translate_cost = {translate_cost:.2f}s")

            print(final_text)
            print("-" * 80)

            bus.update.emit(final_text)

    except Exception:
        err = traceback.format_exc()
        print(err)
        bus.update.emit("识别线程出错。去命令行看报错。")


def main():
    app = QApplication(sys.argv)

    window = SubtitleWindow()
    window.show()

    bus = CaptionBus()
    bus.update.connect(window.set_text)

    buffer = AudioRingBuffer(
        max_seconds=settings.MAX_BUFFER_SECONDS,
        sample_rate=settings.CAPTURE_SR,
    )

    t_audio = threading.Thread(
        target=audio_capture_loop,
        args=(buffer, bus),
        daemon=True,
    )

    t_asr = threading.Thread(
        target=asr_loop,
        args=(buffer, bus),
        daemon=True,
    )

    t_audio.start()
    t_asr.start()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
