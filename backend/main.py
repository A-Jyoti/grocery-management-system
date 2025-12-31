from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks, Depends, HTTPException, Body, Request, Response, Cookie
from ddtrace import patch_all, tracer
# Patch all supported libraries (FastAPI, Requests, etc.)
patch_all()

from datadog import initialize, statsd

# Initialize Datadog StatsD (ensure the agent is running)
initialize(statsd_host="localhost", statsd_port=8125)
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from database import db
from ai_vision import analyze_image
from chef import suggest_recipe, ask_about_inventory
from voice_agent import speak, process_audio
from restocker import add_low_stock_to_cart
import firebase_admin
from firebase_admin import auth
import shutil
import os
import uuid
from datetime import timedelta

app = FastAPI(title="Smart Grocery Manager API")

# CORS Setup
origins = [
    "http://localhost:5173", # Vite default
    "http://localhost:5174", 
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True, # Important for Cookies
    allow_methods=["*"],
    allow_headers=["*"],
)

TEMP_DIR = "temp_uploads"
os.makedirs(TEMP_DIR, exist_ok=True)

# --- Authentication Dependency ---
async def get_current_user(request: Request, session: str = Cookie(None)):
    """
    Verifies the session cookie and returns the user_id (uid).
    Allows X-Test-User header for testing/traffic generation.
    """
    # 1. Check for Test Header (Hackathon Bypass)
    test_user = request.headers.get("X-Test-User")
    if test_user:
        return test_user

    if not session:
        raise HTTPException(status_code=401, detail="Not authenticated. No session cookie.")
    
    try:
        # Verify the session cookie. In this case, check_revoked=True causes network call.
        # For Hackathon speed, we might set false, but True is safer.
        decoded_claims = auth.verify_session_cookie(session, check_revoked=True)
        return decoded_claims['uid']
    except auth.InvalidSessionCookieError:
        raise HTTPException(status_code=401, detail="Invalid session cookie.")
    except Exception as e:
        print(f"Auth Error: {e}")
        raise HTTPException(status_code=401, detail="Authentication failed.")

# --- Auth Endpoints ---
@app.post("/auth/login")
async def login(request: Request):
    """
    Exchange ID Token for a Session Cookie.
    """
    try:
        body = await request.json()
        id_token = body.get('id_token')
        if not id_token:
             raise HTTPException(status_code=400, detail="ID Token required")

        # Set session expiration to 5 days.
        expires_in = timedelta(days=5)
        
        # Create the session cookie. This will also verify the ID token.
        try:
            session_cookie = auth.create_session_cookie(id_token, expires_in=expires_in)
            
            response = JSONResponse(content={'status': 'success'})
            # Set cookie. Secure=False for localhost dev. httponly=True for security.
            response.set_cookie(
                key='session', 
                value=session_cookie, 
                expires=expires_in.total_seconds(),
                httponly=True, 
                secure=False, 
                samesite='lax'
            )
            return response
        except firebase_admin.auth.InvalidIdTokenError:
             raise HTTPException(status_code=401, detail="Invalid ID Token")

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/logout")
async def logout():
    response = JSONResponse(content={'status': 'logged_out'})
    response.delete_cookie('session')
    return response

@app.get("/auth/me")
async def get_me(user_id: str = Depends(get_current_user)):
    return {"uid": user_id, "status": "authenticated"}

# --- Application Endpoints ---

@app.get("/")
def read_root():
    return {"message": "Smart Grocery Manager Backend is running"}

@app.post("/upload")
async def upload_image(file: UploadFile = File(...), user_id: str = Depends(get_current_user)):
    """
    Accepts image -> Calls Vision -> Returns Item Data.
    Saves to User's Inventory.
    """
    try:
        content = await file.read()
        
        # Analyze with Gemini
        item_data = analyze_image(content)
        
        print(f"\n[DEBUG] Analyzed Image Data: {item_data}") 

        if "error" in item_data:
            print(f"[ERROR] Vision Analysis Failed: {item_data.get('error')}")
            return JSONResponse(status_code=500, content=item_data)
        
        if True:
             doc_id = db.add_item(item_data, user_id)
             print(f"[SUCCESS] Stored in Firestore for user {user_id} with ID: {doc_id}")
             item_data['id'] = doc_id
             item_data['message'] = "Item added successfully."
        else:
             item_data['message'] = f"Missing info: {', '.join(item_data['missing_fields'])}. Please rescan or edit."
        
        return item_data

    except Exception as e:
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.post("/confirm-item")
async def confirm_item(item: dict, user_id: str = Depends(get_current_user)):
    """
    Endpoint to manually save item after user fix (optional).
    """
    doc_id = db.add_item(item, user_id)
    return {"id": doc_id, "status": "saved"}

@app.get("/inventory")
def get_inventory(user_id: str = Depends(get_current_user)):
    """Returns current list from Firestore for the logged-in user."""
    items = db.get_all_items(user_id)
    return items

@app.get("/alerts")
def get_alerts(user_id: str = Depends(get_current_user)):
    """
    Returns items expiring soon (10 days) and empty items.
    """
    expiring = db.get_expiring_soon_items(user_id, days_threshold=10)
    empty = db.get_empty_items(user_id)
    low_stock = db.get_low_stock_items(user_id)
    
    return {
        "expiring_soon": expiring,
        "empty_items": empty,
        "low_stock": low_stock,
        "total_alerts": len(expiring) + len(empty) + len(low_stock)
    }

from chatbot import get_chat_response, get_history

@app.post("/chat")
async def chat_endpoint(request: dict, user_id: str = Depends(get_current_user)):
    """
    Text-only chat endpoint for the frontend.
    Expects JSON: {"message": "user text"}
    """
    user_text = request.get("message", "")
    if not user_text:
        return JSONResponse(status_code=400, content={"error": "Empty message"})
    
    response_text = get_chat_response(user_text, user_id)
    return {"response": response_text, "history": get_history(user_id)}

@app.post("/voice-command")
async def voice_command(file: UploadFile = File(...), user_id: str = Depends(get_current_user)):
    """
    Accepts audio blob -> Transcribes -> Checks intent -> Returns audio response + text.
    """
    import uuid
    print(f"[DEBUG] Voice Command Endpoint Hit. File: {file.filename} User: {user_id}")
    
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
        
        # Get Chatbot Response
        response_text = get_chat_response(transcribed_text, user_id)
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
        history_str = json.dumps(get_history(user_id))
        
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
async def trigger_restock(background_tasks: BackgroundTasks, user_id: str = Depends(get_current_user)):
    low_stock = db.get_low_stock_items(user_id)
    if low_stock:
        background_tasks.add_task(add_low_stock_to_cart, low_stock)
        return {"message": "Restocking started in background."}
    return {"message": "No low stock items."}
