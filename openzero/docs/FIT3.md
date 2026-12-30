# Run SpectraMind Q ZChip Fit 3 locally

## Check the launch settings offline

Run `python fit3_server.py --plan --cpu` in the node folder. This prints the planned CPU workers, prompt batch, microbatch and context without opening a model, starting a server or changing settings. Try `--threads 2` with the same command and use that option with `--serve` if you prefer the lower limit.

The plan includes the number of available CPUs. ZMath takes the smallest positive reading from the host's logical CPU count, the Python process count and CPU affinity. OpenZero can read affinity directly on Linux or through the optional psutil module on supported systems. On Linux with a standard cgroup v2 mount, it also reads the tightest visible CPU time quota from the node's group and its parents. A 1.5 CPU allowance permits up to two workers and a half CPU permits one. This bounds concurrency while the kernel enforces CPU time. Unavailable or unlimited quotas leave the existing limits in place. A GPU launch without a thread override still uses the engine default. The setting limits workers without changing affinity or OS settings.

Automatic CPU mode leaves one logical processor free on machines with more than two available. For up to two workers the prompt batch is 64, rising to 128 for three or four, then 256. GPU-assisted mode keeps the existing engine default for CPU threads unless you request a count. This plan does not predict peak RAM or speed.

OpenZero 7.6 uses `spectramind-q` for the large local profile. The model runs in a dedicated llama.cpp process. Standard installations keep the smaller Ministral/Ollama route. The existing Gemma and BitNet options remain available.

## Before you start

The model file alone is 30,130,932,032 bytes, about 28.06 GiB. Allow additional memory for the operating system, server and context. OpenZero’s heavy profile begins at 48 GiB of reported system RAM. This threshold is a recommendation, not a fit guarantee. These tools make no automatic model download.

Use a trusted single-user machine. The example server binds only to 127.0.0.1 and accepts local connections without a separate key. Do not expose or proxy its port. Other processes on the same host can contact it. Keep the node’s normal API access controls in place. The launcher checks the GGUF. A running server’s alias alone cannot establish which weights another process loaded.

1. Review the license and model card on the [pinned model revision](https://huggingface.co/shafire/SpectraMind-Q-ZChip-GGUF/tree/2f5f32af3dc60094c353c0866d1c215429d9804d). Choose `SpectraMind-Q-ZChip-Fit3-UD-IQ3_S.gguf` if you want to download the weights. An existing copy with the same hash works.
2. Obtain the trusted server from [llama.cpp b12969](https://github.com/ggml-org/llama.cpp/releases/tag/b12969). Compare the downloaded archive with the matching upstream SHA-256 below before extracting the whole directory. The launcher checks the build number. It does not authenticate a replacement server binary.

| File | SHA-256 |
|---|---|
| SpectraMind-Q-ZChip-Fit3-UD-IQ3_S.gguf | `75bba0741abaccc7b28513815943cce13413792bbaf8ab43ef89161b577075bb` |
| llama-b12969-bin-ubuntu-x64.tar.gz | `12681bb29e1691d88f2687f7aaed3fae4a22195fa47c395335b12ec57c0dec86` |
| llama-b12969-bin-ubuntu-vulkan-x64.tar.gz | `0c2a4668bb8d1dc2cf968796620966e73faaae23dc652b279cc718fa538e3da0` |
| llama-b12969-bin-ubuntu-arm64.tar.gz | `fb1c8c29ffc6c9caa23ada6b3c0263179e74f49a79f6332195ac2c9a6e159a0a` |

## New large node

Use the [verified installation procedure](INSTALL.md) with `--large` on the installer command. This option selects the large profile on a fresh node without setting up Ollama or downloading weights. Use only one of `--large` and `--bitnet`. Existing settings take precedence on upgrades.

From the installed node directory, replace both sample paths with the local files and start the server.

~~~sh
python3 fit3_server.py --serve /models/SpectraMind-Q-ZChip-Fit3-UD-IQ3_S.gguf --server /opt/llama/llama-server
~~~

The launcher checks the file size, GGUF header and complete SHA-256 before running the server. The full read can take several minutes. Keep the terminal open. The default is one slot and 8,192 context tokens. Add `--cpu` for a CPU-only run. To check the file alone use `python3 fit3_server.py --check /path/to/model.gguf`.

In another terminal, from the node directory, run the following check. It sends no prompt.

~~~sh
python3 fit3_server.py --status
~~~

The expected message is `Local llama.cpp reports spectramind-q.` Refresh the panel. On a fresh large profile the model should already be selected. OpenZero will keep the pin if the server is stopped. Restart the server after a reboot or when the configured port is no longer responding.

## Existing node

Start the server and confirm its status first. To **replace your current selection with local Fit 3**, run the following in the node directory.

~~~sh
python3 fit3_server.py --activate
~~~

Restart the OpenZero node. Activation sets local mode, the active model, engine and port. Other model files are left alone. To change the default port, pass the same `--port NUMBER` to `--serve`, `--status` and `--activate`. Choose an unused local port from 1024 through 65535.

You can also add only `OPENZERO_FIT3_PORT=18185` to the local `.env` on a node with a saved model. Restart the node to advertise the ready server without changing that selection. To switch, use **Choose Fit 3** and save settings, or choose another installed model. To disable probes, switch away from Fit 3 and clear the port. A node with no saved selection and a configured port defaults to Fit 3 on the heavy profile.

## Troubleshooting

- **Wrong model or digest.** Verify the exact filename, revision and byte count. The helper will not alter your file.
- **Offline or unexpected alias.** Check the server console, its port and the exact alias. The client accepts loopback only and rejects HTTP redirects. Do not use an unrelated Ollama endpoint or a private TalkToAi desktop session.
- **No visible reply.** Shorten the conversation. The API accepts text turns and returns an explicit error for empty content. It does not turn reasoning-only output into a user answer.
- **Not enough memory.** Stop the dedicated server with Ctrl+C and select a smaller installed model. The repair command reports server status without switching models on its own.

## How Fit 3 sizes a reply

OpenZero checks the exact local alias first. It then asks the [pinned llama.cpp server](https://github.com/ggml-org/llama.cpp/blob/b12969/tools/server/README.md) for its slot size via `GET /props` and the prompt size via `POST /v1/chat/completions/input_tokens`. These checks stay on the same loopback server. They generate no reply.

The [ZMath program](../examples/openzero.zm) caps a slot at 8,192 tokens and respects smaller slots. It leaves one token free and limits the answer to the lesser of the requested budget and 4,096 tokens. With a 4,096-token slot and 3,800 prompt tokens, a request for 512 output tokens allows 295. If the prompt leaves no room, shorten the conversation and try again. The node keeps every turn and never retries the request with another model.

Older llama.cpp builds can report the prompt through `/apply-template` and `/tokenize`. A server without `/props` must use the supplied 8,192-token launch settings. The status field `context_source` reads `launcher` in that case. A malformed response or unavailable tokenizer stops generation with an error.

## Optional signed V14 check

From the node directory, use the built-in check without a compiler, model or running server.

~~~sh
python3 fit3_server.py --check-v14
~~~

The bundled calculation checks all 1,024 pairs from −16 through 15. The two-term example combines inputs 3 and −4 with weights −5 and 2 for a score of −23. This checks the arithmetic conventions only. Model inference remains in llama.cpp.

For an independent check with [ZMath Code 0.1.9](https://github.com/ResearchForumOnline/ZMath-Code/releases) or later, add the path to your own compiler.

~~~sh
python3 fit3_server.py --check-v14 /path/to/zmath
~~~

The helper pins the bundled ZMath package in an isolated temporary project, verifies it and runs [the fixture](../examples/zchip_check.zm). Expect a mixed score of −23 and 1,024 signed products verified. This tests the ZMath and ZChip signed-word conventions on the CPU. It neither reads the GGUF nor measures inference quality.

To test the running server before activation, use the optional generation probe instead.

~~~sh
python3 fit3_server.py --probe
~~~

This repeats the ZMath check and sends the local server one synthetic dot-product question. The helper compares the visible answer with the computed score. It sends no project files and makes no settings changes. A mismatch can reflect answer formatting or model behavior. One match checks this request path only.

Use `--probe /path/to/zmath` to keep the external reference. The node imports the generated Python module directly. It also applies the same reply ceiling to local Ollama and chooses complete exchanges for the [Ollama chat API](API.md#message-and-reply-limits). Those character limits apply only to the flattened Ollama dialogue. Fit 3 keeps its native message list.

To verify the bundled module from the directory containing `fit3_server.py`, use [ZMath Code 0.1.14](https://github.com/ResearchForumOnline/ZMath-Code/releases/tag/v0.1.14) and a fresh output path. The compiler refuses to overwrite an existing file.

~~~sh
tmp=$(mktemp -d)
zmath check examples/openzero.zm
zmath emit-host examples/openzero.zm -o "$tmp/openzero_kernel.py"
cmp brain/openzero_kernel.py "$tmp/openzero_kernel.py"
~~~

After an intentional change, review the difference and copy the fresh module into `brain/openzero_kernel.py`. Ship the source and generated module together. The installed runtime needs no compiler for these decisions.

After building the release from the repository root, run `python3 scripts/check_release.py --zmath /path/to/zmath` to compare a fresh compiler output with the packaged module and run the offline installation fixtures.


## Local engine settings

The same program also configures the smaller local engines. A balanced CPU profile leaves one logical core free on machines with more than two. Quiet mode caps the automatic setting at four workers. Full mode uses all reported cores. A positive thread override wins up to the machine's core count. BitNet inherits those settings unless it has its own override. Ollama batch sizes stay within 64–4,096. Invalid numeric settings such as infinity now use the existing defaults.

A 12 GiB machine enters the baseline tier. A 48 GiB machine enters the heavy tier. A saved model still takes priority. A selected Fit 3 server keeps its measured slot size, independent of Ollama's context setting.

The Ollama chat formatter passes signed row lengths to `dialogue_rows`, newest first. Positive rows start a user request. Negative rows belong to the assistant. It keeps whole exchanges inside 24 rows and 24,000 characters. If the current exchange alone is too long, the caller gets an error before generation starts. The Python host handles text, system messages, OS probes and calls to the model engine.

Run `python3 -m unittest discover -s tests -p 'test_engine_plans.py'` from the directory containing `fit3_server.py`. The separate `test_independent_boot.py` check uses a disposable app and verifies the actual Ollama request with a fake transport. Neither test requires model weights.
