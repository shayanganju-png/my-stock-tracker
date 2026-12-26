
import streamlit as st
import requests

# Base URL for the Finnhub financial data API
BASE_URL = "https://finnhub.io/api/v1"


# Send a request to the Finnhub API
def make_request(endpoint, symbol):

    try:
        response = requests.get(
            f"{BASE_URL}/{endpoint}",
            params={"symbol": symbol},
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
