
from backend.database import db
from backend.chef import ask_about_inventory
import sys

def chat_loop():
    print("--- Loading Inventory from Firestore ---")
    try:
        items = db.get_all_items()
        print(f"Loaded {len(items)} items from your inventory.")
    except Exception as e:
        print(f"Error loading inventory: {e}")
        return

    print("\n--- Chat with Chef initialized ---")
    print("Type your questions below (e.g., 'What can I cook?', 'Do I have milk?').")
    print("Type 'exit' or 'quit' to stop.\n")

    while True:
        try:
            user_query = input("You: ")
            if user_query.strip().lower() in ['exit', 'quit']:
                print("Goodbye!")
                break
            
            if not user_query.strip():
                continue

            print("Chef is thinking...", end="\r")
            response = ask_about_inventory(items, user_query)
            # Clear the "thinking" line
            print(" " * 20, end="\r") 
            print(f"Chef: {response}\n")
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"Error: {e}")
            break

if __name__ == "__main__":
    if len(sys.argv) > 1:
        # Single shot mode
        items = db.get_all_items()
        query = " ".join(sys.argv[1:])
        print(f"Query: {query}")
        print(f"Chef: {ask_about_inventory(items, query)}")
    else:
        # Interactive mode
        chat_loop()
