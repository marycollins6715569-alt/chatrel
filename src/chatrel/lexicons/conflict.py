"""Conflict-repair event detection lexicon.

Signal categories distinguish the *escalation arc* (anger/blame/threat),
the *vulnerability arc* (cry), the *stonewalling arc* (cold shutdown),
and the *repair arc* (apology, soothing, reconciliation).

Event detection then scores windows by the weighted sum of these signals.
"""

# ===== Escalation =====
ANGER_STRONG = {
    "生气了", "气死我了", "气死了", "气炸", "气炸了", "火大", "恼火",
    "烦死了", "烦死", "太烦了", "真的烦", "太烦", "好烦你",
    "讨厌死", "好讨厌", "受不了", "受够了", "受够你", "忍不了",
    "生气", "真生气", "很生气", "我气",
}

BLAME = {
    "你总是", "你从来不", "你从来没", "你就是", "你就知道",
    "你怎么老", "你每次都", "你怎么总是", "你能不能",
    "都怪你", "全怪你", "怪你", "因为你", "要不是你",
    "你根本", "你为什么总是", "你又",
}

THREAT_BREAK = {
    "分手", "不想要你", "不要你了", "拉黑", "删了你", "删你",
    "不理你", "走开", "滚", "别来烦", "别找我",
    "分开", "离开你", "不爱你了",
}

# ===== Vulnerability =====
# Note: "呜呜 / 呜呜呜" deliberately excluded — they're mostly playful
# whining in intimate chat, not distress.
CRY_DISTRESS = {
    "我哭了", "想哭", "我真的哭", "眼泪", "流泪",
    "委屈", "心累", "心寒", "失望透了",
    "为什么要这样", "我不想这样",
}

# ===== Stonewalling =====
STONEWALL_ACTIVE = {
    "不想说了", "别说了", "够了", "闭嘴", "不谈了", "不聊了",
    "就这样吧", "随便吧", "随你", "随你便", "爱咋咋地",
    "无所谓", "你高兴就好",
}

# ===== Repair arc =====
APOLOGY_STRONG = {
    "对不起", "我错了", "是我不好", "我不该", "我的错", "是我的问题",
    "抱歉", "原谅我", "我真的错了", "都是我不好", "错在我",
    "sorry", "soryr", "s o rry",
}
APOLOGY_WEAK = {
    "知道错了", "我改", "以后不会", "再也不", "我保证",
    "嗯嗯对不起", "好嘛对不起",
}

REPAIR_ATTEMPT = {
    "别生气了", "别气了", "宝宝别气", "宝别气", "别气嘛", "别恼",
    "好不好", "行不行", "好嘛", "我们和好", "我们不吵",
    "抱抱", "亲亲", "宝宝", "宝贝", "爱你", "我爱你",
    "心疼你", "宝贝对不起", "老公别气", "老婆别气",
}

RECONCILE = {
    "好啦", "好了好了", "不气了", "没事了", "和好吧", "和好了",
    "爱你", "我也爱你", "抱抱", "么么", "mua",
    "亲亲", "睡了宝", "晚安宝",
}

# ===== Helper sets =====
SECOND_PERSON = {"你", "您", "妳", "你的", "你这", "你真", "你就"}
THIRD_PARTY_INDICATORS = {
    "老师", "室友", "老板", "同事", "爸", "妈", "舍友", "教练",
    "那个", "有人", "这个人", "那人", "那种人",
}


SIGNAL_WEIGHTS = {
    "anger": 3.0,
    "blame": 4.0,
    "threat": 6.0,
    "cry": 2.5,
    "stonewall": 2.5,
    "apology_strong": 3.0,
    "apology_weak": 1.5,
    "repair": 2.0,
    "reconcile": 2.0,
}

SIGNAL_SETS: dict[str, set[str]] = {
    "anger": ANGER_STRONG,
    "blame": BLAME,
    "threat": THREAT_BREAK,
    "cry": CRY_DISTRESS,
    "stonewall": STONEWALL_ACTIVE,
    "apology_strong": APOLOGY_STRONG,
    "apology_weak": APOLOGY_WEAK,
    "repair": REPAIR_ATTEMPT,
    "reconcile": RECONCILE,
}

NEGATIVE_SIGNALS = ["anger", "blame", "threat", "cry", "stonewall"]
POSITIVE_SIGNALS = ["apology_strong", "apology_weak", "repair", "reconcile"]
