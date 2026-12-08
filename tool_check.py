import json
import os
import requests
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")
URL = "https://openrouter.ai/api/v1/chat/completions"

MODELS = [
    "nvidia/nemotron-3.5-lightning:free",
    "mistralai/mistral-nemo",
]

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Get the current weather for a city",
            "parameters": {
                "type": "object",
                "properties": {"city": {"type": "string"}},
                "required": ["city"],
            },
        },
    }
]

PROMPT = "What is the weather in Paris right now?"


def check_tool_calling(model):
    response = requests.post(
        URL,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": model,
            "max_tokens": 500,
            "temperature": 0,
            "tools": TOOLS,
            "messages": [{"role": "user", "content": PROMPT}],
        },
        timeout=60,
    )
    if response.status_code != 200:
        return {"model": model, "status_ok": False, "error": response.text[:200]}

    choice = response.json()["choices"][0]
    tool_calls = choice["message"].get("tool_calls") or []
    result = {
        "model": model,
        "status_ok": True,
        "finish_reason": choice.get("finish_reason"),
        "called_tool": len(tool_calls) > 0,
    }
    if tool_calls:
        function = tool_calls[0]["function"]
        result["tool_name"] = function["name"]
        try:
            result["arguments"] = json.loads(function["arguments"])
            result["valid_arguments"] = True
        except json.JSONDecodeError:
            result["valid_arguments"] = False
            result["raw_arguments"] = function["arguments"][:200]
    return result


for model in MODELS:
    print(check_tool_calling(model))
