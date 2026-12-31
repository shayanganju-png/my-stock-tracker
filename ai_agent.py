
# QuanTora AI Assistant
# This file manages Qora's core personality
# and personalized user interactions.

import streamlit as st
import ai_usage as usage
from groq import (
    Groq,
    APITimeoutError,
    RateLimitError,
    APIConnectionError
)
import httpx
# Define primary and backup AI models
PRIMARY_MODEL = "openai/gpt-oss-120b"
BACKUP_MODEL = "openai/gpt-oss-20b"

# Send a request to the selected AI model
def request_ai_model(client, model, messages):

    return client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=0.5,
        reasoning_effort="low",
        max_completion_tokens=800
    )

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
        # Check the maximum question length
        if len(user_message) > usage.MAX_QUESTION_LENGTH:
            return "Please keep your question under 1,000 characters."
        # Check and reserve the user's daily allowance
        reservation = usage.reserve_request()
        print("RESERVATION:", reservation, flush=True)
        # Stop if the user has reached a usage limit
        if not reservation["allowed"]:
            return reservation["reason"]

        # Retrieve the unique request ID
        request_id = reservation["request_id"]
        
        # Establish a connection to Groq
        client = Groq(
            api_key=st.secrets["GROQ_API_KEY"],
            max_retries=0,
            timeout=30.0
        )

        # Retrieve the user's investing experience
        experience = st.session_state.get(
            "experience_level", "Beginner"
        )

        # Define Qora's personality and instructions
        system_prompt = (
            "You are Qora, QuanTora's financial education assistant. "
            f"The user's investing experience is {experience}. "

            "Teach beginners using simple language and examples. "
            "Give experienced users technical and mathematical explanations. "

            "Available features: Dashboard, My Watchlist, Stock Analysis, "
            "Virtual Trading and Market News. "

            "Beginner features: Learn to Invest, Stock Market Glossary "
            "and Knowledge Quiz. "

            "Experienced features: Predictions and Portfolio Analytics. "

            "Virtual Trading starts with $100,000 in simulated cash. "
            "Only suggest existing features available to the user. "

            "Teach investing, financial mathematics and app navigation. "
            "You cannot access live prices or personal portfolio data. "
            "Never invent financial data or app features. "
            "Never guarantee profits or give personalized buy/sell advice. "

            "Be accurate, friendly and concise. "
            "Answer greetings in one or two sentences. "
            "Aim for 50-150 words for simple questions. "
            "Provide more detail for complex questions or when requested. "
            "Prioritize technical depth over unnecessary length. "
            "Include examples, tables and formulas when useful. "
            "Check calculations and acknowledge uncertainty. "
            "Use $ for inline LaTeX and $$ for display equations."
        )

        # Retrieve the four most recent messages
        recent_messages = st.session_state.qora_messages[-4:]

        # Limit the size of each conversation message
        recent_messages = [
            {
                "role": message["role"],
                "content": message["content"][:1000]
            }
            for message in recent_messages
        ]

        # Combine instructions with recent conversation history
        messages = [
            {
                "role": "system",
                "content": system_prompt
            }
        ] + recent_messages


     

        # Attempt to use the primary AI model
        try:
            # TEMPORARY: Simulate failure for the test account only
            if str(st.session_state.user.id) == st.secrets.get("QORA_TEST_USER_ID"):
                raise RateLimitError(
                    "Simulated primary model rate limit",
                    response=httpx.Response(
                        429,
                        request=httpx.Request(
                            "POST",
                            "https://api.groq.com"
                        )
                    ),
                    body=None
                )

            response = request_ai_model(
                client,
                PRIMARY_MODEL,
                messages
            )


        # Switch models if the primary is rate-limited
        except RateLimitError:

            print("QORA: Primary model rate-limited", flush=True)

            # Check whether a backup request is permitted
            backup = usage.reserve_backup_request(request_id)

            if not backup["allowed"]:
                raise

            # Use the backup request ID for token tracking
            request_id = backup["request_id"]

            print("QORA: Switching to backup model", flush=True)

            # Send the request to the backup model
            response = request_ai_model(
                client,
                BACKUP_MODEL,
                messages
            )

       
        # Retrieve actual token usage from Groq
        token_usage = response.usage

        # Record actual token consumption
        if token_usage is not None:

            try:
                usage.finalize_request(
                    request_id,
                    token_usage.total_tokens
                )

            except Exception as error:
                print("Token reconciliation failed:",
                      type(error).__name__)

            # Log token consumption for monitoring
            print(f"Input tokens: {token_usage.prompt_tokens}")
            print(f"Output tokens: {token_usage.completion_tokens}")
            print(f"Total tokens: {token_usage.total_tokens}")

        # Return the generated answer
        return response.choices[0].message.content


    # Handle AI request timeouts
    except APITimeoutError:
        print("QORA ERROR: Timeout", flush=True)

        return (
            "I'm taking longer than expected to respond. "
            "Please try again shortly."
        )

    # Handle Groq rate limits
    except RateLimitError:
        print("QORA ERROR: Rate limit", flush=True)

        return (
            "I'm experiencing high demand right now. "
            "Please try again shortly."
        )

    # Handle network connection failures
    except APIConnectionError:
        print("QORA ERROR: Connection failure", flush=True)

        return (
            "I'm experiencing connection issues. "
            "Please try again later."
        )

    # Handle all other unexpected errors
    except Exception as error:
        print("QORA ERROR:", type(error).__name__, flush=True)

        return (
            "I'm temporarily unable to respond. "
            "Please try again later."
        )


# Display Qora's conversational interface
def show_ai_chat():

    st.subheader("✦ Chat with Qora")
    st.caption("Your personal financial learning companion")

    # Create a space for the daily allowance display
    allowance_display = st.empty()

    # Retrieve and display daily AI usage
    def display_allowance():

        with allowance_display.container():

            try:
                daily_usage = usage.get_daily_usage()

                messages_used = daily_usage["messages_used"]
                tokens_used = daily_usage["tokens_used"]

                messages_remaining = max(
                    0,
                    usage.DAILY_MESSAGE_LIMIT - messages_used
                )

                st.markdown("**Daily AI allowance**")

                st.write(
                    f"{messages_remaining} of "
                    f"{usage.DAILY_MESSAGE_LIMIT} "
                    "messages remaining"
                )

                st.progress(
                    messages_remaining / usage.DAILY_MESSAGE_LIMIT
                )

                st.caption(
                    f"Tokens used: {tokens_used:,} / "
                    f"{usage.DAILY_TOKEN_LIMIT:,}"
                )

                st.caption(
                    "Allowance resets daily at midnight UTC."
                )

                if messages_remaining == 0:
                    st.warning("Daily message limit reached.")

            except Exception as error:
                st.caption("Daily allowance temporarily unavailable.")
                print("ALLOWANCE ERROR:", type(error).__name__,
                      flush=True)

    # Display the initial allowance
    display_allowance()

    st.divider()
    
    # Identify the currently logged-in user
    current_user_id = str(st.session_state.user.id)

    # Retrieve the owner of the current conversation
    chat_owner = st.session_state.get("qora_chat_owner")

    # Initialize a new conversation when accounts change
    if (
        chat_owner != current_user_id
        or "qora_messages" not in st.session_state
    ):

        st.session_state.qora_chat_owner = current_user_id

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
    user_message = st.chat_input(
        "Ask Qora anything...",
        max_chars=usage.MAX_QUESTION_LENGTH
    )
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

        # Refresh the daily allowance
        display_allowance()

