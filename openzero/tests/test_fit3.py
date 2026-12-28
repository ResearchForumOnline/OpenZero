"""The large profile is tested with a synthetic loopback server and tiny files."""
import hashlib
from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from pathlib import Path
import sys
import tempfile
import threading
from types import SimpleNamespace
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from brain import fit3, openzero_config
import fit3_server
import openzero_doctor
import openzero_watchdog


class OpenZeroKernelTests(unittest.TestCase):
    def test_retains_complete_exchanges_or_rejects_the_current_one(self):
        include = lambda *sizes: fit3.zmath_call("include_exchange", *sizes)
        self.assertEqual(fit3.zmath_call("history_exchanges"), 12)
        self.assertEqual(include(0, 0, 24000, 1), 24000)
        self.assertEqual(include(0, 0, 24001, 1), -2)
        self.assertEqual(include(0, 0, 500, 25), -2)
        self.assertEqual(include(1500, 22, 22499, 2), 24000)
        self.assertEqual(include(1500, 22, 22500, 2), 0)
        self.assertEqual(include(1500, 23, 10, 2), 0)
        for invalid in ((0, 1, 1, 1), (100, 0, 1, 1), (0, 0, 0, 1), (-1, 0, 1, 1),
                        (0, 0, 1, -1), (100, 25, 1, 1), (24001, 1, 1, 1)):
            self.assertEqual(include(*invalid), -1)
        self.assertEqual(include(100, 1, 2**63-1, 1), 0)
        self.assertEqual(include(100, 1, 1, 2**63-1), 0)

    def test_shared_reply_limit_never_raises_a_small_positive_ceiling(self):
        for requested in (1, 2, 9, 31, 32, 768, 2048, 4095, 4096, 4097, 2**63-1):
            limit = min(requested, 4096)
            self.assertEqual(fit3.zmath_call("reply_limit", requested), limit)
            self.assertEqual(fit3.zmath_call("fit3_budget", 8192, 10, requested), limit)


class Fit3Tests(unittest.TestCase):
    def setUp(self):
        self.calls = []
        self.alias = fit3.MODEL
        self.answer = "Test reply."
        self.usage = None
        self.finish_reason = "stop"
        self.context = 8192
        self.prompt_tokens = 12
        self.unsupported = set()
        self.redirect = False
        test = self

        class Handler(BaseHTTPRequestHandler):
            def log_message(self, *args):
                pass

            def respond(self, result):
                data = json.dumps(result).encode()
                self.send_response(200)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                test.calls.append((self.path, None))
                if self.path in test.unsupported:
                    self.send_error(404)
                elif test.redirect:
                    self.send_response(302)
                    self.send_header("Location", "/unwanted")
                    self.end_headers()
                elif self.path == "/props":
                    self.respond({"default_generation_settings": {"n_ctx": test.context}})
                else:
                    self.respond({"data": [{"id": test.alias}]})

            def do_POST(self):
                payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
                test.calls.append((self.path, payload))
                if self.path in test.unsupported:
                    self.send_error(404)
                elif self.path == "/v1/chat/completions/input_tokens":
                    self.respond({"input_tokens": test.prompt_tokens})
                elif self.path == "/apply-template":
                    self.respond({"prompt": "Local synthetic template"})
                elif self.path == "/tokenize":
                    self.respond({"tokens": [1] * test.prompt_tokens})
                elif self.path == "/v1/chat/completions":
                    self.respond({"model": test.alias, "usage": test.usage, "choices": [
                        {"message": {"content": test.answer}, "finish_reason": test.finish_reason}]})
                else:
                    self.send_error(400)

        server = HTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, args=(0.02,), daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        self.cfg = {"OPENZERO_FIT3_PORT": str(server.server_port), "ACTIVE_MODEL": fit3.MODEL}
        self.turns = [{"role": "system", "content": "Task"}, {"role": "user", "content": "Hello"}]

    def test_preserves_roles_limits_and_model_identity(self):
        self.assertEqual(fit3.complete(self.cfg, self.turns, 100000, 0), "Test reply.")
        self.assertEqual([c[0] for c in self.calls], ["/v1/models", "/props",
                         "/v1/chat/completions/input_tokens", "/v1/chat/completions"])
        payload = self.calls[-1][1]
        self.assertEqual(self.calls[-2][1], {k: v for k, v in payload.items() if k != "max_tokens"})
        self.assertEqual(payload["messages"], self.turns)
        self.assertEqual(payload["model"], "spectramind-q")
        self.assertEqual((payload["max_tokens"], payload["temperature"]), (4096, 0.0))
        self.assertFalse(payload["stream"])

    def test_budget_uses_measured_prompt_and_smaller_of_slot_or_launch_limit(self):
        for size, prompt, requested, expected in (
                (2048, 2003, 800, 44), (32768, 7811, 1024, 380), (8192, 8189, 4096, 2),
                (4096, 1111, 37, 37), (8192, 12, 0, 1), (8192, 12, 2**80, 4096)):
            self.context, self.prompt_tokens = size, prompt
            fit3.complete(self.cfg, self.turns, requested)
            self.assertEqual(self.calls[-1][1]["max_tokens"], expected)
            self.assertEqual(self.calls[-1][1]["messages"], self.turns)
        self.assertEqual(fit3.status(self.cfg)["context_source"], "server")

    def test_counts_and_truncation_come_from_the_same_request(self):
        metrics = {}
        self.usage = {"prompt_tokens": 11, "completion_tokens": 2}
        self.finish_reason = "length"
        self.assertEqual(fit3.complete(self.cfg, self.turns, 2, metrics=metrics), self.answer)
        self.assertEqual(metrics, {"prompt": 11, "completion": 2, "reason": "length"})
        self.assertNotIn("metrics", self.calls[-1][1])
        self.usage = None
        self.finish_reason = "stop"
        fit3.complete(self.cfg, self.turns, 2, metrics=metrics)
        self.assertEqual(metrics, {"prompt": self.prompt_tokens, "completion": None, "reason": "stop"})

    def test_context_and_source_are_available_without_a_prompt(self):
        self.context = 3072
        state = fit3.status(self.cfg)
        self.assertEqual((state["context"], state["context_source"]), (3072, "server"))
        self.assertEqual(self.calls, [("/v1/models", None), ("/props", None)])
        panel = (ROOT / "templates/index.html").read_text(encoding="utf-8")
        self.assertIn("fit.context.toLocaleString()", panel)
        self.assertIn("fit.context_source", panel)

    def test_invalid_or_full_prompt_cannot_start_generation(self):
        for size, count in ((8192, 8191), (4096, 4096), (2048, 3048), (8192, True),
                            (8192, -1), (8192, None), ("4096", 4), (0, 1)):
            self.context, self.prompt_tokens = size, count
            with self.assertRaises((ValueError, RuntimeError)):
                fit3.complete(self.cfg, self.turns)
        self.assertFalse(any(path == "/v1/chat/completions" for path, _ in self.calls))
        self.assertFalse(any(path == "/apply-template" for path, _ in self.calls))

    def test_legacy_local_server_counts_templated_prompt_without_a_retry(self):
        self.unsupported = {"/v1/chat/completions/input_tokens", "/props"}
        self.prompt_tokens = 8100
        self.assertEqual(fit3.status(self.cfg)["context_source"], "launcher")
        self.calls.clear()
        fit3.complete(self.cfg, self.turns, 4096)
        self.assertEqual([path for path, _ in self.calls], ["/v1/models", "/props",
                         "/v1/chat/completions/input_tokens", "/apply-template", "/tokenize",
                         "/v1/chat/completions"])
        self.assertEqual(self.calls[-2][1]["content"], "Local synthetic template")
        self.assertEqual(self.calls[-1][1]["max_tokens"], 91)
        self.unsupported.add("/tokenize")
        with self.assertRaisesRegex(RuntimeError, "cannot measure"):
            fit3.complete(self.cfg, self.turns)
        self.assertEqual(sum(path == "/v1/chat/completions" for path, _ in self.calls), 1)

    def test_bundled_kernel_cli_and_probe_are_compiler_free(self):
        with patch.object(fit3_server.subprocess, "run", side_effect=AssertionError), \
             patch.object(fit3_server, "save_env_values", side_effect=AssertionError):
            self.assertEqual(fit3_server.main(["--check-v14"]), 0)
            self.assertFalse(self.calls)
            self.answer = "-23"
            self.assertEqual(fit3_server.main(["--probe", "--port", self.cfg["OPENZERO_FIT3_PORT"]]), 0)
            self.assertEqual(self.calls[-1][0], "/v1/chat/completions")
            self.assertNotIn("-23", str(self.calls[-1][1]["messages"]))
        with patch.object(fit3_server, "zmath_score", return_value=-23) as reference:
            fit3_server.main(["--check-v14", "compiler"])
            reference.assert_called_once_with(Path("compiler"))

    def test_bundled_signed_interchange_exhaustive(self):
        for x in range(-16, 16):
            for w in range(-16, 16):
                self.assertEqual(fit3.zmath_call("product", x, w), x * w)
        self.assertEqual(fit3.zmath_call("verify_signed"), 1024)
        self.assertEqual(fit3.zmath_call("main"), -23)

    def test_invalid_or_unconfigured_endpoint_never_sends_a_prompt(self):
        for port in ("", 0, 22, -1, "http://example.invalid", "18185/path", 65536):
            self.assertFalse(fit3.status({"OPENZERO_FIT3_PORT": port})["ready"])
        self.alias = "spectramind-q-other"
        with self.assertRaises(RuntimeError):
            fit3.complete(self.cfg, self.turns)
        self.redirect = True
        self.assertFalse(fit3.status(self.cfg)["ready"])
        self.assertEqual(self.calls, [("/v1/models", None)] * 2)

    def test_blank_reply_and_failed_health_are_visible(self):
        self.answer = "   "
        with self.assertRaisesRegex(RuntimeError, "no visible answer"):
            fit3.complete(self.cfg, self.turns)
        self.alias = "unrelated"
        with patch.object(openzero_doctor, "load_env", return_value=dict(self.cfg)), \
             patch.object(openzero_doctor, "ensure_local_ollama_process", side_effect=AssertionError), \
             patch.object(openzero_doctor, "save_env_values", side_effect=AssertionError):
            report = openzero_doctor.repair_runtime()
            self.assertEqual(report["status"], "degraded")
            self.assertEqual(report["saved_model"], fit3.MODEL)
        self.assertNotIn(fit3.MODEL, openzero_doctor.runtime_candidates(self.cfg))

    def test_optional_generation_probe_does_not_activate_or_send_a_solution(self):
        with patch.object(fit3_server, "zmath_score", return_value=-23), \
             patch.object(fit3_server, "save_env_values", side_effect=AssertionError):
            self.answer = "-23"
            fit3_server.probe(self.cfg, "compiler")
            payload = self.calls[-1][1]
            self.assertNotIn("-23", str(payload["messages"]))
            self.assertEqual(payload["temperature"], 0)
            self.answer = "Wrong -23"
            with self.assertRaisesRegex(ValueError, "exact signed"):
                fit3_server.probe(self.cfg, "compiler")

    def test_size_header_digest_and_offline_command(self):
        self.assertEqual(fit3.SIZE, 30_130_932_032)
        self.assertEqual(fit3.SHA256, "75bba0741abaccc7b28513815943cce13413792bbaf8ab43ef89161b577075bb")
        with tempfile.TemporaryDirectory() as directory:
            file = Path(directory) / "tiny.gguf"
            file.write_bytes(b"GGUFtest")
            with self.assertRaisesRegex(ValueError, "bytes"):
                fit3_server.verify_model(file)
            with patch.object(fit3, "SIZE", 8), patch.object(fit3, "SHA256", hashlib.sha256(b"GGUFtest").hexdigest()):
                fit3_server.verify_model(file)
                file.write_bytes(b"GGUFxxxx")
                with self.assertRaisesRegex(ValueError, "checksum"):
                    fit3_server.verify_model(file)
                file.write_bytes(b"bad file")
                with self.assertRaisesRegex(ValueError, "header"):
                    fit3_server.verify_model(file)
        args = fit3_server.serve_args("llama-server", "model.gguf", 18185, False)
        for flag in ("--offline", "--no-webui", "--no-slots", "127.0.0.1", "spectramind-q", "8192"):
            self.assertIn(flag, args)

    def test_unpinned_large_node_and_saved_small_model(self):
        with tempfile.TemporaryDirectory() as directory, patch("psutil.virtual_memory") as memory:
            file = Path(directory) / ".env"
            memory.return_value = SimpleNamespace(total=48 * 1024**3)
            file.write_text("OPENZERO_FIT3_PORT=18185\n")
            self.assertEqual(openzero_config.load_env(directory)["ACTIVE_MODEL"], fit3.MODEL)
            file.write_text("OPENZERO_FIT3_PORT=18185\nACTIVE_MODEL=gemma4:e2b\n")
            self.assertEqual(openzero_config.load_env(directory)["ACTIVE_MODEL"], "gemma4:e2b")
            memory.return_value = SimpleNamespace(total=16 * 1024**3)
            file.write_text("OPENZERO_FIT3_PORT=18185\n")
            self.assertIn("Ministral", openzero_config.load_env(directory)["ACTIVE_MODEL"])
        self.assertFalse(self.calls)

    def test_activation_is_explicit_and_requires_the_right_alias(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(fit3_server, "ROOT", Path(directory)):
            args = ["--port", self.cfg["OPENZERO_FIT3_PORT"]]
            fit3_server.main(["--status"] + args)
            self.assertFalse((Path(directory) / ".env").exists())
            self.alias = "different"
            with self.assertRaises(SystemExit), patch("sys.stderr"):
                fit3_server.main(["--activate"] + args)
            self.assertFalse((Path(directory) / ".env").exists())
            self.alias = fit3.MODEL
            fit3_server.main(["--activate"] + args)
            saved = openzero_config.load_env(directory)
            self.assertEqual((saved["LOCAL_ENGINE"], saved["ACTIVE_MODEL"]), ("llama.cpp", fit3.MODEL))

    def test_unavailable_small_pin_is_not_rewritten_by_repair(self):
        env = {"ACTIVE_MODEL": "gemma4:e2b", "LOCAL_ENGINE": "ollama"}
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(openzero_doctor, "RUNTIME_STATE_PATH", str(Path(directory) / "state.json")), \
             patch.object(openzero_doctor, "load_env", return_value=env), \
             patch.object(openzero_doctor, "ensure_local_ollama_process", return_value=[]), \
             patch.object(openzero_doctor, "list_ollama_models", return_value=["openzerogemma:latest"]), \
             patch.object(openzero_doctor, "ollama_api_status", return_value={"reachable": True, "error": ""}), \
             patch.object(openzero_doctor, "pull_model", side_effect=AssertionError), \
             patch.object(openzero_doctor, "save_env_values", side_effect=lambda _, values: values):
            report = openzero_doctor.repair_runtime()
        self.assertEqual(report["env_model"], env["ACTIVE_MODEL"])
        self.assertEqual(report["effective_model"], "openzerogemma:latest")

    def test_watchdog_checks_fit3_without_starting_or_repairing_another_engine(self):
        with patch.object(openzero_watchdog, "load_env", return_value={"ACTIVE_MODEL": fit3.MODEL}), \
             patch.object(openzero_watchdog, "write_log"), \
             patch.object(openzero_watchdog, "ensure_services") as services, \
             patch.object(openzero_watchdog, "maybe_run_janitor"), \
             patch.object(openzero_watchdog, "run_doctor") as doctor, \
             patch.object(openzero_watchdog, "ensure_ollama", side_effect=AssertionError), \
             patch.object(openzero_watchdog, "ollama_api_ready", side_effect=AssertionError), \
             patch.object(openzero_watchdog, "maybe_run_runtime_repair", side_effect=AssertionError), \
             patch.object(openzero_watchdog.time, "sleep", side_effect=StopIteration):
            with self.assertRaises(StopIteration):
                openzero_watchdog.main()
        services.assert_called_once_with()
        doctor.assert_called_once_with()

    def test_empty_ollama_runtime_requires_opt_in_before_downloading(self):
        env = {"ACTIVE_MODEL": "gemma4:e2b", "LOCAL_ENGINE": "ollama"}
        with tempfile.TemporaryDirectory() as directory, \
             patch.object(openzero_doctor, "RUNTIME_STATE_PATH", str(Path(directory) / "state.json")), \
             patch.object(openzero_doctor, "load_env", return_value=env), \
             patch.object(openzero_doctor, "ensure_local_ollama_process", return_value=[]), \
             patch.object(openzero_doctor, "list_ollama_models", return_value=[]), \
             patch.object(openzero_doctor, "ollama_api_status", return_value={"reachable": True, "error": ""}), \
             patch.object(openzero_doctor, "pull_model", return_value={"ok": True, "output": ""}) as pull, \
             patch.object(openzero_doctor, "save_env_values", side_effect=lambda _, values: values):
            report = openzero_doctor.repair_runtime()
            pull.assert_not_called()
            self.assertEqual(report["status"], "degraded")
            self.assertEqual(report["logs"][-1]["step"], "manual-model-required")
            env["OPENZERO_REPAIR_PULL_MODELS"] = "true"
            openzero_doctor.repair_runtime()
            pull.assert_called_once_with("gemma4:e2b")
