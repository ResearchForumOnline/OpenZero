# Run SpectraMind Q ZChip Fit 3 locally

OpenZero 7.4 uses `spectramind-q` for the large local profile. The model runs in a dedicated llama.cpp process. Standard installations keep the smaller Ministral/Ollama route. The existing Gemma and BitNet options remain available.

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

## Optional signed V14 check

With [ZMath Code 0.1.9](https://github.com/ResearchForumOnline/ZMath-Code/releases) installed, run the following with the path to your own compiler.

~~~sh
python3 fit3_server.py --check-v14 /path/to/zmath
~~~

The helper pins the bundled ZMath package in an isolated temporary project, verifies it and runs [the fixture](../examples/zchip_check.zm). Expect a mixed score of −23 and 1,024 signed products verified. This tests the ZMath and ZChip signed-word conventions on the CPU. It neither reads the GGUF nor measures inference quality.

To test the running server before activation, use the optional generation probe instead.

~~~sh
python3 fit3_server.py --probe /path/to/zmath
~~~

This repeats the ZMath check and sends the local server one synthetic dot-product question. The helper compares the visible answer with the computed score. It sends no project files and makes no settings changes. A mismatch can reflect answer formatting or model behavior. One match checks this request path only.
