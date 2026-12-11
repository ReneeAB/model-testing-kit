
# Model Test Kit

A small Python toolkit that checks LLMs on OpenRouter and compares models on latency, token usage, cost and how their responses finish. It was built to practise the checks run a model or provider before I decide which model to use for a specific task.

Models compared so far:

- `nvidia/nemotron-3.5-lightning:free` (free, reasoning model)
- `mistralai/mistral-nemo` (paid, about 7.2e-07 USD per call)

## What it checks

Each check is its own script:

1. `models_check.py` sends a basic chat completion and checks that the request succeeded, the response names the model used, its content, the response finished normally (`finish_reason`), latency and cost.
2. `json_check.py` checks that the content is valid JSON.
3. `tool_check.py` sends a `get_weather` tool and prints the tool name and arguments the model returns, for manual review.
4. `error_check.py` sends deliberately broken requests (wrong API key, no API key, unknown model, empty messages) and expects a 4xx status with an `error` field.

`run_all.sh` runs the four checks and saves a dated report (`report_DD-MM-YYYY_HH-MM`).

## How to run it

Use Python 3 and an OpenRouter API key and Node.js for Promptfoo

```bash
git clone <repo-url>
cd model-testing-kit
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

Run the provider comparison:

```bash
python3 provider_check.py

Run the Promptfoo eval ( 5 runs per model) and open the results in the browser:

```bash
npx promptfoo@latest eval -c evals/promptfooconfig.yaml --no-cache --repeat 5
npx promptfoo@latest view
```

## Results
### Promptfoo eval (4 models, 5 runs each)

Prompt: a train leaves Manchester Piccadilly at 09:40 and arrives at Oxenholme Lake District at 10:58; how long is the journey in minutes, in one short sentence. Assertions: the last line of the output contains `78`, latency under 10 s, cost under 0.001 USD.

| Model | Runs passing all checks | Notes |
|---|---|---|
| `nvidia/nemotron-3.5-lightning:free` | 4/5 | Correct every time; one run took 11.0 s, over the 10 s latency gate |
| `mistralai/mistral-nemo` | 5/5 | |
| `anthropic/claude-haiku-5.5` | 5/5 | |
| `openai/gpt-4o` | 5/5 | About $0.0002 to $0.0003 per call |

**Promptfoo tests** the initial rompt: **"A train leaves Manchester Piccadilly at 09:40 and arrives at Oxenholme Lake District at 10:58. How long is the journey in minutes? Reply with the number first, then one short sentence."** 
On the first run, Nemotron passed, however, the answer was included in the reasoning and the entire max_tokens were spent in the reasoning. MistralAI failed because the output number was different from the expected number. I changed the expected number assertion to make sure 78 is on the very last sentence (I want the expected number to be in the output, not in the reasoning) and because the run used 761 tokens for completion for Nemotron and 15 for MistralAI, I changed the max_tokens from 500 to 3,000. I rerun the script with no cache option activated and this time, both failed. MistrAI failed for the same reason and Nemotron fails because the latency assertion didn't pass. It took the model 11.3 s which is over the 10 s set (MistralAI took 855 ms), the expected number and the price assertion passed. This time, the reasoning was unbelievably long compare to the previous run.
In the end Nemotron answers correctly each time, but the reasoning token used is between 644-1312 (the range probably changes with different run) which possibly modify the latency's length. MistralAI is a fast model but it produces a wrong answer. User experience is reduced with reasoning model epecially with longer latency and max_tokens rapidly decreasing and used for reasoning for a simple prompt. For a free model, it's fine, but for a paid model, the user experience will worsen. 

- Later I added more models to compare them:
  - `nvidia/nemotron-3.5-lightning:free` (free, reasoning model)
  - `mistralai/mistral-nemo` (paid, about 7.2e-07 USD per call)
  - `anthropic/claude-haiku-5.5` (paid, $0.00)
  - `openai/gpt-4o` (paid, $0.0003)
On the third run nemotron fail (output amd latency assertions failed and the cost assertion passed) because most of the max_tokens (3000) were use for reasoning. So far we increased max_tokens from 656, 1321 to 3000 and it still fails.
Test results are the same for mistralai (output failed, cost and latency assertions pass).
Tests pass for claude-haiku-5.5 and gpt-4o.
Because Nemotron spent most of its reasoning token on thinking how to build the sentence without repeating 78 before and in the sentence. I decided to modify the prompt and state in the prompt to include the answer in one sentence, changing the prompt to "A train leaves Manchester Piccadilly at 09:40 and arrives at Oxenholme Lake District at 10:58. How long is the journey in minutes? Answer in one short sentence." 
I also decided to repeat run 5 times for each models.
As a result: Only `/nemotron-3.5-lightning:free` failed 4/5, reason of failure: Latency 11017ms was greater than threshold 10000m.
`mistral-nemo`, `claude-haiku-5.5` and `gpt-4o` passed 5/5.
The prompt wording changed `mistral-nemo` correctness (before, the answer was 118 instead of 78) and now it's right 5/5.

What I hav noticed:
 - **Reasoning length is unpredictable.** On the same prompt and settings, Nemotron used about 656, 1,324 and 3,000 reasoning tokens in three runs, taking up to 29.3 s with no final answer. One latency sample is not a benchmark.
- **Prompt wording changed correctness.** `mistralai/mistral-nemo` answered 118 (wrong answer) three times when asked to "reply with the number first, then one short sentence", and was correct 5/5 with a simpler prompt stating "answer in one short sentence". The same instruction also made Nemotron deliberate how to reply without repeating the answer sveral times for thousands of tokens.



### Provider comparison (`mistralai/mistral-nemo`, 5 runs per endpoint)

| Endpoint | Served by | Correct | Median latency | Range | Median cost per call (USD) |
|---|---|---|---|---|---|
| `io-net/fp8` | Io Net | 4/5 | 0.91 s | 0.82 - 3.13 s | 8.5e-07 |
| `deepinfra/fp8` | DeepInfra | 5/5 | 0.72 s | 0.40 - 1.46 s | 1.66e-06 |
| `deepinfra/fp8/flex` | DeepInfra | 4/5 | 1.08 s | 0.68 - 2.02 s | 1.33e-06 |
| `nextbit/int4` | NextBit | 5/5 | 0.39 s | 0.29 - 0.41 s | 1.71e-06 |
| `parasail/fp8` | none | 0/5 | - | - | five 429 errors |


## Findings

- **Free models are rate-limited.** `google/gemma-4-31b-it:free` and `liquid/lfm-3-1.7b:free` kept returning 429 and were replaced by other models.
- **Latency varies a lot.** In one run, Nemotron took 4.63 seconds and Mistral Nemo 0.38 seconds. These are single samples
- **Reasoning models can spend every token thinking.** With `max_tokens` set to 50, Nemotron returned `"content": null` and `"finish_reason": "length"`. The usage shows all 50 completion tokens went on reasoning:
- **Selecting a provider works, and the response says who served it.** With `"provider": {"only": ["deepinfra/fp8"], "allow_fallbacks": false}`
- **Providers differ for the same model.** 
- **A paid endpoint can refuse every request.** All 5 calls pinned to `parasail/fp8` returned 429. The error body said the model was rate-limited upstream.
- **Reasoning models can spend the whole budget thinking.** With `max_tokens` at 50, Nemotron returned `"content": null` and `"finish_reason": "length"`, with all 50 completion tokens spent on reasoning. Raising it to 500 was still not enough for a one-line question.

 

## Known limits

- `tool_check.py` prints the tool name and arguments but does not assert them yet.
- The run_all.sh script would fail silently if an error happens.
- The json_check uses a tiny prompt and only checks that the JSON is valid, not that it has the right keys.
- `provider_check.py` and the Promptfoo eval are not part of `run_all.sh` yet.
- All comparisons use one simple prompt and 5 runs per model or endpoint.

## Next steps

- Add real assertions to `tool_check.py`.
- Make `run_all.sh` detect failing scripts.
- Add the provider comparison and Promptfoo eval to the `run_all.sh`.
- Retry `parasail/fp8` later, and try `google/gemma-4-31b-it:free` with my own Google key (BYOK, "bring your own key").
