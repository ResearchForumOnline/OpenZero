# Install Guide

This guide covers the normal OpenZero install path, update path, optional CPU/model features, and where to go after the first boot.

For a new large local node, append `--large` to the verified installer command below. This skips automatic model downloads. Follow [the Fit 3 guide](FIT3.md) to start the local server. For an existing node, activate Fit 3 explicitly after checking its server.

OpenZero 7.4 runs without an owner backend or main node. Desktop installs can
install Brave from its official installer and prepare a verified Tab Pilot ZIP.
The browser still requires explicit Load unpacked approval. Headless server
installs do not add a desktop browser unless you pass `--brave`; use
`--no-brave` or `--no-tab-pilot` to skip those paths. No new managed browser
policy is installed. See [node independence](DECENTRALISED.md).

## Supported Targets

OpenZero is designed for Linux-first operation.

Recommended environments:

- Ubuntu or Debian VPS;
- AlmaLinux/RHEL-like servers;
- Linux Mint desktop machines;
- local lab servers;
- private Proxmox/VM environments.

Useful baseline:

- Python 3;
- Node.js and npm;
- curl, wget, unzip, git;
- ffmpeg for voice/media features;
- enough disk space for Ollama models;
- a local or server browser environment for Moltbot.

## Fresh Install

Use a normal Linux account with sudo access on a machine running systemd. Run the installer as that account so it owns its files and services. The installer uses sudo for system packages and service setup. The local panel listens on 127.0.0.1. The commands below target the published **v7.4.0** release. If the assets are missing or the checksum fails, stop and consult the [published releases](https://github.com/ResearchForumOnline/OpenZero/releases).

```bash
curl -fL https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.4.0/install.sh -o install.sh &&
curl -fL https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.4.0/install.sh.sha256 -o install.sh.sha256 &&
sha256sum -c install.sh.sha256 && less install.sh
```

After checking the output and reviewing the script, choose **one** command.

| Goal | Command |
| --- | --- |
| Standard node with Ministral | `bash install.sh` |
| Existing Fit 3 file and separate llama.cpp server | `bash install.sh --large` |
| Ollama software without a model download | `bash install.sh --skip-model` |

The standard installer prepares the following components.

- system packages;
- OpenZero release files;
- Python dependencies;
- Node/Moltbot dependencies;
- Ollama;
- verified Ministral Q5 local default, with Gemma E4B retained only for compatibility;
- PM2/system service helpers;
- `.env` defaults.

The commands below use the installer you already verified above. For an
existing pre-7.3 node, run that verified installer with `--dir` set to your
installation path before using the updated local `update.sh`.

## Desktop Mode

```bash
bash install.sh --desktop
```

Desktop mode is useful when the machine has a GUI and the operator wants to open the panel locally.

## Custom Directory

```bash
bash install.sh --dir /opt/openzero
```

## Optional Voice Dependencies

```bash
bash install.sh --voice
```

This enables `VOICE_ENABLED=true` and `VOICE_TTS_ENABLED=true` and attempts to install local voice dependencies. Voicebox itself is a separate optional app. See [VOICEBOX.md](VOICEBOX.md).

## Optional BitNet

```bash
bash install.sh --bitnet
```

BitNet is optional. Choose it separately from the Fit 3 profile.

## Update

Check the [latest release](https://github.com/ResearchForumOnline/OpenZero/releases/latest) first. Wait until the installer, runtime ZIP and both corresponding checksums have been published. Save a private backup of your configuration before upgrading. Run the updater in the existing node directory, using the same Linux account as before.

```bash
cd ~/openzero
bash update.sh
```

The updater verifies the latest published installer, which selects its own versioned ZIP. It preserves your selected model, and the installer saves replaced program files under `backups/`. Retired host defaults and the obsolete plaintext sudo password setting are removed. To switch to Fit 3, use [the existing-node instructions](FIT3.md#existing-node) after updating.

## First Boot Checklist

1. Open the Super Panel.
2. For Fit 3, start the dedicated server and run `python3 fit3_server.py --status`. Otherwise check your selected engine.
3. Use the panel to choose any missing Ollama model. Runtime repair leaves model downloads off by default.
4. Choose CPU profile: compact, balanced, or max.
5. Create an OpenZero API key if you want ZeroThink integration.
6. Enable Moltbot Vision only when you need browser/page inspection.
7. Enable voice only when a local voice backend is ready.
8. Review network exposure before using remote access.

## Common Ports

| Port | Purpose |
| --- | --- |
| `1024` | OpenZero panel/API by default. |
| `11434` | Ollama local API. |
| `18185` | Optional loopback Fit 3 server. Keep this port private. |
| `17493` | Voicebox default local API when running. |

## Do Not Expose Blindly

OpenZero is operator software. If you expose it to the internet, put it behind a reverse proxy, VPN, firewall, or other strong access control. Do not rely on obscurity.

