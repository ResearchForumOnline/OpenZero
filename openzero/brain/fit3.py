"""Operator-configured, loopback-only llama.cpp adapter for the large model."""
import http.client
import json
import math

MODEL = "spectramind-q"
LABEL = "SpectraMind Q ZChip · Fit 3"
REPO = "shafire/SpectraMind-Q-ZChip-GGUF"
REVISION = "2f5f32af3dc60094c353c0866d1c215429d9804d"
FILENAME = "SpectraMind-Q-ZChip-Fit3-UD-IQ3_S.gguf"
SIZE = 30_130_932_032
SHA256 = "75bba0741abaccc7b28513815943cce13413792bbaf8ab43ef89161b577075bb"
ENGINE = "b12969"
CONTEXT = 8192
PORT = 18185
HELP = "Start your local Fit 3 server or select a smaller installed model. See docs/FIT3.md."


def selected(config):
    return str(config.get("ACTIVE_MODEL") or "").strip() == MODEL


def port(value):
    text = str(value or "").strip()
    if not (text.isascii() and text.isdecimal() and len(text) <= 5 and 1024 <= int(text) <= 65535):
        raise ValueError("Use a local Fit 3 port from 1024 through 65535.")
    return int(text)


def _request(config, path, body=None, timeout=1):
    # Direct connection. Never follow a redirect, inherit an HTTP proxy, or
    # forward the node's API key or any other user credentials.
    connection = http.client.HTTPConnection("127.0.0.1", port(config.get("OPENZERO_FIT3_PORT")), timeout=timeout)
    try:
        encoded = None if body is None else json.dumps(body, allow_nan=False).encode()
        connection.request("GET" if body is None else "POST", path, body=encoded,
                           headers={"Content-Type": "application/json", "Connection": "close"})
        response = connection.getresponse()
        if response.status != 200:
            raise RuntimeError(f"Fit 3 returned HTTP {response.status}. {HELP}")
        raw = response.read(2_097_153)
        if len(raw) > 2_097_152:
            raise RuntimeError("Fit 3 response exceeded 2 MiB.")
        result = json.loads(raw)
        if not isinstance(result, dict):
            raise RuntimeError("Fit 3 returned an invalid response.")
        return result
    except (OSError, http.client.HTTPException, ValueError) as error:
        raise RuntimeError(f"Fit 3 is unavailable or returned invalid JSON. {HELP}") from error
    finally:
        connection.close()


def status(config):
    configured = bool(str(config.get("OPENZERO_FIT3_PORT") or "").strip())
    state = {"model": MODEL, "label": LABEL, "configured": configured, "ready": False,
             "bytes": SIZE, "context": CONTEXT, "message": HELP}
    if not configured:
        return state
    try:
        models = _request(config, "/v1/models").get("data")
        if isinstance(models, list) and any(isinstance(m, dict) and m.get("id") == MODEL for m in models):
            state.update(ready=True, message="Local llama.cpp reports spectramind-q.")
        else:
            state["message"] = "The local server did not advertise the exact alias spectramind-q."
    except (ValueError, RuntimeError) as error:
        state["message"] = str(error)
    return state


def complete(config, messages, max_tokens=1024, temperature=0.6, timeout=240):
    state = status(config)
    if not state["ready"]:
        raise RuntimeError(state["message"])
    if not math.isfinite(float(temperature)):
        raise ValueError("Temperature must be finite.")
    payload = {"model": MODEL, "messages": messages, "stream": False,
               "max_tokens": max(1, min(int(max_tokens), 4096)),
               "temperature": max(0.0, min(float(temperature), 2.0)),
               "chat_template_kwargs": {"enable_thinking": False}}
    result = _request(config, "/v1/chat/completions", payload, timeout)
    if result.get("model", MODEL) != MODEL:
        raise RuntimeError("Fit 3 returned a different model alias.")
    try:
        text = result["choices"][0]["message"]["content"]
    except (IndexError, KeyError, TypeError) as error:
        raise RuntimeError("Fit 3 returned an invalid chat response.") from error
    if not isinstance(text, str) or not text.strip():
        raise RuntimeError("Fit 3 returned no visible answer. Try a shorter conversation.")
    return text.strip()
