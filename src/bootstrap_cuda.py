import os
import site
from pathlib import Path


def add_nvidia_dll_dirs(verbose: bool = True):
    """
    Windows 下让 CTranslate2 / faster-whisper 找到 pip 安装的 CUDA/cuDNN DLL。

    必须在 import faster_whisper 之前调用。
    """
    added = []

    for sp in site.getsitepackages():
        nvidia_root = Path(sp) / "nvidia"
        if not nvidia_root.exists():
            continue

        for p in nvidia_root.glob("*/bin"):
            if p.exists():
                try:
                    os.add_dll_directory(str(p))
                except Exception:
                    pass

                os.environ["PATH"] = str(p) + os.pathsep + os.environ.get("PATH", "")
                added.append(str(p))

        for p in nvidia_root.glob("*/lib"):
            if p.exists():
                try:
                    os.add_dll_directory(str(p))
                except Exception:
                    pass

                os.environ["PATH"] = str(p) + os.pathsep + os.environ.get("PATH", "")
                added.append(str(p))

    if verbose:
        print("[CUDA DLL dirs added]")
        if not added:
            print("  没找到 pip 安装的 nvidia CUDA/cuDNN 目录。")
        else:
            for p in added:
                print(" ", p)

    return added
