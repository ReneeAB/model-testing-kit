import json
import os
import requests
from dotenv import load_dotenv

# We check whether the `content` returns a correct JSON format. 
load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")
URL = "https://openrouter.ai/api/v1/chat/completions"

MODELS = [
    "nvidia/nemotron-3.5-lightning:free",
    "mistralai/mistral-nemo",
]

PROMPT = 'Reply with JSON only, in this exact shape: {"city": "Paris", "country": "France"}'


def check_json(model):
    response = requests.post(
        URL,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": model,
            "max_tokens": 500,
            "temperature": 0,
            "response_format": {"type": "json_object"},
            "messages": [{"role": "user", "content": PROMPT}],
        },
        timeout=60,
    )
    if response.status_code != 200:
        return {"model": model, "status_ok": False, "error": response.text[:200]}

    #In case the content is None we want an empty string to be returned as content. 
    content = response.json()["choices"][0]["message"].get("content") or ""
    try:
        parsed = json.loads(content)
        return {"model": model, "status_ok": True, "valid_json": True, "parsed": parsed}
    except json.JSONDecodeError:
        return {"model": model, "status_ok": True, "valid_json": False, "raw_content": content[:200]}


for model in MODELS:
    print(check_json(model))