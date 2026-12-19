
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

# Generate a temporary response based on the user's message
def generate_response(user_message):

    message = user_message.lower()

    if "stock" in message:
        return "I can help you explore stocks and understand market trends."

    elif "portfolio" in message:
        return "Let's explore your virtual portfolio and its performance."

    elif "learn" in message:
        return "Visit the Learning Academy to develop your financial knowledge."

    else:
        return "I'm here to help you navigate QuanTora!"


# Display Qora's conversational interface
def show_ai_chat():

    st.subheader("✦ Chat with Qora")
    st.caption("Your personal financial learning companion")

    # Initialize conversation history
    if "qora_messages" not in st.session_state:
        st.session_state.qora_messages = [
            {
                "role": "assistant",
                "content": "Hi! I'm Qora. How can I help you today?"
            }
        ]

    # Display all previous messages
    for message in st.session_state.qora_messages:
        with st.chat_message(message["role"]):
            st.write(message["content"])

    # Allow the user to enter a message
    user_message = st.chat_input("Ask Qora anything...")

    if user_message:

        # Save the user's message
        st.session_state.qora_messages.append({
            "role": "user",
            "content": user_message
        })

        # Display the user's message
        with st.chat_message("user"):
            st.write(user_message)

        # Generate Qora's response
        response = generate_response(user_message)

        # Save Qora's response
        st.session_state.qora_messages.append({
            "role": "assistant",
            "content": response
        })

        # Display Qora's response
        with st.chat_message("assistant"):
            st.write(response)

