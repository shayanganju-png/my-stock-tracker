
import streamlit as st
import user_profiles as profiles


# Apply a suggested username
def select_suggestion(username):

    st.session_state.username_input = username
    st.session_state.username_suggestions = []
    st.session_state.username_status = None


# Clear old suggestions when the username changes
def clear_suggestions():

    st.session_state.username_suggestions = []
    st.session_state.username_status = None


# Generate suggestions safely
def generate_suggestions(username):

    try:
        st.session_state.username_suggestions = (
            profiles.suggest_usernames(username)
        )

    except Exception:
        st.session_state.username_suggestions = []


# Display the username selection screen
def show_username_selection():

    if "username_suggestions" not in st.session_state:
        st.session_state.username_suggestions = []

    if "username_status" not in st.session_state:
        st.session_state.username_status = None

    st.markdown(
        """
        <h1 style="text-align: center;">
            Quan<span style="color: #36f5a0;">Tora</span>
        </h1>
        """,
        unsafe_allow_html=True
    )

    st.header("Choose your username")

    st.write(
        "Create your unique identity on QuanTora "
        "and compete with other investors."
    )

    username = st.text_input(
        "Username",
        placeholder="e.g. AlphaInvestor",
        max_chars=20,
        key="username_input",
        on_change=clear_suggestions
    ).strip()

    st.caption(
        "3–20 characters. Letters, numbers "
        "and underscores only."
    )

    if st.button(
        "Check Availability",
        use_container_width=True,
        disabled=not username
    ):

        try:

            status = profiles.check_username(username)

            st.session_state.username_status = status
            st.session_state.username_suggestions = []

            if status == "taken":
                generate_suggestions(username)

        except Exception:
            st.session_state.username_status = "error"
            st.session_state.username_suggestions = []

    st.divider()

    if st.button(
        "Continue →",
        type="primary",
        use_container_width=True,
        disabled=not username
    ):

        try:

            status = profiles.create_profile(username)

            if status in ("success", "profile_exists"):

                clear_suggestions()
                st.rerun()

            else:

                st.session_state.username_status = status
                st.session_state.username_suggestions = []

                if status == "taken":
                    generate_suggestions(username)

        except Exception:
            st.session_state.username_status = "error"
            st.session_state.username_suggestions = []

    # Display the current username status
    status = st.session_state.username_status

    if status == "available":
        st.success("Username is available!")

    elif status == "taken":
        st.error("This username is already taken.")

    elif status == "reserved":
        st.error("This username is reserved.")

    elif status == "invalid":
        st.error("Invalid username format.")

    elif status == "error":
        st.error("Something went wrong. Please try again.")

    # Display clickable username suggestions
    if st.session_state.username_suggestions:

        st.caption("Suggested usernames")

        for suggestion in st.session_state.username_suggestions:

            st.button(
                suggestion,
                key=f"suggestion_{suggestion}",
                use_container_width=True,
                on_click=select_suggestion,
                args=(suggestion,)
            )

    st.caption(
        "Your email address will remain private. "
        "Leaderboard participation is optional."
    )

