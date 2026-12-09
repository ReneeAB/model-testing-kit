# Model Launch Test Kit

A small Python toolkit that runs launch-style checks on LLMs through OpenRouter and compares models on latency, token usage, cost and how their responses finish. I built it to practise the checks used before a model or provider goes live, using models that are already available on OpenRouter.

Models compared so far:

- `nvidia/nemotron-3.5-lightning:free` (free, reasoning model)
- `mistralai/mistral-nemo` (paid, about 7.2e-07 USD per call)

## What it checks

Each check is its own script:

1. `launch_check.py` sends a basic chat completion and checks that the request succeeded, the response names the model I asked for, there is content, the response finished normally (`finish_reason`), prompt and completion tokens add up to the total, and it records latency and cost.
2. `json_check.py` turns on JSON mode (`response_format`) and checks that the content is valid JSON.
3. `tool_check.py` sends a `get_weather` tool and prints the tool name and arguments the model returns, for manual review.
4. `error_check.py` sends deliberately broken requests (wrong API key, no API key, unknown model, empty messages) and expects a 4xx status with an `error` field.

`run_all.sh` runs the four checks and saves a dated report (`report_DD-MM-YYYY_HH-MM`). Reports are not committed.

## How to run it

You need Python 3 and an OpenRouter API key.

```bash
git clone <repo-url>
cd model-launch-kit
python3 -m venv .venv
source .venv/bin/activate
pip install requests python-dotenv
```

Create a `.env` file containing one line:

```
OPENROUTER_API_KEY=your_key_here
```

Then run:

```bash
bash run_all.sh
```

## Findings

- **Latency varies a lot.** In one run, Nemotron took 4.63 s and Mistral Nemo 0.38 s. These are single samples, not benchmarks.
- **Reasoning models can spend every token thinking.** With `max_tokens` set to 50, Nemotron returned `"content": null` and `"finish_reason": "length"`. The usage (trimmed) shows all 50 completion tokens went on reasoning:

```json
"usage": {
  "prompt_tokens": 29,
  "completion_tokens": 50,
  "total_tokens": 79,
  "completion_tokens_details": {
    "reasoning_tokens": 50
  }
}
```

  Raising `max_tokens` from 50 to 500 fixed it.
- **Free models are rate-limited.** `google/gemma-4-31b-it:free` and `liquid/lfm-3-1.7b:free` kept returning 429 (temporarily rate-limited upstream), so I could not check their answers and replaced them.
- **Rolling aliases can change without notice.** Model names starting with `~` can change behaviour, so I use fixed model IDs.
- **Errors are consistent.** Auth problems return 401 and bad requests (including an unknown model) return 400, always with an `error` field. The `/models/count` endpoint accepted an invalid token because authentication is optional there.

## Known limits

- `tool_check.py` prints the tool name and arguments but does not assert them yet.
- The runner prints "ran" even when a script fails.
- Latency is a single sample per model.
- The JSON check uses a tiny prompt and only checks that the JSON is valid, not that it has the right keys.

## Next steps

- Use one prompt with a checkable answer across all models, and assert on it.
- Repeat each call several times and report the median latency.
- Add real assertions to `tool_check.py` (tool name `get_weather`, city Paris).
- Make the runner detect failing scripts.
- Pin a provider with the `provider` request field (`"only": [...]`) to compare providers for the same model.
- Add a Promptfoo eval to compare models' answers.
- Add a one-page launch checklist and sample release notes.
- Try `google/gemma-4-31b-it:free` again with my own Google key (BYOK, "bring your own key").
