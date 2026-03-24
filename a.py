import streamlit as st
import random
import json
import os
from PIL import Image
import pandas as pd
import time

# ====================== 页面配置 ======================
st.set_page_config(
    page_title="七星调酒师",
    page_icon="🍶",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ====================== 多人接力模式数据 ======================
def save_team_data(team_data):
    with open("team_data.json", "w", encoding="utf-8") as f:
        json.dump(team_data, f, ensure_ascii=False, indent=2)

def load_team_data():
    if os.path.exists("team_data.json"):
        with open("team_data.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            if "player_avatars" not in data:
                data["player_avatars"] = ["👧", "👦", "🧑‍💼", "🧑‍🎨"]
            if "player_scores" not in data:
                data["player_scores"] = [0]*len(data["players"])
            return data
    return {
        "players": ["玩家1", "玩家2", "玩家3", "玩家4"],
        "player_avatars": ["👧", "👦", "🧑‍💼", "🧑‍🎨"],
        "current_idx": 0,
        "total_score": 0,
        "round_history": [],
        "player_scores": [0, 0, 0, 0]
    }

team = load_team_data()

# ====================== 原有游戏数据 ======================
def save_data(score, achievements, inventory):
    data = {"score": score, "achievements": achievements, "inventory": inventory}
    with open("game_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

def load_data():
    if os.path.exists("game_data.json"):
        with open("game_data.json", "r", encoding="utf-8") as f:
            return json.load(f)
    return {"score": 0, "achievements": [], "inventory": []}

data = load_data()
score = data.get("score", 0)
achievements = data.get("achievements", [])
inventory = data.get("inventory", [])

# ====================== 调酒材料 ======================
base_wines = [
    "经典奶油米酒", "青提奶油米酒", "水蜜桃米酒",
    "玉米米酒", "茉莉米酒", "椰椰米酒",
    "荔枝米酒", "桂花米酒", "草莓米酒"
]

ingredients = [
    "气泡水", "蜂蜜", "柠檬", "薄荷", "椰乳",
    "葡萄汁", "桃子酱", "酸奶", "冰球", "玫瑰酱",
    "百香果", "气泡酒", "荔枝糖浆", "桂花蜜",
    "草莓酱", "咸奶盖", "蝶豆花汁", "生姜片"
]

decorations = [
    "薄荷叶", "柠檬片", "玫瑰花瓣", "青提粒", "桃子片",
    "桂花碎", "草莓干", "盐渍樱花", "金箔纸", "迷迭香"
]

dec_img_map = {
    "薄荷叶": "🌿", "柠檬片": "🍋", "玫瑰花瓣": "🌹", "青提粒": "🍇", "桃子片": "🍑",
    "桂花碎": "🌼", "草莓干": "🍓", "盐渍樱花": "🌸", "金箔纸": "✨", "迷迭香": "🪴"
}

ing_img_map = {
    "气泡水": "💧", "蜂蜜": "🍯", "柠檬": "🍋", "薄荷": "🌿", "椰乳": "🥥",
    "葡萄汁": "🍇", "桃子酱": "🍑", "酸奶": "🥛", "冰球": "🧊", "玫瑰酱": "🌹",
    "百香果": "🍊", "气泡酒": "🍾", "荔枝糖浆": "🍒", "桂花蜜": "🌼",
    "草莓酱": "🍓", "咸奶盖": "🥛", "蝶豆花汁": "🔵", "生姜片": "🫚"
}

base_color_map = {
    "经典奶油米酒": "#FFF8E1", "青提奶油米酒": "#C8E6C9", "水蜜桃米酒": "#FFCCBC",
    "玉米米酒": "#FFF59D", "茉莉米酒": "#F1F8E9", "椰椰米酒": "#F5F5F5",
    "荔枝米酒": "#FFE4E1", "桂花米酒": "#FFFACD", "草莓米酒": "#FFB6C1"
}

# ====================== 奖品 ======================
rewards = [
    {"name": "七星布车冰箱贴", "cost": 80, "img": "🧊"},
    {"name": "定制钥匙扣", "cost": 150, "img": "🔑"},
    {"name": "风味明信片", "cost": 220, "img": "📜"},
    {"name": "迷你试饮装", "cost": 380, "img": "🍶"},
    {"name": "奶油米酒正装", "cost": 900, "img": "🍼"},
    {"name": "限定礼盒装", "cost": 1500, "img": "🎁"},
    {"name": "线下调酒体验券", "cost": 2000, "img": "🍸"},
    {"name": "品牌联名周边大礼包", "cost": 3000, "img": "🎒"}
]

# ====================== 成就系统 ======================
achievements_list = [
    {"name": "第一次调酒", "type": "score", "value": 1, "desc": "完成第一杯特调", "img": "🍶"},
    {"name": "积分达人", "type": "score", "value": 500, "desc": "积分达到500", "img": "🔥"},
    {"name": "调酒大师", "type": "score", "value": 1000, "desc": "积分达到1000", "img": "🏆"},
    {"name": "收藏控", "type": "inventory", "value": 3, "desc": "兑换3件奖品", "img": "🎁"},
    {"name": "微醺爱好者", "type": "score", "value": 1500, "desc": "积分达到1500", "img": "🍷"},
    {"name": "接力小队", "type": "team", "value": 1, "desc": "完成一轮接力调酒", "img": "👯"},
    {"name": "创意鬼才", "type": "unique", "value": 10, "desc": "使用10种不同配料调酒", "img": "🎨"},
    {"name": "颜值担当", "type": "decor", "value": 8, "desc": "使用8种不同装饰", "img": "🌸"},
    {"name": "全勤调酒师", "type": "rounds", "value": 20, "desc": "完成20轮调酒", "img": "⏰"},
    {"name": "亿万富翁", "type": "score", "value": 10000, "desc": "积分达到10000", "img": "💰"},
    {"name": "团队之星", "type": "top", "value": 1, "desc": "成为单轮得分最高玩家", "img": "🌟"},
    {"name": "风味探险家", "type": "base", "value": 9, "desc": "尝试所有基酒", "img": "🌍"}
]

unique_ings = set()
unique_decs = set()
unique_bases = set()
for h in team["round_history"]:
    unique_ings.add(h["ing"])
    unique_decs.add(h["dec"])
    unique_bases.add(h["base"])

for a in achievements_list:
    if a["name"] not in achievements:
        unlock = False
        if a["type"] == "score" and team["total_score"] >= a["value"]:
            unlock = True
        elif a["type"] == "inventory" and len(inventory) >= a["value"]:
            unlock = True
        elif a["type"] == "team" and len(team["round_history"]) >= len(team["players"]) * a["value"]:
            unlock = True
        elif a["type"] == "unique" and len(unique_ings) >= a["value"]:
            unlock = True
        elif a["type"] == "decor" and len(unique_decs) >= a["value"]:
            unlock = True
        elif a["type"] == "rounds" and len(team["round_history"]) >= a["value"]:
            unlock = True
        elif a["type"] == "base" and len(unique_bases) >= a["value"]:
            unlock = True
        elif a["type"] == "top" and len(team["round_history"]) > 0:
            max_score = max([h["score"] for h in team["round_history"]])
            for h in team["round_history"]:
                if h["score"] == max_score:
                    unlock = True
                    break
        if unlock:
            achievements.append(a["name"])

save_data(score, achievements, inventory)

# ====================== 界面样式 ======================
st.markdown("""
<style>
.main { background:#fffaf0; }
.title { font-size:42px; font-weight:bold; color:#ff7a1c; text-align:center; margin:10px 0; }
.subtitle { font-size:20px; color:#6d4c41; text-align:center; margin-bottom:20px; }
.glass-container {
    position: relative;
    width: 140px;
    height: 220px;
    margin: 0 auto;
}
.glass {
    width: 120px;
    height: 200px;
    border: 5px solid #5c4b3d;
    border-bottom-left-radius: 20px;
    border-bottom-right-radius: 20px;
    border-top-left-radius: 5px;
    border-top-right-radius: 5px;
    background: linear-gradient(to bottom, rgba(255,255,255,0.3), rgba(255,255,255,0.1));
    position: absolute;
    bottom: 0;
    left: 10px;
    overflow: hidden;
}
.wine {
    position: absolute;
    bottom: 0;
    width: 100%;
    border-radius: 0 0 15px 15px;
    transition: height 0.8s ease;
}
.liquid {
    position: absolute;
    bottom: 0;
    width: 100%;
    border-radius: 0 0 15px 15px;
    animation: wave 3s infinite ease-in-out;
}
@keyframes wave {
    0% { transform: translateY(0px); }
    50% { transform: translateY(-5px); }
    100% { transform: translateY(0px); }
}
.turn-box {
    background: #fff5e6;
    padding: 10px 16px;
    border-radius: 10px;
    margin: 10px 0;
    font-size: 16px;
    font-weight: bold;
    color: #d85a00;
}
.cheers { 
    font-size: 70px; 
    text-align: center; 
    animation: pulse 2s infinite; 
    color: #ff7a1c;
    margin: 30px 0;
    text-shadow: 2px 2px 8px rgba(255,122,28,0.5);
}
@keyframes pulse { 
    0% { transform: scale(1); } 
    50% { transform: scale(1.3); } 
    100% { transform: scale(1); } 
}
.pour-animation {
    position: absolute;
    top: -80px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 40px;
    animation: pour 1.5s ease-in-out;
}
@keyframes pour {
    0% { top: -80px; opacity: 1; }
    100% { top: 120px; opacity: 0; }
}
.encourage-box {
    padding: 8px 12px;
    background: #fff8e1;
    border-radius: 10px;
    margin: 6px 0;
    font-size: 15px;
}
</style>
""", unsafe_allow_html=True)

# ====================== 可爱鼓励话术 ======================
encourage_msgs = [
    "太棒啦～继续加油✨", "超厉害的哦😆", "你超棒哒🥳",
    "继续冲呀🚀", "优秀优秀👏", "棒棒哒🎉",
    "太会调啦🍷", "小队因你更棒🌟"
]

# ====================== 侧边栏 ======================
with st.sidebar:
    st.title("🍶 七星布车 · 接力调酒")
    try:
        logo = Image.open("logo.png")
        st.image(logo, width=160)
    except:
        try:
            st.image("logo.jpg", width=160)
        except:
            st.markdown("# 🍶")

    st.markdown(f"### 💰 小队总积分：{team['total_score']}")

    st.subheader("👯 接力顺序")
    players = team["players"]
    player_avatars = team["player_avatars"]
    current_idx = team["current_idx"]
    for i, (p, avatar) in enumerate(zip(players, player_avatars)):
        if i == current_idx:
            st.markdown(f"➡ **{avatar} {p}（当前回合）**")
        else:
            st.markdown(f"&nbsp;&nbsp;{avatar} {p}")

    st.subheader("🏆 我的成就")
    if achievements:
        for a in achievements:
            st.success(f"✅ {a}")
    else:
        st.info("快去调酒解锁成就～")

# ====================== 主标题 ======================
st.markdown('<div class="title">🍶 七星调酒师</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">多人接力调制 · 小队积分 · 沉浸式互动版</div>', unsafe_allow_html=True)

tab1, tab2, tab3, tab4, tab5 = st.tabs(["👯 接力调酒", "🏆 成就系统", "🎁 奖品兑换", "📊 玩家排名", "📖 品牌详情"])

# ====================== 接力调酒 ======================
with tab1:
    st.header("👯 多人接力调酒环节")

    players = team["players"]
    player_avatars = team["player_avatars"]
    current_idx = team["current_idx"]
    current_player = players[current_idx]
    current_avatar = player_avatars[current_idx]

    st.markdown(f'<div class="turn-box">当前轮到：{current_avatar} {current_player}</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1,1])

    with col1:
        base = st.selectbox("选择基酒", base_wines, key="base")
        ing = st.selectbox("加入配料", ingredients, key="ing")
        dec = st.selectbox("装饰点缀", decorations, key="dec")

        st.subheader("🍷 酒杯预览（动态倒酒）")
        color = base_color_map[base]

        glass_placeholder = st.empty()
        with glass_placeholder.container():
            st.markdown(f"""
            <div class="glass-container">
                <div class="glass">
                    <div class="wine" style="height: 70%; background: {color}; opacity: 0.8;">
                        <div class="liquid" style="background: {color}; filter: brightness(1.1);"></div>
                    </div>
                    <div style="position:absolute; top:20px; left:15px; font-size:32px">{ing_img_map[ing]}</div>
                    <div style="position:absolute; bottom:15px; left:10px; font-size:30px">{dec_img_map[dec]}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

        if st.button("🍻 完成本轮调酒！", width='stretch', type="primary"):
            with glass_placeholder.container():
                st.markdown(f"""
                <div class="glass-container">
                    <div class="pour-animation">🍶</div>
                    <div class="glass">
                        <div class="wine" style="height: 0%; background: {color}; opacity: 0.8;">
                            <div class="liquid" style="background: {color}; filter: brightness(1.1);"></div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
                time.sleep(1.5)
                st.markdown(f"""
                <div class="glass-container">
                    <div class="glass">
                        <div class="wine" style="height: 70%; background: {color}; opacity: 0.8;">
                            <div class="liquid" style="background: {color}; filter: brightness(1.1);"></div>
                        </div>
                        <div style="position:absolute; top:20px; left:15px; font-size:32px">{ing_img_map[ing]}</div>
                        <div style="position:absolute; bottom:15px; left:10px; font-size:30px">{dec_img_map[dec]}</div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

            add_score = random.randint(30, 80)
            team["total_score"] += add_score
            team["player_scores"][current_idx] += add_score
            msg = random.choice(["完美", "超好喝", "风味独特", "创意满分", "微醺刚刚好", "颜值爆表", "层次丰富"])

            record = {
                "player": current_player,
                "avatar": current_avatar,
                "base": base,
                "ing": ing,
                "dec": dec,
                "score": add_score,
                "comment": msg
            }
            team["round_history"].append(record)
            save_team_data(team)

            st.success(f"""
            🎉 {current_avatar} {current_player} 调酒成功！
            配方：{base} + {ing} + {dec}
            评价：{msg}
            小队积分 +{add_score}
            """)

            next_idx = (current_idx + 1) % len(players)
            team["current_idx"] = next_idx
            save_team_data(team)

            if next_idx == 0:
                st.balloons()
                st.snow()
                st.markdown('<div class="cheers">🍻 干杯！为我们的小队！</div>', unsafe_allow_html=True)
                time.sleep(2)

            st.rerun()

    with col2:
        st.subheader("📜 本轮接力记录｜大家超棒哒💖")
        history = team["round_history"]
        if not history:
            st.info("还没有调酒记录，开始第一杯吧！🐾")
        else:
            for idx, h in enumerate(reversed(history[-8:])):
                cute_icon = random.choice(["🥳", "✨", "👏", "🎉", "🌟", "🍬", "🐰", "🌸"])
                encourage = random.choice(encourage_msgs)
                st.markdown(f"""
                <div class="encourage-box">
                {cute_icon} <b>{h['avatar']} {h['player']}</b> <br>
                得分：{h['score']} ｜ {h['comment']} <br>
                <small style="color:#ff7a1c;">{encourage}</small>
                </div>
                """, unsafe_allow_html=True)

# ====================== 成就系统 ======================
with tab2:
    st.header("🏆 成就图鉴")
    c1, c2 = st.columns(2)
    with c1:
        st.subheader("全部成就")
        for a in achievements_list:
            s = "✅" if a["name"] in achievements else "⬜"
            st.write(f"{s} {a['img']} {a['name']}：{a['desc']}")
    with c2:
        st.subheader("已解锁")
        if not achievements:
            st.info("快去调酒解锁吧～")
        else:
            for a in achievements:
                for item in achievements_list:
                    if item["name"] == a:
                        st.write(f"{item['img']} {item['name']}")

# ====================== 奖品兑换 ======================
with tab3:
    st.header("🎁 积分兑换实物奖品")
    c1, c2 = st.columns([2,1])
    with c1:
        for r in rewards:
            st.write(f"{r['img']} **{r['name']}** — {r['cost']} 分")
    with c2:
        pick = st.selectbox("选择奖品", [r["name"] for r in rewards])
        cost = next(r["cost"] for r in rewards if r["name"] == pick)
        if st.button("✅ 确认兑换", width='stretch'):
            if team["total_score"] >= cost:
                team["total_score"] -= cost
                inventory.append(pick)
                save_team_data(team)
                save_data(score, achievements, inventory)
                st.success(f"兑换成功：{pick}")
                st.rerun()
            else:
                st.error("小队积分不足，继续接力调酒吧～")

# ====================== 玩家排名 ======================
with tab4:
    st.header("📊 玩家得分排名")
    if len(team["round_history"]) == 0:
        st.info("还没有玩家完成调酒，暂无排名")
    else:
        df = pd.DataFrame({
            "玩家": team["players"],
            "头像": team["player_avatars"],
            "个人积分": team["player_scores"]
        })
        df = df.sort_values(by="个人积分", ascending=False).reset_index(drop=True)
        df["排名"] = df.index + 1
        df = df[["排名", "头像", "玩家", "个人积分"]]
        st.dataframe(df, use_container_width=True, hide_index=True)

# ====================== 品牌详情 ======================
with tab5:
    st.header("🍶 七星布车 · 品牌全维度解析")

    t1, t2, t3, t4, t5, t6, t7, t8 = st.tabs([
        "品牌起源", "品牌理念", "酿造工艺", "产品矩阵",
        "饮用场景", "消费人群", "市场定位", "社会责任"
    ])

    with t1:
        st.subheader("🌏 品牌起源与文化溯源")
        st.markdown("""
        **七星布车**诞生于**中国延边朝鲜族自治州延吉市**，是根植于朝鲜族百年米酒文化的新式饮品品牌。
        - **“布车”文化**：朝鲜族传统流动酒馆，一辆布棚车便是一座街头酒馆，承载着邻里欢聚、月下小酌的烟火气。
        - **“七星”寓意**：北斗七星指引方向，象征品牌坚守传统、拥抱创新的初心；也代表着欢聚、星光、微醺与温暖。
        - **诞生背景**：2020年，一群延边青年发现传统米酒口感偏酸、度数模糊，不符合当代年轻人审美，于是启动改良项目，历时2年打磨出“奶油米酒”系列。
        """)
        try:
            st.image("brewery.jpg", width='stretch', caption="延边传统布车酒馆复原图")
        except:
            st.info("🖼️ 可放入延边酒厂/布车文化图片")

    with t2:
        st.subheader("✨ 品牌理念与核心价值")
        st.markdown("""
        **品牌 Slogan**
        > 一口奶油米酒，一段轻松时光

        **核心定位**
        - 做**年轻人的第一口低度微醺**，打破“米酒=长辈酒”的刻板印象
        - 打造**高颜值、好入口、无负担**的新式米酒，成为奶茶、果酒之外的新选择
        - 传承朝鲜族工艺，同时符合当代审美与健康需求

        **价值观**
        - **自然本味**：拒绝香精、色素、防腐剂，坚持自然发酵
        - **轻松微醺**：0.9% vol 酒精度，微醺不醉人，适合日常饮用
        - **欢聚共享**：主打朋友、同学、同事聚会场景，传递温暖联结
        - **文化传承**：让朝鲜族米酒文化走进年轻一代的生活
        """)

    with t3:
        st.subheader("🏭 完整酿造工艺与品质管控")
        st.markdown("""
        1. **原料甄选**
           - 糯米：延边本地优质圆粒糯米，支链淀粉含量高，发酵后口感更绵密
           - 水源：长白山天然矿泉水，富含矿物质，赋予酒体清甜回甘
           - 酒曲：传承朝鲜族传统酒曲，复合菌群发酵，风味层次更丰富

        2. **低温浸米**
           - 12℃低温浸泡8-10小时，让米粒充分吸水，保证发酵均匀
           - 严格控制吸水率,避免米粒过软或过硬,影响酒体口感

        3. **蒸米与冷却**
           - 木甑蒸米,保留米香与营养成分
           - 自然冷却至30℃,避免高温杀死酒曲菌群

        4. **30天低温缓慢发酵**
           - 20-22℃恒温发酵,避免快速发酵带来的杂味
           - 前7天有氧发酵,后23天厌氧发酵,酒体更柔和
           - 全程无人工干预,保留天然发酵风味

        5. **奶油化调配技术**
           - 创新加入天然乳脂微囊技术,打造丝滑奶油口感
           - 降低酸度至pH 4.2-4.5,更适合女生与新手饮用
           - 不添加奶精,仅用天然乳脂,健康无负担

        6. **冷链锁鲜与无菌灌装**
           - 全程0-4℃冷链运输,避免酒体变质
           - 无菌车间灌装,采用铝箔封口,延长保质期至6个月
           - 每批次均通过农残、重金属、微生物检测
        """)
        try:
            st.image("process.jpg", width='stretch', caption="七星布车酿造车间实拍")
        except:
            st.info("🖼️ 可放入酿造工艺流程图/车间图片")

    with t4:
        st.subheader("🍼 产品矩阵与风味特色")
        st.markdown("""
        **核心产品线**
        - **经典奶油米酒**：原味基底，米香浓郁，奶油丝滑，适合初次尝试
        - **青提奶油米酒**：加入青提原汁，果香清新，酸甜平衡
        - **水蜜桃米酒**：水蜜桃果肉发酵，香气甜美，口感柔和
        - **玉米米酒**：延边黄玉米酿造，谷物香气浓郁，口感醇厚
        - **茉莉米酒**：茉莉鲜花窨制，花香清雅，余味悠长
        - **椰椰米酒**：椰乳与米酒融合，热带风味，口感顺滑
        - **荔枝米酒**：荔枝原汁调配，果香浓郁，甜而不腻
        - **桂花米酒**：桂花蜜调味，香气馥郁，适合秋冬饮用
        - **草莓米酒**：草莓果肉发酵，色泽粉嫩，少女感十足

        **口感特点**
        - 酒精度：0.9% vol，接近饮料级，微醺不醉人
        - 热量：35kcal/100ml，0脂肪，轻负担
        - 口感：丝滑如奶，入口柔顺，微甜不腻
        - 香气：天然米香+果香，无刺鼻酒精味
        """)
        try:
            st.image("products.jpg", width='stretch', caption="七星布车全系列产品展示")
        except:
            st.info("🖼️ 可放入产品全家福图片")

    with t5:
        st.subheader("🥂 全场景饮用解决方案")
        st.markdown("""
        - **餐饮场景**：烤肉、火锅、韩餐解腻搭档，清爽去油，中和辣味
        - **聚会场景**：宿舍小酌、生日派对、社团聚餐，颜值高易分享
        - **独处场景**：追剧、阅读、睡前小饮，放松解压
        - **送礼场景**：高颜值礼盒装，适合同学、朋友、长辈互赠
        - **打卡场景**：瓶身设计简约，颜色柔和，适合拍照发朋友圈
        - **替代场景**：替代高糖奶茶、碳酸饮料，健康微醺新选择
        - **节庆场景**：中秋、春节、情人节，传递温暖祝福
        """)
        try:
            st.image("scene.jpg", width='stretch', caption="朋友聚会饮用场景")
        except:
            st.info("🖼️ 可放入饮用场景图片")

    with t6:
        st.subheader("👧 核心消费人群画像")
        st.markdown("""
        **核心人群**
        - 年龄：18-28岁年轻女性（占比65%）
        - 职业：大学生、职场新人、自由职业者
        - 地域：一二线城市及新一线城市，高校集中区域
        - 消费能力：月均可支配收入2000-8000元

        **人群特征**
        - 追求健康：关注0糖、0脂、低卡，拒绝高糖饮料
        - 喜欢微醺：不接受高度酒，偏好低度、好入口的饮品
        - 重视颜值：瓶身设计、包装颜值影响购买决策
        - 社交属性：喜欢打卡分享，注重饮品的社交传播价值
        - 文化认同：喜欢新中式、国风饮品，认同传统文化创新
        """)

    with t7:
        st.subheader("📈 市场定位与竞争优势")
        st.markdown("""
        **市场定位**
        - 品类：新式低度米酒，介于果酒、预调酒、奶茶之间
        - 价格带：单瓶15-25元，礼盒装68-128元
        - 渠道：线上电商+线下便利店+餐饮渠道+高校渠道
        - 差异化：朝鲜族文化+奶油口感+低度数，区别于传统米酒与果酒

        **竞争优势**
        - 文化壁垒：朝鲜族非遗工艺背书，文化辨识度高
        - 口感优势：奶油化技术，口感丝滑，区别于传统米酒的酸涩
        - 健康优势：0脂、低卡、低度数，符合健康消费趋势
        - 场景优势：全场景覆盖，适合餐饮、聚会、独处等多种场景
        - 颜值优势：瓶身设计简约，颜色柔和，适合打卡分享
        """)

    with t8:
        st.subheader("🌱 社会责任与可持续发展")
        st.markdown("""
        - **助农计划**：与延边农户签订直采协议，优先采购本地糯米，助力乡村振兴
        - **环保包装**：采用可回收玻璃瓶+纸质包装，减少塑料使用
        - **公益活动**：每卖出一瓶酒，捐赠0.1元用于延边乡村教育
        - **文化传播**：举办“米酒文化节”，向年轻人普及朝鲜族米酒文化
        - **品质承诺**：坚持无添加、自然发酵，为消费者提供健康饮品
        """)

    st.warning("⚠️ 温馨提示：未成年人禁止饮酒；酒后请勿驾车；适量饮用，享受微醺")

st.markdown("---")
st.caption("© 2026 市调大赛 · 七星布车项目 · 沉浸式互动增强版")
