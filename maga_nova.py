
try:
    import speech_recognition as sr
    import webbrowser
    import pyttsx3
    import os
    from google import genai
    import pywhatkit
    import requests
    import time
    import pyjokes as pj
    import wikipedia
    import re
except ImportError:
    os.system('pip install google-genai')
    os.system('pip install speech_recognition as sr webbrowser pyttsx3 pywhatkit requests time pyjokes as pj wikipedia re')

# ------------------------
# CONVERSATION MEMORY
# ------------------------
conversation_history = []

def remember(role, message):
    conversation_history.append({"role": role, "message": message})

    # Keep only last 50 messages
    if len(conversation_history) > 50:
        conversation_history.pop(0)


# Initialize text-to-speech
joke = pj.get_joke()
news_api_key = '096880b2b9ee8ac7cd23a972f68e3797'
url = f"https://gnews.io/api/v4/search?q=Google&lang=en&max=5&apikey=096880b2b9ee8ac7cd23a972f68e3797"

def speak(text):
    eng = pyttsx3.init()
    eng.say(text)
    eng.runAndWait()


# ------------------------
# AI REPLY WITH MEMORY
# ------------------------
def open_website(command):
    API_KEY = "your_api_key"
    client = genai.Client(api_key=API_KEY)

    remember("user", command)

    # Build conversation context
    full_context = ""
    for msg in conversation_history:
        full_context += f"{msg['role']}: {msg['message']}\n"

    full_context += "assistant:"

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=f'{full_context} in hinglish or english as per user preference. keep it short and precise.',
    )

    reply = response.text

    # -----------------------------
    # REMOVE BULLET MARKERS "*"
    # -----------------------------
    reply = re.sub(r"^\s*\*\s*", "", reply, flags=re.MULTILINE)
    reply = reply.replace("*", "").strip()

    remember("assistant", reply)

    if 'speak' in command:
        speak(reply)
    else:
        print(reply,'\n')
        


# --------------------------------------------
# MAIN COMMAND PROCESSING
# --------------------------------------------
def process(c):
    c = c.lower().strip()

    if "open google" in c or "google" in c:
        speak("Opening Google")
        webbrowser.open("https://www.google.com")

    elif "open youtube" in c:
        speak("Opening YouTube")
        webbrowser.open("https://www.youtube.com")

    elif "open facebook" in c or "facebook" in c:
        speak("Opening Facebook")
        webbrowser.open("https://www.facebook.com")

    elif "open instagram" in c or "instagram" in c:
        speak("Opening Instagram")
        webbrowser.open("https://www.instagram.com")

    elif "open whatsapp" in c or "whatsapp" in c:
        speak("Opening WhatsApp")
        webbrowser.open("https://web.whatsapp.com")

    elif 'joke' in c:
        speak("Here's a joke for you")
        print(joke)
        speak(joke)
        
    elif 'say' in c:
        to_say = c.replace("say", "").strip()
        if to_say:
            speak(to_say)
        else:
            open_website(command)
            

    elif "twitter" in c:
        speak("Opening Twitter")
        webbrowser.open("https://www.twitter.com")

    elif "gmail" in c:
        speak("Opening Gmail")
        webbrowser.open("https://mail.google.com")

    elif "find" in c or "search" in c:
        query = c.replace("find", "").replace("search", "").strip()
        if query:
            speak(f"Searching for {query} on Google")
            webbrowser.open(f"https://www.google.com/search?q={query}")
        else:
            speak("Please tell me what to search for.")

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
                speak("Sorry, the subfolder does not exist.")
        except Exception as e:
            speak("There was an error opening the folder.")
            print(e)

    elif 'wikipedia' in c:
        speak("Searching Wikipedia...")
        c = c.replace("wikipedia", "")
        results = wikipedia.summary(c, sentences=4)
        speak("According to Wikipedia")
        print(results)
        speak(results)

    elif c.startswith("play") or c.endswith("on youtube"):
        song = c.replace("play", "").replace("on youtube", "").strip()
        if song:
            speak(f"Playing {song} on YouTube")
            pywhatkit.playonyt(song)
        else:
            speak("Please tell me the song name.")

    elif "news" in c:
        speak("Fetching the latest headlines, sir.")
        r = requests.get(url)
        if r.status_code == 200:
            data = r.json()
            articles = data.get('articles', [])

            for article in articles:
                print(article['title'])
                speak(article['title'])
                time.sleep(1)

        speak("These were the top headlines.")

    elif "open chrome" in c or "chrome" in c:
        webbrowser.open("C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe")

    elif 'exit' in c or 'quit' in c or 'stop' in c:
        speak("Goodbye sir !! see you later.")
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
        except Exception:
            command = input("Voice not clear. Type your command: ")

        process(command.lower())
        print(f"user said : {command}")
