"""
styles.py
---------
Look and feel for the ReviewPulse AI app: CSS plus two small HTML helpers.
Theme-neutral (semi-transparent greys + three sentiment colours), so it works
in both Streamlit's light and dark themes.
"""
import streamlit as st

ORDER = ["Positive", "Neutral", "Negative"]

SENTIMENT_META = {
    "Positive": {"emoji": "😊", "color": "#10b981"},
    "Neutral": {"emoji": "😐", "color": "#f59e0b"},
    "Negative": {"emoji": "😞", "color": "#ef4444"},
}
FALLBACK_META = {"emoji": "🤔", "color": "#94a3b8"}

CUSTOM_CSS = """
<style>
    footer {visibility: hidden;}

    .block-container {max-width: 760px; padding-top: 2rem; padding-bottom: 3rem;}

    /* ---------- Header ---------- */
    .rp-hero {display: flex; align-items: center; gap: 0.9rem; margin-bottom: 1.4rem;}
    .rp-logo {
        width: 48px; height: 48px; border-radius: 14px;
        display: flex; align-items: center; justify-content: center;
        font-size: 1.5rem;
        background: linear-gradient(135deg, #0ea5a4, #10b981);
        box-shadow: 0 6px 16px rgba(14,165,164,0.30);
    }
    .rp-title {font-size: 2.05rem; font-weight: 800; line-height: 1.1; margin: 0; letter-spacing: -0.02em;}
    .rp-sub {margin: 0.2rem 0 0 0; opacity: 0.7; font-size: 0.98rem;}

    /* ---------- Buttons ---------- */
    div.stButton > button[kind="primary"] {
        background: linear-gradient(135deg, #0ea5a4, #10b981);
        border: none; color: #fff; font-weight: 700;
        border-radius: 10px; padding: 0.5rem 1.2rem;
        box-shadow: 0 4px 12px rgba(14,165,164,0.30);
    }
    div.stButton > button[kind="primary"]:hover {filter: brightness(1.07);}
    div.stButton > button[kind="secondary"] {border-radius: 10px; font-size: 0.85rem;}

    /* ---------- Result card ---------- */
    .rp-result {
        border: 1px solid rgba(128,128,128,0.28);
        border-top: 5px solid var(--c);
        border-radius: 14px; padding: 1.2rem 1.4rem; margin-top: 1rem;
        background: rgba(128,128,128,0.06);
        animation: rpfade 0.35s ease-out;
    }
    .rp-result-head {display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 0.5rem;}
    .rp-label {font-size: 1.75rem; font-weight: 800; color: var(--c);}
    .rp-conf {font-size: 0.95rem; opacity: 0.85;}
    .rp-prob-row {
        display: grid; grid-template-columns: 78px 1fr 56px;
        align-items: center; gap: 0.7rem; margin-top: 0.6rem; font-size: 0.9rem;
    }
    .rp-track {height: 10px; border-radius: 999px; background: rgba(128,128,128,0.22); overflow: hidden;}
    .rp-fill {height: 100%; border-radius: 999px;}
    .rp-val {text-align: right; font-variant-numeric: tabular-nums;}

    @keyframes rpfade {
        from {opacity: 0; transform: translateY(6px);}
        to {opacity: 1; transform: translateY(0);}
    }

    /* ---------- Sidebar: recent predictions ---------- */
    .rp-hist {
        display: flex; justify-content: space-between; gap: 0.6rem;
        font-size: 0.85rem; padding: 0.4rem 0;
        border-bottom: 1px solid rgba(128,128,128,0.2);
    }
    .rp-hist-text {opacity: 0.8; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;}
</style>
"""


def sentiment_color(label: str) -> str:
    return SENTIMENT_META.get(label, FALLBACK_META)["color"]


def inject_css() -> None:
    st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


def render_header() -> None:
    st.markdown(
        '<div class="rp-hero"><div class="rp-logo">💬</div><div>'
        '<h1 class="rp-title">ReviewPulse AI</h1>'
        '<p class="rp-sub">Paste a customer review and see how it feels: Positive, Neutral or Negative.</p>'
        "</div></div>",
        unsafe_allow_html=True,
    )


def render_result_card(sentiment: str, confidence: float, probabilities: dict) -> None:
    meta = SENTIMENT_META.get(sentiment, FALLBACK_META)
    rows = []
    for label in ORDER:
        p = float(probabilities.get(label, 0.0))
        rows.append(
            '<div class="rp-prob-row">'
            f"<span>{label}</span>"
            f'<div class="rp-track"><div class="rp-fill" style="width:{p * 100:.1f}%;'
            f'background:{SENTIMENT_META[label]["color"]};"></div></div>'
            f'<span class="rp-val">{p:.1%}</span>'
            "</div>"
        )
    st.markdown(
        f'<div class="rp-result" style="--c:{meta["color"]};">'
        '<div class="rp-result-head">'
        f'<div class="rp-label">{meta["emoji"]} {sentiment}</div>'
        f'<div class="rp-conf">Confidence <b>{confidence:.1%}</b></div>'
        "</div>"
        f'{"".join(rows)}</div>',
        unsafe_allow_html=True,
    )