# Configuration Reference

OpenZero reads configuration from `.env`, with defaults defined in `brain/openzero_config.py`.

Never commit real `.env` files.

## Runtime

| Key | Default | Purpose |
| --- | --- | --- |
| `OPENZERO_VERSION` | `7.6.1` | Version label. |
| `OPENZERO_DOMAIN` | `http://127.0.0.1:1024` | Local panel reference; no remote service dependency. |
| `SERVER_PORT` | `1024` | Panel/API port when configured. |
| `ACTIVE_MODEL` | `hf.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF:Q5_K_M` | Verified local runtime default. |
| `LOCAL_ENGINE` | `ollama` | Local engine selector. |
| `OPENZERO_REPAIR_PULL_MODELS` | `false` | Allow the runtime doctor to pull fallback Ollama models only when explicitly enabled. Fit 3 always requires a separate file. |
| `OPENZERO_FIT3_PORT` | empty | Dedicated loopback llama.cpp port. A fresh `--large` install uses `18185`, `ACTIVE_MODEL=spectramind-q` and `LOCAL_ENGINE=llama.cpp`. See [Fit 3](FIT3.md). |
| `COMP_MODE` | `local` | Fresh-node computation mode. Explicit existing cloud/hybrid choices are preserved. |

Local mode keeps model requests on the local runtime. Hybrid mode uses a cloud
route only for an explicitly named supported cloud model; local names such as
`llama3:8b`, `qwen2.5:7b` and `hf.co/owner/model:quant` remain local. Cloud mode
is an operator choice. A saved API key alone never selects a cloud route.

`OLLAMA_AUTO_REPAIR_ENABLED=false` prevents automatic model-error repair jobs
from starting. Explicit administrator repair commands remain available. A repair
can look for an installed model without downloading one. If you want the doctor
to download fallback Ollama models, set `OPENZERO_REPAIR_PULL_MODELS=true`.
The standard installer still downloads a model unless you pass `--skip-model` or `--large`.

Run `python node_status.py` from the runtime directory for a read-only,
network-free configuration report. The owner-authorized endpoint
`GET /api/node/independence` returns the same summary without keys, prompts or
endpoint values. It reports configuration; it does not claim that a model is
installed or prove the absence of all operating-system network traffic.

## Autonomous Runs

| Key | Default | Purpose |
| --- | --- | --- |
| `OPENZERO_AUTONOMY_PROFILE` | `standard` | Default run profile. `ultra` doubles skill budgets inside the unchanged hard caps and safety policy. |
| `OPENZERO_AUTONOMOUS_MAX_WORKERS` | `2` | Concurrent root-run workers, clamped from 1 to 16. Ultra defaults to 16 when the value is absent. Local model inference is always serialized. |

The profile is immutable after a run is created. Neither profile permits a
model to create child runs or bypass tool permissions and confirmations.
Because server-side Moltbot currently owns one browser page, browser-tagged runs
are serialized for their full workflow. Other workers can still coordinate
non-browser tools concurrently. The browser lane is bound to one run ID and is
held briefly across a fresh-confirmation pause so approval can consume the
exact inspected action. It is released when that confirmation window expires,
or when the run completes, errors, stops, or is revoked.

## CPU

| Key | Default |
| --- | --- |
| `OPENZERO_CPU_PROFILE` | `balanced` |
| `OPENZERO_OLLAMA_THREADS` | `0` |
| `OPENZERO_OLLAMA_NUM_BATCH` | `512` |
| `OPENZERO_OLLAMA_KEEP_ALIVE` | `10m` |
| `OPENZERO_OLLAMA_CONTEXT_WINDOW` | `0` |
| `BITNET_THREADS` | `0` |

Local Ollama and BitNet plans use the same CPU limit as the Fit 3 launcher. OpenZero uses the smallest positive count available from the machine, the Python process and the OS affinity mask, with one worker if all probes fail. A positive worker request stays within that limit. For example, requesting eight threads with a two-CPU affinity mask gives two workers. The plan has no effect on the OS mask and does not infer container time quotas.

`OPENZERO_OLLAMA_CONTEXT_WINDOW=0` uses the hardware-derived context window.
Set an explicit value such as `4096` when a smaller local prompt budget improves
latency; values are clamped from 2048 to 32768.

## Z-Spark Draft-Verify

| Key | Default | Purpose |
| --- | --- | --- |
| `OPENZERO_SPARK_MODE` | `auto` | `off`, `auto`, or `force` for the custom DSpark-inspired draft-verify lane. |
| `OPENZERO_SPARK_DRAFT_MODEL` | `qwen2.5:0.5b` | Small Ollama model used to draft before target verification. |
| `OPENZERO_SPARK_CONFIDENCE_THRESHOLD` | `0.58` | Confidence gate used by the prefix scheduler. |
| `OPENZERO_SPARK_MAX_DRAFT_TOKENS` | `384` | Maximum draft size before target verification. |
| `OPENZERO_SPARK_SHOW_TRACE` | `false` | Adds a short visible trace to local panel replies when enabled. |

## API Bridge

| Key | Default | Purpose |
| --- | --- | --- |
| `OPENZERO_API_ENABLED` | `false` | Enables local OpenAI-compatible API key route. |
| `OPENZERO_API_KEY_HASH` | blank | Hash of generated key. |
| `OPENZERO_API_KEY_HINT` | blank | Safe hint shown in UI. |

## Voice

| Key | Default |
| --- | --- |
| `VOICE_ENABLED` | `false` |
| `VOICE_AUTO_LISTEN` | `false` |
| `VOICE_STT_MODEL` | `base` |
| `VOICE_TTS_ENABLED` | `false` |
| `VOICE_TTS_BACKEND` | `piper` |
| `VOICE_TTS_VOICE` | `en_GB-alan-medium` |
| `VOICE_OUTPUT_DIR` | `voice` |

## Voicebox

| Key | Default |
| --- | --- |
| `VOICEBOX_ENABLED` | `false` |
| `VOICEBOX_URL` | `http://127.0.0.1:17493` |
| `VOICEBOX_PROFILE` | blank |
| `VOICEBOX_ENGINE` | `auto` |
| `VOICEBOX_LANGUAGE` | `en` |
| `VOICEBOX_PERSONALITY` | `false` |
| `VOICEBOX_FALLBACK_PIPER` | `true` |
| `VOICEBOX_TIMEOUT_SECONDS` | `180` |

## Hive

| Key | Default |
| --- | --- |
| `HIVE_MIND_ENABLED` | `false` |
| `OPENZERO_HIVE_URL` | blank |
| `OPENZERO_HIVE_MODE` | `local` |
| `OPENZERO_HIVE_SHARE_MODE` | `manual` |
| `OPENZERO_HIVE_REMOTE_LOOKUP_ENABLED` | `false` |
| `OPENZERO_HIVE_BLOCK_RISKY_CONTENT` | `true` |

## Provider Keys

| Key | Purpose |
| --- | --- |
| `GROQ_API_KEY` | Optional Groq cloud route. |
| `SERPER_API_KEY` | Optional web search route. |
| `TELEGRAM_BOT_TOKEN` | Optional Telegram integration. |

Keep these empty unless you intentionally use the feature.
