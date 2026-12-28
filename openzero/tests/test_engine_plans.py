"""Offline checks for the active engine settings and complete chat turns."""
import itertools
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from brain import openzero_config as config
from brain.openzero_kernel import zmath_call


class EnginePlanTests(unittest.TestCase):
    def test_thread_choices_preserve_explicit_overrides(self):
        for cores, mode, threads, bitnet in itertools.product(
                (1, 2, 3, 4, 16), ("balanced", "quiet", "full", "compact", "turbo", "other"),
                (0, -7, 1, 6, 80), (0, -2, 1, 8, 128)):
            probe = SimpleNamespace(cpu_count=lambda logical: cores)
            settings = {"OPENZERO_CPU_PROFILE": mode, "OPENZERO_OLLAMA_THREADS": str(threads),
                        "BITNET_THREADS": str(bitnet)}
            with patch.dict(sys.modules, {"psutil": probe}):
                profile = config.cpu_performance_profile(settings)
            expected = cores - int(cores > 2)
            if mode in ("quiet", "compact"):
                expected = min(cores, 4)
            if mode in ("full", "turbo"):
                expected = cores
            if threads > 0:
                expected = min(cores, threads)
            self.assertEqual(profile["threads"], expected)
            self.assertEqual(profile["bitnet_threads"], min(cores, bitnet) if bitnet > 0 else expected)

    def test_malformed_and_unbounded_config_does_not_break_startup(self):
        for setting, expected in (("1e400", 512), ("nan", 512), ("1e99", 4096),
                                  ("-1e99", 64), ("640", 640)):
            value = config.cpu_performance_profile({"OPENZERO_OLLAMA_NUM_BATCH": setting})
            self.assertEqual(value["num_batch"], expected)

    def test_ram_tiers_and_model_pins(self):
        for gb, tier, context in ((2, "compact", 8192), (11, "compact", 8192),
                                  (12, "baseline", 12288), (47, "baseline", 12288),
                                  (48, "heavy", 16384), (96, "heavy", 16384)):
            probe = SimpleNamespace(virtual_memory=lambda: SimpleNamespace(total=gb * 1024 ** 3))
            with patch.dict(sys.modules, {"psutil": probe}):
                pinned = config.resource_profile({"ACTIVE_MODEL": "chosen-small"})
                large = config.resource_profile({"ACTIVE_MODEL": "spectramind-q"})
                auto = config.resource_profile({})
            self.assertEqual(pinned["active_model"], "chosen-small")
            self.assertEqual(pinned["context_window"], context)
            self.assertEqual(pinned["node_tier"], tier)
            self.assertEqual(large["context_window"], 8192)
            self.assertEqual(auto["active_model"] == "spectramind-q", gb >= 48)

    def test_engine_contexts(self):
        for requested in (-1, 0, 1, 1023, 1024, 2049, 4096, 4097, 32768, 2**31 - 1):
            self.assertEqual(zmath_call("engine_context", 1, requested, 4096),
                             min(4096, max(1024, requested)))
            self.assertEqual(zmath_call("engine_context", 0, requested, 12288),
                             min(32768, max(2048, requested)) if requested > 0 else 12288)

    def test_contiguous_role_windows(self):
        # Use a structurally different oracle. Only a candidate ending with
        # a user row is complete in this reverse-chronological input.
        for n in range(7):
            for rows in itertools.product((-11999, -8, 10, 12000), repeat=n):
                complete = [i for i in range(1, n + 1) if rows[i - 1] > 0]
                fits = [i for i in complete if sum(map(abs, rows[:i])) + i - 1 <= 24000]
                expected = max(fits) if fits else (-2 if complete else 0)
                self.assertEqual(zmath_call("dialogue_rows", rows), expected, rows)
        for rows, expected in [([10] * 24, 24), ([1] * 25, -1), ([0], -1),
                               ([24000], 1), ([24001], -2), ([1, -(2**63), 1], 1),
                               ([-(2**63), 1], -2), ([-1, 23998], 2), ([-2, 23998], -2)]:
            self.assertEqual(zmath_call("dialogue_rows", rows), expected)




class Fit3LaunchPlanTests(unittest.TestCase):
    def test_prefill_plan_and_launch(self):
        import fit3_server as server
        for cores in range(1, 65):
            for requested in (0, 1, 2, 4, 5, 9, 128):
                workers = min(cores, requested) if requested else (cores - 1 if cores > 2 else cores)
                plan = server.engine_plan(True, requested, cores)
                batch = 64 if workers <= 2 else 128 if workers <= 4 else 256
                self.assertEqual(plan, {"threads": workers, "batch": batch, "micro": min(128, batch)})
        self.assertEqual(server.engine_plan(False, 0, 4), {"threads": None, "batch": 256, "micro": 128})
        for requested in (-1, 2**31):
            with self.assertRaises(ValueError):
                server.engine_plan(True, requested)
        args = server.serve_args("engine", "model", 18185, True, 1)
        for key, value in (("-b","64"), ("-ub","64"), ("--threads","1"), ("--threads-batch","1")):
            self.assertEqual(args[args.index(key) + 1], value)

    def test_plan_stays_offline(self):
        import fit3_server as server
        with patch.object(server, "verify_model") as verify, patch.object(server, "subprocess") as commands, \
                patch.object(server.fit3, "status") as status, patch("builtins.print") as output:
            self.assertEqual(server.main(["--plan", "--cpu", "--threads", "1"]), 0)
        self.assertIn("Threads 1 | prompt batch 64 | microbatch 64", output.call_args.args[0])
        self.assertFalse(verify.called or commands.mock_calls or status.called)
