
# QuanTora AI Usage Management
# Manages Qora's daily request and token limits.

import streamlit as st
from supabase import create_client
from datetime import datetime, timezone


# Define usage limits
DAILY_MESSAGE_LIMIT = 5
DAILY_TOKEN_LIMIT = 10000
MAX_QUESTION_LENGTH = 1000


# Create a secure backend database connection
def get_backend_client():

    return create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_SERVICE_ROLE_KEY"]
    )


# Verify the authenticated user
def get_verified_user():

    supabase = st.session_state.supabase
    response = supabase.auth.get_user()

    if response is None or response.user is None:
        raise PermissionError("Login required.")

    return response.user


# Reserve usage before sending an AI request
def reserve_request():

    user = get_verified_user()

    backend = get_backend_client()

    result = backend.rpc(
        "reserve_ai_request",
        {
            "p_user_id": str(user.id)
        }
    ).execute()

    return result.data


# Reserve usage for a backup AI request
def reserve_backup_request(parent_request_id):

    backend = get_backend_client()

    result = backend.rpc(
        "reserve_ai_backup",
        {
            "p_parent_request_id": parent_request_id
        }
    ).execute()

    return result.data

# Record actual token consumption
def finalize_request(request_id, actual_tokens):

    backend = get_backend_client()

    result = backend.rpc(
        "finalize_ai_request",
        {
            "p_request_id": request_id,
            "p_actual_tokens": actual_tokens
        }
    ).execute()

    return result.data


# Retrieve the current user's daily usage
def get_daily_usage():

    user = get_verified_user()

    supabase = st.session_state.supabase

    # Get today's date in UTC
    today = datetime.now(timezone.utc).date().isoformat()

    # Retrieve today's usage from Supabase
    result = (
        supabase.table("ai_daily_usage")
        .select("messages_used, tokens_used")
        .eq("user_id", str(user.id))
        .eq("usage_date", today)
        .execute()
    )

    # Return existing usage if available
    if result.data:
        return result.data[0]

    # New daily allowance
    return {
        "messages_used": 0,
        "tokens_used": 0
    }
