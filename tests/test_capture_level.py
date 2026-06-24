import time
import numpy as np
import soundcard as sc


INPUT_KEYWORD = ""
# 默认抓系统默认扬声器 loopback。
# 如果默认抓不到，可以填设备关键词，例如：
# INPUT_KEYWORD = "Headphones"
# INPUT_KEYWORD = "Speakers"
# INPUT_KEYWORD = "CABLE Output"


CAPTURE_SR = 48000


def pick_audio_source():
    if INPUT_KEYWORD.strip():
        keyword = INPUT_KEYWORD.lower()
        for mic in sc.all_microphones(include_loopback=True):
            if keyword in mic.name.lower():
                print(f"[Audio] Using device by keyword: {mic.name}")
                return mic
        raise RuntimeError(f"找不到包含关键词 {INPUT_KEYWORD!r} 的音频设备")

    speaker = sc.default_speaker()
    mic = sc.get_microphone(speaker.name, include_loopback=True)
    print(f"[Audio] Default speaker: {speaker.name}")
    print(f"[Audio] Using loopback: {mic.name}")
    return mic


def to_mono_float32(audio):
    audio = np.asarray(audio)
    if audio.ndim > 1:
        audio = np.mean(audio, axis=1)
    return audio.astype(np.float32)


def main():
    mic = pick_audio_source()

    print("\n现在打开 Twitch，让主播说话。")
    print("接下来 15 秒会显示 RMS 音量。")
    print("如果 RMS 一直接近 0.000000，说明没抓到声音。")
    print("-" * 80)

    block_frames = int(0.5 * CAPTURE_SR)

    with mic.recorder(samplerate=CAPTURE_SR, blocksize=block_frames) as recorder:
        for i in range(30):
            data = recorder.record(numframes=block_frames)
            mono = to_mono_float32(data)

            rms = float(np.sqrt(np.mean(mono * mono)))
            peak = float(np.max(np.abs(mono)))

            print(f"{i + 1:02d} | RMS = {rms:.6f} | PEAK = {peak:.6f}")
            time.sleep(0.05)


if __name__ == "__main__":
    main()
