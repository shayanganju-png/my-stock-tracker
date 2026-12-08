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

# Calculate portfolio performance
def calculate_portfolio(portfolio):

    cash = float(portfolio["cash_balance"])

    holdings = portfolio["holdings"]

    total_market_value = 0
    total_invested = 0

    holdings_data = []
    unavailable_prices = []

    for symbol, holding in holdings.items():

        quantity = holding["quantity"]
        average_price = holding["average_price"]

        current_price = get_stock_price(symbol)

        if current_price is None:
            unavailable_prices.append(symbol)
            current_price = average_price

        cost_basis = quantity * average_price

        market_value = quantity * current_price

        profit_loss = market_value - cost_basis

        return_percentage = (
            profit_loss / cost_basis * 100
            if cost_basis > 0 else 0
        )

        total_market_value += market_value
        total_invested += cost_basis

        holdings_data.append({
            "Stock": symbol,
            "Shares": quantity,
            "Average Price": round(average_price, 2),
            "Current Price": round(current_price, 2),
            "Market Value": round(market_value, 2),
            "Profit/Loss": round(profit_loss, 2),
            "Return (%)": round(return_percentage, 2)
        })

    portfolio_value = cash + total_market_value

    total_profit = portfolio_value - STARTING_BALANCE

    total_return = (
        total_profit / STARTING_BALANCE
    ) * 100

    return {
        "cash": round(cash, 2),
        "market_value": round(total_market_value, 2),
        "total_invested": round(total_invested, 2),
        "portfolio_value": round(portfolio_value, 2),
        "total_profit": round(total_profit, 2),
        "total_return": round(total_return, 2),
        "holdings_data": holdings_data,
        "unavailable_prices": unavailable_prices
    }
