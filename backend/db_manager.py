from database import db

def get_inventory():
    """Returns all items from the database."""
    return db.get_all_items()

def check_stock(item_name: str):
    """Returns the quantity of a specific item if found."""
    # We can reuse the search functionality or filter manually
    items = db.search_items(item_name)
    if items:
        # Return the first match's quantity/details
        return f"{items[0]['name']}: {items[0]['quantity']} ({items[0]['status']})"
    return f"Item '{item_name}' not found in inventory."

def add_item(item_data: dict):
    """Adds a new item to the database."""
    return db.add_item(item_data)
