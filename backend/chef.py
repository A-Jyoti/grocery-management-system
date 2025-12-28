import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load env variables directly
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel('gemini-2.0-flash')

def suggest_recipe(inventory_list: list) -> str:
    """
    Sends list to Gemini and returns recipe text with steps.
    """
    if not GEMINI_API_KEY:
        return "Please configure your Gemini API key to get real recipe suggestions. Here is a mock recipe: \n1. Boil water.\n2. Add items.\n3. Eat."

    try:
        inventory_text = ", ".join([f"{item.get('name')} ({item.get('quantity')})" for item in inventory_list])
        
        prompt = f"""
        I have the following ingredients in my grocery inventory:
        {inventory_text}
        
        Suggest some creative and delicious recipes I can make using SOME of these ingredients (you don't have to use all of them, just what fits best).
        You can assume I have basic pantry staples (oil, salt, pepper, spices and etc.).
        
        Keep the response BRIEF and CONCISE. 
        Format:
        - Recipe Name
        - Prep Time / Cook Time
        - Ingredients Used (from my list)
        - Brief Instructions (numbered list)
        """

        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error in suggest_recipe: {e}")
        return "Sorry, I couldn't generate a recipe at this time."

<<<<<<< HEAD
def ask_about_inventory(inventory_list: list, user_query: str) -> str:
    """
    Answers general questions about the inventory using Gemini.
    """
    if not GEMINI_API_KEY:
        return "Please configure your Gemini API key."

    try:
        # Create a concise summary of the inventory
        if not inventory_list:
            inventory_text = "The inventory is currently empty."
        else:
            inventory_text = "\n".join([f"- {item.get('name', 'Unknown')} ({item.get('quantity', '?')}), Brand: {item.get('brand', 'Unknown')}, Expiry: {item.get('expiry_date', 'Unknown')}" for item in inventory_list])
        
        prompt = f"""
        You are a Master Chef and Kitchen Assistant. 
        
        CONTEXT:
        The user has the following items in their inventory right now:
        {inventory_text}
        
        USER QUERY: "{user_query}"
        
        INSTRUCTIONS:
        1. Answer the user's query as a helpful, knowledgeable chef.
        2. You CAN discuss general cooking topics, recipes, and dietary advice even if items are not in the inventory.
        3. If the user asks for a recipe, prioritize using the inventory items, but if ingredients are missing, tell them what they need to buy.
        4. If the user asks general questions (e.g., "how to boil an egg"), just answer them directly.
        5. Be creative! If they ask for a snack and have only "Chanachur", suggest adding chopped onions/tomatoes (even if not strictly in inventory, just say "if you have onions...") to make it better.
        6. Keep the tone warm, encouraging, and concise.
        """

        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error in ask_about_inventory: {e}")
        return "Sorry, I had trouble checking your inventory."

if __name__ == "__main__":
    example_inventory = [
        {"name": "Pasta", "brand": "Barilla", "quantity": "500g", "expiry": "2025-12-01", "status": "In Stock"},
        {"name": "Tomato Sauce", "brand": "Heinz", "quantity": "1 jar", "expiry": "2024-08-15", "status": "In Stock"},
        {"name": "Mozzarella Cheese", "brand": "Galbani", "quantity": "200g", "expiry": "2024-02-20", "status": "In Stock"},
        {"name": "Basil", "brand": "Fresh", "quantity": "1 bunch", "expiry": "2024-02-10", "status": "In Stock"},
        {"name": "Olive Oil", "brand": "Bertolli", "quantity": "500ml", "expiry": "2025-06-15", "status": "In Stock"},
        {"name": "Garlic", "brand": "Fresh", "quantity": "3 bulbs", "expiry": "2024-03-01", "status": "In Stock"},
        {"name": "Chicken Breast", "brand": "Tyson", "quantity": "1kg", "expiry": "2024-02-05", "status": "In Stock"},
        {"name": "Rice", "brand": "Tilda", "quantity": "1kg", "expiry": "2025-11-20", "status": "In Stock"},
        {"name": "Black Beans", "brand": "Goya", "quantity": "2 cans", "expiry": "2026-01-10", "status": "In Stock"},
        {"name": "Eggs", "brand": "Happy Egg", "quantity": "12 pack", "expiry": "2024-02-15", "status": "In Stock"},
        {"name": "Milk", "brand": "Dairy Pure", "quantity": "1 gallon", "expiry": "2024-02-08", "status": "In Stock"},
        {"name": "Onions", "brand": "Fresh", "quantity": "1 bag", "expiry": "2024-02-25", "status": "In Stock"},
        {"name": "Bell Peppers", "brand": "Fresh", "quantity": "3 units", "expiry": "2024-02-12", "status": "In Stock"},
        {"name": "Ground Beef", "brand": "Lean", "quantity": "500g", "expiry": "2024-02-06", "status": "In Stock"}
    ]
    # Uncomment to test
    print(suggest_recipe(example_inventory))
=======
# if __name__ == "__main__":
#     example_inventory = [
#         {"name": "Pasta", "brand": "Barilla", "quantity": "500g", "expiry": "2025-12-01", "status": "In Stock"},
#         {"name": "Tomato Sauce", "brand": "Heinz", "quantity": "1 jar", "expiry": "2024-08-15", "status": "In Stock"},
#         {"name": "Mozzarella Cheese", "brand": "Galbani", "quantity": "200g", "expiry": "2024-02-20", "status": "In Stock"},
#         {"name": "Basil", "brand": "Fresh", "quantity": "1 bunch", "expiry": "2024-02-10", "status": "In Stock"},
#         {"name": "Olive Oil", "brand": "Bertolli", "quantity": "500ml", "expiry": "2025-06-15", "status": "In Stock"},
#         {"name": "Garlic", "brand": "Fresh", "quantity": "3 bulbs", "expiry": "2024-03-01", "status": "In Stock"},
#         {"name": "Chicken Breast", "brand": "Tyson", "quantity": "1kg", "expiry": "2024-02-05", "status": "In Stock"},
#         {"name": "Rice", "brand": "Tilda", "quantity": "1kg", "expiry": "2025-11-20", "status": "In Stock"},
#         {"name": "Black Beans", "brand": "Goya", "quantity": "2 cans", "expiry": "2026-01-10", "status": "In Stock"},
#         {"name": "Eggs", "brand": "Happy Egg", "quantity": "12 pack", "expiry": "2024-02-15", "status": "In Stock"},
#         {"name": "Milk", "brand": "Dairy Pure", "quantity": "1 gallon", "expiry": "2024-02-08", "status": "In Stock"},
#         {"name": "Onions", "brand": "Fresh", "quantity": "1 bag", "expiry": "2024-02-25", "status": "In Stock"},
#         {"name": "Bell Peppers", "brand": "Fresh", "quantity": "3 units", "expiry": "2024-02-12", "status": "In Stock"},
#         {"name": "Ground Beef", "brand": "Lean", "quantity": "500g", "expiry": "2024-02-06", "status": "In Stock"}
#     ]
#     # Uncomment to test
#     print(suggest_recipe(example_inventory))
>>>>>>> 75355a438f55d071d89004e89d6ae6a7afe9af54
