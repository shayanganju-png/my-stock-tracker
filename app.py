
import streamlit as st
import learning_progress as lp
import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
from supabase import create_client


# Creates a visual sidebar to organize information within the app
st.set_page_config(
    page_title="QuanTora",
    page_icon="📈",
    layout="wide"
)
# Connect QuanTora to Supabase
if "supabase" not in st.session_state:
    st.session_state.supabase = create_client(
        st.secrets["SUPABASE_URL"],
        st.secrets["SUPABASE_KEY"]
    )

supabase = st.session_state.supabase
# Initialize user login status
if "user" not in st.session_state:
    st.session_state.user = None

# Registration and login page
if st.session_state.user is None:

    st.title("Welcome to QuanTora")
    st.caption("Learn. Analyze. Simulate.")

    login_tab, register_tab = st.tabs(
        ["Log In", "Create Account"]
    )

    with login_tab:
        email = st.text_input("Email", key="login_email")
        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        if st.button("Log In"):
            try:
                response = supabase.auth.sign_in_with_password({
                    "email": email,
                    "password": password
                })

                st.session_state.user = response.user
                st.rerun()

            except Exception:
                st.error("Unable to log in. Check your credentials.")

    with register_tab:
        new_email = st.text_input("Email", key="register_email")

        new_password = st.text_input(
            "Create Password",
            type="password",
            key="register_password"
        )
        if st.button("Create Account"):
            try:
                response = supabase.auth.sign_up({
                    "email": new_email,
                    "password": new_password
                })

                st.success(
                    "Registration submitted! Check your email "
                    "if confirmation is required."
                )

            except Exception as e:
                st.error(str(e))
    st.stop()
st.sidebar.title("📈 QuanTora")
# Initialize the user's experience level
if "experience_level" not in st.session_state:
    st.session_state.experience_level = None

# Display the onboarding page
if st.session_state.experience_level is None:

    st.title("Welcome to QuanTora")
    st.subheader("What's your investing experience?")
    st.write("Choose your personalized investing journey.")

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.header("🎓 Beginner")
            st.write("I'm new to investing.")
            st.write("✓ Learn stock market fundamentals")
            st.write("✓ Practice virtual trading")
            st.write("✓ Explore beginner-friendly analysis")

            if st.button("Choose Beginner"):
                st.session_state.experience_level = "Beginner"
                st.rerun()

    with col2:
        with st.container(border=True):
            st.header("📊 Experienced")
            st.write("I have investing experience.")
            st.write("✓ Advanced stock analysis")
            st.write("✓ Mathematical predictions")
            st.write("✓ Portfolio analytics")

            if st.button("Choose Experienced"):
                st.session_state.experience_level = "Experienced"
                st.rerun()

    st.stop()
st.sidebar.caption("Your Financial Analytics Platform")

# Navigation based on experience level
if st.session_state.experience_level == "Beginner":
    pages = [
        "Dashboard",
        "Learn to Invest",
        "Stock Market Glossary",
        "Knowledge Quiz",
        "My Watchlist",
        "Stock Analysis",
        "Virtual Trading",
        "Market News"
    ]
else:
    pages = [
        "Dashboard",
        "My Watchlist",
        "Stock Analysis",
        "Virtual Trading",
        "Predictions",
        "Portfolio Analytics",
        "Market News"
    ]

page = st.sidebar.radio("Navigation", pages)

st.sidebar.divider()
st.sidebar.caption("Quantora | Version 1.0")
user_id = str(st.session_state.user.id)

progress = lp.load_progress(supabase, user_id)

lp.show_progress_sidebar(progress)
# Initialize the portfolio list
if "portfolio_list" not in st.session_state:
    st.session_state.portfolio_list = []

# WATCHLIST PAGE
if page == "My Watchlist":
    st.title("📈 My Personal Stock Watchlist")

    # Inputs to add a stock to your watchlist
    ticker = st.text_input("Enter Stock Ticker (e.g., AAPL, NVDA):").upper()
    target_price = st.number_input(
        "Enter your target 'BUY' price ($):",
        min_value=0.01,
        value=100.0
    )
    notes = st.text_area("Why are you watching this stock?")

    # Save and display the target alert
    if st.button("Add to Watchlist"):
        if ticker != "":

            # Download recent market data
            stock_data_fetch = yf.download(
                ticker,
                period="5d",
                multi_level_index=False
            )

            if not stock_data_fetch.empty:
                live_market_price = float(stock_data_fetch["Close"].iloc[-1])

                # Download historical data to check market trends
                history_data = yf.download(
                    ticker,
                    period="3mo",
                    multi_level_index=False
                )

                # Calculate short-term and long-term trends
                if len(history_data) < 30:
                    signal = "⚪ INSUFFICIENT DATA"

                else:
                    short_trend = float(history_data["Close"].rolling(window=10).mean().iloc[-1])
                    long_trend = float(history_data["Close"].rolling(window=30).mean().iloc[-1])

                    # Compare the moving averages
                    if short_trend > long_trend:
                        signal = "🟢 BULLISH TREND"
                    elif short_trend < long_trend:
                        signal = "🔴 BEARISH TREND"
                    else:
                        signal = "⚪ NEUTRAL TREND"

                # Package everything into a dictionary
                stock_package = {
                    "symbol": ticker,
                    "qty": 10,
                    "buy_price": target_price,
                    "live_price": live_market_price,
                    "status_signal": signal,
                    "notes": notes
                }

                st.session_state.portfolio_list.append(stock_package)

                st.success(f"Added {ticker} to your tracking dashboard!")

            else:
                st.error("No stock data found. Check your ticker symbol.")

        else:
            st.error("Please enter a valid stock ticker symbol.")

    st.write("---")
    st.subheader("📋 Portfolio Summary View")

    # Display all saved stocks
    for item in st.session_state.portfolio_list:
        pct_change = (
            (item["live_price"] - item["buy_price"])
            / item["buy_price"]
        ) * 100

        if pct_change > 0:
            st.warning(
                f"🔺 {item['symbol']} | "
                f"Price: ${item['live_price']:.2f} | "
                f"Above Target: {pct_change:.2f}% | "
                f"Trend: {item['status_signal']}"
            )

        else:
            st.success(
                f"🔻 {item['symbol']} | "
                f"Price: ${item['live_price']:.2f} | "
                f"Target Reached | "
                f"Trend: {item['status_signal']}"
            )

    # Display the interactive stock chart
    if st.session_state.portfolio_list:
        st.write("---")

        with st.container(border=True):
            st.subheader("📈 Live Trend Analytics")

            last_stock = st.session_state.portfolio_list[-1]["symbol"]

            # Allow users to select a time range
            time_range = st.radio(
                "Time Range",
                ["1D", "1W", "1M", "1Y", "5Y", "Max"],
                index=2,
                horizontal=True
            )

            # Determine the period and frequency of stock data
            if time_range == "1D":
                period = "1d"
                interval = "1m"

            elif time_range == "1W":
                period = "5d"
                interval = "15m"

            elif time_range == "1M":
                period = "1mo"
                interval = "1d"

            elif time_range == "1Y":
                period = "1y"
                interval = "1d"

            elif time_range == "5Y":
                period = "5y"
                interval = "1wk"

            else:
                period = "max"
                interval = "1mo"

            # Download stock data for the selected time range
            chart_data = yf.download(
                last_stock,
                period=period,
                interval=interval,
                multi_level_index=False
            )

            if chart_data.empty:
                st.warning("No chart data available for this time range.")

            else:
                # Calculate the price change over the selected period
                first_price = float(chart_data["Close"].iloc[0])
                latest_price = float(chart_data["Close"].iloc[-1])

                price_change = latest_price - first_price
                percent_change = (price_change / first_price) * 100

                # Display the latest price and percentage change
                st.metric(
                    last_stock,
                    f"${latest_price:,.2f}",
                    f"{price_change:+.2f} ({percent_change:+.2f}%)"
                )

                # Change the graph colour based on performance
                if price_change >= 0:
                    line_color = "#4ADE80"
                else:
                    line_color = "#EF5350"

                # Format the horizontal axis
                if time_range == "1D":
                    time_labels = chart_data.index.strftime("%H:%M")
                elif time_range == "1W":
                    time_labels = chart_data.index.strftime("%b %d %H:%M")
                elif time_range == "1M":
                    time_labels = chart_data.index.strftime("%b %d")
                else:
                    time_labels = chart_data.index.strftime("%b %d, %Y")

                # Create a clean line graph
                fig = go.Figure()

                fig.add_trace(go.Scatter(
                    x=time_labels,
                    y=chart_data["Close"],
                    mode="lines",
                    line=dict(
                        color=line_color,
                        width=2
                    ),
                    hovertemplate="%{x}<br>Price: $%{y:.2f}<extra></extra>"
                ))

                # Customize the appearance of the graph
                fig.update_layout(
                    template="plotly_dark",
                    height=380,
                    paper_bgcolor="#101720",
                    plot_bgcolor="#101720",
                    showlegend=False,
                    hovermode="x unified",
                    margin=dict(l=15, r=15, t=15, b=30),

                    xaxis=dict(
                        type="category",
                        showgrid=False,
                        nticks=6,
                        tickangle=0
                    ),

                    yaxis=dict(
                        side="right",
                        showgrid=True,
                        gridcolor="#263240",
                        tickformat=".2f",
                        autorange=True
                    )
                )

                st.plotly_chart(fig, use_container_width=True)

# DASHBOARD PAGE

elif page == "Dashboard":
    st.title("Market Dashboard")
    st.caption("Your financial overview at a glance")

    with st.expander("👋 New to investing? Start here!"):
        st.write("Welcome to Quantora!")

        st.markdown("""
        **Follow these steps to get started:**

        1. Learn how the stock market works.
        2. Explore companies using Stock Analysis.
        3. Add interesting stocks to My Watchlist.
        4. Practise investing using Virtual Trading.
        5. Track your progress without risking real money.
        """)

        st.info("All trades are simulated. No real money is required.")

    # MARKET OVERVIEW
    st.subheader("Market Overview")

    indices = {
        "S&P 500": "^GSPC",
        "NASDAQ": "^IXIC",
        "Dow Jones": "^DJI"
    }

    columns = st.columns(3)

    # Display market indices and daily percentage changes
    for col, (name, ticker) in zip(columns, indices.items()):

        data = yf.Ticker(ticker).history(period="1mo")

        with col:
            with st.container(border=True):

                if len(data) >= 2:

                    current = float(data["Close"].iloc[-1])
                    previous = float(data["Close"].iloc[-2])

                    change = ((current - previous) / previous) * 100

                    st.metric(
                        name,
                        f"{current:,.2f}",
                        f"{change:+.2f}%"
                    )

                    color = "#22C55E" if change >= 0 else "#EF4444"

                    mini_chart = go.Figure()

                    mini_chart.add_trace(go.Scatter(
                        x=data.index,
                        y=data["Close"],
                        mode="lines",
                        line=dict(color=color, width=2)
                    ))

                    mini_chart.update_layout(
                        height=90,
                        margin=dict(l=0, r=0, t=0, b=0),
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        xaxis=dict(visible=False),
                        yaxis=dict(visible=False),
                        showlegend=False
                    )

                    st.plotly_chart(
                        mini_chart,
                        use_container_width=True,
                        config={"displayModeBar": False}
                    )

                else:
                    st.metric(name, "Unavailable")

    st.divider()

    # INTERACTIVE MARKET PERFORMANCE
    st.subheader("Market Performance")

    col1, col2 = st.columns([1, 2])

    with col1:
        selected_market = st.selectbox(
            "Select Market",
            list(indices.keys())
        )

    with col2:
        time_range = st.radio(
            "Time Range",
            ["1D", "1W", "1M", "1Y", "5Y"],
            index=2,
            horizontal=True
        )

    ranges = {
        "1D": ("1d", "5m"),
        "1W": ("5d", "30m"),
        "1M": ("1mo", "1d"),
        "1Y": ("1y", "1d"),
        "5Y": ("5y", "1wk")
    }

    period, interval = ranges[time_range]

    market_data = yf.Ticker(
        indices[selected_market]
    ).history(
        period=period,
        interval=interval
    )

    if not market_data.empty:

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=market_data.index,
            y=market_data["Close"],
            mode="lines",
            line=dict(
                color="#38BDF8",
                width=2
            ),
            hovertemplate="%{x}<br>Value: %{y:,.2f}<extra></extra>"
        ))

        fig.update_layout(
            template="plotly_dark",
            height=350,
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            margin=dict(l=10, r=10, t=10, b=10),
            hovermode="x unified",
            showlegend=False,
            xaxis=dict(
                type="category",
                nticks=6,
                showgrid=False,
                tickangle=0
            ),
            yaxis=dict(
                side="right",
                gridcolor="#263449",
                tickformat=",.0f"
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True,
            config={"displayModeBar": False}
        )

    else:
        st.warning("Market data is currently unavailable.")

    st.divider()

    # STOCK MARKET MOVERS
    st.subheader("Market Movers")

    st.caption("Daily performance of selected popular US stocks")
    
    popular_stocks = [
        # Technology
        "AAPL", "NVDA", "MSFT", "AMD", "INTC",
        "ORCL", "IBM", "AVGO", "QCOM", "CRM",
    
        # Consumer and entertainment
        "AMZN", "TSLA", "NFLX", "DIS", "NKE",
        "WMT", "COST", "MCD", "SBUX", "TGT",
    
        # Communication
        "META", "GOOGL", "SNAP", "VZ", "T",
    
        # Banking and finance
        "JPM", "BAC", "GS", "MS", "V",
        "MA", "WFC", "AXP",
    
        # Healthcare
        "JNJ", "PFE", "UNH", "LLY", "ABBV",
        "MRK", "CVS",
    
        # Energy and industrial
        "XOM", "CVX", "COP", "BA", "CAT",
        "GE", "F", "GM", "UPS", "FDX"
    ]
      

    movers = []

    # Calculate daily returns
    for symbol in popular_stocks:

        data = yf.Ticker(symbol).history(period="5d")

        if len(data) >= 2:

            current = float(data["Close"].iloc[-1])
            previous = float(data["Close"].iloc[-2])

            change = ((current - previous) / previous) * 100

            movers.append({
                "Stock": symbol,
                "Price": current,
                "Change": change
            })

    # Separate positive and negative returns
    gainers = sorted(
        [stock for stock in movers if stock["Change"] > 0],
        key=lambda stock: stock["Change"],
        reverse=True
    )[:5]

    losers = sorted(
        [stock for stock in movers if stock["Change"] < 0],
        key=lambda stock: stock["Change"]
    )[:5]

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):

            st.subheader("Top Gainers")

            if not gainers:
                st.caption("No gainers in the selected stocks.")

            for stock in gainers:

                left, right = st.columns(2)

                left.write(f"**{stock['Stock']}**")

                right.markdown(
                    f":green[{stock['Change']:+.2f}%]"
                )

                left.caption(f"${stock['Price']:,.2f}")

                st.divider()

    with col2:
        with st.container(border=True):

            st.subheader("Top Losers")

            if not losers:
                st.caption("No losers in the selected stocks.")

            for stock in losers:

                left, right = st.columns(2)

                left.write(f"**{stock['Stock']}**")

                right.markdown(
                    f":red[{stock['Change']:+.2f}%]"
                )

                left.caption(f"${stock['Price']:,.2f}")

                st.divider()

    st.divider()

    # PERSONAL PORTFOLIO OVERVIEW
    st.subheader("Your Portfolio")

    cash = st.session_state.get("cash", 10000.0)
    holdings = st.session_state.get("holdings", {})

    holdings_value = 0
    portfolio_complete = True

    # Calculate the current value of owned shares
    for symbol, quantity in holdings.items():

        data = yf.Ticker(symbol).history(period="5d")

        if not data.empty:

            price = float(data["Close"].iloc[-1])
            holdings_value += price * quantity

        else:
            portfolio_complete = False

    total_value = cash + holdings_value

    profit = total_value - 10000

    total_return = (profit / 10000) * 100

    watchlist_count = len(
        st.session_state.portfolio_list
    )

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Available Cash",
        f"${cash:,.2f}"
    )

    if portfolio_complete:

        col2.metric(
            "Portfolio Value",
            f"${total_value:,.2f}"
        )

        col3.metric(
            "Total Return",
            f"{total_return:+.2f}%"
        )

    else:

        col2.metric("Portfolio Value", "Unavailable")
        col3.metric("Total Return", "Unavailable")

    col4.metric(
        "Watched Stocks",
        watchlist_count
    )

    st.divider()

    # WATCHLIST OVERVIEW
    st.subheader("Your Watchlist")

    watchlist = st.session_state.portfolio_list

    if watchlist:

        watchlist_data = []

        for item in watchlist:

            symbol = item["symbol"]
            target = item["buy_price"]

            data = yf.Ticker(symbol).history(period="5d")

            if not data.empty:

                price = float(data["Close"].iloc[-1])

                watchlist_data.append({
                    "Stock": symbol,
                    "Latest Price": f"${price:,.2f}",
                    "Target Price": f"${target:,.2f}",
                    "Status": "Target Reached" if price <= target else "Above Target"
                })

        st.dataframe(
            watchlist_data,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "Add stocks to My Watchlist to see them here."
        )

    st.caption(
        "Quantora | Market data provided by Yahoo Finance. "
        "Prices may be delayed."
    )


# STOCK ANALYSIS PAGE

elif page == "Stock Analysis":
    st.title("📊 Stock Analysis")
    st.write("Research and analyze individual companies.")

    # Allow users to search for a company
    symbol = st.text_input(
        "Enter a stock ticker:", "AAPL"
    ).strip().upper()

    if symbol:
        stock = yf.Ticker(symbol)
        data = stock.history(period="1y")

        if data.empty:
            st.error("No stock data found.")

        else:
            info = stock.info

            st.header(info.get("longName", symbol))

            latest_price = data["Close"].iloc[-1]

            st.metric("Latest Price", f"${latest_price:,.2f}")

            # Display company financial statistics
            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Market Cap",
                f"${info['marketCap']:,}" if info.get("marketCap") else "N/A"
            )

            col2.metric(
                "P/E Ratio",
                info.get("trailingPE", "N/A")
            )

            col3.metric(
                "Trading Volume",
                f"{data['Volume'].iloc[-1]:,}"
            )

            col4, col5, col6 = st.columns(3)

            col4.metric(
                "52-Week High",
                info.get("fiftyTwoWeekHigh", "N/A")
            )

            col5.metric(
                "52-Week Low",
                info.get("fiftyTwoWeekLow", "N/A")
            )

            col6.metric(
                "Sector",
                info.get("sector", "N/A")
            )

            st.divider()
            st.subheader("Historical Performance")

            # Calculate the 30-day moving average
            data["MA30"] = data["Close"].rolling(30).mean()

            # Create the stock performance graph
            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=data.index,
                y=data["Close"],
                name="Closing Price",
                line=dict(color="#4ADE80", width=2)
            ))

            fig.add_trace(go.Scatter(
                x=data.index,
                y=data["MA30"],
                name="30-Day Moving Average",
                line=dict(color="#60A5FA", width=2)
            ))

            fig.update_layout(
                template="plotly_dark",
                height=420,
                paper_bgcolor="#101720",
                plot_bgcolor="#101720",
                hovermode="x unified",
                yaxis=dict(side="right"),
                xaxis=dict(showgrid=False),
                legend=dict(orientation="h")
            )

            st.plotly_chart(fig, use_container_width=True)

            # Display information about the company
            st.subheader("About the Company")

            st.write(
                info.get(
                    "longBusinessSummary",
                    "Company description unavailable."
                )
            )


# VIRTUAL TRADING PAGE

elif page == "Virtual Trading":
    st.title("💰 Virtual Trading")
    st.caption("Practice investing without risking real money.")

    # Initialize the virtual trading account
    if "cash" not in st.session_state:
        st.session_state.cash = 10000.0

    if "holdings" not in st.session_state:
        st.session_state.holdings = {}

    if "transactions" not in st.session_state:
        st.session_state.transactions = []

    st.subheader("Place a Trade")

    symbol = st.text_input("Stock Ticker", "AAPL").strip().upper()

    shares = st.number_input(
        "Number of Shares",
        min_value=1,
        step=1
    )

    if symbol:
        data = yf.Ticker(symbol).history(period="5d")

        if not data.empty:
            price = float(data["Close"].iloc[-1])
            cost = price * shares

            col1, col2 = st.columns(2)

            col1.metric("Stock Price", f"${price:,.2f}")
            col2.metric("Transaction Value", f"${cost:,.2f}")

            buy_col, sell_col = st.columns(2)

            # Buy virtual shares
            if buy_col.button("Buy Shares"):
                if cost <= st.session_state.cash:
                    st.session_state.cash -= cost

                    st.session_state.holdings[symbol] = (
                        st.session_state.holdings.get(symbol, 0)
                        + shares
                    )

                    st.session_state.transactions.append({
                        "Action": "BUY",
                        "Stock": symbol,
                        "Shares": shares,
                        "Price": price,
                        "Total": cost
                    })

                    st.success(f"Purchased {shares} shares of {symbol}!")

                else:
                    st.error("Insufficient funds.")

            # Sell virtual shares
            if sell_col.button("Sell Shares"):
                owned = st.session_state.holdings.get(symbol, 0)

                if shares <= owned:
                    st.session_state.cash += cost
                    st.session_state.holdings[symbol] -= shares

                    if st.session_state.holdings[symbol] == 0:
                        del st.session_state.holdings[symbol]

                    st.session_state.transactions.append({
                        "Action": "SELL",
                        "Stock": symbol,
                        "Shares": shares,
                        "Price": price,
                        "Total": cost
                    })

                    st.success(f"Sold {shares} shares of {symbol}!")

                else:
                    st.error("You do not own enough shares.")

        else:
            st.error("Stock data unavailable.")

    st.divider()
    st.subheader("📊 Portfolio Summary")

    holdings_value = 0
    portfolio_complete = True
    portfolio_data = []

    # Calculate the value of each holding
    for ticker, quantity in st.session_state.holdings.items():

        stock_data = yf.Ticker(ticker).history(period="5d")

        if not stock_data.empty:
            current_price = float(stock_data["Close"].iloc[-1])
            value = current_price * quantity
            holdings_value += value

            portfolio_data.append({
                "Stock": ticker,
                "Shares": quantity,
                "Price": current_price,
                "Value": value
            })

        else:
            portfolio_complete = False
            st.warning(f"Price unavailable for {ticker}")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Available Cash",
        f"${st.session_state.cash:,.2f}"
    )

    if portfolio_complete:
        total_value = st.session_state.cash + holdings_value
        profit = total_value - 10000
        return_pct = (profit / 10000) * 100

        col2.metric(
            "Portfolio Value",
            f"${total_value:,.2f}",
            f"{return_pct:+.2f}%"
        )

        col3.metric("Total Profit/Loss", f"${profit:,.2f}")

    st.subheader("My Holdings")

    if portfolio_data:
        st.dataframe(portfolio_data, use_container_width=True)

        fig = px.pie(
            portfolio_data,
            names="Stock",
            values="Value",
            title="Portfolio Allocation",
            hole=0.5
        )

        st.plotly_chart(fig, use_container_width=True)

    else:
        st.info("You have no holdings yet.")

    st.subheader("Transaction History")

    if st.session_state.transactions:
        st.dataframe(
            st.session_state.transactions,
            use_container_width=True
        )
    else:
        st.info("No transactions yet.")


# PREDICTIONS PAGE

elif page == "Predictions":
    st.title("🔮 Stock Prediction Lab")
    st.write("Explore mathematical stock forecasting models.")

    symbol = st.text_input(
        "Enter Stock Ticker", "AAPL"
    ).strip().upper()

    future_days = st.slider(
        "Trading Days to Predict",
        min_value=7,
        max_value=30,
        value=14
    )

    if st.button("Generate Prediction"):

        data = yf.Ticker(symbol).history(period="6mo")
        data = data.dropna(subset=["Close"])

        if len(data) < 30:
            st.error("Insufficient historical data.")

        else:
            prices = data["Close"].to_numpy()

            # Assign a numerical value to each trading day
            x = np.arange(len(prices))

            # Calculate the slope and intercept
            slope, intercept = np.polyfit(x, prices, 1)

            # Calculate the historical trend line
            fitted_prices = slope * x + intercept

            # Generate future trading days
            future_x = np.arange(
                len(prices),
                len(prices) + future_days
            )

            # Predict future prices using y = mx + b
            predictions = slope * future_x + intercept

            latest_price = float(prices[-1])
            predicted_price = float(predictions[-1])

            predicted_change = (
                (predicted_price - latest_price)
                / latest_price
            ) * 100

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Current Price",
                f"${latest_price:,.2f}"
            )

            col2.metric(
                "Estimated Future Price",
                f"${predicted_price:,.2f}",
                f"{predicted_change:+.2f}%"
            )

            col3.metric("Model Slope", f"{slope:.4f}")

            # Create the prediction graph
            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=x,
                y=prices,
                name="Historical Price",
                line=dict(color="#4ADE80", width=2)
            ))

            fig.add_trace(go.Scatter(
                x=x,
                y=fitted_prices,
                name="Regression Trend",
                line=dict(color="#60A5FA", width=2)
            ))

            fig.add_trace(go.Scatter(
                x=future_x,
                y=predictions,
                name="Predicted Price",
                line=dict(
                    color="#A78BFA",
                    width=2,
                    dash="dash"
                )
            ))

            fig.update_layout(
                template="plotly_dark",
                height=420,
                paper_bgcolor="#101720",
                plot_bgcolor="#101720",
                xaxis_title="Trading Day",
                yaxis_title="Stock Price ($)",
                yaxis=dict(side="right"),
                hovermode="x unified"
            )

            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Mathematical Model")

            st.latex("y = mx + b")

            st.write(f"Slope (m): {slope:.4f}")
            st.write(f"Y-intercept (b): {intercept:.4f}")

            if slope > 0:
                st.info("The historical regression trend is positive.")

            elif slope < 0:
                st.info("The historical regression trend is negative.")

            else:
                st.info("The historical regression trend is neutral.")

            st.warning(
                "This is an experimental mathematical forecast, "
                "not investment advice or a guaranteed future price."
            )


# MARKET NEWS PAGE

elif page == "Market News":
    st.title("📰 Market News")
    st.write("Stay updated with company-specific financial news.")

    symbol = st.text_input(
        "Search Company Ticker", "AAPL"
    ).strip().upper()

    if st.button("Find News"):

        try:
            stock = yf.Ticker(symbol)
            news = stock.news

            if not news:
                st.warning("No news articles found.")

            else:
                st.subheader(f"Latest News for {symbol}")

                for article in news[:10]:

                    content = article.get("content", article)

                    title = content.get(
                        "title", "Untitled Article"
                    )

                    provider = content.get("provider") or {}

                    publisher = provider.get(
                        "displayName",
                        content.get("publisher", "Unknown Source")
                    )

                    summary = content.get("summary", "")
                    date = content.get("pubDate", "")

                    canonical = content.get("canonicalUrl") or {}
                    clickthrough = content.get("clickThroughUrl") or {}

                    url = (
                        canonical.get("url")
                        or clickthrough.get("url")
                        or content.get("link", "")
                    )

                    with st.container(border=True):

                        st.subheader(title)
                        st.caption(f"{publisher} | {date[:10]}")

                        if summary:
                            st.write(summary)

                        if url:
                            st.link_button(
                                "Read Full Article",
                                url
                            )

        except Exception:
            st.error("Unable to retrieve news. Please try again.")
elif page == "Learn to Invest":

    st.title("Learn to Invest")
    st.caption("Build your investing knowledge from the ground up.")

    lessons = {
        "1. What is a Stock?":
            "A stock represents a small ownership share in a company. "
            "When you purchase a stock, you become a shareholder.",

        "2. How the Stock Market Works":
            "The stock market allows investors to buy and sell shares "
            "of publicly traded companies.",

        "3. Why Stock Prices Change":
            "Stock prices change based on supply, demand, company "
            "performance, economic conditions and investor expectations.",

        "4. Risk and Return":
            "Investing involves risk. Higher potential returns often "
            "come with greater uncertainty and potential losses.",

        "5. Diversification":
            "Diversification means spreading investments across "
            "different companies, industries and asset types.",

        "6. Understanding ETFs":
            "An ETF is an exchange-traded fund that can hold a "
            "collection of stocks, bonds or other investments.",

        "7. Dividends":
            "Dividends are payments that some companies distribute "
            "to their shareholders.",

        "8. Reading Stock Charts":
            "Stock charts display historical price movements. "
            "They help investors understand past performance.",

        "9. Market Orders and Limit Orders":
            "A market order executes at the available market price. "
            "A limit order specifies a maximum buying price or "
            "minimum selling price.",

        "10. Virtual Trading":
            "Virtual trading allows you to practise buying and "
            "selling stocks using simulated money."
    }

    if "completed_lessons" not in st.session_state:
        st.session_state.completed_lessons = []

    completed = len(st.session_state.completed_lessons)

    st.metric("Lessons Completed", f"{completed}/{len(lessons)}")
    st.progress(completed / len(lessons))

    st.divider()

    selected_lesson = st.selectbox(
        "Choose a lesson",
        list(lessons.keys())
    )

    with st.container(border=True):

        st.subheader(selected_lesson)
        st.write(lessons[selected_lesson])

        if selected_lesson in st.session_state.completed_lessons:
            st.success("Lesson completed!")

        else:
            if st.button("Mark as Complete"):
                st.session_state.completed_lessons.append(
                    selected_lesson
                )
                st.rerun()

    st.info(
        "Test your understanding in the Knowledge Quiz "
        "after completing your lessons."
    )
elif page == "Stock Market Glossary":

    st.title("Stock Market Glossary")
    st.caption("Understand the language of investing.")

    glossary = {
        "Stock": "A share of ownership in a company.",

        "Share": "An individual unit of company ownership.",

        "ETF": "An investment fund traded on a stock exchange.",

        "Dividend": "A payment made by a company to shareholders.",

        "Bull Market": "A period of generally rising market prices.",

        "Bear Market": "A period of substantial market declines.",

        "Portfolio": "A collection of investments owned by an investor.",

        "Volatility": "The degree to which an investment's price fluctuates.",

        "Market Cap": "The total market value of a company's outstanding shares.",

        "P/E Ratio": "A company's share price divided by earnings per share.",

        "EPS": "Earnings per share.",

        "Volume": "The number of shares traded during a period.",

        "Ticker": "A symbol used to identify a publicly traded security.",

        "Diversification": "Spreading investments to reduce concentration risk.",

        "Capital Gain": "A profit made when selling an investment above its purchase price.",

        "Capital Loss": "A loss made when selling an investment below its purchase price.",

        "NASDAQ": "A stock exchange. The Nasdaq Composite is an index of Nasdaq-listed stocks.",

        "S&P 500": "An index tracking approximately 500 leading US companies.",

        "Dow Jones": "An index tracking 30 major US companies.",

        "Liquidity": "How easily an asset can be bought or sold without significantly affecting its price.",

        "Market Order": "An order to buy or sell at the available market price.",

        "Limit Order": "An order to trade at a specified price or better.",

        "ROI": "Return on investment, usually expressed as a percentage.",

        "Moving Average": "The average price of an asset over a selected period.",

        "IPO": "An initial public offering, when a company first offers shares to the public."
    }

    search = st.text_input(
        "Search financial terms",
        placeholder="Example: Dividend"
    )

    results = {
        term: definition
        for term, definition in glossary.items()
        if search.lower() in term.lower()
        or search.lower() in definition.lower()
    }

    st.caption(f"{len(results)} terms found")

    for term, definition in sorted(results.items()):

        with st.expander(term):
            st.write(definition)

    if not results:
        st.warning("No matching terms found.")
elif page == "Knowledge Quiz":

    st.title("Knowledge Quiz")
    st.caption("Test your investing knowledge and track your progress.")

    quizzes = {

        "Level 1 - Fundamentals": [

            (
                "What does owning a stock represent?",
                ["A bank loan", "Ownership in a company",
                 "A guaranteed profit", "A savings account"],
                1,
                "Stocks represent partial ownership in a company."
            ),

            (
                "What is a dividend?",
                ["A company payment to shareholders",
                 "A trading fee", "A stock market crash",
                 "A type of loan"],
                0,
                "Some companies distribute dividends to shareholders."
            ),

            (
                "What is a bull market?",
                ["A falling market", "A closed market",
                 "A generally rising market", "A stock exchange"],
                2,
                "A bull market describes a period of generally rising prices."
            ),

            (
                "What is a stock ticker?",
                ["A password", "A company identification symbol",
                 "A dividend payment", "A trading fee"],
                1,
                "Ticker symbols identify publicly traded securities."
            ),

            (
                "Are stock market profits guaranteed?",
                ["Yes", "Only on Mondays",
                 "Only for large companies", "No"],
                3,
                "All stock investments involve risk."
            )
        ],

        "Level 2 - Investing Concepts": [

            (
                "What is diversification?",
                ["Buying one stock", "Borrowing money",
                 "Spreading investments across assets",
                 "Selling every investment"],
                2,
                "Diversification helps reduce concentration risk."
            ),

            (
                "What does ETF stand for?",
                ["Exchange-Traded Fund", "Electronic Trading Fee",
                 "Estimated Total Finance", "Equity Transfer Formula"],
                0,
                "ETFs are investment funds traded on exchanges."
            ),

            (
                "What does high volatility mean?",
                ["Guaranteed returns", "No price movement",
                 "Low trading fees", "Large price fluctuations"],
                3,
                "Volatility measures the degree of price fluctuations."
            ),

            (
                "What is market capitalization?",
                ["Company debt", "Total market value of outstanding shares",
                 "Annual revenue", "Daily trading volume"],
                1,
                "Market cap equals share price times outstanding shares."
            ),

            (
                "What does the S&P 500 track?",
                ["Approximately 500 leading US companies",
                 "Every company worldwide", "Only Canadian banks",
                 "Cryptocurrencies"],
                0,
                "The S&P 500 is a major US stock market index."
            )
        ],

        "Level 3 - Applied Knowledge": [

            (
                "You buy a stock for $100 and sell it for $120. "
                "What is your return before fees?",
                ["10%", "120%", "20%", "5%"],
                2,
                "The return is (120 - 100) / 100 x 100 = 20%."
            ),

            (
                "A company has 1 million shares worth $10 each. "
                "What is its market cap?",
                ["$1 million", "$10 million",
                 "$100 million", "$100,000"],
                1,
                "Market cap = 1,000,000 x $10 = $10 million."
            ),

            (
                "A stock falls from $50 to $40. "
                "What is the percentage loss?",
                ["10%", "25%", "40%", "20%"],
                3,
                "The loss is (50 - 40) / 50 x 100 = 20%."
            ),

            (
                "Which order specifies a maximum buying price?",
                ["Limit order", "Market order",
                 "Dividend order", "Portfolio order"],
                0,
                "A buy limit order specifies the maximum purchase price."
            ),

            (
                "A stock costs $100 and has earnings per share "
                "of $5. What is its P/E ratio?",
                ["5", "50", "20", "100"],
                2,
                "P/E ratio = share price / earnings per share = 20."
            )
        ]
    }

    level = st.selectbox(
        "Select Difficulty",
        list(quizzes.keys())
    )

    questions = quizzes[level]

    if "quiz_best_scores" not in st.session_state:
        st.session_state.quiz_best_scores = {}

    best_score = st.session_state.quiz_best_scores.get(level, 0)

    st.metric(
        "Personal Best",
        f"{best_score}/{len(questions)}"
    )

    st.divider()

    answers = []

    with st.form(key=f"quiz_{level}"):

        for i, question in enumerate(questions):

            question_text, options, correct, explanation = question

            st.markdown(f"**Question {i + 1}**")
            st.write(question_text)

            answer = st.radio(
                "Choose your answer",
                options,
                index=None,
                key=f"{level}_{i}"
            )

            answers.append(answer)

            st.divider()

        submitted = st.form_submit_button("Submit Quiz")

    if submitted:

        if None in answers:
            st.warning("Please answer every question.")

        else:

            score = 0

            for i, question in enumerate(questions):

                question_text, options, correct, explanation = question

                if answers[i] == options[correct]:
                    score += 1

            percentage = score / len(questions) * 100

            st.subheader("Your Results")

            st.metric("Score", f"{score}/{len(questions)}")
            st.progress(percentage / 100)

            old_xp = progress["xp"]

            progress = lp.complete_quiz(
                supabase,
                progress,
                level,
                score
            )

            earned_xp = progress["xp"] - old_xp

            if earned_xp > 0:
                st.success(f"⭐ You earned {earned_xp} XP!")

            st.session_state.quiz_best_scores = progress["quiz_scores"]


            if earned_xp > 0:
                st.success(f"⭐ You earned {earned_xp} XP!")

            st.session_state.quiz_best_scores = progress["quiz_scores"]

            if percentage == 100:
                st.balloons()
                st.success("Perfect score! Excellent work.")

            elif percentage >= 60:
                st.success("Good work! Keep practising.")

            else:
                st.info("Review the learning lessons and try again.")

            st.subheader("Answer Review")

            for i, question in enumerate(questions):

                question_text, options, correct, explanation = question

                with st.container(border=True):

                    st.write(f"Question {i + 1}: {question_text}")

                    if answers[i] == options[correct]:
                        st.success("Correct!")

                    else:
                        st.error("Incorrect")
                        st.write(
                            f"Correct answer: {options[correct]}"
                        )

                    st.caption(explanation)


