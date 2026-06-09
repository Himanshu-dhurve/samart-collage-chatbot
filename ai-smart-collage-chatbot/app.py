import os

os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "1"

import warnings
warnings.filterwarnings("ignore")

import streamlit as st

from rag import get_answer

from chat_history import (
    init_db,
    create_conversation,
    save_message,
    get_conversations,
    get_messages
)

# -------------------------
# PAGE CONFIG
# -------------------------

st.set_page_config(
    page_title="College FAQ Chatbot",
    page_icon="🎓",
    layout="wide"
)

# -------------------------
# INIT DATABASE
# -------------------------

init_db()

# -------------------------
# SESSION STATE
# -------------------------

if "messages" not in st.session_state:
    st.session_state.messages = []

if "conversation_id" not in st.session_state:
    st.session_state.conversation_id = None

# -------------------------
# SIDEBAR
# -------------------------

with st.sidebar:

    st.title("🎓 College Bot")

    st.markdown("---")

    st.subheader("Recent Chats")

    conversations = get_conversations()

    if conversations:

        for conv_id, title in conversations:

            if st.button(
                f"💬 {title}",
                key=f"conv_{conv_id}"
            ):

                st.session_state.conversation_id = conv_id

                messages = get_messages(conv_id)

                st.session_state.messages = []

                for role, content in messages:

                    st.session_state.messages.append({
                        "role": role,
                        "content": content
                    })

                st.rerun()

    else:

        st.write("No chat history yet.")

    st.markdown("---")

    # NEW CHAT BUTTON
    if st.button("➕ New Chat"):

        st.session_state.messages = []

        st.session_state.conversation_id = None

        st.rerun()

# -------------------------
# MAIN TITLE
# -------------------------

st.title("🎓 College FAQ Chatbot")

st.caption(
    "Ask anything about admissions, fees, hostel, placements, scholarships, and more."
)

# -------------------------
# DISPLAY OLD MESSAGES
# -------------------------

for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

# -------------------------
# CHAT INPUT
# -------------------------

question = st.chat_input("Ask your question...")

# -------------------------
# HANDLE USER INPUT
# -------------------------

if question:

    # Empty Input Check
    if not question.strip():

        st.warning("Please enter a question.")

    # Long Input Protection
    elif len(question) > 500:

        st.warning("Question too long.")

    else:

        # -------------------------
        # CREATE NEW CONVERSATION
        # -------------------------

        if st.session_state.conversation_id is None:

            title = question[:30]

            st.session_state.conversation_id = create_conversation(
                title
            )

        # -------------------------
        # SAVE USER MESSAGE
        # -------------------------

        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        save_message(
            st.session_state.conversation_id,
            "user",
            question
        )

        # -------------------------
        # DISPLAY USER MESSAGE
        # -------------------------

        with st.chat_message("user"):

            st.markdown(question)

        try:

            # -------------------------
            # ASSISTANT RESPONSE
            # -------------------------

            with st.chat_message("assistant"):

                with st.spinner("Generating answer..."):

                    answer = get_answer(question)

                    st.markdown(answer)

            # -------------------------
            # SAVE ASSISTANT MESSAGE
            # -------------------------

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

            save_message(
                st.session_state.conversation_id,
                "assistant",
                answer
            )

        except Exception as e:

            st.error(f"Error: {e}")