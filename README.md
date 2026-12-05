# Tasdeeq (تصدیق)
WhatsApp forwards ko CrewAI agents se verify karne wala Streamlit app.

## Setup
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Windows PowerShell:
```powershell
.\.venv\Scripts\Activate.ps1
```

In the project-root `.env` file, set `AGENT_API_KEY` to your Groq API key.
The model is read from `TASDEEQ_MODEL`, or `TASDEEQ_FALLBACK_MODEL` if the
first is not set; the default is `groq/llama-3.3-70b-versatile`.

```bash
streamlit run app.py
```
Python 3.10 se 3.13 tak chalta hai (CrewAI ki requirement dekh lena).

## Structure
```
tasdeeq/
├── app.py          # Streamlit UI
├── core/crew.py    # 4 agents + 4 tasks + search tool
├── requirements.txt
```

## Deploy (free)
Code GitHub par daalo (.env nahi), phir Streamlit Community Cloud mein repo connect karo
aur `GROQ_API_KEY` ko "Secrets" mein rakho.
