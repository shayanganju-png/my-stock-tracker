
import streamlit as st
from ai_usage import get_backend_client, get_verified_user


# Check whether a username is available
def check_username(username):

    # Verify that the user is logged in
    get_verified_user()

    # Connect to the trusted backend
    backend = get_backend_client()

    # Call the Supabase username function
    result = backend.rpc(
        "check_username",
        {"p_username": username}
    ).execute()

    return result.data


# Load the current user's profile
def load_profile():

    user = get_verified_user()

    supabase = st.session_state.supabase

    result = (
        supabase.table("user_profiles")
        .select("*")
        .eq("user_id", str(user.id))
        .execute()
    )

    if result.data:
        return result.data[0]

    return None
