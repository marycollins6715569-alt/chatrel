"""Attachment (ECR-R) + Gottman Four Horsemen lexicons.

Grounded in:
- Bartholomew & Horowitz (1991) four-category attachment model
- Fraley, Waller & Brennan (2000) ECR-R dimensional model (Anxiety / Avoidance)
- Gottman (1994) "Four Horsemen" of relationship dissolution
- Gottman 5:1 "magic ratio" of positive-to-negative interactions
"""

# ===== Anxiety dimension =====
ANX_REASSURANCE = {
    "你爱我吗", "你还爱我吗", "你喜欢我吗", "你还喜欢我吗",
    "你在吗", "你还在吗", "你在不在", "你还在不在",
    "你讨厌我吗", "你烦我吗", "你想我吗",
    "你是不是生气了", "你是不是不爱我了", "你是不是不想理我",
}
ANX_HYPERVIG = {
    "怎么还不回", "咋不回", "怎么不回我", "不回我", "不理我",
    "为什么不回", "为什么不理我", "为什么不说话",
    "你去哪了", "你去哪儿了", "你在干嘛", "你在做什么",
    "看到我消息了吗", "你看我消息了吗",
}
ANX_PROTEST = {
    "求你", "求求你", "不要走", "别走", "不要离开", "别离开",
    "不要不理", "别不理我", "你不要我了", "你不爱我了",
    "我求你", "回来", "回我", "回复我",
}
ANX_SELF_DEP = {
    "我是不是很烦", "我是不是烦", "我好烦你", "我好烦吧",
    "都怪我", "是我不好", "我不配", "我真的很烦",
    "我错了", "对不起对不起",
}
ANX_CLING = {
    "好想你", "想死你", "想你了", "想你", "舍不得你", "舍不得",
    "不想挂", "别挂", "再陪我", "再多说会", "不要睡",
    "陪我一会", "再聊会",
}

# ===== Avoidance dimension =====
AVO_MINIMIZE = {
    "随便", "无所谓", "都行", "都可以", "都一样",
    "没事", "没什么", "算了", "就这样", "就那样",
    "不重要", "小事", "不用管", "没关系",
}
AVO_DEFLECT = {
    "不想说", "懒得说", "没什么好说", "以后再说",
    "别问了", "不谈了", "不说了", "不想谈",
    "没什么可聊", "就这样吧",
}
AVO_DISTANCE = {
    "自己来", "自己搞定", "我自己", "一个人",
    "不用你", "不需要", "我能搞定", "不麻烦", "别管我",
}
AVO_CLOSE_OUT = {
    "睡了", "我去睡了", "先这样", "去忙了", "有事",
    "不聊了", "下次吧", "改天", "先下了", "先撤",
}

# ===== Security markers =====
SEC_DIRECT = {
    "我觉得", "我认为", "我希望", "我需要", "我想",
    "我感觉", "我担心",
}
SEC_REPAIR = {
    "是我的问题", "我的问题", "是我不对", "我们谈谈",
    "我们聊聊", "我理解你", "我懂你", "我能理解",
}
SEC_REASSURE_OTHER = {
    "别担心", "没事的", "我在这", "我在呀", "有我在",
    "放心", "慢慢来", "不着急", "别急", "会好的",
}

# ===== Gottman Four Horsemen =====
CRITICISM = {
    "你总是", "你从来不", "你从来没", "你就知道", "你根本不",
    "你老是", "你每次都", "你就不能", "你怎么总是",
    "你这个人", "你这人",
}

CONTEMPT = {
    # Note: "笑死 / 笑死人" are excluded — in modern Chinese they're
    # overwhelmingly "lmao" rather than contempt. Be strict here.
    "你配吗", "凭你", "你也配", "就你", "你懂什么",
    "可笑", "真可笑", "真有意思",
    "以为自己", "装什么", "看不起",
}

DEFENSIVENESS = {
    "又不是我", "不是我", "不是我的错", "为什么总是我",
    "你也有错", "你也一样", "你也不是", "我哪里错了",
    "凭什么", "我又没",
}

STONEWALLING = {
    "不想说了", "别说了", "够了", "闭嘴", "不谈了", "不聊了",
    "就这样吧", "随你", "爱咋咋地", "随便你",
}

# ===== Gottman 5:1 magic ratio =====
POS_AFFECT = {
    "谢谢", "哈哈", "嘻嘻", "嘿嘿", "么么", "mua",
    "爱你", "喜欢你", "好爱", "想你", "宝宝", "宝贝",
    "亲爱的", "老婆", "老公", "心肝", "辛苦了", "心疼",
    "陪你", "一起", "好棒", "厉害", "真棒", "赞", "牛",
    "开心", "幸福", "温暖", "舒服", "满足",
    "嘻", "哈哈哈", "笑死", "破涕为笑",
}
NEG_AFFECT = {
    "讨厌", "恨你", "恨死", "生气", "气死了", "火大", "气炸",
    "不爽", "难过", "想哭", "崩溃", "失望", "伤心",
    "吵架", "分手", "烦死", "真烦", "超烦", "好烦",
    "滚开", "受够", "烦人", "气人", "讨厌死",
}


# ===== Grouping =====
ATTACH_DIMS: dict[str, set[str]] = {
    "anx_reassurance": ANX_REASSURANCE,
    "anx_hypervig": ANX_HYPERVIG,
    "anx_protest": ANX_PROTEST,
    "anx_self_dep": ANX_SELF_DEP,
    "anx_cling": ANX_CLING,
    "avo_minimize": AVO_MINIMIZE,
    "avo_deflect": AVO_DEFLECT,
    "avo_distance": AVO_DISTANCE,
    "avo_close_out": AVO_CLOSE_OUT,
    "sec_direct": SEC_DIRECT,
    "sec_repair": SEC_REPAIR,
    "sec_reassure_other": SEC_REASSURE_OTHER,
    "horseman_crit": CRITICISM,
    "horseman_cont": CONTEMPT,
    "horseman_def": DEFENSIVENESS,
    "horseman_stone": STONEWALLING,
    "pos_affect": POS_AFFECT,
    "neg_affect": NEG_AFFECT,
}

ANXIETY_GROUPS = [
    "anx_reassurance", "anx_hypervig", "anx_protest",
    "anx_self_dep", "anx_cling",
]
AVOIDANCE_GROUPS = [
    "avo_minimize", "avo_deflect", "avo_distance", "avo_close_out",
]
SECURITY_GROUPS = ["sec_direct", "sec_repair", "sec_reassure_other"]
HORSEMEN = [
    "horseman_crit", "horseman_cont", "horseman_def", "horseman_stone",
]

STYLE_LABELS = {
    "secure": "Secure",
    "anxious": "Anxious-Preoccupied",
    "avoidant": "Dismissing-Avoidant",
    "fearful": "Fearful-Avoidant",
}
STYLE_LABELS_ZH = {
    "secure": "Secure 安全型",
    "anxious": "Anxious-Preoccupied 焦虑-先占型",
    "avoidant": "Dismissing-Avoidant 回避-疏离型",
    "fearful": "Fearful-Avoidant 恐惧-回避型",
}
