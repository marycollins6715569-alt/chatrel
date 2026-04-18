"""External-threat / resilience lexicon.

Probes the relationship's resistance to third-party poaching, jealousy
triggers, and general external stressors (academic / family / distance /
health). Defense signals are exclusivity / trust / we-ness / boundary.
"""

# ===== Romantic external threats =====
EX_PARTNER = {
    "前任", "前男友", "前女友", "前男朋友", "前女朋友",
    "前对象", "以前的对象", "上一个", "上一任", "前女", "前男",
    "ex", "Ex",
}

# Stripped of "喜欢我 / 喜欢你" — these are standard romantic chatter,
# not external-threat signals.
SUITOR_REFERENCES = {
    "追我的", "有人追我", "追我的人",
    "暗恋我", "对我表白", "给我表白", "和我表白", "跟我表白",
    "告白我", "向我表白", "对我告白",
    "追你的", "有人追你", "追你的人",
    "暗恋你", "对你表白", "给你表白", "和你表白", "跟你表白",
    "告白你", "向你表白", "对你告白",
    "被表白", "被告白", "被追",
    "示好", "约我出去", "约你出去",
}

OTHER_INTERACTION = {
    "别的男生", "别的女生", "别的男的", "别的女的",
    "其他男生", "其他女生", "其他男的", "其他女的",
    "另一个男", "另一个女", "另外的男", "另外的女",
    "男同学", "女同学",
}

RIVAL_DIRECT = {
    "情敌", "小三", "第三者", "舔狗",
    "绿茶", "备胎", "渣男", "渣女",
    "挖墙脚", "撬人", "插足",
}

# ===== Internal suspicion / jealousy =====
SUSPICION_QUESTION = {
    "你和谁", "你跟谁", "在跟谁", "在和谁",
    "和谁聊", "跟谁聊", "给谁发", "发给谁",
    "昨晚和谁", "昨晚跟谁", "晚上跟谁", "晚上和谁",
    "这几天和谁", "这几天跟谁",
    "是不是还有别人", "是不是有别人", "是不是喜欢别人",
    "有没有别人", "有没有别的",
    "是不是还喜欢", "是不是还有",
    "有人追你吗", "有人喜欢你吗", "有人约你吗",
    "是不是在和", "是不是和她", "是不是和他",
    "心里还有", "忘不了她", "忘不了他",
}

ACCUSATION_HINT = {
    "你心里有别人", "你有别人", "你不止", "你不只我",
    "你喜欢别人", "你爱别人", "你和别人",
    "你心不在", "你不专一", "你三心二意",
    "你一边", "你又",
}

# Stripped of single-char "醋" — matches 米醋/加醋 food-related contexts.
JEALOUSY_DIRECT = {
    "吃醋了", "吃醋", "吃飞醋", "吃干醋", "好吃醋",
    "我吃醋", "吃你的醋", "让我吃醋",
    "我酸了", "有点酸", "酸了", "酸酸的",
    "嫉妒了", "嫉妒", "我嫉妒", "好嫉妒",
    "眼红", "我眼红",
}

# Stripped of "我的" — too generic (occurs in almost every message).
POSSESSIVE = {
    "你是我的", "你归我", "归我", "是我的人",
    "我一个人的", "只能属于我", "属于我", "独占",
    "不许你", "不准你", "不可以和别的",
    "只能我", "你只能",
}

# ===== Defense arc =====
EXCLUSIVITY_STRONG = {
    "只有你", "只爱你", "只喜欢你", "非你不可",
    "唯一", "独一无二", "心里只有你", "眼里只有你",
    "心里只有一个", "不会爱别人", "不会喜欢别人",
    "不会和别人", "不会对别人", "只和你",
    "只会和你", "只对你", "其他人都",
}

TRUST_EXPRESS = {
    "相信你", "我信你", "信任你", "我相信你", "我相信",
    "我信", "我当然信", "当然信", "我完全相信",
    "不怀疑", "没怀疑",
}

REASSURANCE_TO_PARTNER = {
    "你放心", "放心", "别担心", "不用担心",
    "不会的", "我不会", "我不会的",
    "你是唯一", "你是我的唯一",
    "只会是你", "绝对是你", "肯定是你",
    "我只要你", "我只想你",
}

WE_NESS_STRONG = {
    "我们俩", "咱俩", "就我们", "只有我们",
    "我们两个", "就咱", "就我和你", "就你和我",
    "你和我", "我和你",
    "我们一起", "咱们一起", "咱俩一起",
    "我们的", "咱们的", "我们之间",
}

BOUNDARY_DEFEND = {
    "我有对象", "我有男朋友", "我有女朋友",
    "我女朋友", "我男朋友",
    "我老公", "我老婆",
    "已经有", "我已经",
    "拒绝", "我拒绝", "没兴趣",
    "别想", "想都别想",
}

# ===== General stressors =====
STRESSOR_ACADEMIC = {
    "考试", "期末", "期中", "作业", "论文", "答辩",
    "挂科", "绩点", "gpa", "GPA",
    "学业", "课业", "项目", "deadline",
}
STRESSOR_FAMILY = {
    "我爸", "我妈", "家里", "爸妈", "父母",
    "老爸", "老妈", "家人", "亲戚",
}
STRESSOR_PHYSICAL = {
    "异地", "分开", "见不到", "想见面", "见不到面",
    "好久没见", "太远了",
    "放假回", "回家了", "回学校",
}
STRESSOR_HEALTH = {
    "生病", "感冒", "发烧", "不舒服", "咳嗽",
    "好难受", "头疼", "肚子疼", "胃疼",
    "嗓子疼", "发炎", "请假", "看医生", "医院",
}
STRESSOR_TIMING = {
    "忙", "很忙", "真忙", "太忙", "好忙",
    "没时间", "没空", "没功夫",
    "加班", "熬夜",
}


ALL_DIMS: dict[str, set[str]] = {
    "ex_partner": EX_PARTNER,
    "suitor": SUITOR_REFERENCES,
    "other_interaction": OTHER_INTERACTION,
    "rival_direct": RIVAL_DIRECT,
    "suspicion": SUSPICION_QUESTION,
    "accusation": ACCUSATION_HINT,
    "jealousy": JEALOUSY_DIRECT,
    "possessive": POSSESSIVE,
    "excl_strong": EXCLUSIVITY_STRONG,
    "trust": TRUST_EXPRESS,
    "reassure": REASSURANCE_TO_PARTNER,
    "we_ness": WE_NESS_STRONG,
    "boundary": BOUNDARY_DEFEND,
    "stress_academic": STRESSOR_ACADEMIC,
    "stress_family": STRESSOR_FAMILY,
    "stress_physical": STRESSOR_PHYSICAL,
    "stress_health": STRESSOR_HEALTH,
    "stress_timing": STRESSOR_TIMING,
}

THREAT_SOURCE = ["ex_partner", "suitor", "rival_direct", "other_interaction"]
INTERNAL_SUSPICION = ["suspicion", "accusation", "jealousy", "possessive"]
DEFENSE_RESPONSE = ["excl_strong", "trust", "reassure", "we_ness", "boundary"]
STRESSORS = [
    "stress_academic", "stress_family", "stress_physical",
    "stress_health", "stress_timing",
]
