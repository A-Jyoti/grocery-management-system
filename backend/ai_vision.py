import google.generativeai as genai
from config import config
import json
import typing
from PIL import Image

# Configure Gemini
if config.GEMINI_API_KEY != "__":
    genai.configure(api_key=config.GEMINI_API_KEY)

model = genai.GenerativeModel('gemini-2.5-flash')

def analyze_image() -> dict:
    """
    Sends image to Gemini and returns JSON {name, brand, quantity, expiry}.
    """
    if config.GEMINI_API_KEY == "":
        return {
            "name": "Mock Item", 
            "brand": "Mock Brand", 
            "quantity": "1", 
            "expiry": "2025-12-31", 
            "status": "In Stock"
        }

    try:
        # Prepare the image part
        # image_part = {
        #     "mime_type": "image/jpeg", # Assuming JPEG or dealing with it generally
        #     "data": file_bytes
        # }

        prompt = """
        Analyze this grocery item image. 
        Return a JSON object with the following fields:
        - name: specific name of the product
        - brand: brand name
        - quantity: estimated quantity (e.g., "1 packet", "500g")
        - expiry: estimated expiry date if visible, else read the best before time and calculate the expiry date from that and manufacturing date(mfd)
        - status: set to "In Stock" by default
        
        Output ONLY the JSON string, no markdown code blocks.
        """
        img = Image.open("testimg1.jpg")
        response = model.generate_content([prompt, img])
        text = response.text.replace("```json", "").replace("```", "").strip()
        data = json.loads(text)
        print(text)
        return data
    except Exception as e:
        print(f"Error in analyze_image: {e}")
        return {
            "name": "Unknown Item",
            "brand": "Unknown",
            "quantity": "Unknown",
            "expiry": "N/A",
            "status": "In Stock"
        }

if __name__ == "__main__":
    analyze_image()