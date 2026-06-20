# Multi-Model Comparison Tool

Ask one question to four LLMs via OpenRouter and compare answers, speed, and cost.

## Setup

```bash
# 1. Create and activate a virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # macOS / Linux

# 2. Install dependencies
pip install -r requirements.txt

# 3. Add your OpenRouter API key
#    Edit .env and replace the placeholder:
#    OPENROUTER_API_KEY=sk-or-...your-key-here...
```

## Run — terminal

```bash
python main.py
# or pass a custom question:
python main.py "What is gradient descent?"
```

## Run — web UI

```bash
streamlit run app.py
# Opens at http://localhost:8501
```

## Project structure

```
mm/
├── .env              ← your API key (never commit this)
├── .gitignore
├── spec.md           ← what we're building and why
├── requirements.txt
├── llm.py            ← shared engine: ask(), MODELS, PRICES
├── main.py           ← terminal entry point
├── app.py            ← Streamlit web UI
└── README.md
```
