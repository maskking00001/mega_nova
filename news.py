from google import genai

API_KEY = "AIzaSyAZFX2Dr9InRpDwX8KaiDDq-ds_R4VB-VQ"

client = genai.Client(api_key=API_KEY)

response = client.models.generate_content(
    model="gemini-2.0-flash",
    contents="write hellow world program in python but dont use any extra content" ,
    
)

print(response.text)
