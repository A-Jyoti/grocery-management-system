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

from llm_config import GEMINI_MODEL_NAME

# Use Flash model
model = genai.GenerativeModel(GEMINI_MODEL_NAME)

from ddtrace import tracer
from datadog import statsd
import time
from observability import detect_and_report_signals, report_llm_usage

# Simple in-memory history
# In-memory history keyed by user_id
# Format: { "user_id": [ {"role": "user", "content": "..."}, ... ] }
chat_histories = {}

@tracer.wrap(service="grocery-ai-backend", resource="chatbot.get_response")
def get_chat_response(user_text: str, user_id: str) -> str:
    """
    Main entry point for the AI Agent.
    Implements the Intent -> Reasoning -> Action -> Response Loop.
    """
    
    if not GEMINI_API_KEY:
        return "I can't chat right now (Missing API Key)."
    
    # --- Observability: Detect PII/Security/Fraud ---
    span = tracer.current_span()
    # Check inputs
    safe_text, is_blocked = detect_and_report_signals(user_text, user_id, span)
    if is_blocked:
        return "Request blocked by security policy."
    
    # Use SAFE text for logic
    user_text = safe_text

    # Ensure history exists for user
    if user_id not in chat_histories:
        chat_histories[user_id] = []
    
    user_history = chat_histories[user_id]

    # 1. CLASSIFY INTENT
    intent = _classify_intent(user_text)
    print(f"[AGENT] Detected Intent: {intent} for User: {user_id}")
    if span: span.set_tag("user.intent", intent)

    response_text = ""

    # 2. EXECUTE LOGIC BASED ON INTENT
    if intent == "INVENTORY_QUERY":
        inventory = db_manager.get_inventory(user_id)
        response_text = chef.ask_about_inventory(inventory, user_text)

    elif intent == "RECIPE_SUGGESTION":
        inventory = db_manager.get_inventory(user_id)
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
            start_t = time.time()
            extraction = model.generate_content(prompt_extraction).text
            report_llm_usage(extraction, user_id, start_t, span) # Metric for extraction call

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
                 inventory = db_manager.get_inventory(user_id)
                 items_to_buy = [i['name'] for i in inventory if i.get('status', '').lower() in ['low', 'empty']]
                 if not items_to_buy:
                     return "Your inventory looks healthy! Nothing to restock."
                 conversation_response = f"I found these low-stock items: {', '.join(items_to_buy)}. Starting the order process..."
            
            # Trigger Automation
            # We pass user_id into automation in case it needs it later (currently stateless but good for future)
            # logs = automation.order_items(items_to_buy, user_id=user_id) 
            logs = automation.order_items(items_to_buy)
            
            response_text = f"{conversation_response}\n\n**Automation Report:**\n{logs}"

        except Exception as e:
            print(f"Restock Logic Error: {e}")
            statsd.increment("automation.error", tags=["type:restock"])
            response_text = "I ran into a problem trying to process your order request."

    elif intent == "ADD_ITEM":
        # This might be tricky via text without scanning, but let's try parsing
        prompt = f"""
        Extract the item details from this text: "{user_text}"
        Return JSON format: {{"name": "...", "quantity": "...", "brand": "..."}}
        """
        try:
            start_t = time.time()
            extraction = model.generate_content(prompt)
            report_llm_usage(extraction.text, user_id, start_t, span)

            # Naive JSON parsing (Gemini can output markdown blocks)
            clean_json = extraction.text.replace('```json', '').replace('```', '').strip()
            item_data = json.loads(clean_json)
            
            # Add defaults
            if 'status' not in item_data: item_data['status'] = 'In Stock'
            
            doc_id = db_manager.add_item(item_data, user_id)
            response_text = f"Okay, I've added {item_data.get('name')} to your inventory."
        except Exception as e:
            print(f"Extraction Error: {e}")
            response_text = "I couldn't quite catch the item details. Could you say it like 'Add 2 liters of Milk'?"

    else: 
        # GENERAL / CONVERSATIONAL
        prompt = f"""
        HISTORY: {_format_history(user_history[-3:])}
        USER: "{user_text}"
        INSTRUCTIONS: Chat helpfully with the user. You are a Grocery Assistant.
        """
        response_text = _generate_ai_response(prompt)

    # 3. UPDATE HISTORY & RETURN
    user_history.append({"role": "user", "content": user_text})
    user_history.append({"role": "ai", "content": response_text})
    
    # Keep history bounded
    if len(user_history) > 20:
        chat_histories[user_id] = user_history[-20:]

    return response_text

@tracer.wrap(resource="chatbot.classify_intent")
def _classify_intent(text: str) -> str:
    """
    Uses Gemini to classify text into one of the allowed intents.
    """
    prompt = f"""
    Classify the following user query into exactly ONE of these categories:
    [INVENTORY_QUERY, RECIPE_SUGGESTION, RESTOCK_REQUEST, ADD_ITEM, GENERAL_CHAT]

    Definitions:
    - ADD_ITEM: User wants to manually add/track an item in their database. Keywords: "Add milk", "I bought eggs", "Put apples in list".
    - RESTOCK_REQUEST: User wants to BUY/ORDER something from Store. Keywords: "Buy milk", "Order eggs", "Purchase apples", "Restock pantry".
    - INVENTORY_QUERY: Asking what is in stock.
    - RECIPE_SUGGESTION: Asking what to cook.
    
    USER QUERY: "{text}"
    
    RESPONSE FORMAT: Just the category name. No markdown, no explanations.
    """
    try:
        start_t = time.time()
        response = model.generate_content(prompt)
        intent = response.text.strip().upper()
        
        report_llm_usage(intent, "system", start_t, tracer.current_span())

        # Clean up in case of extra text
        valid_intents = ["INVENTORY_QUERY", "RECIPE_SUGGESTION", "RESTOCK_REQUEST", "ADD_ITEM", "GENERAL_CHAT"]
        for v in valid_intents:
            if v in intent:
                return v
        return "GENERAL_CHAT"
    except Exception as e:
        print(f"[CHATBOT ERROR] Intent classification failed: {e}")
        return "GENERAL_CHAT"

@tracer.wrap(resource="chatbot.generate_ai_response")
def _generate_ai_response(prompt: str) -> str:
    try:
        start_t = time.time()
        response = model.generate_content(prompt)
        text = response.text.strip()
        report_llm_usage(text, "system", start_t, tracer.current_span())
        return text
    except Exception as e:
        print(f"[CHATBOT ERROR] Generate AI response failed: {e}")
        return f"Thinking process interrupted. Error: {e}"

def _format_history(history):
    return "\n".join([f"{msg['role'].upper()}: {msg['content']}" for msg in history])

def get_history(user_id: str):
    return chat_histories.get(user_id, [])

def clear_history(user_id: str):
    if user_id in chat_histories:
        chat_histories[user_id] = []
