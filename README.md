# OpenZero 7.6.2 — independent, self-hosted AI nodes

[Static project home](https://researchforumonline.github.io/OpenZero/) · [Download 7.6.2](https://github.com/ResearchForumOnline/OpenZero/releases/tag/v7.6.2) · [Preserved ZMath app](https://researchforumonline.github.io/ZMath/)

The project home is free static hosting. It is not an inference server or a required node; your runtime operates independently after setup.

OpenZero combines local model chat, a browser workspace, an OpenAI-compatible
API, durable automation runs, local knowledge and learning, source-improvement
candidates, and optional adapter training. Your node runs on your own Linux
machine or server. **There is no required TalkToAI server, central registration,
main node, or company-hosted database.**

[Source](https://github.com/ResearchForumOnline/OpenZero) ·
[Releases](https://github.com/ResearchForumOnline/OpenZero/releases) ·
[Install guide](openzero/docs/INSTALL.md) ·
[Workbench](openzero/docs/WORKBENCH.md) ·
[Node independence](openzero/docs/DECENTRALISED.md)

[Reviewed training-data catalog](https://github.com/ResearchForumOnline/research-datasets) · [23 October dataset release](https://github.com/ResearchForumOnline/research-datasets/releases/tag/datasets-2026.10.23). Original curricula and reviewed licensed mixtures are optional downloads with scoped licenses, provenance and checksums. The [AI dataset notes](https://github.com/ResearchForumOnline/research-datasets/blob/main/AI_DATASETS.md) explain overlapping variants, held-out boundaries and known quality limits. These datasets do not change runtime weights or start a training job; the original October pilot remains preparation from a canceled experiment.

[Historical custom model archive mirror](models/archive-mirror-20261023/README.md): the exact Gemma and Qwen ZIPs have pinned source/model hashes, preserved OpenZero Community Source license terms, base-model notices, and a Python helper that reconstructs and verifies archives without extracting or executing them. These historical weights were trained on the earlier 2033-row mixture; they have not been retrained on the separately reviewed 1921-row dataset subset. Read the model card for provenance and privacy-review limits.

## Large local model in 7.6

Before loading a model, run `python fit3_server.py --plan --cpu` from the
node folder. To compare a smaller CPU budget, add `--threads 2`. The plan
uses the same ZMath settings as `--serve` and leaves your files unchanged.
See [Fit 3](openzero/docs/FIT3.md) for details.

**SpectraMind Q ZChip · Fit 3** is the default for new large local nodes. Use `--large` with the verified installer, then follow the [Fit 3 server guide](openzero/docs/FIT3.md). The model is a separate 30.13 GB file. The installer never downloads it. The standard install keeps the smaller Ministral model and upgrades preserve saved choices.

The panel and API check the exact local alias `spectramind-q` before offering it. Fit 3 measures each prompt on your local server. The [bundled ZMath program](openzero/examples/openzero.zm) limits each reply to the available space and sets local chat, browser and terminal reply budgets. If the server stops, the node reports the problem and keeps the saved selection.

Run `python3 openzero/fit3_server.py --check-v14` for an offline check of 1,024 signed V14 products. The check works without a compiler, server or model. The [external compiler example](openzero/examples/zchip_check.zm) remains available for an independent comparison.

## Earlier changes in 7.3

The 23 October source update fixes CLI model-family names accidentally choosing
cloud routing, makes fresh installs choose local computation, and makes
automatic runtime repair honor its disable setting. A new `node_status.py` and
owner-authorized `/api/node/independence` report configured model routing and
optional dependencies without contacting a service or exposing secrets. See
[node independence](openzero/docs/DECENTRALISED.md) for the exact boundaries.
The workspace also serves its required Socket.IO browser client locally, with
the original upstream MIT license and verified npm integrity provenance, so
loading the local panel no longer depends on a third-party CDN.

- Fresh installations use a local endpoint, an empty remote Hive endpoint,
  local mode, and sharing disabled.
- Upgrades remove exact retired owner-service defaults, preserving explicit
  user-owned endpoints and existing private state.
- Installers, checksums and runtime ZIPs come from versioned GitHub release
  assets. Mirrors can be operator-selected; GitHub is a distribution host,
  not an inference or federation coordinator.
- Tab Pilot 0.3.1 is distributed as a verified GitHub ZIP. Linux and Windows
  helpers prepare it for explicit **Load unpacked** approval, without forcing
  a browser policy or depending on an owner-hosted extension update service.
- The 7.2 improvement workspace remains: editable candidates, diffs, recorded
  checks, digest-bound apply and rollback; small adapter fixtures and optional
  local PEFT training do not automatically replace inference weights.

## Run your own AI machine

| Capability | Local implementation |
| --- | --- |
| Chat and models | Large local Fit 3 via llama.cpp, standard Ministral 8B via Ollama, Gemma fallback, CPU profiles |
| Coding and tools | Files, bounded commands, archives, web reading, configured search, SSH tools |
| Durable runs | Checkpoints, budgets, stop/revoke, restart recovery, exact-action confirmations |
| API | Local OpenAI-compatible `/v1/chat/completions` with hashed machine keys |
| Browser control | Optional per-tab Tab Pilot grants and visible approval/stop controls |
| Knowledge | Local learning and operator-selected sharing; no mandatory remote catalogue |
| Source improvement | Separate source candidates, checks, reviewed apply and rollback |
| Training | Synthetic CPU fixture and optional LoRA/PEFT jobs with held-out evaluation |
| Voice | Optional local Piper/Voicebox; optional transcription dependencies |
| Offline operation | Bundle code, dependencies and models before disconnecting |

Models and software dependencies require downloads during online installation.
Optional web search, cloud APIs, remote models and operator-selected federation
need their respective external services. Local inference is not distributed
training, peer-to-peer GPU pooling or a guarantee of AGI.

## Install with checksum verification

On a Linux machine you administer, review the script before running:

```bash
mkdir -p openzero-bootstrap && cd openzero-bootstrap &&
curl -fL https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.6.2/install.sh -o install.sh &&
curl -fL https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.6.2/install.sh.sha256 -o install.sh.sha256 &&
sha256sum -c install.sh.sha256 && less install.sh
```

After successful verification and review, run `bash install.sh --desktop`. For a large node, append `--large` and follow the [Fit 3 guide](openzero/docs/FIT3.md).

For a headless node use `--server --no-tab-pilot`; `--skip-model` avoids the
large default-model download. The runtime archive is separately verified before
unpacking. A checksum detects corrupt/mismatched assets; it is not a detached
publisher signature. The default runtime and extension assets are pinned to
v7.6.2 so newer release assets cannot silently change this installer.

Open the panel at **http://localhost:1024**. Keep it on loopback, or access your
own remote node through an SSH tunnel/VPN. Never put private tokens into GitHub.

For a pre-7.3 installation, use the verified installer above with `--dir` set
to its existing path. This replaces the updater that previously depended on
the retired owner host. Once updated, use the local updater:

```bash
cd ~/openzero
bash update.sh --server --no-tab-pilot
```

The updater retrieves the latest installer and its checksum from GitHub.
`OPENZERO_INSTALLER_BASE_URL` selects your own installer mirror;
`OPENZERO_RELEASE_BASE_URL` selects your own runtime/extension asset mirror.
The mirror must provide the same filenames and matching checksum files.
For source development, clone this repository, create a Python virtual
environment, install `openzero/requirements.txt`, and run `openzero/run_brain.sh`.

## Browser extension

[Tab Pilot source and setup](browser-extension/README.md) ·
[Verified ZIP](https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.6.2/OpenZero-Tab-Pilot-v0.3.1.zip) ·
[ZIP checksum](https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.6.2/OpenZero-Tab-Pilot-v0.3.1.zip.sha256) ·
[Windows helper](openzero/install-tab-pilot.ps1) ·
[Linux helper](openzero/install-tab-pilot.sh)

The extension plans through your own loopback node; a remote node needs your
own SSH tunnel. Generate a scoped token in the local panel and enter it in
extension Options. Browser approval remains required. Existing managed installs
are not automatically uninstalled; their old policy should be removed by their
administrator before moving to the unpacked package.

## Models and research

The standard Ollama choice is
[OpenZero Ministral3 8B Runtime Agent](https://huggingface.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF)
through Ollama as
`hf.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF:Q5_K_M`.
It uses unchanged upstream weights with an OpenZero runtime template.
[Gemma — Compatibility fallback](https://huggingface.co/shafire/Zero-Gemma4-E4B-OpenZero-GGUF),
[model guide](openzero/docs/MODELS.md),
[research archive](https://github.com/ResearchForumOnline/research), and
[Agentic GGUF collection](https://huggingface.co/collections/shafire/agentic-gguf-models)
remain separate public resources.

## Documentation and preservation

- [Configuration](openzero/docs/CONFIGURATION.md)
- [Architecture](openzero/docs/ARCHITECTURE.md)
- [API](openzero/docs/API.md)
- [Autonomous runs](openzero/docs/AUTONOMOUS_RUNS.md)
- [Direct peer notes and review inbox](openzero/docs/DIRECT-PEERS.md)
- [Downloads and releases](openzero/docs/DOWNLOADS_AND_RELEASES.md)
- [Offline release](openzero/docs/OFFLINE_RELEASE.md)
- [ZeroMint archived ISO parts and checksums](openzero/docs/ZEROMINT_OS.md)
- [Security model](openzero/docs/SECURITY_MODEL.md)
- [Changelog](openzero/CHANGELOG.md)

ZeroThink and Matrix bridge code is optional integration code for an
operator-owned deployment, not a requirement to use a retired public website.
Old release notes describe historical services; current installation guidance
is this README and the 7.6 guides.

## License and privacy

Source is available under the [OpenZero Community Source License](LICENSE).
Inspection, personal use, internal business use and contributions are permitted
under its terms; commercial resale or managed hosting needs written permission.
This is not an unrestricted open-source licence.

Release archives exclude `.env`, credentials, generated keys, databases,
private uploads, model stores, runtime knowledge and backups. Do not expose the
operator panel publicly without strong authentication and network controls.
See [SECURITY.md](SECURITY.md).
