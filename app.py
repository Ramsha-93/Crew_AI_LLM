"""Tasdeeq: Streamlit UI."""
import html
import os

from dotenv import load_dotenv
import streamlit as st

load_dotenv()

from core.crew import FinalReport, verify
st.set_page_config(page_title="Tasdeeq: forward check karo", page_icon="🔎", layout="centered")

STATUS = {
    "confirmed": ("Sahi", "#1F7A4D"),
    "false": ("Jhoot", "#C8372D"),
    "misleading": ("Gumrah-kun", "#B7791F"),
    "unverified": ("Verify nahi hua", "#5B6475"),
}
LANGS = {
    "Roman Urdu": ("Roman Urdu", False),
    "اردو": ("Urdu (Nastaliq script)", True),
    "English": ("English", False),
}
EXAMPLES = {
    "Sehat ka nuskha": "Aaj subah khali pait lehsun aur sharbat-e-limu peene se 3 din mein sugar hamesha ke liye khatam. "
                       "Doctors yeh raaz nahi batate. Zyada se zyada share karein!",
    "Sarkari elaan": "BREAKING: Hukumat ne elaan kiya hai ke kal se sab bijli ke bill maaf. "
                     "Kal tak apna meter number is link par bhej dein.",
}

st.markdown(
    """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@500;700;800&family=DM+Sans:wght@400;500;700&family=Noto+Nastaliq+Urdu:wght@400;600&display=swap');
:root { --ink:#14213D; --paper:#F4F7F5; --card:#FFFFFF; --line:#D5DDD8; --muted:#5B6475; }
html, body, [class*="css"], .stApp { font-family:'DM Sans',sans-serif; color:var(--ink); }
.stApp { background:var(--paper); }
#MainMenu, footer, header { visibility:hidden; }
.block-container { max-width:760px; padding-top:2.2rem; }
h1.brand { font-family:'Bricolage Grotesque',sans-serif; font-weight:800; font-size:3rem; letter-spacing:-0.03em; margin:0; }
.brand-ur { font-family:'Noto Nastaliq Urdu',serif; font-size:1.5rem; color:var(--muted); margin-right:.6rem; }
.tag { color:var(--muted); font-size:1.05rem; margin:.3rem 0 1.4rem; max-width:34rem; line-height:1.5; }
.stTextArea textarea { background:var(--card); border:1.5px solid var(--line); border-radius:14px; font-size:1rem; color:var(--ink); }
.stTextArea textarea:focus { border-color:var(--ink); box-shadow:0 0 0 3px rgba(20,33,61,.12); }
.stButton > button { border-radius:10px; font-weight:700; border:1.5px solid var(--ink); }
.stButton > button[kind="primary"] { background:var(--ink); color:#fff; padding:.6rem 1.4rem; }
.stButton > button:focus-visible { outline:3px solid #7aa7ff; outline-offset:2px; }
.verdict { background:var(--card); border:1.5px solid var(--line); border-radius:16px; padding:1.4rem 1.5rem; margin:1.4rem 0 1rem;
  display:flex; gap:1.4rem; align-items:center; }
.stamp { flex:none; border:4px solid; border-radius:10px; padding:.35rem .9rem; font-family:'Bricolage Grotesque',sans-serif;
  font-weight:800; font-size:1.7rem; transform:rotate(-5deg); letter-spacing:.01em; text-align:center; line-height:1.1; }
.verdict .meta { color:var(--muted); font-size:.9rem; margin-top:.3rem; }
.verdict .head { font-size:1.15rem; font-weight:700; line-height:1.4; }
.claim { background:var(--card); border:1.5px solid var(--line); border-left-width:6px; border-radius:12px; padding:1rem 1.2rem; margin:.7rem 0; }
.claim .t { font-weight:700; margin-bottom:.35rem; }
.claim .pill { display:inline-block; font-weight:700; font-size:.85rem; padding:.1rem .6rem; border-radius:99px; color:#fff; margin-right:.5rem; }
.claim .src { font-size:.85rem; margin-top:.5rem; word-break:break-all; }
.claim a { color:var(--ink); }
.rtl { direction:rtl; text-align:right; font-family:'Noto Nastaliq Urdu',serif; line-height:2.2; }
.note { color:var(--muted); font-size:.85rem; margin-top:1.6rem; border-top:1px solid var(--line); padding-top:1rem; }
@media (max-width:560px){ .verdict{flex-direction:column; align-items:flex-start;} h1.brand{font-size:2.3rem;} }
</style>
""",
    unsafe_allow_html=True,
)

st.markdown('<h1 class="brand"><span class="brand-ur">تصدیق</span>Tasdeeq</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="tag">WhatsApp ka forward yahan paste karo. Hum claims alag karke web par saboot dhoondhte hain '
    "aur aasan zaban mein bataate hain kya sahi hai.</p>",
    unsafe_allow_html=True,
)

with st.sidebar:
    st.subheader("Settings")
    lang_key = st.radio("Response language", list(LANGS), index=0)
    st.caption("How it works")
    st.markdown(
        "1. **Claim Extractor** identifies checkable claims\n"
        "2. **Researcher** searches the web for evidence\n"
        "3. **Skeptic Judge** weighs the evidence\n"
        "4. **Urdu Explainer** writes the result in simple language"
    )

if "msg" not in st.session_state:
    st.session_state.msg = ""

cols = st.columns(len(EXAMPLES))
for col, (label, text) in zip(cols, EXAMPLES.items()):
    if col.button(f"Misal: {label}", use_container_width=True):
        st.session_state.msg = text

message = st.text_area("Forward message", key="msg", height=170, placeholder="Yahan message paste karo...",
                       label_visibility="collapsed")
go = st.button("Tasdeeq karo", type="primary")


def render(report: FinalReport, rtl: bool) -> None:
    cls = "rtl" if rtl else ""
    label, color = STATUS[report.overall_verdict]
    st.markdown(
        f'<div class="verdict"><div class="stamp" style="color:{color};border-color:{color}">{label}</div>'
        f'<div><div class="head {cls}">{html.escape(report.headline)}</div>'
        f'<div class="meta">Bharosa: {report.confidence}</div></div></div>',
        unsafe_allow_html=True,
    )
    for c in report.claims:
        s_label, s_color = STATUS[c.status]
        srcs = "".join(
            f'<div><a href="{html.escape(u)}" target="_blank" rel="noopener">{html.escape(u)}</a></div>'
            for u in c.sources if u.startswith("http")
        )
        st.markdown(
            f'<div class="claim" style="border-left-color:{s_color}">'
            f'<div class="t {cls}"><span class="pill" style="background:{s_color}">{s_label}</span>{html.escape(c.claim)}</div>'
            f'<div class="{cls}">{html.escape(c.explanation)}</div>'
            f'{"<div class=src>" + srcs + "</div>" if srcs else ""}</div>',
            unsafe_allow_html=True,
        )
    st.markdown("**Family group mein bhejne ke liye**")
    st.code(report.share_message, language=None)


if go:
    if not message.strip():
        st.warning("Pehle koi message paste karo.")
    elif not os.getenv("CREWAI_API_KEY"):
        st.error("Groq API key nahi mili. `.env` file mein `CREWAI_API_KEY` set karo.")
    else:
        language, rtl = LANGS[lang_key]
        try:
            with st.status("Agents kaam kar rahe hain: claims nikalna, saboot dhoondhna, tolna...", expanded=False) as status:
                report = verify(message.strip(), language)
                status.update(label="Tasdeeq mukammal", state="complete")
            render(report, rtl)
        except Exception as exc:
            st.error(f"Kuch masla hua: {exc}. Dobara try karo ya model/key check karo.")

st.markdown(
    '<div class="note">Yeh AI tool hai aur ghalti kar sakta hai. Ise madadgar samjho, aakhri faisla nahi. '
    "Sehat ya qanooni maamlay mein mahir se zaroor poochho.</div>",
    unsafe_allow_html=True,
)
