# 🚀 FitBuddy — 4-Command Quick Start

## Prerequisites
- Python 3.8+
- A **Groq API key** (free) → https://console.groq.com

---

## Step 1 — Add your Groq API key
Edit `.env` and replace `your_groq_api_key_here` with your real key:
```
GROQ_API_KEY=gsk_xxxxxxxxxxxxxxxxxxxxxxxx
```

---

## 4 Commands to run

```bash
# 1. Create virtual environment
python -m venv venv

# 2. Activate it
source venv/bin/activate        # Mac/Linux
# OR: venv\Scripts\activate     # Windows

# 3. Install dependencies
pip install -r requirements.txt

# 4. Start the server
python main.py
```

## Done! 🎉
Open your browser: **http://localhost:8000**
Register → Login → Chat with FitBuddy!

## Features
- 💬 AI Chat — powered by Groq (llama-3.1-8b-instant)
- 🎤 Voice Input — speak your questions
- 🔊 Voice Output — hear the responses
- 🥗 Nutrition Tracking — calorie & macro info
- 💪 Workout Plans — personalized to your profile
- 🖼️ Exercise Images — visual form guides
- 💾 Memory — remembers your preferences & injuries
