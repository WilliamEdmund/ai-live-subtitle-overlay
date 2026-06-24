# AI Live Subtitle Overlay

A local AI subtitle overlay for live streams and videos, powered by faster-whisper and Ollama/Qwen, with a Caliber streaming preset.

AI Live Subtitle Overlay captures Windows system audio, transcribes speech with faster-whisper, and uses a local Ollama/Qwen model to generate context-aware English and Simplified Chinese subtitles in a draggable always-on-top overlay window.

The current preset is optimized for Russian Caliber streams, but the pipeline can be adapted to other languages, games, platforms, and video sources.

## Features

- Real-time speech recognition with faster-whisper
- Local LLM translation with Ollama/Qwen
- Context-aware subtitle translation using recent subtitle history
- RU / EN / ZH subtitle overlay
- Windows system audio loopback capture
- PyQt6 always-on-top draggable subtitle window
- Caliber terminology and operator-name preset
- Local-first pipeline: no Google Translate dependency in the final version
- Model weights and caches are kept local and ignored by Git

## Pipeline

```text
System audio loopback
        ↓
faster-whisper ASR
        ↓
Domain term normalization
        ↓
Context buffer
        ↓
Ollama/Qwen translation
        ↓
RU / EN / ZH subtitle overlay
```

## Current preset: Caliber streams

The current domain preset is optimized for Russian Caliber live streams. It includes handling for common game terms such as:

- `катка / катки` -> match / 对局
- `опер / оперативник` -> operator / 干员
- `имба` -> OP / 超模
- `хп` -> HP / 血量
- `броня` -> armor / 护甲
- `нок / нокдаун` -> knockdown / 打倒 / 倒地
- `рес` -> revive / 拉人 / 复活
- `флешка / зафлешить` -> flash grenade / 闪光弹
- `анлак` -> unlucky / 倒霉
- `в голову` -> headshot / 打头 / 爆头
- `не прощает` -> punishes mistakes / 抓失误很狠

## Requirements

Recommended environment:

- Windows 10/11
- Python 3.10
- Conda
- NVIDIA GPU
- Ollama
- Qwen model pulled by Ollama
- faster-whisper model downloaded locally

## Installation

Create a conda environment:

```powershell
conda create -n twitch_sub python=3.10 -y
conda activate twitch_sub
python -m pip install -U pip wheel setuptools
pip install -r requirements.txt
```

For Windows/NVIDIA users, install CUDA runtime packages if faster-whisper cannot find CUDA/cuDNN DLLs:

```powershell
pip install -r requirements-gpu-cu12.txt
```

## Install Ollama/Qwen

Install Ollama first, then pull a Qwen model:

```powershell
ollama pull qwen3:14b
```

For lower latency, use a smaller model:

```powershell
ollama pull qwen3:8b
```

Then edit `src/settings.py`:

```python
OLLAMA_MODEL = "qwen3:8b"
```

## Download faster-whisper large-v3

Model weights are not included in this repository.

Run:

```powershell
python .\scripts\download_large_v3_retry.py
```

The model will be downloaded to:

```text
models/faster-whisper-large-v3
```

This folder is ignored by Git.

## Run

Recommended command:

```powershell
conda activate twitch_sub
python -m src.main
```

On Windows, you can also run:

```powershell
.\run.bat
```

If your conda environment name is not `twitch_sub`, edit `run.bat`.

## Configuration

Main settings are in:

```text
src/settings.py
```

Useful options:

```python
OLLAMA_MODEL = "qwen3:14b"
SHOW_RU = True
SHOW_EN = True
SHOW_ZH = True
INPUT_KEYWORD = ""
```

`INPUT_KEYWORD` can be used to select a specific audio device, for example:

```python
INPUT_KEYWORD = "Headphones"
INPUT_KEYWORD = "Speakers"
INPUT_KEYWORD = "CABLE Output"
```

## Project structure

```text
src/
  main.py              Main application
  settings.py          Runtime settings
  bootstrap_cuda.py    CUDA DLL path setup for Windows
  domain_terms.py      Domain terminology normalization
  context_layer.py     Subtitle context buffer
  llm_translator.py    Ollama/Qwen translation backend

scripts/
  download_large_v3.py
  download_large_v3_retry.py

tests/
  test_audio_devices.py
  test_capture_level.py
  test_fw_gpu.py
```

## Notes

This project is designed as a local subtitle overlay rather than a cloud service.

The final version uses Ollama/Qwen for translation. Earlier experiments with online translation services are not part of the main pipeline.

## License

MIT
