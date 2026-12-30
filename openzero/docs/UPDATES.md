# OpenZero Updates

## OpenZero 7.6.2

- Fit 3, Ollama and BitNet take Linux cgroup v2 CPU quotas into account alongside CPU affinity. A 1.5 CPU quota permits up to two workers, with the operating system enforcing the time budget. Explicit smaller requests still apply.
- Adding optional BitNet support during an upgrade now keeps your selected model. The installer tests cover a saved Fit 3 selection, including upgrades initiated by an older updater.
- Run `python fit3_server.py --plan --cpu` in the node folder to inspect the effective worker limit and batch settings without downloading weights.

## OpenZero 7.6.1

- Preview local Fit 3 CPU threads and prompt batches with `python fit3_server.py --plan --cpu` before loading any weights. Use `--threads N` to request a smaller CPU budget.
- Keep complete local exchanges and skip incomplete older replies. ZMath now plans engine threads, memory tiers, context and prompt batches, using the checked-in Python runtime.

## OpenZero 7.5.1

For long local chats, the Ollama prompt keeps complete recent exchanges and the full system instructions. The API reports omitted messages and respects small answer limits. See [Chat completions](API.md) for the limits.

If the skill menu failed to load after an update, this package restores the missing Voice documents. Run the following command in the extracted node folder to check all seven skills without starting a server or opening the microphone.

~~~bash
python3 -B skills/validate_catalog.py
~~~

## OpenZero 7.5.0

Run [the V14 check](FIT3.md#optional-signed-v14-check) without a compiler. The same bundled ZMath module calculates reply limits for local tasks. Fit 3 checks the space left after counting the prompt on your local server. Saved choices, loopback settings and model files stay in place during an upgrade.

## OpenZero 7.4.0

- On a new Linux node, choose `--large` to use [SpectraMind Q ZChip Fit 3](FIT3.md) with a dedicated local llama.cpp server. Supply the separate 30.13 GB file yourself. The standard profile still uses Ministral.
- Existing nodes keep their selected model. The watchdog checks Fit 3 without trying to start Ollama, and runtime repair leaves fallback downloads off unless you enable them.
- Run a [local V14 check](FIT3.md#optional-signed-v14-check) with ZMath Code 0.1.9. A separate optional prompt tests a running server.

Follow the [installation and update guide](INSTALL.md) after the release assets are published.

## OpenZero 7.3 — independent nodes

- No required owner main node; empty remote Hive default and loopback panel.
- Exact retired owner defaults migrate without replacing custom endpoints.
- GitHub release assets and checksums replace retired hosted downloads.
- Tab Pilot 0.3.1 ZIP helpers preserve explicit browser approval; no owner CRX updater.
- Existing improvement and training workbenches remain available locally.

See [DECENTRALISED.md](DECENTRALISED.md) and [INSTALL.md](INSTALL.md).


## OpenZero 7.1

- Reports one canonical `7.1.0` runtime version after both fresh installs and
  in-place updates.
- Raises the bounded root-run worker ceiling to 16; local model inference
  remains serialized to avoid duplicate model loads.
- Desktop installs can install Brave from Brave's official Linux installer and
  then configure the signed Tab Pilot extension and its automatic update feed.

Public-safe changelog for user-visible OpenZero changes. This file avoids API keys, private server paths, internal deployment notes, customer data, live logs, private Hive internals, and attacker-useful security detail.

## 2026-07-04 - Public Docs And Runtime Visibility

### Added

- Added the ZeroMint OS v1.0 download guide, verified SHA256 checksums, torrent metadata, and a GitHub Release with three split ISO assets so the large ISO is discoverable from GitHub without committing a multi-gigabyte binary to the repository.
- Expanded the root GitHub README so visitors can see the real OpenZero capability surface from the repository front page.
- Added stronger documentation links for install, downloads, releases, CPU runtime, API, architecture, ZeroThink bridge, Z-Spark, Voicebox, security model, configuration, troubleshooting, and roadmap.
- Added Z-Spark documentation for OpenZero's custom CPU-first draft/verify lane.
- Added optional Voicebox documentation for users who install a local Voicebox service separately.
- Added clearer release-discovery guidance so users know where to download source, install scripts, update scripts, and offline bundles.

### Changed

- Public OpenZero presentation now focuses on local AI node ownership, Super Panel, OpenAI-compatible API keys, CPU-first operation, Moltbot, offline bundles, ZeroThink bridge, Z-Spark, Voicebox, and security boundaries.
- Public crypto/token wording was removed from OpenZero-facing pages and docs so new users see the AI node product clearly.
- ZeroThink bridge language now explains the intended ladder: limited shared gateway trial where enabled, then user-owned OpenZero node keys for sustained compute.
- Model guidance now keeps the current local model file boundary visible: stay under 15 GB unless the operator knows the hardware can handle more.

### Security And Privacy Notes

- ZeroThink should not trust arbitrary browser-supplied OpenZero upstream URLs.
- Public docs should not include raw keys, secrets, customer material, private server paths, runtime logs, database credentials, local vaults, or private implementation notes.
- OpenZero admin surfaces should be treated like operator tools and protected before any public exposure.

## 2026-07-03 - Voice And CPU Runtime

- Added optional Voicebox integration direction.
- Added CPU runtime tuning documentation and clearer guidance for RAM/CPU-aware local model choices.
- Improved OpenZero docs around Super Panel, local model policy, API keys, and ZeroThink bridge positioning.

## 2026-07-02 - Public Landing Page Polish

- Improved the public OpenZero site and GitHub-oriented language.
- Clarified OpenZero as a local-first AI node rather than only a chatbot.
- Improved discovery paths into the manual, docs, source, and TalkToAI ecosystem pages.

## Earlier 2026 - Foundation Work

- Built the public OpenZero release direction around local AI, Ollama model routing, Super Panel operation, OpenAI-compatible API keys, Moltbot/browser tooling, Hive boundary concepts, offline bundle paths, and integration with ZeroThink.
