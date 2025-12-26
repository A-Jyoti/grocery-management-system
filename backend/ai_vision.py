import google.generativeai as genai
import json
from PIL import Image
import io
import os
from dotenv import load_dotenv

# Load env variables directly
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Configure Gemini
if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

# Use Flash model which has higher rate limits than Pro
model = genai.GenerativeModel('gemini-2.5-flash')

def analyze_image(image_bytes: bytes) -> dict:
    """
    Sends image bytes to Gemini and returns JSON with details and missing fields.
    """
    if not GEMINI_API_KEY or GEMINI_API_KEY == "__":
        # Mock response for dev without key
        return {
            "name": "Mock Item", 
            "type": "Snack",
            "brand": "Mock Brand", 
            "manufacturing_date": "2024-01-01",
            "expiry_date": "2025-12-31",
            "quantity": "1 packet",
            "status": "In Stock",
            "missing_fields": []
        }

    try:
        # Load image from bytes
        img = Image.open(io.BytesIO(image_bytes))

        prompt = """
<<<<<<< HEAD
        You are an expert Grocery Product AI Analyzer with advanced OCR capabilities. 
        Analyze the image provided and extract the following details with high precision.

        **Instructions:**
        1. **Product Name**: Identify the specific product name (e.g., "Maggi 2-Minute Noodles", "Amul Butter"). Do not just say "Noodles" or "Butter".
        2. **Brand**: Extract the brand name (e.g., "Nestle", "Amul", "Britannia").
        3. **Product Type**: Categorize it (e.g., Dairy, Snacks, Spices, Beverages, Vegetables).
        4. **Quantity/Net Weight**: Look for net weight/volume (e.g., "500g", "1 L", "200 ml"). If not found, estimate "1 packet" or "1 unit".
        5. **Dates (Critical)**:
           - Look for 'Expiry Date', 'Best Before', 'Use By', 'Exp', 'BB'.
           - Look for 'Manufacturing Date', 'Mfg Date', 'Packed On', 'Pkd'.
           - Convert all dates to **YYYY-MM-DD** format.
           - If year is 2 digits (e.g., 24), assume 2024.
           - If date is missing/unreadable, return null. DO NOT Hallucinate.

        **Output Format:**
        Return strictly a JSON object with this structure:
        {
            "name": "Exact Product Name",
            "type": "Category",
            "brand": "Brand Name",
            "manufacturing_date": "YYYY-MM-DD" or null,
            "expiry_date": "YYYY-MM-DD" or null,
            "quantity": "500g",
            "status": "In Stock",
            "missing_fields": []
        }

        **Logic for 'missing_fields':**
        - If 'name' is missing/generic, add "Name".
        - If 'brand' is missing, add "Brand".
        - If 'expiry_date' is null, add "Expiry Date".
=======
        Analyze this grocery item image. 
        Return a JSON object with the following fields:
        - name: specific name of the product
        - brand: brand name
        - quantity: estimated quantity (e.g., "1 packet", "500g")
        - expiry: estimated expiry date if visible, else read the best before time and calculate the expiry date from that and manufacturing date(mfd)
        - status: set to "In Stock" by default
>>>>>>> 5d144008b4f920f134dc3c95595dff070a4de390
        
        Output ONLY the valid JSON string.
        """
        
        response = model.generate_content([prompt, img])
        text = response.text.replace("```json", "").replace("```", "").strip()
        
        # Determine strictness of parsing
        try:
            data = json.loads(text)
        except json.JSONDecodeError:
            print(f"Failed to parse JSON: {text}")
            return {
                "error": "Failed to parse AI response",
                "raw_text": text
            }
            
        return data

    except Exception as e:
        print(f"Error in analyze_image: {e}")
        return {
            "error": str(e)
        }