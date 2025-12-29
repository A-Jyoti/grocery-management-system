import google.generativeai as genai
import os
import json
from dotenv import load_dotenv
import db_manager
import automation
import chef
# Load env variables directly
load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Use Flash model
model = genai.GenerativeModel('gemini-2.5-flash')

# Simple in-memory history
chat_history = []

def get_chat_response(user_text: str) -> str:
    """
    Main entry point for the AI Agent.
    Implements the Intent -> Reasoning -> Action -> Response Loop.
    """
    global chat_history
    
    if not GEMINI_API_KEY:
        return "I can't chat right now (Missing API Key)."

    # 1. CLASSIFY INTENT
    intent = _classify_intent(user_text)
    print(f"[AGENT] Detected Intent: {intent}")

    response_text = ""

    # 2. EXECUTE LOGIC BASED ON INTENT
    if intent == "INVENTORY_QUERY":
        inventory = db_manager.get_inventory()
        # Summarize inventory for context
        # inv_summary = "\n".join([f"- {i['name']} ({i['quantity']})" for i in inventory]) if inventory else "Inventory is empty."
        
        # prompt = f"""
        # CONTEXT: User's Inventory:
        # {inv_summary}
        
        # USER QUERY: "{user_text}"
        
        # INSTRUCTIONS: Answer the user's question specifically about their inventory. 
        # If they ask for something not there, say it's missing.
        # """
        # response_text = _generate_ai_response(prompt)
        response_text = chef.ask_about_inventory(inventory, user_text)

    elif intent == "RECIPE_SUGGESTION":
        inventory = db_manager.get_inventory()
        inv_summary = "\n".join([f"- {i['name']}" for i in inventory]) if inventory else "Nothing."
        
        # prompt = f"""
        # CONTEXT: Available Ingredients:
        # {inv_summary}
        
        # USER QUERY: "{user_text}"
        
        # INSTRUCTIONS: Suggest a recipe using ONLY or MOSTLY the available ingredients. 
        # If crucial items are missing, mention what needs to be bought.
        # """
        # response_text = _generate_ai_response(prompt)
        response_text = chef.suggest_recipe(inventory, user_text)

    elif intent == "RESTOCK_REQUEST":
        # Check low stock logic (mock logic or DB based)
        inventory = db_manager.get_inventory()
        low_stock_items = [i for i in inventory if i.get('status') == 'Low' or i.get('status') == 'Empty']
        
        if not low_stock_items:
             response_text = "I checked your inventory, and everything looks well-stocked! Nothing needs ordering."
        else:
             # Trigger Automation
             success = automation.order_items(low_stock_items)
             items_str = ", ".join([i['name'] for i in low_stock_items])
             if success:
                 response_text = f"I've initiated an order for the following low-stock items: {items_str}. You should receive a confirmation soon."
             else:
                 response_text = f"I tried to order {items_str}, but encountered an issue with the automation service."

    elif intent == "ADD_ITEM":
        # This might be tricky via text without scanning, but let's try parsing
        prompt = f"""
        Extract the item details from this text: "{user_text}"
        Return JSON format: {{"name": "...", "quantity": "...", "brand": "..."}}
        """
        try:
            extraction = model.generate_content(prompt)
            # Naive JSON parsing (Gemini can output markdown blocks)
            clean_json = extraction.text.replace('```json', '').replace('```', '').strip()
            item_data = json.loads(clean_json)
            
            # Add defaults
            if 'status' not in item_data: item_data['status'] = 'In Stock'
            
            doc_id = db_manager.add_item(item_data)
            response_text = f"Okay, I've added {item_data.get('name')} to your inventory."
        except Exception as e:
            print(f"Extraction Error: {e}")
            response_text = "I couldn't quite catch the item details. Could you say it like 'Add 2 liters of Milk'?"

    else: 
        # GENERAL / CONVERSATIONAL
        prompt = f"""
        HISTORY: {_format_history(chat_history[-3:])}
        USER: "{user_text}"
        INSTRUCTIONS: Chat helpfully with the user. You are a Grocery Assistant.
        """
        response_text = _generate_ai_response(prompt)

    # 3. UPDATE HISTORY & RETURN
    chat_history.append({"role": "user", "content": user_text})
    chat_history.append({"role": "ai", "content": response_text})
    
    return response_text

def _classify_intent(text: str) -> str:
    """
    Uses Gemini to classify text into one of the allowed intents.
    """
    prompt = f"""
    Classify the following user query into exactly ONE of these categories:
    [INVENTORY_QUERY, RECIPE_SUGGESTION, RESTOCK_REQUEST, ADD_ITEM, GENERAL_CHAT]
    
    USER QUERY: "{text}"
    
    RESPONSE FORMAT: Just the category name. No markdown, no explanations.
    """
    try:
        response = model.generate_content(prompt)
        intent = response.text.strip().upper()
        # Clean up in case of extra text
        valid_intents = ["INVENTORY_QUERY", "RECIPE_SUGGESTION", "RESTOCK_REQUEST", "ADD_ITEM", "GENERAL_CHAT"]
        for v in valid_intents:
            if v in intent:
                return v
        return "GENERAL_CHAT"
    except:
        return "GENERAL_CHAT"

def _generate_ai_response(prompt: str) -> str:
    try:
        response = model.generate_content(prompt)
        return response.text.strip()
    except Exception as e:
        return "Thinking process interrupted. Please try again."

def _format_history(history):
    return "\n".join([f"{msg['role'].upper()}: {msg['content']}" for msg in history])

def get_history():
    return chat_history

def clear_history():
    global chat_history
    chat_history = []
