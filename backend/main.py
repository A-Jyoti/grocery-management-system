from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from database import db
from ai_vision import analyze_image
from chef import suggest_recipe, ask_about_inventory
from voice_agent import speak, process_audio
from restocker import add_low_stock_to_cart
import shutil
import os
import uuid

app = FastAPI(title="Smart Grocery Manager API")

# CORS Setup
origins = [
    "http://localhost:5173", # Vite default
    "http://localhost:5174", # Vite alternate port
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMP_DIR = "temp_uploads"
os.makedirs(TEMP_DIR, exist_ok=True)

@app.get("/")
def read_root():
    return {"message": "Smart Grocery Manager Backend is running"}

@app.post("/upload")
async def upload_image(file: UploadFile = File(...)):
    """
    Accepts image -> Calls Vision -> Returns Item Data.
    Does NOT save to DB immediately if there are missing fields - Front end should confirm.
    But for this flow, we'll save and return the status.
    """
    try:
        content = await file.read()
        
        # Analyze with Gemini
        item_data = analyze_image(content)
        
        print(f"\n[DEBUG] Analyzed Image Data: {item_data}") # Log AI Response

        if "error" in item_data:
            print(f"[ERROR] Vision Analysis Failed: {item_data.get('error')}")
            return JSONResponse(status_code=500, content=item_data)
        
        # If no missing fields, or even if there are, we can choose to save 'draft' or just return
        # The user requirement says: "if any thing is missing ... ask user to again show that particular data"
        # So we return the data to frontend, frontend checks 'missing_fields'. 
        
        if not item_data.get('missing_fields'):
             doc_id = db.add_item(item_data)
             print(f"[SUCCESS] Stored in Firestore with ID: {doc_id}")
             item_data['id'] = doc_id
             item_data['message'] = "Item added successfully."
        else:
             print(f"[INFO] Missing fields detected: {item_data.get('missing_fields')}. Not saving automatically.")
             # We don't save yet? Or we save with flag?
             # Let's simple return it so user can "Rescan" or "Manual Input"
             item_data['message'] = f"Missing info: {', '.join(item_data['missing_fields'])}. Please rescan or edit."
        
        return item_data

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/confirm-item")
async def confirm_item(item: dict):
    """
    Endpoint to manually save item after user fix (optional).
    """
    doc_id = db.add_item(item)
    return {"id": doc_id, "status": "saved"}

@app.get("/inventory")
def get_inventory():
    """Returns current list from Firestore."""
    items = db.get_all_items()
    return items

@app.get("/alerts")
def get_alerts():
    """
    Returns items expiring soon (10 days) and empty items.
    """
    expiring = db.get_expiring_soon_items(days_threshold=10)
    empty = db.get_empty_items()
    low_stock = db.get_low_stock_items()
    
    return {
        "expiring_soon": expiring,
        "empty_items": empty,
        "low_stock": low_stock,
        "total_alerts": len(expiring) + len(empty) + len(low_stock)
    }

# ... imports
from chatbot import get_chat_response, get_history, clear_history

# ... [Existing Code]

@app.post("/chat")
async def chat_endpoint(request: dict):
    """
    Text-only chat endpoint for the frontend.
    Expects JSON: {"message": "user text"}
    """
    user_text = request.get("message", "")
    if not user_text:
        return JSONResponse(status_code=400, content={"error": "Empty message"})
    
    response_text = get_chat_response(user_text)
    return {"response": response_text, "history": get_history()}

@app.post("/voice-command")
async def voice_command(file: UploadFile = File(...)):
    """
    Accepts audio blob -> Transcribes -> Checks intent -> Returns audio response + text.
    """
    import uuid
    print(f"[DEBUG] Voice Command Endpoint Hit. File: {file.filename}")
    
    unique_filename = f"temp_{uuid.uuid4()}.wav"
    filepath = os.path.join(TEMP_DIR, unique_filename)
    
    try:
        # Save temp audio file
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        print(f"[DEBUG] Audio file saved at {filepath}, Size: {os.path.getsize(filepath)} bytes")
            
        # Transcribe
        try:
            transcribed_text = process_audio(filepath)
            print(f"[DEBUG] Transcribed Text: '{transcribed_text}'")
        except Exception as e:
            print(f"[ERROR] Transcription failed: {e}")
            transcribed_text = None

        if not transcribed_text:
             print("[ERROR] No transcription text received.")
             return JSONResponse(status_code=400, content={"error": "Could not understand audio"})
        
        # Get Chatbot Response using NEW LOGIC
        # Note: We don't need to pass inventory anymore, chatbot handles it internally via intent loop
        response_text = get_chat_response(transcribed_text)
        print(f"[DEBUG] Chatbot Response: '{response_text}'")

        # Generate Audio Response
        try:
            audio_bytes = speak(response_text)
            print(f"[DEBUG] Audio Generated. Size: {len(audio_bytes) if audio_bytes else 0} bytes")
        except Exception as e:
            print(f"[ERROR] TTS failed: {e}")
            audio_bytes = None

        # cleanup
        if os.path.exists(filepath):
            os.remove(filepath)
            
        if not audio_bytes:
             return JSONResponse(status_code=500, content={"error": "TTS generation failed"})
        
        import json
        history_str = json.dumps(get_history())
        
        # Ensure headers represent safe info
        response_text_safe = response_text.replace('\n', ' ').strip()
        
        return Response(
            content=audio_bytes, 
            media_type="audio/mpeg", 
            headers={
                "X-Response-Text": response_text_safe[:300],
                "X-Chat-History": history_str
            }
        )

    except Exception as e:
        print(f"[CRITICAL ERROR] in voice_command: {e}")
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/restock")
async def trigger_restock(background_tasks: BackgroundTasks):
    low_stock = db.get_low_stock_items()
    if low_stock:
        background_tasks.add_task(add_low_stock_to_cart, low_stock)
        return {"message": "Restocking started in background."}
    return {"message": "No low stock items."}
