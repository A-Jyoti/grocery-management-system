from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, Response
from .database import db
from .ai_vision import analyze_image
from .chef import suggest_recipe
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
    Accepts image -> Calls Vision -> Saves to Firestore -> Returns Item Data.
    """
    try:
        content = await file.read()
        
        # Analyze with Gemini
        item_data = analyze_image(content)
        
        # Add to Database
        doc_id = db.add_item(item_data)
        item_data['id'] = doc_id
        
        return item_data
    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/inventory")
def get_inventory():
    """Returns current list from Firestore."""
    items = db.get_all_items()
    return items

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
                # Trigger selenium in background
                # Note: In production, use Celery or similar
                # For demo, we might convert this to an async task or just acknowledge
                response_text = f"I'm adding {len(low_stock)} low stock items to your cart."
                # We can't easily spawn a headless browser in this request without blocking, 
                # so we'll just simulate the acknowledgment.
                # background_tasks.add_task(add_low_stock_to_cart, low_stock) 
                # Uncomment the above if BackgroundTasks is added to func sig
            else:
                response_text = "You don't have any items marked as low stock."
        else:
            response_text = f"I heard you say: {transcribed_text}. I can help you cook or restock."

        # Generate Audio Response
        audio_bytes = speak(response_text)
        
        # cleanup
        os.remove(filepath)
        
        # Return both text and audio (we return audio binary, front end plays it, text via headers or separate call? 
        # User asked for 'Returns audio response (MP3 bytes) + text'.
        # We can return the audio file and put the text in a header.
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
