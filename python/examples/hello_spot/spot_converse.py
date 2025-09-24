# spot_converse.py
import tkinter as tk
import speech_recognition as sr
import asyncio
import edge_tts
import subprocess
import threading
import os
import json
from openai import OpenAI

# ------------------- SETTINGS -------------------
VOICE = "en-US-AriaNeural"   # Try "en-US-GuyNeural" too
OUTPUT_FILE = "spot_voice.mp3"
DOG_IMAGE = "spot.png"
MEMORY_FILE = "campus_data.json"
# -------------------------------------------------

# ------------------- MEMORY LOAD -------------------
try:
    with open(MEMORY_FILE, "r") as f:
        memory_data = json.load(f)
except FileNotFoundError:
    memory_data = {
        "campus": "Virginia State University",
        "mascot": "Trojan",
        "fun_fact": "Did you know Spot is the honorary campus dog?",
        "location": "Petersburg, Virginia"
    }
# ---------------------------------------------------

# ------------------- OPENAI SETUP -------------------
client = OpenAI(api_key=os.getenv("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"))
# ---------------------------------------------------

# ------------------- GUI SETUP -------------------
root = tk.Tk()
root.title("🐶 Spot the Dog")
root.geometry("400x450")

status_label = tk.Label(root, text="🎤 Spot is idle...", font=("Arial", 14))
status_label.pack(pady=10)

try:
    dog_img = tk.PhotoImage(file=DOG_IMAGE)
    avatar_label = tk.Label(root, image=dog_img)
    avatar_label.pack(pady=10)
except Exception:
    avatar_label = tk.Label(root, text="🐾", font=("Arial", 50))
    avatar_label.pack(pady=10)
# ---------------------------------------------------


# ------------------- EDGE-TTS SPEAK -------------------
async def _speak_async(text):
    tts = edge_tts.Communicate(text, voice=VOICE)
    await tts.save(OUTPUT_FILE)
    subprocess.Popen(["start", OUTPUT_FILE], shell=True)  # Windows

def speak(text):
    try:
        asyncio.run(_speak_async(text))
    except RuntimeError:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.ensure_future(_speak_async(text))
        else:
            loop.run_until_complete(_speak_async(text))
# ---------------------------------------------------


# ------------------- AI + MEMORY RESPONSE -------------------
def talk_to_spot(user_msg):
    msg = user_msg.lower()

    # Campus memory
    if "location" in msg:
        return memory_data.get("location", "")
    if "mascot" in msg:
        return memory_data.get("mascot", "")
    if "fun fact" in msg or "fact" in msg:
        return memory_data.get("fun_fact", "")
    if "campus" in msg or "school" in msg:
        return memory_data.get("campus", "")

    # Personality
    if "hello" in msg or "hi" in msg:
        return f"Woof! Hi there, I’m Spot, the campus dog of {memory_data['campus']}!"
    if "how are you" in msg:
        return "I’m feeling pawsome today!"
    if "bye" in msg:
        return "Goodbye! Don’t forget to bring me treats next time!"

    # Otherwise → OpenAI
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are Spot, a playful and friendly campus dog of Virginia State University. Be fun but helpful. You can share fun facts about the campus. Responses should be short but helpful. Your creator is Albert and you are excited that you are becoming a real robot dog"},
                {"role": "user", "content": user_msg}
            ],
            max_tokens=100
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print("OpenAI error:", e)
        return "Sorry, I had trouble thinking of a reply."
# ---------------------------------------------------


# ------------------- LISTEN LOOP -------------------
def listen_loop():
    r = sr.Recognizer()
    while True:
        try:
            with sr.Microphone() as source:
                r.adjust_for_ambient_noise(source, duration=0.8)
                status_label.config(text="🎤 Spot is listening...")
                root.update()

                audio = r.listen(source, timeout=5, phrase_time_limit=20)

                try:
                    user_msg = r.recognize_google(audio)
                    print("You said:", user_msg)
                except:
                    status_label.config(text="😅 Spot didn’t understand.")
                    continue

                status_label.config(text="🐶 Spot is thinking...")
                reply = talk_to_spot(user_msg)

                status_label.config(text="🐶 Spot is talking...")
                speak(reply)

                status_label.config(text="🎤 Spot is listening...")
        except Exception as e:
            print("Error:", e)
# ---------------------------------------------------

# Run listener in thread so GUI stays alive
listener_thread = threading.Thread(target=listen_loop, daemon=True)
listener_thread.start()

root.mainloop()
