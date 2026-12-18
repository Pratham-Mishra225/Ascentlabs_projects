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

st.set_page_config(
    page_title="IPL Insights",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
    :root {
        --navy:#10213a; --navy2:#183651; --cyan:#18a6aa;
        --muted:#718096; --line:#e7edf3; --page:#f3f6fa;
    }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp {
        background:radial-gradient(circle at 83% 0%,rgba(24,166,170,.07),transparent 27rem),var(--page);
        color:#18283d;
    }
    [data-testid="stHeader"] { background:transparent; }
    .block-container { max-width:1180px; padding-top:2rem; padding-bottom:7rem; }
    [data-testid="stSidebar"] { background:var(--navy); border-right:1px solid rgba(255,255,255,.08); }
    [data-testid="stSidebar"] * { color:#eaf0f7; }
    [data-testid="stSidebar"] [data-testid="stMetricValue"] { color:#fff; }
    [data-testid="stSidebar"] [data-testid="stMetricLabel"] { color:#a8bbd0; }
    [data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.14); }
    [data-testid="stSidebar"] .stButton button {
        border:1px solid rgba(255,255,255,.2); background:rgba(255,255,255,.07); color:#fff;
    }
    [data-testid="stSidebar"] .stButton button:hover {
        border-color:var(--cyan); background:rgba(24,166,170,.18);
    }
    .brand-row { display:flex; align-items:center; gap:12px; padding:.25rem 0 1.1rem; }
    .brand-icon {
        width:42px;height:42px;border-radius:13px;display:flex;align-items:center;justify-content:center;
        background:linear-gradient(135deg,#20b7b2,#13858e);color:white;font-size:21px;
        box-shadow:0 8px 22px rgba(24,166,170,.24);
    }
    .brand-name { font-family:'Manrope',sans-serif;color:white;font-weight:800;letter-spacing:.02em;font-size:1.02rem;line-height:1.1; }
    .brand-sub { color:#9db1c8;text-transform:uppercase;letter-spacing:.13em;font-size:.64rem;margin-top:4px; }
    .sidebar-label { color:#8da4bd;font-size:.67rem;text-transform:uppercase;letter-spacing:.14em;font-weight:700;margin:1.1rem 0 .65rem; }
    .status-chip {
        display:inline-flex;align-items:center;gap:7px;padding:6px 10px;border-radius:999px;
        color:#d8f7f2;background:rgba(24,166,170,.16);border:1px solid rgba(24,166,170,.3);
        font-size:.74rem;font-weight:600;
    }
    .status-dot { width:7px;height:7px;border-radius:50%;background:#39d6b1;display:inline-block; }
    .hero {
        position:relative;overflow:hidden;padding:2rem 2.1rem 1.9rem;border-radius:22px;
        background:radial-gradient(circle at 92% 16%,rgba(33,196,187,.24),transparent 15rem),
        linear-gradient(118deg,#10213a 0%,#173452 62%,#154a58 100%);
        color:#fff;margin-bottom:1.15rem;box-shadow:0 14px 38px rgba(16,33,58,.14);
    }
    .hero:after {
        content:"";position:absolute;width:260px;height:260px;right:7%;bottom:-205px;
        border:1px solid rgba(255,255,255,.14);border-radius:50%;
        box-shadow:0 0 0 28px rgba(255,255,255,.025),0 0 0 58px rgba(255,255,255,.02);
    }
    .hero-kicker { color:#77d9d2;text-transform:uppercase;letter-spacing:.17em;font-size:.68rem;font-weight:700;margin-bottom:.55rem; }
    .hero-title { font-family:'Manrope',sans-serif;font-size:clamp(2rem,4vw,3.15rem);font-weight:800;letter-spacing:-.055em;line-height:1.08;margin:0; }
    .hero-title span { color:#55d1c9; }
    .hero-copy { max-width:620px;color:#d0deeb;font-size:.96rem;line-height:1.6;margin-top:.75rem; }
    .hero-badges { display:flex;gap:8px;flex-wrap:wrap;margin-top:1.15rem; }
    .hero-badge { border:1px solid rgba(255,255,255,.18);background:rgba(255,255,255,.08);border-radius:999px;color:#eaf6f8;padding:5px 10px;font-size:.70rem;font-weight:600; }
    .metric-card {
        background:white;border:1px solid var(--line);border-radius:16px;padding:1rem 1.1rem;
        min-height:92px;box-shadow:0 5px 18px rgba(16,33,58,.035);
    }
    .metric-label { color:var(--muted);font-size:.72rem;font-weight:700;text-transform:uppercase;letter-spacing:.1em; }
    .metric-value { font-family:'Manrope',sans-serif;color:var(--navy);font-size:1.65rem;font-weight:800;line-height:1.2;margin-top:.25rem; }
    .section-heading { color:var(--navy);font-family:'Manrope',sans-serif;font-size:1.03rem;font-weight:800;margin:1.25rem 0 .25rem; }
    .section-subtitle { color:var(--muted);font-size:.83rem;margin-bottom:.85rem; }
    .stButton button {
        border-radius:12px;border:1px solid #dce6ee;background:white;color:#27415b;
        font-size:.82rem;font-weight:600;min-height:43px;white-space:normal;
        box-shadow:0 3px 12px rgba(16,33,58,.025);transition:all .15s ease;
    }
    .stButton button:hover { border-color:var(--cyan);color:#087e82;background:#f2fbfa; }
    [data-testid="stChatMessage"] {
        border:1px solid #e6edf3;border-radius:17px;padding:.65rem .9rem;margin-bottom:.75rem;
        background:#fff;box-shadow:0 4px 14px rgba(16,33,58,.025);
    }
    [data-testid="stChatInput"] { border-radius:17px; }
    [data-testid="stChatInput"] textarea { border-radius:15px;border:1px solid #d8e2ec;background:#fff; }
    .footnote { text-align:center;color:#8a98a9;font-size:.72rem;margin-top:1.6rem; }
    .small-note { color:#9fb2c6;font-size:.72rem;line-height:1.5; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def read_overview():
    return get_dataset_overview(DATA_PATH)


def read_secret_key() -> str | None:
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

api_key = read_secret_key()
model_name = get_model_name()

if "messages" not in st.session_state:
    st.session_state.messages = []
if "ipl_chatbot" not in st.session_state:
    st.session_state.ipl_chatbot = None

# Sidebar
with st.sidebar:
    st.markdown(
        """
        <div class="brand-row">
            <div class="brand-icon">🏏</div>
            <div><div class="brand-name">IPL INSIGHTS</div>
            <div class="brand-sub">Gemini data assistant</div></div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if st.button("＋  New conversation", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

    st.markdown('<div class="sidebar-label">Dataset overview</div>', unsafe_allow_html=True)
    st.metric("Matches in file", f'{overview["row_count"]:,}')
    left, right = st.columns(2)
    with left:
        st.metric("Seasons", overview["season_count"])
    with right:
        st.metric("Teams", overview["team_count"])

    if overview["season_start"] and overview["season_end"]:
        st.caption(f'Season range: {overview["season_start"]}–{overview["season_end"]}')
    st.caption(f'{overview["column_count"]} columns · {overview["file_size_kb"]} KB')
    with st.expander("See dataset fields"):
        st.write(", ".join(overview["columns"]))

    st.markdown('<div class="sidebar-label">Connection</div>', unsafe_allow_html=True)
    if api_key:
        st.markdown(
            '<span class="status-chip"><span class="status-dot"></span> API key detected</span>',
            unsafe_allow_html=True,
        )
    else:
        st.warning("Gemini API key not found.")
        st.caption("Add GEMINI_API_KEY to a .env file, then restart the app.")

    st.markdown('<div class="sidebar-label">Model</div>', unsafe_allow_html=True)
    st.code(model_name, language=None)
    st.markdown("---")
    st.markdown(
        '<div class="small-note">Answers are generated by Gemini from the supplied CSV. '
        'The model can make mistakes, especially with exact counts and rankings.</div>',
        unsafe_allow_html=True,
    )

# Main page
st.markdown(
    f"""
    <div class="hero">
        <div class="hero-kicker">Cricket data · Natural language · Gemini AI</div>
        <h1 class="hero-title">Ask the <span>IPL data.</span></h1>
        <div class="hero-copy">
            Explore match results, teams, players, venues and seasons.
            Ask in plain English. Answers are based on the IPL CSV in this project.
        </div>
        <div class="hero-badges">
            <span class="hero-badge">{overview["season_start"]}–{overview["season_end"]} seasons</span>
            <span class="hero-badge">{overview["row_count"]:,} match records</span>
            <span class="hero-badge">Powered by Gemini</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

metric_cols = st.columns(3)
metrics = [
    ("MATCH RECORDS", f'{overview["row_count"]:,}'),
    ("DATA FIELDS", str(overview["column_count"])),
    ("TEAMS", str(overview["team_count"])),
]
for col, (label, value) in zip(metric_cols, metrics):
    with col:
        st.markdown(
            f'<div class="metric-card"><div class="metric-label">{label}</div>'
            f'<div class="metric-value">{value}</div></div>',
            unsafe_allow_html=True,
        )

st.markdown('<div class="section-heading">Your IPL data assistant</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="section-subtitle">Ask a question or choose an example to get started.</div>',
    unsafe_allow_html=True,
)

sample_questions = [
    "Which team won the most matches in 2023?",
    "What was the highest first-innings score?",
    "Which player won the most Player of the Match awards?",
    "Which venues hosted the most matches?",
]
quick_question = None

if not st.session_state.messages:
    sample_cols = st.columns(2)
    for index, sample in enumerate(sample_questions):
        with sample_cols[index % 2]:
            if st.button(sample, key=f"sample_{index}", use_container_width=True, disabled=not api_key):
                quick_question = sample

# Show earlier messages.
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

typed_question = st.chat_input(
    "Ask about IPL matches, teams, players, scores or seasons...",
    disabled=not api_key,
)

question = quick_question or typed_question
if question:
    previous_history = list(st.session_state.messages)
    st.session_state.messages.append({"role": "user", "content": question})

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            if st.session_state.ipl_chatbot is None:
                st.session_state.ipl_chatbot = IPLChatbot(
                    data_path=DATA_PATH,
                    model=model_name,
                    api_key=api_key,
                )

            bot = st.session_state.ipl_chatbot
            with st.spinner("Reading the IPL dataset and preparing your answer..."):
                answer = bot.ask(question, history=previous_history)

            st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})

        except IPLChatError as error:
            message = str(error)
            st.error(message)
            st.session_state.messages.append({"role": "assistant", "content": message})
        except Exception as error:
            message = f"Something went wrong: {error}"
            st.error(message)
            st.session_state.messages.append({"role": "assistant", "content": message})

st.markdown(
    '<div class="footnote">IPL Insights · Answers are generated from the project CSV. '
    'Check important statistics against the source data.</div>',
    unsafe_allow_html=True,
)
