import re


# ============================================================
# Caliber 领域词库
# ============================================================

# 注意：
# 1. 这里优先保证“别把游戏名/角色名翻成普通词”。
# 2. 除 Aphela 按用户习惯显示为“阿飞拉”外，其它干员中文里默认保留英文名。
#    因为很多 Caliber 干员没有稳定中文通用译名，强行音译反而更乱。
# 3. 后续遇到主播常说的新错词，直接往 aliases 里补即可。
# ============================================================


OPERATORS = {
    "Aphela": {
        "zh": "阿飞拉",
        "aliases": [
            "aphela", "афира", "афире", "афиру", "афирой",
            "афела", "афеле", "афелу", "афелой",
            "афеля", "афели", "афелю", "афелем",
            "афила", "афиле", "афилу",
            "айфон", "айфона", "айфоне", "айфону", "айфоном",
            "айфен", "айфена", "айфене", "айфену",
            "офила", "офилы", "офиле", "офилу", "офилой",
            "офеля", "офеле", "офели",
            "фелико", "фелика", "фелику",
            "афир", "афирка",
        ],
    },

    "Corsair": {
        "zh": "Corsair",
        "aliases": ["corsair", "корсар", "корсара", "корсаре", "корсару"],
    },
    "Sterling": {
        "zh": "Sterling",
        "aliases": ["sterling", "стерлинг", "стерлинга", "стерлинге", "стерлингу"],
    },
    "Rein": {
        "zh": "Rein",
        "aliases": ["rein", "рейн", "рейна", "рейне", "рейну"],
    },
    "Koszmar": {
        "zh": "Koszmar",
        "aliases": ["koszmar", "кошмар", "кошмара", "кошмаре", "кошмару"],
    },

    "Odin": {
        "zh": "Odin",
        # Один 是俄语“一个”，误伤率太高，不做普通全局替换，只靠英文或上下文。
        "aliases": ["odin"],
    },
    "Bishop": {
        "zh": "Bishop",
        "aliases": ["bishop", "бишоп", "бишопа", "бишопе", "бишопу"],
    },
    "Fortress": {
        "zh": "Fortress",
        "aliases": ["fortress", "фортресс", "фортрес", "крепость"],
    },
    "Yingzhou": {
        "zh": "Yingzhou",
        "aliases": ["yingzhou", "инчжоу", "иньчжоу", "инджоу"],
    },
    "Kit": {
        "zh": "Kit",
        # кит 是“鲸鱼”，但 Caliber 语境里常见；这里仍保留，后处理能兜住。
        "aliases": ["kit", "кит", "кита", "ките", "киту"],
    },

    "Freyr": {
        "zh": "Freyr",
        "aliases": ["freyr", "фрейр", "фрейра", "фрейре", "фрейру"],
    },
    "Shersheret": {
        "zh": "Shersheret",
        "aliases": ["shersheret", "шершерет", "шершерет", "шерешерет"],
    },
    "Velour": {
        "zh": "Velour",
        "aliases": ["velour", "велюр", "велюра", "велюре", "велюру"],
    },
    "Schatz": {
        "zh": "Schatz",
        "aliases": ["schatz", "shatz", "шац", "шатц", "шэтц", "шаца", "шатца"],
    },
    "Bones": {
        "zh": "Bones",
        "aliases": ["bones", "боунс", "бонз", "бонес"],
    },

    "Vidarr": {
        "zh": "Vidarr",
        "aliases": ["vidarr", "видар", "видарр", "видара", "видаре"],
    },
    "Eima": {
        "zh": "Eima",
        "aliases": ["eima", "эйма", "ейма"],
    },
    "Scout": {
        "zh": "Scout",
        "aliases": ["scout", "скаут", "скаута", "скауте", "скауту"],
    },
    "Sultan": {
        "zh": "Sultan",
        "aliases": ["sultan", "султан", "султана", "султане", "султану"],
    },
    "Diablo": {
        "zh": "Diablo",
        "aliases": ["diablo", "диабло"],
    },

    "Volk": {
        "zh": "Volk",
        "aliases": ["volk", "волк", "волка", "волке", "волку"],
    },
    "Almaz": {
        "zh": "Almaz",
        "aliases": ["almaz", "алмаз", "алмаза", "алмазе", "алмазу"],
    },
    "Ded": {
        "zh": "Ded",
        "aliases": ["ded", "дед", "деда", "деде", "деду"],
    },
    "Strelok": {
        "zh": "Strelok",
        "aliases": ["strelok", "стрелок", "стрелка", "стрелке", "стрелку"],
    },

    "Perun": {
        "zh": "Perun",
        "aliases": ["perun", "перун", "перуна", "перуне", "перуну"],
    },
    "Svarog": {
        "zh": "Svarog",
        "aliases": ["svarog", "сварог", "сварога", "свароге", "сварогу"],
    },
    "Travnik": {
        "zh": "Travnik",
        "aliases": ["travnik", "травник", "травника", "травнике", "травнику"],
    },
    "Sokol": {
        "zh": "Sokol",
        "aliases": ["sokol", "сокол", "сокола", "соколе", "соколу"],
    },

    "Voron": {
        "zh": "Voron",
        "aliases": ["voron", "ворон", "ворона", "вороне", "ворону"],
    },
    "Sputnik": {
        "zh": "Sputnik",
        "aliases": ["sputnik", "спутник", "спутника", "спутнике", "спутнику"],
    },
    "Bard": {
        "zh": "Bard",
        "aliases": ["bard", "бард", "барда", "барде", "барду"],
    },
    "Komar": {
        "zh": "Komar",
        "aliases": ["komar", "комар", "комара", "комаре", "комару"],
    },

    "Plut": {
        "zh": "Plut",
        "aliases": ["plut", "плут", "плута", "плуте", "плуту"],
    },
    "Karavai": {
        "zh": "Karavai",
        "aliases": ["karavai", "каравай", "каравая", "каравае", "караваю"],
    },
    "Tien": {
        "zh": "Tien",
        "aliases": ["tien", "тиен", "тиена", "тиене", "тянь"],
    },

    "Prorok": {
        "zh": "Prorok",
        "aliases": ["prorok", "пророк", "пророка", "пророке", "пророку"],
    },
    "Mikolaj": {
        "zh": "Mikolaj",
        "aliases": ["mikolaj", "миколай", "миколая", "миколае", "миколаю"],
    },
    "Stylet": {
        "zh": "Stylet",
        "aliases": ["stylet", "стилет", "стилета", "стилете", "стилету"],
    },

    "Kurt": {
        "zh": "Kurt",
        "aliases": ["kurt", "курт", "курта", "курте", "курту"],
    },
    "Bourbon": {
        "zh": "Bourbon",
        "aliases": ["bourbon", "бурбон", "бурбона", "бурбоне", "бурбону"],
    },
    "Monk": {
        "zh": "Monk",
        "aliases": ["monk", "монк", "монка", "монке", "монку", "монах"],
    },

    "Watson": {
        "zh": "Watson",
        "aliases": ["watson", "ватсон", "ватсона", "ватсоне", "ватсону"],
    },
    "Archer": {
        "zh": "Archer",
        "aliases": ["archer", "арчер", "арчера", "арчере", "арчеру"],
    },
    "Avant-Garde": {
        "zh": "Avant-Garde",
        "aliases": ["avant-garde", "avant garde", "авангард", "авангарда", "авангарде"],
    },
    "Bastion": {
        "zh": "Bastion",
        "aliases": ["bastion", "бастион", "бастиона", "бастионе", "бастиону"],
    },
    "Vagabond": {
        "zh": "Vagabond",
        "aliases": ["vagabond", "вагабонд", "вагабонда", "вагабонде"],
    },

    "Hagana": {
        "zh": "Hagana",
        "aliases": ["hagana", "хагана", "хаганы", "хагане", "хагану"],
    },
    "Faro": {
        "zh": "Faro",
        "aliases": ["faro", "фаро"],
    },
    "Matador": {
        "zh": "Matador",
        "aliases": ["matador", "матадор", "матадора", "матадоре", "матадору"],
    },
    "Miguel": {
        "zh": "Miguel",
        "aliases": ["miguel", "мигель", "мигеля", "мигеле", "мигелю"],
    },

    "Mustang": {
        "zh": "Mustang",
        "aliases": ["mustang", "мустанг", "мустанга", "мустанге", "мустангу"],
    },
    "Tibet": {
        "zh": "Tibet",
        "aliases": ["tibet", "тибет", "тибета", "тибете", "тибету"],
    },
    "Buggy": {
        "zh": "Buggy",
        "aliases": ["buggy", "багги", "баги"],
    },
}


# 这些词不直接当普通文本翻译，而是提前转成翻译器更懂的表达。
RU_PRE_TRANSLATION_REPLACEMENTS = [
    # 角色/职业
    (r"\bоперативник\b", "operator"),
    (r"\bоперативника\b", "operator"),
    (r"\bоперативнике\b", "operator"),
    (r"\bопера\b", "operator"),
    (r"\bопер\b", "operator"),

    (r"\bштурмовик\b", "assault operator"),
    (r"\bштурмовика\b", "assault operator"),
    (r"\bштурмовике\b", "assault operator"),
    (r"\bассолт\b", "assault operator"),

    (r"\bподдержка\b", "support operator"),
    (r"\bподдержке\b", "support operator"),
    (r"\bбоец поддержки\b", "support operator"),

    (r"\bмедик\b", "medic"),
    (r"\bмедика\b", "medic"),
    (r"\bмедике\b", "medic"),

    (r"\bснайпер\b", "sniper"),
    (r"\bснайпера\b", "sniper"),
    (r"\bснайпере\b", "sniper"),

    # 黑话/平衡
    (r"\bимба\b", "overpowered unbalanced operator"),
    (r"\bимбе\b", "overpowered unbalanced operator"),
    (r"\bимбу\b", "overpowered unbalanced operator"),
    (r"\bимбовый\b", "overpowered"),
    (r"\bимбовая\b", "overpowered"),
    (r"\bоп\b", "overpowered"),
    (r"\bмета\b", "meta"),
    (r"\bметовый\b", "meta"),
    (r"\bнерф\b", "nerf"),
    (r"\bнерфить\b", "to nerf"),
    (r"\bзанерфили\b", "was nerfed"),
    (r"\bбафф\b", "buff"),
    (r"\bбафнули\b", "was buffed"),

    # 战斗状态/机制
    (r"\bхп\b", "HP"),
    (r"\bхпшк[аиуы]?\b", "HP"),
    (r"\bздоровье\b", "HP"),
    (r"\bброня\b", "armor"),
    (r"\bброни\b", "armor"),
    (r"\bвыносливость\b", "stamina"),
    (r"\bстамина\b", "stamina"),

    (r"\bнок\b", "knockdown"),
    (r"\bнокдаун\b", "knockdown"),
    (r"\bнокнул\b", "knocked down"),
    (r"\bнокнули\b", "knocked down"),
    (r"\bдобить\b", "finish off"),
    (r"\bдобивают\b", "finish off"),
    (r"\bрес\b", "revive"),
    (r"\bреснуть\b", "revive"),
    (r"\bподнять\b", "revive"),
    (r"\bподнял\b", "revived"),
    (r"\bподнимает\b", "revives"),
    (r"\bхил\b", "heal"),
    (r"\bхилить\b", "heal"),
    (r"\bлечить\b", "heal"),

    (r"\bспособность\b", "ability"),
    (r"\bспособку\b", "ability"),
    (r"\bабилка\b", "ability"),
    (r"\bабилку\b", "ability"),
    (r"\bспецсредство\b", "gadget"),
    (r"\bгаджет\b", "gadget"),
    (r"\bкд\b", "cooldown"),
    (r"\bкулдаун\b", "cooldown"),
    (r"\bэмп\b", "EMP"),
    (r"\bemp\b", "EMP"),

    # 战术/直播口语
    (r"\bпуш\b", "push"),
    (r"\bпушить\b", "push"),
    (r"\bзапушили\b", "pushed"),
    (r"\bфланг\b", "flank"),
    (r"\bфлангует\b", "flanks"),
    (r"\bтиммейт\b", "teammate"),
    (r"\bтиммейты\b", "teammates"),
    (r"\bрандом\b", "random teammate"),
    (r"\bрандомы\b", "random teammates"),
    (r"\bкатка\b", "match"),
    (r"\bкатку\b", "match"),
    (r"\bраунд\b", "round"),
    (r"\bматч\b", "match"),
    (r"\bстрим\b", "stream"),

    # 模式
    (r"\bпве\b", "PvE"),
    (r"\bpve\b", "PvE"),
    (r"\bпвп\b", "PvP"),
    (r"\bpvp\b", "PvP"),
    (r"\bпвпве\b", "PvPvE"),
    (r"\bpvpve\b", "PvPvE"),
    (r"\bстолкновение\b", "Clash mode"),
    (r"\bвзлом\b", "Hack mode"),
    (r"\bзачистка\b", "Point Sweep mode"),
    (r"\bспецоперация\b", "Special Operation mode"),
    (r"\bнатиск\b", "Onslaught mode"),
    (r"\bфронт\b", "Frontline mode"),
    (r"\bрубеж\b", "Threshold mode"),
    (r"\bоборона\b", "Defense mode"),
    (r"\bштурм\b", "Assault mode"),
]


ZH_REPLACEMENTS = [
    # 游戏名
    ("口径", "Caliber"),
    ("卡利伯", "Caliber"),
    ("卡利布尔", "Caliber"),
    ("卡利柏", "Caliber"),

    # Aphela / 阿飞拉
    ("iPhone", "阿飞拉"),
    ("iphone", "阿飞拉"),
    ("苹果手机", "阿飞拉"),
    ("艾丰", "阿飞拉"),
    ("阿菲尔", "阿飞拉"),
    ("阿菲拉", "阿飞拉"),
    ("阿斐尔", "阿飞拉"),
    ("阿斐拉", "阿飞拉"),
    ("奥菲拉", "阿飞拉"),
    ("奥菲尔", "阿飞拉"),
    ("费利科", "阿飞拉"),
    ("Felico", "阿飞拉"),
    ("Afel", "阿飞拉"),
    ("Afira", "阿飞拉"),
    ("Aphela", "阿飞拉"),

    # 干员名常见误译：保留英文名，避免变成普通词
    ("海盗", "Corsair"),
    ("斯特林", "Sterling"),
    ("主教", "Bishop"),
    ("堡垒", "Fortress"),
    ("和尚", "Monk"),
    ("僧侣", "Monk"),
    ("侦察兵", "Scout"),
    ("弓箭手", "Archer"),
    ("堡垒", "Bastion"),
    ("流浪汉", "Vagabond"),
    ("马塔多尔", "Matador"),
    ("野马", "Mustang"),
    ("西藏", "Tibet"),
    ("苏丹", "Sultan"),
    ("暗黑破坏神", "Diablo"),
    ("虫子", "Buggy"),
    ("臭虫", "Buggy"),
    ("狼", "Volk"),
    ("钻石", "Almaz"),
    ("爷爷", "Ded"),
    ("射手", "Strelok"),
    ("猎鹰", "Sokol"),
    ("乌鸦", "Voron"),
    ("卫星", "Sputnik"),
    ("蚊子", "Komar"),
    ("鲸鱼", "Kit"),
    ("先知", "Prorok"),

    # 职业/机制
    ("操作员", "干员"),
    ("特工", "干员"),
    ("突击手", "突击干员"),
    ("攻击操作员", "突击干员"),
    ("支援操作员", "支援干员"),
    ("支持操作员", "支援干员"),
    ("医疗兵", "医疗干员"),
    ("医务人员", "医疗干员"),
    ("狙击手", "狙击干员"),

    ("健康值", "血量"),
    ("生命值", "血量"),
    ("生命", "血量"),
    ("装甲", "护甲"),
    ("耐力", "体力"),
    ("击倒状态", "倒地状态"),
    ("击倒", "打倒"),
    ("冷却时间", "冷却"),
    ("能力", "技能"),
    ("小工具", "道具"),
    ("特殊工具", "特殊道具"),

    # 黑话自然化
    ("imba", "超模"),
    ("Imba", "超模"),
    ("不平衡的干员", "超模干员"),
    ("不平衡的操作员", "超模干员"),
    ("过于强大的干员", "超模干员"),
    ("过于强大的操作员", "超模干员"),
    ("超强的干员", "超模干员"),
    ("被削弱", "被砍"),
    ("削弱", "削弱"),
    ("增强", "加强"),

    # 直播口语病句修正
    ("为你赢了", "替你赢了"),
    ("其他人为你赢了", "别人替你赢了"),
    ("与他和他对抗", "用这个角色或者打这个角色"),
    ("对着他玩", "打这个角色"),
    ("在他身上玩", "用这个角色"),
    ("玩超模", "玩超模角色"),
    ("用超模玩", "用超模角色玩"),
    ("在超模角色上玩", "玩超模角色"),
]


EN_REPLACEMENTS = [
    ("iPhone", "Aphela"),
    ("Afel", "Aphela"),
    ("Afira", "Aphela"),
    ("Ofila", "Aphela"),
    ("Felico", "Aphela"),

    ("operator Aphela", "Aphela"),
    ("overpowered unbalanced operator", "OP operator"),
    ("too strong, unbalanced character", "OP operator"),
    ("too strong unbalanced character", "OP operator"),
    ("too strong and unbalanced operator", "OP operator"),
]


def _word_pattern(alias: str) -> str:
    return rf"(?<![A-Za-zА-Яа-яЁё0-9_]){re.escape(alias)}(?![A-Za-zА-Яа-яЁё0-9_])"


def _replace_aliases(text: str) -> str:
    result = text

    for canonical, data in OPERATORS.items():
        for alias in data["aliases"]:
            pattern = _word_pattern(alias)
            result = re.sub(pattern, canonical, result, flags=re.IGNORECASE)

    return result


def normalize_ru_for_display(text: str) -> str:
    """
    给字幕窗口显示用：修干员名、保留俄语语序，不做过度改写。
    """
    result = text.strip()
    result = _replace_aliases(result)

    # Caliber 游戏名标准化
    result = re.sub(_word_pattern("калибр"), "Caliber", result, flags=re.IGNORECASE)

    # 常见 ASR 幻觉过滤：直播中突然冒出来的片尾语，通常是 Whisper 幻觉
    hallucinations = [
        "спасибо за внимание",
        "подписывайтесь на канал",
        "ставьте лайки",
    ]

    lowered = result.lower().strip(" .!！")
    if lowered in hallucinations:
        return ""

    result = " ".join(result.split())
    return result


def prepare_ru_for_translation(text: str) -> str:
    """
    给翻译器用：在不加入长 prompt 的前提下，把黑话变成翻译器更懂的英文/解释性短语。
    """
    result = normalize_ru_for_display(text)

    if not result:
        return ""

    # 阿飞拉机制语境：不每句都强行展开，只在文本出现 Aphela 时给一点上下文。
    # 这样能减少翻译器把它当普通词。
    result = re.sub(_word_pattern("Aphela"), "Aphela, the operator", result, flags=re.IGNORECASE)

    for pattern, repl in RU_PRE_TRANSLATION_REPLACEMENTS:
        result = re.sub(pattern, repl, result, flags=re.IGNORECASE)

    result = " ".join(result.split())
    return result


def postprocess_en_translation(text: str) -> str:
    result = text.strip()

    for old, new in EN_REPLACEMENTS:
        result = result.replace(old, new)

    # 保证干员名在英文里不被翻成普通词
    for canonical in OPERATORS.keys():
        result = re.sub(_word_pattern(canonical), canonical, result, flags=re.IGNORECASE)

    result = " ".join(result.split())
    return result


def postprocess_zh_translation(text: str) -> str:
    result = text.strip()

    for old, new in ZH_REPLACEMENTS:
        result = result.replace(old, new)

    # 按干员表统一中文显示
    for canonical, data in OPERATORS.items():
        zh = data.get("zh", canonical)

        # 英文名出现在中文翻译里时，按设定替换；Aphela -> 阿飞拉，其它默认保留英文。
        if zh != canonical:
            result = result.replace(canonical, zh)

    # 进一步把 Aphela 机制相关表达说成人话
    result = result.replace("阿飞拉，干员", "阿飞拉")
    result = result.replace("阿飞拉，操作员", "阿飞拉")
    result = result.replace("阿飞拉干员", "阿飞拉")

    # 常见直播语气自然化
    result = result.replace("不是你赢了", "不是你自己赢了")
    result = result.replace("你只是赢了", "只是系统替你赢了")
    result = result.replace("没有意义玩", "玩起来没意义")
    result = result.replace("没有意义对抗", "打起来没意义")

    result = " ".join(result.split())
    return result

# ============================================================
# V2 override: 防 prompt 泄漏 + Caliber 口语修正
# ============================================================

PROMPT_LEAK_PATTERNS = [
    "не заменяй",
    "может звучать",
    "обычные слова",
    "частые оперативники",
    "частые термины",
    "это русский игровой стрим",
    "caliber —",
    "сохраняй игровые",
]


def looks_like_prompt_leak(text: str) -> bool:
    lower = text.lower()

    if any(p in lower for p in PROMPT_LEAK_PATTERNS):
        return True

    # Aphela / Афеля 重复过多，基本就是 prompt 泄漏或模型复读
    aphela_like = (
        lower.count("aphela")
        + lower.count("афеля")
        + lower.count("афира")
        + lower.count("айфон")
        + lower.count("айфен")
    )

    if aphela_like >= 4:
        return True

    if lower.count("не заменяй") >= 1:
        return True

    return False


def normalize_ru_for_display(text: str) -> str:
    """
    V2:
    1. 先过滤 prompt 泄漏
    2. 再修干员名
    3. 只做轻量标准化，不把整句改坏
    """
    result = text.strip()

    if looks_like_prompt_leak(result):
        return ""

    result = _replace_aliases(result)

    result = re.sub(_word_pattern("калибр"), "Caliber", result, flags=re.IGNORECASE)

    hallucinations = [
        "спасибо за внимание",
        "подписывайтесь на канал",
        "ставьте лайки",
    ]

    lowered = result.lower().strip(" .!！")
    if lowered in hallucinations:
        return ""

    result = " ".join(result.split())
    return result


def prepare_ru_for_translation(text: str) -> str:
    """
    V2:
    用短语级替换处理 Caliber 口语。
    目标是喂给 Google 一个更像游戏语境的文本。
    """
    result = normalize_ru_for_display(text)

    if not result:
        return ""

    # 干员名保护
    result = re.sub(_word_pattern("Aphela"), "Aphela operator", result, flags=re.IGNORECASE)
    result = re.sub(_word_pattern("Vagabond"), "Vagabond operator", result, flags=re.IGNORECASE)

    # 游戏对局：катка/катки 不是 skating rink
    result = re.sub(r"\bкатка\b", "match", result, flags=re.IGNORECASE)
    result = re.sub(r"\bкатку\b", "match", result, flags=re.IGNORECASE)
    result = re.sub(r"\bкатки\b", "matches", result, flags=re.IGNORECASE)
    result = re.sub(r"\bкатках\b", "matches", result, flags=re.IGNORECASE)

    # 头部命中/爆头
    result = re.sub(r"\bв голову\b", "headshot", result, flags=re.IGNORECASE)
    result = re.sub(r"\bпо голове\b", "headshot", result, flags=re.IGNORECASE)

    # 不留情/抓失误
    result = re.sub(r"\bне прощает\b", "punishes every mistake", result, flags=re.IGNORECASE)

    # 闪光弹相关
    result = re.sub(r"\bфлешка\b", "flash grenade", result, flags=re.IGNORECASE)
    result = re.sub(r"\bфлеш\b", "flash grenade", result, flags=re.IGNORECASE)
    result = re.sub(r"\bзафлешимся\b", "we will flash", result, flags=re.IGNORECASE)
    result = re.sub(r"\bзафлешили\b", "got flashed", result, flags=re.IGNORECASE)
    result = re.sub(r"\bзафлешить\b", "flash", result, flags=re.IGNORECASE)

    # опер/оперативник
    result = re.sub(r"\bопер\b", "operator", result, flags=re.IGNORECASE)
    result = re.sub(r"\bопера\b", "operator", result, flags=re.IGNORECASE)
    result = re.sub(r"\bоперативник\b", "operator", result, flags=re.IGNORECASE)
    result = re.sub(r"\bоперативника\b", "operator", result, flags=re.IGNORECASE)
    result = re.sub(r"\bоперативнике\b", "operator", result, flags=re.IGNORECASE)

    # 常见黑话
    for pattern, repl in RU_PRE_TRANSLATION_REPLACEMENTS:
        result = re.sub(pattern, repl, result, flags=re.IGNORECASE)

    result = " ".join(result.split())
    return result


def postprocess_en_translation(text: str) -> str:
    result = text.strip()

    for old, new in EN_REPLACEMENTS:
        result = result.replace(old, new)

    # 常见 EN 病句
    result = result.replace("skating rinks", "matches")
    result = result.replace("rollers", "matches")
    result = result.replace("reservation", "agreement")
    result = result.replace("Did you make a reservation?", "Did they agree on it?")
    result = result.replace("doesn't forgive", "punishes every mistake")
    result = result.replace("I am in the head", "I am going for the headshot")
    result = result.replace("I'm in the head", "I'm going for the headshot")
    result = result.replace("got carried away", "got flashed")

    for canonical in OPERATORS.keys():
        result = re.sub(_word_pattern(canonical), canonical, result, flags=re.IGNORECASE)

    result = " ".join(result.split())
    return result


def postprocess_zh_translation(text: str) -> str:
    result = text.strip()

    for old, new in ZH_REPLACEMENTS:
        result = result.replace(old, new)

    # 新增中文病句修正
    extra = [
        ("运营商", "干员"),
        ("操作员", "干员"),
        ("普通滚筒", "普通对局"),
        ("溜冰场", "对局"),
        ("滚筒", "对局"),
        ("滑冰场", "对局"),
        ("您预订了吗？", "说好了？"),
        ("预订了吗？", "说好了？"),
        ("进行了预订", "说好了"),
        ("在《流浪者》中", "用 Vagabond"),
        ("流浪者", "Vagabond"),
        ("这个家伙就是不原谅", "这人抓失误很狠"),
        ("不原谅", "不留情"),
        ("我在脑子里", "我打头"),
        ("我在头里", "我打头"),
        ("我击中了他的头", "我打头了"),
        ("用三分打他", "用三发打到他"),
        ("我有一个传奇", "我这个真是传奇"),
        ("得意忘形", "闪一下"),
        ("让我们得意忘形", "我们闪一下"),
        ("闪光手榴弹", "闪光弹"),
        ("健康值", "血量"),
        ("生命值", "血量"),
        ("装甲", "护甲"),
        ("能力", "技能"),
        ("小工具", "道具"),
    ]

    for old, new in extra:
        result = result.replace(old, new)

    # 干员名统一
    for canonical, data in OPERATORS.items():
        zh = data.get("zh", canonical)
        if zh != canonical:
            result = result.replace(canonical, zh)

    result = result.replace("阿飞拉 operator", "阿飞拉")
    result = result.replace("阿飞拉 干员", "阿飞拉")
    result = result.replace("Vagabond 干员", "Vagabond")

    result = " ".join(result.split())
    return result
