import streamlit as st
import yfinance as yf
import pandas as pd
import plotly.express as px
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

STARTING_BALANCE = 100000
MAX_PRICE_AGE_DAYS = 7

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
def get_stock_quote(symbol):

    try:
        stock = yf.Ticker(symbol.upper().strip())

        # Retrieve historical stock prices
        history = stock.history(
            period="1mo",
            auto_adjust=False
        )

        # Check whether stock data is available
        if history.empty:
            print(f"No stock data available for {symbol}")
            return None

        # Retrieve the stock's trading currency
        metadata = stock.history_metadata
        currency = metadata.get("currency")

      
        # Only allow stocks priced in US dollars
        if currency != "USD":
            print(
                f"Unsupported or unknown currency for {symbol}: {currency}",
                flush=True
            )

            return {
                "error": "unsupported_currency",
                "currency": currency
            }


        # Remove missing and invalid closing prices
        valid_prices = history["Close"].dropna()
        valid_prices = valid_prices[
            (valid_prices > 0) &
            (valid_prices < float("inf"))
        ]
        # Retrieve today's date in New York
        market_today = datetime.now(
            ZoneInfo("America/New_York")
        ).date()

        # Only use prices from previous calendar days
        valid_prices = valid_prices[
            valid_prices.index.date < market_today
        ]

        # Check whether any valid prices remain
        if valid_prices.empty:
            return None

        # Retrieve the date of the latest valid price
        price_date = valid_prices.index[-1].date()

        # Calculate how old the price is
        price_age = (market_today - price_date).days

        # Reject excessively outdated or future prices
        if price_age > MAX_PRICE_AGE_DAYS or price_age < 0:
            print(f"Invalid price date for {symbol}: {price_date}")
            return None

        # Retrieve the latest valid closing price
        price = float(valid_prices.iloc[-1])

        return {
            "price": round(price, 2),
            "date": price_date.isoformat(),
            "age": price_age,
            "currency": currency
        }
    except Exception as error:
        print(
            f"Stock price error for {symbol}: {error}",
            flush=True
        )
        return None
# Retrieve only the stock price for portfolio calculations
def get_stock_price(symbol):

    quote = get_stock_quote(symbol)

    if quote is None or "error" in quote:
        return None

    return quote["price"]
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


# Display the virtual trading page
def show_virtual_trading(supabase, user_id):
    
    st.markdown("""
        <style>
        [data-testid="stMetricValue"] {
            font-size: clamp(16px, 2vw, 26px) !important;
        }

        [data-testid="stMetricValue"] > div,
        [data-testid="stMetricLabel"],
        [data-testid="stMetricLabel"] p {
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: unset !important;
            overflow-wrap: anywhere;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("📈 Virtual Trading")

    st.caption(
        "Build your portfolio, practise investing "
        "and develop your skills without risking real money."
    )

    # Load saved portfolio
    portfolio = load_portfolio(supabase, user_id)

    stats = calculate_portfolio(portfolio)

    if "trade_message" in st.session_state:
        st.success(st.session_state.pop("trade_message"))

    # Portfolio overview
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Portfolio Value",
        f"${stats['portfolio_value']:,.2f}",
        f"{stats['total_return']:+.2f}%"
    )

    col2.metric(
        "Buying Power",
        f"${stats['cash']:,.2f}"
    )

    col3.metric(
        "Investment Value",
        f"${stats['market_value']:,.2f}"
    )

    col4.metric(
        "Total Profit / Loss",
        f"${stats['total_profit']:,.2f}"
    )

    if stats["unavailable_prices"]:
        st.warning(
            "Some stock prices are unavailable. "
            "Portfolio value is estimated."
        )

    st.divider()

    # Trading interface
    with st.container(border=True):

        st.subheader("Place a Trade")

        st.caption(
            "USD-listed stocks only. Trades use the latest "
            "available daily closing price, not live prices."
        )

        symbol = st.text_input(
            "Stock Symbol",
            value="AAPL",
            key="trade_symbol"
        ).upper().strip()

        quantity = st.number_input(
            "Number of Shares",
            min_value=1,
            value=1,
            step=1,
            key="trade_quantity"
        )

       
        quote = get_stock_quote(symbol) if symbol else None

        if quote is not None and quote.get("error") == "unsupported_currency":

            currency = quote.get("currency")

            if currency:
                st.warning(
                    f"This stock trades in {currency}. "
                    "Virtual Trading currently supports USD-priced stocks only. "
                    "You can still research this stock in Stock Analysis."
                )
            else:
                st.warning(
                    "Unable to verify the trading currency. "
                    "Trading is unavailable for this stock."
                )

        elif quote is not None:

            price = quote["price"]

            st.metric(
                "Latest Available Price",
                f"${price:,.2f} {quote['currency']}"
            )
            st.caption(
                f"Price date: {quote['date']} "
                f"({quote['age']} calendar days ago)"
            )
            total = quantity * price

            st.write(
                f"Estimated Trade Value: **${total:,.2f}**"
            )

            owned = portfolio["holdings"].get(
                symbol, {}
            ).get("quantity", 0)

            st.caption(f"Shares currently owned: {owned}")

            buy_col, sell_col = st.columns(2)

            if buy_col.button(
                "🟢 Buy Shares",
                type="primary",
                use_container_width=True,
                disabled=total > stats["cash"]
            ):

                success, message = buy_stock(
                    supabase,
                    portfolio,
                    symbol,
                    quantity,
                    price
                )

                if success:
                    st.session_state.trade_message = message
                    st.rerun()

                else:
                    st.error(message)

            if sell_col.button(
                "🔴 Sell Shares",
                use_container_width=True,
                disabled=quantity > owned
            ):

                success, message = sell_stock(
                    supabase,
                    portfolio,
                    symbol,
                    quantity,
                    price
                )

                if success:
                    st.session_state.trade_message = message
                    st.rerun()

                else:
                    st.error(message)

        else:

            st.warning(
                    "Stock price temporarily unavailable. "
                    "Check the symbol or try again later."            
            )

    st.divider()

    # Display current investments
    st.subheader("Your Investments")

    if stats["holdings_data"]:

        st.dataframe(
            stats["holdings_data"],
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "Your portfolio is empty. "
            "Purchase your first stock to get started!"
        )


    # Portfolio allocation chart
    st.divider()

    st.subheader("Portfolio Allocation")

    allocation = [
        {
            "Asset": "Available Cash",
            "Value": stats["cash"]
        }
    ]

    for holding in stats["holdings_data"]:

        allocation.append({
            "Asset": holding["Stock"],
            "Value": holding["Market Value"]
        })

    allocation_df = pd.DataFrame(allocation)

    fig = px.pie(
        allocation_df,
        names="Asset",
        values="Value",
        hole=0.65,
        color_discrete_sequence=[
            "#10B981",
            "#3B82F6",
            "#8B5CF6",
            "#F59E0B",
            "#EC4899",
            "#06B6D4"
        ]
    )

    fig.update_traces(
        textposition="inside",
        textinfo="percent"
    )

    fig.update_layout(
        height=380,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=10, r=10, t=20, b=20),
        legend_title_text="Assets"
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )
    # Detailed profit and loss
    st.divider()

    st.subheader("Investment Performance")

    realized_profit = sum(
        trade.get("profit", 0)
        for trade in portfolio["transaction_history"]
        if trade["type"] == "SELL"
    )

    unrealized_profit = (
        stats["market_value"] - stats["total_invested"]
    )

    profit_col1, profit_col2 = st.columns(2)

    profit_col1.metric(
        "Realized Profit / Loss",
        f"${realized_profit:,.2f}"
    )

    profit_col2.metric(
        "Unrealized Profit / Loss",
        f"${unrealized_profit:,.2f}"
    )

    st.caption(
        "Realized profit comes from completed sales. "
        "Unrealized profit represents gains or losses "
        "on stocks you currently own."
    )
    # Transaction history
    st.divider()

    st.subheader("Transaction History")

    history = portfolio["transaction_history"]

    if history:

        history_df = pd.DataFrame(history)

        history_df["date"] = pd.to_datetime(
            history_df["date"],
            utc=True
        ).dt.strftime("%Y-%m-%d %H:%M UTC")

        history_df = history_df.iloc[::-1]

        history_df = history_df.rename(columns={
            "type": "Action",
            "symbol": "Stock",
            "quantity": "Shares",
            "price": "Price",
            "total": "Total Value",
            "profit": "Realized Profit",
            "date": "Date"
        })

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Transaction History",
            data=history_df.to_csv(index=False),
            file_name="quantora_transactions.csv",
            mime="text/csv"
        )

    else:

        st.info(
            "No transactions yet. "
            "Your trades will appear here."
        )

    # Reset portfolio
    st.divider()

    with st.expander("Portfolio Settings"):

        st.subheader("Reset Portfolio")

        st.warning(
            "Resetting your portfolio will permanently "
            "remove your holdings and transaction history."
        )

        st.write(
            f"Your virtual cash balance will return "
            f"to ${STARTING_BALANCE:,.2f}."
        )

        confirm_reset = st.checkbox(
            "I understand that this cannot be undone.",
            key="confirm_portfolio_reset"
        )

        if st.button(
            "Reset Portfolio",
            disabled=not confirm_reset,
            key="reset_portfolio_button"
        ):

            reset_portfolio = {
                "user_id": user_id,
                "cash_balance": STARTING_BALANCE,
                "holdings": {},
                "transaction_history": []
            }

            try:

                save_portfolio(supabase, reset_portfolio)

            except Exception:

                st.error(
                    "Unable to reset portfolio. Please try again."
                )

            else:

                st.session_state.trade_message = (
                    "Your portfolio has been successfully reset!"
                )

                st.rerun()
