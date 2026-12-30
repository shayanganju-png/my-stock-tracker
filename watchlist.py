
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
