
import streamlit as st


# Store onboarding questions and choices
QUESTIONS = [
    {
        "title": "How Much Do You Know About Investing?",
        "description": (
            "We'll personalize your experience based on "
            "your investing knowledge. There are no wrong answers."
        ),
        "options": [
            "🌱 I've never invested before",
            "📚 I know a few investing terms",
            "📊 I understand the basics",
            "📈 I'm an intermediate investor",
            "🏆 I'm an experienced investor"
        ]
    },
    {
        "title": "Why Are You Learning to Invest?",
        "description": "What's your primary learning goal?",
        "options": [
            "💰 Build long-term wealth",
            "📈 Understand the stock market",
            "🎓 Learn financial literacy",
            "💻 Practise virtual trading",
            "🚀 Improve my investing knowledge",
            "❤️ Learn for personal interest"
        ]
    },
    {
        "title": "Set Your Daily Learning Goal",
        "description": (
            "A little progress every day makes a big difference."
        ),
        "options": [
            "🌱 5 minutes - Casual",
            "⚡ 10 minutes - Regular",
            "🎯 20 minutes - Serious",
            "🔥 30 minutes - Dedicated"
        ]
    }
]


# Display the onboarding questionnaire
def show_onboarding():

    # Remember the current step
    if "onboarding_step" not in st.session_state:
        st.session_state.onboarding_step = 0

    # Remember the user's answers
    if "onboarding_answers" not in st.session_state:
        st.session_state.onboarding_answers = {}

    step = st.session_state.onboarding_step
    answers = st.session_state.onboarding_answers

st.markdown(
    """
    <h1 style="text-align: center;">
        Quan<span style="color: #36f5a0;">Tora</span>
    </h1>
    """,
    unsafe_allow_html=True
)
    st.progress(min((step + 1) / 4, 1.0))

    st.caption(f"Step {step + 1} of 4")

    st.divider()

    # Display the welcome screen
    if step == len(QUESTIONS):

        st.header("🎉 Your Learning Journey Awaits!")

        st.write(
            "You're ready to explore the stock market, "
            "complete challenges and build your knowledge."
        )

        st.subheader("Your Personalized Profile")

        st.write("**Experience:**", answers[0])
        st.write("**Learning Goal:**", answers[1])
        st.write("**Daily Commitment:**", answers[2])

        if st.button(
            "Start My Journey →",
            type="primary",
            use_container_width=True
        ):

            experience = QUESTIONS[0]["options"].index(
                answers[0]
            )

            mode = (
                "Beginner" if experience < 3
                else "Experienced"
            )

            return {
                "mode": mode,
                "experience": answers[0],
                "goal": answers[1],
                "daily_goal": answers[2]
            }

        if st.button("← Back"):
            st.session_state.onboarding_step -= 1
            st.rerun()

        return None

    # Get the current question
    question = QUESTIONS[step]

    # Create the two-column layout
    left, right = st.columns([1, 1.3], gap="large")

    with left:

        st.header(question["title"])

        st.write(question["description"])

    with right:

        # Create a button for each answer
        for i, option in enumerate(question["options"]):

            selected = answers.get(step) == option

            if st.button(
                f"✓ {option}" if selected else option,
                key=f"onboarding_{step}_{i}",
                use_container_width=True,
                type="primary" if selected else "secondary"
            ):

                answers[step] = option

                st.rerun()

        st.divider()

        # Continue to the next question
        if st.button(
            "Continue →",
            type="primary",
            use_container_width=True,
            disabled=step not in answers
        ):

            st.session_state.onboarding_step += 1

            st.rerun()

        # Return to the previous question
        if step > 0:

            if st.button("← Back"):

                st.session_state.onboarding_step -= 1

                st.rerun()

    return None

