from __future__ import annotations

import streamlit as st

from ipl_chat import (
    DATA_PATH,
    IPLChatError,
    IPLChatbot,
    get_api_key,
    get_dataset_overview,
    get_model_name,
)
from demo_answers import SUGGESTED_QUESTIONS, get_demo_answer

st.set_page_config(
    page_title="IPL Insights | Chat with your data",
    page_icon="🏏",
    layout="wide",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root{--navy:#10213a;--navy2:#183651;--teal:#159e9b;--cyan:#50cbc3;--muted:#718096;--line:#e5edf3;--page:#f3f6fa;}
    html,body,[class*="css"]{font-family:'DM Sans',sans-serif;}
    .stApp{background:radial-gradient(circle at 84% 0%,rgba(21,158,155,.08),transparent 27rem),var(--page);color:#18283d;}
    [data-testid="stHeader"]{background:transparent;}
    .block-container{max-width:1160px;padding-top:1.7rem;padding-bottom:5rem;}
    .brand-row{display:flex;align-items:center;gap:12px;padding:.3rem 0 1.2rem;}
    .brand-icon{width:43px;height:43px;border-radius:14px;display:flex;align-items:center;justify-content:center;background:linear-gradient(135deg,#20b7b2,#137f89);font-size:22px;box-shadow:0 8px 22px rgba(24,166,170,.24);}
    .brand-name{font-family:'Manrope',sans-serif;color:#fff;font-weight:800;letter-spacing:.02em;font-size:1.02rem;line-height:1.1;}
    .brand-sub{color:#9db1c8;text-transform:uppercase;letter-spacing:.13em;font-size:.63rem;margin-top:4px;}
    .hero{position:relative;overflow:hidden;padding:2.05rem 2.15rem 1.9rem;border-radius:23px;background:radial-gradient(circle at 92% 16%,rgba(33,196,187,.24),transparent 15rem),linear-gradient(118deg,#10213a 0%,#173452 62%,#154a58 100%);color:#fff;margin-bottom:1.15rem;box-shadow:0 14px 38px rgba(16,33,58,.13);}
    .hero-kicker{color:#77d9d2;text-transform:uppercase;letter-spacing:.17em;font-size:.67rem;font-weight:700;margin-bottom:.6rem;}
    .hero-title{font-family:'Manrope',sans-serif;font-size:clamp(2rem,4vw,3.15rem);font-weight:800;letter-spacing:-.055em;line-height:1.08;margin:0;}
    .hero-title span{color:#55d1c9;}
    .hero-copy{max-width:650px;color:#d0deeb;font-size:.95rem;line-height:1.65;margin-top:.8rem;}
    .hero-badges{display:flex;gap:8px;flex-wrap:wrap;margin-top:1.2rem;}
    .hero-badge{border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.08);border-radius:999px;color:#eaf6f8;padding:5px 10px;font-size:.69rem;font-weight:600;}
    .metric-card{background:#fff;border:1px solid var(--line);border-radius:16px;padding:1rem 1.1rem;min-height:90px;box-shadow:0 5px 18px rgba(16,33,58,.035);}
    .metric-label{color:var(--muted);font-size:.69rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em;}
    .metric-value{font-family:'Manrope',sans-serif;color:var(--navy);font-size:1.65rem;font-weight:800;line-height:1.2;margin-top:.25rem;}
    .section-heading{color:var(--navy);font-family:'Manrope',sans-serif;font-size:1.05rem;font-weight:800;margin:1.35rem 0 .25rem;}
    .section-subtitle{color:var(--muted);font-size:.83rem;margin-bottom:.9rem;}
    .stButton button{border-radius:12px;border:1px solid #dce6ee;background:#fff;color:#27415b;font-size:.81rem;font-weight:600;min-height:44px;white-space:normal;box-shadow:0 3px 12px rgba(16,33,58,.025);transition:all .15s ease;}
    .stButton button:hover{border-color:var(--teal);color:#087e82;background:#f2fbfa;}
    [data-testid="stChatMessage"]{border:1px solid #e6edf3;border-radius:17px;padding:.65rem .9rem;margin-bottom:.75rem;background:#fff;box-shadow:0 4px 14px rgba(16,33,58,.025);}
    [data-testid="stChatInput"]{border-radius:17px;}
    [data-testid="stChatInput"] textarea{border-radius:15px;border:1px solid #d8e2ec;background:#fff;}
    .status-note{border:1px solid #d9e9e8;background:#f0faf8;border-radius:12px;padding:10px 12px;color:#315f61;font-size:.78rem;line-height:1.5;}
    .footnote{text-align:center;color:#8a98a9;font-size:.72rem;margin-top:1.8rem;}
    @media(max-width:700px){.hero{padding:1.5rem 1.35rem;border-radius:18px;}.block-container{padding-top:1rem;}.hero-title{font-size:2.2rem;}}
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def read_overview():
    return get_dataset_overview(DATA_PATH)


def get_streamlit_key() -> str | None:
    key = get_api_key()
    if key:
        return key
    try:
        return st.secrets.get("GEMINI_API_KEY")
    except Exception:
        return None


try:
    overview = read_overview()
except Exception as error:
    st.error(f"Could not load the IPL dataset: {error}")
    st.stop()

api_key = get_streamlit_key()
model_name = get_model_name()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "ipl_chatbot" not in st.session_state:
    st.session_state.ipl_chatbot = None


st.markdown(
    f"""<div class="hero">
      <h1 class="hero-title">Ask the <span>IPL data.</span></h1>
      <div class="hero-copy">Explore match results, teams, players, venues and seasons.
      Ask in plain English. Answers are based on the IPL CSV included in this project.</div>
      <div class="hero-badges"><span class="hero-badge">{overview["season_start"]}–{overview["season_end"]} seasons</span>
      <span class="hero-badge">{overview["row_count"]:,} match records</span>
    </div>""",
    unsafe_allow_html=True,
)

metric_columns = st.columns(3)
for column, (label, value) in zip(
    metric_columns,
    [("MATCH RECORDS", f'{overview["row_count"]:,}'), ("DATA FIELDS", str(overview["column_count"])), ("TEAMS", str(overview["team_count"]))],
):
    with column:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown('<div class="section-heading">Your IPL data assistant</div>', unsafe_allow_html=True)


quick_question = None
sample_columns = st.columns(2)
for index, sample in enumerate(SUGGESTED_QUESTIONS):
    with sample_columns[index % 2]:
        if st.button(sample, key=f"sample_{index}", use_container_width=True):
            quick_question = sample

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

typed_question = st.chat_input(
    "Ask a custom question ",
    disabled=not api_key,
)
question = quick_question or typed_question

if question:
    prior_history = list(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            demo_answer = get_demo_answer(question)
            if demo_answer is not None:
                # Suggested homepage questions use saved, dataset-checked answers.
                # This branch intentionally makes no Gemini API call.
                st.caption("IPL Assistant")
                answer = demo_answer
                st.markdown(answer)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "source": "precomputed_demo",
                })
            else:
                if not api_key:
                    raise IPLChatError(
                        "Custom questions require a working Gemini API key. "
                        "The four suggested demo questions are available without an API call."
                    )
                if st.session_state.ipl_chatbot is None:
                    st.session_state.ipl_chatbot = IPLChatbot(
                        data_path=DATA_PATH,
                        model=model_name,
                        api_key=api_key,
                    )
                with st.spinner("Gemini is reading the IPL dataset..."):
                    answer = st.session_state.ipl_chatbot.ask(question, history=prior_history)
                st.caption("LIVE GEMINI RESPONSE")
                st.markdown(answer)
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "source": "gemini",
                })
        except IPLChatError as error:
            st.error(str(error))
            st.session_state.messages.append({"role": "assistant", "content": str(error), "source": "error"})
        except Exception as error:
            st.error(f"Something went wrong: {error}")
            st.session_state.messages.append({"role": "assistant", "content": "Something went wrong. Please try again.", "source": "error"})

st.markdown(
    '<div class="footnote">IPL Insights · Suggested demo answers are precomputed from the project CSV; custom questions use Gemini when configured.</div>',
    unsafe_allow_html=True,
)
