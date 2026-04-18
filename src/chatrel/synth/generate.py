"""Synthetic chat data generator.

Produces a 90-day, ~2000-message fictional couple chat that contains all
the signals the analyzers look for: greetings, intimacy escalation,
milestones, a few conflicts, some external-threat mentions, etc.

No real messages are ever copied — every line is stitched from template
pools. Use this to:
  * test the pipeline on a known schema
  * provide a demoable dataset in the repo (``sample_data/``)
  * generate screenshots for docs
"""
from __future__ import annotations

import random
from dataclasses import asdict
from datetime import datetime, timedelta

from chatrel.schema import Chat, Message

# ============================== Template pools ==============================

GREETING_OPEN = [
    "在吗", "在不在", "你好呀", "嗨", "你好", "hi",
]

SMALL_TALK = [
    "今天天气不错", "刚下课", "我在食堂", "忙不忙", "吃了吗", "在干嘛",
    "感觉今天好累", "刚看完一部电影", "我在写作业", "今天老师讲了好多东西",
    "刚出门", "我已经到宿舍了",
]

FRIENDLY = [
    "哈哈哈", "嘻嘻", "嘿嘿", "你好有趣", "真的吗", "然后呢", "好的",
    "原来如此", "我懂你", "哈哈哈哈", "很开心认识你",
]

PET_TALK_A = [
    "今天超开心", "刚才好好笑", "我笑死了", "哈哈哈哈哈", "嘻嘻",
    "对对对", "就是这样", "很棒",
]

SWEET = [
    "想你了", "好想你", "在干嘛呀宝宝", "宝宝", "宝贝", "乖",
    "亲亲", "抱抱", "么么", "mua", "爱你", "我爱你",
    "你是世界上最可爱的", "心跳加速",
    "好喜欢你", "你今天好好看",
]

SWEET_LONG = [
    "因为你的存在让我觉得每天都值得期待",
    "有时候想到你会突然笑出来",
    "想你的时候世界都变温柔了",
    "你在的时候我觉得自己是最好的我",
    "觉得和你在一起的每一天都是新鲜的",
]

DECLARE = [
    "我好像是真的喜欢你",
    "以后想和你一起去看海",
    "等我们毕业以后一起去远的地方",
    "我想让你知道你对我来说很重要",
    "我们以后要一直在一起",
    "我只想和你",
    "一辈子也不嫌长",
    "永远和你",
]

DEEP_DISCLOSURE = [
    "其实我小时候",
    "我一直觉得自己不够好",
    "我害怕有一天你会",
    "我以前从来没跟别人说过",
    "我爸妈关系不太好",
    "我其实很脆弱",
    "只有你知道我",
    "悄悄告诉你我",
]

MORNING = ["早安", "早上好", "起床了吗", "早", "醒了没", "宝宝早"]
NIGHT = ["晚安", "睡了", "做个好梦", "宝宝晚安", "我先睡了", "困了"]
CHECK_IN = ["吃了吗", "下课了吗", "到家了吗", "下班了吗"]

DREAM = [
    "昨晚梦到你了", "做了个奇怪的梦", "梦里你",
    "刚才又梦到你", "梦里我们",
]

CONFLICT_OPEN = [
    "你为什么总是不回我", "你根本不在乎", "你能不能好好回我消息",
    "烦死了", "你总是这样", "我真的生气了", "你每次都这样",
]
CONFLICT_ESCALATE = [
    "滚吧", "不想理你", "分手算了", "爱咋咋地", "随便你",
    "闭嘴", "别说了", "不想谈了",
]
CONFLICT_REPAIR_ME = [
    "我错了", "对不起", "是我不好", "我的错",
    "我真的错了", "原谅我好不好", "别生气了宝",
]
CONFLICT_REPAIR_TA = [
    "好啦", "算了", "不气了", "好吧", "没事了",
]
RECONCILE = [
    "爱你", "抱抱", "宝宝别气了", "我错了", "以后不会了", "亲亲",
]

EXT_EX = [
    "我前任发消息了", "前男友又来", "前任又找我聊天",
    "突然想起前任", "前女友朋友圈",
]
EXT_SUITOR_ME = [
    "今天有个男生加我", "有个男同学跟我告白了", "又被追了",
    "一个男的对我表白",
]
EXT_JEALOUS = [
    "吃醋了", "有点吃醋", "我酸了", "我吃你醋",
]
EXT_REASSURE = [
    "别担心", "放心", "我只有你", "你是唯一", "只爱你",
    "不会有别人", "心里只有你",
]

STRESSOR_ACAD = [
    "期末快到了好紧张", "作业写不完", "论文真难", "绩点要完了",
    "考试好多",
]
STRESSOR_FAM = [
    "我妈又在唠叨", "家里有点事", "老爸最近", "爸妈吵架了",
]
STRESSOR_DIST = [
    "异地好难受", "见不到你", "好久没见面了", "想见你想得不行",
]

# ============================== Helpers ==============================

def pick(pool: list[str]) -> str:
    return random.choice(pool)


def add_variation(msg: str) -> str:
    """Slight character-level variation to avoid exact duplicates."""
    choice = random.random()
    if choice < 0.15:
        return msg + random.choice(["呀", "啊", "哈", "~", "呗"])
    if choice < 0.20:
        return msg + random.choice(["哈哈", "嘻嘻"])
    return msg


# ============================== Main generator ==============================

def generate_synthetic_chat(
    seed: int = 42,
    days: int = 90,
    me_name: str = "Alex",
    partner_name: str = "Sam",
) -> Chat:
    """Build a fully-fake ~{days}-day chat with realistic signal density.

    Phases modeled:
      * Day 0–14 : getting-to-know, short & polite
      * Day 15–30: warming up, humor
      * Day 30–45: first "like" / "love", intensifying
      * Day 45–days: integrated, with occasional conflicts and stressors
    """
    rng = random.Random(seed)
    random.seed(seed)
    start = datetime(2025, 1, 1, 10, 0)
    msgs: list[Message] = []

    def add(ts: datetime, role: str, text: str, type_: str = "text") -> None:
        msgs.append(Message(
            ts=ts.timestamp(), role=role, text=add_variation(text), type=type_,
        ))

    cur = start

    # --- Phase 1: Initiating (days 0-14) ----------------------------
    for d in range(14):
        # a handful of exchanges per day, short
        day_base = start + timedelta(days=d, hours=rng.randint(10, 22))
        n_exchanges = rng.randint(5, 14)
        t = day_base
        role = rng.choice(["me", "partner"])
        for _ in range(n_exchanges):
            if rng.random() < 0.2 and d < 3:
                text = pick(GREETING_OPEN)
            else:
                text = pick(SMALL_TALK + FRIENDLY)
            add(t, role, text)
            t += timedelta(seconds=rng.randint(20, 300))
            role = "partner" if role == "me" else "me"

    # --- Phase 2: Experimenting (15-30) ---------------------------
    for d in range(14, 30):
        day_base = start + timedelta(days=d, hours=rng.randint(8, 23))
        n_exchanges = rng.randint(15, 40)
        t = day_base
        role = rng.choice(["me", "partner"])
        for _ in range(n_exchanges):
            pool = SMALL_TALK + FRIENDLY + PET_TALK_A
            if rng.random() < 0.15:
                pool = pool + CHECK_IN
            if d >= 20 and rng.random() < 0.10:
                pool = pool + [pick(NIGHT), pick(MORNING)]
            add(t, role, pick(pool))
            t += timedelta(seconds=rng.randint(20, 400))
            role = "partner" if role == "me" else "me"

    # --- Phase 3: Intensifying (30-45) - first love/want ----------
    # Day 30: first "喜欢" declaration
    t = start + timedelta(days=30, hours=22)
    add(t, "me", "我好像是真的喜欢你")
    t += timedelta(minutes=3)
    add(t, "partner", "我也")
    t += timedelta(minutes=1)
    add(t, "partner", "好喜欢你")

    # Day 35: first 爱你
    t = start + timedelta(days=35, hours=23, minutes=30)
    add(t, "partner", "宝宝")
    t += timedelta(seconds=30)
    add(t, "partner", "爱你")
    t += timedelta(seconds=45)
    add(t, "me", "我也爱你")

    for d in range(30, 45):
        day_base = start + timedelta(days=d, hours=rng.randint(8, 23))
        n_exchanges = rng.randint(25, 55)
        t = day_base
        role = rng.choice(["me", "partner"])
        for _ in range(n_exchanges):
            pool = SMALL_TALK + PET_TALK_A + FRIENDLY
            r = rng.random()
            if r < 0.12: pool = pool + SWEET
            elif r < 0.15: pool = pool + MORNING
            elif r < 0.18: pool = pool + NIGHT
            elif r < 0.20: pool = pool + CHECK_IN
            elif r < 0.22 and d >= 38: pool = pool + DREAM
            add(t, role, pick(pool))
            t += timedelta(seconds=rng.randint(15, 400))
            role = "partner" if role == "me" else "me"

    # --- Phase 4: Integrating (45-days) - conflicts + stressors ----
    # Day 50: first big "我们以后"
    t = start + timedelta(days=50, hours=22)
    add(t, "partner", "等我们毕业")
    t += timedelta(seconds=30)
    add(t, "partner", "以后一起去很多地方")
    t += timedelta(seconds=60)
    add(t, "me", "好呀")
    t += timedelta(seconds=30)
    add(t, "me", "一辈子")

    # Day 55: first conflict
    t = start + timedelta(days=55, hours=19)
    add(t, "me", "你为什么总是不回我")
    t += timedelta(minutes=2)
    add(t, "me", "我等了你一下午")
    t += timedelta(minutes=5)
    add(t, "partner", "烦死了")
    t += timedelta(minutes=1)
    add(t, "partner", "我又不是只有你这一件事")
    t += timedelta(minutes=10)
    add(t, "me", "我生气了")
    t += timedelta(minutes=15)
    add(t, "partner", "滚吧")
    t += timedelta(minutes=30)
    add(t, "me", "对不起")
    t += timedelta(minutes=1)
    add(t, "me", "我错了")
    t += timedelta(minutes=3)
    add(t, "me", "别生气了宝宝")
    t += timedelta(minutes=20)
    add(t, "partner", "好啦")
    t += timedelta(minutes=1)
    add(t, "partner", "爱你")

    # Day 60: ex mention + reassurance
    t = start + timedelta(days=60, hours=20)
    add(t, "partner", "我前任刚刚发消息了")
    t += timedelta(minutes=2)
    add(t, "me", "吃醋了")
    t += timedelta(seconds=30)
    add(t, "me", "有点酸")
    t += timedelta(minutes=3)
    add(t, "partner", "别担心")
    t += timedelta(seconds=20)
    add(t, "partner", "只有你")
    t += timedelta(seconds=30)
    add(t, "partner", "你是唯一")

    # Day 68: suitor + reassurance
    t = start + timedelta(days=68, hours=18)
    add(t, "me", "今天有个男生加我微信")
    t += timedelta(minutes=3)
    add(t, "me", "好像是想追我")
    t += timedelta(minutes=5)
    add(t, "partner", "然后呢")
    t += timedelta(minutes=2)
    add(t, "me", "我说我有男朋友了")
    t += timedelta(minutes=1)
    add(t, "me", "拒绝了")
    t += timedelta(minutes=3)
    add(t, "partner", "乖")
    t += timedelta(minutes=1)
    add(t, "partner", "爱你")

    # Day 75: second conflict (smaller)
    t = start + timedelta(days=75, hours=22)
    add(t, "partner", "你每次都这样")
    t += timedelta(minutes=2)
    add(t, "partner", "真烦")
    t += timedelta(minutes=3)
    add(t, "me", "我错了")
    t += timedelta(minutes=10)
    add(t, "partner", "算了")

    # Day 80: deep disclosure from me
    t = start + timedelta(days=80, hours=23)
    add(t, "me", "其实我小时候爸妈关系不太好")
    t += timedelta(minutes=3)
    add(t, "me", "我一直觉得自己不够好")
    t += timedelta(minutes=2)
    add(t, "me", "只有你知道我这些")
    t += timedelta(minutes=5)
    add(t, "partner", "我懂你")
    t += timedelta(seconds=30)
    add(t, "partner", "抱抱")
    t += timedelta(seconds=30)
    add(t, "partner", "有我在")

    # Fill in Phase 4 everyday chatter
    for d in range(45, days):
        if d in {55, 60, 68, 75, 80}:
            continue  # event days above
        day_base = start + timedelta(days=d, hours=rng.randint(8, 23))
        n_exchanges = rng.randint(25, 60)
        t = day_base
        role = rng.choice(["me", "partner"])
        for _ in range(n_exchanges):
            pool = SMALL_TALK + PET_TALK_A + FRIENDLY
            r = rng.random()
            if r < 0.10: pool = pool + SWEET
            elif r < 0.12: pool = pool + MORNING
            elif r < 0.14: pool = pool + NIGHT
            elif r < 0.16: pool = pool + CHECK_IN
            elif r < 0.18: pool = pool + DREAM
            elif r < 0.20 and d >= 60: pool = pool + SWEET_LONG
            elif r < 0.22 and d >= 70: pool = pool + DEEP_DISCLOSURE
            elif r < 0.24: pool = pool + STRESSOR_ACAD
            elif r < 0.26 and d % 10 == 0: pool = pool + STRESSOR_FAM
            elif r < 0.28 and d % 15 == 0: pool = pool + STRESSOR_DIST
            add(t, role, pick(pool))
            t += timedelta(seconds=rng.randint(15, 500))
            role = "partner" if role == "me" else "me"

    # Scatter a few more declarations in last quarter
    for extra_day in range(60, days, 7):
        t = start + timedelta(days=extra_day, hours=23, minutes=rng.randint(0, 59))
        add(t, rng.choice(["me", "partner"]), pick(DECLARE))
        t += timedelta(minutes=rng.randint(1, 5))
        add(t, rng.choice(["me", "partner"]), pick(SWEET_LONG))

    msgs.sort(key=lambda m: m.ts)
    return Chat(me_name=me_name, partner_name=partner_name, messages=msgs)


if __name__ == "__main__":
    import argparse, json
    from pathlib import Path

    ap = argparse.ArgumentParser(description="Generate synthetic couple chat.")
    ap.add_argument("--out", type=Path, default=Path("synthetic_couple.json"))
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--days", type=int, default=90)
    ap.add_argument("--me", default="Alex")
    ap.add_argument("--partner", default="Sam")
    args = ap.parse_args()

    chat = generate_synthetic_chat(seed=args.seed, days=args.days,
                                     me_name=args.me, partner_name=args.partner)
    args.out.write_text(
        json.dumps(chat.to_dict(), ensure_ascii=False), encoding="utf-8",
    )
    print(f"wrote {len(chat)} messages -> {args.out}")
