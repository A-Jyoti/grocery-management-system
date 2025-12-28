from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from .database import db
from .ai_vision import analyze_image
from .chef import suggest_recipe, ask_about_inventory
from .voice_agent import speak, process_audio
from .restocker import add_low_stock_to_cart
import shutil
import os
import uuid

app = FastAPI(title="Smart Grocery Manager API")

# CORS Setup
origins = [
    "http://localhost:5173", # Vite default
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

@app.post("/voice-command")
async def voice_command(file: UploadFile = File(...)):
    """
    Accepts audio blob -> Transcribes -> Checks intent -> Returns audio response + text.
    """
    try:
        # Save temp audio file
        filename = f"{uuid.uuid4()}.wav"
        filepath = os.path.join(TEMP_DIR, filename)
        
        with open(filepath, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
            
        # Transcribe
        transcribed_text = process_audio(filepath)
        print(f"User said: {transcribed_text}")
        
        # Intent Detection (Basic)
        response_text = ""
        intent = "unknown"
        
        lower_text = transcribed_text.lower()
        
        if "cook" in lower_text or "recipe" in lower_text:
            intent = "cook"
            inventory = db.get_all_items()
            response_text = suggest_recipe(inventory)
        elif "order" in lower_text or "restock" in lower_text:
            intent = "order"
            low_stock = db.get_low_stock_items()
            if low_stock:
                response_text = f"I'm adding {len(low_stock)} low stock items to your cart."
            else:
                response_text = "You don't have any items marked as low stock."
        elif "expiry" in lower_text or "expire" in lower_text:
             expiring = db.get_expiring_soon_items()
             if expiring:
                 names = ", ".join([i.get('name', 'Item') for i in expiring])
                 response_text = f"Attention. These items are expiring soon: {names}"
             else:
                 response_text = "Great news. No items are expiring soon."
        else:
            # General Question - Ask Chef
            inventory = db.get_all_items()
            response_text = ask_about_inventory(inventory, transcribed_text)

        # Generate Audio Response
        audio_bytes = speak(response_text)
        
        # cleanup
        os.remove(filepath)
        
        return Response(content=audio_bytes, media_type="audio/mpeg", headers={"X-Response-Text": response_text})

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/restock")
async def trigger_restock(background_tasks: BackgroundTasks):
    low_stock = db.get_low_stock_items()
    if low_stock:
        background_tasks.add_task(add_low_stock_to_cart, low_stock)
        return {"message": "Restocking started in background."}
    return {"message": "No low stock items."}
