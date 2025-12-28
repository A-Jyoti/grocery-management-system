from elevenlabs.client import ElevenLabs
from elevenlabs.play import play
from elevenlabs import save
import speech_recognition as sr
import io
import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))
# ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY")
ELEVENLABS_API_KEY = "sk_bed2b32aa532a4a93a20af7188d2b941997c5872a934be43"

# Initialize ElevenLabs
client = None
if ELEVENLABS_API_KEY:
    client = ElevenLabs(api_key=ELEVENLABS_API_KEY)

def speak(text: str) -> bytes:
    """
    Converts text to speech using ElevenLabs and returns MP3 bytes.
    """
    if not client:
        print("ElevenLabs API key not configured.")
        # Return empty bytes or generate a placeholder locally if possible, 
        # but for now we just return mock data or failsafe
        return b""

    try:
        audio_generator = client.text_to_speech.convert(
            text=text,
            # voice="Rachel", # Default voice
            voice_id="JBFqnCBsd6RMkjVDRZzb",
            model_id="eleven_multilingual_v2",
            output_format="mp3_44100_128",
        )
        # Combine the generator into bytes
        audio_bytes = b"".join(audio_generator)
        # return audio_bytes
        return audio_generator
    except Exception as e:
        print(f"Error in speak: {e}")
        return b""

def process_audio(audio_file_path: str) -> str:
    """
    Transcribes audio file to text using SpeechRecognition.
    """
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(audio_file_path) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)
            return text
    except sr.UnknownValueError:
        return ""
    except sr.RequestError as e:
        print(f"Could not request results; {e}")
        return ""
    except Exception as e:
        print(f"Error processing audio: {e}")
        return ""

if __name__ == "__main__":
    audio_stream = speak("Hello, how are you?")
    filename = "response.mp3"
    save(audio_stream, filename)