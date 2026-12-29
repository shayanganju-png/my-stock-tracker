
import streamlit as st
import requests
import yfinance as yf
# Base URL for the Finnhub financial data API
BASE_URL = "https://finnhub.io/api/v1"


# Send a request to the Finnhub API
def make_request(endpoint, symbol):

    try:
        if endpoint == "search":
            params = {"q": symbol}
        else:
            params = {"symbol": symbol}
        
        # Request all basic financial metrics
        if endpoint == "stock/metric":
            params["metric"] = "all"

        response = requests.get(
            f"{BASE_URL}/{endpoint}",
            params=params,

            headers={
                "X-Finnhub-Token": st.secrets["FINNHUB_API_KEY"]
            },
            timeout=10
        )

        # Check whether the request was successful
        response.raise_for_status()

        # Convert the JSON response into Python data
        return response.json()

    except requests.exceptions.HTTPError as error:
        print(
            f"Finnhub HTTP error: {error.response.status_code}",
            flush=True
        )
        return {}

    except Exception as error:
        print(
            f"Finnhub request failed: {type(error).__name__}",
            flush=True
        )
        return {}

# Retrieve and cache company profile information
@st.cache_data(ttl=86400)
def get_company_profile(symbol):

    symbol = symbol.strip().upper()

    profile = make_request("stock/profile2", symbol)

    if not isinstance(profile, dict) or not profile.get("name"):
        return {}

    return {
        "name": profile.get("name"),
        "industry": profile.get("finnhubIndustry"),
        "country": profile.get("country"),
        "exchange": profile.get("exchange"),
        "website": profile.get("weburl"),
        "currency": profile.get("currency")
    }

# Retrieve and cache company financial metrics
@st.cache_data(ttl=3600)
def get_company_metrics(symbol):

    symbol = symbol.strip().upper()

    financials = make_request("stock/metric", symbol)

    if not isinstance(financials, dict):
        return {}

    metrics = financials.get("metric") or {}

    return {
        "pe_ratio": metrics.get("peTTM")
    }


# Search companies by partial name or ticker
@st.cache_data(ttl=3600)
def search_stocks(query):

    query = query.strip()

    if len(query) < 2:
        return []

    try:
        search = yf.Search(query, max_results=10)

        results = []

        for stock in search.quotes:

            symbol = stock.get("symbol")

            name = (
                stock.get("longname")
                or stock.get("shortname")
                or symbol
            )

            exchange = stock.get("exchDisp") or "Unknown"

            if symbol and stock.get("quoteType") == "EQUITY":
                label = f"{name} ({symbol}) — {exchange}"

                results.append((label, symbol))

        return results

    except Exception as error:
        print(f"Stock search error: {error}", flush=True)
        return []

