import os
from pathlib import Path

# 必须在 import huggingface_hub 前设置
PROJECT_ROOT = Path(__file__).resolve().parents[1]
HF_HOME = PROJECT_ROOT / "hf_cache"
LOCAL_DIR = PROJECT_ROOT / "models" / "faster-whisper-large-v3"

os.environ["HF_HOME"] = str(HF_HOME)
os.environ["HF_HUB_CACHE"] = str(HF_HOME / "hub")
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = "120"
os.environ["HF_HUB_ETAG_TIMEOUT"] = "120"

# 有些网络环境下 Xet 大文件下载容易抽风，先关掉它，走普通下载路线
os.environ["HF_HUB_DISABLE_XET"] = "1"

# 如果你开了 Clash/V2Ray 并且端口是 7890，可以取消下面两行注释
# os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
# os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"

from huggingface_hub import snapshot_download


def main():
    print("=" * 80)
    print("Downloading Systran/faster-whisper-large-v3")
    print("HF_HOME:", HF_HOME)
    print("LOCAL_DIR:", LOCAL_DIR)
    print("=" * 80)

    LOCAL_DIR.mkdir(parents=True, exist_ok=True)

    path = snapshot_download(
        repo_id="Systran/faster-whisper-large-v3",
        local_dir=str(LOCAL_DIR),
        local_dir_use_symlinks=False,
        resume_download=True,
    )

    print("\nOK. Model downloaded to:")
    print(path)


if __name__ == "__main__":
    main()
