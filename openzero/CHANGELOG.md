# Changelog

## 7.6.2

- Fit 3, Ollama and BitNet take Linux cgroup v2 CPU quotas into account alongside CPU affinity. A 1.5 CPU quota permits up to two workers, with the operating system enforcing the time budget. Explicit smaller requests still apply.
- Adding optional BitNet support during an upgrade now keeps your selected model. The installer tests cover a saved Fit 3 selection, including upgrades initiated by an older updater.
- Run `python fit3_server.py --plan --cpu` in the node folder to inspect the effective worker limit and batch settings without downloading weights.

## 7.6.1

- Plan local Ollama, BitNet and Fit 3 workers from the CPUs available to OpenZero. A two-CPU process on a larger host now limits even an explicit request for eight workers to two. The plan is reevaluated on every launch or request.
- Show the detected CPU limit with `python fit3_server.py --plan --cpu`. The included ZMath Code 0.1.14 module runs without a separate compiler.

## 7.6.0

- Preview local Fit 3 CPU threads and prompt batches with `python fit3_server.py --plan --cpu` before loading any weights. Use `--threads N` to request a smaller CPU budget.
- Keep complete local exchanges and skip incomplete older replies. ZMath now plans engine threads, memory tiers, context and prompt batches, using the checked-in Python runtime.

## 7.5.1

- Keep system instructions and the latest request intact in local Ollama chat. When space runs low, omit whole older exchanges and report the count. If the current request itself is too large, ask for a shorter one.
- Keep a caller's smaller positive reply limit and return measured token use and the finish reason when available. Add uploaded text once.
- Restore the Voice skill in packaged nodes. Check the full catalog after extracting a release and continue to exclude recordings.

## 7.5.0 - 2026-12-28

- Run local reply budgets with a bundled Python module generated from ZMath Code. Fit 3 measures the prompt on the selected local server and uses the available slot before requesting one answer.
- Check all 1,024 signed input and weight products offline with `python3 fit3_server.py --check-v14`. Use `--probe` to ask a running local model one test question. Both commands still accept an external ZMath compiler path.
- Report the active Fit 3 slot limit separately from Ollama settings. Keep the existing model choice and all chat roles when the prompt is too long.

## 7.4.0 - 2026-12-28

- Use SpectraMind Q ZChip Fit 3 as the default large model with a dedicated local llama.cpp server. The large profile skips Ollama setup and automatic weight downloads.
- Check the GGUF byte count, header and digest before launch. Check the loopback alias before sending a prompt. Preserve native text roles on the chat API.
- Report an offline large model in the panel and doctor without silently swapping engines. Updates preserve existing pins, including small models.
- Avoid starting Ollama for Fit 3 on service startup. Runtime repair now needs an explicit opt-in to download fallback models. A standard fresh install still downloads Ministral unless you request `--skip-model`.
- Run a separate ZMath Code signed V14 interoperability check with 1,024 simulated products.

## 7.3.1 - 2026-10-23

- Serve the required Socket.IO browser client from the node, retaining pinned
  upstream bytes, MIT license and verified npm integrity provenance.
- Choose local computation on fresh nodes and preserve explicit existing modes.
- Share exact model-route selection between CLI and panel. Local Llama, Qwen,
  GPT-family and namespaced Ollama aliases no longer imply cloud transmission.
- Honor disabled automatic runtime repair and report repair/cooldown state
  accurately instead of always claiming a repair started.
- Add a read-only node configuration report and owner-authorized API endpoint.
- Add an isolated actual production-entry boot check with HTTP disabled,
  local asset serving, owner authorization and Socket.IO handshake checks.
- Update ZERO ONE's separate hosted privacy notice for 8.5 provider profiles.

## 7.1.0 - 2026-07-31

- Added canonical 7.1.0 version migration for fresh installs and upgrades.
- Raised the bounded Ultra root-run worker ceiling to 16 while retaining
  serialized local-model inference.
- Added Brave installation from Brave's official Linux installer for desktop
  setups, plus explicit `--brave` and `--no-brave` controls.
- Kept Tab Pilot consent boundaries, managed policy, scoped tokens, and signed
  automatic extension updates.

## 2026-07-27

- Documented `openzerogemma:latest` and the public Zero-Gemma4-E4B-OpenZero GGUF release.
- Added the OpenZero Tab Pilot Manifest V3 extension for explicitly granted Brave tabs.
- Added per-tab and per-origin consent, visible stop/revoke controls, bounded action schemas, and confirmation gates for consequential actions and personal-data entry.
- Added a checksum-verifying Windows setup helper plus a public extension download and setup page.

## 2026-07-12

- Added authenticated OpenAI-compatible local model discovery at `GET /v1/models`.
- Restricted API-key rotation to direct loopback administrator requests.
- Documented the model discovery and local-only key-management contract.

## 2026-07-04

- Added professional public README and documentation suite.
- Added explicit open-core / premium-extension boundary documentation.
- Added security policy and contribution guide.
- Updated `.env.example` to match current configuration surface.
- Added Z-Spark draft-verify runtime for CPU-first draft, confidence gate, and target verification.
- Added OpenAI-compatible API metadata for `openzero_spark` requests from ZeroThink or other clients.
- Expanded the GitHub landing page with install, download, release, capability, API, ZeroThink bridge, Moltbot, Voicebox, BitNet, and offline release sections.
- Added the OpenZero 5.4 terminal-style screenshot to the public GitHub homepage.

## 2026-07-03

- Added CPU runtime tuning controls.
- Added Super Panel CPU profile selection.
- Applied CPU profile to local chat, BitNet, and OpenAI-compatible `/v1` route.
- Added optional Voicebox voice backend.
- Added Voicebox health/profile endpoints.
- Updated OpenZero release zip and live checksum.
