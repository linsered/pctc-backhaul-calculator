# -*- coding: utf-8 -*-
"""
去程—回程联合收益测算器  Round-Voyage Revenue Calculator
达飞杯首届高校创新大赛 · 赛道三 · 新商业模式案例研究
本测算器为商业案例的交互佐证：所有参数可调，核心公式在页面底部公开。
"""
import numpy as np
import pandas as pd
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
    q_back_input = st.slider("回程可组织货源量（辆/航次）", 0, 3000, 1400, 50)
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

# ---------------- 图表（纯 SVG，无第三方图表依赖） ----------------
def _svg_open(w, h):
    return (f'<svg width="100%" viewBox="0 0 {w} {h}" '
            f'xmlns="http://www.w3.org/2000/svg" '
            f'style="font-family:Microsoft YaHei,PingFang SC,sans-serif">')

def bar_svg(items, h=320, w=520):
    pad_l, pad_r, pad_t, pad_b = 58, 16, 26, 56
    ph, pw = h - pad_t - pad_b, w - pad_l - pad_r
    top = max(v for _, v, _ in items) * 1.18
    gap, bw = pw / len(items), pw / len(items) * 0.52
    s = [_svg_open(w, h)]
    for i in range(5):
        y = pad_t + ph * i / 4
        s.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w-pad_r}" y2="{y:.1f}" stroke="#e2e8f0"/>')
        s.append(f'<text x="{pad_l-7}" y="{y+4:.1f}" font-size="10" fill="#94a3b8" text-anchor="end">{top*(1-i/4):,.0f}</text>')
    for i, (lab, val, col) in enumerate(items):
        cx = pad_l + gap * (i + 0.5)
        bh = ph * max(val, 0) / top
        x, y = cx - bw / 2, pad_t + ph - bh
        s.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="5" fill="{col}"><title>{lab}: {val:,.1f} 美元/辆</title></rect>')
        s.append(f'<text x="{cx:.1f}" y="{y-7:.1f}" font-size="12" fill="#334155" text-anchor="middle" font-weight="600">{val:,.0f}</text>')
        s.append(f'<text x="{cx:.1f}" y="{h-22}" font-size="11" fill="#475569" text-anchor="middle">{lab}</text>')
    s.append('</svg>')
    return ''.join(s)

def line_svg(pts, marks, cap_pct, h=320, w=560):
    pad_l, pad_r, pad_t, pad_b = 62, 18, 24, 48
    ph, pw = h - pad_t - pad_b, w - pad_l - pad_r
    ys = [y for _, y in pts]
    x0, x1 = 0, 40
    y1, y0 = max(ys) * 1.08, min(0, min(ys))
    def X(v): return pad_l + (v - x0) / (x1 - x0) * pw
    def Y(v): return pad_t + (y1 - v) / (y1 - y0) * ph
    s = [_svg_open(w, h)]
    for i in range(5):
        y = pad_t + ph * i / 4
        s.append(f'<line x1="{pad_l}" y1="{y:.1f}" x2="{w-pad_r}" y2="{y:.1f}" stroke="#e2e8f0"/>')
        s.append(f'<text x="{pad_l-7}" y="{y+4:.1f}" font-size="10" fill="#94a3b8" text-anchor="end">{y1-(y1-y0)*i/4:,.0f}</text>')
        xv = x0 + (x1 - x0) * i / 4
        s.append(f'<text x="{X(xv):.1f}" y="{h-22}" font-size="10" fill="#94a3b8" text-anchor="middle">{xv:.0f}%</text>')
    poly = ' '.join(f'{X(x):.1f},{Y(y):.1f}' for x, y in pts)
    s.append(f'<polyline points="{poly}" fill="none" stroke="{BLUE}" stroke-width="2.4"/>')
    for x, y in marks:
        s.append(f'<line x1="{X(x):.1f}" y1="{pad_t}" x2="{X(x):.1f}" y2="{pad_t+ph}" stroke="#f59e0b" stroke-dasharray="4 4"/>')
        s.append(f'<circle cx="{X(x):.1f}" cy="{Y(y):.1f}" r="4.5" fill="#f59e0b"><title>配载率 {x:.0f}%: {y:,.1f} 美元/辆</title></circle>')
        s.append(f'<text x="{X(x):.1f}" y="{Y(y)-10:.1f}" font-size="10" fill="#b45309" text-anchor="middle" font-weight="600">{y:,.0f}</text>')
    if 0 <= cap_pct <= 40:
        s.append(f'<line x1="{X(cap_pct):.1f}" y1="{pad_t}" x2="{X(cap_pct):.1f}" y2="{pad_t+ph}" stroke="#dc2626" stroke-dasharray="2 3"/>')
    s.append('</svg>')
    return ''.join(s)

left, right = st.columns([1, 1.25])

with left:
    st.subheader("保本价 vs 即期市场价")
    st.markdown(bar_svg([
        ("保本价（无回程）", be_none, GREY),
        ("保本价（有回程）", be_with, BLUE),
        ("即期市场价", spot, "#f59e0b"),
    ]), unsafe_allow_html=True)
    st.caption(f"按即期价定价时，本航次毛利 ${gp_spot:,.0f}；回程配载带来的增量全部可让渡给客户而不损毛利。")

with right:
    st.subheader("回程配载率敏感性曲线")
    pcts = np.arange(0, 41)                      # 用整数百分比，避免浮点累加误差
    curve = [(int(p), (cost - (p / 100) * cap * p_back) / q_forward) for p in pcts]
    marks = [(p, y) for p, y in curve if p in (10, 15, 20)]
    st.markdown(line_svg(curve, marks, remain_ratio * 100), unsafe_allow_html=True)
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
· 欧盟配额背景：2026-11-24 混动临时保障措施，中国 191,780 辆 / **200 天**（临时措施本身只有这一期配额）；"次年起每年递增 6%、为期四年"属**中欧磋商共识公开方案**，尚待 27 国批准，非条例本身<br>
<br>
<b>本测算器为商业案例的交互佐证，所有参数可调，核心公式公开。</b>成本口径仅含船舶租金，不含燃油、港口使费、装卸与佣金；结果是机制方向的佐证，不构成财务预测。
</footer>
""", unsafe_allow_html=True)
