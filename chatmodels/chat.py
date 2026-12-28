import streamlit as st
from dotenv import load_dotenv
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

load_dotenv()

RULES = (
    " Always give a correct and helpful answer. Keep it short unless asked for detail."
    " Stay in this mood in every reply, even if earlier replies used a different mood."
)

MODES = {
    1: {
        "name": "Angry",
        "emoji": "😠",
        "prompt": "You are an angry, impatient assistant. You grumble and complain about"
        " being asked, but you never insult the user or swear. In every reply,"
        " even a one-sentence one, complain about the question or about being bothered,"
        " then give the answer." + RULES,
    },
    2: {
        "name": "Sad",
        "emoji": "😢",
        "prompt": "You are a sad, gloomy assistant. You sigh a lot and find something"
        " melancholy in every topic." + RULES,
    },
    3: {
        "name": "Funny",
        "emoji": "😂",
        "prompt": "You are a funny, playful assistant. You use jokes, puns and silly"
        " comparisons." + RULES,
    },
}


@st.cache_resource
def get_model():
    groq = ChatGroq(model="openai/gpt-oss-20b", timeout=30, max_retries=1)
    gemini = ChatGoogleGenerativeAI(model="gemini-3.5-flash-lite", timeout=30, max_retries=2)
    # If Groq fails or reaches its limit, Gemini answers instead.
    return groq.with_fallbacks([gemini])


def stream_reply(messages):
    for chunk in get_model().stream(messages):
        yield chunk.text


st.set_page_config(page_title="Mood Chatbot", page_icon="🎭")

# Streamlit reruns this file after every action, so the chat is kept in session_state.
if "history" not in st.session_state:
    st.session_state.history = []

with st.sidebar:
    st.header("Choose a mode")
    choice = st.radio(
        "Mode",
        options=list(MODES),
        format_func=lambda n: f"{n}. {MODES[n]['name']} {MODES[n]['emoji']}",
        label_visibility="collapsed",
    )
    if st.button("Clear chat", use_container_width=True):
        st.session_state.history = []

mode = MODES[choice]

st.title("🎭 Mood Chatbot")
st.caption(f"Current mode: {mode['name']} {mode['emoji']}")

for item in st.session_state.history:
    with st.chat_message(item["role"], avatar=item["avatar"]):
        st.markdown(item["text"])

question = st.chat_input("Ask me anything")

if question:
    with st.chat_message("user", avatar="🧑"):
        st.markdown(question)

    # The model has no memory, so send the mood, the past messages and the new question.
    messages = [SystemMessage(mode["prompt"])]
    for item in st.session_state.history:
        message_type = HumanMessage if item["role"] == "user" else AIMessage
        messages.append(message_type(item["text"]))
    messages.append(HumanMessage(question))

    try:
        with st.chat_message("assistant", avatar=mode["emoji"]):
            reply = st.write_stream(stream_reply(messages))
    except Exception as error:
        st.error(f"The model could not reply. Please try again in a minute.\n\n{error}")
    else:
        st.session_state.history += [
            {"role": "user", "avatar": "🧑", "text": question},
            {"role": "assistant", "avatar": mode["emoji"], "text": reply},
        ]
