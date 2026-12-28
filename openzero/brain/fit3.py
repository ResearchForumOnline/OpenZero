"""Operator-configured, loopback-only llama.cpp adapter for the large model."""
import http.client
import json
import math

if __package__:
    from .openzero_kernel import zmath_call
else:  # brain/app.py can also be launched as a script.
    from openzero_kernel import zmath_call

MODEL = "spectramind-q"
LABEL = "SpectraMind Q ZChip · Fit 3"
REPO = "shafire/SpectraMind-Q-ZChip-GGUF"
REVISION = "2f5f32af3dc60094c353c0866d1c215429d9804d"
FILENAME = "SpectraMind-Q-ZChip-Fit3-UD-IQ3_S.gguf"
SIZE = 30_130_932_032
SHA256 = "75bba0741abaccc7b28513815943cce13413792bbaf8ab43ef89161b577075bb"
ENGINE = "b12969"
CONTEXT = zmath_call("slot_limit")
PORT = 18185
HELP = "Start your local Fit 3 server or select a smaller installed model. See docs/FIT3.md."


def selected(config):
    return str(config.get("ACTIVE_MODEL") or "").strip() == MODEL


def port(value):
    text = str(value or "").strip()
    if not (text.isascii() and text.isdecimal() and len(text) <= 5 and 1024 <= int(text) <= 65535):
        raise ValueError("Use a local Fit 3 port from 1024 through 65535.")
    return int(text)


class _UnsupportedEndpoint(RuntimeError):
    """An older loopback server does not implement this optional route."""


def _request(config, path, body=None, timeout=1):
    # Direct connection. Never follow a redirect, inherit an HTTP proxy, or
    # forward the node's API key or any other user credentials.
    connection = http.client.HTTPConnection("127.0.0.1", port(config.get("OPENZERO_FIT3_PORT")), timeout=timeout)
    try:
        encoded = None if body is None else json.dumps(body, allow_nan=False).encode()
        connection.request("GET" if body is None else "POST", path, body=encoded,
                           headers={"Content-Type": "application/json", "Connection": "close"})
        response = connection.getresponse()
        if response.status in (404, 405, 501):
            raise _UnsupportedEndpoint(f"Fit 3 does not support {path}. {HELP}")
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


def _server_context(config):
    try:
        settings = _request(config, "/props").get("default_generation_settings")
    except _UnsupportedEndpoint:
        return CONTEXT, "launcher"
    size = settings.get("n_ctx") if isinstance(settings, dict) else None
    if type(size) is not int or not 0 < size <= 2**31-1:
        raise RuntimeError("Fit 3 returned an invalid slot size. Check the local llama.cpp server.")
    return zmath_call("slot_context", size), "server"


def status(config):
    configured = bool(str(config.get("OPENZERO_FIT3_PORT") or "").strip())
    state = {"model": MODEL, "label": LABEL, "configured": configured, "ready": False,
             "bytes": SIZE, "context": CONTEXT, "context_source": "launcher", "message": HELP}
    if not configured:
        return state
    try:
        models = _request(config, "/v1/models").get("data")
        if isinstance(models, list) and any(isinstance(m, dict) and m.get("id") == MODEL for m in models):
            state["context"], state["context_source"] = _server_context(config)
            state.update(ready=True, message="Local llama.cpp reports spectramind-q.")
        else:
            state["message"] = "The local server did not advertise the exact alias spectramind-q."
    except (ValueError, RuntimeError) as error:
        state["message"] = str(error)
    return state


def _prompt_tokens(config, payload, timeout):
    """Use the same local template and tokenizer as the chat request."""
    try:
        count = _request(config, "/v1/chat/completions/input_tokens", payload, timeout).get("input_tokens")
    except _UnsupportedEndpoint:
        # Pre-count endpoint llama.cpp releases expose two separate operations.
        try:
            prompt = _request(config, "/apply-template", payload, timeout).get("prompt")
            if not isinstance(prompt, str) or not prompt:
                raise RuntimeError("Fit 3 returned an invalid prompt template.")
            tokens = _request(config, "/tokenize", {
                "content": prompt, "add_special": True, "parse_special": True,
            }, timeout).get("tokens")
        except _UnsupportedEndpoint as error:
            raise RuntimeError("Fit 3 cannot measure the prompt. Start the supported local llama.cpp server.") from error
        if not isinstance(tokens, list) or any(type(t) is not int or t < 0 for t in tokens):
            raise RuntimeError("Fit 3 returned an invalid token list.")
        count = len(tokens)
    if type(count) is not int or not 0 < count <= 2**31-1:
        raise RuntimeError("Fit 3 returned an invalid prompt token count.")
    return count


def complete(config, messages, max_tokens=1024, temperature=0.6, timeout=240, *, metrics=None):
    state = status(config)
    if not state["ready"]:
        raise RuntimeError(state["message"])
    if not math.isfinite(float(temperature)):
        raise ValueError("Temperature must be finite.")
    payload = {"model": MODEL, "messages": messages, "stream": False,
               "temperature": max(0.0, min(float(temperature), 2.0)),
               "chat_template_kwargs": {"enable_thinking": False}}
    prompt = _prompt_tokens(config, payload, min(timeout, 10) if timeout is not None else 10)
    # Bound arbitrary Python integers before conversion to the signed host ABI.
    requested = max(0, min(int(max_tokens), 2**31-1))
    budget = zmath_call("fit3_budget", state["context"], prompt, requested)
    if budget < 1:
        raise ValueError(f"Fit 3 needs room for an answer. This prompt uses {prompt} tokens "
                         f"with a {state['context']}-token limit. Shorten the conversation.")
    payload["max_tokens"] = budget
    result = _request(config, "/v1/chat/completions", payload, timeout)
    if result.get("model", MODEL) != MODEL:
        raise RuntimeError("Fit 3 returned a different model alias.")
    try:
        text = result["choices"][0]["message"]["content"]
    except (IndexError, KeyError, TypeError) as error:
        raise RuntimeError("Fit 3 returned an invalid chat response.") from error
    if not isinstance(text, str) or not text.strip():
        raise RuntimeError("Fit 3 returned no visible answer. Try a shorter conversation.")
    if metrics is not None:
        usage = result.get("usage")
        usage = usage if isinstance(usage, dict) else {}
        metrics.update(prompt=usage.get("prompt_tokens", prompt), completion=usage.get("completion_tokens"),
                       reason=result["choices"][0].get("finish_reason"))
    return text.strip()
