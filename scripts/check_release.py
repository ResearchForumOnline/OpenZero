"""Exercise the packaged Bash installer on local fixtures, without installing services."""
from pathlib import Path
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
SOURCE = ROOT / "openzero"
BASH = os.environ.get("BASH_TEST_EXE", "bash")
BASE = "https://github.com/ResearchForumOnline/OpenZero/releases/download/v"
SMALL = "hf.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF:Q5_K_M"
LARGE = "spectramind-q"


def check_assets():
    config = (SOURCE / "brain/openzero_config.py").read_text(encoding="utf-8")
    version = re.search(r'"OPENZERO_VERSION": "(\d+\.\d+\.\d+)"', config)[1]
    tab = json.loads((ROOT / "browser-extension/manifest.json").read_text(encoding="utf-8"))["version"]
    files = ["install.sh", "openzero_release.zip", f"OpenZero-Tab-Pilot-v{tab}.zip"]
    for name in files:
        digest = hashlib.sha256((DIST / name).read_bytes()).hexdigest()
        assert (DIST / (name + ".sha256")).read_text(encoding="ascii").split() == [digest, name]
    assert (SOURCE / "install.sh.sha256").read_text() == (DIST / "install.sh.sha256").read_text()
    with zipfile.ZipFile(DIST / files[1]) as package:
        voice = {name for name in package.namelist() if "voice" in Path(name).parts[:-1]}
        assert voice == {"skills/voice/manifest.json", "skills/voice/SKILL.md",
                         "skills/voice/references/voice-safety.md"}, "Unexpected or missing Voice skill files"
        for name in ("install.sh", "install.sh.sha256", "update.sh"):
            assert package.read(name) == (DIST / name).read_bytes(), name
        for name in ("install.sh", "install-tab-pilot.sh", "install-tab-pilot.ps1", "docs/INSTALL.md"):
            assert BASE + version in package.read(name).decode(), name
        assert b"ResearchForumOnline/OpenZero/releases/latest/download" in package.read("update.sh")
        service = package.read("setup_service.sh").decode()
        assert not re.search(r"^Wants=.*ollama\.service", service, re.MULTILINE)
        for name in ("install.sh", "update.sh", "setup_service.sh", "ignite.sh", "install-tab-pilot.sh"):
            subprocess.run([BASH, "--noprofile", "--norc", "-n"], input=package.read(name), check=True)
    return version


# Use only argument parsing, the release extractor and config migration. Never
# call the host package manager, browser setup, service setup or actual curl.
FIXTURE = r'''
HOME="$PWD"
export TMPDIR="$PWD"
sudo() { echo "unexpected privilege request" >&2; exit 92; }
ollama() { echo "unexpected model operation" >&2; exit 93; }
python3() { "$TEST_PYTHON" -B "$@"; }
curl() {
    [[ "$1" == "-fsSL" && "$2" == "-o" ]] || exit 94
    case "$4" in
        "$TEST_URL/openzero_release.zip"|"$TEST_URL/openzero_release.zip.sha256")
            cp "$TEST_DIST/${4##*/}" "$3"
            if [[ "$TEST_CORRUPT" == "yes" && "$4" == *.zip ]]; then
                printf x >> "$3"
            fi ;;
        *) echo "unexpected release URL" >&2; exit 95 ;;
    esac
}
'''


def exercise(version, flags, prior, expected, extract=False, reject=False, corrupt=False):
    script, marker, _ = (DIST / "install.sh").read_text(encoding="utf-8").partition("\nensure_linux_packages\n")
    assert marker and script.endswith("}\n")
    body = FIXTURE + script + '\nmkdir -p "${INSTALL_DIR}"\n'
    if extract:
        body += "prepare_release\n"
    if prior or "--large" in flags or "--skip-model" in flags:
        body += '[[ "$SKIP_MODEL" == "true" ]]\n'
    if expected.get("ACTIVE_MODEL") == LARGE:
        body += "install_ollama\n"
    body += "write_env_defaults\n"
    if "--bitnet" in flags:
        # A fixture stands in for the optional runtime. No dependencies,
        # weights or engine are installed in this migration test.
        body += r"""
cd "$INSTALL_DIR"
cat > install_bitnet.sh <<'STUB'
#!/usr/bin/sh
set -eu
printf '%s\n' "$@" > bitnet-args
STUB
[[ -x install_bitnet.sh ]] || chmod +x install_bitnet.sh
install_bitnet_runtime
"""
    with tempfile.TemporaryDirectory(prefix="openzero release ") as name:
        target = Path(name) / "openzero"
        target.mkdir()
        config = target / ".env"
        if prior:
            config.write_text(prior, encoding="utf-8")
        env = dict(os.environ, TEST_DIST=DIST.as_posix(), TEST_PYTHON=Path(sys.executable).as_posix(),
                   TEST_URL=BASE + version, TEST_CORRUPT="yes" if corrupt else "no")
        for key in ("OPENZERO_RELEASE_BASE_URL", "BASH_ENV", "ENV"):
            env.pop(key, None)
        proc = subprocess.run([BASH, "--noprofile", "--norc", "-s", "--", *flags], cwd=name, env=env,
                              input=body.encode(), capture_output=True, timeout=90)
        if reject:
            assert proc.returncode and b"Choose either" in proc.stderr and not config.exists()
            return
        if corrupt:
            assert proc.returncode and b"Runtime checksum mismatch" in proc.stderr
            assert not (target / "install.sh").exists() and not config.exists()
            return
        if proc.returncode:
            raise RuntimeError(proc.stderr.decode(errors="replace"))
        settings = dict(line.split("=", 1) for line in config.read_text(encoding="utf-8").splitlines())
        assert settings["OPENZERO_VERSION"] == version
        assert settings["OPENZERO_REPAIR_PULL_MODELS"] == "false"
        for key, value in expected.items():
            assert settings[key] == value, key
        if "--bitnet" in flags:
            command = (target / "bitnet-args").read_text().splitlines()
            assert command == (["--install"] if prior else ["--install", "--activate"]), command
        if extract:
            assert (target / "fit3_server.py").is_file() and (target / "docs/FIT3.md").is_file()
            subprocess.run([sys.executable, "-B", "skills/validate_catalog.py"],
                           cwd=target, check=True, timeout=15)
            for path in ("examples/openzero.zm", "brain/openzero_kernel.py"):
                assert (target / path).read_bytes() == (SOURCE / path).read_bytes()
            signed = subprocess.check_output([sys.executable, "-B", "fit3_server.py", "--check-v14"],
                                             cwd=target, text=True, timeout=15)
            assert signed.splitlines() == ["Mixed signed score -23", "Signed V14 products verified 1024"]
            assert (target / "update.sh").read_bytes() == (DIST / "update.sh").read_bytes()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zmath", type=Path, help="compare the module with a fresh ZMath Code 0.1.14 build")
    args = parser.parse_args()
    if args.zmath:
        with tempfile.TemporaryDirectory(prefix="openzero kernel ") as directory:
            output = Path(directory) / "openzero_kernel.py"
            subprocess.run([str(args.zmath.resolve(strict=True)), "emit-host",
                            "examples/openzero.zm", "-o", str(output)],
                           cwd=SOURCE, check=True, timeout=30)
            if output.read_text(encoding="utf-8") != (SOURCE / "brain/openzero_kernel.py").read_text(encoding="utf-8"):
                raise SystemExit("Regenerate brain/openzero_kernel.py with ZMath Code 0.1.14.")
            print("Bundled module matches fresh ZMath output.")
    release = check_assets()
    exercise(release, [], "", {"ACTIVE_MODEL": SMALL, "LOCAL_ENGINE": "ollama"})
    exercise(release, ["--skip-model"], "", {"ACTIVE_MODEL": SMALL})
    exercise(release, ["--large"], "", {"ACTIVE_MODEL": LARGE, "LOCAL_ENGINE": "llama.cpp",
             "OPENZERO_FIT3_PORT": "18185"}, extract=True)
    exercise(release, ["--large", "--bitnet"], "", {}, reject=True)
    exercise(release, ["--large"], "", {}, extract=True, corrupt=True)
    exercise(release, ["--large"], "OPENZERO_VERSION=7.3.1\nACTIVE_MODEL=gemma4:e2b\nNOTE=keep=this\n",
             {"ACTIVE_MODEL": "gemma4:e2b", "LOCAL_ENGINE": "ollama", "OPENZERO_FIT3_PORT": "",
              "NOTE": "keep=this"})
    exercise(release, [], "ACTIVE_MODEL=spectramind-q\nOPENZERO_FIT3_PORT=19185\n",
             {"ACTIVE_MODEL": LARGE, "LOCAL_ENGINE": "llama.cpp", "OPENZERO_FIT3_PORT": "19185"})
    exercise(release, ["--bitnet"], "", {"ACTIVE_MODEL": SMALL})
    exercise(release, ["--bitnet"], "ACTIVE_MODEL=spectramind-q\nOPENZERO_FIT3_PORT=19185\nBITNET_ENABLED=true\n",
             {"ACTIVE_MODEL": LARGE, "LOCAL_ENGINE": "llama.cpp", "OPENZERO_FIT3_PORT": "19185"})
    print("Checked packaged scripts, URLs, SHA-256s, local extraction and nine installer scenarios.")
