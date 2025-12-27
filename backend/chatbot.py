import google.generativeai as genai
import os
from dotenv import load_dotenv

# Load env variables directly
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

from database import db

# Define available tools
tools_dict = {
    'delete_item_by_name': db.delete_item_by_name,
    'get_low_stock_items': db.get_low_stock_items,
}

# Add tools to Gemini
tool_config = genai.types.Tool(
    function_declarations=[
        genai.types.FunctionDeclaration(
            name="delete_item_by_name",
            description="Deletes a grocery item from the inventory by its name. Use this when the user asks to remove, delete, or consume an item.",
            parameters=genai.types.Schema(
                type=genai.types.Type.OBJECT,
                properties={
                    "name_query": genai.types.Schema(
                        type=genai.types.Type.STRING,
                        description="The name or partial name of the item to delete (e.g., 'pasta', 'milk')"
                    )
                },
                required=["name_query"]
            )
        ),
        genai.types.FunctionDeclaration(
             name="get_low_stock_items",
             description="Gets a list of items that are low in stock. Use this when the user asks what they need to buy or what is running low.",
             parameters=genai.types.Schema(
                 type=genai.types.Type.OBJECT,
                 properties={},
             )
        )
    ]
)

# Use Flash for speed
model = genai.GenerativeModel('gemini-2.5-flash', tools=[tool_config])

# Store simple in-memory history for the session (Caution: Global state, not multi-user safe for production)
# In a real app, pass session_id from frontend.
chat_history = []

def get_chat_response(user_text: str, inventory_items: list) -> str:
    """
    Generates a conversational response based on user input and inventory context.
    Executes tools if the mode decides to call them.
    """
    global chat_history
    
    if not GEMINI_API_KEY:
        return "I can't chat right now because interactions are disabled (Missing API Key)."

    # Format inventory for context
    inventory_summary = "Current Inventory:\n"
    if not inventory_items:
        inventory_summary += " - (Empty)"
    else:
        for item in inventory_items:
            inventory_summary += f"- {item.get('name')} ({item.get('quantity')}, Status: {item.get('status')})\n"

    # Start a chat session with history
    # Converting history format (gemini expects specific format)
    # Simple workaround: Just send history in prompt or use start_chat if stateless approach is tricky.
    
    # We will use the generate_content approach with tools enabled.
    
    prompt = f"""
    You are a helpful, witty, and efficient Smart Grocery Agent.
    
    CONTEXT:
    {inventory_summary}
    
    HISTORY:
    {_format_history(chat_history[-5:])} 
    
    USER INPUT:
    {user_text}
    
    INSTRUCTIONS:
    - If the user asks to DELETE or REMOVE something, CALL the 'delete_item_by_name' function.
    - If the user asks what is LOW STOCK, CALL the 'get_low_stock_items' function.
    - Otherwise, answer conversationaly.
    - Be concise.
    """
    
    try:
        response = model.generate_content(prompt)
        
        # Check for function calls
        if response.candidates[0].content.parts:
            part = response.candidates[0].content.parts[0]
            if part.function_call:
                fc = part.function_call
                fn_name = fc.name
                fn_args = dict(fc.args)
                
                print(f"[AGENT] Calling Tool: {fn_name} with args {fn_args}")
                
                # Execute tool
                tool_result = "Action completed."
                if fn_name == 'delete_item_by_name':
                    count = db.delete_item_by_name(fn_args['name_query'])
                    if count > 0:
                        tool_result = f"Successfully deleted {count} items matching '{fn_args['name_query']}'."
                    else:
                        tool_result = f"I couldn't find any item named '{fn_args['name_query']}' to delete."
                elif fn_name == 'get_low_stock_items':
                    items = db.get_low_stock_items()
                    names = ", ".join([i['name'] for i in items])
                    tool_result = f"Low stock items are: {names}" if names else "No items are low stock."
                
                # Send result back to model for final natural response
                # Ideally, we send a FunctionResponse part back in a chat session.
                # Since we are using single-turn generate_content for simplicity in this hackathon,
                # we will just return the result string or make a second call.
                # Simpler: Just return the result wrapped in natural language.
                
                return tool_result
        
        ai_text = response.text.strip()
        
        # Update History
        chat_history.append({"role": "user", "content": user_text})
        chat_history.append({"role": "ai", "content": ai_text})
        
        return ai_text
    except Exception as e:
        print(f"Gemini Chat Error: {e}")
        return "I'm having trouble thinking right now. Please try again."

def _format_history(history):
    return "\n".join([f"{msg['role'].upper()}: {msg['content']}" for msg in history])

def get_history():
    return chat_history

def clear_history():
    global chat_history
    chat_history = []
