# Tasdeeq (تصدیق)

WhatsApp forwards ko CrewAI agents se verify karne wala Streamlit app. App claims nikalti hai, web par evidence search karti hai, aur natija Roman Urdu, Urdu, ya English mein dikhati hai.

## Requirements

- Python 3.10-3.13
- Groq API key

## Setup

Project folder mein virtual environment banao aur dependencies install karo:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

`.env` file project root mein banao:

```dotenv
CREWAI_API_KEY=your_groq_api_key
TASDEEQ_FALLBACK_MODEL=groq/openai/gpt-oss-120b
```

`TASDEEQ_FALLBACK_MODEL` optional hai; default model `groq/openai/gpt-oss-120b` hai. Apni API key GitHub par commit ya share na karein.

## Run

Virtual environment active hone par:

```powershell
python -m streamlit run app.py
```

Ya Windows par environment activate kiye baghair:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Browser mein `http://localhost:8501` kholen. Server chalte waqt terminal khula rehna chahiye. `crewai run` na chalayein: yeh project CrewAI CLI scaffold nahi hai; CrewAI yahan Python library ke taur par use hoti hai.

## Deployment

Deployment host ke environment mein `CREWAI_API_KEY` set karein. `.env` file local development ke liye hai aur GitHub par upload nahi honi chahiye.

## Project structure

```text
app.py              # Streamlit UI
core/crew.py        # CrewAI agents, tasks, and web search tool
requirements.txt    # Python dependencies
```
