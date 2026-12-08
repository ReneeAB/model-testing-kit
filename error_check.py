import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")
URL = "https://openrouter.ai/api/v1/chat/completions"
GOOD_MODEL = "mistralai/mistral-nemo"
GOOD_MESSAGES = [{"role": "user", "content": "Say hi."}]

TESTS = [
    (
        "Bad API key",
        {"Authorization": "Bearer sk-or-v1-not-a-real-key"},
        {"model": GOOD_MODEL, "messages": GOOD_MESSAGES},
    ),
    (
        "No API key",
        {},
        {"model": GOOD_MODEL, "messages": GOOD_MESSAGES},
    ),
    (
        "Unknown model",
        {"Authorization": f"Bearer {API_KEY}"},
        {"model": "fake/model-that-does-not-exist", "messages": GOOD_MESSAGES},
    ),
    (
        "Empty messages",
        {"Authorization": f"Bearer {API_KEY}"},
        {"model": GOOD_MODEL, "messages": []},
    ),
]


def run_test(name, headers, body):
    response = requests.post(URL, headers=headers, json=body, timeout=60)
    try:
        has_error_field = "error" in response.json()
    except ValueError:
        has_error_field = False
    return {
        "test": name,
        "status": response.status_code,
        "is_4xx": 400 <= response.status_code < 500,
        "has_error_field": has_error_field,
    }


for name, headers, body in TESTS:
    print(run_test(name, headers, body))
