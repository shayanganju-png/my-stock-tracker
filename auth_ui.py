
import streamlit as st
from textwrap import dedent


def show_auth(supabase):

    left, right = st.columns([1.2, 1], gap="large")

    # Left side - QuanTora branding
    with left:

        st.html(dedent("""
            <div style="padding: 35px 10px;">

                <h1 style="font-size:45px;">
                    Quan<span style="color:#34D399;">Tora</span>
                </h1>

                <p style="
                    color:#34D399;
                    font-weight:600;
                    letter-spacing:2px;
                ">
                    LEARN. ANALYZE. SIMULATE.
                </p>

                <h1 style="line-height:1.2;">
                    Learn smarter.<br>
                    Invest with knowledge.
                </h1>

                <p style="
                    color:#94A3B8;
                    font-size:18px;
                    line-height:1.8;
                ">
                    Discover the stock market, develop your
                    financial knowledge and practise trading
                    without risking real money.
                </p>

            </div>
        """))

        # Decorative financial chart
        st.html(dedent("""
            <svg viewBox="0 0 500 160"
                 style="width:100%;">

                <defs>
                    <linearGradient id="chartFill"
                        x1="0" y1="0" x2="0" y2="1">

                        <stop offset="0%"
                            stop-color="#10B981"
                            stop-opacity="0.3"/>

                        <stop offset="100%"
                            stop-color="#10B981"
                            stop-opacity="0"/>

                    </linearGradient>
                </defs>

                <path
                    d="M0 140 L40 120 L80 130
                       L120 90 L160 105 L200 65
                       L240 80 L280 45 L320 60
                       L360 25 L400 40 L450 10
                       L500 5 L500 160 L0 160 Z"
                    fill="url(#chartFill)"/>

                <path
                    d="M0 140 L40 120 L80 130
                       L120 90 L160 105 L200 65
                       L240 80 L280 45 L320 60
                       L360 25 L400 40 L450 10
                       L500 5"
                    fill="none"
                    stroke="#34D399"
                    stroke-width="4"
                    stroke-linejoin="round"/>

            </svg>
        """))

        col1, col2 = st.columns(2)

        col1.metric("Investing Lessons", "30")
        col2.metric("Knowledge Challenges", "10")

        st.divider()

        st.caption(
            "Learn and practise without risking real money."
        )

    # Right side - Authentication
    with right:

        with st.container(border=True):

            st.header("Welcome to QuanTora")

            st.caption(
                "Your journey to financial knowledge starts here."
            )

            login_tab, register_tab = st.tabs([
                "Log In",
                "Create Account"
            ])

            # Login section
            with login_tab:

                with st.form("login_form"):

                    email = st.text_input(
                        "Email Address",
                        placeholder="Enter your email",
                        key="login_email"
                    )

                    password = st.text_input(
                        "Password",
                        type="password",
                        placeholder="Enter your password",
                        key="login_password"
                    )

                    submitted = st.form_submit_button(
                        "Log In →",
                        type="primary",
                        use_container_width=True
                    )

                if submitted:

                    try:

                        response = supabase.auth.sign_in_with_password({
                            "email": email.strip(),
                            "password": password
                        })

                        st.session_state.user = response.user

                        st.rerun()

                    except Exception:

                        st.error(
                            "Unable to log in. Check your credentials."
                        )

            # Registration section
            with register_tab:

                with st.form("register_form"):

                    new_email = st.text_input(
                        "Email Address",
                        placeholder="Enter your email",
                        key="register_email"
                    )

                    new_password = st.text_input(
                        "Create Password",
                        type="password",
                        placeholder="Create a secure password",
                        key="register_password"
                    )

                    confirm_password = st.text_input(
                        "Confirm Password",
                        type="password",
                        placeholder="Re-enter your password",
                        key="confirm_password"
                    )

                    registered = st.form_submit_button(
                        "Create Account →",
                        type="primary",
                        use_container_width=True
                    )

                if registered:

                    if len(new_password) < 8:

                        st.warning(
                            "Password must contain at least 8 characters."
                        )

                    elif new_password != confirm_password:

                        st.error("Passwords do not match.")

                    else:

                        try:

                            response = supabase.auth.sign_up({
                                "email": new_email.strip(),
                                "password": new_password
                            })

                            st.success(
                                "Registration submitted! "
                                "Check your email if confirmation "
                                "is required."
                            )

                        except Exception:

                            st.error(
                                "Unable to create account. "
                                "Please try again later."
                            )

            st.divider()

            st.caption(
                "Your journey. Your pace. Your future."
            )
