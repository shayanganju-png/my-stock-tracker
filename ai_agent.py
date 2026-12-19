
# QuanTora AI Assistant
# This file manages Qora's core personality
# and personalized user interactions.

import streamlit as st

# Define the AI assistant's identity
AGENT_NAME = "Qora"

AGENT_DESCRIPTION = (
    "Your personal financial learning "
    "and market intelligence companion."
)


# Generate a personalized welcome message
def get_welcome_message(user_name, experience_level):

    if experience_level == "beginner":
        message = (
            "I'll help you learn the stock market "
            "and build your financial knowledge."
        )

    elif experience_level == "intermediate":
        message = (
            "I'll help you improve your investment "
            "knowledge and analytical skills."
        )

    elif experience_level == "advanced":
        message = (
            "I'll help you explore advanced market "
            "analytics and quantitative strategies."
        )

    else:
        message = "I'll guide you throughout QuanTora."

    return f"Hi {user_name}! I'm {AGENT_NAME}. {message}"


# Display the assistant's introduction
def show_ai_intro(user_name, experience_level):

    st.subheader(f"✦ Meet {AGENT_NAME}")

    st.caption(AGENT_DESCRIPTION)

    with st.chat_message("assistant"):
        st.write(
            get_welcome_message(
                user_name,
                experience_level
            )
        )
