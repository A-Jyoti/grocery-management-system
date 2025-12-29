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

    elif intent == "RESTOCK_REQUEST" or intent == "BUY_ITEM":
        # Check if user specified items
        prompt_extraction = f"""
        Does the user want to buy specific items or just generally restock?
        USER QUERY: "{user_text}"
        If specific, return a JSON list of item names: ["milk", "eggs"].
        If general/all low stock, return "ALL_LOW_STOCK".
        """
        try:
            extraction = model.generate_content(prompt_extraction).text
            # Clean JSON
            import re
            match = re.search(r'\[.*\]', extraction, re.DOTALL)
            
            items_to_buy = []
            conversation_response = ""
            
            if match:
                 items_to_buy = json.loads(match.group(0))
                 conversation_response = f"Sure, I'll look for {', '.join(items_to_buy)} on Amazon."
            else:
                 # Fallback to DB Low Stock
                 inventory = db_manager.get_inventory()
                 items_to_buy = [i['name'] for i in inventory if i.get('status', '').lower() in ['low', 'empty']]
                 if not items_to_buy:
                     return "Your inventory looks healthy! Nothing to restock."
                 conversation_response = f"I found these low-stock items: {', '.join(items_to_buy)}. Starting the order process..."
            
            # Trigger Automation
            # We return the initial message, but ideally we want to stream the logs?
            # For this sync API, we'll run it and return the full report.
            # Ideally background task, but user wants "step by step success results".
            # Achieving "step by step" in distinct HTTP response is hard without websockets.
            # We will return the FULL log summary.
            
            # print(f"[AGENT] triggering order for: {items_to_buy}")
            logs = automation.order_items(items_to_buy)
            
            response_text = f"{conversation_response}\n\n**Automation Report:**\n{logs}"

        except Exception as e:
            print(f"Restock Logic Error: {e}")
            response_text = "I ran into a problem trying to process your order request."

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
