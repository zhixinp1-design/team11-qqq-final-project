"""Team 11 QQQ research viewer. Loads saved results and model; never trains."""
from pathlib import Path
import json
import numpy as np
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="The Next Candle | Team 11", layout="wide")

@st.cache_data
def load_assets():
    model = json.loads((ROOT / "model/logistic_model.json").read_text())
    scores = pd.read_csv(ROOT / "results/test_metrics.csv")
    monthly = pd.read_csv(ROOT / "results/monthly_scorecard.csv")
    correlations = pd.read_csv(ROOT / "results/pearson.csv")
    return model, scores, monthly, correlations

model, scores, monthly, correlations = load_assets()
st.title("The Next Candle")
st.caption("Team 11 | QQQ next same-session 15-minute direction | Historical research")
summary, descriptive, performance, interactive = st.tabs([
    "Executive Summary", "Descriptive Analytics", "Model Performance", "Interactive Prediction"
])

with summary:
    st.subheader("The indicators did not improve held-out direction accuracy")
    st.write("We analyzed 9,442 user-supplied QQQ bars across 365 regular trading sessions, "
             "from June 17, 2025 to November 27, 2026. The target compares the current close "
             "with the next close exactly 15 minutes later within the same session. After "
             "indicator warmup and removal of flat returns, 9,022 binary observations remain.")
    st.write("Technical indicators turn past prices and volume into compact summaries. "
             "The research question is whether those summaries add predictive information "
             "beyond the simple choice of always predicting the more common training class.")
    st.write("We trained one L2 logistic regression on the first 292 complete sessions, "
             "using MACD, Wilder RSI and raw trading volume. Scaling and the majority-class "
             "baseline were fixed from training data. The final 73 sessions were scored in order.")
    st.write("Logistic regression got 889 of 1,813 test calls right, versus 912 for always-up. "
             "The gap was -1.27 percentage points; a paired circular five-session bootstrap "
             "interval ranged from -4.30 to +1.78 points. This sample provides no reliable "
             "improvement. Direction accuracy does not measure trading profitability.")
    cols = st.columns(3)
    cols[0].metric("Logistic accuracy", "49.03%")
    cols[1].metric("Always-up accuracy", "50.30%")
    cols[2].metric("Test calls", "1,813")
    st.caption("The source CSV is internally audited; provider feed/adjustment metadata and "
               "independent price authentication remain unverified. This is a replication of an "
               "existing analysis, so the test period is not newly untouched data.")

with descriptive:
    st.subheader("Observed history and training data")
    for name, caption in [
        ("history.png", "QQQ close, MACD/signal and RSI are computed causally over the observed regular-session history. "
         "The dashed line marks the start of the held-out period; targets never include overnight returns."),
        ("distributions.png", "These histograms and class counts use training data only. "
         "Volume and returns have long tails, and the slight up-class majority motivates the baseline."),
        ("feature_heatmap.png", "MACD and RSI share information because both transform recent closes. "
         "Feature-to-feature correlation does not establish a relationship with future returns.")]:
        st.image(str(ROOT / "figures" / name))
        st.caption(caption)
    st.dataframe(correlations, hide_index=True)
    st.caption("Return correlations include 7,232 training observations; direction correlations use 7,209. "
               "IID p-values are descriptive diagnostics; block intervals address some serial dependence.")

with performance:
    st.subheader("Fixed model against the training-majority baseline")
    st.dataframe(scores, hide_index=True)
    st.image(str(ROOT / "figures/performance.png"))
    st.caption("The model and baseline are evaluated on the same 1,813 non-flat outcomes. "
               "AUC is close to 0.5, so the logistic scores provide little ranking separation.")
    st.image(str(ROOT / "figures/monthly.png"))
    st.dataframe(monthly, hide_index=True)
    st.caption("Bars count correct calls gained or lost relative to always-up, with different monthly denominators. "
               "August begins on the 17th and November ends on the 27th.")
    st.image(str(ROOT / "figures/accuracy_interval.png"))
    st.caption("The paired interval uses 2,000 circular five-session resamples, seed 12, and fixed predictions. "
               "It spans zero and excludes model-fitting uncertainty and trading costs.")
    st.write("Fixed replication settings: L2 logistic regression, C=1, unpenalized intercept, "
             "training population-standard-deviation scaling, probability cutoff 0.5. "
             "No hyperparameter search was performed; no best-tuned setting is claimed.")

with interactive:
    st.subheader("Explore the saved model")
    choice = st.selectbox("Prediction rule", ["Logistic regression", "Training-majority baseline"])
    labels = {"MACD_12_26": "MACD (12,26), USD", "RSI14": "Wilder RSI (14)", "Volume": "Volume (shares per bar)"}
    inputs=[]
    for i, name in enumerate(model["feature_order"]):
        kwargs = {"min_value": 0.0, "max_value": 100.0} if name == "RSI14" else ({"min_value": 0.0} if name == "Volume" else {})
        value = st.number_input(labels[name], value=float(model["mean"][i]), **kwargs)
        inputs.append(value)
    values=np.array(inputs,dtype=float)
    if not np.isfinite(values).all():
        st.error("Enter finite feature values.")
    else:
        if choice == "Logistic regression":
            z=(values-np.array(model["mean"]))/np.array(model["scale"])
            score=model["intercept"]+z@np.array(model["coefficients"])
            probability=float(np.exp(-np.logaddexp(0.,-score)))
        else:
            probability=float(model["baseline_p_up"])
        st.metric("Saved model P(up)", f"{100*probability:.2f}%")
        st.write("Direction call: **" + ("Up" if probability >= model["threshold"] else "Down") + "**")
        outside=[n for n,v in zip(model["feature_order"],values) if v<model["feature_min"][n] or v>model["feature_max"][n]]
        if outside: st.info("Outside the training range: " + ", ".join(outside))
    st.caption("Defaults are training averages. Features must be available at the current bar close; "
               "the prediction concerns the next same-session close conditional on a non-flat move. "
               "Inputs are hypothetical and can form combinations not observed in training. "
               "This viewer supplies no live quotes or trading recommendation.")
