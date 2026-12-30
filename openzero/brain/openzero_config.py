import os
from pathlib import Path
import sys
from typing import Dict

if __package__:
    from .openzero_kernel import zmath_call
else:  # The installed panel also starts brain/app.py directly.
    from openzero_kernel import zmath_call


RETIRED_PLAINTEXT_KEYS = {"SUDO_PASS"}


DEFAULTS: Dict[str, str] = {
    "OPENZERO_VERSION": "7.6.2",
    "OPENZERO_DOMAIN": "",
    "OPENZERO_HIVE_URL": "",
    "OPENZERO_HIVE_MODE": "local",
    "OPENZERO_HIVE_MIRRORS": "",
    "OPENZERO_HIVE_LOCAL_SPOOL_ENABLED": "true",
    "OPENZERO_HIVE_LOCAL_SPOOL_PATH": "security/hive_spool.json",
    "OPENZERO_HIVE_REPLAY_BATCH": "25",
    "OPENZERO_HIVE_SEARCH_MODE": "merge",
    "OPENZERO_HIVE_REMOTE_LOOKUP_ENABLED": "false",
    "OPENZERO_HIVE_REMOTE_SEARCH_FANOUT": "1",
    "OPENZERO_HIVE_SEARCH_TIMEOUT": "2",
    "OPENZERO_HIVE_PUSH_TIMEOUT": "4",
    "OPENZERO_HIVE_BACKGROUND_PUSH": "false",
    "OPENZERO_HIVE_SHARE_MODE": "manual",
    "OPENZERO_HIVE_BLOCK_RISKY_CONTENT": "true",
    "OPENZERO_HIVE_SHARE_VOICE_EVENTS": "false",
    "OPENZERO_HIVE_REMOTE_LOOKUP_BACKLOG_LIMIT": "8",
    "OPENZERO_HIVE_ENDPOINT_RETRY_COOLDOWN_SECONDS": "120",
    "OPENZERO_LOCAL_LEARNING_ENABLED": "true",
    "OPENZERO_LOCAL_LEARNING_TERMINAL": "false",
    "OPENZERO_AUTOMATION_ENABLED": "true",
    "OPENZERO_AUTONOMY_PROFILE": "standard",
    "OPENZERO_AUTONOMOUS_MAX_WORKERS": "2",
    "OPENZERO_LOW_CPU_MODE": "true",
    "OPENZERO_CPU_PROFILE": "balanced",
    "OPENZERO_OLLAMA_THREADS": "0",
    "OPENZERO_OLLAMA_NUM_BATCH": "512",
    "OPENZERO_OLLAMA_KEEP_ALIVE": "10m",
    "OPENZERO_OLLAMA_CONTEXT_WINDOW": "0",
    "OPENZERO_SPARK_MODE": "auto",
    "OPENZERO_SPARK_DRAFT_MODEL": "qwen2.5:0.5b",
    "OPENZERO_SPARK_CONFIDENCE_THRESHOLD": "0.58",
    "OPENZERO_SPARK_MAX_DRAFT_TOKENS": "384",
    "OPENZERO_SPARK_SHOW_TRACE": "false",
    "BITNET_THREADS": "0",
    "ACTIVE_MODEL": "hf.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF:Q5_K_M",
    "OPENZERO_FIT3_PORT": "",
    "LOCAL_ENGINE": "ollama",
    "COMP_MODE": "local",
    "VISION_ENABLED": "true",
    "HIVE_MIND_ENABLED": "false",
    "FEE_OZ_COINS": "0.0",
    "FEE_ZERO_COINS": "0.0",
    "OZ_TOKEN_CA": "",
    "SOLANA_ADDRESS": "",
    "PAID_HIVE_ENABLED": "false",
    "PAID_HIVE_ADDRESS": "",
    "PAID_HIVE_FREE_BOOST": "true",
    "PAID_HIVE_MIN_BALANCE": "0",
    "PAID_HIVE_STAKE_MULTIPLIER": "1.0",
    "VOICE_ENABLED": "false",
    "VOICE_AUTO_LISTEN": "false",
    "VOICE_STT_MODEL": "base",
    "VOICE_TTS_ENABLED": "false",
    "VOICE_TTS_BACKEND": "piper",
    "VOICE_TTS_VOICE": "en_GB-alan-medium",
    "VOICE_OUTPUT_DIR": "voice",
    "VOICEBOX_ENABLED": "false",
    "VOICEBOX_URL": "http://127.0.0.1:17493",
    "VOICEBOX_PROFILE": "",
    "VOICEBOX_ENGINE": "auto",
    "VOICEBOX_LANGUAGE": "en",
    "VOICEBOX_PERSONALITY": "false",
    "VOICEBOX_FALLBACK_PIPER": "true",
    "VOICEBOX_TIMEOUT_SECONDS": "180",
    "P_GOOD_THRESHOLD": "0.10",
    "JANITOR_PROTOCOL_ENABLED": "true",
    "WATCHDOG_ENABLED": "true",
    "OLLAMA_AUTO_REPAIR_ENABLED": "true",
    "OPENZERO_REPAIR_PULL_MODELS": "false",
    "OLLAMA_AUTO_REPAIR_INTERVAL_MINUTES": "30",
    "OLLAMA_AUTO_UPDATE_INTERVAL_HOURS": "72",
    "BITNET_ENABLED": "false",
    "BITNET_MODEL_ID": "microsoft/bitnet-b1.58-2B-4T-gguf",
    "BITNET_MODEL_ALIAS": "bitnet-b1.58-2b-4t",
    "BITNET_MODEL_PATH": ".runtime/bitnet-models/BitNet-b1.58-2B-4T/ggml-model-i2_s.gguf",
    "BITNET_CONTEXT_WINDOW": "4096",
    "BITNET_AUTO_UPDATE_INTERVAL_HOURS": "168",
    "OPENZERO_API_ENABLED": "false",
    "OPENZERO_API_KEY_HASH": "",
    "OPENZERO_API_KEY_HINT": "",
    "OPENZERO_TAB_PILOT_KEY_HASH": "",
    "OPENZERO_TAB_PILOT_KEY_HINT": "",
    "OPENZERO_BIND_HOST": "127.0.0.1",
    "OPENZERO_ALLOW_PUBLIC_BIND": "false",
    "NODE_LABEL": "",
    "NODE_ROLE": "general",
    "NODE_BENCHMARK": "0.0",
    "NODE_CONTEXT_WINDOW": "8192",
    "NODE_RAM_GB": "0",
    "NODE_RECOMMENDED_MODEL": "hf.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF:Q5_K_M",
    "GROQ_API_KEY": "",
    "SERPER_API_KEY": "",
    "TELEGRAM_BOT_TOKEN": "",
    "TELEGRAM_CHAT_ID": "",
}


def base_dir_from_file(anchor_file: str) -> str:
    return os.path.dirname(os.path.dirname(os.path.abspath(anchor_file)))


def env_path_for(base_dir: str) -> str:
    return os.path.join(base_dir, ".env")


def load_env(base_dir: str) -> Dict[str, str]:
    env = dict(DEFAULTS)
    pinned_model = False
    env_path = env_path_for(base_dir)
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as handle:
            for raw_line in handle:
                line = raw_line.strip()
                if not line or line.startswith("#") or "=" not in line:
                    continue
                key, value = line.split("=", 1)
                key = key.strip()
                if key in RETIRED_PLAINTEXT_KEYS:
                    continue
                env[key] = value.strip()
                if key == "ACTIVE_MODEL":
                    pinned_model = bool(env[key])
    # Retire the vendor coordinator without replacing operator-owned endpoints.
    retired = {"https://openzero.talktoai.org/api/hive", "http://openzero.talktoai.org/api/hive"}
    if env.get("OPENZERO_HIVE_URL", "").rstrip("/") in retired:
        env["OPENZERO_HIVE_URL"] = ""
    mirrors = [item.strip() for item in env.get("OPENZERO_HIVE_MIRRORS", "").replace(";", ",").replace("\n", ",").split(",")]
    env["OPENZERO_HIVE_MIRRORS"] = ",".join(item for item in mirrors if item and item.rstrip("/") not in retired)
    if not env.get("OPENZERO_HIVE_URL") and not env.get("OPENZERO_HIVE_MIRRORS"):
        env["OPENZERO_HIVE_MODE"] = "local"
        env["HIVE_MIND_ENABLED"] = "false"
        env["OPENZERO_HIVE_REMOTE_LOOKUP_ENABLED"] = "false"
    if env.get("OPENZERO_DOMAIN", "").rstrip("/") in {"https://openzero.talktoai.org", "http://openzero.talktoai.org"}:
        env["OPENZERO_DOMAIN"] = ""
    profile = resource_profile(env)
    if (not pinned_model and profile["node_tier"] == "heavy" and env.get("OPENZERO_FIT3_PORT")
            and env.get("LOCAL_ENGINE") != "bitnet" and env.get("COMP_MODE") != "cloud"):
        env["ACTIVE_MODEL"] = profile["large_model"]
        env["NODE_RECOMMENDED_MODEL"] = profile["large_model"]
        env["LOCAL_ENGINE"] = "llama.cpp"
    env.setdefault("NODE_RAM_GB", str(profile["ram_gb"]))
    env.setdefault("NODE_CONTEXT_WINDOW", str(profile["context_window"]))
    env.setdefault("NODE_RECOMMENDED_MODEL", profile["recommended_model"])
    return env


def save_env_value(base_dir: str, key: str, value: str) -> Dict[str, str]:
    if key in RETIRED_PLAINTEXT_KEYS:
        raise ValueError(f"{key} is retired; OpenZero never stores operating-system passwords")
    env = load_env(base_dir)
    env[key] = sanitize_env_value(value)
    env_path = env_path_for(base_dir)
    lines = []
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as handle:
            lines = handle.readlines()

    with open(env_path, "w", encoding="utf-8") as handle:
        replaced = False
        for raw_line in lines:
            line_key = raw_line.split("=", 1)[0].strip() if "=" in raw_line else ""
            if line_key in RETIRED_PLAINTEXT_KEYS:
                continue
            if line_key == key:
                handle.write(f"{key}={env[key]}\n")
                replaced = True
            else:
                handle.write(raw_line)
        if not replaced:
            handle.write(f"{key}={env[key]}\n")
    return load_env(base_dir)


def save_env_values(base_dir: str, updates: Dict[str, str]) -> Dict[str, str]:
    retired_updates = RETIRED_PLAINTEXT_KEYS.intersection(updates)
    if retired_updates:
        retired = ", ".join(sorted(retired_updates))
        raise ValueError(f"Retired plaintext configuration keys are not accepted: {retired}")
    env = load_env(base_dir)
    env.update({key: sanitize_env_value(value) for key, value in updates.items()})
    env_path = env_path_for(base_dir)
    with open(env_path, "w", encoding="utf-8") as handle:
        for key in sorted(env.keys()):
            handle.write(f"{key}={env[key]}\n")
    return load_env(base_dir)


def sanitize_env_value(value) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value).strip()


def env_bool(env: Dict[str, str], key: str, default: bool = False) -> bool:
    raw = env.get(key, "true" if default else "false").strip().lower()
    return raw in {"1", "true", "yes", "on", "enabled"}


def env_float(env: Dict[str, str], key: str, default: float = 0.0) -> float:
    try:
        return float(env.get(key, default))
    except (TypeError, ValueError):
        return default


def env_int(env: Dict[str, str], key: str, default: int = 0) -> int:
    try:
        return int(float(env.get(key, default)))
    except (TypeError, ValueError, OverflowError):
        return default


def _bounded(value: int) -> int:
    # The generated host transports signed 64-bit numbers only. Unbounded
    # config text is parsed here before the kernel applies engine limits.
    return max(-(1 << 63), min((1 << 63) - 1, value))


def _linux_cpu_quota(membership=Path("/proc/self/cgroup"), mount=Path("/sys/fs/cgroup")):
    """Smallest visible cpu.max budget on a standard unified hierarchy."""
    try:
        rows = membership.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeError):
        return 0, 0
    path = next((s[3:] for s in rows if s.startswith("0::/")), "")
    if not path or ".." in path.split("/") or "\x00" in path:
        return 0, 0
    current = mount.joinpath(*path.split("/")[1:])
    # The process can have a private cgroup namespace. Only inspect entries
    # below its visible root. A missing or unlimited child never clears a cap.
    best, period = 0, 0
    while True:
        try:
            raw = (current / "cpu.max").read_text(encoding="ascii").split()
            if len(raw) == 2 and all(v.isdecimal() for v in raw):
                q, p = map(int, raw)
                if 0 < q < 2**63 and 0 < p < 2**63 and (not best or q * period < best * p):
                    best, period = q, p
        except (OSError, ValueError):
            pass
        if current == mount:
            return best, period
        current = current.parent


def available_cpus() -> int:
    """Read the current process limits on each plan without changing affinity."""
    try:
        import psutil
    except (ImportError, OSError):
        psutil = None

    def measure(read_count):
        try:
            count = read_count()
        except Exception:
            # Optional OS and psutil probes can fail independently, including
            # permission errors on hosts with restricted process information.
            return 0
        return _bounded(count) if type(count) is int and count > 0 else 0

    machine = measure(lambda: psutil.cpu_count(logical=True)) if psutil else 0
    if not machine:
        machine = measure(os.cpu_count)
    process = measure(os.process_cpu_count) if hasattr(os, "process_cpu_count") else 0
    affinity = measure(lambda: len(os.sched_getaffinity(0))) if hasattr(os, "sched_getaffinity") else 0
    if not affinity and psutil:
        affinity = measure(lambda: len(psutil.Process().cpu_affinity()))
    visible = zmath_call("available_cpus", machine, process, affinity)
    if sys.platform != "linux":
        return visible
    quota, period = _linux_cpu_quota()
    return zmath_call("quota_cpus", visible, quota, period)


def cpu_performance_profile(env: Dict[str, str]) -> Dict[str, object]:
    cores = available_cpus()
    profile = (env.get("OPENZERO_CPU_PROFILE") or "balanced").strip().lower()
    mode = {"max": 1, "full": 1, "turbo": 1, "compact": 2, "low": 2, "quiet": 2}.get(profile, 0)
    requested = _bounded(env_int(env, "OPENZERO_OLLAMA_THREADS"))
    threads = zmath_call("threads", cores, mode, requested)
    bitnet = _bounded(env_int(env, "BITNET_THREADS"))
    bitnet_threads = zmath_call("threads", cores, mode, bitnet if bitnet > 0 else requested)
    num_batch = zmath_call("batch_size", _bounded(env_int(env, "OPENZERO_OLLAMA_NUM_BATCH", 512)))
    keep_alive = (env.get("OPENZERO_OLLAMA_KEEP_ALIVE") or "10m").strip() or "10m"

    return {
        "cpu_cores": cores,
        "profile": profile,
        "threads": threads,
        "bitnet_threads": bitnet_threads,
        "num_batch": num_batch,
        "keep_alive": keep_alive,
    }


def resource_profile(env: Dict[str, str]) -> Dict[str, object]:
    try:
        import psutil

        ram_gb = max(1, round(psutil.virtual_memory().total / (1024 ** 3)))
    except Exception:
        ram_gb = env_int(env, "NODE_RAM_GB", 16)

    tier = zmath_call("machine_tier", _bounded(ram_gb))
    node_tier = ("compact", "baseline", "heavy")[tier]
    recommended_model = ("spectramind-q" if tier == 2 else
                         "hf.co/shafire/OpenZero-Ministral3-8B-Runtime-Agent-GGUF:Q5_K_M")
    active_model = env.get("ACTIVE_MODEL") or recommended_model
    context_window = zmath_call("profile_context", tier, int(active_model == "spectramind-q"))
    return {
        "ram_gb": ram_gb,
        "recommended_model": recommended_model,
        "active_model": active_model,
        "large_model": "spectramind-q",
        "context_window": context_window,
        "node_tier": node_tier,
    }
