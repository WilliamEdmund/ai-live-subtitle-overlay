import json
import re
import urllib.request
import urllib.error

from src import settings
from src.domain_terms import postprocess_en_translation, postprocess_zh_translation


SYSTEM_PROMPT = """
/no_think

You are a fast real-time subtitle translator for a Russian Twitch stream about the tactical shooter game Caliber.

Speed is critical.
Do not think.
Do not explain.
Do not add notes.
Do not analyze grammar.
Do not mention uncertainty.
Return JSON only.

Task:
Translate the CURRENT Russian subtitle using RECENT CONTEXT.
Output natural English and natural Simplified Chinese.

Caliber/game rules:
- Keep Caliber operator names as game names.
- Aphela -> 阿飞拉 in Chinese.
- Vagabond -> Vagabond.
- Corsair -> Corsair.
- Bishop -> Bishop.
- Kit -> Kit.
- Scout -> Scout.
- катка/катки = match/matches/对局
- опер/оперативник = operator/干员
- имба = OP/overpowered/超模
- хп = HP/血量
- броня = armor/护甲
- нок/нокдаун = knockdown/打倒/倒地
- хил = heal/治疗
- рес = revive/拉人/复活
- кд = cooldown/冷却
- флеш/флешка/зафлешить = flash grenade/闪光弹/闪一下
- анлак/unlock as slang = unlucky/bad luck/倒霉/运气不好
- в голову = headshot / 打头 / 爆头
- не прощает = punishes mistakes / 抓失误很狠 / 不留情
- закрыть in shooter context = shut down / hold / kill / 收掉 / 架住 / 堵住

If ASR produces hallucinations like "Subtitles created by..." or "Субтитры создавал...", return:
{"en":"","zh":""}

Return JSON only:
{"en":"...","zh":"..."}
"""


def _extract_json(text: str) -> dict:
    text = text.strip()

    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    text = re.sub(r"^Thinking\.\.\..*?done thinking\.", "", text, flags=re.DOTALL | re.IGNORECASE)

    text = re.sub(r"^```json\s*", "", text, flags=re.IGNORECASE)
    text = re.sub(r"^```\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        return json.loads(text)
    except Exception:
        pass

    m = re.search(r"\{.*\}", text, flags=re.DOTALL)
    if m:
        try:
            return json.loads(m.group(0))
        except Exception:
            pass

    return {"en": "", "zh": ""}


def _build_prompt(context_ru: str, current_ru: str) -> str:
    return f"""
/no_think

RECENT CONTEXT RUSSIAN:
{context_ru if context_ru.strip() else "(none)"}

CURRENT RUSSIAN SUBTITLE:
{current_ru}

Return JSON only:
{{"en":"...","zh":"..."}}
""".strip()


def translate_with_ollama(context_ru: str, current_ru: str):
    lower = current_ru.lower()

    hallucination_markers = [
        "субтитры создавал",
        "субтитры сделал",
        "subtitles created",
        "dimatorzok",
        "спасибо за внимание",
        "подписывайтесь на канал",
    ]

    if any(x in lower for x in hallucination_markers):
        return "", ""

    payload = {
        "model": settings.OLLAMA_MODEL,
        "system": SYSTEM_PROMPT,
        "prompt": _build_prompt(context_ru, current_ru),
        "stream": False,
        "format": "json",

        # 关键：关闭 Qwen3 thinking。不要放进 options，必须是顶层字段。
        "think": False,

        "options": {
            "temperature": 0.0,
            "top_p": 0.8,
            "num_ctx": 4096,

            # 限制输出长度，避免它废话。EN+ZH 字幕一般 120 tokens 足够。
            "num_predict": 160,
        },
    }

    data = json.dumps(payload, ensure_ascii=False).encode("utf-8")

    req = urllib.request.Request(
        settings.OLLAMA_URL,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        with urllib.request.urlopen(req, timeout=settings.OLLAMA_TIMEOUT_SECONDS) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
    except urllib.error.URLError as e:
        raise RuntimeError(f"Ollama request failed: {e}") from e

    outer = json.loads(raw)
    response_text = outer.get("response", "").strip()

    obj = _extract_json(response_text)

    en_text = str(obj.get("en", "")).strip()
    zh_text = str(obj.get("zh", "")).strip()

    en_text = postprocess_en_translation(en_text)
    zh_text = postprocess_zh_translation(zh_text)

    return en_text, zh_text
