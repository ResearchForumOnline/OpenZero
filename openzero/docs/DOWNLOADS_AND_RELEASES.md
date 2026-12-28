# Downloads And Releases

This page explains the public download paths for OpenZero.

## Fast Paths

| Need | Link |
| --- | --- |
| Public source repository | <https://github.com/ResearchForumOnline/OpenZero> |
| Latest public updates | [UPDATES.md](UPDATES.md) |
| Source ZIP for current main branch | <https://github.com/ResearchForumOnline/OpenZero/archive/refs/heads/main.zip> |
| GitHub releases | <https://github.com/ResearchForumOnline/OpenZero/releases> |
| ZeroMint OS GitHub release | <https://github.com/ResearchForumOnline/OpenZero/releases/tag/zeromint-os-v1.0> |
| Hosted installer | <https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.4.0/install.sh> |
| Hosted update script | <https://github.com/ResearchForumOnline/OpenZero/releases/latest/download/update.sh> |
| ZeroMint OS v1.0 ISO | <https://github.com/ResearchForumOnline/OpenZero/releases/tag/zeromint-os-v1.0> |
| ZeroMint OS torrent | <https://raw.githubusercontent.com/ResearchForumOnline/OpenZero/main/docs/downloads/ZeroMint_OS_v1.0.torrent> |
| ZeroMint OS guide | [ZEROMINT_OS.md](ZEROMINT_OS.md) |
| Online manual | <https://github.com/ResearchForumOnline/OpenZero/tree/main/openzero/docs> |

## Standard Install

Review and verify the pinned installer:

```bash
curl -fL https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.4.0/install.sh -o install.sh &&
curl -fL https://github.com/ResearchForumOnline/OpenZero/releases/download/v7.4.0/install.sh.sha256 -o install.sh.sha256 &&
sha256sum -c install.sh.sha256 && less install.sh
```

After successful verification and review, run `bash install.sh`. For a large node, append `--large` and follow the [Fit 3 guide](FIT3.md).

The installer separately verifies the runtime ZIP. GitHub is a distribution
host, not a model or Hive main node. You may mirror matching release assets via
`OPENZERO_RELEASE_BASE_URL`; see [DECENTRALISED.md](DECENTRALISED.md).

## Updates

For pre-7.3 nodes, first use the verified installer above with `--dir` set to
your existing installation. Its new updater uses GitHub rather than the retired
owner host. Then use the local updater:

```bash
cd ~/openzero
bash update.sh
```

For a custom install, replace `~/openzero` with the existing runtime directory. Keep the source checkout separate. The updater replaces managed files in its target directory.

## Offline Release

For offline or low-connectivity targets, build a release bundle from a connected OpenZero node:

```bash
cd ~/openzero
chmod +x build_offline_release.sh
./build_offline_release.sh
```

Read the full guide: [OFFLINE_RELEASE.md](OFFLINE_RELEASE.md).

## ZeroMint OS v1.0

ZeroMint OS v1.0 is the OpenZero-focused ISO route for users who want a bootable operating-system-style download for testing, labs, or a local AI workstation.

The ISO is too large for a normal GitHub repository commit. It is archived as split GitHub release assets, with historical torrent metadata and SHA256 checksums tracked here:

- GitHub split release: <https://github.com/ResearchForumOnline/OpenZero/releases/tag/zeromint-os-v1.0>
- ISO: <https://github.com/ResearchForumOnline/OpenZero/releases/tag/zeromint-os-v1.0>
- Torrent: <https://raw.githubusercontent.com/ResearchForumOnline/OpenZero/main/docs/downloads/ZeroMint_OS_v1.0.torrent>
- Guide: [ZEROMINT_OS.md](ZEROMINT_OS.md)
- Checksums: [../../docs/downloads/SHA256SUMS.txt](../../docs/downloads/SHA256SUMS.txt)
- Split asset checksums: [../../docs/downloads/SHA256SUMS.parts.txt](../../docs/downloads/SHA256SUMS.parts.txt)

Verified ISO SHA256:

```text
52f2d62f7f286484b28f7c5128b398c1ddb87ca354efa997965f5eef98263668
```

## What A Good Public Release Should Include

- version tag and short release title;
- source ZIP and tarball from GitHub;
- installer checksum when a hosted installer changes;
- changelog summary;
- compatibility notes for Ubuntu/Debian/RHEL-family systems;
- model/runtime notes for Ollama, BitNet, Moltbot, Voicebox, and Z-Spark;
- security notes if any API, key, auth, or network behavior changed.

## Release Safety

OpenZero releases should not include real `.env` files, generated API keys, private Hive HQ internals, customer data, database credentials, model weights that cannot be redistributed, backups, or local runtime vaults.
