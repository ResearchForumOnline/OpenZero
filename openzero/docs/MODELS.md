# OpenZero Models

OpenZero uses [SpectraMind Q ZChip Fit 3](FIT3.md) for the large local profile and Ministral for a standard installation.
Research artifacts may remain available in the wider model collection, but they
are not advertised by the installer, API catalog, Super Agent panel, or Tab Pilot.

## Verified Runtime Matrix

| Model | GGUF file | Size | SHA-256 | OpenZero runtime name | Policy |
| --- | --- | ---: | --- | --- | --- |
| [SpectraMind Q ZChip Fit 3](FIT3.md) | `SpectraMind-Q-ZChip-Fit3-UD-IQ3_S.gguf` | 30,130,932,032 bytes | `75bba0741abaccc7b28513815943cce13413792bbaf8ab43ef89161b577075bb` | `spectramind-q` | Large default, explicit setup |
| [OpenZero Ministral3 8B Runtime Agent](https://huggingface.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF) | `OpenZero-Ministral3-8B-Runtime-Agent-Q5_K_M.gguf` | 6,058,748,288 bytes (5.64 GiB) | `e9aba29e5465164933d334215c2e8d5d9edddfd5caf71ecce6c5f811ceb11d9e` | `hf.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF:Q5_K_M` | Default |
| [Zero-Gemma4 E4B OpenZero](https://huggingface.co/shafire/Zero-Gemma4-E4B-OpenZero-GGUF) | `Zero-Gemma4-E4B-OpenZero-Q5_K_M-F16-Merged.gguf` | 5,865,235,584 bytes (5.46 GiB) | `84fd62ff6c5f0abe14dd2c6135e56800df4bc4a0b9d4cd8d9f26c36b28aa190b` | `openzerogemma:latest` | Compatibility fallback |

The Ministral release uses unchanged upstream weights with an OpenZero runtime
chat template. It is a runtime-template edition, not a weight fine-tune. Sizes
and hashes identify the exact validated files.

## Normal OpenZero Install

Review and verify the pinned GitHub installer:

```bash
curl -fsSL https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.6.0/install.sh -o install.sh &&
curl -fsSL https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.6.0/install.sh.sha256 -o install.sh.sha256 &&
sha256sum -c install.sh.sha256 && less install.sh
```

After successful verification and review, run `bash install.sh`. For a large node, append `--large` and follow the [Fit 3 guide](FIT3.md).

The installer pulls the verified Ministral Q5 runtime through Ollama and selects
it as both `ACTIVE_MODEL` and `NODE_RECOMMENDED_MODEL`. If the verified default
cannot be installed, OpenZero may offer the Gemma E4B compatibility path; it is
never promoted over an already working Ministral runtime.

## Direct Ollama Test

```bash
ollama run hf.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF:Q5_K_M
```

That command uses the same Hugging Face/Ollama name used by the OpenZero API,
autonomous runtime, ZERO ONE server integration, and Tab Pilot.

## Selection Boundary

- Standard installs use Ministral Q5. New large-profile installs use Fit 3. Upgrades preserve existing model pins.
- Gemma E4B is retained only for compatibility with existing deployments.
- Existing operator-installed models are not deleted, but unverified/rejected
  research models are not promoted in default selectors or public copy.
- Deleting or switching models remains an explicit operator action.
- No benchmark or quality claim is implied by file size or quantization alone.
