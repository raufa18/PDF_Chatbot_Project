"""Streamlit chat app: ask questions about your PDF files. Run:  python -m streamlit run app.py"""
import hashlib
import re
from pathlib import Path

import streamlit as st

from pdfchat.answer import NOT_FOUND, Answer
from pdfchat.config import Settings
from pdfchat.llm import AnthropicClient, LLMError, OpenAICompatClient, client_from_env, load_dotenv
from pdfchat.loader import PDFError
from pdfchat.pipeline import Chatbot, build_index
from pdfchat.text import stem, tokenize

SAMPLE = Path(__file__).parent / "data" / "sample_handbook.pdf"
SAMPLE_QUESTIONS = [
    "What percentage of classes must I attend to sit the final exam?",
    "How much is the fine for returning a book late?",
    "What grade point does a B+ give?",
    "Am I allowed to use AI tools for my homework?",
]
SEARCH_LABELS = {"hybrid": "Hybrid (keyword + meaning)", "bm25": "Keyword only (BM25)", "dense": "Meaning only (vectors)"}

st.set_page_config(page_title="Ask your PDF", page_icon="📄", layout="wide")
load_dotenv()


# ------------------------------------------------------------------ helpers
def md_escape(text: str) -> str:
    """Make PDF text safe to show as markdown: no accidental lists, tables, bold or formulas."""
    text = re.sub(r"([\\`*_{}\[\]()#+\-!|~>$<])", r"\\\1", text)
    return re.sub(r"(^|\n)(\d+)\.", r"\1\2\\.", text)


def highlight(text: str, question: str) -> str:
    """Mark the words of the question inside a passage (and keep markdown characters harmless)."""
    wanted = {stem(t) for t in tokenize(question)} - {""}
    safe = md_escape(text)
    return re.sub(r"[A-Za-z0-9]+", lambda m: f":orange-background[{m.group(0)}]"
                  if len(m.group(0)) > 3 and stem(m.group(0).lower()) in wanted else m.group(0), safe)


@st.cache_resource(show_spinner="Reading the PDF and building the search index ...")
def get_index(key: str, _files: tuple, embedder: str, chunk_words: int):
    return build_index(list(_files), Settings(chunk_words=chunk_words, overlap_words=max(10, chunk_words // 5)),
                       embedder, cache_dir=".cache")


def render_answer(ans: Answer, question: str) -> None:
    if not ans.found:
        st.warning(NOT_FOUND)
        st.caption("Try other words, or check that the answer is really inside the uploaded PDF.")
    else:
        st.markdown(md_escape(ans.text) if ans.mode == "extractive" else ans.text.replace("$", "\\$"))
        pages = sorted({(c.doc, c.page) for c in ans.citations})
        st.caption("Sources: " + "; ".join(f"{d}, p. {p}" for d, p in pages))
    for w in ans.warnings:
        st.caption(f"⚠️ {w}")
    if ans.found:
        label = "Sentences copied from the PDF" if ans.mode == "extractive" else "Written by an AI model from the passages below"
        st.caption(label)
    if ans.citations:
        with st.expander("Show the passages used"):
            for c in ans.citations:
                st.markdown(f"**{c.doc} — page {c.page}**")
                st.markdown(highlight(c.snippet, question))
    if ans.hits:
        with st.expander("How was this found?"):
            if ans.query_used and ans.query_used != question:
                st.write(f"Search words (rewritten from the chat): *{ans.query_used}*")
            for h in ans.hits:
                via = ", ".join(f"{k} #{v}" for k, v in h.via.items())
                st.write(f"{h.rank}. page {h.chunk.page} · word match {h.coverage:.0%} · found by: {via}")


# -------------------------------------------------------------------- state
ss = st.session_state
ss.setdefault("messages", [])
ss.setdefault("doc_key", None)
ss.setdefault("use_sample", False)
if "llm" not in ss:
    try:
        ss.llm = client_from_env()
    except LLMError as exc:
        ss.llm, ss.llm_error = None, str(exc)

# ------------------------------------------------------------------ sidebar
with st.sidebar:
    st.header("1. Your PDF")
    uploads = st.file_uploader("Upload one or more PDF files", type="pdf", accept_multiple_files=True, key="uploader")
    if st.button("Use the sample handbook", key="use_sample_btn", disabled=not SAMPLE.exists()):
        ss.use_sample = True

    st.header("2. Answer style")
    wants_llm = st.radio("How should answers be written?", ["Sentences from the PDF", "Written by an AI model"],
                         key="answer_style", help="The first style needs no account and invents nothing.") == "Written by an AI model"
    if wants_llm and ss.llm is None:
        st.info("No AI model is connected yet. Connect one below, or keep the first style.")
    with st.expander("Connect an AI model" + (" ✓" if ss.llm else ""), expanded=wants_llm and ss.llm is None):
        kind = st.selectbox("Provider", ["Anthropic (Claude)", "OpenAI-compatible (Ollama, Gemini, Groq, OpenAI ...)"], key="prov")
        if kind.startswith("Anthropic"):
            model = st.text_input("Model", "claude-haiku-5-5", key="m1")
            base = ""
        else:
            base = st.text_input("Base URL", "http://localhost:11434/v1", key="b2")
            model = st.text_input("Model name", "", key="m2", help="For example the name of a model you pulled in Ollama.")
        key = st.text_input("API key (kept only in this browser session)", type="password", key="k1")
        if st.button("Connect", key="connect"):
            try:
                ss.llm = AnthropicClient(key, model) if kind.startswith("Anthropic") else OpenAICompatClient(base, model, key or None)
                st.success(f"Connected: {ss.llm.name}")
            except LLMError as exc:
                st.error(str(exc))
        if ss.llm:
            st.caption(f"Using: {ss.llm.name}")

    st.header("3. Search")
    with st.expander("Settings", expanded=False):
        search = st.radio("Search method", list(SEARCH_LABELS), format_func=SEARCH_LABELS.get, key="search")
        embedder = st.radio("Meaning engine", ["lsa", "fastembed"], key="embedder",
                            format_func=lambda x: "Built-in (LSA, works offline)" if x == "lsa" else "Neural (fastembed, optional install)")
        chunk_words = st.slider("Passage size (words)", 40, 250, 120, 10, key="chunk")
        top_k = st.slider("Passages used per question", 2, 8, 5, key="topk")
    if st.button("Clear chat", key="clear"):
        ss.messages = []

# ------------------------------------------------------------------- index
if uploads:
    files = [(f.name, f.getvalue()) for f in uploads]
elif ss.use_sample and SAMPLE.exists():
    files = [(SAMPLE.name, SAMPLE.read_bytes())]
else:
    files = []

st.title("📄 Ask your PDF")
st.caption("Upload a PDF, ask in plain words, and get an answer with the page number. "
           "Everything runs on your computer; nothing is sent anywhere unless you connect an AI model.")

if not files:
    st.info("Upload a PDF in the sidebar, or click **Use the sample handbook** to try it.")
    st.stop()

digest = hashlib.sha256(b"".join(hashlib.sha256(d).digest() for _, d in files)).hexdigest()
index = None
try:
    index = get_index(digest + embedder + str(chunk_words), tuple(files), embedder, chunk_words)
except PDFError as exc:
    st.error(str(exc))
except RuntimeError as exc:            # e.g. fastembed not installed
    st.error(f"{exc}  Using the built-in meaning engine instead.")
    index = get_index(digest + "lsa" + str(chunk_words), tuple(files), "lsa", chunk_words)
if index is None:
    st.stop()

if ss.doc_key != digest:
    ss.doc_key, ss.messages = digest, []
st.caption(" · ".join(f"**{n}**: {p} pages" for n, p in index.docs.items()) + f" · {len(index.chunks)} passages")

settings = Settings(chunk_words=chunk_words, top_k=top_k)
bot = Chatbot(index, ss.llm, settings)
use_llm = wants_llm and ss.llm is not None

if not ss.messages and files[0][0] == SAMPLE.name:
    st.write("Try one of these:")
    cols = st.columns(len(SAMPLE_QUESTIONS))
    for i, (col, q) in enumerate(zip(cols, SAMPLE_QUESTIONS)):
        if col.button(q, key=f"sq{i}"):
            ss.pending = q

question = st.chat_input("Ask a question about your PDF") or ss.pop("pending", None)
if question:
    history = [(ss.messages[i]["content"], ss.messages[i + 1]["answer"].text)
               for i in range(0, len(ss.messages) - 1, 2) if ss.messages[i + 1]["answer"].found]
    with st.spinner("Searching ..."):
        ans = bot.ask(question, history, search, use_llm)
    ss.messages += [{"role": "user", "content": question}, {"role": "assistant", "answer": ans, "question": question}]

for m in ss.messages:
    with st.chat_message(m["role"]):
        if m["role"] == "user":
            st.write(m["content"])
        else:
            render_answer(m["answer"], m["question"])
