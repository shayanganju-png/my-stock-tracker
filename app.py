
import streamlit as st
import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go

# Creates a visual sidebar to organize information within the app
st.set_page_config(
    page_title="StockPulse",
    page_icon="📈",
    layout="wide"
)

st.sidebar.title("📈 StockPulse")
st.sidebar.caption("Your Financial Analytics Platform")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "My Watchlist",
        "Stock Analysis",
        "Virtual Trading",
        "Predictions",
        "Market News"
    ]
)

st.sidebar.divider()
st.sidebar.caption("StockPulse | Version 1.0")

# Initialize the portfolio list
if "portfolio_list" not in st.session_state:
    st.session_state.portfolio_list = []

# WATCHLIST PAGE
if page == "My Watchlist":
    st.title("📈 My Personal Stock Watchlist")

    # Inputs to add a stock to your watchlist
    ticker = st.text_input("Enter Stock Ticker (e.g., AAPL, NVDA):").upper()
    target_price = st.number_input("Enter your target 'BUY' price ($):", min_value=0.01, value=100.0)
    notes = st.text_area("Why are you watching this stock?")

    # Save and display the target alert
    if st.button("Add to Watchlist"):
        if ticker != "":

            # Download recent market data
            stock_data_fetch = yf.download(ticker, period="5d", multi_level_index=False)

            if not stock_data_fetch.empty:
                live_market_price = float(stock_data_fetch["Close"].iloc[-1])

                # Download historical data to check market trends
                history_data = yf.download(ticker, period="3mo", multi_level_index=False)

                # Calculate short-term and long-term trends
                short_trend = float(history_data["Close"].rolling(window=10).mean().iloc[-1])
                long_trend = float(history_data["Close"].rolling(window=30).mean().iloc[-1])

                # Compare the moving averages
                if len(history_data) < 30:
                    signal = "⚪ INSUFFICIENT DATA"
                elif short_trend > long_trend:
                    signal = "🟢 BULLISH TREND"
                else:
                    signal = "🔴 BEARISH TREND"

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

    # Display the candlestick chart
    if st.session_state.portfolio_list:
        st.write("---")

        with st.container(border=True):
            st.subheader("📈 Live Trend Analytics")

            last_stock = st.session_state.portfolio_list[-1]["symbol"]
            time_range = st.radio(
    "Time Range",
    ["1D", "1W", "1M", "1Y", "5Y", "Max"],
    index=2,
    horizontal=True
)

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

chart_data = yf.download(
    last_stock,
    period=period,
    interval=interval,
    multi_level_index=False
)

         fig = go.Figure()

fig.add_trace(go.Scatter(
    x=chart_data.index,
    y=chart_data["Close"],
    mode="lines",
    line=dict(
        color="#4ADE80",
        width=2
    ),
    fill="tozeroy",
    fillcolor="rgba(74, 222, 128, 0.08)",
    hovertemplate="%{x}<br>Price: $%{y:.2f}<extra></extra>"
))

          fig.update_layout(
    template="plotly_dark",
    height=380,
    paper_bgcolor="#101720",
    plot_bgcolor="#101720",
    showlegend=False,
    hovermode="x unified",
    margin=dict(l=15, r=15, t=15, b=15),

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
    st.title("📈 StockPulse Dashboard")
    st.write("Welcome to your financial analytics platform!")
    st.divider()
    st.subheader("🌎 Market Overview")

    col1, col2, col3 = st.columns(3)

      # Download recent market index data
    sp500 = yf.download("^GSPC", period="5d", multi_level_index=False)
    nasdaq = yf.download("^IXIC", period="5d", multi_level_index=False)
    dow = yf.download("^DJI", period="5d", multi_level_index=False)

    # Display the latest closing values
    col1.metric("S&P 500", f"{sp500['Close'].iloc[-1]:,.2f}")
    col2.metric("NASDAQ", f"{nasdaq['Close'].iloc[-1]:,.2f}")
    col3.metric("Dow Jones", f"{dow['Close'].iloc[-1]:,.2f}")
    
# STOCK ANALYSIS PAGE
elif page == "Stock Analysis":
    st.title("📊 Stock Analysis")
    st.write("Explore and analyze individual stocks.")

# VIRTUAL TRADING PAGE
elif page == "Virtual Trading":
    st.title("💰 Virtual Trading")
    st.write("Practice investing with virtual money.")

# PREDICTIONS PAGE
elif page == "Predictions":
    st.title("🔮 Stock Predictions")
    st.write("Explore mathematical stock prediction models.")

# MARKET NEWS PAGE
elif page == "Market News":
    st.title("📰 Market News")
    st.write("Stay updated with financial market news.")

