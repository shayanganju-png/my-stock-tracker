
import streamlit as st
import learning_progress as lp
import learning_academy as la
import yfinance as yf
import plotly.express as px
import academy_ui as au
import onboarding as ob
import styles as ui
import ai_agent as ai
import auth_ui as auth
import plotly.graph_objects as go
import numpy as np
import company_data as cd
import watchlist as wl
import user_profiles as profiles
import username_ui as username_ui
from supabase import create_client
from streamlit_searchbox import st_searchbox
from supabase.lib.client_options import ClientOptions
from virtual_trading import (
    show_virtual_trading,
    load_portfolio,
    calculate_portfolio
)

# Creates a visual sidebar to organize information within the app
st.set_page_config(
    page_title="QuanTora",
    page_icon="📈",
    layout="wide"
)
ui.apply_styles()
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

# Automatic email verification and sign-in
token_hash = st.query_params.get("token_hash")
verification_type = st.query_params.get("type")

if token_hash and verification_type == "email":

    st.query_params.clear()

    if st.session_state.user is None:

        try:

            response = supabase.auth.verify_otp({
                "token_hash": token_hash,
                "type": "email"
            })

            if response.user and response.session:

                st.session_state.user = response.user

                st.rerun()

            else:

                st.error("Unable to establish a login session.")

        except Exception:

            st.error(
                "This verification link is invalid "
                "or has expired."
            )

# Registration and login page
if st.session_state.user is None:
    auth.show_auth(supabase)
    st.stop()
# Load the current user's permanent profile
try:
    profile = profiles.load_profile()

except Exception:
    st.error(
        "Unable to load your profile. "
        "Please refresh and try again."
    )
    st.stop()


# Require a username before continuing
if profile is None:

    username_ui.show_username_selection()

    st.stop()
   

# QuanTora sidebar branding
st.sidebar.markdown(
    """
    <h1 style="
        text-align: center;
        color: white;
        font-size: 32px;
        font-weight: 800;
    ">
        Quan<span style="color: #36f5a0;">Tora</span>
    </h1>
    """,
    unsafe_allow_html=True
)

st.sidebar.divider()

# Retrieve the user's username
username = profile["username"]

# Retrieve the user's official role
try:
    user_role = profiles.get_user_role()

except Exception:
    user_role = None

# Display the user's profile
st.sidebar.markdown(
    f"""
    <div style="
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 10px 0;
    ">
        <div style="
            background: #203e35;
            color: #36f5a0;
            width: 45px;
            height: 45px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            font-weight: bold;
        ">
            {username[0].upper()}
        </div>
        <div style="
            font-size: 19px;
            font-weight: 600;
            color: white;
        ">
            {username}
        </div>
    </div>
    """,
    unsafe_allow_html=True
)

# Display official team badges
if user_role == "founder":

    st.sidebar.markdown(
        """
        <span style="
            background: #493919;
            color: #FACC15;
            padding: 5px 12px;
            border-radius: 8px;
            font-size: 13px;
            font-weight: 600;
        ">
            👑 Founder
        </span>
        """,
        unsafe_allow_html=True
    )

elif user_role == "developer":
    st.sidebar.markdown("💻 :blue[Developer]")

elif user_role == "moderator":
    st.sidebar.markdown("🛡️ :green[Moderator]")

st.sidebar.divider()
# Initialize the user's experience level

# Initialize the user's experience level
if "experience_level" not in st.session_state:
    st.session_state.experience_level = None

# Display the onboarding page
if st.session_state.experience_level is None:

    profile = ob.show_onboarding()

    if profile is not None:
        st.session_state.experience_level = profile["mode"]
        st.session_state.onboarding_profile = profile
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
    
# Add Qora AI to navigation for all users
pages.append("Qora AI")
page = st.sidebar.radio(
    "Navigation",
    pages,
    key="navigation_page"
)
st.sidebar.divider()
st.sidebar.caption("Quantora | Version 1.0")
# Allow the user to securely log out
if st.sidebar.button("Log Out", use_container_width=True):

    try:
        # End the Supabase authentication session
        supabase.auth.sign_out()

    except Exception:
        st.sidebar.error("Unable to log out. Please try again.")
        st.stop()

    # Clear all session data to protect user privacy
    st.session_state.clear()

    # Restart the application
    st.rerun()
user_id = str(st.session_state.user.id)

progress = lp.load_progress(supabase, user_id)

# WATCHLIST PAGE
if page == "My Watchlist":
    st.title("📈 My Personal Stock Watchlist")
    
    user_id = str(st.session_state.user.id)

    try:
        saved_stocks = wl.load_watchlist(supabase, user_id)

    except Exception as error:
        print(f"Watchlist loading error: {error}", flush=True)
        st.error("Unable to load your watchlist. Please try again.")
        st.stop()

    # Inputs to add a stock to your watchlist

    ticker = st_searchbox(
        cd.search_stocks,
        placeholder="Search company name or ticker...",
        label="Search stocks",
        key="watchlist_search"
    )

    selected_quote = (
        wl.get_watchlist_quote(ticker)
        if ticker else None
    )

    selected_currency = (
        selected_quote["currency"]
        if selected_quote else "Unknown"
    )

    currency_verified = (
        selected_currency != "Unknown"
    )

    target_price = st.number_input(
        f"Enter your target buy price ({selected_currency}):",
        min_value=0.01,
        value=100.0,
        key=f"watchlist_target_{ticker}",
        disabled=not currency_verified
    )

    if ticker and not currency_verified:
        st.warning(
            "Unable to verify trading currency. "
            "Please try again later."
        )

    notes = st.text_area("Why are you watching this stock?")

  
    # Permanently save the selected stock
    if st.button(
        "Add to Watchlist",
        disabled=not currency_verified
    ):
        if ticker and currency_verified:

            try:
                wl.add_stock(
                    supabase,
                    user_id,
                    ticker,
                    target_price,
                    notes
                )

                st.success(f"Added {ticker} to your watchlist!")

                saved_stocks = wl.load_watchlist(
                    supabase,
                    user_id
                )

            except Exception as error:
                print(f"Watchlist saving error: {error}", flush=True)

                if getattr(error, "code", None) == "23505":
                    st.warning(f"{ticker} is already in your watchlist.")
                else:
                    st.error("Unable to save stock. Please try again.")

        else:
            st.error("Please select a stock with a verified currency.")

    st.write("---")

    st.subheader("📋 Watchlist Summary")

    if st.button("🔄 Refresh Market Prices"):
        wl.get_watchlist_quote.clear()
        st.rerun()

    st.caption(
        "Prices may be delayed. Market data refreshes "
        "on app interactions after the 60-second cache expires."
    )


    # Display all permanently saved stocks
    if not saved_stocks:
        st.info("Your watchlist is empty. Add a stock to get started.")

    for item in saved_stocks:

        symbol = item["symbol"]
        target = float(item["target_price"])
        quote = wl.get_watchlist_quote(symbol)
        
        with st.container(border=True):

            st.subheader(symbol)

            if quote is not None:

                price = quote["price"]
                currency = quote["currency"]

                col_price, col_target = st.columns(2)

                with col_price:
                    st.metric(
                        "Latest Available Price",
                        f"{price:,.2f} {currency}"
                    )

                with col_target:
                    st.metric(
                        "Target Buy Price",
                        f"{target:,.2f} {currency}"
                    )

               
                st.caption(f"Price date: {quote['date']}")

                if quote["is_stale"]:
                    st.warning(
                        "Market data may be outdated. "
                        "Target comparisons are unavailable."
                    )
                else:
                    st.write(quote["signal"])

                if currency != "Unknown" and not quote["is_stale"]:


                    pct_difference = (
                        (price - target) / target
                    ) * 100

                    if price > target:
                        st.warning(
                            f"{pct_difference:.2f}% above target"
                        )

                    else:
                        st.success(
                            "Target price reached or below"
                        )

                elif currency == "Unknown":
                    st.warning("Trading currency could not be verified.")

            else:
                st.write(f"Target Buy Price: {target:,.2f}")
                st.warning("Market data temporarily unavailable.")


            if item.get("notes"):
                st.caption(f"Notes: {item['notes']}")
            
            with st.expander("Edit or remove stock"):

                new_target = st.number_input(
                    f"Update target price ({quote['currency'] if quote else 'Unknown'})",                    min_value=0.01,
                    value=target,
                    key=f"target_{item['id']}"
                )

                new_notes = st.text_area(
                    "Update notes",
                    value=item.get("notes") or "",
                    key=f"notes_{item['id']}"
                )

                col1, col2 = st.columns(2)

                with col1:
                    if st.button(
                        "Save Changes",
                        key=f"save_{item['id']}"
                    ):
                        try:
                            updated = wl.update_stock(
                                supabase,
                                user_id,
                                item["id"],
                                new_target,
                                new_notes
                            )

                            if updated:
                                st.rerun()
                            else:
                                st.error("Stock could not be updated.")

                        except Exception as error:
                            print(f"Update error: {error}", flush=True)
                            st.error("Unable to update stock.")

                with col2:
                    confirm_delete = st.checkbox(
                        "Confirm removal",
                        key=f"confirm_{item['id']}"
                    )

                    if st.button(
                        "Remove Stock",
                        key=f"delete_{item['id']}",
                        disabled=not confirm_delete
                    ):
                        try:
                            deleted = wl.delete_stock(
                                supabase,
                                user_id,
                                item["id"]
                            )

                            if deleted:
                                st.rerun()
                            else:
                                st.error("Stock could not be removed.")

                        except Exception as error:
                            print(f"Delete error: {error}", flush=True)
                            st.error("Unable to remove stock.")

    # Display the interactive stock chart
    if saved_stocks:
        st.write("---")

        with st.container(border=True):
            st.subheader("📈 Stock Trend Analytics")
            
            last_stock = st.selectbox(
                "Select a stock to analyze:",
                options=[item["symbol"] for item in saved_stocks],
                key="watchlist_chart_stock"
            )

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

            chart_stock = yf.Ticker(last_stock)

            try:
                chart_data = chart_stock.history(
                    period=period,
                    interval=interval,
                    auto_adjust=False
                )

                chart_currency = (
                    chart_stock.history_metadata.get("currency")
                    or "Unknown"
                )

                if not chart_data.empty and "Close" in chart_data.columns:

                    chart_data = chart_data.dropna(subset=["Close"])

                    chart_data = chart_data[
                        (chart_data["Close"] > 0) &
                        (chart_data["Close"] < float("inf"))
                    ]

                else:
                    chart_data = chart_data.iloc[0:0]

            except Exception as error:
                print(f"Chart data error: {error}", flush=True)
                chart_data = None
                chart_currency = "Unknown"

            if chart_data is None or chart_data.empty:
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
                    f"{latest_price:,.2f} {chart_currency}",
                    f"{price_change:+.2f} ({percent_change:+.2f}%)"
                )

                st.caption(
                    f"Latest chart observation: {chart_data.index[-1]}"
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

                    hovertemplate=(
                        "%{x}<br>Price: %{y:.2f} "
                        + chart_currency
                        + "<extra></extra>"
                    )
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

    portfolio = load_portfolio(supabase, user_id)

    stats = calculate_portfolio(portfolio)

    try:
        watchlist_count = len(
            wl.load_watchlist(supabase, user_id)
        )

    except Exception as error:
        print(f"Watchlist count error: {error}", flush=True)
        watchlist_count = "N/A"


    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Available Cash",
        f"${stats['cash']:,.2f}"
    )

    col2.metric(
        "Portfolio Value",
        f"${stats['portfolio_value']:,.2f}"
    )

    col3.metric(
        "Total Return",
        f"{stats['total_return']:+.2f}%"
    )

    col4.metric(
        "Watched Stocks",
        watchlist_count
    )

    if stats["unavailable_prices"]:
        st.warning(
            "Some stock prices are unavailable. "
            "Portfolio value is estimated."
        )
    st.divider()
    
    # WATCHLIST OVERVIEW
    st.subheader("Your Watchlist")

    try:
        watchlist = wl.load_watchlist(
            supabase,
            str(st.session_state.user.id)
        )

    except Exception as error:
        print(f"Dashboard watchlist error: {error}", flush=True)
        st.error("Unable to load your watchlist.")
        watchlist = None

    if watchlist:

        watchlist_data = []

        for item in watchlist:

            symbol = item["symbol"]
            target = float(item["target_price"])

            quote = wl.get_watchlist_quote(symbol)

            if quote is not None:

                price = quote["price"]
                currency = quote["currency"]

                if quote["is_stale"]:
                    status = "Outdated Data"

                elif currency == "Unknown":
                    status = "Unknown Currency"

                elif price <= target:
                    status = "Target Reached"

                else:
                    status = "Above Target"

                watchlist_data.append({
                    "Stock": symbol,
                    "Latest Price": f"{price:,.2f} {currency}",
                    "Target Price": f"{target:,.2f} {currency}",
                    "Status": status,
                    "Price Date": quote["date"]
                })

            else:
                watchlist_data.append({
                    "Stock": symbol,
                    "Latest Price": "Unavailable",
                    "Target Price": f"{target:,.2f}",
                    "Status": "Data Unavailable",
                    "Price Date": "N/A"
                })

        st.dataframe(
            watchlist_data,
            width="stretch",
            hide_index=True
        )

    elif watchlist == []:
        st.info(
            "Add stocks to My Watchlist to see them here."
        )

    st.caption(
        "QuanTora | Market data provided by Yahoo Finance. "
        "Prices may be delayed."
    )

# STOCK ANALYSIS PAGE

elif page == "Stock Analysis":
    
    st.markdown("""
        <style>
        [data-testid="stMetricValue"] {
            font-size: clamp(16px, 2vw, 26px);
        }

        [data-testid="stMetricValue"] > div {
            white-space: normal !important;
            overflow: visible !important;
            text-overflow: unset !important;
            overflow-wrap: anywhere;
        }
        </style>
    """, unsafe_allow_html=True)

    st.title("📊 Stock Analysis")
    st.write("Research and analyze individual companies.")

    # Intelligent company autocomplete search
    symbol = st_searchbox(
        cd.search_stocks,
        placeholder="Search company name or ticker...",
        label="Search stocks",
        key="stock_analysis_search"
    )

    if symbol:
        stock = yf.Ticker(symbol)

        # Retrieve one year of historical stock prices
        data = stock.history(
            period="1y",
            auto_adjust=False
        )

        # Remove rows containing invalid closing prices
        if not data.empty and "Close" in data.columns:

            data = data.dropna(subset=["Close"])

            data = data[
                (data["Close"] > 0) &
                (data["Close"] < float("inf"))
            ]
        else:
            data = data.iloc[0:0]

        if data.empty:
            st.error("No valid stock data found.")

        else:
            # Retrieve company information safely
            print(f"YFinance version: {yf.__version__}", flush=True)

            try:
                info = stock.info or {}

                # Check which company information is available
                print(
                    f"Company information fields for {symbol}: {len(info)}",
                    flush=True
                )

                for key in [
                    "longName",
                    "marketCap",
                    "trailingPE",
                    "sector",
                    "longBusinessSummary"
                ]:
                    print(
                        f"{key}: {'Available' if info.get(key) is not None else 'Missing'}",
                        flush=True
                    )

            except Exception as error:
                print(
                    f"Company information error for {symbol}: "
                    f"{type(error).__name__}: {error}",
                    flush=True
                )
                info = {}
            
            # Try an alternative method for market capitalization
            if not info.get("marketCap"):
                try:
                    market_cap = stock.fast_info["market_cap"]

                    if market_cap and 0 < market_cap < float("inf"):
                        info["marketCap"] = market_cap

                    print(
                        f"Fallback market cap: {market_cap}",
                        flush=True
                    )

                except Exception as error:
                    print(
                        f"Market cap fallback failed: {error}",
                        flush=True
                    )
            
            # Retrieve missing company information from Finnhub
            if not info.get("longName") or not info.get("sector"):

                profile = cd.get_company_profile(symbol)

                if not info.get("longName"):
                    info["longName"] = profile.get("name")

                if not info.get("sector"):
                    info["finnhubIndustry"] = profile.get("industry")

            # Retrieve missing P/E ratio from Finnhub
            if info.get("trailingPE") is None:

                metrics = cd.get_company_metrics(symbol)

                info["trailingPE"] = metrics.get("pe_ratio")



            st.header(info.get("longName") or symbol)

            # Retrieve the latest valid historical price
            latest_price = float(data["Close"].iloc[-1])

            # Retrieve the date of the price
            price_date = data.index[-1].date()

            # Retrieve the stock's trading currency
            currency = stock.history_metadata.get(
                "currency", "Unknown"
            )

            st.metric(
                "Latest Available Price",
                f"{latest_price:,.2f} {currency}"
            )

            st.caption(f"Price date: {price_date}")

            # Display company financial statistics
            col1, col2, col3 = st.columns(3)

            
            # Format market capitalization into readable units
            market_cap = info.get("marketCap")

            if not market_cap:
                market_cap_display = "N/A"

            elif market_cap >= 1_000_000_000_000:
                market_cap_display = f"{market_cap / 1_000_000_000_000:.2f}T {currency}"

            elif market_cap >= 1_000_000_000:
                market_cap_display = f"{market_cap / 1_000_000_000:.2f}B {currency}"

            elif market_cap >= 1_000_000:
                market_cap_display = f"{market_cap / 1_000_000:.2f}M {currency}"

            else:
                market_cap_display = f"{market_cap:,.2f} {currency}"

            col1.metric("Market Cap", market_cap_display)

            # Format the P/E ratio
            pe_ratio = info.get("trailingPE")

            col2.metric(
                "P/E Ratio (TTM)",
                f"{pe_ratio:.2f}"
                if isinstance(pe_ratio, (int, float))
                and 0 < pe_ratio < float("inf")
                else "N/A"
            )


            col3.metric(
                "Trading Volume",
                f"{data['Volume'].iloc[-1]:,}"
            )

            col4, col5, col6 = st.columns(3)

            # Calculate the highest and lowest valid prices
            # from one year of historical trading data
            high_prices = data["High"].dropna()
            low_prices = data["Low"].dropna()

            high_prices = high_prices[
                (high_prices > 0) &
                (high_prices < float("inf"))
            ]

            low_prices = low_prices[
                (low_prices > 0) &
                (low_prices < float("inf"))
            ]

            high_52 = high_prices.max()
            low_52 = low_prices.min()

            col4.metric(
                "52-Week High",
                f"{high_52:,.2f} {currency}"
                if not high_prices.empty else "N/A"
            )

            col5.metric(
                "52-Week Low",
                f"{low_52:,.2f} {currency}"
                if not low_prices.empty else "N/A"
            )
          
            col6.metric(
                "Sector" if info.get("sector") else "Industry",
                info.get("sector")
                or info.get("finnhubIndustry")
                or "N/A"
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
    show_virtual_trading(
        st.session_state.supabase,
        st.session_state.user.id
    )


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
    au.show_academy(supabase, progress)
   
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
    au.show_academy(supabase, progress, quiz_only=True)

# QORA AI ASSISTANT PAGE
elif page == "Qora AI":
    ai.show_ai_chat()

lp.show_progress_sidebar(progress)

