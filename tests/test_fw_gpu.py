import numpy as np

from src.bootstrap_cuda import add_nvidia_dll_dirs


def main():
    add_nvidia_dll_dirs(verbose=True)

    from faster_whisper import WhisperModel

    print("\n[Model] loading faster-whisper small on CUDA...")
    model = WhisperModel("small", device="cuda", compute_type="float16")

    print("[Transcribe] running dummy test...")
    audio = np.zeros(16000 * 2, dtype=np.float32)

    segments, info = model.transcribe(
        audio,
        language="ru",
        beam_size=1,
        vad_filter=True,
    )

    segments = list(segments)

    print("\nOK. GPU faster-whisper is working.")
    print("Detected language:", info.language)
    print("Segments:", segments)


if __name__ == "__main__":
    main()
