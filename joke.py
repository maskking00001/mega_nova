import speech_recognition as sr
import webbrowser
import pyttsx3
import os

try:
    from google import genai
except ImportError:
    os.system('pip install google-genai')

import pywhatkit
import requests
import time
import pyjokes as pj
import wikipedia

# ------------------------
# CONVERSATION MEMORY
# ------------------------
conversation_history = []

def remember(role, message):
    conversation_history.append({"role": role, "message": message})

    # Keep only last 50 messages
    if len(conversation_history) > 50:
        conversation_history.pop(0)


# ------------------------
# TEXT TO SPEECH
# ------------------------
def speak(text):
    eng = pyttsx3.init()
    eng.say(text)
    eng.runAndWait()


# ------------------------
# WEATHER FUNCTION
# ------------------------
def get_weather(city):
    api_key = "131a3e77f5d0b88b9bfcb2d8bed4e5c2"  # <-- PUT YOUR KEY HERE
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"

    try:
        response = requests.get(url)
        data = response.json()

        if data["cod"] != 200:
            return "City not found. Please say it again."

        temp = data["main"]["temp"]
        condition = data["weather"][0]["description"]

        return f"The temperature in {city} is {temp}°C and the weather is {condition}."
    
    except:
        return "There was an error fetching the weather data."


# ------------------------
# AI REPLY WITH MEMORY
# ------------------------
def open_website(command):
    API_KEY = "your_api_key"
    client = genai.Client(api_key=API_KEY)

    # Add user message to memory
    remember("user", command)

    # Build conversation history
    full_context = ""
    for msg in conversation_history:
        full_context += f"{msg['role']}: {msg['message']}\n"

    full_context += "assistant:"

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=full_context
    )

    reply = response.text

    # Store assistant reply
    remember("assistant", reply)

    print(reply)
    speak(reply)


# ------------------------
# MAIN COMMAND PROCESSOR
# ------------------------
def process(c):
    c = c.lower().strip()

    # WEATHER
    if "weather" in c or "temperature" in c:
        speak("Which city's weather would you like to know?")
        
        with sr.Microphone() as source:
            audio = recognizer.listen(source)

        try:
            city = recognizer.recognize_google(audio)
        except:
            speak("I couldn't understand the city name. Please type it.")
            city = input("Enter city name: ")

        result = get_weather(city)
        speak(result)
        print(result)
        return

    # GOOGLE
    if "open google" in c:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")

    elif "open youtube" in c:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")

    elif "open facebook" in c:
        speak("Opening Facebook")
        webbrowser.open("https://www.facebook.com")

    elif "open instagram" in c:
        speak("Opening Instagram")
        webbrowser.open("https://www.instagram.com")

    elif "open whatsapp" in c:
        speak("Opening WhatsApp")
        webbrowser.open("https://web.whatsapp.com")

    # JOKE
    elif 'joke' in c:
        joke = pj.get_joke()
        speak(joke)

    elif "twitter" in c:
        speak("Opening Twitter")
        webbrowser.open("https://www.twitter.com")

    elif "gmail" in c:
        speak("Opening Gmail")
        webbrowser.open("https://mail.google.com")

    # SEARCH
    elif "find" in c or "search" in c:
        query = c.replace("find", "").replace("search", "").strip()
        if query:
            speak(f"Searching for {query} on Google")
            webbrowser.open(f"https://www.google.com/search?q={query}")
        else:
            speak("Please tell me what to search for.")

    # OPEN FOLDERS
    elif "open file" in c or "open folder" in c:
        folder = c.replace("open file", "").replace("open folder", "").strip()

        folders = {
            "desktop": "C:\\Users\\swet0\\Desktop",
            "downloads": "C:\\Users\\swet0\\Downloads",
            "documents": "C:\\Users\\swet0\\OneDrive\\Documents",
            "pictures": "C:\\Users\\swet0\\OneDrive\\Pictures",
            "videos": "C:\\Users\\swet0\\OneDrive\\Videos",
        }

        if folder in folders:
            os.startfile(folders[folder])
        else:
            speak("I don't know this folder.")

    # OPEN SUB FOLDERS
    elif "open" in c and "folder" in c and "from" in c:
        try:
            parts = c.split("from")
            folder_to_open = parts[0].replace("open", "").replace("folder", "").strip()
            parent_folder = parts[1].strip()

            folders = {
                "desktop": "C:\\Users\\swet0\\Desktop",
                "downloads": "C:\\Users\\swet0\\Downloads",
                "documents": "C:\\Users\\swet0\\OneDrive\\Documents",
                "pictures": "C:\\Users\\swet0\\OneDrive\\Pictures",
                "videos": "C:\\Users\\swet0\\OneDrive\\Videos",
                "swet clg": "C:\\swet clg",
            }

            if parent_folder not in folders:
                speak("I don't know this main folder.")
                return

            parent_path = folders[parent_folder]
            full_path = os.path.join(parent_path, folder_to_open)

            if os.path.exists(full_path):
                os.startfile(full_path)
                speak(f"Opening {folder_to_open} folder from {parent_folder}")
            else:
                speak("Sorry, the folder does not exist.")
        except Exception as e:
            speak("There was an error opening the folder.")
            print(e)

    # WIKIPEDIA
    elif 'wikipedia' in c:
        speak("Searching Wikipedia...")
        c = c.replace("wikipedia", "")
        results = wikipedia.summary(c, sentences=4)
        speak(results)

    # PLAY SONG
    elif c.startswith("play") or c.endswith("on youtube"):
        song = c.replace("play", "").replace("on youtube", "").strip()
        if song:
            speak(f"Playing {song} on YouTube")
            pywhatkit.playonyt(song)
        else:
            speak("Please tell me the song name.")

    # NEWS
    elif "news" in c:
        speak("Fetching the latest headlines.")
        url = "https://gnews.io/api/v4/search?q=india&lang=en&max=5&apikey=096880b2b9ee8ac7cd23a972f68e3797"
        
        r = requests.get(url)
        if r.status_code == 200:
            data = r.json()
            articles = data.get('articles', [])

            for article in articles:
                print(article['title'])
                speak(article['title'])
                time.sleep(1)

        speak("These were the top headlines.")

    elif "open chrome" in c:
        webbrowser.open("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")

    # EXIT
    elif 'exit' in c or 'quit' in c or 'stop' in c:
        speak("Goodbye sir, see you later.")
        exit()

    else:
        open_website(c)


# ------------------------------
# MAIN PROGRAM
# ------------------------------
if __name__ == "__main__":
    recognizer = sr.Recognizer()
    speak("Nova is online.")

    while True:
        with sr.Microphone() as source:
            print("\nListening...")
            recognizer.adjust_for_ambient_noise(source)
            audio = recognizer.listen(source, timeout=10, phrase_time_limit=8)

        print("Recognizing...")
        try:
            command = recognizer.recognize_google(audio)
        except:
            command = input("Voice not clear. Type your command: ")

        process(command.lower())
        print(f"user said : {command}")
