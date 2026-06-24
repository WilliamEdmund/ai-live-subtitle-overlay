from pathlib import Path

# ===================== Project paths =====================

PROJECT_ROOT = Path(__file__).resolve().parents[1]
LOCAL_MODEL_DIR = PROJECT_ROOT / "models" / "faster-whisper-large-v3"

# ===================== ASR model config =====================

# The local model folder is ignored by Git.
# Run scripts/download_large_v3_retry.py to download it.
MODEL_SIZE = str(LOCAL_MODEL_DIR)

DEVICE = "cuda"
COMPUTE_TYPE = "float16"

SOURCE_LANG = "ru"

# ===================== Audio config =====================

CAPTURE_SR = 48000
WHISPER_SR = 16000

CHUNK_SECONDS = 6.0
STEP_SECONDS = 2.0
MAX_BUFFER_SECONDS = 24.0

INPUT_KEYWORD = ""
# Default: capture default speaker loopback.
# Optional examples:
# INPUT_KEYWORD = "Headphones"
# INPUT_KEYWORD = "Speakers"
# INPUT_KEYWORD = "CABLE Output"

QUIET_RMS_THRESHOLD = 0.002
MIN_TEXT_CHARS = 4

# ===================== LLM translation config =====================

TRANSLATION_BACKEND = "ollama"

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
OLLAMA_MODEL = "qwen3:14b"
# For lower latency:
# OLLAMA_MODEL = "qwen3:8b"

OLLAMA_TIMEOUT_SECONDS = 8

SHOW_RU = True
SHOW_EN = True
SHOW_ZH = True

DEBUG_RAW_TEXT = True
DEBUG_CONTEXT = True

# ===================== Overlay window config =====================

WINDOW_X = 80
WINDOW_Y = 720
WINDOW_W = 1500
WINDOW_H = 260

FONT_SIZE = 23
BACKGROUND_ALPHA = 185

# ===================== ASR prompt vocabulary =====================
# Keep this as a compact word list.
# Do not write long instructions here, or Whisper may hallucinate the prompt as subtitles.

INITIAL_PROMPT = (
    "Caliber. Калибр. игровой стрим. "
    "оперативник, опер, штурмовик, поддержка, медик, снайпер. "
    "Aphela, Vagabond, Corsair, Sterling, Rein, Koszmar, Odin, Bishop, Fortress, Kit, Freyr, Shersheret, Velour, Schatz, Bones, Vidarr, Eima, Scout, Sultan, Diablo, Volk, Almaz, Ded, Strelok, Perun, Svarog, Travnik, Sokol, Voron, Sputnik, Bard, Komar, Plut, Karavai, Tien, Prorok, Mikolaj, Stylet, Kurt, Bourbon, Monk, Watson, Archer, Bastion. "
    "имба, мета, нерф, бафф, хп, здоровье, броня, нок, нокдаун, хил, рес, кд, флеш, флешка, зафлешить, способность, гаджет, пуш, фланг, катка, катки, тиммейт, рандом, анлак."
)
