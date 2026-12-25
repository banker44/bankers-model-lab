"""Banker's Model Lab - Tab 1: The alert that cries wolf.
From Lesson 8 of 'Statistics for Bankers and Finance Professionals'.
All figures are illustrative, as in the book.
"""
import random
import streamlit as st

BOOK2_URL = "https://www.amazon.com/dp/B0HXLF23TM"
AUTHOR_URL = "https://amazon.com/author/pushprajsingh"

st.set_page_config(page_title="The alert that cries wolf | Banker's Model Lab",
                   page_icon="🚨", layout="centered")

st.markdown("""
<style>
.block-container {padding-top: 3.5rem; max-width: 760px;}
h1, h2, h3 {font-family: Georgia, 'Times New Roman', serif;}
.kicker {color:#E0A526; letter-spacing:.14em; font-size:.78rem; text-transform:uppercase;}
.big {font-family: Georgia, serif; font-size: 2.6rem; line-height:1.1; color:#F2F4F8;}
.big b {color:#E0A526;}
.card {background:#17263F; border:1px solid #2A3B5C; border-radius:12px; padding:18px 20px; margin:8px 0 14px;}
.muted {color:#A9B4C7; font-size:.9rem;}
.legend span {display:inline-block; margin-right:16px; font-size:.86rem; color:#C9D2E0;}
.sw {display:inline-block; width:11px; height:11px; border-radius:2px; margin-right:6px; vertical-align:-1px;}
.stat {font-family: Georgia, serif; font-size:1.9rem; color:#E0A526;}
.statlbl {color:#A9B4C7; font-size:.82rem;}
</style>
""", unsafe_allow_html=True)


def inr(n):
    """Indian digit grouping: 1234567 -> 12,34,567."""
    s = str(int(round(n)))
    if len(s) <= 3:
        return s
    head, tail = s[:-3], s[-3:]
    parts = []
    while len(head) > 2:
        parts.insert(0, head[-2:])
        head = head[:-2]
    if head:
        parts.insert(0, head)
    return ",".join(parts) + "," + tail


def share_real(fraud_rate, catch, false_alarm):
    real = fraud_rate * catch
    false = (1 - fraud_rate) * false_alarm
    return real / (real + false)


def grid_svg(frauds, caught, false_alarms, cols=40, rows=25):
    """1,000 transactions as squares. Positions are scattered but fixed."""
    n = cols * rows
    kinds = (["caught"] * caught + ["missed"] * (frauds - caught)
             + ["false"] * false_alarms)
    kinds += ["quiet"] * (n - len(kinds))
    random.Random(8).shuffle(kinds)
    size, gap = 14, 3
    w, h = cols * (size + gap), rows * (size + gap)
    fill = {"caught": "#E0574F", "false": "#F2B33D", "quiet": "#2B3D5E", "missed": "none"}
    out = [f'<svg viewBox="0 0 {w} {h}" width="100%" xmlns="http://www.w3.org/2000/svg">']
    for i, k in enumerate(kinds):
        x, y = (i % cols) * (size + gap), (i // cols) * (size + gap)
        if k == "missed":
            out.append(f'<rect x="{x+1}" y="{y+1}" width="{size-2}" height="{size-2}" rx="2" '
                       f'fill="none" stroke="#E0574F" stroke-width="2"/>')
        else:
            out.append(f'<rect x="{x}" y="{y}" width="{size}" height="{size}" rx="2" fill="{fill[k]}"/>')
    out.append("</svg>")
    return "".join(out)


# ---------------------------------------------------------------- header
st.markdown('<div class="kicker">Banker\'s Model Lab · Lesson 8</div>', unsafe_allow_html=True)
st.title("The alert that cries wolf")
st.markdown(
    "A vendor pitches a fraud-detection system to your cards team. "
    "**“It catches 90 per cent of frauds,”** they say, **“and wrongly flags only "
    "5 per cent of genuine transactions.”** On your portfolio, about 6 transactions "
    "in every 1,000 are frauds.")

# ---------------------------------------------------------------- the guess
if "revealed" not in st.session_state:
    st.session_state.revealed = False

box = st.container(border=True)
guess = box.slider("**Your guess first.** Out of every 100 alerts this system raises, "
                  "how many will be real frauds?", 0, 100, 50, key="guess")
if box.button("Show me the answer", type="primary", use_container_width=True):
    st.session_state.revealed = True

if not st.session_state.revealed:
    st.caption("Most bankers answer between 85 and 90. Make your guess, then press the button.")
    st.stop()

# ---------------------------------------------------------------- controls
answer = st.container()
st.markdown("### Now change the facts and watch")
c1, c2 = st.columns(2)
with c1:
    per_thousand = st.slider("Frauds in every 1,000 transactions", 1, 50, 6)
    catch = st.slider("Frauds the system catches (%)", 50, 99, 90)
with c2:
    false_alarm = st.slider("Genuine transactions wrongly flagged (%)", 0.5, 20.0, 5.0, 0.5, format="%.1f")
    volume_lakh = st.select_slider("Card transactions a month (lakh)",
                                   options=[1, 2, 5, 10, 20, 50, 100], value=10)

p, tpr, fpr = per_thousand / 1000, catch / 100, false_alarm / 100
real_share = share_real(p, tpr, fpr)

frauds = per_thousand
caught = round(frauds * tpr)
false_alarms = round((1000 - frauds) * fpr)

# ---------------------------------------------------------------- answer
in_100 = round(real_share * 100)
lead = "Only about" if in_100 < 50 else "About"
line = f"{lead} <b>{in_100} in 100</b> alerts are real frauds."
answer.markdown(f'<div class="big">{line}</div>', unsafe_allow_html=True)
answer.markdown(f'<p class="muted">You guessed {guess}. The other {100 - in_100} alerts are '
            f'genuine customers whose card was stopped or questioned.</p>',
            unsafe_allow_html=True)

answer.markdown(grid_svg(frauds, caught, false_alarms), unsafe_allow_html=True)
answer.markdown(
    '<div class="legend">'
    '<span><i class="sw" style="background:#E0574F"></i>Fraud caught</span>'
    '<span><i class="sw" style="border:2px solid #E0574F;width:9px;height:9px"></i>Fraud missed</span>'
    '<span><i class="sw" style="background:#F2B33D"></i>False alarm on a genuine customer</span>'
    '<span><i class="sw" style="background:#2B3D5E"></i>Genuine, no alert</span>'
    '</div>', unsafe_allow_html=True)

answer.markdown(
    f"**Read the squares.** Out of 1,000 transactions, {frauds} are frauds and the system "
    f"flags {caught} of them. But it also flags {false_alarms} of the {inr(1000 - frauds)} "
    f"genuine ones. {catch} per cent of a small number is far smaller than "
    f"{false_alarm:g} per cent of a very large number. The system is not bad. "
    f"Frauds are rare.")

# ---------------------------------------------------------------- the desk
st.markdown("### What it means for your review desk")
volume = volume_lakh * 100_000
alerts_m = volume * (p * tpr + (1 - p) * fpr)
false_m = volume * (1 - p) * fpr
minutes = st.slider("Minutes to review one alert", 5, 30, 10)
staff = alerts_m * minutes / (22 * 7 * 60)   # 22 working days, 7 hours a day

a, b, c = st.columns(3)
a.markdown(f'<div class="stat">{inr(alerts_m)}</div><div class="statlbl">alerts a month</div>',
           unsafe_allow_html=True)
b.markdown(f'<div class="stat">{inr(false_m)}</div><div class="statlbl">genuine customers stopped</div>',
           unsafe_allow_html=True)
c.markdown(f'<div class="stat">{staff:,.0f}</div><div class="statlbl">reviewers needed full time</div>',
           unsafe_allow_html=True)

st.markdown(
    "**Try this.** Leave fraud at 6 and push “caught” to 99 per cent: almost nothing changes. "
    "Now bring false alarms down to 1 per cent. That is the slider that moves the answer, "
    "and the one to press the vendor on.")

# ---------------------------------------------------------------- book
st.divider()
left, right = st.columns([1, 2.4])
with left:
    st.image("book2_cover.jpg", width=190)
with right:
    st.markdown('<div class="kicker">From the book</div>', unsafe_allow_html=True)
    st.markdown("#### Statistics for Bankers and Finance Professionals\n"
                "*The Thinking Behind Machine Learning*  \nby Pushpraj Singh")
    st.markdown("Lesson 8 builds this from 20,000 card transactions in a few lines of Python, "
                "then gives you the one rule that gets it right every time. "
                "Thirty-one lessons, every example from a bank.")
    st.link_button("Get the book on Amazon", BOOK2_URL, type="primary")
    st.markdown(f'<p class="muted">The whole series: <a href="{AUTHOR_URL}" '
                f'style="color:#E0A526">Bankers and Finance Professionals</a></p>',
                unsafe_allow_html=True)

st.caption("Illustrative figures, as in the book. No real customer or bank data is used.")
