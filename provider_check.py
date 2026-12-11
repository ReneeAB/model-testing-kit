import os
import statistics
import time

import requests
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table

load_dotenv()
API_KEY = os.getenv("OPENROUTER_API_KEY")
URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "mistralai/mistral-nemo"
PROVIDERS = [
    "io-net/fp8",
    "deepinfra/fp8",
    "deepinfra/fp8/flex",
    "nextbit/int4",
    "parasail/fp8",
]
PROMPT = (
    "A train leaves Manchester Piccadilly at 09:40 and arrives at "
    "Oxenholme Lake District at 10:58. How long is the journey in "
    "minutes? Answer in one short sentence."
)
RUNS = 5


def call_provider(provider_tag):
    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": PROMPT}],
        "max_tokens": 200,
        "provider": {"only": [provider_tag], "allow_fallbacks": False},
    }
    headers = {"Authorization": f"Bearer {API_KEY}"}
    start = time.perf_counter()
    response = requests.post(URL, headers=headers, json=body, timeout=60)
    latency = time.perf_counter() - start
    return response, latency


def run_provider(provider_tag):
    latencies, costs, served, errors = [], [], set(), []
    correct_answer = 0
    for _ in range(RUNS):
        response, latency = call_provider(provider_tag)
        try:
            data = response.json()
        except ValueError:
            data = {}
        if response.status_code != 200:
            errors.append(response.status_code)
            continue
        try:
            content = data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError, TypeError):
            content = ""
        latencies.append(latency)
        costs.append(data.get("usage", {}).get("cost", 0))
        served.add(str(data.get("provider")))
        if "78" in content:
            correct_answer += 1
    return latencies, costs, served, correct_answer, errors


def main():
    for tag in PROVIDERS:
        latencies, costs, served, correct_answer, errors = run_provider(tag)
        print(tag)
        print("  served by:", ", ".join(sorted(served)) or "-")
        print("  correct answer:", f"{correct_answer}/{RUNS}")
        print("  errors:", errors or "none")
        if latencies:
            print(f"  median latency: {statistics.median(latencies):.2f}s")
            print(f"  range: {min(latencies):.2f} - {max(latencies):.2f}s")
        print()


if __name__ == "__main__":
    main()
