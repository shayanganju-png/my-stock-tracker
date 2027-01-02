
import streamlit as st
import random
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


# Permanently register a username
def create_profile(username):

    user = get_verified_user()

    username = username.strip()

    status = check_username(username)

    if status != "available":
        return status

    backend = get_backend_client()

    try:

        backend.table("user_profiles").insert({
            "user_id": str(user.id),
            "username": username
        }).execute()

        return "success"

    except Exception as error:

        if getattr(error, "code", None) == "23505":

            if load_profile() is not None:
                return "profile_exists"

            return "taken"

        print(
            "Profile creation failed",
            flush=True
        )

        return "error"


# Retrieve the current user's official role
def get_user_role():

    user = get_verified_user()

    backend = get_backend_client()

    result = (
        backend.table("user_roles")
        .select("role")
        .eq("user_id", str(user.id))
        .execute()
    )

    if result.data:
        return result.data[0]["role"]

    return None


# Generate available username suggestions
def suggest_usernames(username):

    username = username.strip()

    suggestions = []

    for _ in range(10):

        suffix = str(random.randint(10, 9999))

        candidate = username[:20 - len(suffix)] + suffix

        if candidate in suggestions:
            continue

        if check_username(candidate) == "available":
            suggestions.append(candidate)

        if len(suggestions) == 3:
            break

    return suggestions


