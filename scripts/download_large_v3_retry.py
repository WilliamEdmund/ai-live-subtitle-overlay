import os
import time
import traceback
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
HF_HOME = PROJECT_ROOT / "hf_cache"
LOCAL_DIR = PROJECT_ROOT / "models" / "faster-whisper-large-v3"

os.environ["HF_HOME"] = str(HF_HOME)
os.environ["HF_HUB_CACHE"] = str(HF_HOME / "hub")
os.environ["HF_HUB_DOWNLOAD_TIMEOUT"] = "300"
os.environ["HF_HUB_ETAG_TIMEOUT"] = "300"
os.environ["HF_HUB_DISABLE_XET"] = "1"

# 如果你开了 Clash / V2Ray / Mihomo，端口是 7890，就打开下面两行。
# 如果你的端口不是 7890，改成实际端口。
# os.environ["HTTP_PROXY"] = "http://127.0.0.1:7890"
# os.environ["HTTPS_PROXY"] = "http://127.0.0.1:7890"

from huggingface_hub import snapshot_download


def download_once():
    LOCAL_DIR.mkdir(parents=True, exist_ok=True)

    return snapshot_download(
        repo_id="Systran/faster-whisper-large-v3",
        local_dir=str(LOCAL_DIR),
        local_dir_use_symlinks=False,
        resume_download=True,
        max_workers=1,
    )


def main():
    print("=" * 80)
    print("Auto retry downloader for Systran/faster-whisper-large-v3")
    print("HF_HOME:", HF_HOME)
    print("LOCAL_DIR:", LOCAL_DIR)
    print("=" * 80)

    attempt = 1

    while True:
        try:
            print(f"\n[Attempt {attempt}] downloading / resuming...")
            path = download_once()

            print("\nOK. Model downloaded to:")
            print(path)
            break

        except KeyboardInterrupt:
            print("\n用户手动中断。已有部分文件会保留，下次还能继续。")
            break

        except Exception:
            print("\n下载中断，准备自动重试。错误如下：")
            traceback.print_exc()

            wait_seconds = min(10 + attempt * 5, 60)
            print(f"\n{wait_seconds} 秒后重试。")
            time.sleep(wait_seconds)

            attempt += 1


if __name__ == "__main__":
    main()
