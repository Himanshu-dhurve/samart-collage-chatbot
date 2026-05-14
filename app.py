import streamlit as st
from rag import get_answer
import warnings


warnings.filterwarnings("ignore")

# Page Config
st.set_page_config(
    page_title="College FAQ Chatbot",
    page_icon="🎓",
    layout="centered"
)

# Custom CSS
st.markdown("""
<style>

.main {
    background-color: #0f172a;
    color: white;
}

.stTextInput input {
    border-radius: 10px;
    padding: 12px;
}

.chat-box {
    background: #1e293b;
    padding: 15px;
    border-radius: 12px;
    margin-top: 10px;
}

.user {
    color: #38bdf8;
    font-weight: bold;
}

.bot {
    color: #22c55e;
    font-weight: bold;
}

</style>
""", unsafe_allow_html=True)

# Title
st.title("🎓 College FAQ Chatbot")

st.write("Ask anything about college.")

# Session State
if "messages" not in st.session_state:
    st.session_state.messages = []

# User Input
question = st.text_input("Enter your question")

# Ask Button
if st.button("Send"):

    if question:

        answer = get_answer(question)

        st.session_state.messages.append(
            ("You", question)
        )

        st.session_state.messages.append(
            ("Bot", answer)
        )

# Chat Display
for sender, msg in st.session_state.messages:

    if sender == "You":
        st.markdown(f"""
        <div class="chat-box">
            <span class="user">You:</span><br>
            {msg}
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown(f"""
        <div class="chat-box">
            <span class="bot">Bot:</span><br>
            {msg}
        </div>
        """, unsafe_allow_html=True)