"""
app.py
------
ReviewPulse AI - Streamlit app.

Type a review, get its sentiment, and every prediction is saved to PostgreSQL.

Run:
    streamlit run app.py
"""
import html
import os
import sys

import pandas as pd
import streamlit as st

sys.path.append(os.path.join(os.path.dirname(__file__), "src"))

from db import get_predictions, save_prediction
from download_models import download_models
from predict_transformer import TransformerSentimentPredictor
from styles import inject_css, render_header, render_result_card, sentiment_color

st.set_page_config(
    page_title="ReviewPulse AI",
    page_icon="💬",
    layout="centered",
    initial_sidebar_state="expanded",
)
inject_css()

SAMPLES = [
    "Absolutely love this product, best purchase I've made all year!",
    "Terrible quality, broke within a week, avoid this seller.",
    "It's fine, does what it says but nothing more.",
]

if "history" not in st.session_state:
    st.session_state["history"] = []  # list of {"text", "sentiment"}
if "review_text" not in st.session_state:
    st.session_state["review_text"] = ""


def set_sample(text: str) -> None:
    st.session_state["review_text"] = text


# ----------------------------------------------------------------------
# Model loading (the download only matters on a fresh deploy)
# ----------------------------------------------------------------------
@st.cache_resource
def setup():
    download_models()


@st.cache_resource
def load_predictor():
    return TransformerSentimentPredictor()


try:
    setup()
    predictor = load_predictor()
    model_loaded = True
except Exception as e:
    print(f"Error loading model: {e}")
    model_loaded = False


# ----------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------
with st.sidebar:
    st.markdown("### About")
    st.write(
        "A DistilBERT model fine-tuned on customer reviews. "
        "It reads a review and predicts **Positive**, **Neutral** or **Negative**."
    )

    st.divider()
    st.markdown("### Try a sample")
    for s in SAMPLES:
        st.button(s, key=f"sample_{s}", on_click=set_sample, args=(s,), width="stretch")


# ----------------------------------------------------------------------
# Main page
# ----------------------------------------------------------------------
render_header()

if not model_loaded:
    st.error(
        "Model files not found. Run `python src/train_transformer.py` first "
        "to train the model, then restart the app."
    )
    st.stop()

with st.container(border=True):
    text_input = st.text_area(
        "Customer review",
        key="review_text",
        height=130,
        placeholder="e.g. Delivery was quick and the quality is better than I expected.",
        label_visibility="collapsed",
    )
    c1, c2 = st.columns([1, 3])
    predict_clicked = c1.button("Predict", type="primary", width="stretch")
    c2.caption(f"{len(text_input)} characters")

if predict_clicked:
    if not text_input.strip():
        st.warning("Please enter a review first.")
    else:
        with st.spinner("Analyzing..."):
            result = predictor.predict(text_input)

        try:
            save_prediction(text_input, result["sentiment"], result["probabilities"])
        except Exception as e:
            st.caption(f"Not saved to the database ({type(e).__name__}).")

        st.session_state["history"].append(
            {"text": text_input.strip()[:60], "sentiment": result["sentiment"]}
        )
        render_result_card(result["sentiment"], result["confidence"], result["probabilities"])


# ----------------------------------------------------------------------
# Saved predictions (read back from PostgreSQL)
# ----------------------------------------------------------------------
st.divider()
with st.expander("Saved predictions (from the database)"):
    try:
        saved_df = get_predictions(200)
        if saved_df.empty:
            st.caption("Nothing saved yet.")
        else:
            st.dataframe(saved_df, width="stretch", hide_index=True)
    except Exception as e:
        st.caption(f"Could not load saved predictions ({type(e).__name__}).")


# ----------------------------------------------------------------------
# Sidebar: recent predictions (drawn last so it includes the prediction just made)
# ----------------------------------------------------------------------
with st.sidebar:
    st.divider()
    st.markdown("### Recent predictions")
    if st.session_state["history"]:
        for item in reversed(st.session_state["history"][-5:]):
            st.markdown(
                '<div class="rp-hist">'
                f'<span class="rp-hist-text">{html.escape(item["text"])}</span>'
                f'<b style="color:{sentiment_color(item["sentiment"])}">{item["sentiment"]}</b>'
                "</div>",
                unsafe_allow_html=True,
            )
        if st.button("Clear", width="stretch"):
            st.session_state["history"] = []
            st.rerun()
    else:
        st.caption("Your last few predictions will show up here.")