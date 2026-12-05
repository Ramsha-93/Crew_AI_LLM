# Tasdeeq (تصدیق)

A Streamlit app that uses CrewAI agents to verify WhatsApp forwards. The app extracts claims, searches the web for evidence, and displays the result in Roman Urdu, Urdu, or English.

## Requirements

- Python 3.10-3.13
- Groq API key

## Setup

Create a virtual environment in the project folder and install the dependencies:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Create a `.env` file in the project root:

```dotenv
CREWAI_API_KEY=your_groq_api_key
TASDEEQ_FALLBACK_MODEL=groq/openai/gpt-oss-120b
```

`TASDEEQ_FALLBACK_MODEL` is optional. The default model is `groq/openai/gpt-oss-120b`. Do not commit or share your API key on GitHub.

## Run

With the virtual environment active:

```powershell
python -m streamlit run app.py
```

Alternatively, on Windows, run it without activating the environment:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open `http://localhost:8501` in your browser. Keep the terminal open while the server is running. Do not run `crewai run`; this project is not a CrewAI CLI scaffold. CrewAI is used as a Python library in this project.

## Deployment

Set `CREWAI_API_KEY` in the deployment host's environment variables. The `.env` file is for local development and should not be uploaded to GitHub.

## Project Structure

```text
app.py              # Streamlit UI
core/crew.py        # CrewAI agents, tasks, and web search tool
requirements.txt    # Python dependencies
```
