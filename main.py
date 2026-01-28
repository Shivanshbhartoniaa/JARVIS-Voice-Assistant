import speech_recognition as sr
import webbrowser
import datetime
import os
import google.generativeai as genai
import time

# Using gTTS and playsound for reliable audio
from gtts import gTTS
from playsound import playsound

# --- IMPORTANT: Importing your music library ---
import music

# --- CONFIGURATION ---
GEMINI_API_KEY = "YOUR_API_KEY_HERE"

# --- AI Setup ---
try:
    genai.configure(api_key=GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-1.5-flash-latest')
except Exception as e:
    print(f"Error configuring Gemini AI: {e}")
    model = None

# --- Recognizer and Microphone Setup ---
recognizer = sr.Recognizer()
# !! IMPORTANT !! This is the sensitivity setting.
recognizer.energy_threshold = 3000

# --- Core Functions ---

def ask_gemini(question, prompt_type="normal"):
    """Sends a question to the Gemini AI and gets a response."""
    if not model:
        return "The AI model is not configured."
    if not question:
        return "I didn't hear the question."

    try:
        if prompt_type == "short":
            final_prompt = f"Explain '{question}' in a single, concise sentence."
        else: # "detailed"
            final_prompt = question

        print(f"🤖 Asking Gemini ({prompt_type})...")
        response = model.generate_content(final_prompt)
        return response.text
    except Exception as e:
        print(f"An error occurred with the Gemini API: {e}")
        return "Sorry, I'm having trouble connecting to my AI brain right now."

def speak(text):
    """Converts text to speech using gTTS."""
    try:
        if not text:
            return
        print(f"Jarvis: {text}")
        tts = gTTS(text=text, lang='en', slow=False)
        filename = "response.mp3"
        tts.save(filename)
        playsound(filename)
        os.remove(filename)
    except Exception as e:
        print(f"An error occurred in the speak function: {e}")

def listen(timeout=5):
    """Listens for audio input from the microphone."""
    with sr.Microphone() as source:
        print("🎤 Listening...")
        try:
            audio = recognizer.listen(source, timeout=timeout, phrase_time_limit=10)
            print("🧠 Recognizing...")
            command = recognizer.recognize_google(audio, language="en-IN")
            print(f"You: {command}\n")
            return command.lower()
        except (sr.WaitTimeoutError, sr.UnknownValueError):
            return ""
        except sr.RequestError:
            print("Connection to speech service failed.")
            return ""

def process_command(command):
    """Processes the recognized command."""
    if not command:
        return True

    # --- Pre-defined Commands ---
    if "what time is it" in command:
        now = datetime.datetime.now().strftime("%I:%M %p")
        speak(f"The current time is {now}.")
    elif "what is the date" in command:
        today = datetime.datetime.now().strftime("%B %d, %Y")
        speak(f"Today is {today}.")
    elif "open google" in command:
        speak("Opening Google.")
        webbrowser.open("https://google.com")
    elif "open youtube" in command:
        speak("Opening YouTube.")
        webbrowser.open("https://youtube.com")

    # --- CORRECTED MUSIC COMMAND ---
    elif "play" in command and len(command.split()) > 1:
        song_query = command.split("play", 1)[1].strip()
        
        # Check if the song exists in the local music library
        if song_query in music.music:
            speak(f"Playing {song_query} from your library.")
            webbrowser.open(music.music[song_query])
        else:
            # If not in the library, search on YouTube
            speak(f"I couldn't find {song_query} in your library. Searching on YouTube.")
            webbrowser.open(f"https://www.youtube.com/results?search_query={song_query}")

    elif "exit" in command or "quit" in command or "goodbye" in command:
        speak("Goodbye, Sir.")
        return False
    # --- AI Conversation with Summary ---
    else:
        short_answer = ask_gemini(command, prompt_type="short")
        speak(short_answer)
        time.sleep(0.5)

        if '?' not in short_answer:
            speak("Would you like a more detailed explanation?")
            time.sleep(0.5)
            
            user_response = listen(timeout=4)
            if "yes" in user_response:
                detailed_answer = ask_gemini(command, prompt_type="detailed")
                speak(detailed_answer)
    return True

# --- Main Program Start ---
if __name__ == "__main__":
    speak("Jarvis systems are now fully operational.")
    running = True
    while running:
        print("\nWaiting for wake word 'Jarvis'...")
        wake_command = listen()

        if "jarvis" in wake_command:
            speak("Yes, Sir?")
            time.sleep(0.5)
            
            actual_command = listen()
            if actual_command:
                running = process_command(actual_command)