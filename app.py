import streamlit as st
from pathlib import Path
from textwrap import dedent

from config import (
    APP_NAME,
    APP_ICON,
    APP_LAYOUT,
    AVAILABLE_MODELS,
    DEFAULT_MODEL,
    DEFAULT_TEMPERATURE,
    MAX_HISTORY,
    MAX_PROMPT_LENGTH,
    GEMINI_API_KEY,
    CACHE_TTL,
)
from logger import get_logger
from rag import load_knowledge_base
from agent import RAGAgent


logger = get_logger("Streamlit")

st.set_page_config(
    page_title=APP_NAME,
    page_icon=APP_ICON,
    layout="wide",
)

# ============================================================
# STITCH CSS
# ============================================================

_style_file = Path(__file__).parent / "style.css"

if _style_file.exists():
    st.markdown(
        f"<style>{_style_file.read_text(encoding='utf-8')}</style>",
        unsafe_allow_html=True,
    )


# ============================================================
# KNOWLEDGE BASE
# ============================================================

@st.cache_data(ttl=CACHE_TTL)
def get_cached_kb() -> str:
    return load_knowledge_base()


kb_text = get_cached_kb()


# ============================================================
# SESSION STATE
# ============================================================

if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent" not in st.session_state:
    st.session_state.agent = None


# ============================================================
# STITCH SIDEBAR
# ============================================================

with st.sidebar:

    st.html(
        dedent(
            """
            <div class="stitch-brand">
                <div class="stitch-brand-row">
                    <div class="stitch-brand-icon">🤖</div>
                    <div>
                        <div class="stitch-brand-title">RAG Agent Pro</div>
                        <div class="stitch-brand-subtitle">
                            AMBIENT INTELLIGENCE
                        </div>
                    </div>
                </div>
            </div>

            <div class="stitch-sidebar-section">
                <div class="stitch-sidebar-label">
                    ◉ &nbsp; Agent Status
                </div>

                <div class="stitch-status">
                    <span class="stitch-dot-orange"></span>
                    Awaiting API Key
                </div>
            </div>

            <div class="stitch-nav">
                <div class="stitch-nav-item active">
                    <span>🔑</span>
                    <span>API Configuration</span>
                </div>

                <div class="stitch-nav-item">
                    <span>⚙️</span>
                    <span>Model Settings</span>
                </div>

                <div class="stitch-nav-item">
                    <span>▣</span>
                    <span>Knowledge Base</span>
                </div>
            </div>
            """
        )
    )

    # --------------------------------------------------------
    # API KEY
    # --------------------------------------------------------

    st.markdown(
        '<div class="stitch-sidebar-label">🔒 &nbsp; Gemini API Key</div>',
        unsafe_allow_html=True,
    )

    if GEMINI_API_KEY:
        api_key = GEMINI_API_KEY
        st.success("Using GEMINI_API_KEY from environment")
    else:
        api_key = st.text_input(
            "Gemini API Key",
            type="password",
            label_visibility="collapsed",
            placeholder="Enter Gemini API key",
            help="Google AI Studio API Key",
        )

    # --------------------------------------------------------
    # MODEL
    # --------------------------------------------------------

    st.markdown(
        '<div class="stitch-sidebar-label">🧠 &nbsp; Gemini Model</div>',
        unsafe_allow_html=True,
    )

    model_name = st.selectbox(
        "Gemini Model",
        AVAILABLE_MODELS,
        index=AVAILABLE_MODELS.index(DEFAULT_MODEL),
        label_visibility="collapsed",
    )

    # --------------------------------------------------------
    # TEMPERATURE
    # --------------------------------------------------------

    st.markdown(
        '<div class="stitch-sidebar-label">🌡️ &nbsp; Temperature</div>',
        unsafe_allow_html=True,
    )

    temperature = st.slider(
        "Temperature",
        0.0,
        1.0,
        DEFAULT_TEMPERATURE,
        step=0.05,
        label_visibility="collapsed",
    )

    # --------------------------------------------------------
    # KNOWLEDGE BASE
    # --------------------------------------------------------

    st.markdown(
        '<div class="stitch-sidebar-label stitch-kb-heading">📁 &nbsp; Knowledge Base</div>',
        unsafe_allow_html=True,
    )

    if kb_text:
        st.markdown(
            f"""
            <div class="stitch-kb">
                <div class="stitch-kb-left">
                    <span class="stitch-kb-dot"></span>
                    <span>Loaded</span>
                </div>
                <span class="stitch-kb-count">
                    {len(kb_text):,} chars
                </span>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
            <div class="stitch-kb">
                <div class="stitch-kb-left">
                    <span class="stitch-kb-dot-error"></span>
                    <span>No knowledge base</span>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='flex:1'></div>", unsafe_allow_html=True)

    # --------------------------------------------------------
    # CLEAR
    # --------------------------------------------------------

    if st.button(
        "🗑️  Clear Conversation",
        use_container_width=True,
    ):
        st.session_state.messages = []
        st.session_state.agent = None
        st.rerun()


# ============================================================
# MAIN STITCH CANVAS
# ============================================================

st.html(
    dedent(
        """
        <div class="stitch-main">

            <div class="stitch-deploy">
                Deploy ⋮
            </div>

            <div class="stitch-hero">

                <div class="stitch-hero-icon">
                    🤖
                </div>

                <div class="stitch-hero-title">
                    RAG AI Agent
                </div>

                <div class="stitch-hero-subtitle">
                    Enterprise Retrieval-Augmented Assistant
                </div>

                <div class="stitch-grounding">
                    <span>◉</span>
                    Grounded using your local knowledge base.
                </div>

            </div>

            <div class="stitch-welcome">

                <div class="stitch-welcome-icon">
                    👋
                </div>

                <div class="stitch-welcome-title">
                    Welcome to RAG AI Agent
                </div>

                <div class="stitch-welcome-text">
                    Ask anything about your knowledge base.
                </div>

                <div class="stitch-welcome-hint">
                    Responses are generated using Google Gemini with
                    Retrieval-Augmented Generation.
                </div>

            </div>

        </div>
        """
    )
)


# ============================================================
# API KEY STATUS
# ============================================================

if not api_key:
    st.markdown(
        """
        <div class="stitch-api-warning">
            🔑 &nbsp; Enter your Gemini API Key to begin.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ============================================================
# INITIALIZE AGENT
# ============================================================

if api_key:

    if (
        st.session_state.agent is None
        or st.session_state.get("current_model") != model_name
        or st.session_state.get("current_temp") != temperature
        or st.session_state.get("current_key") != api_key
    ):

        try:

            st.session_state.agent = RAGAgent(
                api_key=api_key,
                model_name=model_name,
                temperature=temperature,
            )

            st.session_state.current_model = model_name
            st.session_state.current_temp = temperature
            st.session_state.current_key = api_key

            logger.info("Gemini agent initialized.")

        except Exception:

            logger.exception("Failed to initialize Gemini Agent.")

            st.error("Unable to initialize Gemini client.")

            st.session_state.agent = None


# ============================================================
# CHAT HISTORY
# ============================================================

for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# ============================================================
# CHAT INPUT
# ============================================================

prompt = st.chat_input(
    "Ask anything about your knowledge base..."
)


if prompt:

    prompt = prompt.strip()

    if not api_key or st.session_state.agent is None:
        st.warning("Enter your Gemini API Key to start chatting.")
        st.stop()

    if len(prompt) > MAX_PROMPT_LENGTH:

        st.warning(
            f"Prompt exceeds maximum length "
            f"({MAX_PROMPT_LENGTH} characters)."
        )

        st.stop()

    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
        }
    )

    st.session_state.messages = (
        st.session_state.messages[-MAX_HISTORY:]
    )

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):

        with st.spinner("Thinking..."):

            try:

                response = st.write_stream(
                    st.session_state.agent.query_stream(
                        question=prompt,
                        kb_context=kb_text,
                    )
                )

                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": response,
                    }
                )

                st.session_state.messages = (
                    st.session_state.messages[-MAX_HISTORY:]
                )

            except Exception:

                logger.exception(
                    "Response generation failed."
                )

                st.error(
                    "Unable to generate a response. "
                    "Please try again."
                )


# ============================================================
# FOOTER
# ============================================================

st.html(
    dedent(
        """
        <div class="stitch-footer">
            Responses are generated using the loaded knowledge base
            and Google Gemini.
        </div>
        """
    )
)
