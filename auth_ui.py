
import streamlit as st
from textwrap import dedent
import plotly.graph_objects as go

def show_auth(supabase):

    left, right = st.columns(    
        [1.2, 1],    
        gap="large",    
        vertical_alignment="center" )

    # Left side - QuanTora branding
    with left:

        st.html(dedent("""
            <div style="padding: 10px 10px;">

                <h1 style="font-size:45px;">
                    Quan<span style="color:#34D399;">Tora</span>
                </h1>

                <p style="color:#34D399;
                          font-weight:600;
                          letter-spacing:2px;">
                    LEARN. ANALYZE. SIMULATE.
                </p>

                <h1 style="line-height:1.2;">
                    Learn smarter.<br>
                    Invest with knowledge.
                </h1>

                <p style="color:#94A3B8;
                          font-size:18px;
                          line-height:1.8;">
                    Discover the stock market, develop your
                    financial knowledge and practise trading
                    without risking real money.
                </p>

            </div>
        """))

        # Decorative financial chart
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=list(range(13)),
            y=[20, 30, 25, 45, 38, 60, 52,
               75, 66, 90, 82, 105, 120],
            mode="lines",
            line=dict(
                color="#34D399",
                width=3,
                shape="spline"
            ),
            fill="tozeroy",
            fillcolor="rgba(16,185,129,0.10)",
            hoverinfo="skip"
        ))

        fig.update_layout(
            height=180,
            margin=dict(l=0, r=0, t=0, b=0),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            xaxis=dict(visible=False, fixedrange=True),
            yaxis=dict(visible=False, fixedrange=True),
            showlegend=False
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False},
            key="auth_chart"
        )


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

                with st.form("login_form", border=False):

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

                    except Exception as e:

                        error_message = str(e).lower()

                        if "email not confirmed" in error_message:

                            st.warning(
                                "Please verify your email address "
                                "before logging in."
                            )

                        elif "invalid login credentials" in error_message:

                            st.error(
                                "Incorrect email or password."
                            )

                        elif "rate limit" in error_message:

                            st.warning(
                                "Too many attempts. "
                                "Please try again later."
                            )

                        else:

                            st.error(
                                "Unable to log in. "
                                "Please try again."
                            )
                                            with st.expander("Forgot your password?"):

                    reset_email = st.text_input(
                        "Enter your email address",
                        key="reset_email"
                    )

                    if st.button("Send Password Reset Email"):

                        if not reset_email.strip():

                            st.warning("Please enter your email.")

                        else:

                           try:

                                supabase.auth.reset_password_for_email(
                                    reset_email.strip(),
                                    {
                                        "redirect_to":
                                        "https://shayan-my-stock-tracker.streamlit.app/"
                                    }
                                )

                                st.success(
                                    "If an account exists, a password "
                                    "reset email will be sent."
                                )

                           except Exception:
 
                                st.error(
                                    "Unable to send reset email. "
                                    "Please try again later."
                                )
            # Registration section
            with register_tab:

                with st.form("register_form", border=False):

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
                                "password": new_password,
                                "options": {
                                    "email_redirect_to":
                                    "https://shayan-my-stock-tracker.streamlit.app/"
                                }
                            })

                            st.success(
                                "Account registration submitted!"
                            )

                            st.info(
                                "Check your inbox and click the "
                                "verification link to activate "
                                "your QuanTora account."
                            )

                            st.caption(
                                "Can't find the email? "
                                "Check your spam or junk folder."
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
