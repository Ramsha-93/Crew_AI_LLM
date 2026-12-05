"""Tasdeeq: WhatsApp forward verification crew (CrewAI)."""
import os
from typing import List, Literal

from crewai import LLM, Agent, Crew, Process, Task
from crewai.tools import tool
from dotenv import load_dotenv
from pydantic import BaseModel, Field

from ddgs import DDGS

load_dotenv()


Status = Literal["confirmed", "false", "misleading", "unverified"]


# ---------- Structured output (UI isi se cards banata hai) ----------
class ClaimResult(BaseModel):
    claim: str = Field(description="Forward se nikala hua ek claim, chhota aur saaf")
    status: Status
    explanation: str = Field(description="Is claim ka verdict aasan zaban mein, 1-3 jumlay")
    sources: List[str] = Field(default_factory=list, description="Sirf wo URLs jo search mein mile")


class FinalReport(BaseModel):
    overall_verdict: Status
    confidence: Literal["high", "medium", "low"]
    headline: str = Field(description="Ek line ka nateeja")
    claims: List[ClaimResult]
    share_message: str = Field(description="Family group mein forward karne ke liye chhota jawab")


# ---------- Tool ----------
@tool("web_search")
def web_search(query: str) -> str:
    """Web par search karo. Title, URL aur snippet wapas karta hai."""
    try:
        results = DDGS().text(query, max_results=6)
    except Exception as exc:
        return f"Search fail hui: {exc}"
    if not results:
        return "Koi result nahi mila."
    return "\n\n".join(
        f"- {r.get('title')}\n  URL: {r.get('href')}\n  {r.get('body')}" for r in results
    )

def _llm() -> LLM:
    model = os.getenv("TASDEEQ_FALLBACK_MODEL")

    return LLM(
        model=model or "groq/openai/gpt-oss-120b",
        api_key=os.getenv("CREWAI_API_KEY"),
        temperature=0.2
    )

def build_crew() -> Crew:
    llm = _llm()

    extractor = Agent(
        role="Claim Extractor",
        goal="Forward message se wo claims alag karna jinhein check kiya ja sakta hai",
        backstory=(
            "Tum ek editor ho. Tum rai aur jazbaat ko nazarandaz karke sirf wo "
            "factual claims nikalte ho jinhein sach ya jhoot sabit kiya ja sakta hai."
        ),
        llm=llm, allow_delegation=False, verbose=False,
    )
    researcher = Agent(
        role="Evidence Researcher",
        goal="Har claim ke liye bharosemand sources se saboot dhoondhna",
        backstory=(
            "Tum ek investigative researcher ho. Sehat ke claims ke liye WHO/NIH/health "
            "ministry, sarkari claims ke liye official sites, aur khabron ke liye kai "
            "news sources dekhte ho. Tum kabhi URL ya hawala apni taraf se nahi banate."
        ),
        tools=[web_search],
        llm=llm, allow_delegation=False, verbose=False, max_iter=3,
    )
    judge = Agent(
        role="Skeptic Judge",
        goal="Saboot tol kar har claim ka imandaar verdict dena",
        backstory=(
            "Tum shakki mizaj ke fact-checker ho. Agar saboot kaafi nahi to saaf kehte ho "
            "'verify nahi ho saka'. Tum andaza lagakar kisi claim ko sahi ya ghalat nahi kehte."
        ),
        llm=llm, allow_delegation=False, verbose=False,
    )
    writer = Agent(
        role="Urdu Explainer",
        goal="Nateeja aisi zaban mein likhna jo ammi abbu bhi samajh lein",
        backstory="Tum ek saaf aur narm lehje ke likhari ho. Tum mushkil alfaaz se bachte ho.",
        llm=llm, allow_delegation=False, verbose=False,
    )

    t_extract = Task(
        description=(
            "Yeh forward message parho:\n\n---\n{message}\n---\n\n"
            "Isse zyada se zyada 5 alag, checkable claims nikalo (raiy ya dua jaisi cheezein chhod do). "
            "Har claim ek chhoti line mein likho."
        ),
        expected_output="Numbered list of short factual claims.",
        agent=extractor,
    )
    t_research = Task(
        description=(
            "Upar di gayi har claim ke liye web_search tool se saboot dhoondho. Har claim ke liye "
            "kam az kam ek search karo (English aur Urdu/Roman Urdu dono try karo agar zaroorat ho). "
            "Likho: kya sources support karte hain, kya contradict karte hain, aur URLs. "
            "Sirf wohi URLs likho jo search results mein aaye."
        ),
        expected_output="Har claim ke neeche supporting/contradicting evidence aur URLs.",
        agent=researcher,
        context=[t_extract],
    )
    t_judge = Task(
        description=(
            "Evidence dekh kar har claim ko ek status do: confirmed, false, misleading, ya unverified. "
            "Qaida: agar mazboot aur bharosemand saboot nahi mila to 'unverified'. "
            "Phir poore message ka overall_verdict aur confidence (high/medium/low) batao."
        ),
        expected_output="Claim-wise status, wajah, aur overall verdict with confidence.",
        agent=judge,
        context=[t_extract, t_research],
    )
    t_write = Task(
        description=(
            "Judge ke nateeje ko final report mein badlo. Likhne ki zaban: {language}. "
            "headline, har claim ki explanation, aur share_message in sab ko isi zaban mein likho. "
            "claim ka text aur sources ke URLs jaisay hain waisay hi rakho. "
            "share_message chhota ho (3-4 jumlay), narm lehja, aur usmein 'forward karne se pehle "
            "tasdeeq kar lein' wali baat ho. Sirf wohi sources do jo research mein aaye."
        ),
        expected_output="Structured FinalReport.",
        agent=writer,
        context=[t_extract, t_research, t_judge],
        output_pydantic=FinalReport,
    )

    return Crew(
        agents=[extractor, researcher, judge, writer],
        tasks=[t_extract, t_research, t_judge, t_write],
        process=Process.sequential,
        verbose=True,
    )


def verify(message: str, language: str = "Roman Urdu") -> FinalReport:
    result = build_crew().kickoff(inputs={"message": message, "language": language})
    if result.pydantic is None:
        raise ValueError("Crew ne structured report nahi di. Dobara try karo.")
    return result.pydantic
