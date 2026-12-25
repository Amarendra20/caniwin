# CanIWin

An agent that reads contest pages and says if a given person can win the cash. It runs on a 2B open weight model on a CPU. Every run is traced with Sentry Agent Tracing.

[Watch the demo](https://github.com/Amarendra20/caniwin/blob/main/demo.mp4)

## Result

22 cases, run twice for each version. Same model, same prompt. Only the tools changed.

| Version | Change | Correct | Opened the rules | Rejected tool calls |
|---|---|---|---|---|
| v1 | none | 13 of 44 | 8 of 44 | 0 |
| v2 | verdict needs an exact quote from the rules page | 37 of 44 | 44 of 44 | 28 |
| v3 | verdict needs a rule number instead | 40 of 44 | 44 of 44 | 0 |

## Run it

1. Build [llama.cpp](https://github.com/ggml-org/llama.cpp) and download `Qwen3.5-2B-Q4_K_M.gguf` from [unsloth/Qwen3.5-2B-GGUF](https://huggingface.co/unsloth/Qwen3.5-2B-GGUF).
2. Start the model: `llama-server -m Qwen3.5-2B-Q4_K_M.gguf --jinja -c 8192 --port 8080`
3. Install: `pip install -r requirements.txt`
4. Set your key: `export SENTRY_DSN=your-own-dsn`
5. Run a version: `python agent.py --version v3 --repeats 2 --out v3.jsonl`
6. Print the scores: `python report.py v3.jsonl`

`results/` holds the raw output of the runs in the table.

## Limits

The contest pages are short paraphrases of real pages read on 24 December 2026. Rules change, so check the official page before you enter. The two people are invented. The fixes were tuned on the same 22 cases, so expect a lower score on new ones.

MIT license.
