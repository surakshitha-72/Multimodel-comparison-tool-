import streamlit as st
from llm import ask, MODELS, PRICES

# ── Page config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Model Comparison Tool",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Global CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Dark gradient background */
.stApp {
    background: linear-gradient(135deg, #0f0c29, #302b63, #24243e);
    color: #e0e0e0;
}

/* Hero banner */
.hero {
    text-align: center;
    padding: 2.5rem 1rem 1.5rem;
}
.hero h1 {
    font-size: 2.8rem;
    font-weight: 800;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin-bottom: 0.3rem;
}
.hero p {
    color: #94a3b8;
    font-size: 1.05rem;
}

/* Input card */
.input-card {
    background: rgba(255,255,255,0.05);
    border: 1px solid rgba(255,255,255,0.1);
    border-radius: 16px;
    padding: 1.8rem 2rem;
    margin: 1rem 0 1.5rem;
    backdrop-filter: blur(10px);
}

/* Result card */
.result-card {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 14px;
    padding: 1.4rem 1.2rem;
    margin-bottom: 0.5rem;
    height: 100%;
}
.result-card.error {
    border-color: rgba(239,68,68,0.4);
    background: rgba(239,68,68,0.06);
}
.model-badge {
    display: inline-block;
    background: linear-gradient(90deg, #4f46e5, #7c3aed);
    color: white;
    border-radius: 20px;
    padding: 0.2rem 0.8rem;
    font-size: 0.75rem;
    font-weight: 600;
    margin-bottom: 0.8rem;
    letter-spacing: 0.03em;
}
.answer-text {
    color: #cbd5e1;
    font-size: 0.92rem;
    line-height: 1.65;
    margin-bottom: 1rem;
}
.metric-row {
    display: flex;
    gap: 0.6rem;
    flex-wrap: wrap;
    margin-top: 0.8rem;
}
.chip {
    background: rgba(99,102,241,0.15);
    border: 1px solid rgba(99,102,241,0.3);
    border-radius: 8px;
    padding: 0.3rem 0.7rem;
    font-size: 0.78rem;
    color: #a5b4fc;
    font-weight: 500;
}
.chip.green  { background: rgba(52,211,153,0.1); border-color: rgba(52,211,153,0.3); color: #6ee7b7; }
.chip.yellow { background: rgba(251,191,36,0.1);  border-color: rgba(251,191,36,0.3);  color: #fcd34d; }
.chip.red    { background: rgba(248,113,113,0.1); border-color: rgba(248,113,113,0.3); color: #fca5a5; }

/* Divider */
.section-divider {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.08);
    margin: 1.5rem 0;
}

/* Summary bar */
.summary-bar {
    background: rgba(255,255,255,0.04);
    border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px;
    padding: 1rem 1.5rem;
    display: flex;
    gap: 2rem;
    flex-wrap: wrap;
    margin-bottom: 1.5rem;
}
.summary-item { font-size: 0.85rem; color: #94a3b8; }
.summary-item span { color: #e2e8f0; font-weight: 600; }

/* Hide default Streamlit chrome */
#MainMenu, footer { visibility: hidden; }
header { visibility: hidden; }
</style>
""", unsafe_allow_html=True)

# ── Hero ──────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="hero">
  <h1>🤖 Multi-Model Comparison Tool</h1>
  <p>Send one question to four AI models and instantly compare their answers, speed, and cost.</p>
</div>
""", unsafe_allow_html=True)

# ── Sidebar — model info ──────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("### About the models")
    for m in MODELS:
        p = PRICES.get(m, {})
        provider, name = m.split("/", 1)
        st.markdown(f"**{name}**  \n`{provider}` · in ${p.get('in',0)}/M · out ${p.get('out',0)}/M")
        st.divider()
    st.caption("Prices are illustrative. Check openrouter.ai for live rates.")

# ── Input card ────────────────────────────────────────────────────────────────
st.markdown('<div class="input-card">', unsafe_allow_html=True)

question = st.text_area(
    "💬 Your question",
    placeholder="e.g. Explain the difference between supervised and unsupervised learning in two sentences.",
    height=110,
    label_visibility="visible",
)

col_sel, col_btn = st.columns([3, 1])
with col_sel:
    selected_models = st.multiselect(
        "Models to compare",
        options=MODELS,
        default=MODELS,
        label_visibility="visible",
    )
with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)
    compare_clicked = st.button("⚡ Compare", use_container_width=True, type="primary")

st.markdown('</div>', unsafe_allow_html=True)

# ── Validation ────────────────────────────────────────────────────────────────
if compare_clicked:
    if not question.strip():
        st.warning("Please type a question before comparing.")
        st.stop()
    if not selected_models:
        st.warning("Select at least one model.")
        st.stop()

    # ── Run calls ────────────────────────────────────────────────────────────
    progress_text = st.empty()
    progress_bar  = st.progress(0)
    results = []

    for i, model in enumerate(selected_models):
        short = model.split("/")[-1]
        progress_text.markdown(f"⏳ Asking **{short}**…")
        results.append(ask(question.strip(), model))
        progress_bar.progress((i + 1) / len(selected_models))

    progress_text.empty()
    progress_bar.empty()

    # ── Summary bar ──────────────────────────────────────────────────────────
    successful = [r for r in results if not r["error"]]
    if successful:
        fastest  = min(successful, key=lambda r: r["latency"])
        cheapest = min(successful, key=lambda r: r["cost"])
        total_cost = sum(r["cost"] for r in successful)

        st.markdown(f"""
        <div class="summary-bar">
          <div class="summary-item">Models run <span>{len(results)}</span></div>
          <div class="summary-item">Fastest <span>{fastest['model'].split('/')[-1]} ({fastest['latency']:.2f}s)</span></div>
          <div class="summary-item">Cheapest <span>{cheapest['model'].split('/')[-1]} (${cheapest['cost']:.5f})</span></div>
          <div class="summary-item">Total cost <span>${total_cost:.5f}</span></div>
        </div>
        """, unsafe_allow_html=True)

    # ── Result cards ─────────────────────────────────────────────────────────
    st.markdown("#### Results")
    cols = st.columns(len(results))

    for col, r in zip(cols, results):
        short = r["model"].split("/")[-1]
        with col:
            if r["error"]:
                st.markdown(f"""
                <div class="result-card error">
                  <div class="model-badge">❌ {short}</div>
                  <div class="answer-text" style="color:#fca5a5">{r['error'][:300]}</div>
                </div>
                """, unsafe_allow_html=True)
            else:
                # Colour-code latency chip
                lat = r["latency"]
                lat_cls = "green" if lat < 3 else ("yellow" if lat < 7 else "red")

                # Colour-code cost chip
                cost_cls = "green" if r["cost"] < 0.0001 else ("yellow" if r["cost"] < 0.001 else "red")

                answer_preview = r["answer"].replace("<", "&lt;").replace(">", "&gt;")

                st.markdown(f"""
                <div class="result-card">
                  <div class="model-badge">✨ {short}</div>
                  <div class="answer-text">{answer_preview}</div>
                  <div class="metric-row">
                    <div class="chip {lat_cls}">⏱ {lat:.2f}s</div>
                    <div class="chip {cost_cls}">💰 ${r['cost']:.5f}</div>
                    <div class="chip">🔢 {r['in_tokens']}→{r['out_tokens']} tok</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

    # ── Footnote ─────────────────────────────────────────────────────────────
    st.markdown('<hr class="section-divider">', unsafe_allow_html=True)
    st.caption("Prices are illustrative estimates based on published rates · Powered by OpenRouter")
