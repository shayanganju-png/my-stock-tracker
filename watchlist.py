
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
