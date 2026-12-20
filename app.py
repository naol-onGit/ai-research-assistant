import os
import re
from pathlib import Path

import requests
import streamlit as st
from dotenv import load_dotenv

from main import (
    LLMUnavailableError,
    QuotaExceededError,
    ask_question,
    delete_user_documents,
    ingest_pdf,
    list_user_documents,
    make_openrouter_llm,
)

DAILY_LIMIT = 40
UPLOAD_DIR = Path("uploads")

load_dotenv(encoding="utf-8-sig")

st.set_page_config(page_title="AI Research Assistant")
st.title("AI Research Assistant")

key = os.environ.get("OPENROUTER_API_KEY")
model = os.environ.get("OPENROUTER_MODEL")
if not key or not model:
    st.error("Fill in OPENROUTER_API_KEY and OPENROUTER_MODEL in the .env file, then restart the app.")
    st.stop()

llm = make_openrouter_llm(key, model)

st.sidebar.header("You")
user_id = st.sidebar.text_input("Your name (letters, numbers, - or _)").strip().lower()
if not user_id:
    st.info("Enter your name in the sidebar to start.")
    st.stop()
if not re.fullmatch(r"[a-z0-9_-]+", user_id):
    st.error("Use only letters, numbers, - and _ in your name.")
    st.stop()

st.header("Your papers")

uploaded = st.file_uploader("Add a PDF", type="pdf")
if uploaded is not None and st.button("Add this paper"):
    folder = UPLOAD_DIR / user_id
    folder.mkdir(parents=True, exist_ok=True)
    pdf_path = folder / Path(uploaded.name).name
    pdf_path.write_bytes(uploaded.getvalue())
    try:
        with st.spinner("Reading the paper. The first time can take a minute."):
            stored = ingest_pdf(user_id, pdf_path)
        st.success(f"Added {pdf_path.name} ({stored} passages).")
    except (ValueError, FileNotFoundError) as error:
        st.error(str(error))

papers = list_user_documents(user_id)
if not papers:
    st.caption("No papers yet. You can still ask questions, but answers will not come from your papers.")
for name in papers:
    left, right = st.columns([4, 1])
    left.write(name)
    if right.button("Remove", key=f"remove-{name}"):
        delete_user_documents(user_id, name)
        st.rerun()

st.header("Ask a question")
question = st.text_input("Your question")

if st.button("Ask") and question.strip():
    try:
        with st.spinner("Thinking..."):
            result = ask_question(user_id, question, llm, daily_limit=DAILY_LIMIT)
    except QuotaExceededError as error:
        st.warning(str(error))
    except LLMUnavailableError as error:
        st.error(str(error))
    except requests.HTTPError as error:
        status = error.response.status_code if error.response is not None else "?"
        st.error(f"The AI service rejected the request (HTTP {status}). Check your key and model in .env.")
    else:
        if result["warning"]:
            st.warning(result["warning"])
        st.write(result["answer"])
        st.caption(f"Questions left today: {result['remaining_questions']}")
        if result["sources"]:
            with st.expander("Sources from your papers"):
                for number, item in enumerate(result["sources"], start=1):
                    record = item["record"]
                    st.markdown(
                        f"**[{number}] {record['source']}, passage {record['chunk_index']}** "
                        f"(match {item['score']:.2f})"
                    )
                    st.write(record["text"])