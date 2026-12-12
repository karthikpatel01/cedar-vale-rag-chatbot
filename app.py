"""Streamlit interface for the Cedar Vale FAQ chatbot."""

import streamlit as st

from chatbot import DATASET, MAX_QUESTION_LENGTH, Chatbot, Reply

st.set_page_config(page_title="Cedar Vale College FAQ", page_icon="🎓")


@st.cache_resource(show_spinner=False)
def get_chatbot(dataset_version: int) -> Chatbot:
    # Streamlit includes the CSV modification time in the cache key.
    return Chatbot()


def render_reply(reply: Reply) -> None:
    st.write(reply.text)
    if reply.source:
        st.caption(f"Source · {reply.source.record.id} · {reply.source.record.topic}")
    with st.expander("View retrieved FAQ rows"):
        st.caption(reply.decision)
        for match in reply.candidates:
            record = match.record
            st.markdown(f"**{record.id} · {record.topic}** · similarity {match.similarity:.2f}")
            st.write(record.question)
            st.write(record.answer)


st.title("Cedar Vale College FAQ")
st.caption("A dataset chatbot for a fictional college")
st.write("Ask about courses, admissions, fees, and campus services.")

if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("About the dataset")
    st.write("Answers come from the supplied college FAQ. Open the retrieved rows under each answer to review the evidence.")
    st.button("Clear chat", on_click=st.session_state.history.clear)

if not st.session_state.history:
    st.info("Try asking “What courses does Cedar Vale College offer?”")

for question, reply in st.session_state.history:
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        render_reply(reply)

if question := st.chat_input("Ask a question about Cedar Vale College", max_chars=MAX_QUESTION_LENGTH):
    with st.chat_message("user"):
        st.write(question)
    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching the FAQ…"):
                chatbot = get_chatbot(DATASET.stat().st_mtime_ns)
                reply = chatbot.answer(question)
        except (ImportError, OSError, RuntimeError, ValueError) as error:
            st.error("The chatbot could not process this request. Check the project setup and model files, then retry.")
            with st.expander("Technical details"):
                st.code(str(error))
        else:
            render_reply(reply)
            st.session_state.history.append((question, reply))
