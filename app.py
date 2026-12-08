"""
Payout Policy · Dr. Shalini Velappan, IIM Tiruchirappalli
Dividends, buybacks, or keep the cash?

Payout ratio = DPS ÷ EPS        Retention ratio b = 1 − payout ratio
P(ex) = P(cum) − DPS            g = b × ROE
P0 = D1 ÷ (Ke − g) = E1 × (1 − b) ÷ (Ke − b × ROE)
"""
import re as _re

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

NAVY, ORG, GRN, RED, GREY, GOLD = "#213F9A", "#B05C1A", "#1E7A45", "#B23A48", "#5B6075", "#E0A800"

st.set_page_config(page_title="Payout Policy", page_icon="💸", layout="wide")
st.markdown(f"""
<style>
h1, h2, h3 {{ color: {NAVY}; }}
div[data-testid="stMetricValue"] {{ color: {NAVY}; }}
</style>""", unsafe_allow_html=True)

STICKY_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Patrick+Hand&display=swap');
.sticky {font-family:'Patrick Hand','Comic Sans MS','Segoe Print',cursive; font-size:1.22rem; line-height:1.35;
  color:#2b2b2b; padding:14px 18px 16px 18px; margin:10px 6px 16px 6px; border-radius:3px;
  box-shadow:3px 5px 10px rgba(0,0,0,0.18); position:relative;}
.sticky:before {content:''; position:absolute; top:-9px; left:50%; width:70px; height:18px; margin-left:-35px;
  background:rgba(255,255,255,0.55); box-shadow:0 1px 2px rgba(0,0,0,0.12); transform:rotate(-2deg);}
.s-yel {background:#FFF59D; transform:rotate(-1deg);}
.s-pink {background:#F8BBD0; transform:rotate(1.2deg);}
.s-blue {background:#BBDEFB; transform:rotate(-0.8deg);}
.s-grn {background:#C8E6C9; transform:rotate(0.9deg);}
.s-org {background:#FFE0B2; transform:rotate(-1.3deg);}
.s-big {font-size:1.35rem;}
.pin-title {font-family:'Patrick Hand',cursive; font-size:1.5rem; color:#213F9A; margin:4px 0 0 4px;}
.vis {text-align:center; margin:6px 0 4px 0;}
.vis svg {max-width:100%; height:auto;}
</style>"""


def sticky(text, color="yel", big=False):
    text = _re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)
    st.markdown(f"<div class='sticky s-{color}{' s-big' if big else ''}'>{text}</div>", unsafe_allow_html=True)


def sticky_md(text, color="yel"):
    sticky(text.replace("\n\n", "<br><br>"), color, big=True)


def svg(s):
    st.markdown(f"<div class='vis'>{s}</div>", unsafe_allow_html=True)


def pin(title):
    st.markdown(f"<div class='pin-title'>📌 {title}</div>", unsafe_allow_html=True)


def trail(items):
    cols_ = st.columns(len(items))
    for k, (txt, col) in enumerate(items):
        with cols_[k]:
            sticky(txt, col)


def rs(v, d=2):
    s = f"{v:,.{d}f}"
    if d and s.endswith("0" * d):
        s = s[:-(d + 1)]
    return "₹" + s


# ================================================================== visuals (SVG)
def vis_three_doors():
    return """<svg viewBox='0 0 640 260' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>
<rect x='250' y='20' width='140' height='90' rx='40' fill='#F4C27A' stroke='#8D5524' stroke-width='3'/>
<rect x='300' y='14' width='40' height='8' rx='3' fill='#8D5524'/>
<text x='320' y='62' text-anchor='middle' font-size='20' font-weight='bold' fill='#5a3510'>Spare cash</text>
<text x='320' y='88' text-anchor='middle' font-size='16' fill='#5a3510'>(the gullak)</text>
<g stroke='#213F9A' stroke-width='4' fill='none' marker-end='url(#a)'>
<path d='M270 110 L110 175'/><path d='M320 112 L320 175'/><path d='M370 110 L530 175'/></g>
<defs><marker id='a' markerWidth='10' markerHeight='10' refX='6' refY='5' orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='#213F9A'/></marker></defs>
<rect x='20' y='180' width='180' height='70' rx='12' fill='#C8E6C9'/><text x='110' y='208' text-anchor='middle' font-size='19' font-weight='bold' fill='#1E7A45'>💵 Dividend</text>
<text x='110' y='233' text-anchor='middle' font-size='14' fill='#33384D'>cash to every owner</text>
<rect x='230' y='180' width='180' height='70' rx='12' fill='#BBDEFB'/><text x='320' y='208' text-anchor='middle' font-size='19' font-weight='bold' fill='#213F9A'>🔁 Buyback</text>
<text x='320' y='233' text-anchor='middle' font-size='14' fill='#33384D'>cash to sellers, fewer shares</text>
<rect x='440' y='180' width='180' height='70' rx='12' fill='#FFE0B2'/><text x='530' y='208' text-anchor='middle' font-size='19' font-weight='bold' fill='#B05C1A'>🏗️ Keep it</text>
<text x='530' y='233' text-anchor='middle' font-size='14' fill='#33384D'>reinvest, or hold</text></svg>"""


def vis_timeline():
    pts = [(70, "Declaration", "Board announces", "the dividend"), (250, "Last cum day", "Buy by today's", "close to get it"),
           (430, "Ex-date = record date", "Price drops", "by about DPS"), (590, "Payment", "Cash hits your", "bank account")]
    out = ["<svg viewBox='0 0 660 200' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>",
           "<line x1='40' y1='90' x2='630' y2='90' stroke='#213F9A' stroke-width='5'/>"]
    cols = ["#213F9A", "#1E7A45", "#B23A48", "#B05C1A"]
    for (x, a, b, c), col in zip(pts, cols):
        out.append(f"<circle cx='{x}' cy='90' r='14' fill='{col}'/>"
                   f"<text x='{x}' y='60' text-anchor='middle' font-size='16' font-weight='bold' fill='{col}'>{a}</text>"
                   f"<text x='{x}' y='128' text-anchor='middle' font-size='14' fill='#33384D'>{b}</text>"
                   f"<text x='{x}' y='147' text-anchor='middle' font-size='14' fill='#33384D'>{c}</text>")
    out.append("<text x='330' y='186' text-anchor='middle' font-size='14' fill='#5B6075'>India (T+1): the ex-date is the record date. "
               "Final dividend paid within 30 days of declaration.</text></svg>")
    return "".join(out)


def vis_price_drop(P, D):
    H = 160; sc = H / P
    hc, he = P * sc, (P - D) * sc
    hd = max(D * sc, 22)  # keep the dividend slice visible even when it is small
    yd = 200 - he - hd
    return f"""<svg viewBox='0 0 640 250' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>
<rect x='60' y='{200 - hc:.0f}' width='110' height='{hc:.0f}' fill='#213F9A' rx='6'/>
<text x='115' y='{190 - hc:.0f}' text-anchor='middle' font-size='18' font-weight='bold' fill='#213F9A'>{rs(P)}</text>
<text x='115' y='225' text-anchor='middle' font-size='15' fill='#33384D'>P(cum): day before</text>
<rect x='300' y='{200 - he:.0f}' width='110' height='{he:.0f}' fill='#5B6075' rx='6'/>
<rect x='300' y='{yd:.0f}' width='110' height='{hd:.0f}' fill='#C8E6C9' stroke='#1E7A45' stroke-width='2' stroke-dasharray='6 4' rx='6'/>
<line x1='412' y1='{yd + hd / 2:.0f}' x2='440' y2='{yd + hd / 2:.0f}' stroke='#1E7A45' stroke-width='2'/>
<text x='446' y='{yd + hd / 2 - 3:.0f}' font-size='18' font-weight='bold' fill='#1E7A45'>{rs(D)} dividend</text>
<text x='446' y='{yd + hd / 2 + 17:.0f}' font-size='15' fill='#1E7A45'>now in your pocket</text>
<text x='355' y='{200 - he + 26:.0f}' text-anchor='middle' font-size='18' font-weight='bold' fill='white'>{rs(P - D)}</text>
<text x='355' y='225' text-anchor='middle' font-size='15' fill='#33384D'>P(ex) + DPS</text>
<text x='235' y='120' text-anchor='middle' font-size='30' fill='#B05C1A'>=</text>
<text x='300' y='246' text-anchor='middle' font-size='14' fill='#5B6075'>Your wealth before = your wealth after (no tax)</text></svg>"""


def vis_pockets():
    return """<svg viewBox='0 0 560 220' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>
<path d='M40 30 L200 30 L200 190 L40 190 Z' fill='#BBDEFB' stroke='#213F9A' stroke-width='3'/>
<rect x='70' y='60' width='70' height='60' fill='#90CAF9' stroke='#213F9A' stroke-width='2'/>
<text x='105' y='97' text-anchor='middle' font-size='24'>📈</text>
<text x='120' y='160' text-anchor='middle' font-size='17' font-weight='bold' fill='#213F9A'>Shirt pocket</text>
<text x='120' y='180' text-anchor='middle' font-size='14' fill='#33384D'>value of your shares</text>
<path d='M360 30 L520 30 L520 190 L360 190 Z' fill='#C8E6C9' stroke='#1E7A45' stroke-width='3'/>
<rect x='400' y='60' width='80' height='60' rx='8' fill='#A5D6A7' stroke='#1E7A45' stroke-width='2'/>
<text x='440' y='97' text-anchor='middle' font-size='24'>💵</text>
<text x='440' y='160' text-anchor='middle' font-size='17' font-weight='bold' fill='#1E7A45'>Trouser pocket</text>
<text x='440' y='180' text-anchor='middle' font-size='14' fill='#33384D'>dividend cash</text>
<path d='M210 100 C 260 60, 300 60, 350 100' stroke='#B05C1A' stroke-width='4' fill='none' marker-end='url(#b)'/>
<defs><marker id='b' markerWidth='10' markerHeight='10' refX='6' refY='5' orient='auto'><path d='M0,0 L10,5 L0,10 z' fill='#B05C1A'/></marker></defs>
<text x='280' y='55' text-anchor='middle' font-size='16' font-weight='bold' fill='#B05C1A'>a dividend moves it</text>
<text x='280' y='140' text-anchor='middle' font-size='16' fill='#33384D'>same trousers,</text>
<text x='280' y='160' text-anchor='middle' font-size='16' fill='#33384D'>same total</text></svg>"""


def vis_buyback(n0=10, nb=2, P=10):
    out = ["<svg viewBox='0 0 640 230' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>"]
    out.append("<text x='150' y='26' text-anchor='middle' font-size='17' font-weight='bold' fill='#213F9A'>Before</text>"
               "<text x='490' y='26' text-anchor='middle' font-size='17' font-weight='bold' fill='#213F9A'>After the buyback</text>")
    for side, x0 in ((0, 20), (1, 360)):
        for i in range(n0):
            r, c = divmod(i, 5)
            x, y = x0 + c * 54, 44 + r * 70
            gone = side == 1 and i >= n0 - nb
            fill = "#EEEEEE" if gone else "#FFF59D"
            out.append(f"<rect x='{x}' y='{y}' width='46' height='58' rx='5' fill='{fill}' stroke='#8D5524' stroke-width='2'/>"
                       f"<text x='{x + 23}' y='{y + 35}' text-anchor='middle' font-size='14' font-weight='bold' fill='#5a3510'>{rs(P)}</text>")
            if gone:
                out.append(f"<line x1='{x}' y1='{y}' x2='{x + 46}' y2='{y + 58}' stroke='#B23A48' stroke-width='4'/>"
                           f"<line x1='{x + 46}' y1='{y}' x2='{x}' y2='{y + 58}' stroke='#B23A48' stroke-width='4'/>")
    out.append(f"<text x='150' y='210' text-anchor='middle' font-size='15' fill='#33384D'>{n0} shares × {rs(P)} = {rs(n0 * P)}</text>"
               f"<text x='490' y='210' text-anchor='middle' font-size='15' fill='#33384D'>{n0 - nb} shares × {rs(P)} = {rs((n0 - nb) * P)} (+{rs(nb * P)} cash paid out)</text>")
    out.append("<text x='320' y='120' text-anchor='middle' font-size='34' fill='#B05C1A'>→</text></svg>")
    return "".join(out)


def vis_agency():
    return """<svg viewBox='0 0 600 220' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>
<rect x='230' y='70' width='140' height='90' rx='40' fill='#F4C27A' stroke='#8D5524' stroke-width='3'/>
<text x='300' y='122' text-anchor='middle' font-size='20' font-weight='bold' fill='#5a3510'>Free cash</text>
<text x='90' y='70' text-anchor='middle' font-size='44'>🎩</text>
<text x='90' y='105' text-anchor='middle' font-size='16' font-weight='bold' fill='#B23A48'>Manager</text>
<text x='90' y='126' text-anchor='middle' font-size='14' fill='#33384D'>"A chai lounge!</text>
<text x='90' y='144' text-anchor='middle' font-size='14' fill='#33384D'>A jet! An empire!"</text>
<text x='510' y='70' text-anchor='middle' font-size='44'>👥</text>
<text x='510' y='105' text-anchor='middle' font-size='16' font-weight='bold' fill='#1E7A45'>Owners</text>
<text x='510' y='126' text-anchor='middle' font-size='14' fill='#33384D'>"Only if it earns</text>
<text x='510' y='144' text-anchor='middle' font-size='14' fill='#33384D'>more than Ke."</text>
<path d='M140 110 L222 110' stroke='#B23A48' stroke-width='4' stroke-dasharray='8 5'/>
<path d='M378 110 L460 110' stroke='#1E7A45' stroke-width='4'/>
<text x='300' y='200' text-anchor='middle' font-size='15' fill='#5B6075'>Paying cash out keeps it away from negative-NPV projects (Jensen, 1986)</text></svg>"""


def vis_bird():
    return """<svg viewBox='0 0 600 210' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>
<text x='130' y='80' text-anchor='middle' font-size='56'>🤲🐦</text>
<text x='130' y='120' text-anchor='middle' font-size='17' font-weight='bold' fill='#1E7A45'>Dividend today</text>
<text x='130' y='142' text-anchor='middle' font-size='14' fill='#33384D'>"Safer: I have it now"</text>
<text x='470' y='80' text-anchor='middle' font-size='56'>🌳🐦🐦</text>
<text x='470' y='120' text-anchor='middle' font-size='17' font-weight='bold' fill='#213F9A'>Gains later</text>
<text x='470' y='142' text-anchor='middle' font-size='14' fill='#33384D'>"Riskier: who knows?"</text>
<text x='300' y='80' text-anchor='middle' font-size='30' fill='#B23A48'>≠ ?</text>
<text x='300' y='185' text-anchor='middle' font-size='15' fill='#5B6075'>The bird in the bush is the same business. Its risk sets Ke, not the payout.</text></svg>"""


def vis_lifecycle():
    st_ = [("🌱", "Start-up", "0%", "needs every rupee"), ("🚀", "Growth", "low", "ROE > Ke: reinvest"),
           ("🌳", "Mature", "high", "few projects left"), ("🍂", "Decline", "very high", "give it all back")]
    out = ["<svg viewBox='0 0 640 220' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>",
           "<path d='M30 170 C 160 165, 220 60, 330 50 S 520 80, 610 140' stroke='#213F9A' stroke-width='4' fill='none'/>"]
    for i, (e, a, b, c) in enumerate(st_):
        x = 85 + i * 155
        out.append(f"<text x='{x}' y='36' text-anchor='middle' font-size='30'>{e}</text>"
                   f"<text x='{x}' y='190' text-anchor='middle' font-size='16' font-weight='bold' fill='#213F9A'>{a}</text>"
                   f"<text x='{x}' y='208' text-anchor='middle' font-size='13' fill='#33384D'>payout {b}: {c}</text>")
    out.append("</svg>")
    return "".join(out)


def fig_growth(E1=10.0, ke=12.0):
    b = np.linspace(0, 0.8, 81)
    f = go.Figure()
    for roe, col, nm in ((18, GRN, "ROE 18% (> Ke)"), (12, NAVY, "ROE 12% (= Ke)"), (8, RED, "ROE 8% (< Ke)")):
        g = b * roe
        p = np.where(ke - g > 0.5, E1 * (1 - b) / np.maximum(ke - g, 1e-9) * 100, np.nan)
        f.add_trace(go.Scatter(x=b * 100, y=p, name=nm, line=dict(color=col, width=4)))
    f.update_layout(height=320, template="simple_white", xaxis_title="Retention ratio b (%)", yaxis_title="Share price P0 (₹)",
                    font=dict(size=14), legend=dict(orientation="h", y=1.15), margin=dict(t=30, b=40), yaxis_range=[0, 260])
    return f


def fig_coal():
    yrs = ["FY22", "FY23", "FY24", "FY25", "FY26"]
    eps = [28.17, 47.88, 60.49, 57.37, 50.46]
    dps = [17.00, 24.25, 25.50, 26.50, 26.50]
    f = go.Figure()
    f.add_trace(go.Scatter(x=yrs, y=eps, name="EPS (₹)", mode="lines+markers", line=dict(color=GREY, width=3, dash="dot")))
    f.add_trace(go.Scatter(x=yrs, y=dps, name="DPS (₹)", mode="lines+markers", line=dict(color=GRN, width=5)))
    f.update_layout(height=300, template="simple_white", yaxis_title="₹ per share", font=dict(size=14),
                    legend=dict(orientation="h", y=1.15), margin=dict(t=30, b=30))
    return f


def fig_lintner(soa=0.3, target=0.5):
    rng = np.random.default_rng(7)
    eps = 20 + np.cumsum(rng.normal(1.0, 4.0, 12))
    eps = np.maximum(eps, 6)
    d = [target * eps[0]]
    for e in eps[1:]:
        d.append(d[-1] + soa * (target * e - d[-1]))
    yrs = [f"Y{i + 1}" for i in range(12)]
    f = go.Figure()
    f.add_trace(go.Scatter(x=yrs, y=eps, name="EPS", line=dict(color=GREY, width=3, dash="dot")))
    f.add_trace(go.Scatter(x=yrs, y=target * eps, name="Target DPS = payout × EPS", line=dict(color=ORG, width=2)))
    f.add_trace(go.Scatter(x=yrs, y=d, name="Actual DPS (smoothed)", line=dict(color=GRN, width=5)))
    f.update_layout(height=300, template="simple_white", yaxis_title="₹ per share", font=dict(size=14),
                    legend=dict(orientation="h", y=1.18), margin=dict(t=30, b=30))
    return f


# ================================================================== concepts
CONCEPTS = [
    dict(t="1 · What payout policy is: three doors for spare cash",
         plain="A firm that has spare cash can do three things: pay a <b>dividend</b>, <b>buy back</b> shares, or <b>keep</b> it "
               "(reinvest in projects or just hold it). Payout policy is the choice between these doors, and how much goes through each.",
         analogy="🍱 <b>Tiffin box:</b> after lunch there's food left. Share it with everyone (dividend), buy out a friend's share of tomorrow's "
                 "tiffin (buyback), or save it for dinner (retain). The food is the same; who holds it changes.",
         india="Indian firms report total dividend per share (interim + final). Many large firms now state a policy as a share of "
               "<b>free cash flow</b>, for example Infosys: about 85% over five years.",
         trap="Payout ratio uses <b>earnings</b> (DPS ÷ EPS). Policies like TCS's and Infosys's use <b>free cash flow</b>. Don't mix the two.",
         latex=[r"\text{Payout ratio} = \dfrac{\text{DPS}}{\text{EPS}} \qquad b = 1 - \text{payout ratio} \qquad \text{Dividend yield} = \dfrac{\text{DPS}}{P}"]),
    dict(t="2 · Dividend dates and the ex-dividend price drop",
         plain="Four dates: <b>declaration</b>, the <b>last cum-dividend day</b> (buy by then to get it), the <b>ex-date</b> (buy now and you don't), "
               "and <b>payment</b>. On the ex-date the share price falls by about the dividend, because the cash is leaving the firm.",
         analogy="🍰 <b>The cake leaves the shop:</b> a shop worth ₹100 hands out ₹2 of cake per share. The shop is now worth ₹2 a share less, "
                 "but you're holding the cake.",
         india="With T+1 settlement the ex-date and record date are the same day. A final dividend is paid within 30 days of declaration.",
         trap="Buying just before the ex-date to 'collect' a dividend gains nothing before tax: the price falls by about the same amount, "
              "and the dividend is taxed at your slab rate.",
         latex=[r"P_{\text{ex}} = P_{\text{cum}} - \text{DPS}"]),
    dict(t="3 · MM dividend irrelevance (1961) and homemade dividends",
         plain="In a perfect market (no tax, no costs, everyone knows the same) payout policy <b>does not change your wealth</b>. "
               "A dividend moves money from your shirt pocket to your trouser pocket. Want cash and none is paid? <b>Sell a few shares</b>: "
               "a homemade dividend. Paid cash you don't want? <b>Buy more shares</b> with it.",
         analogy="👖 <b>Shirt pocket, trouser pocket:</b> moving ₹100 between pockets doesn't make you richer. Value comes from what the firm "
                 "<b>invests in</b>, not how it hands back cash.",
         india="Same logic as MM for capital structure: value comes from the business, not the packaging.",
         trap="MM does <b>not</b> say dividends are useless. It says that, with the investment plan fixed, <b>how</b> cash is returned doesn't create value.",
         latex=[r"\text{Wealth} = n \times P_{\text{ex}} + n \times \text{DPS} = n \times P_{\text{cum}}"]),
    dict(t="4 · Buybacks: same wealth, fewer shares",
         plain="A buyback uses the same cash to buy shares from those who want to sell. The price per share <b>does not change</b>: "
               "the firm is smaller by the cash, and there are fewer shares by the same amount. Sellers get cash; holders own a bigger slice.",
         analogy="🍕 <b>Pizza:</b> 10 slices, ₹10 each. Two friends sell their slices back for ₹10 each. 8 slices are left, still ₹10 each.",
         india="Infosys's ₹18,000 crore buyback (Sep 2025) was at ₹1,800, a 19% premium, through the tender route. Promoters didn't take part.",
         trap="EPS rises after a buyback (same profit, fewer shares). That is <b>not</b> value creation: the P/E falls and the price stays put.",
         latex=[r"P_{\text{after}} = \dfrac{V - \text{Cash paid}}{N - n} = P \quad\text{when buying at } P",
                r"\text{EPS}_{\text{after}} = \dfrac{\text{Earnings}}{N - n}"]),
    dict(t="5 · Taxes and clienteles: where India's rules bite",
         plain="Once taxes exist, <b>how</b> you pay matters. Dividends are taxed in full at the owner's slab rate. Buybacks (from 1 April 2026) "
               "are taxed only on the <b>gain</b> (price − cost), at capital gains rates, and only for those who sell. "
               "Different owners prefer different policies: these are <b>clienteles</b>.",
         analogy="🧾 <b>Two pockets, two taxmen:</b> one taxes every rupee you take out of the trouser pocket; the other only taxes the profit on what you sell.",
         india="Dividends: slab rate since FY2020-21 (no DDT); TDS 10% above ₹10,000 a year. Buybacks: company paid tax before Oct 2024; "
               "taxed as a dividend from Oct 2024 to Mar 2026; capital gains from 1 Apr 2026, with extra tax for promoters (Budget 2026).",
         trap="Tax rules change often. India changed buyback tax <b>three times</b> in 18 months. Always check the year.",
         latex=[r"\text{Dividend tax} = \text{DPS} \times t_{\text{slab}} \qquad \text{Buyback tax (2026)} = (P - \text{cost}) \times t_{\text{CG}}"]),
    dict(t="6 · Signalling and smoothing (Lintner)",
         plain="Managers know more than investors. Since a dividend is hard to cut, raising it says 'we're confident'. "
               "Cutting it says 'trouble'. So firms <b>smooth</b> dividends: they move partway towards a target each year.",
         analogy="📣 <b>Wedding gift:</b> once you give ₹1,001 at every family wedding, giving ₹501 next time sends a message, whatever your reason.",
         india="Coal India kept DPS at ₹26.50 in FY26 even though EPS fell from ₹57 to ₹50. The payout ratio went up, not the dividend down.",
         trap="A dividend cut isn't always bad news. A firm with great projects may cut to invest. The market just reads it as bad unless told why.",
         latex=[r"\Delta \text{DPS}_t = \text{SOA} \times (\text{Target payout} \times \text{EPS}_t - \text{DPS}_{t-1})"]),
    dict(t="7 · Agency and free cash flow (Jensen)",
         plain="Cash left in the firm tempts managers to spend it on <b>pet projects</b> that grow the empire but earn less than Ke. "
               "Paying it out, or committing to a regular dividend, keeps managers disciplined.",
         analogy="🎩 <b>Pocket money:</b> a teenager with ₹10,000 sitting idle will find something to spend it on. Parents who hand it out weekly see where it goes.",
         india="Government PSUs often face pressure to pay large dividends to the government as owner. Promoter-run firms may prefer buybacks.",
         trap="Holding cash isn't always agency trouble. A firm facing uncertain years or big planned capex may hold cash for good reason.",
         latex=[r"\text{Keep the cash only if } \text{NPV} > 0 \iff \text{ROE} > \text{Ke}"]),
    dict(t="8 · The bird-in-hand argument (and why it fails)",
         plain="Some say investors value a dividend today more than uncertain gains later, so paying more lowers Ke. "
               "MM's reply: the <b>risk of the business</b> sets Ke. Paying a dividend doesn't make the business any safer; "
               "you could just reinvest it in the same risky shares.",
         analogy="🐦 <b>Same bird:</b> if you put the bird back in the same bush, you're exactly where you started. Only the business can make it safer.",
         india="High-yield stocks such as ITC and Coal India are popular with income investors. That's a clientele, not proof that payout lowers Ke.",
         trap="'High dividend = safe stock' is a myth. A high yield can mean a falling price.",
         latex=[r"\text{Ke} = \text{Rf} + \beta \times \text{MRP} \quad (\text{depends on business risk, not payout})"]),
    dict(t="9 · Retain or pay? Growth, ROE and the life cycle",
         plain="Retained earnings grow the firm at g = b × ROE. Retaining <b>adds value only if ROE > Ke</b>. "
               "If ROE = Ke, the price doesn't care. If ROE < Ke, every rupee kept destroys value. "
               "A sensible <b>residual policy</b>: fund all positive-NPV projects first, then pay out the rest.",
         analogy="🌳 <b>Mango tree:</b> plant your mangoes only if each seed grows more than a mango you could buy at the market (Ke).",
         india="Reliance pays about 10% of profit: it's still investing heavily (retail, telecom, new energy). ITC pays about 90%: mature cash machine.",
         trap="Growth isn't value. Higher g from retaining at ROE < Ke <b>lowers</b> the price.",
         latex=[r"g = b \times \text{ROE} \qquad P_0 = \dfrac{D_1}{\text{Ke} - g} = \dfrac{E_1(1 - b)}{\text{Ke} - b \times \text{ROE}}",
                r"\text{PVGO} = P_0 - \dfrac{E_1}{\text{Ke}}"]),
]


def concept_visual(i):
    if i == 0:
        svg(vis_three_doors())
    elif i == 1:
        svg(vis_timeline())
        c1, c2 = st.columns(2)
        P = c1.slider("Price the day before (₹)", 50, 500, 250, 10, key="v_p")
        D = c2.slider("Dividend per share (₹)", 0, 40, 10, 1, key="v_d")
        svg(vis_price_drop(P, D))
    elif i == 2:
        svg(vis_pockets())
        c1, c2, c3 = st.columns(3)
        n = c1.number_input("Shares you own", 10, 10000, 100, 10, key="v_n")
        P = c2.number_input("Share price (₹)", 1.0, 5000.0, 50.0, 1.0, key="v_pp")
        want = c3.number_input("Cash you want (₹)", 0.0, 100000.0, 200.0, 50.0, key="v_w")
        sell = want / P
        sticky(f"No dividend? Sell <b>{sell:,.2f} shares</b> at {rs(P)}. You keep {n - sell:,.2f} shares worth {rs((n - sell) * P)} "
               f"+ {rs(want)} cash = <b>{rs(n * P)}</b>, the same as before.", "grn")
    elif i == 3:
        svg(vis_buyback())
        st.caption("Chill Chai: shop ₹80 + spare cash ₹20 = ₹100, 10 shares at ₹10. It spends ₹20 buying back 2 shares.")
    elif i == 4:
        c1, c2, c3 = st.columns(3)
        X = c1.number_input("Cash you receive (₹)", 1000.0, 1e7, 10000.0, 1000.0, key="v_x")
        slab = c2.slider("Your slab rate (%)", 0, 30, 30, 5, key="v_slab")
        costf = c3.slider("Your cost as % of buyback price", 0, 100, 60, 5, key="v_cost")
        cg = st.radio("Capital gains rate on the buyback", ["12.5% (long-term, held > 1 year)", "20% (short-term)"], horizontal=True, key="v_cg")
        tcg = 0.125 if cg.startswith("12.5") else 0.20
        div_tax = X * slab / 100
        bb_tax = X * (1 - costf / 100) * tcg
        old_tax = X * slab / 100
        f = go.Figure(go.Bar(x=["Dividend", "Buyback: Oct 2024–Mar 2026", "Buyback: from 1 Apr 2026"], y=[div_tax, old_tax, bb_tax],
                             marker_color=[RED, GREY, GRN], text=[rs(div_tax, 0), rs(old_tax, 0) + "*", rs(bb_tax, 0)], textposition="outside"))
        f.update_layout(height=290, template="simple_white", yaxis_title="Tax you pay (₹)", font=dict(size=14), margin=dict(t=20, b=30))
        st.plotly_chart(f, width="stretch", key="f_tax")
        st.caption("* Oct 2024–Mar 2026: the whole amount was taxed as a dividend; your cost became a capital loss you could set off later. "
                   "Ignores cess, surcharge, the ₹1.25 lakh LTCG exemption and the promoters' extra tax.")
    elif i == 5:
        st.markdown("**Coal India: EPS jumps around, DPS barely moves**")
        st.plotly_chart(fig_coal(), width="stretch", key="f_coal")
        st.caption("Coal India EPS and DPS, FY22–FY26 (INDmoney, Oct 2026; company filings).")
    elif i == 6:
        svg(vis_agency())
    elif i == 7:
        svg(vis_bird())
    else:
        svg(vis_lifecycle())
        st.plotly_chart(fig_growth(), width="stretch", key="f_gr")
        st.caption("E1 = ₹10, Ke = 12%. Retaining helps only on the green line.")


def bridge_card():
    with st.expander("0 · From capital structure to payout: the same MM logic", expanded=True):
        sticky("Last class: <b>how to fund</b> the firm (debt or equity). Today: <b>how to return cash</b> (dividend, buyback or keep). "
               "Miller and Modigliani answered both the same way: in a perfect market, <b>the packaging doesn't change the value</b>. "
               "Value comes from the firm's <b>assets</b>.", "yel", big=True)
        trail([("⚖️ <b>Capital structure (1958)</b><br>Debt only changes <b>who</b> gets the coins (Byaaj Bhai or Lata), not <b>how many</b> the shop earns.", "blue"),
               ("💸 <b>Payout (1961)</b><br>A dividend only moves cash from the firm to the owner's pocket. Shirt pocket to trouser pocket.", "grn"),
               ("🧾 <b>Then add tax</b><br>Capital structure: <b>corporate</b> tax makes debt valuable. Payout: <b>personal</b> tax makes the route matter.", "pink")])
        st.markdown("""
| | Capital structure: MM 1958 and 1963 | Payout policy: MM 1961 |
|---|---|---|
| **Question** | Debt or equity? | Dividend, buyback or keep? |
| **No tax: value** | MM I: V(levered) = V(unlevered) | Payout is irrelevant: P(cum) = P(ex) + DPS |
| **No tax: owners' return** | MM II: Ke = Ku + (Ku − Kd) × D/E (risk rises, so Ke rises) | Ke = Rf + β × MRP, unchanged by payout (business risk is the same) |
| **Do-it-yourself** | Homemade leverage: borrow on your own | Homemade dividend: sell a few shares |
| **Add tax** | **Corporate** tax: V(levered) = V(unlevered) + t × D | **Personal** tax: dividends at slab rate; buybacks (2026) on the gain only |
| **Add tax: owners' return** | MM II: Ke = Ku + (Ku − Kd)(1 − t) × D/E | Clienteles: high-slab owners prefer buybacks |
| **Real world adds** | Distress costs, so trade-off theory; signals; agency | Signals (smoothing); agency (free cash flow) |
| **In the coin game** | Round 1 no tax, Round 2 Tax-a-lot Uncle, Round 3 Vakil Uncle | Rounds 1–2 no tax, Round 3 Tax-a-lot Uncle, Bazaar Bua, Shauk Sahab |
""")
        sticky("🔗 <b>Where the two meet:</b> paying cash out shrinks equity while the debt stays the same, so it <b>raises D/V</b> for a firm with debt. "
               "A big buyback funded with a loan is a capital structure decision and a payout decision at once.", "org")
        st.latex(r"\text{Both: } \text{Value} = \text{PV of the cash the assets produce}\;\;\text{(funding and payout only split it)}")


TRY = [
    dict(q="**Kaveri Textiles** has EPS of **₹32**, pays a DPS of **₹8**, and its share trades at **₹400**.\n\n"
           "(a) Payout ratio? (b) Retention ratio b? (c) Dividend yield?",
         chk=("(a) Payout ratio (%)", 25, 0.01),
         steps=["Payout ratio = DPS ÷ EPS = 8 ÷ 32 = **25%**.",
                "b = 1 − payout = 1 − 25% = **75%**: three-quarters of profit stays in the firm.",
                "Dividend yield = DPS ÷ price = 8 ÷ 400 = **2%**. Yield uses the <b>price</b>; payout uses <b>EPS</b>."]),
    dict(q="A share trades at **₹640** on the last cum-dividend day. The dividend is **₹12**. You own **50 shares**. No taxes.\n\n"
           "(a) Expected ex-dividend price? (b) Your wealth before and after?",
         chk=("(a) Ex-dividend price (₹)", 628, 0.01),
         steps=["P(ex) = P(cum) − DPS = 640 − 12 = **₹628**.",
                "Before: 50 × ₹640 = **₹32,000**.",
                "After: 50 × ₹628 + 50 × ₹12 = ₹31,400 + ₹600 = **₹32,000**. The cake left the shop and landed in your hand."]),
    dict(q="You own **300 shares** priced at **₹150**. The firm pays no dividend, but you need **₹4,500** this year.\n\n"
           "(a) How many shares must you sell? (b) Show that your wealth doesn't change.",
         chk=("(a) Shares to sell", 30, 0.01),
         steps=["Shares to sell = cash wanted ÷ price = 4,500 ÷ 150 = **30 shares**.",
                "Before: 300 × ₹150 = **₹45,000**.",
                "After: 270 × ₹150 + ₹4,500 = ₹40,500 + ₹4,500 = **₹45,000**. You made your own dividend: that's why MM says payout can't change wealth."]),
    dict(q="A firm is worth **₹8,000 crore**, including **₹1,600 crore** of idle cash. It has **80 crore shares** and earns **₹720 crore** a year. "
           "It spends the ₹1,600 crore on a buyback at the market price.\n\n(a) Shares bought? (b) Price after? (c) EPS and P/E before and after?",
         chk=("(c) EPS after the buyback (₹)", 11.25, 0.01),
         steps=["Price = 8,000 ÷ 80 = **₹100**. Shares bought = 1,600 ÷ 100 = **16 crore**.",
                "Price after = (8,000 − 1,600) ÷ (80 − 16) = 6,400 ÷ 64 = **₹100**: unchanged.",
                "EPS before = 720 ÷ 80 = **₹9**. After = 720 ÷ 64 = **₹11.25** (+25%).",
                "P/E before = 100 ÷ 9 = **11.11**. After = 100 ÷ 11.25 = **8.89**. EPS up, P/E down, price unchanged: no value created."]),
    dict(q="You're in the **30% slab** and hold **500 shares** bought at **₹200** over a year ago. The price is **₹300**. "
           "The firm returns ₹7,500 to you as either (a) a **₹15 dividend** or (b) a **buyback at ₹300** in which you tender **25 shares**. "
           "Rules from 1 April 2026; ignore cess, surcharge and the LTCG exemption.",
         chk=("(b) Tax on the buyback (₹)", 312.5, 0.5),
         steps=["Cash either way: 500 × ₹15 = ₹7,500, or 25 × ₹300 = ₹7,500.",
                "(a) Dividend tax = 7,500 × 30% = **₹2,250**: every rupee is taxed.",
                "(b) Gain = 25 × (300 − 200) = ₹2,500. LTCG at 12.5% = **₹312.50**: only the gain is taxed.",
                "The buyback saves **₹1,937.50**. High-slab owners are a buyback clientele."]),
    dict(q="A firm targets a payout of **60%** with a speed of adjustment of **0.25**. Last year's DPS was **₹10**. This year's EPS is **₹30**.\n\n"
           "What DPS does Lintner's model predict?",
         chk=("DPS this year (₹)", 12, 0.01),
         steps=["Target DPS = 60% × 30 = **₹18**.",
                "Gap = 18 − 10 = ₹8. Step = 0.25 × 8 = **₹2**.",
                "New DPS = 10 + 2 = **₹12**. The firm moves only a quarter of the way: it raises only what it can keep paying."]),
    dict(q="A firm holds **₹1,000 crore** of spare cash. The CEO wants to spend it on a new venture that will earn **₹90 crore a year forever**. "
           "Owners require **Ke = 12%**.\n\n(a) What is the venture worth? (b) Its NPV? (c) Keep the cash or pay it out?",
         chk=("(b) NPV (₹ crore)", -250, 0.5),
         steps=["Return on the venture = 90 ÷ 1,000 = **9%**, below Ke of 12%.",
                "Value = 90 ÷ 0.12 = **₹750 crore** (a perpetuity).",
                "NPV = 750 − 1,000 = **−₹250 crore**. The empire grows, the owners lose ₹250 crore.",
                "Pay it out (dividend or buyback). This is Jensen's free cash flow problem: a regular payout keeps managers honest."]),
    dict(q="Two firms have the same business, with **β = 1.1**. Firm A pays out **20%**, Firm B pays out **80%**. "
           "Rf = **7%**, MRP = **6%**.\n\n(a) Ke for each? (b) Does B's higher dividend make it safer?",
         chk=("(a) Ke for Firm B (%)", 13.6, 0.01),
         steps=["Ke = Rf + β × MRP = 7% + 1.1 × 6% = **13.6%**.",
                "Payout isn't in the formula: both firms have **Ke = 13.6%**.",
                "B's owner who reinvests her dividend in B's shares holds exactly the same risk as A's owner. "
                "The bird went back into the same bush: only the business sets the risk."]),
    dict(q="E1 = **₹15**, Ke = **15%**, and the firm keeps **60%** of profit. Find P0 and PVGO if the ROE on retained profit is "
           "(a) **20%** and (b) **10%**. Retain or pay?",
         chk=("(a) P0 when ROE = 20% (₹)", 200, 0.05),
         steps=["D1 = 15 × (1 − 0.6) = **₹6**. No-growth value = E1 ÷ Ke = 15 ÷ 0.15 = **₹100**.",
                "(a) g = 0.6 × 20% = 12%. P0 = 6 ÷ (0.15 − 0.12) = **₹200**. PVGO = **+₹100**: retain.",
                "(b) g = 0.6 × 10% = 6%. P0 = 6 ÷ (0.15 − 0.06) = **₹66.67**. PVGO = **−₹33.33**: pay out.",
                "Same retention, opposite verdicts. What matters is ROE versus Ke, not growth itself."]),
]


def try_it(i):
    t = TRY[i]
    st.markdown("---")
    st.markdown("#### ✏️ Try it")
    sticky_md(t["q"], "org")
    lab, ans, tol = t["chk"]
    checker(f"ck{i}", lab, ans, tol)
    stepper(f"cs{i}", t["steps"])


def concepts_tab():
    pin("Payout policy on one pin board")
    sticky("Payout policy decides <b>how</b> cash comes back to owners. Value comes from <b>what the firm invests in</b>. "
           "Taxes, signals and managers are why the 'how' still matters.", "org", big=True)
    sticky("🪙 Some notes borrow characters from the <b>coin game</b> (next tab): <b>Chill Chai</b> is the no-loan tea shop from the "
           "capital structure class. It now has ₹20 of spare cash. <b>Shanti</b> wants cash; <b>Santosh</b> wants to stay invested.", "grn")
    with st.expander("🔤 The symbols on this board (open me first)", expanded=False):
        G = [("DPS, EPS", "Dividend per share; earnings per share.", "yel"),
             ("Payout ratio", "DPS ÷ EPS: the share of profit paid as dividend.", "org"),
             ("b", "Retention ratio = 1 − payout ratio: the share of profit kept.", "blue"),
             ("Dividend yield", "DPS ÷ share price.", "grn"),
             ("P(cum), P(ex)", "Price with the dividend still attached (cum); price once it's gone (ex).", "pink"),
             ("ROE, Ke", "Return the firm earns on equity it keeps; return owners require. Ke = Rf + β × MRP.", "yel"),
             ("g", "Growth from retained profit: g = b × ROE.", "blue"),
             ("PVGO", "Present value of growth opportunities = P0 − E1 ÷ Ke.", "org"),
             ("SOA", "Speed of adjustment in Lintner's model: how fast DPS moves to its target.", "grn")]
        gc = st.columns(3)
        for k, (sym, txt, col) in enumerate(G):
            with gc[k % 3]:
                sticky(f"<b style='font-size:1.4rem'>{sym}</b><br>{txt}", col)
    bridge_card()
    for i, c in enumerate(CONCEPTS):
        with st.expander(c["t"], expanded=False):
            sticky(c["plain"], "yel", big=True)
            left, right = st.columns([1.25, 1])
            with left:
                concept_visual(i)
            with right:
                sticky(c["analogy"], "pink")
                sticky("🇮🇳 " + c["india"], "grn")
                sticky("⚠️ " + c["trap"], "blue")
            for L in c["latex"]:
                st.latex(L)
            try_it(i)
    pin("Formula cheat sheet")
    st.markdown(CHEAT)


CHEAT = """
| Idea | Formula |
|---|---|
| Payout ratio | DPS ÷ EPS |
| Retention ratio | b = 1 − payout ratio |
| Dividend yield | DPS ÷ P |
| Ex-dividend price (no tax) | P(ex) = P(cum) − DPS |
| Homemade dividend | Shares to sell = cash wanted ÷ P |
| Price after a buyback at P | (V − cash) ÷ (N − n) = P |
| EPS after a buyback | Earnings ÷ (N − n) |
| Growth from retention | g = b × ROE |
| Dividend growth model | P0 = D1 ÷ (Ke − g) = E1 × (1 − b) ÷ (Ke − b × ROE) |
| Growth opportunities | PVGO = P0 − E1 ÷ Ke |
| Lintner smoothing | ΔDPS = SOA × (target payout × EPS − last DPS) |
| Cost of equity (CAPM) | Ke = Rf + β × MRP |
"""


# ================================================================== coin game
CAST = [("☕ Chill Chai", "The no-loan tea shop. Shop worth ₹80 + ₹20 spare cash in the gullak. 10 shares.", "org"),
        ("🙋‍♀️ Shanti", "Owns 5 shares. Needs ₹10 cash this year for her daughter's college fees.", "grn"),
        ("🧘 Santosh", "Owns 5 shares. 'Don't give me cash, I'll only spend it.'", "yel"),
        ("🧾 Tax-a-lot Uncle", "The taxman (Round 3). Taxes dividends and gains differently.", "blue"),
        ("📣 Bazaar Bua", "The market (Round 3). Reads every move as a message.", "pink"),
        ("🎩 Shauk Sahab", "The hired manager (Round 3). Loves shiny projects.", "pink")]

SHOP, CASH, N0, EARN = 80.0, 20.0, 10, 16.0  # shop value, spare cash, shares, yearly profit (20% on the shop)
P0 = (SHOP + CASH) / N0


def wealth_svg(rows, title, sub):
    """rows: list of (name, share value, cash, tax). Stacked bars."""
    W, H, base = 600, 300, 240
    sc = 2.8
    out = [f"<svg viewBox='0 0 {W} {H}' xmlns='http://www.w3.org/2000/svg' font-family='Arial'>",
           f"<rect x='2' y='2' width='{W - 4}' height='{H - 4}' rx='16' fill='#FFFDF5' stroke='#8D5524' stroke-width='3'/>",
           f"<text x='20' y='32' font-size='20' font-weight='bold' fill='#213F9A'>{title}</text>",
           f"<text x='20' y='54' font-size='14' fill='#5B6075'>{sub}</text>"]
    n = len(rows)
    colw = (W - 40) / n
    for i, (nm, sv, cash, tax) in enumerate(rows):
        x = 20 + i * colw + colw / 2 - 45
        y = base
        for v, fill, lab in ((sv, "#FFF59D", "shares"), (cash, "#A5D6A7", "cash"), (-tax, "#EF9A9A", "tax")):
            if abs(v) < 1e-9:
                continue
            h = abs(v) * sc
            if v > 0:
                y -= h
                out.append(f"<rect x='{x:.0f}' y='{y:.0f}' width='90' height='{h:.0f}' fill='{fill}' stroke='#7a5c00' stroke-width='1.5'/>")
                if h > 16:
                    out.append(f"<text x='{x + 45:.0f}' y='{y + h / 2 + 5:.0f}' text-anchor='middle' font-size='13' fill='#3a2a00'>{lab} {rs(v)}</text>")
            else:
                out.append(f"<rect x='{x:.0f}' y='{y:.0f}' width='90' height='{h:.0f}' fill='{fill}' stroke='#B23A48' stroke-width='1.5' stroke-dasharray='4 3'/>")
                out.append(f"<text x='{x + 96:.0f}' y='{y + h / 2 + 5:.0f}' text-anchor='start' font-size='13' font-weight='bold' fill='#B23A48'>tax −{rs(tax)}</text>")
        tot = sv + cash - tax
        out.append(f"<text x='{x + 45:.0f}' y='{y - 8:.0f}' text-anchor='middle' font-size='17' font-weight='bold' fill='#213F9A'>{rs(tot)}</text>"
                   f"<text x='{x + 45:.0f}' y='{base + 24}' text-anchor='middle' font-size='15' font-weight='bold' fill='#33384D'>{nm}</text>")
    out.append(f"<line x1='20' y1='{base}' x2='{W - 20}' y2='{base}' stroke='#8D5524' stroke-width='2'/></svg>")
    return "".join(out)


def shop_card(shares, price, cash, shop=SHOP, note=""):
    eps = EARN / shares
    return (f"☕ <b>Chill Chai now</b><br>Shop {rs(shop)} + gullak {rs(cash)} = <b>{rs(shop + cash)}</b><br>"
            f"Shares: <b>{shares:g}</b> · Price: <b>{rs(price)}</b><br>EPS = {rs(EARN)} ÷ {shares:g} = <b>{rs(eps)}</b> · P/E = <b>{price / eps:.2f}</b>"
            + (f"<br>{note}" if note else ""))


def round1(policy):
    if policy == "Keep the cash":
        price = P0
        # Shanti sells 1 share to a new investor; Santosh does nothing
        rows = [("Shanti", 4 * price, 10, 0), ("Santosh", 5 * price, 0, 0)]
        story = ("Chill Chai keeps the ₹20. The price stays <b>₹10</b>. Shanti needs ₹10, so she <b>sells 1 share</b> at ₹10: "
                 "a homemade dividend. Santosh does nothing.")
        return rows, shop_card(10, price, CASH), story
    price = P0 - 2
    rows = [("Shanti", 5 * price, 10, 0), ("Santosh", 6.25 * price, 0, 0)]
    story = ("Chill Chai pays <b>₹2 a share</b> (₹20 in all). The gullak is empty, so the price falls to <b>₹8</b>. "
             "Shanti keeps her ₹10. Santosh doesn't want cash, so he <b>buys 1.25 shares</b> at ₹8 with his ₹10.")
    return rows, shop_card(10, price, 0), story


def round2(policy):
    if policy == "Dividend: ₹2 a share":
        rows = [("Shanti", 5 * 8, 10, 0), ("Santosh", 5 * 8, 10, 0)]
        story = "₹2 a share to everyone. Price falls to <b>₹8</b>. Each owner has 5 shares × ₹8 + ₹10 cash."
        return rows, shop_card(10, 8, 0), story, ("5 of 10", "5 of 10")
    rows = [("Shanti", 3 * 10, 20, 0), ("Santosh", 5 * 10, 0, 0)]
    story = ("Chill Chai buys back <b>2 shares at ₹10</b>. Shanti sells 2 (she needs cash); Santosh sells none. "
             "8 shares remain, the shop is worth ₹80, so the price is <b>₹80 ÷ 8 = ₹10</b>: unchanged.")
    return rows, shop_card(8, 10, 0), story, ("3 of 8 (37.5%)", "5 of 8 (62.5%)")


def round3_tax(policy, slab_sh, slab_sa, regime, cost=6.0):
    if policy == "Dividend: ₹2 a share":
        rows = [("Shanti", 40, 10, 10 * slab_sh), ("Santosh", 40, 10, 10 * slab_sa)]
        story = (f"Each gets ₹10 of dividend, taxed at their slab: Shanti {slab_sh:.0%} → <b>{rs(10 * slab_sh)}</b>, "
                 f"Santosh {slab_sa:.0%} → <b>{rs(10 * slab_sa)}</b>.")
        return rows, story
    gain = 2 * (10 - cost)
    if regime.startswith("From 1 Apr 2026"):
        tax = gain * 0.125
        story = (f"Shanti sells 2 shares at ₹10 (cost ₹{cost:g} each). Only the <b>gain</b> is taxed: 2 × (₹10 − ₹{cost:g}) = ₹{gain:g}, "
                 f"at 12.5% long-term = <b>{rs(tax)}</b>. Santosh sold nothing, so he pays <b>nothing</b> now.")
    elif regime.startswith("Oct 2024"):
        tax = 20 * slab_sh
        story = (f"Shanti's whole ₹20 is taxed as a dividend at {slab_sh:.0%} = <b>{rs(tax)}</b>. Her cost (2 × ₹{cost:g} = ₹{2 * cost:g}) "
                 "becomes a capital loss she can only use against other gains.")
    else:
        tax = 0
        story = ("Chill Chai paid the buyback tax itself (about 23% on the amount above the issue price), so Shanti pays nothing. "
                 "That tax came out of the gullak, i.e. out of all owners' pockets. Shown here as zero for Shanti.")
    rows = [("Shanti", 30, 20, tax), ("Santosh", 50, 0, 0)]
    return rows, story


def mm_says(rnd):
    if rnd.startswith("Round 1"):
        pin("What MM theory says: dividend irrelevance (Miller–Modigliani, 1961)")
        sticky("MM assume a perfect market: <b>no tax, no costs of trading, everyone knows what managers know</b>, and the firm's "
               "investment plan is fixed. Round 1 is that world.", "yel", big=True)
        st.latex(r"P_{\text{ex}} = P_{\text{cum}} - \text{DPS} \;\Rightarrow\; 10 - 2 = 8")
        trail([("💵 <b>Theory:</b> a dividend lowers the price by exactly the dividend.<br><b>Coins:</b> ₹10 → ₹8, and each owner holds ₹2 a share in cash.", "grn"),
               ("👖 <b>Theory:</b> wealth = shares × P(ex) + cash = shares × P(cum).<br><b>Coins:</b> Shanti 5 × ₹8 + ₹10 = ₹50 = 5 × ₹10.", "blue"),
               ("🏠 <b>Homemade dividend:</b> if the firm pays nothing, Shanti sells 1 share at ₹10. If it pays and Santosh doesn't want it, he buys 1.25 shares at ₹8.", "pink")])
        st.latex(r"\text{Wealth}_{\text{Shanti}} = 4 \times 10 + 10 = 5 \times 8 + 10 = 50")
        sticky("<b>So what MM says:</b> investors can build any payout they like for themselves, so they won't pay extra for a firm that "
               "does it for them. Payout policy is <b>irrelevant</b> to value. Only the investment plan matters.", "org")
    elif rnd.startswith("Round 2"):
        pin("What MM theory says: a buyback is a dividend in disguise")
        sticky("Same perfect market. The cash leaves the firm either way; only <b>who</b> receives it changes.", "yel", big=True)
        st.latex(r"P_{\text{after}} = \dfrac{V - \text{Cash}}{N - n} = \dfrac{100 - 20}{10 - 2} = \dfrac{80}{8} = 10")
        trail([("🔁 <b>Theory:</b> buying back at the fair price leaves the price unchanged.<br><b>Coins:</b> still ₹10 a share.", "grn"),
               ("📈 <b>EPS illusion:</b> EPS = 16 ÷ 8 = ₹2.00, up from ₹1.60 (+25%). P/E falls from 6.25 to 5. Price: unchanged.", "blue"),
               ("⚖️ <b>Dividend vs buyback:</b> both leave each owner with ₹50. The buyback also changes <b>who owns</b> what: Santosh goes from 50% to 62.5%.", "pink")])
        st.latex(r"\text{EPS: } \tfrac{16}{10} = 1.60 \;\rightarrow\; \tfrac{16}{8} = 2.00 \qquad \text{P/E: } \tfrac{10}{1.60} = 6.25 \;\rightarrow\; \tfrac{10}{2.00} = 5")
        sticky("<b>Why P/E falls:</b> the ₹20 of cash had value but earned nothing. Pay it out and what's left is the shop alone: "
               "₹80 of value on ₹16 of profit, a P/E of 5. Nothing was created. "
               "<b>A buyback at a fair price is a dividend paid only to those who want cash.</b>", "org")
    else:
        pin("What MM theory says: relax the assumptions")
        sticky("MM's result rests on assumptions. Break one, and payout policy starts to matter. Round 3 breaks three.", "yel", big=True)
        trail([("🧾 <b>Taxes</b><br>Dividends taxed on every rupee at the slab rate; buybacks (2026) only on the gain, and only for sellers. "
                "High-slab owners prefer buybacks; low-slab owners mind less. <b>Clienteles.</b>", "blue"),
               ("📣 <b>Information</b><br>Managers know more. Bazaar Bua reads a cut as bad news and a steady raise as confidence. "
                "So firms <b>smooth</b> (Lintner).", "pink"),
               ("🎩 <b>Agency</b><br>Cash left in the gullak tempts the manager. Keeping it creates value only if the project earns more than Ke. "
                "Payouts <b>discipline</b> managers (Jensen).", "grn")])
        st.latex(r"\text{Keep the cash only if } \text{NPV} > 0 \;\iff\; \text{ROE} > \text{Ke}")
        sticky("<b>So what theory says now:</b> fund every positive-NPV project first, return the rest, prefer the tax-cheaper route for your "
               "owners, and don't promise a dividend you can't keep paying.", "org")


def coin_tab():
    pin("The coin game, part 2: Chill Chai has spare cash")
    sticky("Remember the two tea shops? <b>Chill Chai</b> (no loan) had a good year. The shop is worth ₹80 and there's <b>₹20 of spare cash</b> "
           "in the gullak. 10 shares at ₹10. What should it do with the ₹20?", "org", big=True)
    cc = st.columns(3)
    for i, (n, d, col) in enumerate(CAST):
        with cc[i % 3]:
            sticky(f"<b>{n}</b><br>{d}", col)

    rnd = st.radio("Choose a round", ["Round 1 · Pay or keep?", "Round 2 · Dividend or buyback?", "Round 3 · The real world"],
                   horizontal=True, key="cg_round")

    if rnd.startswith("Round 1"):
        sticky("<b>Round 1.</b> No tax, everyone knows everything. Chill Chai can <b>pay ₹2 a share</b> or <b>keep the ₹20</b>. "
               "Shanti needs ₹10 cash; Santosh wants none.", "yel", big=True)
        pick = st.radio("✍️ Predict first: if Chill Chai pays the dividend, is Shanti richer?", ["Richer", "Same", "Poorer"], index=None,
                        horizontal=True, key="cg_p1")
        pol = st.radio("Chill Chai decides:", ["Pay ₹2 a share", "Keep the cash"], horizontal=True, key="cg_pol1")
        rows, card, story = round1(pol)
        a, b = st.columns([1.5, 1])
        with a:
            svg(wealth_svg(rows, "Each owner's wealth", "yellow = shares at today's price · green = cash in hand"))
        with b:
            sticky(card, "org")
            sticky(story, "blue")
        if pick is not None:
            (st.success if pick == "Same" else st.error)("The coins say: **Same**. ₹50 either way.")
        st.markdown("**Side by side**")
        t = []
        for p_ in ["Pay ₹2 a share", "Keep the cash"]:
            r_, _, _ = round1(p_)
            t.append({"Policy": p_, "Price": rs(8 if p_.startswith("Pay") else 10), "Shanti: shares + cash": f"{rs(r_[0][1])} + {rs(r_[0][2])}",
                      "Shanti total": rs(r_[0][1] + r_[0][2]), "Santosh total": rs(r_[1][1] + r_[1][2])})
        st.dataframe(pd.DataFrame(t), hide_index=True, width="stretch")
        pin("What the coins showed")
        trail([("💵 The price dropped by exactly the dividend: ₹10 → ₹8.", "yel"),
               ("🙋‍♀️ Shanti got her ₹10 either way: from the firm, or by selling one share.", "grn"),
               ("🧘 Santosh stayed fully invested either way: by doing nothing, or by reinvesting.", "pink")])
        mm_says(rnd)

    elif rnd.startswith("Round 2"):
        sticky("<b>Round 2.</b> Still no tax. Chill Chai will return the ₹20 for sure. Dividend of ₹2 a share, or <b>buy back 2 shares at ₹10</b>?",
               "yel", big=True)
        pick = st.radio("✍️ Predict first: after the buyback, the share price is…", ["₹8", "₹10", "₹12.50"], index=None,
                        horizontal=True, key="cg_p2")
        pol = st.radio("Chill Chai decides:", ["Dividend: ₹2 a share", "Buyback: 2 shares at ₹10"], horizontal=True, key="cg_pol2")
        rows, card, story, own = round2(pol)
        a, b = st.columns([1.5, 1])
        with a:
            svg(wealth_svg(rows, "Each owner's wealth", "yellow = shares at today's price · green = cash in hand"))
            if pol.startswith("Buyback"):
                svg(vis_buyback())
        with b:
            sticky(card, "org")
            sticky(story, "blue")
            sticky(f"👥 Ownership: Shanti {own[0]}, Santosh {own[1]}.", "grn")
        if pick is not None:
            (st.success if pick == "₹10" else st.error)("The coins say: **₹10**. ₹80 shop ÷ 8 shares.")
        st.markdown("**Side by side**")
        st.dataframe(pd.DataFrame([
            {"": "Before", "Shares": 10, "Price": "₹10", "EPS": "₹1.60", "P/E": 6.25, "Shanti": "₹50", "Santosh": "₹50"},
            {"": "Dividend ₹2", "Shares": 10, "Price": "₹8", "EPS": "₹1.60", "P/E": 5.0, "Shanti": "₹40 + ₹10", "Santosh": "₹40 + ₹10"},
            {"": "Buyback 2 at ₹10", "Shares": 8, "Price": "₹10", "EPS": "₹2.00", "P/E": 5.0, "Shanti": "₹30 + ₹20", "Santosh": "₹50 + ₹0"},
        ]), hide_index=True, width="stretch")
        pin("What the coins showed")
        trail([("🔁 The buyback left the price at ₹10. The dividend took it to ₹8. Wealth: ₹50 each, every time.", "yel"),
               ("📈 EPS rose 25% after the buyback, yet nobody got richer. P/E fell to 5, the same as after the dividend.", "grn"),
               ("🎯 The buyback let <b>each owner choose</b>: Shanti took cash, Santosh stayed in. A dividend forces cash on both.", "pink")])
        mm_says(rnd)

    else:
        sticky("<b>Round 3.</b> Three visitors arrive and break MM's perfect world. Pick one.", "yel", big=True)
        v = st.radio("Who arrives?", ["🧾 Tax-a-lot Uncle (taxes)", "📣 Bazaar Bua (signals)", "🎩 Shauk Sahab (agency)"], horizontal=True, key="cg_v")
        if v.startswith("🧾"):
            c1, c2, c3 = st.columns(3)
            slab_sh = c1.slider("Shanti's slab rate (%)", 0, 30, 30, 5, key="cg_s1") / 100
            slab_sa = c2.slider("Santosh's slab rate (%)", 0, 30, 5, 5, key="cg_s2") / 100
            regime = c3.selectbox("Buyback tax rules", ["From 1 Apr 2026: capital gains", "Oct 2024 – Mar 2026: taxed as dividend",
                                                        "Before Oct 2024: company paid"], key="cg_reg")
            pick = st.radio("✍️ Predict first: under the 2026 rules, which route leaves Shanti richer after tax?",
                            ["Dividend", "Buyback", "Same"], index=None, horizontal=True, key="cg_p3")
            pol = st.radio("Chill Chai decides:", ["Dividend: ₹2 a share", "Buyback: 2 shares at ₹10"], horizontal=True, key="cg_pol3")
            rows, story = round3_tax(pol, slab_sh, slab_sa, regime)
            a, b = st.columns([1.5, 1])
            with a:
                svg(wealth_svg(rows, "Each owner's wealth after tax", "red dashed = tax paid to Tax-a-lot Uncle"))
            with b:
                sticky(story, "blue")
                sticky("Assumes Shanti bought at ₹6 a share more than a year ago, and Chill Chai is listed. Ignores cess, surcharge "
                       "and the ₹1.25 lakh LTCG exemption.", "grn")
            if pick is not None:
                (st.success if pick == "Buyback" else st.error)("The coins say: **Buyback**. Only her ₹8 gain is taxed, at 12.5%.")
            t = []
            for p_ in ["Dividend: ₹2 a share", "Buyback: 2 shares at ₹10"]:
                r_, _ = round3_tax(p_, slab_sh, slab_sa, regime)
                t.append({"Route": p_, "Shanti tax": rs(r_[0][3]), "Shanti after tax": rs(r_[0][1] + r_[0][2] - r_[0][3]),
                          "Santosh tax": rs(r_[1][3]), "Santosh after tax": rs(r_[1][1] + r_[1][2] - r_[1][3])})
            st.markdown(f"**Side by side** ({regime})")
            st.dataframe(pd.DataFrame(t), hide_index=True, width="stretch")
            pin("What the coins showed")
            trail([("🧾 With tax, the route matters: same pre-tax ₹50, different after-tax wealth.", "yel"),
                   ("👵 Low-slab owners (like Santosh at 5%) barely mind dividends; high-slab owners prefer buybacks. That's a <b>clientele</b>.", "grn"),
                   ("📅 Change the rules dropdown: India's answer flipped three times between 2024 and 2026.", "pink")])
        elif v.startswith("📣"):
            sticky("Chill Chai has paid <b>₹2 a share every year for five years</b>. Bazaar Bua expects ₹2 again. "
                   "This year profit dipped a little. What does the shop announce?", "pink", big=True)
            pick = st.radio("✍️ Predict first: if Chill Chai cuts to ₹1, the price falls by…", ["₹1 (just the dividend)", "More than ₹1", "Less than ₹1"],
                            index=None, horizontal=True, key="cg_p4")
            pol = st.radio("Chill Chai announces:", ["Keep ₹2 (steady)", "Cut to ₹1", "Raise to ₹3 (and keep it there)", "₹2 + a one-off special ₹1"],
                           horizontal=True, key="cg_pol4")
            # illustrative market reaction: change in value of the shop as Bazaar Bua reads the news
            react = {"Keep ₹2 (steady)": 0.0, "Cut to ₹1": -0.12, "Raise to ₹3 (and keep it there)": 0.06, "₹2 + a one-off special ₹1": 0.01}[pol]
            dps = {"Keep ₹2 (steady)": 2, "Cut to ₹1": 1, "Raise to ₹3 (and keep it there)": 3, "₹2 + a one-off special ₹1": 3}[pol]
            mm_price = P0 - dps
            new_shop = SHOP * (1 + react)
            real_price = (new_shop + CASH - dps * N0) / N0
            k = st.columns(3)
            k[0].metric("Dividend per share", rs(dps))
            k[1].metric("Price after, MM world", rs(mm_price))
            k[2].metric("Price after, Bazaar Bua's world", rs(real_price), delta=f"{real_price - mm_price:+.2f} from the signal")
            msg = {"Keep ₹2 (steady)": "No surprise, no news. The price drops by just the ₹2 dividend.",
                   "Cut to ₹1": "Bazaar Bua: 'They never cut unless things are bad!' She marks the shop down 12%. The price falls much more than the ₹1 saved.",
                   "Raise to ₹3 (and keep it there)": "Bazaar Bua: 'They'd only promise ₹3 a year if they expect the profit to pay for it.' She marks the shop up 6%.",
                   "₹2 + a one-off special ₹1": "A special dividend is labelled as one-off: no promise about next year, so almost no signal."}[pol]
            sticky("📣 " + msg, "pink")
            st.caption("The market reactions (−12%, +6%, +1%) are illustrative, to show the direction of a signal. They are not estimates.")
            if pick is not None:
                (st.success if pick.startswith("More") else st.error)("The coins say: **more than ₹1**. The cut is read as bad news about the shop itself.")
            pin("What the coins showed")
            trail([("📣 In MM's world only the cash moves the price. In Bazaar Bua's world the <b>message</b> moves it too.", "yel"),
                   ("🪜 That's why managers <b>smooth</b>: they raise only what they can keep paying, and cut only as a last resort (Lintner).", "grn"),
                   ("🎁 Special dividends and buybacks are the flexible routes: they return cash <b>without a promise</b>.", "blue")])
        else:
            sticky("Shauk Sahab, the hired manager, has a plan for the ₹20: a <b>Chai Lounge</b> with fancy chairs. "
                   "The owners can't watch him every day.", "pink", big=True)
            pick = st.radio("✍️ Predict first: when does keeping the ₹20 make Shanti and Santosh richer?",
                            ["Always: more investment means growth", "Only if the project is worth more than ₹20", "Never"],
                            index=None, horizontal=True, key="cg_p5")
            pol = st.radio("What happens to the ₹20?", ["Pay it out", "Chai Lounge (worth ₹14 once built)", "New branch (worth ₹26 once built)"],
                           horizontal=True, key="cg_pol5")
            proj = {"Pay it out": None, "Chai Lounge (worth ₹14 once built)": 14.0, "New branch (worth ₹26 once built)": 26.0}[pol]
            if proj is None:
                rows = [("Shanti", 40, 10, 0), ("Santosh", 40, 10, 0)]
                note = "NPV of paying out = 0. Each owner: ₹50."
                price = 8.0
            else:
                price = (SHOP + proj) / N0
                rows = [("Shanti", 5 * price, 0, 0), ("Santosh", 5 * price, 0, 0)]
                note = f"NPV = {rs(proj)} − ₹20 = <b>{rs(proj - 20)}</b>. Price = (₹80 + {rs(proj)}) ÷ 10 = <b>{rs(price)}</b>."
            a, b = st.columns([1.5, 1])
            with a:
                svg(wealth_svg(rows, "Each owner's wealth", "yellow = shares at today's price · green = cash in hand"))
            with b:
                svg(vis_agency())
                sticky(note, "blue")
            if pick is not None:
                (st.success if pick.startswith("Only") else st.error)("The coins say: **only if the project is worth more than ₹20** (NPV > 0).")
            pin("What the coins showed")
            trail([("🪑 The Chai Lounge destroyed ₹6: each owner lost ₹3. Growth isn't value.", "yel"),
                   ("🏪 The new branch added ₹6: keeping cash is right when NPV > 0 (ROE > Ke).", "grn"),
                   ("🔒 A regular dividend takes the cash out of Shauk Sahab's reach. That's the <b>free cash flow</b> argument (Jensen).", "pink")])
        mm_says(rnd)


# ================================================================== AGM game (hands-on, teams vote)
ROLES = {
    "Shanti":       dict(icon="🙋‍♀️", who="Individual investor, 30% slab. Needs ₹20 cash this year.", tdiv=0.30, cost=6.0, tbb=0.125, cash=True, weight=15, perk=0),
    "Dadi-ji":      dict(icon="👵", who="Retired, income below the taxable limit (0% slab). Lives on the cash: needs ₹20 this year.", tdiv=0.0, cost=4.0, tbb=0.125, cash=True, weight=15, perk=0),
    "Seth Holdings": dict(icon="🏢", who="The promoter: a domestic company, 25% tax on dividends; buyback gains taxed at an effective 22%. Doesn't need cash.", tdiv=0.25, cost=1.0, tbb=0.22, cash=False, weight=40, perk=0),
    "Global Fund":  dict(icon="🌍", who="Foreign fund (FPI): 20% on dividends, 12.5% on long-term gains. Doesn't need cash.", tdiv=0.20, cost=8.0, tbb=0.125, cash=False, weight=20, perk=0),
    "Shauk Sahab":  dict(icon="🎩", who="The CEO, 30% slab, got his shares at ₹10. Scores +20 'empire points' if the Chai Lounge is built.", tdiv=0.30, cost=10.0, tbb=0.125, cash=False, weight=10, perk=20),
}
AGM_OPTS = {
    1: ["A · Dividend ₹2 a share", "B · Buyback 2 of every 10 shares at ₹10", "C · Keep the cash"],
    2: ["A · Dividend ₹2 a share", "B · Buyback 2 of every 10 shares at ₹10", "C · Keep the cash"],
    3: ["A · Keep paying ₹2 a share", "B · Buyback 2 of every 10 shares at ₹10", "C · Cut the dividend, keep the cash",
        "D · Cut the dividend, build the Chai Lounge"],
}
AGM_TEAMS = [f"Team {i + 1}: {r}" for i, r in enumerate(list(ROLES) * 2)]


def agm_payoff(role, opt, rnd, regime="2026"):
    """After-tax wealth for one block of 10 shares (₹), plus a working line."""
    R = ROLES[role]
    taxed = rnd > 1
    k = opt[0]
    if k == "A":
        tax = 20 * R["tdiv"] if taxed else 0.0
        return 100 - tax, f"10 × ₹8 + ₹20 cash − tax {rs(tax)} (₹20 × {R['tdiv']:.0%})" if taxed else "10 × ₹8 + ₹20 cash"
    if k == "B":
        if not taxed:
            tax, how = 0.0, "no tax"
        elif regime == "2026":
            tax = 2 * (10 - R["cost"]) * R["tbb"]; how = f"gain 2 × (₹10 − ₹{R['cost']:g}) × {R['tbb']:.1%}"
        else:
            tax = 20 * R["tdiv"]; how = f"whole ₹20 taxed as dividend × {R['tdiv']:.0%}"
        return 100 - tax, f"8 × ₹10 + ₹20 cash − tax {rs(tax)} ({how})"
    m = 0.88 if rnd == 3 else 1.0          # Bazaar Bua marks the shop down 12% when a regular dividend is cut
    proj = 20.0 if k == "C" else 14.0       # cash kept idle, or the Chai Lounge (costs ₹20, worth ₹14)
    price = (80 * m + proj) / 10
    tax, how = 0.0, ""
    if R["cash"]:
        gain = max(0.0, 2 * (price - R["cost"]))
        tax = gain * 0.125 if taxed else 0.0
        how = f"; sells 2 shares for cash, tax {rs(tax)}"
    perk = R["perk"] if k == "D" else 0
    w = 10 * price - tax + perk
    return w, f"price {rs(price)} → 10 × {rs(price)}{how}" + (f" + {perk} empire points" if perk else "")


def agm_tab():
    pin("The Chill Chai AGM: teams vote, the numbers decide")
    sticky("Chill Chai is now listed. It has ₹20 of spare cash for every 10 shares. Each team owns a <b>block of 10 shares</b> "
           "and plays one shareholder. Work out your own payoff on the worksheet, argue for 2 minutes, then vote. "
           "Votes are weighted by shareholding. <b>Score = your after-tax wealth per block.</b>", "org", big=True)
    cc = st.columns(5)
    for i, (r, R) in enumerate(ROLES.items()):
        with cc[i]:
            sticky(f"<b>{R['icon']} {r}</b><br>{R['who']}<br><b>Votes: {R['weight']}%</b> · cost ₹{R['cost']:g}",
                   ["grn", "yel", "blue", "pink", "org"][i])
    st.caption("Two teams per role (10 teams). Each team carries half its role's votes. Shanti and Dadi-ji must sell 2 shares if the firm pays no cash.")

    rnd = st.radio("Round", [1, 2, 3], horizontal=True, key="agm_r",
                   format_func=lambda r: {1: "Round 1 · The perfect world", 2: "Round 2 · Tax-a-lot Uncle arrives",
                                          3: "Round 3 · Bazaar Bua and Shauk Sahab"}[r])
    regime = "2026"
    if rnd == 1:
        sticky("No taxes, no news, no games. Vote: dividend, buyback or keep?", "yel", big=True)
    elif rnd == 2:
        sticky("Tax-a-lot Uncle is here. Use the tax facts on your role card.", "blue", big=True)
        reg = st.radio("Twist card: which year's buyback rules?", ["From 1 Apr 2026: capital gains", "Oct 2024 – Mar 2026: taxed as dividend"],
                       horizontal=True, key="agm_reg")
        regime = "2026" if reg.startswith("From") else "2025"
    else:
        sticky("Chill Chai has paid ₹2 every year for five years. <b>Bazaar Bua:</b> 'If the cash stops coming, something's wrong: "
               "I'll mark the shop down 12%. A buyback of the same size is fine by me.' <b>Shauk Sahab:</b> 'Give me the ₹20 for a Chai Lounge.' (It costs ₹20 and will be worth ₹14.)", "pink", big=True)

    opts = AGM_OPTS[rnd]
    with st.expander("🗳️ Enter the votes (faculty)", expanded=True):
        vc = st.columns(5)
        votes = {}
        for i, t in enumerate(AGM_TEAMS):
            with vc[i % 5]:
                votes[t] = st.selectbox(t, opts, key=f"agm_v{rnd}_{i}")
    tally = {o: 0.0 for o in opts}
    for t, o in votes.items():
        role = t.split(": ")[1]
        tally[o] += ROLES[role]["weight"] / 2
    win = max(opts, key=lambda o: (tally[o], -opts.index(o)))
    f = go.Figure(go.Bar(x=[o.split(" · ")[0] for o in opts], y=[tally[o] for o in opts], text=[f"{tally[o]:.1f}%" for o in opts],
                         textposition="outside", marker_color=[GRN if o == win else GREY for o in opts]))
    f.update_layout(height=240, template="simple_white", yaxis_title="Votes (%)", yaxis_range=[0, 110], font=dict(size=14), margin=dict(t=10, b=30))
    a, b = st.columns([1, 1.4])
    with a:
        st.plotly_chart(f, width="stretch", key=f"agm_f{rnd}")
        st.metric("The AGM decides", win)
    with b:
        rows = []
        for t in AGM_TEAMS:
            role = t.split(": ")[1]
            w, how = agm_payoff(role, win, rnd, regime)
            pay = {o.split(" · ")[0]: round(agm_payoff(role, o, rnd, regime)[0], 2) for o in opts}
            top = max(pay.values())
            best = " / ".join(k for k, v in pay.items() if v == top)
            rows.append({"Team": t, "Voted": votes[t].split(" · ")[0], "Score (₹ per block)": round(w, 2),
                         "Their best option": "any" if len(best) > 6 else best, "Working": how})
        df = pd.DataFrame(rows)
        st.dataframe(df, hide_index=True, width="stretch", height=390)
    st.session_state.setdefault("agm_scores", {})[rnd] = {r["Team"]: r["Score (₹ per block)"] for r in rows}

    with st.expander("📋 Full payoff table for this round (answer key: reveal after the vote)"):
        key = []
        for role in ROLES:
            row = {"Role": role}
            for o in opts:
                row[o.split(" · ")[0]] = round(agm_payoff(role, o, rnd, regime)[0], 2)
            key.append(row)
        st.dataframe(pd.DataFrame(key), hide_index=True, width="stretch")

    pin("What the vote showed")
    if rnd == 1:
        trail([("🤝 Every option gives every team <b>₹100</b>. Nobody won, nobody lost. Whatever you voted, the score was the same.", "yel"),
               ("👖 That's <b>MM 1961</b>: with no tax and no news, payout policy can't change your wealth. Shirt pocket to trouser pocket.", "grn"),
               ("💬 So what were you arguing about? Hold that thought: Round 2 gives you something real to fight over.", "pink")])
    elif rnd == 2:
        trail([("🧾 Now the scores differ. Dadi-ji wants dividends (0% slab); Shanti and the fund want buybacks; the promoter wants to keep the cash.", "yel"),
               ("👥 These are <b>clienteles</b>: each tax position prefers a different payout.", "grn"),
               ("🏢 With 40% of the votes, the promoter usually gets its way. Who protects Dadi-ji? That's corporate governance.", "pink")])
        if regime == "2025":
            sticky("Under the 2024–26 rules the buyback was taxed exactly like a dividend, so A and B score the same for everyone.", "blue")
    else:
        trail([("📣 Stopping the cash costs far more than ₹2: Bazaar Bua marks the whole shop down. Returning it, as a dividend <b>or</b> a buyback, keeps her calm.", "yel"),
               ("🪑 The Chai Lounge destroys value: ₹20 in, ₹14 out. Only Shauk Sahab's 20 empire points make it his favourite: that's the agency problem.", "pink"),
               ("🔒 That's why owners like steady payouts: they <b>signal</b> confidence and keep cash away from pet projects (Jensen).", "grn")])
    sc = st.session_state.get("agm_scores", {})
    if len(sc) > 1:
        pin("Running scoreboard")
        tot = pd.DataFrame(sc).rename(columns=lambda r: f"Round {r}")
        tot["Total"] = tot.sum(axis=1)
        st.dataframe(tot.sort_values("Total", ascending=False).style.format(precision=2), width="stretch")
    st.caption("Simplified for class: ignores cess, surcharge, the ₹1.25 lakh LTCG exemption and treaty rates. Bazaar Bua's 12% markdown is illustrative.")


# ================================================================== real life
REAL = [
    dict(name="TCS", tag="Returns almost everything", color="grn",
         facts="Policy: return 80–100% of free cash flow. Five buybacks since 2017, each ₹16,000–18,000 crore; the latest "
               "(Oct 2023) was ₹17,000 crore at ₹4,150. Almost no debt.",
         asof="Policy as of FY25–FY26", theory="Mature cash machine",
         lesson="Few projects need its cash, so it gives it back. Using both dividends and buybacks lets shareholders choose, "
                "exactly like Santosh and Shanti in Round 2.",
         src=[("Business Today: TCS payout policy (Jul 2025)", "https://www.businesstoday.in/amp/markets/stocks/story/tcs-dividend-over-rs-100000-crore-payout-in-3-years-whats-next-483969-2025-07-10")]),
    dict(name="Infosys", tag="Biggest-ever buyback", color="blue",
         facts="Policy: return about 85% of free cash flow over five years (from FY25). Sep 2025: ₹18,000 crore buyback of 10 crore shares "
               "(2.41% of equity) at ₹1,800, a 19% premium, via the tender route. Promoters opted out.",
         asof="Announced 11 Sep 2025", theory="Signalling",
         lesson="A big premium says 'we think the shares are cheap'. It came under the 2024–26 rules, when the whole buyback amount "
                "was taxed as a dividend at the slab rate: costly for high-slab holders who tendered.",
         src=[("Infosys filing (SEC 6-K)", "https://www.sec.gov/Archives/edgar/data/1067491/000119312525220650/d45250dex992.htm"),
              ("Business Today (Sep 2025)", "https://www.businesstoday.in/markets/stocks/story/infosys-shares-rise-2-as-board-approves-rs-18000-crore-buyback-493693-2025-09-12"),
              ("Business Standard: promoters opt out", "https://www.business-standard.com/markets/news/infosys-founders-skip-share-buyback-rs18000-crore-plan-125102200636_1.html")]),
    dict(name="ITC", tag="Pays out about 90%", color="yel",
         facts="FY25 dividend ₹14.35 a share (₹6.50 interim + ₹7.85 final) on EPS of ₹16.07: a payout of about 89%. "
               "FY26: ₹14.50.", asof="FY25 results, May 2025; FY26, May 2026", theory="Clientele",
         lesson="A mature, cash-rich business with steady profits. Its high, steady dividend attracts income investors: a clientele.",
         src=[("ITC results statement (FY25)", "https://itcportal.com/media-centre/press-releases/Media-Statement-Financial-Results-for-the-Quarter-ended-31st-March-2025.html"),
              ("NSE filing: FY25 dividend", "https://nsearchives.nseindia.com/corporate/ITC_22052025164616_SE_Results_.pdf"),
              ("Business Today: FY26 dividend (May 2026)", "https://www.businesstoday.in/markets/stocks/story/itc-dividend-payment-date-ex-date-record-date-dividend-history-share-price-targets-533377-2026-05-26")]),
    dict(name="Coal India", tag="Smooths its dividend", color="pink",
         facts="DPS ₹24.25 (FY23) → ₹25.50 (FY24) → ₹26.50 (FY25) → ₹26.50 (FY26), while EPS went ₹47.88 → ₹60.49 → ₹57.37 → ₹50.46. "
               "Payout ratio rose from about 46% to 53%.", asof="FY23–FY26", theory="Signalling",
         lesson="Classic Lintner smoothing: profits fell, the dividend didn't. A PSU also faces pressure from its main owner, the government.",
         src=[("Business Standard: FY25 dividend", "https://www.business-standard.com/companies/quarterly-results/coal-india-q4-results-net-profit-rises-12-to-9-593-revenue-down-1-125050701407_1.html"),
              ("INDmoney: EPS and DPS history", "https://www.indmoney.com/stocks/dividend/coal-india-ltd-dividend")]),
    dict(name="Reliance Industries", tag="Keeps most of it", color="org",
         facts="FY25 dividend ₹5.50 a share (after a 1:1 bonus): a payout of about 9% and a yield under 0.4%. FY26: ₹6.",
         asof="FY25–FY26", theory="Growth (ROE > Ke)",
         lesson="Still investing heavily in retail, telecom and new energy. It keeps cash because it believes its projects beat Ke.",
         src=[("RIL Board's Report FY25", "https://www.ril.com/ar2024-25/pdf/Boards-Report.pdf"),
              ("TipRanks: payout ratio", "https://www.tipranks.com/stocks/in:reliance/dividends")]),
]


def fig_real():
    names = ["Reliance (FY25)", "Coal India (FY25)", "ITC (FY25)", "Infosys (policy)", "TCS (policy)"]
    vals = [9, 46, 89, 85, 90]
    lab = ["≈ 9% of profit", "≈ 46% of profit", "≈ 89% of profit", "≈ 85% of FCF", "80–100% of FCF"]
    cols = [ORG, "#D81B60", GOLD, NAVY, GRN]
    f = go.Figure(go.Bar(y=names, x=vals, orientation="h", marker_color=cols, text=lab, textposition="outside"))
    f.update_layout(height=300, template="simple_white", xaxis_title="Share returned to shareholders (%)", xaxis_range=[0, 115],
                    font=dict(size=14), margin=dict(t=20, b=40, l=10))
    return f


def real_tab():
    pin("Payout policy in real life")
    sticky("Mature firms with few projects give cash back. Growing firms keep it. How they give it back depends on taxes and signals.", "org", big=True)
    st.plotly_chart(fig_real(), width="stretch", key="f_real")
    st.caption("Dividend payout ratios (DPS ÷ EPS) for Reliance, Coal India and ITC; stated policies on free cash flow (FCF) for Infosys and TCS. "
               "The two measures are not the same thing.")
    opts = ["Mature cash machine", "Signalling", "Clientele", "Growth (ROE > Ke)"]
    for i in range(0, len(REAL), 2):
        cols_ = st.columns(2)
        for j, c in enumerate(REAL[i:i + 2]):
            with cols_[j]:
                k = i + j
                sticky(f"<b style='font-size:1.45rem'>{c['name']}</b><br><i>{c['tag']}</i><br><br>{c['facts']}"
                       f"<br><span style='font-size:0.95rem;color:#5B6075'>As of: {c['asof']}</span>", c["color"], big=True)
                pick = st.radio(f"Which idea best explains {c['name']}?", opts, index=None, key=f"rl{k}", horizontal=True)
                if pick is not None:
                    (st.success if pick == c["theory"] else st.error)(
                        f"Yes: {c['theory']}." if pick == c["theory"] else f"Closer to **{c['theory']}**.")
                    sticky("💡 " + c["lesson"], "yel")
                st.markdown("Sources: " + " · ".join(f"[{t}]({u})" for t, u in c["src"]))
    pin("India's buyback tax: three rules in 18 months")
    st.markdown("""
| Period | Who pays | On what |
|---|---|---|
| Before 1 Oct 2024 | The **company** (about 23%) | Buyback price − issue price; shareholders tax-free |
| 1 Oct 2024 – 31 Mar 2026 | The **shareholder**, at slab rate | The **whole** buyback amount, as a dividend; cost becomes a capital loss |
| From 1 Apr 2026 | The **shareholder**, capital gains | Buyback price − cost (LTCG 12.5%, STCG 20%); promoters pay extra (effective 22% for companies, 30% for others) |
""")
    st.markdown("Sources: [Business Standard: Budget 2026 buyback change](https://www.business-standard.com/budget/news/budget-2026-buyback-proceeds-to-be-treated-as-capital-gains-126020101050_1.html) · "
                "[Business Today: three rules in 18 months (Sep 2026)](https://www.businesstoday.in/markets/story/buyback-tax-how-india-changed-the-rules-three-times-in-18-months-and-what-investors-need-to-know-553004-2026-09-03) · "
                "[ClearTax: tax on buybacks](https://cleartax.in/s/income-tax-buyback-shares)")
    pin("The pattern")
    st.markdown("""
| Company type | Typical payout | Idea that explains it |
|---|---|---|
| Cash-rich, few projects (IT services) | High, through dividends and buybacks | Free cash flow, flexibility |
| Mature and steady (FMCG, PSUs) | High, steady dividends | Clientele, signalling, smoothing |
| Heavy investor (conglomerates, growth) | Low | Retain when ROE > Ke |
| Start-ups | Zero | Every rupee has a positive-NPV use |
""")
    sticky("⚠️ These figures change every year. Check the latest annual report or results release before quoting them.", "blue")


# ================================================================== payout lab
def lab_tab():
    pin("Payout lab")
    sticky("Change the numbers and watch what moves (and what doesn't).", "org", big=True)
    t1, t2, t3 = st.tabs(["💵 Dividend vs buyback", "🌳 Retain or pay?", "🪜 Lintner smoothing"])
    with t1:
        c1, c2, c3, c4 = st.columns(4)
        V = c1.number_input("Firm value incl. cash (₹ crore)", 100.0, 1e7, 5000.0, 100.0, key="l_v")
        C = c2.number_input("Cash to return (₹ crore)", 0.0, 1e6, 1000.0, 50.0, key="l_c")
        N = c3.number_input("Shares outstanding (crore)", 1.0, 1e5, 50.0, 1.0, key="l_n")
        E = c4.number_input("Yearly earnings (₹ crore)", 0.0, 1e6, 400.0, 10.0, key="l_e")
        C = min(C, V * 0.95)
        P = V / N
        dps = C / N
        nb = C / P
        P_div, P_bb = P - dps, (V - C) / (N - nb)
        eps0, eps_bb = E / N, E / (N - nb)
        k = st.columns(4)
        k[0].metric("Price today", rs(P))
        k[1].metric("Dividend route: DPS", rs(dps), help="DPS = cash ÷ shares")
        k[2].metric("Buyback route: shares bought (crore)", f"{nb:,.2f}")
        k[3].metric("Price after buyback", rs(P_bb))
        st.dataframe(pd.DataFrame([
            {"": "Before", "Shares (cr)": N, "Price (₹)": P, "EPS (₹)": eps0, "P/E": P / eps0 if eps0 else np.nan},
            {"": "After dividend", "Shares (cr)": N, "Price (₹)": P_div, "EPS (₹)": eps0, "P/E": P_div / eps0 if eps0 else np.nan},
            {"": "After buyback", "Shares (cr)": N - nb, "Price (₹)": P_bb, "EPS (₹)": eps_bb, "P/E": P_bb / eps_bb if eps_bb else np.nan},
        ]).style.format(precision=2), hide_index=True, width="stretch")
        sticky(f"Price after the dividend = {rs(P)} − {rs(dps)} = <b>{rs(P_div)}</b>. Price after the buyback = ({rs(V, 0)} − {rs(C, 0)}) ÷ "
               f"({N:,.2f} − {nb:,.2f}) = <b>{rs(P_bb)}</b>. EPS rises {eps_bb / eps0 - 1:.1%} after the buyback; the price doesn't.", "blue")
        st.markdown("#### Now add tax: one investor's view")
        c1, c2, c3, c4 = st.columns(4)
        h = c1.number_input("Shares you hold", 1, 10_000_000, 1000, 100, key="l_h")
        cost = c2.number_input("Your cost per share (₹)", 0.0, 1e6, 60.0, 5.0, key="l_cost")
        slab = c3.slider("Your slab rate (%)", 0, 30, 30, 5, key="l_slab") / 100
        cgr = c4.selectbox("Capital gains rate", ["12.5% (long-term)", "20% (short-term)"], key="l_cg")
        cgr = 0.125 if cgr.startswith("12.5") else 0.20
        cash = h * dps
        sold = cash / P
        div_tax = cash * slab
        bb_tax26 = max(0.0, sold * (P - cost)) * cgr
        bb_tax25 = cash * slab
        st.dataframe(pd.DataFrame([
            {"Route": "Dividend", "Cash received (₹)": cash, "Tax (₹)": div_tax, "After tax (₹)": cash - div_tax},
            {"Route": "Buyback, Oct 2024 – Mar 2026 rules", "Cash received (₹)": cash, "Tax (₹)": bb_tax25, "After tax (₹)": cash - bb_tax25},
            {"Route": "Buyback, from 1 Apr 2026", "Cash received (₹)": cash, "Tax (₹)": bb_tax26, "After tax (₹)": cash - bb_tax26},
        ]).style.format(precision=2, thousands=","), hide_index=True, width="stretch")
        st.caption(f"To match the dividend cash in a buyback you sell {sold:,.2f} shares at {rs(P)}. Assumes your tender is fully accepted. "
                   "Ignores cess, surcharge, the ₹1.25 lakh LTCG exemption and the promoters' extra tax. Under the 2024–26 rules your cost "
                   "became a capital loss usable against other gains.")
    with t2:
        c1, c2, c3, c4 = st.columns(4)
        E1 = c1.number_input("Next year's EPS, E1 (₹)", 1.0, 1000.0, 10.0, 1.0, key="g_e")
        ke = c2.slider("Ke (%)", 5.0, 25.0, 12.0, 0.5, key="g_ke")
        roe = c3.slider("ROE on retained profit (%)", 0.0, 30.0, 18.0, 0.5, key="g_roe")
        b = c4.slider("Retention ratio b (%)", 0, 90, 50, 5, key="g_b") / 100
        g = b * roe
        if g >= ke:
            st.error(f"g = b × ROE = {g:.2f}% is at or above Ke = {ke:.1f}%. The model breaks: lower b or ROE.")
        else:
            P0_ = E1 * (1 - b) / ((ke - g) / 100)
            nog = E1 / (ke / 100)
            k = st.columns(4)
            k[0].metric("g = b × ROE", f"{g:.2f}%")
            k[1].metric("D1 = E1 × (1 − b)", rs(E1 * (1 - b)))
            k[2].metric("P0", rs(P0_))
            k[3].metric("PVGO = P0 − E1 ÷ Ke", rs(P0_ - nog))
            verdict = ("Retaining <b>adds</b> value: ROE beats Ke." if roe > ke + 1e-9 else
                       "Retaining <b>destroys</b> value: ROE is below Ke." if roe < ke - 1e-9 else
                       "ROE = Ke: retaining neither adds nor destroys value.")
            sticky(f"P0 = {rs(E1)} × (1 − {b:.2f}) ÷ ({ke:.1f}% − {g:.2f}%) = <b>{rs(P0_)}</b>. With no retention it would be "
                   f"{rs(E1)} ÷ {ke:.1f}% = {rs(nog)}. {verdict}", "grn" if roe > ke else "pink" if roe < ke else "yel")
        bb = np.linspace(0, 0.9, 91)
        gg = bb * roe
        pp = np.where(ke - gg > 0.3, E1 * (1 - bb) / np.maximum((ke - gg) / 100, 1e-9), np.nan)
        f = go.Figure(go.Scatter(x=bb * 100, y=pp, line=dict(color=NAVY, width=4), name="P0"))
        f.add_hline(y=E1 / (ke / 100), line_dash="dot", line_color=GREY, annotation_text="no-growth value E1 ÷ Ke")
        f.update_layout(height=300, template="simple_white", xaxis_title="Retention ratio b (%)", yaxis_title="P0 (₹)",
                        font=dict(size=14), margin=dict(t=20, b=40))
        st.plotly_chart(f, width="stretch", key="f_lab_g")
    with t3:
        c1, c2 = st.columns(2)
        soa = c1.slider("Speed of adjustment, SOA", 0.05, 1.0, 0.3, 0.05, key="li_s")
        tgt = c2.slider("Target payout ratio", 0.1, 0.9, 0.5, 0.05, key="li_t")
        st.plotly_chart(fig_lintner(soa, tgt), width="stretch", key="f_lin")
        sticky("SOA = 1: the dividend jumps with every wiggle in EPS. SOA near 0: it barely moves. "
               "Lintner (1956) found managers move only part of the way each year.", "yel")
        st.latex(r"\Delta \text{DPS}_t = \text{SOA} \times (\text{Target payout} \times \text{EPS}_t - \text{DPS}_{t-1})")


# ================================================================== maths
def maths_tab():
    pin("The maths, one step at a time")
    st.markdown("#### 1. Why the price falls by the dividend")
    trail([("Before: firm = shop + cash. Price P(cum) = (shop + cash) ÷ N.", "yel"),
           ("Pay DPS × N in cash. Firm = shop + cash − DPS × N.", "blue"),
           ("P(ex) = (shop + cash − DPS × N) ÷ N = <b>P(cum) − DPS</b>.", "grn")])
    st.latex(r"P_{\text{ex}} = \frac{\text{Shop} + \text{Cash} - \text{DPS}\cdot N}{N} = P_{\text{cum}} - \text{DPS}")
    st.markdown("#### 2. Why a buyback leaves the price unchanged")
    trail([("Buy n shares at P: cash paid = n × P.", "yel"),
           ("New price = (V − n × P) ÷ (N − n).", "blue"),
           ("Since V = N × P: (N × P − n × P) ÷ (N − n) = <b>P</b>.", "grn")])
    st.latex(r"\frac{V - nP}{N - n} = \frac{NP - nP}{N - n} = P")
    st.markdown("#### 3. Homemade dividend")
    trail([("Want cash X, firm pays nothing: sell X ÷ P shares.", "yel"),
           ("Wealth = (n − X/P) × P + X = n × P.", "blue"),
           ("Same as taking a dividend: n × (P − DPS) + n × DPS = n × P.", "grn")])
    st.markdown("#### 4. Retain or pay: where g = b × ROE comes from")
    trail([("Next year's equity grows by the profit kept: b × E1.", "yel"),
           ("That new equity earns ROE, so earnings grow by b × E1 × ROE, i.e. at g = b × ROE.", "blue"),
           ("Dividends D1 = E1 × (1 − b) grow at g, so P0 = D1 ÷ (Ke − g).", "grn")])
    st.latex(r"P_0 = \frac{E_1(1-b)}{\text{Ke} - b\cdot\text{ROE}}")
    trail([("Set ROE = Ke: P0 = E1(1 − b) ÷ (Ke(1 − b)) = <b>E1 ÷ Ke</b>, whatever b is.", "grn"),
           ("ROE > Ke: the denominator falls faster than the numerator, so P0 rises with b.", "blue"),
           ("ROE < Ke: P0 falls with b. Growth with value destruction.", "pink")])
    st.markdown("#### 5. Lintner's smoothing rule")
    trail([("Target DPS = target payout × EPS this year.", "yel"),
           ("Move only part of the gap: SOA × (target − last DPS).", "blue"),
           ("New DPS = last DPS + that step.", "grn")])
    st.latex(r"\text{DPS}_t = \text{DPS}_{t-1} + \text{SOA}\times(\text{Target payout}\times\text{EPS}_t - \text{DPS}_{t-1})")


# ================================================================== practice
def stepper(key, steps):
    n = st.session_state.get(key, 0)
    for i in range(min(n, len(steps))):
        sticky(f"<b>Step {i + 1}.</b> {steps[i]}", ["blue", "grn", "pink", "yel"][i % 4])
    c1, c2, c3 = st.columns([1, 1, 4])
    if n < len(steps):
        if c1.button("Show next step", key=key + "_n"):
            st.session_state[key] = n + 1; st.rerun()
        if c2.button("Show all", key=key + "_a"):
            st.session_state[key] = len(steps); st.rerun()
    elif c1.button("Hide solution", key=key + "_r"):
        st.session_state[key] = 0; st.rerun()


def checker(key, label, correct, tol, unit=""):
    v = st.number_input(label, value=None, step=0.01, format="%.2f", key=key, placeholder="Your answer")
    if v is not None:
        if abs(v - correct) <= tol:
            st.success(f"Correct: {correct:,.2f}{unit}")
        else:
            st.error("Not yet. Try again, or reveal the steps below.")


def practice_tab():
    pin("Practice problems")
    sticky("✏️ Try each one first. Type your answer to check it, then reveal the solution <b>one step at a time</b>.", "org")
    probs = st.tabs(["1 · Ex-dividend price", "2 · Homemade dividend", "3 · Buyback", "4 · Payout and growth",
                     "5 · Retain or pay", "6 · Tax: dividend vs buyback", "7 · Lintner", "8 · Mini case: Nilgiri Spices", "🎲 New problem", "✅ Quick quiz"])
    with probs[0]:
        sticky_md("A share trades at **₹250** the day before it goes ex-dividend. The dividend is **₹10**. No taxes.\n\n"
                  "(a) Expected price on the ex-date? (b) You own 200 shares. Your wealth before and after?")
        checker("p1", "(a) Ex-dividend price (₹)", 240, 0.01)
        stepper("s1", ["P(ex) = P(cum) − DPS = 250 − 10 = **₹240**.",
                       "Before: 200 × ₹250 = **₹50,000**.",
                       "After: 200 × ₹240 + 200 × ₹10 = ₹48,000 + ₹2,000 = **₹50,000**. Same wealth: shirt pocket to trouser pocket."])
    with probs[1]:
        sticky_md("You own **500 shares** of a firm priced at **₹80**. It pays no dividend, but you want **₹2,000** cash this year.\n\n"
                  "(a) How many shares must you sell? (b) Show your wealth is unchanged.")
        checker("p2", "(a) Shares to sell", 25, 0.01)
        stepper("s2", ["Shares to sell = cash wanted ÷ price = 2,000 ÷ 80 = **25 shares**.",
                       "Before: 500 × ₹80 = **₹40,000**.",
                       "After: 475 × ₹80 + ₹2,000 = ₹38,000 + ₹2,000 = **₹40,000**. A homemade dividend."])
    with probs[2]:
        sticky_md("A firm is worth **₹5,000 crore**, including ₹1,000 crore of spare cash. It has **50 crore shares** and earns **₹400 crore** a year "
                  "(the cash earns nothing). It uses the ₹1,000 crore to buy back shares at the market price.\n\n"
                  "(a) Shares bought back? (b) Price after? (c) EPS before and after? (d) P/E before and after?")
        checker("p3", "(c) EPS after the buyback (₹)", 10, 0.01)
        stepper("s3", ["Price = 5,000 ÷ 50 = **₹100**. Shares bought = 1,000 ÷ 100 = **10 crore**.",
                       "Price after = (5,000 − 1,000) ÷ (50 − 10) = 4,000 ÷ 40 = **₹100**: unchanged.",
                       "EPS before = 400 ÷ 50 = **₹8**. After = 400 ÷ 40 = **₹10** (+25%).",
                       "P/E before = 100 ÷ 8 = **12.5**. After = 100 ÷ 10 = **10**. EPS up, P/E down, price unchanged: no value created."])
    with probs[3]:
        sticky_md("Next year's EPS is **₹40** and the firm will pay a DPS of **₹16**. It earns an ROE of **15%** on what it keeps. Ke = **12%**.\n\n"
                  "(a) Payout ratio? (b) Retention ratio b? (c) Growth g? (d) Share price P0?")
        checker("p4", "(d) P0 (₹)", 533.33, 0.05)
        stepper("s4", ["Payout ratio = DPS ÷ EPS = 16 ÷ 40 = **40%**.",
                       "b = 1 − 0.40 = **60%**.",
                       "g = b × ROE = 0.60 × 15% = **9%**.",
                       "P0 = D1 ÷ (Ke − g) = 16 ÷ (0.12 − 0.09) = 16 ÷ 0.03 = **₹533.33**."])
    with probs[4]:
        sticky_md("E1 = **₹10**, Ke = **12%**. The firm retains **50%**. Find P0 and PVGO if the ROE on retained profit is "
                  "(a) 8%, (b) 12%, (c) 18%.")
        checker("p5", "(c) P0 when ROE = 18% (₹)", 166.67, 0.05)
        stepper("s5", ["No-growth value = E1 ÷ Ke = 10 ÷ 0.12 = **₹83.33**. D1 = 10 × 0.5 = ₹5.",
                       "(a) g = 0.5 × 8% = 4%. P0 = 5 ÷ (0.12 − 0.04) = **₹62.50**. PVGO = 62.50 − 83.33 = **−₹20.83**.",
                       "(b) g = 0.5 × 12% = 6%. P0 = 5 ÷ 0.06 = **₹83.33**. PVGO = **0**.",
                       "(c) g = 0.5 × 18% = 9%. P0 = 5 ÷ 0.03 = **₹166.67**. PVGO = **₹83.33**. Retain only when ROE > Ke."])
    with probs[5]:
        sticky_md("You're in the **30% slab** and hold **1,000 shares** bought at **₹60**, held for over a year. Price is **₹100**. "
                  "The firm returns ₹10 a share. Compare the tax on (a) a ₹10 dividend and (b) a buyback at ₹100 where you tender "
                  "100 shares, under the rules from **1 April 2026**. Ignore cess, surcharge and the LTCG exemption.")
        checker("p6", "(b) Tax on the buyback (₹)", 500, 0.5)
        stepper("s6", ["Cash either way: 1,000 × ₹10 = ₹10,000 (dividend) or 100 × ₹100 = ₹10,000 (buyback).",
                       "(a) Dividend tax = 10,000 × 30% = **₹3,000**.",
                       "(b) Gain = 100 × (100 − 60) = ₹4,000. LTCG at 12.5% = **₹500**.",
                       "Under the Oct 2024 – Mar 2026 rules the whole ₹10,000 was taxed at 30% (₹3,000), with a ₹6,000 capital loss to use later. "
                       "The 2026 change made buybacks far cheaper for high-slab investors."])
    with probs[6]:
        sticky_md("A firm's target payout is **50%** and its speed of adjustment is **0.4**. Last year's DPS was **₹4**. This year's EPS is **₹12**.\n\n"
                  "What DPS does Lintner's model predict?")
        checker("p7", "DPS this year (₹)", 4.8, 0.01)
        stepper("s7", ["Target DPS = 0.50 × 12 = **₹6**.",
                       "Gap = 6 − 4 = ₹2. Step = 0.4 × 2 = **₹0.80**.",
                       "New DPS = 4 + 0.80 = **₹4.80**. The firm moves only 40% of the way: smoothing."])
    with probs[7]:
        sticky_md("**Mini case · Nilgiri Spices Ltd** (6 marks)\n\n"
                  "Nilgiri Spices Ltd, a listed spice exporter, expects EPS of **₹40** next year. It pays out **50%** of earnings as dividends and reinvests the rest "
                  "in new processing units, which earn an ROE of **18%**. Shareholders require **14%**.\n\n"
                  "At the AGM, a group of shareholders demands that the board pay out **all** of its earnings: \"The company is sitting on our money.\" "
                  "One of them, in the **30% tax slab**, holds **1,000 shares** bought at **₹150** more than a year ago. She'd rather any cash came back through a **buyback**.", "org")
        st.markdown("#### (a) Retain or pay? (2 marks)")
        sticky_md("Value Nilgiri's share under its current policy and under a 100% payout. Should the board agree to pay out all its earnings? Justify using PVGO.", "yel")
        c1, c2, c3 = st.columns(3)
        with c1: checker("n1", "P0, current policy (₹)", 400, 0.5)
        with c2: checker("n2", "P0, 100% payout (₹)", 285.71, 0.1)
        with c3: checker("n3", "PVGO (₹)", 114.29, 0.1)
        stepper("ns1", ["Current policy: b = 50%; g = b × ROE = 0.5 × 18% = **9%**. D1 = 50% × ₹40 = ₹20.",
                        "P0 = D1 ÷ (Ke − g) = 20 ÷ (0.14 − 0.09) = **₹400**.",
                        "100% payout (no growth): P0 = E1 ÷ Ke = 40 ÷ 0.14 = **₹285.71**. PVGO = 400 − 285.71 = **+₹114.29**.",
                        "**Reject the demand; keep retaining.** ROE (18%) > Ke (14%), so reinvested profit earns more than shareholders could earn elsewhere. "
                        "Paying out everything would cut the value by ₹114.29 a share.",
                        "⚠️ Trap: 'pay out because shareholders want cash' or 'pay out, as in the Reliance case'. The rule is ROE vs Ke: Reliance's returns were below Ke; Nilgiri's are above."])
        st.markdown("#### (b) Dividend or buyback? (2 marks)")
        sticky_md("The board returns an extra **₹20 a share** anyway, as a special dividend or through a buyback at the market price of **₹400**. "
                  "Find her tax each way (dividend at 30%; buyback gain at 12.5% LTCG, rules from 1 April 2026; ignore cess, surcharge, exemptions). Which should she prefer?", "yel")
        c1, c2 = st.columns(2)
        with c1: checker("n4", "Tax on the dividend (₹)", 6000, 0.5)
        with c2: checker("n5", "Tax on the buyback (₹)", 1562.5, 0.5)
        stepper("ns2", ["Dividend: 1,000 × ₹20 = ₹20,000, all taxed at 30% = **₹6,000**.",
                        "Buyback: she tenders 20,000 ÷ 400 = **50 shares**. Gain = 50 × (400 − 150) = ₹12,500.",
                        "Tax = 12.5% × 12,500 = **₹1,562.50**: only the gain is taxed, at a lower rate.",
                        "She prefers the **buyback**, saving ₹4,437.50: high-slab investors form a buyback clientele."])
        st.markdown("#### (c) Smoothing after a bad year (2 marks)")
        sticky_md("A year later, a poor monsoon hits the pepper crop and EPS is expected to fall to **₹30**. Last year's regular dividend was **₹20**. "
                  "The board follows Lintner's model: **target payout 50%**, **speed of adjustment 0.4**. (i) What dividend should it declare? "
                  "(ii) Why not cut straight to the target?", "yel")
        checker("n6", "(i) Dividend this year (₹)", 18, 0.01)
        stepper("ns3", ["Target DPS = 50% × ₹30 = **₹15**.",
                        "Change = 0.4 × (15 − 20) = **−₹2**. New DPS = 20 − 2 = **₹18**.",
                        "(ii) The market reads a dividend cut as a **signal** of lasting trouble. A poor monsoon is likely temporary, so cutting straight to ₹15 "
                        "would send a worse message than the facts justify. Moving gradually recognises the lower profit without alarming investors; "
                        "if earnings recover, the dividend never has to fall that far."])
    with probs[8]:
        if "rnd_q" not in st.session_state or st.button("🎲 Give me a new problem", key="rnd_new"):
            r = np.random.default_rng()
            st.session_state["rnd_q"] = dict(V=float(r.integers(20, 80) * 100), C=float(r.integers(2, 9) * 100),
                                             N=float(r.integers(10, 40)), E=float(r.integers(10, 50) * 10))
            st.session_state["srnd"] = 0
        q = st.session_state["rnd_q"]
        P = q["V"] / q["N"]; nb = q["C"] / P; eps0 = q["E"] / q["N"]; eps1 = q["E"] / (q["N"] - nb)
        sticky_md(f"Firm value **₹{q['V']:,.0f} crore** (including spare cash), **{q['N']:.0f} crore shares**, earnings **₹{q['E']:,.0f} crore**. "
                  f"It returns **₹{q['C']:,.0f} crore**.\n\n(a) Ex-dividend price if paid as a dividend? (b) EPS after a buyback at the market price?")
        c1, c2 = st.columns(2)
        with c1: checker("rk1", "(a) Ex-dividend price (₹)", P - q["C"] / q["N"], 0.05)
        with c2: checker("rk2", "(b) EPS after buyback (₹)", eps1, 0.05)
        stepper("srnd", [f"Price = {q['V']:,.0f} ÷ {q['N']:.0f} = **{rs(P)}**. DPS = {q['C']:,.0f} ÷ {q['N']:.0f} = {rs(q['C'] / q['N'])}.",
                         f"(a) P(ex) = {rs(P)} − {rs(q['C'] / q['N'])} = **{rs(P - q['C'] / q['N'])}**.",
                         f"(b) Shares bought = {q['C']:,.0f} ÷ {P:,.2f} = {nb:,.2f} crore. Left: {q['N'] - nb:,.2f} crore.",
                         f"EPS after = {q['E']:,.0f} ÷ {q['N'] - nb:,.2f} = **{rs(eps1)}** (was {rs(eps0)}). Price after the buyback: still {rs(P)}."])
    with probs[9]:
        quiz = [
            ("In a perfect market, a firm swaps a planned dividend for a buyback of the same size. Shareholders' total wealth…",
             ["Rises", "Stays the same", "Falls"], 1, "Same cash leaves the firm; only who receives it changes."),
            ("A share is ₹200 cum-dividend. The dividend is ₹5. With no tax, the ex-dividend price is about…", ["₹200", "₹195", "₹205"], 1,
             "P(ex) = P(cum) − DPS."),
            ("After a buyback at the market price, EPS rises. The share price…", ["Rises by the same %", "Stays the same", "Falls"], 1,
             "Fewer shares, smaller firm: price unchanged. The P/E falls."),
            ("Retaining profit increases the share price only if…", ["g > 0", "ROE > Ke", "Payout < 50%"], 1,
             "Retained rupees must earn more than owners could get elsewhere."),
            ("Why do firms smooth dividends?", ["Taxes", "Cuts are read as bad news", "MM says so"], 1,
             "Signalling: managers raise only what they can sustain (Lintner)."),
            ("From 1 April 2026, a non-promoter in India tendering shares in a buyback is taxed on…",
             ["The whole amount, at slab rate", "The gain, as capital gains", "Nothing: the company pays"], 1,
             "Budget 2026 moved buybacks back to capital gains (price − cost)."),
        ]
        score = 0
        for i, (q_, opts, ans, why) in enumerate(quiz):
            pick = st.radio(f"**Q{i + 1}.** {q_}", opts, index=None, key=f"qz{i}")
            if pick is not None:
                if opts.index(pick) == ans:
                    st.success("Correct. " + why); score += 1
                else:
                    st.error(f"Not quite: the answer is **{opts[ans]}**. " + why)
        st.markdown(f"**Score: {score} / {len(quiz)}**")


# ================================================================== classroom
def classroom_tab():
    pin("Try these in class")
    CQ = [("Round 1: set Chill Chai to <b>Keep the cash</b>. How does Shanti still get her ₹10?", "She sells 1 share at ₹10: a homemade dividend. Wealth stays ₹50."),
          ("Round 2: after the buyback, EPS is up 25%. Did anyone get richer?", "No. The price stays ₹10; P/E falls from 6.25 to 5. EPS is not value."),
          ("Round 3, taxes: set Santosh's slab to 0% and Shanti's to 30%. Who prefers which route?", "Shanti prefers the buyback (taxed only on her gain); Santosh doesn't mind dividends. Clienteles."),
          ("Round 3, taxes: switch the rules to Oct 2024 – Mar 2026. What changes?", "The buyback is taxed like a dividend on the whole ₹20, so the tax advantage disappears."),
          ("Round 3, signals: why does a ₹1 cut knock off more than ₹1?", "Bazaar Bua reads it as news about the shop's future profits, not just a smaller cheque."),
          ("Payout lab: set ROE = Ke. Move b. What happens to P0?", "Nothing. Growth without value: retaining at ROE = Ke is a zero-NPV choice."),
          ("Infosys bought back at a 19% premium. Who gains: those who tender or those who stay?", "Those who tender get more than the market price; if the shares are truly worth less than ₹1,800, those who stay pay for it. If the firm is right that they're cheap, stayers gain.")]
    cols_ = st.columns(2)
    for i, (q_, a_) in enumerate(CQ):
        with cols_[i % 2]:
            sticky(f"<b>{i + 1}.</b> {q_}<details style='margin-top:6px'><summary style='cursor:pointer'>show answer</summary>{a_}</details>",
                   ["yel", "pink", "grn", "blue", "org"][i % 5])
    sticky("Value comes from <b>what the firm invests in</b>. Payout policy decides <b>how</b> the rest comes back, and taxes, signals and "
           "managers decide which way is best.", "org", big=True)
    pin("Common mistakes")
    M = [("Thinking a dividend makes owners richer.", "Wealth = P(ex) + DPS = P(cum). It's a pocket switch."),
         ("Saying a buyback raises the share price because EPS rises.", "At a fair price the share price stays put; P/E falls."),
         ("Mixing payout ratio (DPS ÷ EPS) with % of free cash flow returned.", "TCS and Infosys state policies on FCF, not EPS."),
         ("Treating growth as value.", "Retaining adds value only when ROE > Ke."),
         ("Quoting old buyback tax rules.", "Check the date: three regimes between Oct 2024 and Apr 2026."),
         ("Buying a share just before the ex-date to 'earn' the dividend.", "The price falls by about the dividend, and the dividend is taxed.")]
    mc = st.columns(2)
    for i, (m, fix) in enumerate(M):
        with mc[i % 2]:
            sticky(f"❌ {m}<br>✅ {fix}", ["pink", "blue", "yel"][i % 3])


# ================================================================== layout
st.title("Payout Policy")
st.markdown("<div style='font-size:1.15rem;color:#B05C1A;font-weight:600;margin-top:-12px'>Dr. Shalini Velappan · IIM Tiruchirappalli</div>", unsafe_allow_html=True)
st.markdown(STICKY_CSS, unsafe_allow_html=True)
st.markdown("Dividends, buybacks, or keep the cash? Concepts, the coin game, real Indian companies and a lab to test it all.")

tabs = st.tabs(["📘 Learn the concepts", "🪙 Coin game", "🗳️ AGM game", "🏢 In real life", "🧪 Payout lab", "📐 The maths", "✏️ Practice problems", "🎓 Classroom"])
with tabs[0]:
    concepts_tab()
with tabs[1]:
    coin_tab()
with tabs[2]:
    agm_tab()
with tabs[3]:
    real_tab()
with tabs[4]:
    lab_tab()
with tabs[5]:
    maths_tab()
with tabs[6]:
    practice_tab()
with tabs[7]:
    classroom_tab()

st.divider()
st.caption("Tax rules as of November 2026 (Income-tax Act, 2025; Finance Act 2026). Company figures from filings and results releases; check the latest before quoting.")
