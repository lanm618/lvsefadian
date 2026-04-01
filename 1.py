import streamlit as st
import pandas as pd
import numpy as np
import requests
import json
from datetime import datetime, timedelta

# ==================== 页面配置 ====================
st.set_page_config(
    page_title="电先知 · 智能电价看板",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==================== 清新新能源主题CSS ====================
st.markdown("""
<style>
    /* 全局明亮清新风格 - 新能源主题 */
    .stApp {
        background: linear-gradient(135deg, #e8f5e9 0%, #c8e6df 50%, #b2dfdb 100%);
        background-attachment: fixed;
    }

    /* 动态太阳光晕效果 */
    .stApp::before {
        content: "";
        position: fixed;
        top: -50%;
        left: -50%;
        width: 200%;
        height: 200%;
        background: radial-gradient(circle, rgba(255, 235, 150, 0.15) 0%, rgba(200, 230, 201, 0) 70%);
        pointer-events: none;
        z-index: 0;
        animation: sunGlow 8s ease-in-out infinite;
    }
    @keyframes sunGlow {
        0%, 100% { opacity: 0.5; transform: scale(1); }
        50% { opacity: 1; transform: scale(1.05); }
    }

    /* 主标题：清新渐变 */
    .main-title {
        text-align: center;
        font-size: 3.2rem;
        font-weight: 800;
        background: linear-gradient(135deg, #2e7d32, #43a047, #66bb6a, #81c784);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-shadow: 0 2px 10px rgba(46, 125, 50, 0.2);
        letter-spacing: 2px;
        animation: gentlePulse 3s ease-in-out infinite;
        margin-bottom: 0.5rem;
    }
    @keyframes gentlePulse {
        0%, 100% { text-shadow: 0 2px 10px rgba(46, 125, 50, 0.2); }
        50% { text-shadow: 0 4px 20px rgba(67, 160, 71, 0.4); }
    }

    /* 副标题 */
    .subtitle {
        text-align: center;
        color: #2e7d32;
        margin-bottom: 2rem;
        font-size: 1rem;
        letter-spacing: 2px;
        background: linear-gradient(90deg, transparent, #a5d6a7, transparent);
        display: inline-block;
        width: auto;
        padding: 0 2rem;
    }

    /* 卡片：清新玻璃效果 */
    .glass-card {
        background: rgba(255, 255, 255, 0.85);
        backdrop-filter: blur(10px);
        border-radius: 24px;
        border: 1px solid rgba(46, 125, 50, 0.2);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.08), 0 0 0 1px rgba(255, 255, 255, 0.5);
        padding: 1.2rem;
        transition: all 0.3s ease;
    }
    .glass-card:hover {
        border-color: #43a047;
        box-shadow: 0 8px 25px rgba(46, 125, 50, 0.15);
        transform: translateY(-3px);
        background: rgba(255, 255, 255, 0.95);
    }

    /* 统计数值卡片 */
    .metric-glow {
        background: linear-gradient(135deg, #ffffff, #f1f8e9);
        border-radius: 20px;
        padding: 1rem;
        text-align: center;
        border: 1px solid rgba(67, 160, 71, 0.3);
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
        transition: all 0.3s ease;
    }
    .metric-glow:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(67, 160, 71, 0.2);
        border-color: #2e7d32;
    }

    /* 预警卡片：清新警告 */
    .tech-warning {
        background: linear-gradient(135deg, rgba(255, 235, 150, 0.9), rgba(255, 193, 7, 0.15));
        backdrop-filter: blur(8px);
        border-radius: 20px;
        padding: 1rem;
        border-left: 4px solid #ff9800;
        transition: all 0.3s;
    }
    .tech-warning:hover {
        transform: translateX(5px);
        background: linear-gradient(135deg, rgba(255, 235, 150, 0.95), rgba(255, 193, 7, 0.2));
    }

    /* 侧边栏：清新绿色 */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, rgba(255, 255, 255, 0.98), rgba(248, 253, 245, 0.98));
        border-right: 1px solid rgba(67, 160, 71, 0.2);
        backdrop-filter: blur(10px);
    }

    /* 聊天消息 */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.9) !important;
        border-radius: 20px !important;
        border: 1px solid rgba(67, 160, 71, 0.2) !important;
        box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
    }
    .stChatMessage:hover {
        border-color: #43a047 !important;
        background: rgba(255, 255, 255, 0.98) !important;
    }

    /* 用户消息特殊样式 */
    [data-testid="stChatMessage"]:has([data-testid="stMarkdown"]:contains("user")) {
        border-left: 3px solid #2e7d32 !important;
    }

    /* 按钮科技感 - 清新绿色 */
    .stButton > button {
        background: linear-gradient(90deg, #43a047, #66bb6a);
        border: none;
        color: white;
        border-radius: 30px;
        font-weight: 600;
        transition: all 0.3s;
        box-shadow: 0 2px 8px rgba(67, 160, 71, 0.3);
    }
    .stButton > button:hover {
        background: linear-gradient(90deg, #2e7d32, #43a047);
        transform: translateY(-2px);
        box-shadow: 0 4px 15px rgba(46, 125, 50, 0.4);
    }

    /* 指标卡片数值 */
    [data-testid="stMetricValue"] {
        font-size: 2rem !important;
        font-weight: 700;
        color: #2e7d32 !important;
        background: none;
        -webkit-text-fill-color: #2e7d32;
    }

    [data-testid="stMetricLabel"] {
        font-size: 0.9rem !important;
        color: #558b2f !important;
        letter-spacing: 1px;
    }

    /* 分割线光效 */
    hr {
        margin: 1.5rem 0;
        border: none;
        height: 2px;
        background: linear-gradient(90deg, transparent, #66bb6a, #2e7d32, transparent);
    }

    /* 页脚 */
    .footer {
        text-align: center;
        padding: 2rem;
        color: #558b2f;
        font-size: 0.75rem;
        border-top: 1px solid rgba(67, 160, 71, 0.2);
        background: linear-gradient(180deg, transparent, rgba(102, 187, 106, 0.05));
    }

    /* 滚动条 - 清新绿色 */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
        background: #e8f5e9;
    }
    ::-webkit-scrollbar-track {
        background: #e8f5e9;
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb {
        background: linear-gradient(135deg, #66bb6a, #43a047);
        border-radius: 10px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: linear-gradient(135deg, #2e7d32, #1b5e20);
    }

    /* Radio 按钮美化 - 清新风格 */
    .stRadio > div {
        gap: 0.5rem;
    }
    .stRadio label {
        background: rgba(255, 255, 255, 0.8);
        padding: 0.5rem 1rem;
        border-radius: 40px;
        border: 1px solid rgba(67, 160, 71, 0.3);
        transition: all 0.2s;
        color: #2e7d32;
    }
    .stRadio label:hover {
        border-color: #43a047;
        background: rgba(102, 187, 106, 0.1);
        color: #1b5e20;
    }
    .stRadio [data-baseweb="radio"]:checked + div {
        border-color: #2e7d32 !important;
        background: rgba(67, 160, 71, 0.15);
    }

    /* Alert/Info 美化 - 清新风格 */
    .stAlert {
        background: rgba(255, 255, 255, 0.9) !important;
        border: 1px solid rgba(67, 160, 71, 0.3) !important;
        border-radius: 16px !important;
        color: #2e7d32 !important;
    }

    /* Success 消息 */
    .stSuccess {
        background: rgba(102, 187, 106, 0.15) !important;
        border-color: #43a047 !important;
        color: #1b5e20 !important;
    }

    /* Warning 消息 */
    .stWarning {
        background: rgba(255, 235, 150, 0.3) !important;
        border-color: #ffc107 !important;
        color: #f57c00 !important;
    }

    /* Error 消息 */
    .stError {
        background: rgba(244, 67, 54, 0.1) !important;
        border-color: #f44336 !important;
        color: #c62828 !important;
    }

    /* Info 消息 */
    .stInfo {
        background: rgba(33, 150, 243, 0.1) !important;
        border-color: #2196f3 !important;
        color: #1565c0 !important;
    }

    /* 数据框美化 */
    [data-testid="stDataFrame"] {
        background: rgba(255, 255, 255, 0.9);
        border-radius: 16px;
        border: 1px solid rgba(67, 160, 71, 0.2);
    }

    /* 图表容器美化 */
    [data-testid="stPlotlyChart"] {
        background: rgba(255, 255, 255, 0.7);
        border-radius: 20px;
        padding: 0.5rem;
        border: 1px solid rgba(67, 160, 71, 0.2);
    }

    /* 进度条美化 */
    .stProgress > div > div {
        background: linear-gradient(90deg, #66bb6a, #2e7d32) !important;
    }

    /* 选项卡美化 */
    .stTabs [data-baseweb="tab-list"] {
        gap: 0.5rem;
        background: rgba(255, 255, 255, 0.7);
        border-radius: 40px;
        padding: 0.2rem;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 40px;
        padding: 0.5rem 1.5rem;
        transition: all 0.2s;
        color: #558b2f;
    }
    .stTabs [data-baseweb="tab"]:hover {
        background: rgba(102, 187, 106, 0.15);
        color: #2e7d32;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #43a047, #66bb6a);
        border-bottom: none !important;
        color: white !important;
    }

    /* 扩展器美化 */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.8);
        border-radius: 16px;
        border: 1px solid rgba(67, 160, 71, 0.2);
        color: #2e7d32;
    }
    .streamlit-expanderHeader:hover {
        border-color: #43a047;
        background: rgba(102, 187, 106, 0.1);
    }

    /* 图表线条颜色覆盖 */
    .stLineChart {
        background: rgba(255, 255, 255, 0.7);
        border-radius: 20px;
    }
</style>
""", unsafe_allow_html=True)

# ==================== 标题 ====================
st.markdown('<div class="main-title">☀️ 电先知 · 智能电价预测系统</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">AI 驱动 · 实时洞察 · 未来能源决策引擎</div>', unsafe_allow_html=True)


# ==================== 模拟数据生成 ====================
@st.cache_data(ttl=300, show_spinner=False)
def generate_price_data():
    """生成24小时电价数据"""
    hours = list(range(24))
    base_price = 0.4
    trend = np.sin(np.linspace(0, 4 * np.pi, 24)) * 0.15
    noise = np.random.normal(0, 0.05, 24)

    peak_effect = np.zeros(24)
    peak_effect[8:12] = 0.2
    peak_effect[18:22] = 0.25

    prices = base_price + trend + noise + peak_effect
    negative_indices = np.random.choice(24, 3, replace=False)
    prices[negative_indices] = -np.random.uniform(0.1, 0.3, 3)

    return pd.DataFrame({
        '小时': [f"{h:02d}:00" for h in hours],
        '电价 (元/kWh)': np.round(prices, 3),
        '预测电价 (元/kWh)': np.round(prices + np.random.normal(0, 0.02, 24), 3)
    })


# ==================== 智能体函数 ====================
def get_station_master_response(question, price_df, current_price):
    negative_prices = price_df[price_df['电价 (元/kWh)'] < 0]
    peak_hours = price_df.nlargest(3, '电价 (元/kWh)')['小时'].tolist()
    valley_hours = price_df.nsmallest(3, '电价 (元/kWh)')['小时'].tolist()
    mock_responses = {
        "发电": f"☀️【新能源运营建议】☀️\n\n⚡ 当前电价：¥{current_price:.3f}/kWh\n\n🌞 高峰出力时段：{', '.join(peak_hours)}（光伏+风电满发）\n🍃 低谷维护时段：{', '.join(valley_hours)}（设备检修）\n⚠️ 负电价次数：{len(negative_prices)}次，储能系统充电\n\n💰 今日预估收益：¥{(price_df['电价 (元/kWh)'] * 100).sum():.0f}（100kW）",
        "充电": f"🔋【储能调度方案】🔋\n\n⚡ 最佳充电时段：{', '.join(valley_hours)}\n📉 最低电价：¥{price_df['电价 (元/kWh)'].min():.3f}/kWh\n🔄 负电价充电机会：{len(negative_prices)}次（新能源消纳）\n📊 峰谷价差收益：¥{price_df['电价 (元/kWh)'].max() - price_df['电价 (元/kWh)'].min():.3f}",
        "收益": f"💰【收益分析报告】💰\n\n📈 预估日收益：¥{(price_df['电价 (元/kWh)'] * 100).sum():.0f}\n🌞 高峰收益窗口：{', '.join(peak_hours)}\n💡 优化建议：负电价时段储能充电，高峰时段放电，提升绿电收益"
    }
    for k in mock_responses:
        if k in question:
            return mock_responses[k]
    return f"🌱【新能源站长】🌱\n\n建议关注{', '.join(peak_hours)}高峰收益，利用{', '.join(valley_hours)}进行设备维护，当前电价¥{current_price:.3f}。绿色能源，智慧调度。"


def get_investor_response(question, price_df, current_price):
    avg_price = price_df['电价 (元/kWh)'].mean()
    vol = price_df['电价 (元/kWh)'].std()
    neg_cnt = len(price_df[price_df['电价 (元/kWh)'] < 0])
    spread = price_df['电价 (元/kWh)'].max() - price_df['电价 (元/kWh)'].min()
    return f"📊【绿色投资视角】📊\n\n💰 均价：¥{avg_price:.3f}\n📈 波动率：{vol:.3f}\n⚠️ 负电价：{neg_cnt}次（新能源大发）\n📐 峰谷价差：¥{spread:.3f}\n\n💎 储能IRR估算：12-18%（绿电配套）\n🌱 投资建议：重点关注储能、虚拟电厂、绿电交易"


def get_regulator_response(question, price_df, current_price):
    neg = len(price_df[price_df['电价 (元/kWh)'] < 0])
    peak = price_df.nlargest(3, '电价 (元/kWh)')['小时'].tolist()
    return f"🏛️【新能源监管报告】🏛️\n\n⚠️ 负电价次数：{neg}次（新能源消纳良好）\n🌞 高峰时段：{', '.join(peak)}\n✅ 市场状态：健康运行\n\n📋 监管建议：鼓励储能配套，促进绿电消纳，优化电网调度"


def get_welcome_message(role):
    msgs = {
        "电站站长": "🌱【新能源站长AI】🌱\n\n为您调度风光储一体化，试试问我：\n• 「发电建议」获取绿色发电策略\n• 「充电方案」获取储能调度\n• 「收益分析」查看绿电收益预估",
        "行业投资者": "💰【绿色投资AI】💰\n\n分析新能源电价趋势与回报，试试问我：\n• 「投资建议」获取投资评级\n• 「收益分析」查看绿电回报预估",
        "电网监管机构": "🏛️【新能源监管AI】🏛️\n\n监测绿电市场秩序与安全，试试问我：\n• 「市场监管」查看市场状态\n• 「运行报告」获取监管建议"
    }
    return msgs.get(role, "🌱 电先知AI · 绿电智慧引擎 🌱")


def call_llm_api(question, role, price_df, current_price):
    if role == "电站站长":
        return get_station_master_response(question, price_df, current_price)
    elif role == "行业投资者":
        return get_investor_response(question, price_df, current_price)
    elif role == "电网监管机构":
        return get_regulator_response(question, price_df, current_price)
    return "请选择角色后提问"


# ==================== 数据加载 ====================
price_df = generate_price_data()
current_price = price_df['电价 (元/kWh)'].iloc[datetime.now().hour]

# ==================== 侧边栏 ====================
with st.sidebar:
    st.markdown("### 🌱 绿色角色接入")
    role = st.radio(
        "选择身份",
        options=["电站站长", "行业投资者", "电网监管机构"],
        index=0,
        format_func=lambda x: {"电站站长": "🌱 新能源站长 · 智慧运营",
                               "行业投资者": "💰 绿色投资者 · 资本洞察",
                               "电网监管机构": "🏛️ 监管机构 · 市场合规"}[x]
    )
    st.markdown("---")
    st.markdown("### 🛰️ 绿电遥测")
    col1, col2 = st.columns(2)
    with col1:
        st.success("✅ 数据链路")
    with col2:
        st.success(f"✅ {role[:2]}·在线")
    st.metric("⏱️ 实时时钟", datetime.now().strftime("%H:%M:%S"))
    st.markdown("### 🌞 绿电占比")
    st.progress(0.68, text="今日绿电渗透率 68%")
    if st.button("🔄 刷新绿电数据", use_container_width=True):
        st.cache_data.clear()
        st.rerun()

    st.markdown("---")
    st.caption("🌱 电先知 v2.0 | 绿色能源 · 智慧电网")

# ==================== 主区域 ====================
st.markdown("### 📡 实时电价全息图谱")
col1, col2 = st.columns([3, 1.2])
with col1:
    with st.container():
        chart_data = price_df.set_index('小时')[['电价 (元/kWh)', '预测电价 (元/kWh)']]
        st.line_chart(chart_data, height=450, use_container_width=True)
with col2:
    st.markdown("### 🔮 核心指标")
    avg_price = price_df['电价 (元/kWh)'].mean()
    max_price = price_df['电价 (元/kWh)'].max()
    min_price = price_df['电价 (元/kWh)'].min()
    price_range = max_price - min_price
    st.metric("⚡ 实时电价", f"¥{current_price:.3f}")
    st.metric("📊 平均电价", f"¥{avg_price:.3f}")
    st.metric("🔺 峰值电价", f"¥{max_price:.3f}")
    st.metric("🔻 谷值电价", f"¥{min_price:.3f}")
    st.metric("📐 峰谷振幅", f"¥{price_range:.3f}")

# ==================== 智能预警 ====================
st.markdown("### ⚠️ 异常波动·绿电预警")
negative_prices = price_df[price_df['电价 (元/kWh)'] < 0]
if len(negative_prices) > 0:
    cols = st.columns(min(3, len(negative_prices)))
    for i, (idx, row) in enumerate(negative_prices.iterrows()):
        if i < 3:
            with cols[i]:
                st.markdown(f"""
                <div class="tech-warning">
                    <div style="font-size:1.2rem;">🌊 负电价事件</div>
                    <div style="font-size:1.8rem; font-weight:bold;">{row['小时']}</div>
                    <div style="font-size:2rem; color:#ff9800;">¥{row['电价 (元/kWh)']:.3f}</div>
                    <div>💚 绿电消纳 · 储能充电</div>
                </div>
                """, unsafe_allow_html=True)
else:
    st.success("✅ 无负电价，绿电消纳平稳")
# 三色状态条
st.markdown("---")
a, b, c = st.columns(3)
with a:
    if current_price < 0:
        st.error("🔴 负电价警报")
    elif current_price < 0.2:
        st.warning("🟡 绿电低价窗口期")
    else:
        st.success("🟢 正常价格区间")
with b:
    neg_cnt = len(negative_prices)
    if neg_cnt > 5:
        st.error(f"🔴 今日负电价 {neg_cnt} 次")
    elif neg_cnt > 2:
        st.warning(f"🟡 负电价 {neg_cnt} 次")
    else:
        st.success(f"🟢 负电价 {neg_cnt} 次")
with c:
    best = price_df.loc[price_df['电价 (元/kWh)'].idxmin(), '小时']
    st.info(f"💡 最优用电窗：{best}")

# ==================== 对话模块 ====================
st.markdown("### 💬 电先知·绿电智能体")
st.caption(f"当前接入：**{role}** · 绿色能源决策模型")

if "current_role" not in st.session_state:
    st.session_state.current_role = role
    st.session_state.messages = [{"role": "assistant", "content": get_welcome_message(role)}]
if st.session_state.current_role != role:
    st.session_state.current_role = role
    st.session_state.messages = [{"role": "assistant", "content": get_welcome_message(role)}]
    st.rerun()

for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

if prompt := st.chat_input("输入指令，AI将进行专业推演..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)
    with st.chat_message("assistant"):
        with st.spinner(f"{role}·绿电引擎推理中"):
            import time

            time.sleep(0.4)
            resp = call_llm_api(prompt, role, price_df, current_price)
            st.markdown(resp)
    st.session_state.messages.append({"role": "assistant", "content": resp})

# ==================== 页脚 ====================
st.markdown("---")
st.markdown("""
<div class="footer">
    🌱 电先知 · 绿色能源决策系统 | 实时数据流 5min/Tick | AI 多智能体协同<br>
    ☀️ 新能源主题 | 智慧电网 · 零碳未来<br>
    © 2025 电先知 | 绿电驱动 · 智享能源
</div>
""", unsafe_allow_html=True)