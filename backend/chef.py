import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load env variables directly
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

<<<<<<< HEAD
model = genai.GenerativeModel('gemini-2.5-flash')
from ddtrace import tracer
=======
from llm_config import GEMINI_MODEL_NAME

model = genai.GenerativeModel(GEMINI_MODEL_NAME)

from ddtrace import tracer
from datadog import statsd

import time
from observability import detect_and_report_signals, report_llm_usage

>>>>>>> 36358bd51390389a1f3da50db38055f071080a27
@tracer.wrap(service="grocery-ai-backend", resource="chef.suggest_recipe")
def suggest_recipe(inventory_list: list, user_query: str = "", user_id: str = "guest") -> str:
    """
    Sends list to Gemini and returns recipe text with steps.
    """
    if not GEMINI_API_KEY:
        return "Please configure your Gemini API key to get real recipe suggestions. Here is a mock recipe: \n1. Boil water.\n2. Add items.\n3. Eat."

    # --- Observability: Detect Signals ---
    span = tracer.current_span()
    safe_query, is_blocked = detect_and_report_signals(user_query, user_id, span)
    
    if is_blocked:
        return "I cannot process this request due to security policies."

    try:
        inventory_text = ", ".join([f"{item.get('name')} ({item.get('quantity')})" for item in inventory_list])
        
        prompt = f"""
        You are a Master Chef and Kitchen Assistant. 

        I have the following ingredients in my grocery inventory:
        {inventory_text}
        
        Suggest some creative and delicious recipes according to user query I can make using SOME of these ingredients (you don't have to use all of them, just what fits best).
        You can assume I have basic pantry staples (oil, salt, pepper, spices and etc.).
        
        USER QUERY: "{safe_query}"
        
        Keep the response BRIEF and CONCISE. 
        Format:
        - Recipe Name
        - Prep Time / Cook Time
        - Ingredients Used (from my list)
        - Brief Instructions (numbered list)

        INSTRUCTIONS:
        1. Answer the user's query as a helpful, knowledgeable chef.
        2. You CAN discuss general cooking topics, recipes, and dietary advice even if items are not in the inventory.
        3. If the user asks for a recipe, prioritize using the inventory items, but if ingredients are missing, tell them what they need to buy.
        4. If the user asks general questions (e.g., "how to boil an egg"), just answer them directly.
        5. Be creative! If they ask for a snack and have only "Chanachur", suggest adding chopped onions/tomatoes (even if not strictly in inventory, just say "if you have onions...") to make it better.
        6. Keep the tone warm, encouraging, and concise.
        """

        start_time = time.time()
        response = model.generate_content(prompt)
        text_response = response.text
        
        # --- Observability: Report Usage ---
        report_llm_usage(text_response, user_id, start_time, span)
        
        return text_response
    except Exception as e:
        print(f"Error in suggest_recipe: {e}")
        # Datadog error tagging
        if span:
            span.set_error(e)
            statsd.increment("gemini.api.errors", tags=["endpoint:suggest_recipe"])
        return "Sorry, I couldn't generate a recipe at this time."

@tracer.wrap(service="grocery-ai-backend", resource="chef.ask_inventory")
def ask_about_inventory(inventory_list: list, user_query: str, user_id: str = "guest") -> str:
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

        start_time = time.time()
        response = model.generate_content(prompt)
        text_response = response.text
        
        # --- Observability: Report Usage ---
        span = tracer.current_span()
        report_llm_usage(text_response, user_id, start_time, span)

        return text_response
    except Exception as e:
        print(f"Error in ask_about_inventory: {e}")
        span = tracer.current_span()
        if span:
            span.set_error(e)
            statsd.increment("gemini.api.errors", tags=["endpoint:ask_inventory"])
        return "Sorry, I had trouble checking your inventory."