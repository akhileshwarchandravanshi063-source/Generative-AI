"""A simple screen for the project, made with Streamlit. server.py has the custom one."""

import streamlit as st
from create_database import DATABASE_PATH
from rag import retrieve, stream_answer

# Models write math as \( x \) or \[ x \], but Streamlit only displays it between dollar signs.
MATH_SIGNS = {r"\(": "$", r"\)": "$", r"\[": "$$", r"\]": "$$"}


def fix_math(text):
    for old, new in MATH_SIGNS.items():
        text = text.replace(old, new)
    return text


def show_sources(sources):
    with st.expander("Parts of the PDF that were found"):
        for source in sources:
            st.markdown(f"**Page {source['page']}**")
            st.text(source["text"])


st.set_page_config(page_title="Deep Learning PDF Chat", page_icon="📘")
st.title("📘 Ask the Deep Learning PDF")
st.caption(
    "Answers come from The Little Book of Deep Learning by François Fleuret."
    " Each question is answered on its own, so write it in full."
)

if not DATABASE_PATH.exists():
    st.error("No vector database yet. Run `uv run python projects/rag/create_database.py` first.")
    st.stop()

# Streamlit reruns this file after every action, so the chat is kept in session_state.
if "history" not in st.session_state:
    st.session_state.history = []

for item in st.session_state.history:
    with st.chat_message("user"):
        st.markdown(item["question"])
    with st.chat_message("assistant"):
        st.markdown(item["answer"])
        show_sources(item["sources"])

question = st.chat_input("Ask something, for example: What is backpropagation?")

if question:
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            chunks = retrieve(question)
            box = st.empty()  # Shows the answer while it arrives, then the finished version.
            answer = fix_math(box.write_stream(stream_answer(question, chunks)))
            box.markdown(answer)
        except Exception as error:
            st.error(f"Could not get an answer. Please try again in a minute.\n\n{error}")
        else:
            sources = [{"page": c.metadata["page"], "text": c.page_content} for c in chunks]
            show_sources(sources)
            st.session_state.history.append(
                {"question": question, "answer": answer, "sources": sources}
            )
