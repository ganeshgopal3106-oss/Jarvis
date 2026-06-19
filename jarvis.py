import os
import sys
import time
from datetime import datetime

try:
    import pyttsx3
    import speech_recognition as sr
    from google import genai
    from google.genai import types
except ImportError:
    print("Missing required packages. Run: pip install pyttsx3 speechRecognition google-genai sounddevice")
    sys.exit(1)

voice_supported = True
try:
    import sounddevice as sd
except ImportError:
    voice_supported = False

LOG_FILE = "jarvis_conversation.txt"

# --- Hardcoded Gemini API Key ---
GEMINI_API_KEY = "AQ.Ab8RN6IAbX9W5NBKlqTt1P6tthDN6sLxGQuY4JlpQtmXhg65vw"

if not GEMINI_API_KEY or GEMINI_API_KEY.startswith("AQ.") is False:
    print("\n[Warning]: Valid Gemini API key not detected in the script. Using fallbacks.")
    use_ai = False
else:
    try:
        client = genai.Client(api_key=GEMINI_API_KEY)
        use_ai = True
    except Exception as e:
        print(f"Failed to initialize Gemini AI: {e}")
        use_ai = False

recognizer = sr.Recognizer()
conversation = []


def timestamp():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def speak(message: str) -> None:
    """
    Ensures Jarvis speaks the message out loud cleanly every single time.
    Re-initializing the engine inside this function bypasses the famous pyttsx3 freeze bug.
    """
    print(f"Jarvis (spoken): {message}")
    try:
        # Strip out markdown symbols so Jarvis doesn't try to say them out loud
        clean_message = message.replace("*", "").replace("#", "").strip()
        
        # Initialize a fresh local engine execution loop
        engine = pyttsx3.init()
        engine.setProperty("rate", 175)  # Natural conversational speech rate
        engine.setProperty("volume", 1.0) # Full volume
        voices = engine.getProperty("voices")
        if voices:
            engine.setProperty("voice", voices[0].id)
            
        engine.say(clean_message)
        engine.runAndWait()
        
    except Exception as e:
        print(f"[Speech output error: {e}]")


def log_message(role: str, message: str) -> None:
    entry = f"[{timestamp()}] {role}: {message}"
    conversation.append(entry)


def save_log(file_path: str = LOG_FILE) -> None:
    with open(file_path, "w", encoding="utf-8") as log_file:
        log_file.write("\n".join(conversation))
    print(f"Conversation log saved to {os.path.abspath(file_path)}")


def get_bot_reply(user_text: str) -> str:
    text = user_text.strip()
    if not text:
        return "Please say or type something so I can help."

    text_lower = text.lower()

    # Local overrides for system context
    if text_lower in ["hello", "hi", "hey"]:
        return "Hello! I am Jarvis. Ask me anything, or type /voice to talk to me directly."
    if "time" in text_lower and "date" not in text_lower:
        return f"The current time is {datetime.now().strftime('%I:%M %p')}."
    if "date" in text_lower or "today" in text_lower:
        return f"Today's date is {datetime.now().strftime('%A, %B %d, %Y')}."

    # Live Gemini AI for real-world question answering
    if use_ai:
        try:
            config = types.GenerateContentConfig(
                system_instruction=(
                    "You are Jarvis, a witty, helpful, and concise AI assistant. "
                    "Keep your responses brief, clear, and easy to read aloud. "
                    "Never use markdown stars, bullet points, or list structures."
                ),
            )
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=text,
                config=config
            )
            return response.text
        except Exception as e:
            return f"I encountered an error connecting to my core brain: {e}"

    return "My AI brain is offline. Please check your API key implementation."


def listen_from_microphone() -> str | None:
    if not voice_supported:
        print("Voice input is unavailable because the sounddevice backend is not installed.")
        return None

    sample_rate = 16000
    duration = 5
    channels = 1

    try:
        print(f"Listening for {duration} seconds... Speak now.")
        recording = sd.rec(int(duration * sample_rate), samplerate=sample_rate, channels=channels, dtype="int16")
        sd.wait()
        raw_data = recording.tobytes()
        audio_data = sr.AudioData(raw_data, sample_rate, 2)
        print("Processing voice input...")
        text = recognizer.recognize_google(audio_data)
        print(f"Recognized text: {text}")
        return text
    except sr.UnknownValueError:
        print("I could not understand the audio. Please speak clearly.")
    except sr.RequestError as exc:
        print(f"Speech recognition request failed: {exc}")
    except Exception as exc:
        print(f"Voice input error: {exc}")
    return None


def print_intro() -> None:
    print("\n=== Jarvis Chatbot (Python + AI) ===")
    print("Type a message and press Enter.")
    print("Commands: /voice  /save  /clear  /help  /quit")
    print(f"✓ AI Brain: {'ONLINE (Gemini)' if use_ai else 'OFFLINE'}")
    print(f"✓ Text-to-speech: Enabled")
    print(f"✓ Voice input: {'Available' if voice_supported else 'Unavailable'}\n")


def run_chatbot() -> None:
    print_intro()
    log_message("System", "Jarvis initialized.")
    while True:
        try:
            user_input = input("You: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nExiting Jarvis...")
            break

        if not user_input:
            continue

        if user_input.lower() == "/quit":
            farewell = "Goodbye! Conversation saved."
            speak(farewell)
            break
        if user_input.lower() == "/save":
            save_log()
            msg = "Conversation saved successfully."
            log_message("System", msg)
            speak(msg)
            continue
        if user_input.lower() == "/clear":
            conversation.clear()
            log_message("System", "Conversation cleared.")
            msg = "Conversation history cleared."
            print(msg)
            speak(msg)
            continue
        if user_input.lower() == "/help":
            reply = "Jarvis supports keyboard and voice input. Use /voice to speak, /save to export logs, /clear to reset chat, and /quit to exit."
            log_message("User", user_input)
            log_message("Jarvis", reply)
            speak(reply)
            continue
        if user_input.lower() == "/voice":
            if not voice_supported:
                print("Voice input is unavailable. Install sounddevice first.")
                continue
            spoken = listen_from_microphone()
            if spoken:
                log_message("User (voice)", spoken)
                reply = get_bot_reply(spoken)
                log_message("Jarvis", reply)
                print(f"Jarvis: {reply}")
                speak(reply)
            continue

        # Normal text processing loop
        log_message("User", user_input)
        reply = get_bot_reply(user_input)
        log_message("Jarvis", reply)
        print(f"Jarvis: {reply}")
        speak(reply)  # Speaks the AI response every single time

    save_log()


if __name__ == "__main__":
    run_chatbot()