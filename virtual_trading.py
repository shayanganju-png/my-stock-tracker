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
# Buy shares
def buy_stock(supabase, portfolio, symbol, quantity, price):

    symbol = symbol.upper().strip()

    if quantity <= 0 or price <= 0:
        return False, "Invalid quantity or price."

    total_cost = round(quantity * price, 2)

    cash = float(portfolio["cash_balance"])

    if total_cost > cash:
        return False, "Insufficient buying power."

    holdings = portfolio["holdings"]

    if symbol in holdings:

        old_quantity = holdings[symbol]["quantity"]
        old_price = holdings[symbol]["average_price"]

        new_quantity = old_quantity + quantity

        average_price = (
            (old_quantity * old_price) + total_cost
        ) / new_quantity

        holdings[symbol] = {
            "quantity": new_quantity,
            "average_price": average_price
        }

    else:

        holdings[symbol] = {
            "quantity": quantity,
            "average_price": price
        }

    portfolio["cash_balance"] = round(
        cash - total_cost, 2
    )

    portfolio["transaction_history"].append({
        "type": "BUY",
        "symbol": symbol,
        "quantity": quantity,
        "price": price,
        "total": total_cost,
        "date": datetime.now(timezone.utc).isoformat()
    })

    save_portfolio(supabase, portfolio)

    return True, f"Successfully purchased {quantity} shares of {symbol}."


# Sell shares
def sell_stock(supabase, portfolio, symbol, quantity, price):

    symbol = symbol.upper().strip()

    holdings = portfolio["holdings"]

    if quantity <= 0 or price <= 0:
        return False, "Invalid quantity or price."

    if symbol not in holdings:
        return False, "You do not own this stock."

    if quantity > holdings[symbol]["quantity"]:
        return False, "You do not own enough shares."

    total_value = round(quantity * price, 2)

    average_price = holdings[symbol]["average_price"]

    profit = round(
        (price - average_price) * quantity, 2
    )

    holdings[symbol]["quantity"] -= quantity

    if holdings[symbol]["quantity"] == 0:
        del holdings[symbol]

    portfolio["cash_balance"] = round(
        float(portfolio["cash_balance"]) + total_value, 2
    )

    portfolio["transaction_history"].append({
        "type": "SELL",
        "symbol": symbol,
        "quantity": quantity,
        "price": price,
        "total": total_value,
        "profit": profit,
        "date": datetime.now(timezone.utc).isoformat()
    })

    save_portfolio(supabase, portfolio)

    return True, f"Successfully sold {quantity} shares of {symbol}."
