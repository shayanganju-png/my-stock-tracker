
import streamlit as st
import user_profiles as profiles


# Display the username selection screen
def show_username_selection():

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
        key="username_input"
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

            if status == "available":
                st.success("Username is available!")

            elif status == "taken":
                st.error("This username is already taken.")

            elif status == "reserved":
                st.error("This username is reserved.")

            else:
                st.error("Invalid username format.")

        except Exception:
            st.error(
                "Unable to check availability. "
                "Please try again."
            )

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
                st.rerun()

            elif status == "taken":
                st.error("This username is already taken.")

            elif status == "reserved":
                st.error("This username is reserved.")

            elif status == "invalid":
                st.error("Invalid username format.")

            else:
                st.error("Unable to create your profile.")

        except Exception:
            st.error("Something went wrong. Please try again.")

    st.caption(
        "Your email address will remain private. "
        "Leaderboard participation is optional."
    )
