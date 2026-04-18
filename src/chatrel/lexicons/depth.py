"""Depth / intimacy-progression lexicon.

Grounded in:
- Sternberg (1986) Triangular Theory of Love: Intimacy × Passion × Commitment
- Altman & Taylor (1973) Social Penetration: self-disclosure onion
- Pennebaker et al. LIWC: pronouns, cognition, affect as relational signals

See ``docs/methodology.md`` for references.
"""

# ===== Sternberg · Intimacy =====
DISCLOSURE_SHALLOW = {
    "我今天", "我刚", "我在", "我吃", "我回", "我去", "我就", "我有",
}
DISCLOSURE_MEDIUM = {
    "我觉得", "我认为", "我想", "我希望", "我喜欢", "我讨厌", "我打算",
    "我决定", "我感觉", "我以为", "我记得", "我一直",
}
DISCLOSURE_DEEP = {
    "我害怕", "我担心", "我焦虑", "我难过", "我哭", "我崩溃", "我不安",
    "我其实", "我小时候", "我以前", "我童年", "我爸", "我妈", "我家里",
    "我之前", "告诉你", "跟你说", "悄悄", "秘密", "从没", "从未告诉",
    "只有你", "只跟你", "只对你", "我曾经", "我经历",
    "我一个人", "我孤独", "我寂寞", "我自卑", "我脆弱",
}

CARE_SUPPORT = {
    "辛苦了", "累了吧", "多喝水", "早点睡", "好好吃饭", "别熬夜", "照顾好",
    "注意身体", "保重", "抱抱", "没事的", "别难过", "我心疼", "心疼你",
    "我懂你", "我理解", "我支持", "陪你", "陪着你", "有我在", "我在这",
}

# ===== Sternberg · Passion =====
LOVE_EXPLICIT = {
    "爱你", "我爱你", "好爱你", "爱死你", "超爱你", "爱你呀", "爱爱",
}
LONGING = {
    "想你", "好想你", "超想你", "想死你", "想你了", "我想你", "想见你",
    "见不到", "不想分开", "离不开", "舍不得",
}
HEART_FLUTTER = {
    "心动", "心跳", "脸红", "害羞", "好看", "漂亮", "帅", "喜欢你",
    "钟情", "迷恋", "只想你", "眼里只有", "心里都是",
}
PHYSICAL_AFFECTION = {
    "亲亲", "亲一口", "么么", "mua", "抱抱", "抱你", "抱一下", "拥抱",
    "贴贴", "贴贴你", "蹭蹭", "摸摸", "牵手", "亲亲你", "亲一个",
    "举高高", "贴着", "靠着",
}
PET_NAMES_SEED = {
    "宝宝", "宝贝", "老婆", "老公", "亲爱的", "心肝", "小宝贝", "小宝",
    "我的宝", "我的心肝", "媳妇", "老婆子", "老公公", "乖乖", "崽",
    "傻宝", "小傻瓜", "笨蛋", "小笨蛋", "呆子",
}

# ===== Sternberg · Commitment =====
FUTURE_TOGETHER = {
    "我们以后", "等我们", "以后一起", "以后我们", "将来我们", "将来一起",
    "以后带你", "等我毕业", "等你毕业", "等我们毕业", "以后去", "将来去",
    "明年", "后年", "十年", "一辈子", "永远", "一生", "到老", "白头",
}
RELATIONSHIP_TERMS = {
    "在一起", "谈恋爱", "女朋友", "男朋友", "对象", "女友", "男友",
    "我女朋友", "我男朋友", "男女朋友", "恋爱",
}
MARRIAGE_TERMS = {
    "结婚", "婚礼", "嫁", "娶", "求婚", "彩礼", "婚纱", "蜜月", "新郎", "新娘",
    "老婆", "老公", "夫妻", "婚后", "订婚",
}
EXCLUSIVITY = {
    "只爱你", "只喜欢你", "只要你", "只有你", "非你不可", "只想和你",
    "唯一", "独一无二", "不会变心", "不离不弃",
}
DEVOTION = {
    "为你", "陪你", "守护", "保护你", "照顾你", "宠你", "对你好", "对你负责",
    "相信我", "信任你", "值得", "配得上", "不放手",
}

# ===== Daily rituals =====
MORNING_GREETING = {"早安", "早上好", "起床了", "起了吗", "早呀", "早早",
                     "宝宝早", "老公早", "老婆早"}
NIGHT_GREETING = {"晚安", "睡了", "做个好梦", "晚安呀", "晚安宝", "宝宝晚安",
                   "我去睡了", "睡吧", "做梦见到你", "睡不着"}
DREAM = {"做梦", "梦到", "梦见", "昨晚梦到", "昨晚梦见", "梦里", "做了个梦",
         "梦到你"}
CHECK_IN = {"吃了吗", "吃饭了吗", "下课了吗", "下班了吗", "到家了吗",
             "到了吗", "起床没", "醒了吗", "睡了没"}

# ===== Joint activity =====
JOINT_ACTIVITY = {
    "一起看", "一起吃", "一起去", "一起玩", "我们看", "我们吃", "我们去",
    "一起走", "一起来", "我们一起", "陪我", "带我", "带你",
}
COMMITMENT_WORK = {
    "我错了", "对不起", "抱歉", "我道歉", "别生气", "原谅我", "我改",
    "以后不会", "再也不", "我保证", "不会再", "我答应",
}

# ===== Decline / Knapp coming-apart signals =====
DECLINE_DIFFERENTIATE = {"你不懂", "你不理解", "你跟我不一样", "不一样",
                          "算了吧", "没意思"}
DECLINE_CIRCUMSCRIBE = {"不想说", "不谈了", "以后再说", "懒得", "没什么好说"}
DECLINE_STAGNATE = {"无聊", "没话说", "不知道说什么", "没什么事", "日常",
                     "老样子"}
DECLINE_AVOID = {"很忙", "没时间", "在忙", "等我忙完", "先不聊了"}


# ===== Group aggregation =====
ALL_DIMS: dict[str, set[str]] = {
    "disclosure_shallow": DISCLOSURE_SHALLOW,
    "disclosure_medium": DISCLOSURE_MEDIUM,
    "disclosure_deep": DISCLOSURE_DEEP,
    "care_support": CARE_SUPPORT,
    "love_explicit": LOVE_EXPLICIT,
    "longing": LONGING,
    "heart_flutter": HEART_FLUTTER,
    "physical_affection": PHYSICAL_AFFECTION,
    "pet_names": PET_NAMES_SEED,
    "future_together": FUTURE_TOGETHER,
    "relationship_terms": RELATIONSHIP_TERMS,
    "marriage_terms": MARRIAGE_TERMS,
    "exclusivity": EXCLUSIVITY,
    "devotion": DEVOTION,
    "morning_greet": MORNING_GREETING,
    "night_greet": NIGHT_GREETING,
    "dream": DREAM,
    "check_in": CHECK_IN,
    "joint_activity": JOINT_ACTIVITY,
    "commitment_work": COMMITMENT_WORK,
    "decline_diff": DECLINE_DIFFERENTIATE,
    "decline_circ": DECLINE_CIRCUMSCRIBE,
    "decline_stag": DECLINE_STAGNATE,
    "decline_avoid": DECLINE_AVOID,
}

STERNBERG: dict[str, list[str]] = {
    "intimacy": ["disclosure_medium", "disclosure_deep", "care_support"],
    "passion": ["love_explicit", "longing", "heart_flutter", "physical_affection"],
    "commitment": [
        "future_together", "relationship_terms", "marriage_terms",
        "exclusivity", "devotion",
    ],
}
ROUTINE = ["morning_greet", "night_greet", "check_in", "dream"]
DECLINE = ["decline_diff", "decline_circ", "decline_stag", "decline_avoid"]

# ===== LIWC-lite pronouns / cognition / social =====
PRONOUN_I = {"我", "俺", "本人", "我自己"}
PRONOUN_YOU = {"你", "您", "你自己", "妳"}
PRONOUN_WE = {"我们", "咱", "咱们", "俩", "我俩", "两个人", "咱俩"}
PRONOUN_HESHE = {"他", "她", "他们", "她们", "那个人"}

POS_EMOTION = {
    "开心", "快乐", "高兴", "幸福", "喜欢", "爱", "满足", "安心", "感动",
    "温暖", "甜", "舒服", "舒心", "放心", "欢喜", "惊喜", "感激", "感谢",
    "哈哈", "嘿嘿", "嘻嘻", "哈哈哈", "棒", "赞", "好玩", "有趣", "激动",
    "心动", "心安", "治愈", "暖", "宠", "宝", "亲", "么么", "亲亲", "抱抱",
}
NEG_EMOTION = {
    "难过", "伤心", "痛苦", "悲伤", "失望", "沮丧", "郁闷", "低落", "委屈",
    "孤独", "害怕", "恐惧", "担心", "焦虑", "紧张", "烦", "烦躁", "崩溃",
    "难受", "不舒服", "累", "疲惫", "无力", "空虚", "绝望", "痛", "心痛",
    "哭", "流泪", "抑郁", "遗憾", "后悔",
}
ANGER = {"生气", "愤怒", "气", "火", "恼火", "烦死", "气死", "讨厌", "恨",
         "烦人", "滚"}
ANXIETY = {"焦虑", "紧张", "担心", "怕", "害怕", "惊慌", "不安", "慌",
           "惶恐", "忧虑"}
SADNESS = {"难过", "伤心", "悲伤", "哭", "眼泪", "流泪", "心碎", "失落",
           "孤单", "寂寞"}

COGNITIVE_INSIGHT = {"觉得", "认为", "明白", "理解", "知道", "意识到",
                      "发现", "看出", "看来", "想通"}
COGNITIVE_CAUSE = {"因为", "所以", "因此", "导致", "造成", "引起", "结果",
                    "如果", "那么", "原因"}
COGNITIVE_DISCREP = {"应该", "本该", "要是", "如果", "希望", "想要",
                      "但是", "不过", "可是", "却"}
COGNITIVE_TENTAT = {"可能", "大概", "也许", "或许", "差不多", "似乎",
                     "好像", "感觉", "估计"}
COGNITIVE_CERTAIN = {"肯定", "一定", "绝对", "必须", "确实", "真的",
                      "当然", "毫无疑问"}

SOCIAL = {"我们", "一起", "朋友", "家人", "大家", "同学", "帮", "陪",
          "见面", "约", "聚"}
AFFILIATION = {"一起", "陪", "见", "约", "抱", "拥抱", "亲", "贴", "粘",
                "宝宝", "宝贝"}

PAST = {"之前", "以前", "刚才", "昨天", "那天", "那时", "曾经", "过去",
        "了", "过"}
PRESENT = {"现在", "此刻", "今天", "这会", "正", "在", "着"}
FUTURE = {"以后", "将来", "未来", "明天", "后天", "下周", "下个月",
          "打算", "准备", "要", "会"}

# Attachment proxy phrases (anxious / avoidant / reassurance)
INTIMACY_HIGH = {
    "爱你", "喜欢你", "想你", "么么", "抱抱", "亲亲", "宝贝", "宝宝", "老婆",
    "老公", "亲爱的", "心肝", "我的宝", "亲爱", "小宝贝", "宝宝儿",
}
ATTACHMENT_ANXIOUS = {
    "你在吗", "怎么不回", "为什么不", "你是不是", "你还爱我吗", "你不要我了",
    "别离开", "不要走", "求你", "离开我", "不要不理我", "是不是生气了",
    "我是不是", "对不起", "别生气",
}
ATTACHMENT_AVOIDANT = {
    "随便", "无所谓", "算了", "不重要", "没事", "都行", "就这样", "懒得",
    "不想说", "不谈了", "以后再说",
}
REASSURANCE_LEX = {
    "放心", "没事", "别担心", "会好的", "一切都好", "我在", "有我", "相信我",
    "不会的", "别怕",
}
CONFLICT_LEX = {
    "吵架", "生气了", "别烦", "别说了", "闭嘴", "滚", "烦死", "讨厌", "过分",
    "够了", "不想理", "拉黑", "分手",
}
APOLOGY_LEX = {"对不起", "抱歉", "不好意思", "我错了", "原谅我", "别生气了",
               "我的错"}


def laugh_intensity(text: str) -> int:
    """Longest consecutive repetition of 哈/嘻/嘿/hhh/233 in ``text``. Used
    as a coarse proxy for humor intensity."""
    import re
    if not text:
        return 0
    m = re.findall(r"哈{2,}|嘻{2,}|嘿{2,}|hhh+|233+|23{2,}|www+|嗝{2,}", text)
    return max((len(s) for s in m), default=0)
