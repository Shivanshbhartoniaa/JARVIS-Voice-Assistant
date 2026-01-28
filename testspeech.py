import pyttsx3

engine = pyttsx3.init()
engine.setProperty('rate', 160)
voices = engine.getProperty('voices')
engine.setProperty('voice', voices[1].id)  # Try voices[0] if this fails

engine.say("Hello Shivansh! This is a test.")
engine.runAndWait()
