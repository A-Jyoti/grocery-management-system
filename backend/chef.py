import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load env variables directly
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

model = genai.GenerativeModel('gemini-1.5-flash')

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
        
        Suggest a creative and delicious recipe I can make using these ingredients. 
        You can assume I have basic pantry staples (oil, salt, pepper, spices).
        Provide the output in a clear step-by-step format.
        """

        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        print(f"Error in suggest_recipe: {e}")
        return "Sorry, I couldn't generate a recipe at this time."
