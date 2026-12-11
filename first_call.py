import os
import requests
from dotenv import load_dotenv

load_dotenv()
#Get the OPENROUTER_API_KEY from the .env. 
api_key = os.getenv("OPENROUTER_API_KEY")

response = requests.post(
    "https://openrouter.ai/api/v1/chat/completions",
    headers={"Authorization": f"Bearer {api_key}"},
    json={
        "model": "nvidia/nemotron-3.5-lightning:free",
        "max_tokens": 500,
        "temperature": 0,
        "messages": [{"role": "user", "content": "What is the capital of France?"}],
    },
    timeout=60,
)

print("Status code:", response.status_code)
data = response.json()

#Check the status code, and if it's different from 200, prints the error. 
if response.status_code != 200:
    print("Error:", data)
else:
    print("Model:", data["model"])
    print("Finish reason:", data["choices"][0]["finish_reason"])
    print("Answer:", data["choices"][0]["message"]["content"])
