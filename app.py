import streamlit as st
from llm import ask, MODELS

st.set_page_config(page_title="Multi-Model Comparison Tool", layout="wide")
st.title("Multi-Model Comparison Tool")
st.caption("Send one question to four LLMs and compare answers, speed, and cost side by side.")

# --- Input section ---
question = st.text_area(
    "Your question",
    placeholder="e.g. Explain the difference between supervised and unsupervised learning.",
    height=100,
)

selected_models = st.multiselect(
    "Models to compare",
    options=MODELS,
    default=MODELS,
)

compare_clicked = st.button("Compare models", disabled=False)

# --- Run comparison ---
if compare_clicked:
    if not question.strip():
        st.warning("Please type a question before comparing.")
        st.stop()

    if not selected_models:
        st.warning("Select at least one model.")
        st.stop()

    with st.spinner("Asking all models — this may take a few seconds…"):
        results = []
        for model in selected_models:
            results.append(ask(question.strip(), model))

    # --- Results layout ---
    st.divider()
    st.subheader("Results")
    st.caption("Prices are illustrative estimates based on published rates; check OpenRouter for live pricing.")

    cols = st.columns(len(results))

    for col, r in zip(cols, results):
        with col:
            st.markdown(f"**{r['model']}**")
            if r["error"]:
                st.error(f"Error: {r['error']}")
            else:
                st.write(r["answer"])
                st.metric("Latency", f"{r['latency']:.2f} s")
                st.metric("Est. cost", f"${r['cost']:.5f}")
                st.caption(f"Tokens: {r['in_tokens']} in / {r['out_tokens']} out")
