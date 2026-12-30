"""Offline checks for the active engine settings and complete chat turns."""
import itertools
from pathlib import Path
import sys
import tempfile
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
            settings = {"OPENZERO_CPU_PROFILE": mode, "OPENZERO_OLLAMA_THREADS": str(threads),
                        "BITNET_THREADS": str(bitnet)}
            with patch.object(config, "available_cpus", return_value=cores):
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




class CgroupTests(unittest.TestCase):
    def test_nested_and_unavailable_v2_quota(self):
        with tempfile.TemporaryDirectory() as directory:
            base = Path(directory)
            member = base / "cgroup"
            root = base / "mount"
            leaf = root / "slice" / "service"
            leaf.mkdir(parents=True)
            def quota():
                return config._linux_cpu_quota(member, root)
            self.assertEqual(quota(), (0, 0))
            member.write_text("0::/slice/service\n")
            (root / "cpu.max").write_text("300000 100000")
            (leaf.parent / "cpu.max").write_text("150000 100000")
            for invalid in ("max 100000", "1 0", "-1 200", "bad", "1 2 3"):
                (leaf / "cpu.max").write_text(invalid)
                self.assertEqual(quota(), (150000, 100000))
            (leaf / "cpu.max").write_text("1 2")
            self.assertEqual(quota(), (1, 2))
            member.write_text("0::/\n")
            self.assertEqual(quota(), (300000, 100000))
            member.write_text("0::/../escape\n")
            self.assertEqual(quota(), (0, 0))


class CpuLimitTests(unittest.TestCase):
    def setUp(self):
        # CI runners may themselves have a cgroup. Existing affinity fixtures
        # model an unrestricted quota unless they specify one.
        quota = patch.object(config, "_linux_cpu_quota", return_value=(0, 0))
        self.probe = quota.start()
        self.addCleanup(quota.stop)

    def test_fractional_limits_apply_to_all_three_engines(self):
        import fit3_server as server
        with (patch.object(sys, "platform", "linux"),
              patch.dict(sys.modules, {"psutil": None}),
              patch.object(config.os, "cpu_count", return_value=48),
              patch.object(config.os, "process_cpu_count", return_value=24, create=True),
              patch.object(config.os, "sched_getaffinity", return_value=set(range(8)), create=True)):
            for quota, expected in ((50000,1), (150000,2), (200000,2), (0,8), (999999,8)):
                self.probe.return_value = quota, 100000
                profile = config.cpu_performance_profile({"OPENZERO_CPU_PROFILE":"full"})
                self.assertEqual((profile["threads"], profile["bitnet_threads"]), (expected, expected))
                self.assertEqual(server.engine_plan(True, requested=64)["threads"], expected)
            self.assertEqual(zmath_call("quota_cpus", 8, 2**63-1, 2**63-2), 2)


    def test_smallest_positive_reading_and_one_worker_floor(self):
        for readings in itertools.product((-1, 0, 1, 2, 6, 32, 2**63 - 1), repeat=3):
            expected = min((n for n in readings if n > 0), default=1)
            self.assertEqual(zmath_call("available_cpus", *readings), expected, readings)

    def test_all_three_engines_honor_affinity_and_recheck_changes(self):
        import fit3_server as server

        probe = SimpleNamespace(cpu_count=lambda logical: 48)
        settings = {"OPENZERO_OLLAMA_THREADS": "24", "BITNET_THREADS": "90"}
        with patch.dict(sys.modules, {"psutil": probe}), \
                patch.object(config.os, "process_cpu_count", return_value=16, create=True), \
                patch.object(config.os, "sched_getaffinity", create=True) as affinity:
            for count in (2, 5, 48, 1):
                affinity.return_value = set(range(count))
                cap = min(16, count)
                profile = config.cpu_performance_profile(settings)
                self.assertEqual(profile["cpu_cores"], cap)
                self.assertEqual((profile["threads"], profile["bitnet_threads"]), (cap, cap))
                self.assertEqual(server.engine_plan(True, 512)["threads"], cap)
                self.assertEqual(server.engine_plan(True)["threads"], cap - int(cap > 2))
                self.assertEqual(server.engine_plan(False, 1)["threads"], 1)
                self.assertIsNone(server.engine_plan(False)["threads"])
            affinity.assert_called_with(0)

    def test_portable_affinity_fallback_and_inaccessible_process(self):
        process = SimpleNamespace(cpu_affinity=lambda: [4, 7])
        probe = SimpleNamespace(cpu_count=lambda logical: 24, Process=lambda: process)
        with patch.dict(sys.modules, {"psutil": probe}), \
                patch.object(config.os, "process_cpu_count", return_value=8, create=True), \
                patch.object(config.os, "sched_getaffinity", side_effect=OSError, create=True):
            self.assertEqual(config.available_cpus(), 2)
            with patch.object(process, "cpu_affinity", side_effect=PermissionError):
                self.assertEqual(config.available_cpus(), 8)
            process.cpu_affinity = lambda: []
            self.assertEqual(config.available_cpus(), 8)

    def test_minimal_python_and_missing_counts(self):
        with patch.dict(sys.modules, {"psutil": None}), \
                patch.object(config.os, "process_cpu_count", return_value=None, create=True), \
                patch.object(config.os, "sched_getaffinity", side_effect=OSError, create=True), \
                patch.object(config.os, "cpu_count", return_value=8) as machine:
            self.assertEqual(config.available_cpus(), 8)
            machine.return_value = None
            self.assertEqual(config.available_cpus(), 1)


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
