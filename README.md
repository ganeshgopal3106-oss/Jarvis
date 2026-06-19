# Jarvis Chatbot Demo

A simple interactive chatbot built for the `18/06/26` task. Jarvis accepts both typed and spoken input, converts speech to text, replies visually and with speech, and supports conversation logging.

## Features

- Text input via keyboard
- Voice input via microphone
- Speech-to-text conversion using browser SpeechRecognition
- Text-to-speech responses using Web Speech API
- On-screen chat window and console output
- Conversation log download as a `.txt` file with timestamps

## How to Run

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the Python chatbot:
   ```bash
   python jarvis.py
   ```
3. Type your message and press Enter.
4. Use `/voice` to speak to Jarvis through the microphone.
5. Use `/save` to export the conversation log and `/clear` to reset the chat.

## Notes

- Voice input is powered by `SpeechRecognition` and uses `sounddevice` instead of `PyAudio`.
- Install dependencies with:
  ```powershell
  python -m pip install -r requirements.txt
  ```
- If `sounddevice` is missing, voice input will be disabled and the script will still work for text chat.
- Text-to-speech replies are spoken using `pyttsx3`.
- The complete conversation is saved to `jarvis_conversation.txt` on exit or when `/save` is used.
