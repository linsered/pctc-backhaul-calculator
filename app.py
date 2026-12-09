# -*- coding: utf-8 -*-
"""
去程—回程联合收益测算器  Round-Voyage Revenue Calculator
达飞杯首届高校创新大赛 · 赛道三 · 新商业模式案例研究
本测算器为商业案例的交互佐证：所有参数可调，核心公式在页面底部公开。
"""
import numpy as np
import pandas as pd
import altair as alt
import streamlit as st

st.set_page_config(page_title="去程—回程联合收益测算器", page_icon="🚢", layout="wide")

GREEN, RED, BLUE, GREY = "#15803d", "#b91c1c", "#1d4ed8", "#64748b"

st.markdown("""
<style>
  .block-container{padding-top:2.2rem;max-width:1240px}
  h1,h2,h3,.stMarkdown,p,label,span,div{font-family:"Microsoft YaHei","PingFang SC","Helvetica Neue",sans-serif}
  .kpi{border:1px solid #e2e8f0;border-radius:14px;padding:14px 18px;background:#fff}
  .kpi .lab{font-size:.82rem;color:#64748b;margin-bottom:4px}
  .kpi .val{font-size:2.05rem;font-weight:700;line-height:1.15;color:#0f172a}
  .kpi .sub{font-size:.78rem;color:#94a3b8;margin-top:4px}
  .kpi .val.good{color:#15803d}
  .delta{font-size:.95rem;font-weight:600;margin-top:6px}
  footer{color:#94a3b8;font-size:.78rem;line-height:1.7}
</style>
""", unsafe_allow_html=True)

st.title("去程—回程联合收益测算器")
st.caption("汽车物流双向运力合约 · 回程配载如何撑起去程的确定性价格")

# ---------------- 输入面板 ----------------
with st.sidebar:
    st.header("输入参数")
    q_forward = st.slider("去程车企货量（辆/航次）", 2000, 7000, 5000, 100)
    q_back_input = st.slider("回程可组织货源量（辆/航次）", 0, 3000, 500, 50)
    cap = st.number_input("船舶容量（CEU）", 3000, 12000, 7000, 500)
    day_rate = st.number_input("PCTC 日租金（美元/天）", 10000, 200000, 86700, 100,
                               help="克拉克森 2026 Q3 均值：6500 CEU 一年期期租 86,700 美元/天")
    spot = st.number_input("即期运价（美元/辆）", 200, 5000, 1500, 50)
    days = st.number_input("航次天数", 10, 90, 35, 1)
    beta = st.slider("回程运价 / 去程运价", 0.2, 1.0, 0.6, 0.05,
                     help="基准假设 60%，仅用于敏感性分析")
    st.divider()
    st.caption("成本口径：仅船舶租金（日租金 × 航次天数），不含燃油、港口使费、装卸与佣金。")

# ---------------- 计算 ----------------
cost = day_rate * days
q_back = min(q_back_input, cap)                     # 回程量不超过船舶容量
p_back = spot * beta                                # 回程运价（美元/辆）
rho = q_back / cap                                  # 回程配载率
rev_back = q_back * p_back
be_none = cost / q_forward                          # 无回程：去程保本价
be_with = (cost - rev_back) / q_forward             # 有回程：去程保本价
diff = be_none - be_with
diff_pct = diff / be_none * 100
give = diff                                         # 保持航次毛利不变时可让价金额
price_after = spot - give                           # 让价后的去程价
gp_spot = q_forward * spot + rev_back - cost        # 按即期价定价的航次毛利
remain_ratio = max(cap - q_forward, 0) / cap

# ---------------- 输出：核心 KPI ----------------
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(f'<div class="kpi"><div class="lab">保本价 · 无回程配载</div>'
                f'<div class="val">{be_none:,.1f}</div><div class="sub">美元/辆</div></div>',
                unsafe_allow_html=True)
with c2:
    st.markdown(f'<div class="kpi"><div class="lab">保本价 · 有回程配载</div>'
                f'<div class="val">{be_with:,.1f}</div><div class="sub">美元/辆</div>'
                f'<div class="delta" style="color:{GREEN}">↓ {diff:,.1f} 美元/辆（−{diff_pct:.1f}%）</div></div>',
                unsafe_allow_html=True)
with c3:
    st.markdown(f'<div class="kpi"><div class="lab">可让价空间（毛利不变）</div>'
                f'<div class="val good">{give:,.1f}</div><div class="sub">美元/辆 · 让价后 {price_after:,.0f} 美元/辆</div></div>',
                unsafe_allow_html=True)
with c4:
    st.markdown(f'<div class="kpi"><div class="lab">当前回程配载率</div>'
                f'<div class="val">{rho*100:.1f}%</div><div class="sub">回程 {q_back:,.0f} CEU · 收入 ${rev_back:,.0f}</div></div>',
                unsafe_allow_html=True)

if q_back_input > cap - q_forward:
    st.warning(f"回程货源量已超过剩余舱容（{max(cap - q_forward, 0):,.0f} CEU），需去程让舱才能装下；"
               f"图中虚线标出了剩余舱容上限 {remain_ratio*100:.1f}%。")
if be_with < 0:
    st.info("回程收入已覆盖全部租金成本，去程保本价为负——意味着去程运价可低至零仍不亏损（理论边界，仅作机制演示）。")

st.divider()

# ---------------- 图表 ----------------
left, right = st.columns([1, 1.25])

with left:
    st.subheader("保本价 vs 即期市场价")
    df_bar = pd.DataFrame({"项目": ["保本价（无回程）", "保本价（有回程）", "即期市场价"],
                           "美元/辆": [be_none, be_with, spot],
                           "类型": ["保本", "保本", "市场"]})
    bars = alt.Chart(df_bar).mark_bar(cornerRadiusTopLeft=6, cornerRadiusTopRight=6).encode(
        x=alt.X("项目:N", sort=None, axis=alt.Axis(labelAngle=0, title=None)),
        y=alt.Y("美元/辆:Q", title="美元/辆"),
        color=alt.Color("项目:N", scale=alt.Scale(
            domain=["保本价（无回程）", "保本价（有回程）", "即期市场价"],
            range=[GREY, BLUE, "#f59e0b"]), legend=None),
        tooltip=["项目", alt.Tooltip("美元/辆:Q", format=",.1f")])
    text = bars.mark_text(dy=-8, fontSize=12, color="#334155").encode(text=alt.Text("美元/辆:Q", format=",.0f"))
    st.altair_chart((bars + text).properties(height=320), use_container_width=True)
    st.caption(f"按即期价定价时，本航次毛利 ${gp_spot:,.0f}；回程配载带来的增量全部可让渡给客户而不损毛利。")

with right:
    st.subheader("回程配载率敏感性曲线")
    pcts = np.arange(0, 41)                      # 用整数百分比，避免浮点累加误差
    curve = pd.DataFrame({"配载率": pcts,
                          "去程保本价": [(cost - (p / 100) * cap * p_back) / q_forward for p in pcts]})
    line = alt.Chart(curve).mark_line(color=BLUE, strokeWidth=2.4).encode(
        x=alt.X("配载率:Q", title="回程配载率（%，按船舶容量计）", axis=alt.Axis(format=".0f")),
        y=alt.Y("去程保本价:Q", title="去程保本价（美元/辆）"),
        tooltip=[alt.Tooltip("配载率:Q", format=".0f"), alt.Tooltip("去程保本价:Q", format=",.1f")])
    rules = alt.Chart(pd.DataFrame({"x": [10, 15, 20]})).mark_rule(
        color="#f59e0b", strokeDash=[4, 4]).encode(x="x:Q")
    pts = alt.Chart(curve[curve["配载率"].isin([10, 15, 20])]).mark_circle(
        size=90, color="#f59e0b").encode(x="配载率:Q", y="去程保本价:Q",
        tooltip=[alt.Tooltip("配载率:Q", format=".0f"), alt.Tooltip("去程保本价:Q", format=",.1f")])
    labels = alt.Chart(curve[curve["配载率"].isin([10, 15, 20])]).mark_text(
        dy=-12, fontSize=11, color="#b45309").encode(
        x="配载率:Q", y="去程保本价:Q", text=alt.Text("去程保本价:Q", format=",.0f"))
    cap_rule = alt.Chart(pd.DataFrame({"x": [remain_ratio * 100]})).mark_rule(
        color="#dc2626", strokeDash=[2, 3]).encode(x="x:Q")
    st.altair_chart((line + rules + pts + labels + cap_rule).properties(height=320),
                    use_container_width=True)
    st.caption(f"橙色虚线为 10% / 15% / 20% 三个临界点；红色虚线为剩余舱容上限 {remain_ratio*100:.1f}%。")

# ---------------- 情景表 ----------------
st.subheader("临界情景表：10% / 15% / 20% 配载率下发生了什么")
rows = []
for r in (0.0, 0.10, 0.15, 0.20):
    qb = r * cap
    bef = (cost - qb * p_back) / q_forward
    rows.append({"回程配载率": f"{r*100:.0f}%" if r else "0%（无回程）",
                 "回程货量（CEU）": f"{qb:,.0f}",
                 "回程收入（美元）": f"{qb*p_back:,.0f}",
                 "去程保本价（美元/辆）": f"{bef:,.1f}",
                 "改善额（美元/辆）": "—" if r == 0 else f"−{be_none-bef:,.1f}",
                 "改善幅度": "—" if r == 0 else f"−{(be_none-bef)/be_none*100:.1f}%"})
st.dataframe(pd.DataFrame(rows), hide_index=True, use_container_width=True)
st.caption("改善额 = 回程收入 ÷ 去程货量。该式不含航次成本，因此改善的绝对额与成本口径无关。")

# ---------------- 公式与数据纪律 ----------------
st.divider()
with st.expander("计算逻辑（公开，非黑箱）", expanded=True):
    st.code(f"""航次总成本   = 日租金 × 航次天数              = {day_rate:,.0f} × {days} = {cost:,.0f} 美元
回程配载率   = 回程货量 ÷ 船舶容量              = {q_back:,.0f} ÷ {cap:,.0f} = {rho*100:.1f}%
回程运价     = 即期运价 × 回程折价系数 β        = {spot:,.0f} × {beta:.2f} = {p_back:,.0f} 美元/辆
回程收入     = 回程货量 × 回程运价              = {q_back:,.0f} × {p_back:,.0f} = {rev_back:,.0f} 美元

去程保本价（无回程） = 航次总成本 ÷ 去程货量
                    = {cost:,.0f} ÷ {q_forward:,.0f} = {be_none:,.1f} 美元/辆

去程保本价（有回程） = (航次总成本 − 回程收入) ÷ 去程货量
                    = ({cost:,.0f} − {rev_back:,.0f}) ÷ {q_forward:,.0f} = {be_with:,.1f} 美元/辆

改善额       = 回程收入 ÷ 去程货量 = {diff:,.1f} 美元/辆（{diff_pct:.1f}%）
等效形式     P* = C ÷ (Q去程 + ρ·容量·β)   ← 闭式解，回程把等效载货量放大""", language="text")

st.markdown(f"""
<footer>
<b>数据纪律（每个数字挂出处）</b><br>
· PCTC 租金：克拉克森 2026 Q3 均值 <b>86,700 美元/天</b>（6500 CEU 一年期期租，同比 +92.6%、环比 +36.8%）<br>
· 汽车出口：中汽协 <b>2026 年 1—9 月 820.5 万辆</b>，同比 +65.8%（批发口径，出厂装船即计入）<br>
· CEVA 利润率：达飞集团 <b>2026 年 Q3 季报</b>（营收 54.6 亿美元 / +19.2%，EBITDA 3.66 亿美元 / −14.4%，利润率 6.7%）<br>
· 回程运价假设：去程运价的 <b>{beta*100:.0f}%</b>（假设，用于敏感性分析，可调）<br>
· 欧盟配额背景：2026-11-24 混动临时保障措施，中国 191,780 辆 / 200 天，年化约 35 万辆，次年起每年递增 6%，为期四年<br>
<br>
<b>本测算器为商业案例的交互佐证，所有参数可调，核心公式公开。</b>成本口径仅含船舶租金，不含燃油、港口使费、装卸与佣金；结果是机制方向的佐证，不构成财务预测。
</footer>
""", unsafe_allow_html=True)
