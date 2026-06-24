import re
import time
from collections import deque


class ContextLayer:
    """
    负责三件事：
    1. 保存最近若干条俄语字幕，形成上下文。
    2. 判断当前句是不是碎片。
    3. 把连续碎片合并后再交给翻译器。
    """

    def __init__(
        self,
        max_history=6,
        max_pending_seconds=7.0,
        min_emit_chars=18,
    ):
        self.history_ru = deque(maxlen=max_history)
        self.history_en = deque(maxlen=max_history)
        self.history_zh = deque(maxlen=max_history)

        self.pending_ru = ""
        self.pending_time = 0.0

        self.max_pending_seconds = max_pending_seconds
        self.min_emit_chars = min_emit_chars

    def add_translation(self, ru: str, en: str, zh: str):
        ru = ru.strip()
        if ru:
            self.history_ru.append(ru)

        if en:
            self.history_en.append(en.strip())

        if zh:
            self.history_zh.append(zh.strip())

    def get_recent_ru_context(self, n=4) -> str:
        items = list(self.history_ru)[-n:]
        return "\n".join(items)

    def get_recent_zh_context(self, n=4) -> str:
        items = list(self.history_zh)[-n:]
        return "\n".join(items)

    def is_noise_or_filler(self, text: str) -> bool:
        t = text.lower().strip(" .,!？?。！-—")

        fillers = {
            "хм",
            "хм-хм",
            "хм-хм-хм",
            "мм",
            "ммм",
            "ага",
            "угу",
            "вот",
            "вот так",
            "да",
            "да да",
            "ну",
            "окей",
            "ладно",
            "понял",
        }

        if t in fillers:
            return True

        # 纯笑声/哼声
        if re.fullmatch(r"(х[ам]?[- ]*){2,}", t):
            return True

        return False

    def has_sentence_end(self, text: str) -> bool:
        text = text.strip()
        return text.endswith((".", "!", "?", "。", "！", "？", "..."))

    def contains_game_signal(self, text: str) -> bool:
        """
        短句如果含有明确游戏动作，就不要乱吞。
        例如：Я в голову / зафлешимся / нокнул。
        """
        t = text.lower()

        signals = [
            "голову",
            "хед",
            "headshot",
            "нок",
            "нокдаун",
            "хил",
            "рес",
            "флеш",
            "урон",
            "стреля",
            "попасть",
            "попал",
            "попаду",
            "брон",
            "хп",
            "имба",
            "опер",
            "оперативник",
            "катка",
            "катки",
            "aphela",
            "vagabond",
            "corsair",
            "sterling",
            "rein",
            "koszmar",
        ]

        return any(s in t for s in signals)

    def looks_incomplete(self, text: str) -> bool:
        """
        判断是不是明显半句话。
        注意：宁可少吞一点，也不要把有效短句全吞掉。
        """
        t = text.strip()
        low = t.lower().strip()

        if not t:
            return True

        if self.is_noise_or_filler(t):
            return True

        # 明显以连接词/虚词结尾，通常是半截
        incomplete_endings = [
            "что",
            "чтобы",
            "как",
            "когда",
            "если",
            "потому что",
            "но",
            "и",
            "или",
            "а",
            "ну",
            "типа",
            "как бы",
            "то есть",
            "так что",
            "потому",
        ]

        if any(low.endswith(x) for x in incomplete_endings):
            return True

        # 太短、没有结束标点、且没有明显游戏动作，先等下一句
        if len(t) < self.min_emit_chars and not self.has_sentence_end(t):
            if not self.contains_game_signal(t):
                return True

        return False

    def accept(self, ru_display: str):
        """
        输入当前识别句，输出：
            should_emit: 是否现在翻译
            ru_to_translate: 合并后的俄语
            context_ru: 最近上下文
            reason: 方便 debug
        """
        ru_display = ru_display.strip()
        now = time.time()

        if not ru_display:
            return False, "", self.get_recent_ru_context(), "empty"

        if self.is_noise_or_filler(ru_display):
            return False, "", self.get_recent_ru_context(), "filler"

        context_ru = self.get_recent_ru_context()

        if self.pending_ru:
            combined = f"{self.pending_ru} {ru_display}".strip()
        else:
            combined = ru_display

        pending_age = now - self.pending_time if self.pending_time else 0.0

        # 当前还是像半句话，并且等待时间没超，就继续攒
        if self.looks_incomplete(combined) and pending_age < self.max_pending_seconds:
            self.pending_ru = combined
            if not self.pending_time:
                self.pending_time = now
            return False, "", context_ru, "pending"

        # 可以发射
        self.pending_ru = ""
        self.pending_time = 0.0

        return True, combined, context_ru, "emit"
