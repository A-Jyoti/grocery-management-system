

from database import db
from datetime import datetime, timedelta
import sys

def populate_inventory(user_id: str):
    if not user_id:
        print("Error: user_id is required.")
        return

    print(f"--- Populating Inventory for User: {user_id} ---")
    
    # Mock Data
    # Current Date Assumption: Dec 27, 2025
    
    items = [
        # Dairy & Fridge
        {"name": "Whole Milk", "type": "Dairy", "brand": "Amul", "quantity": "1L", "expiry_date": "2025-12-30", "status": "In Stock"}, # Expiring soon
        {"name": "Greek Yogurt", "type": "Dairy", "brand": "Epigamia", "quantity": "2 cups", "expiry_date": "2025-11-20", "status": "In Stock"}, # EXPIRED
        {"name": "Butter", "type": "Dairy", "brand": "Amul", "quantity": "500g", "expiry_date": "2026-03-15", "status": "In Stock"},
        {"name": "Cheddar Cheese", "type": "Dairy", "brand": "Britannia", "quantity": "200g", "expiry_date": "2026-02-10", "status": "In Stock"},
        
        # Pantry Staples
        {"name": "Basmati Rice", "type": "Grains", "brand": "India Gate", "quantity": "5kg", "expiry_date": "2027-01-01", "status": "In Stock"},
        {"name": "Pasta (Penne)", "type": "Grains", "brand": "Barilla", "quantity": "500g", "expiry_date": "2026-12-01", "status": "In Stock"},
        {"name": "Tomato Ketchup", "type": "Sauce", "brand": "Heinz", "quantity": "0", "expiry_date": "2026-05-20", "status": "Out of Stock"}, # EMPTY
        {"name": "Olive Oil", "type": "Oil", "brand": "Figaro", "quantity": "1L", "expiry_date": "2026-11-15", "status": "In Stock"},
        {"name": "Red Lentils (Masoor Dal)", "type": "Grains", "brand": "Tata Sampann", "quantity": "1kg", "expiry_date": "2026-08-01", "status": "In Stock"},
        {"name": "Coffee Powder", "type": "Beverage", "brand": "Nescafe", "quantity": "0", "expiry_date": "2027-01-01", "status": "Out of Stock"}, # EMPTY
        
        # Produce (Veg/Fruit)
        {"name": "Red Onions", "type": "Vegetable", "brand": "Fresh", "quantity": "2kg", "expiry_date": "2026-01-10", "status": "In Stock"},
        {"name": "Potatoes", "type": "Vegetable", "brand": "Fresh", "quantity": "3kg", "expiry_date": "2026-01-20", "status": "In Stock"},
        {"name": "Tomatoes", "type": "Vegetable", "brand": "Fresh", "quantity": "500g", "expiry_date": "2025-12-29", "status": "In Stock"}, # Expiring soon
        {"name": "Spinach", "type": "Vegetable", "brand": "Fresh", "quantity": "1 bunch", "expiry_date": "2025-12-25", "status": "In Stock"}, # EXPIRED slightly
        {"name": "Garlic", "type": "Vegetable", "brand": "Fresh", "quantity": "250g", "expiry_date": "2026-02-01", "status": "In Stock"},
        
        # Snacks
        {"name": "Dark Chocolate", "type": "Snack", "brand": "Amul", "quantity": "1 bar", "expiry_date": "2026-05-01", "status": "In Stock"},
        {"name": "Potato Chips", "type": "Snack", "brand": "Lays", "quantity": "2 packs", "expiry_date": "2026-03-01", "status": "In Stock"},
        {"name": "Almonds", "type": "Nut", "brand": "Happilo", "quantity": "500g", "expiry_date": "2026-09-01", "status": "In Stock"},
        
        # Spices
        {"name": "Turmeric Powder", "type": "Spice", "brand": "Everest", "quantity": "100g", "expiry_date": "2026-12-01", "status": "In Stock"},
        {"name": "Cumin Seeds", "type": "Spice", "brand": "Everest", "quantity": "100g", "expiry_date": "2026-12-01", "status": "In Stock"},
    ]
    
    count = 0
    for item in items:
        try:
            # We use db.add_item which adds timestamp
            db.add_item(item, user_id)
            print(f"Added: {item['name']}")
            count += 1
        except Exception as e:
            print(f"Failed to add {item['name']}: {e}")
            
    print(f"\nSuccessfully added {count} items to the database.")

if __name__ == "__main__":
    if len(sys.argv) > 1:
        uid = sys.argv[1]
        populate_inventory(uid)
    else:
        print("Usage: python populate_db.py <user_id>")
        print("Please provide the User ID (UID) from Firebase Console or /auth/me")
