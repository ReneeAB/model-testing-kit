import os
import time
import requests
from dotenv import load_dotenv


load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")
URL = "https://openrouter.ai/api/v1/chat/completions"

MODELS = [
    "nvidia/nemotron-3.5-lightning:free",
    "mistralai/mistral-nemo",
]

PROMPT = "What is the capital of France? Answer in one short sentence."


def call_model(model):
    start = time.time()
    response = requests.post(
        URL,
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model": model,
            "max_tokens": 500,
            "temperature": 0,
            "messages": [{"role": "user", "content": PROMPT}],
        },
        timeout=60,
    )
    latency = time.time() - start
    return response, latency


def check_model(model):
    response, latency = call_model(model)
    results = {"model": model, "latency_s": round(latency, 2)}

    #When the response status code is 200, save the boolean value `true` in results["status_ok"]
    results["status_ok"] = response.status_code == 200
    if not results["status_ok"]:
        results["error"] = response.text[:200]
        return results

    data = response.json()
    choice = data["choices"][0]
    usage = data.get("usage", {})

    results["model_matches"] = data.get("model") == model
    results["has_content"] = bool(choice["message"].get("content"))
    results["finished_normally"] = choice.get("finish_reason") == "stop"
    results["tokens_add_up"] = (
        usage.get("prompt_tokens", 0) + usage.get("completion_tokens", 0)
        == usage.get("total_tokens")
    )
    results["cost_usd"] = usage.get("cost")
    return results


for model in MODELS:
    print(check_model(model))
