from database import db

def get_inventory(user_id: str):
    """Returns all items from the database for a specific user."""
    return db.get_all_items(user_id)

def check_stock(item_name: str, user_id: str):
    """Returns the quantity of a specific item if found."""
    items = db.search_items(item_name, user_id)
    if items:
        # Return the first match's quantity/details
        return f"{items[0]['name']}: {items[0]['quantity']} ({items[0]['status']})"
    return f"Item '{item_name}' not found in inventory."

def add_item(item_data: dict, user_id: str):
    """Adds a new item to the database."""
    return db.add_item(item_data, user_id)
