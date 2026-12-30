import streamlit as st
import yfinance as yf
from datetime import date
# Retrieve saved stocks belonging to the current user
def load_watchlist(supabase, user_id):

    response = (
        supabase.table("watchlists")
        .select("*")
        .eq("user_id", str(user_id))
        .order("created_at")
        .execute()
    )

    return response.data or []


# Permanently save a stock to the user's watchlist
def add_stock(supabase, user_id, symbol, target_price, notes):

    stock = {
        "user_id": str(user_id),
        "symbol": symbol.strip().upper(),
        "target_price": float(target_price),
        "notes": notes.strip()
    }

    response = (
        supabase.table("watchlists")
        .insert(stock)
        .execute()
    )

    return response.data

# Update an existing stock in the user's watchlist
def update_stock(supabase, user_id, stock_id, target_price, notes):

    updated_data = {
        "target_price": float(target_price),
        "notes": notes.strip()
    }

    response = (
        supabase.table("watchlists")
        .update(updated_data)
        .eq("user_id", str(user_id))
        .eq("id", str(stock_id))
        .execute()
    )

    return response.data

# Remove a stock from the user's watchlist
def delete_stock(supabase, user_id, stock_id):

    response = (
        supabase.table("watchlists")
        .delete()
        .eq("user_id", str(user_id))
        .eq("id", str(stock_id))
        .execute()
    )

    return response.data

# Retrieve updated market information
@st.cache_data(ttl=60)
def get_watchlist_quote(symbol):

    try:
        stock = yf.Ticker(symbol)

        history = stock.history(
            period="3mo",
            auto_adjust=False
        )

        if history.empty or "Close" not in history.columns:
            return None

        prices = history["Close"].dropna()

        prices = prices[
            (prices > 0) &
            (prices < float("inf"))
        ]

        if prices.empty:
            return None

        latest_price = float(prices.iloc[-1])
        price_date = prices.index[-1].date()
        
        price_age = (date.today() - price_date).days

        is_stale = price_age > 7 or price_age < 0
        
        price_age = (date.today() - price_date).days

        is_stale = price_age > 7 or price_age < 0

        currency = stock.history_metadata.get("currency") or "Unknown"

        short_trend = None
        long_trend = None
        signal = "⚪ INSUFFICIENT DATA"

        if len(prices) >= 30:

            short_trend = float(prices.tail(10).mean())
            long_trend = float(prices.tail(30).mean())

            if short_trend > long_trend:
                signal = "🟢 BULLISH TREND"

            elif short_trend < long_trend:
                signal = "🔴 BEARISH TREND"

            else:
                signal = "⚪ NEUTRAL TREND"


        return {
            "price": latest_price,
            "currency": currency,
            "date": price_date.isoformat(),
            "price_age": price_age,
            "is_stale": is_stale,
            "short_trend": short_trend,
            "long_trend": long_trend,
            "signal": signal
        }


    except Exception as error:
        print(f"Watchlist quote error for {symbol}: {error}", flush=True)
        return None
