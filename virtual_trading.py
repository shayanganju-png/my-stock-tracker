import streamlit as st
import yfinance as yf
from datetime import datetime, timezone

STARTING_BALANCE = 100000


# Load the user's saved portfolio
def load_portfolio(supabase, user_id):

    response = (
        supabase.table("virtual_portfolios")
        .select("*")
        .eq("user_id", user_id)
        .execute()
    )

    if response.data:
        return response.data[0]

    # Create a portfolio for a new user
    portfolio = {
        "user_id": user_id,
        "cash_balance": STARTING_BALANCE,
        "holdings": {},
        "transaction_history": []
    }

    supabase.table("virtual_portfolios").insert(
        portfolio
    ).execute()

    return portfolio


# Save the user's portfolio
def save_portfolio(supabase, portfolio):

    supabase.table("virtual_portfolios").update({
        "cash_balance": portfolio["cash_balance"],
        "holdings": portfolio["holdings"],
        "transaction_history": portfolio["transaction_history"],
        "updated_at": datetime.now(timezone.utc).isoformat()
    }).eq(
        "user_id", portfolio["user_id"]
    ).execute()


# Retrieve the latest available stock price
@st.cache_data(ttl=60)
def get_stock_price(symbol):

    try:
        stock = yf.Ticker(symbol.upper().strip())
        history = stock.history(period="5d", auto_adjust=False)

        if history.empty:
            return None

        price = float(history["Close"].iloc[-1])

        if price > 0:
            return round(price, 2)

        return None

    except Exception:
        return None
