
# QuanTora AI Assistant
# This file manages Qora's core personality
# and personalized user interactions.

import streamlit as st
import ai_usage as usage
from groq import Groq

# Define the AI assistant's identity
AGENT_NAME = "Qora"

AGENT_DESCRIPTION = (
    "Your personal financial learning "
    "and market intelligence companion."
)


# Generate a personalized welcome message
def get_welcome_message(user_name, experience_level):

    experience_level = experience_level.lower()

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

    elif experience_level in ["advanced", "experienced"]:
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


# Generate responses using the AI model
def generate_response(user_message):

    try:
        # Establish a connection to Groq
        client = Groq(
            api_key=st.secrets["GROQ_API_KEY"]
        )

        # Retrieve the user's investing experience
        experience = st.session_state.get(
            "experience_level", "Beginner"
        )

        # Define Qora's personality and instructions
        system_prompt = (
            "You are Qora, the personal AI assistant for QuanTora. "

            f"The user's investing experience is {experience}. "

            "Adapt your explanations to their experience level. "
            "For beginners, use simple language and examples. "
            "For experienced users, provide technical explanations "
            "and relevant mathematical concepts. "

            "QuanTora includes a Dashboard, My Watchlist, "
            "Stock Analysis, Virtual Trading and Market News. "

            "Beginners also have access to Learn to Invest, "
            "Stock Market Glossary and Knowledge Quiz. "

            "Experienced users have access to Predictions "
            "and Portfolio Analytics. "

            "Virtual Trading allows users to practise investing "
            "with simulated money without risking real money. "

            "Help users navigate these features. "
            "Only suggest features available to their experience level. "
            "Help users understand financial mathematics "
            "and stock market concepts. "

            "You do not currently have access to live stock prices "
            "or the user's actual portfolio information. "

            "Never guarantee investment profits. "
            "Never invent live financial data. "
            "Do not provide personalized buy or sell advice. "

            "Keep responses clear, friendly and concise. "
            "For greetings, respond in one or two sentences. "
            "For simple questions, aim for 50 to 150 words. "
            "For complex questions, provide more detail when necessary. "
            "Only include formulas, tables and examples when useful. "
            "Avoid repeating information or adding unnecessary sections. "
            "Provide detailed explanations when explicitly requested. "
            "Never sacrifice accuracy for brevity. "
            "Match response length to the complexity of the question. "
            
            "Experienced users do not automatically require longer answers. "
            "Prioritize technical depth over response length. "
            "Do not introduce unnecessary examples or related concepts. "
            "Double-check mathematical calculations and conclusions. "
            "Never present uncertain calculations as verified facts. "
        )

        # Prepare instructions and recent conversation history
        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ] + st.session_state.qora_messages[-6:]

        # Send the request to the AI model
        response = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            temperature=0.5,
            reasoning_effort="low",
            max_completion_tokens=1000
        )

       
        # Retrieve token usage from Groq
        usage = response.usage

        # Log token consumption for monitoring
        if usage is not None:
            print(f"Input tokens: {usage.prompt_tokens}")
            print(f"Output tokens: {usage.completion_tokens}")
            print(f"Total tokens: {usage.total_tokens}")

        # Return the generated answer
        return response.choices[0].message.content


    except Exception as error:

        # Log the error type for debugging
        print(type(error).__name__)

        return (
            "I'm temporarily unable to respond. "
            "Please try again later."
        )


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

